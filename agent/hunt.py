"""The hunt pipeline: fetch -> dedupe -> score -> optional LLM draft -> persist briefing."""
from __future__ import annotations

import copy
import datetime as dt
import json
import os
import threading
import time

from . import connectors, sources
from .briefing import compute_stats, is_active, sorted_opportunities
from .drafting import generate_draft
from .scoring import recompute_scores
from .store import Store
from .util import ART, iso, now_utc

USER_FIELDS = ("status", "note", "draft", "draft_history", "published", "first_seen", "status_changed_at", "llm")
SOURCE_FIELDS = (
    "source", "source_label", "slug", "title", "url", "detail_url", "official_url", "sponsor", "kind",
    "prize_text", "prize_usd", "prize_token", "deadline", "closes_text", "submissions", "registered",
    "tags", "mode", "eligibility", "eligibility_note", "regional_country", "requirements", "agent_access",
)


def canonical_id(opp: dict) -> str:
    if opp.get("source") == "condornest" and str(opp.get("slug", "")).startswith("st-"):
        return "superteam:" + str(opp["slug"])[3:]
    return opp.get("id") or ""


def dedupe_and_merge(fetched: list[dict]) -> list[dict]:
    """Merge cross-posted Superteam listings (Condor mirrors them with an `st-` slug)."""
    bucket: dict[str, dict] = {}
    for raw in fetched:
        opp = copy.deepcopy(raw)
        cid = canonical_id(opp)
        opp["id"] = cid
        if cid not in bucket:
            bucket[cid] = opp
            continue
        current = bucket[cid]
        # Prefer Superteam direct data over the Condor mirror, keep extra provenance.
        prefer_new = opp.get("source") == "superteam" and current.get("source") != "superteam"
        base, over = (current, opp) if prefer_new else (opp, current) if current.get("source") == "superteam" else (current, opp)
        merged = dict(base)
        for key in SOURCE_FIELDS:
            v = over.get(key)
            if v not in (None, "", [], {}):
                merged[key] = v
        for key in ("requirements", "official_url", "eligibility_note"):
            if not merged.get(key) and over.get(key):
                merged[key] = over[key]
        sources_seen = set(merged.get("also_on") or [])
        for src in (current.get("also_on") or []) + [current.get("source_label"), opp.get("source_label")]:
            if src and src != merged.get("source_label"):
                sources_seen.add(src)
        if sources_seen:
            merged["also_on"] = sorted(sources_seen)
        if prefer_new:
            merged["id"] = cid
        bucket[cid] = merged
    return list(bucket.values())


def _merge_into_db(db: dict, fetched: list[dict], source_errors: dict[str, bool], now: dt.datetime) -> dict:
    """Upsert fetched opportunities; returns counts."""
    opps = db.setdefault("opportunities", {})
    for o in opps.values():
        o["seen_in_last_hunt"] = False
    fetched = dedupe_and_merge(fetched)
    now_s = iso(now)
    new_count = 0
    for item in fetched:
        oid = item["id"]
        existing = opps.get(oid)
        if existing:
            prev = {k: existing.get(k) for k in ("eligibility", "eligibility_note", "regional_country", "requirements", "detail_error")}
            for key in SOURCE_FIELDS:
                if key in item:
                    existing[key] = item[key]
            existing["detail_error"] = bool(item.get("detail_error"))
            if item.get("detail_error") and prev.get("eligibility") in ("open", "regional"):
                # A failed detail fetch must never silently loosen eligibility. Keep what we already knew.
                for key in ("eligibility", "eligibility_note", "regional_country", "requirements"):
                    existing[key] = prev.get(key)
                existing["detail_error"] = bool(prev.get("detail_error"))
            existing["also_on"] = item.get("also_on", existing.get("also_on"))
            existing["last_seen"] = now_s
            existing["seen_in_last_hunt"] = True
            existing["still_listed"] = True
            # keep user fields untouched
        else:
            item = dict(item)
            item.update({
                "first_seen": now_s,
                "last_seen": now_s,
                "seen_in_last_hunt": True,
                "still_listed": True,
                "status": "new",
                "note": "",
                "draft": None,
                "draft_history": [],
                "published": None,
                "llm": None,
            })
            opps[oid] = item
            new_count += 1
    # items that disappeared from a source that answered correctly are no longer listed
    fetched_ids = {x["id"] for x in fetched}
    for oid, o in opps.items():
        if oid in fetched_ids:
            continue
        src = o.get("source") or ""
        if src in source_errors:
            # that source failed entirely: do not conclude the listing vanished
            o["seen_in_last_hunt"] = True
        else:
            o["still_listed"] = False
    return {"new": new_count, "fetched": len(fetched), "total": len(opps)}


