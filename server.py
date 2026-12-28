#!/usr/bin/env python3
"""Cazador — a personal opportunity agent that lives on a Fly.io Sprite.

Zero third-party dependencies: Python 3 stdlib only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import mimetypes
import os
import re
import sys
import threading
import time
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from agent import connectors  # noqa: E402
from agent.briefing import briefing_markdown, compute_stats, is_active, sorted_opportunities  # noqa: E402
from agent.chat import handle_chat  # noqa: E402
from agent.drafting import generate_draft  # noqa: E402
from agent.hunt import run_hunt, start_hunt_async  # noqa: E402
from agent.scoring import apply_status_feedback, recompute_scores  # noqa: E402
from agent.store import Store  # noqa: E402
from agent.util import ART, iso, now_utc  # noqa: E402

PUBLIC_DIR = os.path.join(ROOT, "public")
VERSION = "1.0.0"
ALLOWED_STATUS = {"new", "shortlist", "drafting", "applied", "won", "lost", "skipped"}


def _public_state(store: Store, light: bool = False) -> dict:
    db = store.snapshot()
    now = now_utc()
    opps = db.get("opportunities", {})
    ordered = sorted_opportunities(opps, now, include_inactive=True)
    meta = db.get("meta", {})
    resp = {
        "now": iso(now),
        "version": VERSION,
        "profile": db.get("profile", {}),
        "opportunities": ordered,
        "stats": compute_stats(opps, now),
        "meta": {
            "last_hunt": meta.get("last_hunt"),
            "hunt_running": bool(meta.get("hunt_running")),
            "hunt_progress": meta.get("hunt_progress") or [],
            "last_hunt_error": meta.get("last_hunt_error"),
            "seeded_at": meta.get("seeded_at"),
            "last_fetch": meta.get("last_fetch"),
        },
        "runs": (db.get("runs") or [])[-10:][::-1],
        "chat": (db.get("chat") or [])[-24:],
        "settings": db.get("settings", {}),
        "calls": (db.get("calls") or [])[-30:][::-1],
    }
    if light:
        return resp
    resp["connectors"] = connectors.public_status(store)
    resp["selfcheck"] = connectors.security_selfcheck(store, ROOT)
    resp["briefing"] = {"en": briefing_markdown(store, "en"), "es": briefing_markdown(store, "es")}
    return resp


def _apply_profile_update(store: Store, body: dict) -> dict:
    allowed = {
        "name", "display_name", "location", "timezone", "headline", "skills", "focus", "avoid",
        "languages", "hours_per_week", "min_prize_usd", "remote_only", "github", "notes", "projects",
    }

    def _to_list(v):
        if isinstance(v, list):
            return [str(x).strip() for x in v if str(x).strip()]
        if isinstance(v, str):
            return [x.strip() for x in re.split(r"[,\n;]+", v) if x.strip()]
        return []

    def _do(data):
        prof = data.setdefault("profile", {})
        for k in allowed:
            if k not in body:
                continue
            v = body[k]
            if k in ("skills", "focus", "avoid", "languages"):
                prof[k] = _to_list(v)
            elif k in ("hours_per_week", "min_prize_usd"):
                try:
                    prof[k] = float(v)
                except (TypeError, ValueError):
                    pass
            elif k == "remote_only":
                prof[k] = bool(v)
            elif k == "projects":
                projects = []
                for p in v if isinstance(v, list) else []:
                    if isinstance(p, dict) and (p.get("name") or p.get("one_liner")):
                        projects.append({
                            "name": str(p.get("name", ""))[:80],
                            "url": str(p.get("url", ""))[:300],
                            "one_liner": str(p.get("one_liner", ""))[:500],
                            "tags": _to_list(p.get("tags")),
                        })
                prof["projects"] = projects[:12]
            else:
                prof[k] = str(v)[:1200] if isinstance(v, str) else v
        recompute_scores(data, now_utc())
        return prof
    prof = store.mutate(_do)
    return {"profile": prof, "stats": compute_stats(store.opportunities(), now_utc())}


def _publish_draft(store: Store, oid: str, lang: str | None) -> dict:
    db = store.snapshot()
    opp = db.get("opportunities", {}).get(oid)
    if not opp:
        raise KeyError("opportunity not found")
    draft = opp.get("draft")
    if not draft or (lang and draft.get("lang") != lang):
        draft = generate_draft(store, opp, db.get("profile", {}), lang or (draft or {}).get("lang") or "en")

        def _save_draft(data):
            t = data["opportunities"].get(oid)
            if t is not None:
                t["draft"] = draft
        store.mutate(_save_draft)
    title = f"[Cazador] Draft — {opp.get('title')}"
    body = (
        f"{draft['text']}\n\n---\n"
        f"_Draft generated by Cazador ({draft.get('provider')}, {draft.get('lang')}) on a Fly.io Sprite. "
        f"Source: {opp.get('url')}_\n"
    )
    result = connectors.github_publish_issue(store, title, body)
    published = {"url": result["url"], "number": result.get("number"), "repo": result.get("repo"), "at": time.time(), "lang": draft.get("lang"), "created_repo": result.get("created_repo", False)}

    def _save_pub(data):
        t = data["opportunities"].get(oid)
        if t is not None:
            t["published"] = published
            t["draft"] = draft
            if (t.get("status") or "new") in ("new", "shortlist", "drafting"):
                t["status"] = "drafting"
    store.mutate(_save_pub)
    return {"published": published, "draft": draft}


def _publish_briefing(store: Store, lang: str = "en") -> dict:
    lang = "es" if lang == "es" else "en"
    md = briefing_markdown(store, lang)
    label = dt.datetime.now(ART).strftime("%d %b %Y")
    title = f"[Cazador] Hunt report — {label}" if lang == "en" else f"[Cazador] Parte de caza — {label}"
    result = connectors.github_publish_issue(store, title, md)
    return {"url": result["url"], "number": result.get("number"), "repo": result.get("repo"), "lang": lang}


class Handler(BaseHTTPRequestHandler):
    server_version = "Cazador/1.0"
    store: Store = None  # set in main
    protocol_version = "HTTP/1.1"

    # -- helpers -----------------------------------------------------------
    def log_message(self, fmt, *args):  # noqa: A003
        sys.stderr.write("[http] %s - %s\n" % (self.address_string(), fmt % args))

    def _send(self, status: int, body: bytes, ctype: str, extra: dict | None = None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, status: int, payload):
        self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _read_json(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length > 64 * 1024 * 4:
            raise ValueError("body too large")
        raw = self.rfile.read(length) if length else b"{}"
        if not raw.strip():
            return {}
        return json.loads(raw.decode("utf-8"))

    def _static(self, rel: str):
        rel = urllib.parse.unquote(rel)
        if rel in ("", "/"):
            rel = "index.html"
        rel = rel.lstrip("/")
        path = os.path.normpath(os.path.join(PUBLIC_DIR, rel))
        if not path.startswith(PUBLIC_DIR + os.sep) and path != PUBLIC_DIR:
            return self._send(403, b"forbidden", "text/plain")
        if not os.path.isfile(path):
            # SPA fallback for non-file paths
            if "." not in os.path.basename(rel):
                path = os.path.join(PUBLIC_DIR, "index.html")
            else:
                return self._send(404, b"not found", "text/plain")
        ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json", "image/svg+xml"):
            ctype += "; charset=utf-8"
        with open(path, "rb") as fh:
            data = fh.read()
        self._send(200, data, ctype)

    # -- routing -----------------------------------------------------------
    def do_GET(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        try:
            if path == "/api/health":
                return self._json(200, {"ok": True, "version": VERSION, "time": iso(now_utc()), "on_sprite": os.path.exists("/.fly")})
            if path == "/api/state":
                return self._json(200, _public_state(self.store))
            if path == "/api/connectors":
                return self._json(200, {
                    "connectors": connectors.public_status(self.store),
                    "selfcheck": connectors.security_selfcheck(self.store, ROOT),
                    "calls": (self.store.snapshot().get("calls") or [])[-40:][::-1],
                })
            if path == "/api/briefing":
                lang = (urllib.parse.parse_qs(parsed.query).get("lang") or ["en"])[0]
                return self._json(200, {"lang": lang, "markdown": briefing_markdown(self.store, lang)})
            if path.startswith("/api/"):
                return self._json(404, {"error": "unknown endpoint"})
            return self._static(path)
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            return self._json(500, {"error": "server error", "detail": str(exc)[:200]})

    def do_HEAD(self):  # noqa: N802
        return self.do_GET()

    def do_POST(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        try:
            body = self._read_json()
        except Exception as exc:  # noqa: BLE001
            return self._json(400, {"error": f"bad json: {exc}"})
        try:
            if path == "/api/hunt":
                started = start_hunt_async(self.store, full=bool(body.get("full")), llm=True)
                return self._json(202 if started else 200, {"started": started, "running": True})
            if path == "/api/profile":
                return self._json(200, _apply_profile_update(self.store, body))
            if path == "/api/settings":
                patch = {k: body[k] for k in ("llm_enabled", "llm_model", "github_repo") if k in body}

                def _save(data):
                    for k, v in patch.items():
                        if k == "llm_enabled":
                            data["settings"][k] = bool(v)
                        elif k == "llm_model":
                            data["settings"][k] = str(v)[:120] or "google/gemini-2.5-flash"
                        else:
                            data["settings"][k] = str(v)[:120]
                self.store.mutate(_save)
                return self._json(200, {"settings": self.store.settings()})
            if path == "/api/briefing/publish":
                try:
                    res = _publish_briefing(self.store, str(body.get("lang") or "en"))
                    return self._json(200, res)
                except Exception as exc:  # noqa: BLE001
                    return self._json(502, {"error": str(exc)[:300]})
            if path == "/api/chat":
                res = handle_chat(self.store, str(body.get("message") or ""), str(body.get("lang") or "en"))
                return self._json(200, res)
            if path == "/api/chat/clear":
                def _clear(data):
                    data["chat"] = []
                self.store.mutate(_clear)
                return self._json(200, {"ok": True})
            m = re.match(r"^/api/opportunities/([^/]+)/(status|note|draft|publish)$", path)
            if m:
                oid = urllib.parse.unquote(m.group(1))
                action = m.group(2)
                return self._opportunity_action(oid, action, body)
            return self._json(404, {"error": "unknown endpoint"})
        except KeyError as exc:
            return self._json(404, {"error": str(exc)})
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            return self._json(500, {"error": "server error", "detail": str(exc)[:250]})

    def _opportunity_action(self, oid: str, action: str, body: dict):
        if action in ("status", "note"):
            db = self.store.snapshot()
            opp = db.get("opportunities", {}).get(oid)
            if not opp:
                return self._json(404, {"error": "opportunity not found"})
            if action == "status":
                status = str(body.get("status") or "")
                if status not in ALLOWED_STATUS:
                    return self._json(400, {"error": f"invalid status; allowed: {sorted(ALLOWED_STATUS)}"})

                def _do(data):
                    t = data["opportunities"][oid]
                    old = t.get("status")
                    t["status"] = status
                    t["status_changed_at"] = time.time()
                    if "note" in body:
                        t["note"] = str(body["note"])[:2000]
                    apply_status_feedback(data.setdefault("profile", {}), t, old, status)
                    recompute_scores(data, now_utc())
                    return t
                t = self.store.mutate(_do)
                return self._json(200, {"opportunity": t, "stats": compute_stats(self.store.opportunities(), now_utc())})
            def _note(data):
                t = data["opportunities"][oid]
                t["note"] = str(body.get("note") or "")[:2000]
                return t
            t = self.store.mutate(_note)
            return self._json(200, {"opportunity": t})
        if action == "draft":
            db = self.store.snapshot()
            opp = db.get("opportunities", {}).get(oid)
            if not opp:
                return self._json(404, {"error": "opportunity not found"})
            lang = "es" if body.get("lang") == "es" else "en"
            manual_text = body.get("text")
            if isinstance(manual_text, str) and manual_text.strip():
                draft = {"lang": lang, "text": manual_text, "provider": "manual", "created_at": time.time()}
            else:
                draft = generate_draft(self.store, opp, db.get("profile", {}), lang)

            def _save(data):
                t = data["opportunities"][oid]
                t["draft"] = draft
                t["draft_history"] = (t.get("draft_history") or [])[-5:] + [{"lang": draft["lang"], "provider": draft["provider"], "created_at": draft["created_at"]}]
                if (t.get("status") or "new") in ("new", "shortlist"):
                    t["status"] = "drafting"
                return t
            t = self.store.mutate(_save)
            return self._json(200, {"draft": draft, "opportunity": t})
        if action == "publish":
            lang = body.get("lang")
            try:
                res = _publish_draft(self.store, oid, lang)
                return self._json(200, res)
            except KeyError:
                return self._json(404, {"error": "opportunity not found"})
            except Exception as exc:  # noqa: BLE001
                return self._json(502, {"error": str(exc)[:300]})
        return self._json(404, {"error": "unknown action"})


def _scheduler(store: Store, stop: threading.Event):
    """Server-side safety net: if the Sprite stays awake past 08:00 ART, run the daily hunt."""
    while not stop.wait(45):
        try:
            if os.environ.get("CAZADOR_AUTO_HUNT", "1") == "0":
                continue
            db = store.snapshot()
            if db.get("meta", {}).get("hunt_running"):
                continue
            now_art = dt.datetime.now(ART)
            last = db.get("meta", {}).get("last_hunt") or {}
            last_date = None
            if last.get("finished_at"):
                try:
                    last_date = dt.datetime.fromisoformat(last["finished_at"]).astimezone(ART).date()
                except Exception:  # noqa: BLE001
                    last_date = None
            due = now_art.hour >= 8 and (last_date is None or last_date < now_art.date())
            if due:
                start_hunt_async(store)
        except Exception:  # noqa: BLE001
            traceback.print_exc()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8080")))
    parser.add_argument("--host", default=os.environ.get("HOST", "0.0.0.0"))
    parser.add_argument("--data-dir", default=os.environ.get("CAZADOR_DATA_DIR", os.path.join(ROOT, "data")))
    args = parser.parse_args()

    store = Store(args.data_dir)
    Handler.store = store

    # On wake-up / boot, if today's hunt has not run yet, start it right away (unless disabled).
    auto = os.environ.get("CAZADOR_AUTO_HUNT", "1") != "0"
    if auto and not store.snapshot().get("meta", {}).get("hunt_running"):
        last = store.snapshot().get("meta", {}).get("last_hunt") or {}
        last_date = None
        if last.get("finished_at"):
            try:
                last_date = dt.datetime.fromisoformat(last["finished_at"]).astimezone(ART).date()
            except Exception:  # noqa: BLE001
                last_date = None
        if last_date is None or last_date < dt.datetime.now(ART).date():
            threading.Timer(1.5, lambda: start_hunt_async(store)).start()

    stop = threading.Event()
    threading.Thread(target=_scheduler, args=(store, stop), daemon=True).start()

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    httpd.daemon_threads = True
    print(f"Cazador listening on http://{args.host}:{args.port}  (data: {args.data_dir})", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        httpd.server_close()


if __name__ == "__main__":
    main()