def _enrich_profile_from_github(store: Store, progress) -> None:
    try:
        who = connectors.github_identity(store)
    except Exception as exc:  # noqa: BLE001
        progress(f"GitHub connector error: {str(exc)[:80]}")
        return
    if not who:
        progress("GitHub connector not connected (draft publishing will be unavailable)")
        return
    login = who["login"]
    st, repos = connectors.github_request(store, "GET", f"/users/{login}/repos?sort=updated&per_page=6")
    repo_list = []
    if st == 200 and isinstance(repos, list):
        repo_list = [
            {
                "name": r.get("name"),
                "url": r.get("html_url"),
                "description": (r.get("description") or "")[:140],
                "language": r.get("language"),
                "stars": r.get("stargazers_count"),
                "updated_at": r.get("pushed_at"),
            }
            for r in repos if isinstance(r, dict)
        ]

    def _save(data):
        prof = data.setdefault("profile", {})
        prof["github_live"] = {"login": login, "name": who.get("name"), "html_url": who.get("html_url"), "repos": repo_list, "checked_at": time.time()}
        # Remember the real login if the profile left it blank.
        if not prof.get("github"):
            prof["github"] = login
    store.mutate(_save)
    progress(f"GitHub connector verified as @{login} — {len(repo_list)} repos read through the gateway")


def _auto_drafts(store: Store, now: dt.datetime, progress, max_drafts: int = 2) -> list[dict]:
    db = store.snapshot()
    ordered = sorted_opportunities(db.get("opportunities", {}), now)
    candidates = [
        o for o in ordered
        if o.get("eligibility") == "open"
        and (o.get("score") or 0) >= 62
        and not o.get("draft")
        and (o.get("status") or "new") not in ("skipped", "applied", "won", "lost")
    ][:max_drafts]
    created = []
    for opp in candidates:
        lang = "en"
        progress(f"Writing draft: {opp.get('title')}")
        draft = generate_draft(store, opp, db.get("profile", {}), lang)

        def _save(data, oid=opp["id"], d=draft):
            target = data["opportunities"].get(oid)
            if target is not None:
                target["draft"] = d
                target["draft_history"] = (target.get("draft_history") or [])[-5:] + [{"lang": d["lang"], "provider": d["provider"], "created_at": d["created_at"]}]
                if (target.get("status") or "new") == "new":
                    target["status"] = "drafting"
        store.mutate(_save)
        created.append({"id": opp["id"], "title": opp.get("title"), "provider": draft.get("provider"), "lang": draft.get("lang")})
    return created


def run_hunt(store: Store, full: bool = False, auto_draft: bool = True, llm: bool = True, progress=None) -> dict:
    meta = store.snapshot().get("meta", {})
    if meta.get("hunt_running"):
        return {"already_running": True}
    started = time.time()
    now = now_utc()
    start_iso = iso(now)
    store.mutate(lambda d: d["meta"].update({"hunt_running": True, "hunt_progress": [], "hunt_started_at": start_iso}))

    def step(label: str):
        def _do(data):
            prog = data["meta"].setdefault("hunt_progress", [])
            prog.append({"at": iso(now_utc()), "label": label})
            data["meta"]["hunt_progress"] = prog[-40:]
        store.mutate(_do)
        if progress is not None:
            try:
                progress(label)
            except Exception:  # noqa: BLE001
                pass

    record: dict = {
        "id": f"run_{int(started)}",
        "started_at": start_iso,
        "finished_at": None,
        "status": "running",
    }
    try:
        step("Hunting: fetching live sources (Condor Nest, Superteam Earn, Solana Hackathons)")
        data_dir = store.data_dir
        res = sources.fetch_all(cache_path=os.path.join(data_dir, "cache_sources.json"), full=full)
        errors = res.get("errors") or []
        failed_sources = {name for name, meta_s in res.get("sources", {}).items() if meta_s.get("errors") and meta_s.get("count", 0) == 0}
        step(f"Found {len(res.get('items') or [])} listings across {len(res.get('sources') or {})} sources ({len(errors)} warnings)")

        # If every source failed, reuse cached/seed data; do not destroy the board.
        if not res.get("items"):
            raise RuntimeError("all sources failed: " + "; ".join(errors[:3]))

        def _merge(data):
            return _merge_into_db(data, res["items"], failed_sources, now)
        counts = store.mutate(_merge)
        step(f"Merged listings: {counts['fetched']} live, {counts['new']} new")

        def _recompute(data):
            recompute_scores(data, now)
            data["meta"]["last_fetch"] = {"at": iso(now), "sources": res.get("sources", {}), "errors": errors[:8]}
        store.mutate(_recompute)

        step("Connectors: checking GitHub through the Sprites gateway")
        _enrich_profile_from_github(store, step)

        drafts_created = []
        if auto_draft:
            drafts_created = _auto_drafts(store, now, step)
        step(f"Drafts ready: {len(drafts_created)}")

        finished = now_utc()
        db = store.snapshot()
        opps = db.get("opportunities", {})
        stats = compute_stats(opps, now)
        top = [o for o in sorted_opportunities(opps, now) if o.get("eligibility") == "open" and (o.get("score") or 0) > 0][:5]
        finished_art = finished.astimezone(ART)
        record.update({
            "finished_at": iso(finished),
            "finished_at_label": finished_art.strftime("%d %b %H:%M ART"),
            "duration_ms": int((finished - now).total_seconds() * 1000),
            "sources": {k: {"count": v.get("count", 0), "errors": len(v.get("errors") or [])} for k, v in (res.get("sources") or {}).items()},
            "errors": errors[:10],
            "stats": stats,
            "top_ids": [o["id"] for o in top],
            "drafts_created": drafts_created,
            "llm_mode": "openrouter" if any(d.get("provider") == "openrouter" for d in drafts_created) else "rules",
            "status": "ok",
        })

        def _finish(data):
            data["meta"]["hunt_running"] = False
            data["meta"]["last_hunt"] = record
            data["meta"].pop("last_hunt_error", None)
            runs = data.setdefault("runs", [])
            runs.append(record)
            data["runs"] = runs[-25:]
            data["meta"]["hunt_progress"].append({"at": iso(now_utc()), "label": "Hunt finished — board updated"})
        store.mutate(_finish)
        return record
    except Exception as exc:  # noqa: BLE001
        err = str(exc)[:300]
        finished_art = now_utc().astimezone(ART)

        def _fail(data):
            data["meta"]["hunt_running"] = False
            prog = data["meta"].setdefault("hunt_progress", [])
            prog.append({"at": iso(now_utc()), "label": f"Hunt failed: {err}"})
            data["meta"]["last_hunt_error"] = err
        store.mutate(_fail)
        record.update({"status": "error", "error": err, "finished_at": iso(now_utc()), "finished_at_label": finished_art.strftime("%d %b %H:%M ART")})
        return record


def start_hunt_async(store: Store, **kwargs) -> bool:
    if store.snapshot().get("meta", {}).get("hunt_running"):
        return False

    def _worker():
        try:
            run_hunt(store, **kwargs)
        except Exception as exc:  # noqa: BLE001
            try:
                store.mutate(lambda d: d["meta"].update({"hunt_running": False, "last_hunt_error": str(exc)[:300]}))
            except Exception:  # noqa: BLE001
                pass

    t = threading.Thread(target=_worker, name="hound-hunt", daemon=True)
    t.start()
    return True


def export_seed(store: Store, path: str) -> dict:
    db = store.snapshot()
    opps = []
    for o in db.get("opportunities", {}).values():
        if not o.get("still_listed", True) and (o.get("status") or "new") == "new":
            continue
        if o.get("expired"):
            continue
        item = copy.deepcopy(o)
        for key in ("draft", "draft_history", "published", "note", "llm", "seen_in_last_hunt", "requirements"):
            item.pop(key, None)
        item["status"] = "new"
        opps.append(item)
    payload = {"fetched_at": iso(now_utc()), "count": len(opps), "opportunities": opps}
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, path)
    return payload


if __name__ == "__main__":
    import argparse

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(description="Run a Hound hunt from the command line.")
    parser.add_argument("--data-dir", default=os.path.join(root, "data"))
    parser.add_argument("--full", action="store_true", help="Refresh every cached detail page")
    parser.add_argument("--no-draft", action="store_true")
    parser.add_argument("--export-seed", action="store_true")
    parser.add_argument("--fresh", action="store_true", help="Use a temporary data dir and export a clean seed")
    args = parser.parse_args()
    data_dir = args.data_dir
    if args.fresh:
        import tempfile
        tmp_dir = tempfile.mkdtemp(prefix="hound-seed-")
        os.makedirs(tmp_dir, exist_ok=True)
        # copy the initial profile so the profile is seeded too
        with open(os.path.join(root, "data", "profile.json"), encoding="utf-8") as fh:
            prof = fh.read()
        with open(os.path.join(tmp_dir, "profile.json"), "w", encoding="utf-8") as fh:
            fh.write(prof)
        data_dir = tmp_dir
    store = Store(data_dir)
    rec = run_hunt(store, full=True, auto_draft=not args.no_draft, progress=lambda s: print("•", s))
    print(json.dumps({k: rec.get(k) for k in ("status", "stats", "sources", "drafts_created", "llm_mode", "error")}, ensure_ascii=False, indent=2))
    if args.export_seed:
        out = export_seed(store, os.path.join(root, "data", "seed_opportunities.json"))
        print("seed:", out["count"], "->", os.path.join(root, "data", "seed_opportunities.json"))
