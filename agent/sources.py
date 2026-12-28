"""Live sources for Hound: Condor Nest (LatAm), Superteam Earn (global), Solana Hackathons."""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import json
import os
import re
import time

from .util import (
    clean,
    find_json_ld,
    http_get,
    http_json,
    now_utc,
    parse_human_deadline,
    parse_iso,
    strip_tags,
)

CONDOR_URL = "https://condor-nest.lat/"
SUPERTEAM_API = "https://earn.superteam.fun/api/listings?status=open"
SUPERTEAM_LISTING = "https://earn.superteam.fun/listing/{slug}/"
SOLANA_HACKATHONS = "https://hackathons.solana.com/hackathons"
SOLANA_HACKATHON = "https://hackathons.solana.com/hackathons/{slug}"

DETAIL_TTL = 12 * 3600  # seconds


def _load_cache(path: str | None) -> dict:
    if path and os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            return {}
    return {}


def _save_cache(path: str | None, cache: dict) -> None:
    if not path:
        return
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cache, fh, ensure_ascii=False)
    os.replace(tmp, path)


def _cached_detail(url: str, cache: dict, fetcher, ttl: float = DETAIL_TTL):
    entry = cache.get(url)
    now = time.time()
    if entry and now - entry.get("_at", 0) < ttl and not (isinstance(entry.get("data"), dict) and entry["data"].get("_error")):
        return entry.get("data")
    data = fetcher(url)
    if not (isinstance(data, dict) and data.get("_error")):
        cache[url] = {"_at": now, "data": data}
    return data


# ---------------------------------------------------------------------------
# Condor Nest — LatAm curated opportunities (hackathons, bounties, grants)
# ---------------------------------------------------------------------------

def parse_condor_detail(html_text: str) -> dict:
    out: dict = {}
    for doc in find_json_ld(html_text):
        graph = doc.get("@graph", [doc]) if isinstance(doc, dict) else doc
        if isinstance(graph, dict):
            graph = [graph]
        for node in graph or []:
            if not isinstance(node, dict):
                continue
            if node.get("@type") in ("Event", "EducationEvent") or "startDate" in node:
                out["description"] = clean(node.get("description", ""))
                out["start"] = node.get("startDate")
                out["end"] = node.get("endDate")
                loc = node.get("location") or {}
                if isinstance(loc, dict):
                    out["official_url"] = loc.get("url")
                    out["mode"] = "virtual" if loc.get("@type") == "VirtualLocation" else loc.get("name")
                org = node.get("organizer") or {}
                if isinstance(org, dict):
                    out["organizer"] = clean(org.get("name", ""))
    text = strip_tags(html_text)
    low = text.lower()
    if "argentina incluida" in low or "abierto a participantes de todo el mundo" in low or "abierto a todo el mundo" in low:
        out["eligibility_hint"] = "open"
    elif "solo abierto a" in low or "solo para personas" in low or "solo para residentes" in low:
        m = re.search(r"(solo (?:abierto|para)[^.]{0,80})", text, re.I)
        out["eligibility_hint"] = "regional"
        out["eligibility_text"] = clean(m.group(1)) if m else "solo para una región"
    elif "con requisitos" in low:
        out["eligibility_hint"] = "check"
    # Prefer the full prose description if JSON-LD did not include one.
    if not out.get("description"):
        m = re.search(r"En pocas palabras\s*(.{20,400}?)(?:Datos clave|Cierra|Pozo)", text)
        if m:
            out["description"] = clean(m.group(1))
    return out


def _parse_prize_text(raw: str) -> tuple[str, float | None, str]:
    """Return (display text, USD value when the prize is a stablecoin/fiat, token).

    Handles Spanish thousands ("USD 3.000"), prefixes/suffixes ("1er premio USD 1.000",
    "5.000 USDC ≈ USD 5.000") and ignores obviously non-dollar tokens (G$, NOID, EUR).
    """
    s = clean(raw)
    s = re.sub(r"^Pozo\s*", "", s)
    if not s or "sin monto" in s.lower() or "sin premio" in s.lower():
        return s, None, ""
    if re.search(r"NOID", s, re.I):
        return s, None, "NOID"
    if re.search(r"G\$", s):
        return s, None, "G$"
    if re.search(r"€|EUR\b", s):
        return s, None, "EUR"
    stable_tokens = {"USD", "USDC", "USDG", "USDT"}
    best_usd: float | None = None
    best_token = ""
    for m in re.finditer(r"(USD|USDC|USDG|USDT|US\$|EUR|\$)?\s*([0-9][0-9.,]*)\s*(USDC|USDG|USDT|USD|EUR)?", s, re.I):
        prefix, num, suffix = m.group(1), m.group(2), m.group(3)
        token = (suffix or prefix or "").upper().replace("US$", "USD")
        if token == "$":
            token = "USD"
        if not token and "$" in s:
            token = "USD"
        if token and token not in stable_tokens and token != "$":
            continue
        # Skip the ordinal "1" in "1er premio" (not a money amount by itself).
        end = m.end()
        if end < len(s) and s[end:end + 2].lower() == "er":
            continue
        # Normalize Spanish/English thousands.
        if re.match(r"^\d{1,3}(\.\d{3})+(,\d+)?$", num):
            num = num.replace(".", "").replace(",", ".")
        elif re.match(r"^\d{1,3}(,\d{3})+(\.\d+)?$", num):
            num = num.replace(",", "")
        else:
            num = num.replace(",", ".")
        try:
            val = float(num)
        except ValueError:
            continue
        if token in stable_tokens or (not token and "$" in s):
            if best_usd is None or val > best_usd:
                best_usd = val
                best_token = token if token in stable_tokens else "USD"
        elif best_usd is None:
            best_token = token
    if best_usd is None:
        # Unknown currency (e.g. "G$" already handled, "SOL"): return the currency if visible.
        m_tok = re.search(r"\b([A-Z]{2,5})\b", s)
        return s, None, (m_tok.group(1) if m_tok else "")
    return s, best_usd, best_token


def parse_condor_list(html_text: str) -> list[dict]:
    items: list[dict] = []
    articles = re.findall(r"<article\b[\s\S]*?</article>", html_text)
    for art in articles:
        m_slug = re.search(r'data-cn-card="([^"]+)"', art)
        if not m_slug:
            continue
        slug = m_slug.group(1)
        m_title = re.search(r'data-cn-card="' + re.escape(slug) + r'"[^>]*>(.*?)</a>', art, re.S)
        title = clean(strip_tags(m_title.group(1))) if m_title else slug
        m_type = re.search(r'<span class="badge[^"]*"[^>]*>([^<]+)</span>', art)
        kind = clean(m_type.group(1)).lower() if m_type else "hackathon"
        m_sponsor = re.search(r'<span class="basis-full">([^<]+)</span>', art)
        sponsor = clean(m_sponsor.group(1)) if m_sponsor else ""
        m_prize = re.search(r'<p class="font-mono tabular text-xl">([\s\S]*?)</p>', art)
        prize_raw = strip_tags(m_prize.group(1)) if m_prize else ""
        prize_raw = re.sub(r"^Pozo\s*", "", prize_raw)
        m_dt = re.search(r'<time[^>]*dateTime="([^"]+)"', art)
        deadline = None
        if m_dt:
            deadline = parse_iso(m_dt.group(1))
        text = strip_tags(art)
        if deadline is None:
            m_close = re.search(r"(Cierra(?:\s+el)?\s+[^·]{3,80}?)(?:·|$)", text)
            if m_close:
                deadline = parse_human_deadline(m_close.group(1))
        m_subs = re.search(r"([\d.,]+)\s+envíos", text)
        subs = None
        if m_subs:
            try:
                subs = int(m_subs.group(1).replace(".", "").replace(",", ""))
            except ValueError:
                subs = None
        tags = [clean(t) for t in re.findall(r'<span class="inline-flex min-h-6[^>]*>([^<]+)</span>', art)]
        mode = "virtual" if any("virtual" in t.lower() for t in tags) else "in-person"
        elig_tag = next((t for t in tags if any(k in t.lower() for k in ("abierto", "requisitos", "confirmar"))), "")
        items.append({
            "id": f"condor:{slug}",
            "source": "condornest",
            "source_label": "Condor Nest",
            "slug": slug,
            "title": title,
            "url": f"https://condor-nest.lat/o/{slug}",
            "detail_url": f"https://condor-nest.lat/o/{slug}",
            "sponsor": sponsor,
            "kind": kind if kind in ("hackathon", "bounty", "grant", "project") else "hackathon",
            "prize_text": prize_raw,
            "prize_usd": _parse_prize_text(prize_raw)[1],
            "prize_token": _parse_prize_text(prize_raw)[2],
            "deadline": deadline.isoformat() if deadline else None,
            "closes_text": "",
            "submissions": subs,
            "tags": [t for t in tags if not any(k in t.lower() for k in ("virtual", "presencial", "abierto", "requisitos", "confirmar"))],
            "mode": mode,
            "eligibility_tag": elig_tag,
            "requirements": "",
        })
    return items


def fetch_condornest(cache_path: str | None = None, full: bool = False) -> dict:
    cache = _load_cache(cache_path)
    errors: list[str] = []
    items: list[dict] = []
    try:
        html_text = http_get(CONDOR_URL)
        items = parse_condor_list(html_text)
    except Exception as exc:  # noqa: BLE001
        return {"items": [], "errors": [f"condor list: {exc}"], "meta": {}}

    def detail(url: str):
        try:
            return parse_condor_detail(http_get(url, timeout=15))
        except Exception as exc:  # noqa: BLE001
            return {"_error": str(exc)}

    urls = [it["detail_url"] for it in items]
    by_url: dict[str, dict] = {}
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futs = {pool.submit(_cached_detail, u, cache, detail, 0 if full else DETAIL_TTL): u for u in urls}
        for fut in cf.as_completed(futs):
            u = futs[fut]
            try:
                by_url[u] = fut.result() or {}
            except Exception as exc:  # noqa: BLE001
                by_url[u] = {"_error": str(exc)}

    for it in items:
        d = by_url.get(it["detail_url"], {})
        if d.get("_error"):
            errors.append(f"condor detail {it['slug']}: {d['_error']}")
            it["detail_error"] = True
        desc = d.get("description") or ""
        if desc:
            it["requirements"] = clean(desc, 700)
        if d.get("official_url"):
            it["official_url"] = d["official_url"]
        if not it.get("deadline") and d.get("end"):
            it["deadline"] = parse_iso(d["end"]).isoformat() if parse_iso(d["end"]) else None
        hint = d.get("eligibility_hint")
        if hint == "open" or (it.get("eligibility_tag") or "").lower().startswith("abierto"):
            it["eligibility"] = "open"
            it["eligibility_note"] = "Open to participants worldwide"
        elif hint == "regional":
            it["eligibility"] = "regional"
            it["eligibility_note"] = "Regional-only listing — check the source"
        else:
            it["eligibility"] = "unknown"
            it["eligibility_note"] = "Listing page fetch failed — verify eligibility" if d.get("_error") else "Requirements: check the source"

    _save_cache(cache_path, cache)
    return {"items": items, "errors": errors, "meta": {"count": len(items)}}


# ---------------------------------------------------------------------------
# Superteam Earn — global listings API + listing pages for regional rules
# ---------------------------------------------------------------------------

def parse_superteam_detail(html_text: str) -> dict:
    text = strip_tags(html_text)
    out: dict = {}
    m = re.search(r"This listing is only open for people in\s+([A-Za-zÀ-ÿ ,.&'-]{2,70})", text, re.I)
    if m:
        raw = clean(m.group(1)).strip(" .")
        raw = re.split(r"\b(?:SKILLS(?: NEEDED)?|CONTACT|REGIONAL LISTING|Prizes Details|Syncing|REMAINING|Submit Now|RELATED)\b", raw)[0].strip(" .")
        raw = " ".join(raw.split()[:5])
        out["regional_country"] = raw or "a restricted region"
    elif re.search(r"REGIONAL LISTING", text, re.I):
        out["regional_country"] = "a restricted region"
    # Description: grab the About section if present.
    m2 = re.search(r"About (?:the|this) (?:Bounty|Project|Grant)\s*(.{40,900}?)(?:Prizes|Eligibility|What to submit|Rules|$)", text)
    if m2:
        out["description"] = clean(m2.group(1))
    else:
        m3 = re.search(r'<meta[^>]+(?:name|property)="(?:description|og:description)"[^>]+content="([^"]+)"', html_text)
        if m3:
            out["description"] = clean(m3.group(1))
    out["restricted_text"] = "REGIONAL LISTING" in text.upper()
    if not out.get("regional_country"):
        m_reg = re.search(r'"region"\s*:\s*"([^"]+)"', html_text)
        if m_reg:
            reg = clean(m_reg.group(1))
            if reg and reg.lower() not in ("global", "worldwide", "all", "null"):
                out["regional_country"] = reg
    if not out.get("regional_country"):
        m_ctry = re.search(r'"addressCountry"\s*:\s*"([^"]+)"', html_text)
        if m_ctry and out.get("restricted_text"):
            out["regional_country"] = clean(m_ctry.group(1))
    return out


def _st_eligibility(detail: dict) -> tuple[str, str]:
    country = (detail.get("regional_country") or "").strip()
    if not country:
        return "open", "Global listing (no regional restriction found)"
    low = country.lower()
    if any(k in low for k in ("argentina", "latin america", "latam", "south america", "worldwide", "global", "anywhere")):
        return "open", f"Regional listing for {country} (you are eligible)"
    return "regional", f"Only open for people in {country}"


def _parse_superteam_item(raw: dict) -> dict:
    slug = raw.get("slug") or raw.get("id")
    token = (raw.get("token") or "").upper()
    amount = raw.get("rewardAmount")
    usd = float(amount) if isinstance(amount, (int, float)) and token in ("USDC", "USDG", "USDT", "USD") else None
    sponsor = (raw.get("sponsor") or {}).get("name") or ""
    prize_text = ""
    if amount:
        try:
            prize_text = f"{int(amount):,} {token}" if float(amount).is_integer() else f"{amount} {token}"
        except Exception:
            prize_text = f"{amount} {token}"
    deadline = parse_iso(raw.get("deadline"))
    return {
        "id": f"superteam:{slug}",
        "source": "superteam",
        "source_label": "Superteam Earn",
        "slug": slug,
        "title": clean(raw.get("title", "")),
        "url": SUPERTEAM_LISTING.format(slug=slug),
        "detail_url": SUPERTEAM_LISTING.format(slug=slug),
        "sponsor": sponsor,
        "kind": (raw.get("type") or "bounty").lower(),
        "prize_text": prize_text,
        "prize_usd": usd,
        "prize_token": token,
        "deadline": deadline.isoformat() if deadline else None,
        "closes_text": "",
        "submissions": (raw.get("_count") or {}).get("Submission"),
        "tags": [],
        "mode": "virtual",
        "eligibility_tag": "",
        "requirements": "",
        "agent_access": raw.get("agentAccess"),
        "featured": bool(raw.get("isFeatured")),
    }


def fetch_superteam(cache_path: str | None = None, full: bool = False) -> dict:
    cache = _load_cache(cache_path)
    errors: list[str] = []
    try:
        raw_items = http_json(SUPERTEAM_API)
        if not isinstance(raw_items, list):
            raise ValueError("unexpected API response")
    except Exception as exc:  # noqa: BLE001
        return {"items": [], "errors": [f"superteam list: {exc}"], "meta": {}}
    items = [_parse_superteam_item(r) for r in raw_items]

    def detail(url: str):
        try:
            return parse_superteam_detail(http_get(url, timeout=15))
        except Exception as exc:  # noqa: BLE001
            return {"_error": str(exc)}

    by_url: dict[str, dict] = {}
    with cf.ThreadPoolExecutor(max_workers=2) as pool:
        futs = {pool.submit(_cached_detail, it["detail_url"], cache, detail, 0 if full else DETAIL_TTL): it["detail_url"] for it in items}
        for fut in cf.as_completed(futs):
            u = futs[fut]
            try:
                by_url[u] = fut.result() or {}
            except Exception as exc:  # noqa: BLE001
                by_url[u] = {"_error": str(exc)}

    for it in items:
        d = by_url.get(it["detail_url"], {})
        if d.get("_error"):
            errors.append(f"superteam detail {it['slug']}: {d['_error']}")
            it["detail_error"] = True
            it["eligibility"] = "unknown"
            it["eligibility_note"] = "Listing page fetch failed — verify eligibility"
            continue
        if d.get("description"):
            it["requirements"] = clean(d["description"], 700)
        elig, note = _st_eligibility(d)
        it["eligibility"] = elig
        it["eligibility_note"] = note
        if elig == "regional":
            it["regional_country"] = d.get("regional_country")
        if it.get("requirements") and not it.get("sponsor"):
            it["sponsor"] = ""
    _save_cache(cache_path, cache)
    return {"items": items, "errors": errors, "meta": {"count": len(items)}}


# ---------------------------------------------------------------------------
# Solana Hackathons — hackathons.solana.com
# ---------------------------------------------------------------------------

def parse_solana_list(html_text: str) -> list[dict]:
    items: list[dict] = []
    for art in re.findall(r"<article\b[\s\S]*?</article>", html_text):
        m = re.search(r'href="/hackathons/([^"/]+)"[^>]*>([\s\S]*?)</a>', art)
        if not m:
            continue
        slug, title = m.group(1), clean(strip_tags(m.group(2)))
        if not title or slug.endswith("-add-bounty"):
            continue
        status_m = re.search(r'<span class="text-badge[^>]*>([^<]+)</span>', art)
        status = clean(status_m.group(1)).upper() if status_m else ""
        text = strip_tags(art)
        m_desc = re.search(r'<p class="line-clamp-3[^>]*>([\s\S]*?)</p>', art)
        desc = clean(strip_tags(m_desc.group(1))) if m_desc else ""
        m_prize = re.search(r'<span class="text-prize[^>]*>([^<]+)</span>', art)
        prize = clean(m_prize.group(1)) if m_prize else ""
        m_date = re.search(r'<p class="text-body">([^<]+)</p>', art)
        date_text = clean(m_date.group(1)) if m_date else ""
        items.append({
            "id": f"solana:{slug}",
            "source": "solana",
            "source_label": "Solana Hackathons",
            "slug": slug,
            "title": title,
            "url": f"https://hackathons.solana.com/hackathons/{slug}",
            "detail_url": SOLANA_HACKATHON.format(slug=slug),
            "sponsor": "Solana Foundation",
            "kind": "hackathon",
            "prize_text": prize,
            "prize_usd": _parse_prize_text(prize)[1] if prize not in ("$0", "$0 ") else 0.0,
            "prize_token": "USD" if prize.startswith("$") else "",
            "deadline": None,
            "closes_text": date_text,
            "submissions": None,
            "tags": [status.title()] if status else [],
            "mode": "virtual",
            "status_raw": status,
            "eligibility_tag": "",
            "requirements": desc,
        })
    return items


def parse_solana_detail(html_text: str) -> dict:
    text = strip_tags(html_text)
    out: dict = {}
    m = re.search(r"Prize pool\s*\$([\d,]+)", text)
    if m:
        try:
            out["prize_usd"] = float(m.group(1).replace(",", ""))
        except ValueError:
            pass
    m = re.search(r"Registered\s+([\d,]+)", text)
    if m:
        out["registered"] = int(m.group(1).replace(",", ""))
    m = re.search(r"Submissions\s+([\d,]+)", text)
    if m:
        out["submissions"] = int(m.group(1).replace(",", ""))
    m = re.search(r"Submissions close:\s*([A-Za-z]+day,?\s+\d{1,2}\s+[A-Za-z]+(?:,?\s+\d{4})?(?:,?\s+\d{1,2}:\d{2}\s*(?:am|pm)?\s*(?:ET|EST|EDT|PT|PST|PDT)?)?)", text)
    if m:
        d = parse_human_deadline(m.group(1))
        if d:
            out["deadline"] = d.isoformat()
            out["closes_text"] = clean(m.group(1))
    else:
        m = re.search(r"Deadline\s+([A-Za-z]{3}\s+\d{1,2},\s+\d{4})", text)
        if m:
            d = parse_human_deadline(m.group(1))
            if d:
                out["deadline"] = d.isoformat()
                out["closes_text"] = clean(m.group(1))
    m = re.search(r"(Solana is going post-quantum\.[^\n]{0,300}|[^\n]{20,300})", text)
    # Description: use the block between title and "How to win" when possible.
    m2 = re.search(r"All hackathons\s+(?:SCHEDULED|COMPLETED|SEEKING SPONSORS)?\s*#?\s*\S*\s*(.{40,600}?)\s*(?:How to win|Sponsor Prize pool|Schedule)", text)
    if m2:
        out["description"] = clean(m2.group(1))
    m3 = re.search(r"(Read the plan[^\n]{0,200})", text)
    if m3:
        out.setdefault("description", clean(m3.group(1)))
    if re.search(r"Individuals and teams|Open worldwide|worldwide", text, re.I):
        out["eligibility"] = "open"
        out["eligibility_note"] = "Individuals and teams, open worldwide"
    else:
        out["eligibility"] = "open"
        out["eligibility_note"] = "Open call from the Solana Foundation"
    out["text_excerpt"] = text[:4000]
    return out


def fetch_solana_hackathons(cache_path: str | None = None, full: bool = False) -> dict:
    cache = _load_cache(cache_path)
    errors: list[str] = []
    try:
        items = [it for it in parse_solana_list(http_get(SOLANA_HACKATHONS)) if it.get("status_raw") != "COMPLETED"]
    except Exception as exc:  # noqa: BLE001
        return {"items": [], "errors": [f"solana list: {exc}"], "meta": {}}

    def detail(url: str):
        try:
            return parse_solana_detail(http_get(url, timeout=15))
        except Exception as exc:  # noqa: BLE001
            return {"_error": str(exc)}

    by_url: dict[str, dict] = {}
    with cf.ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(_cached_detail, it["detail_url"], cache, detail, 0 if full else DETAIL_TTL): it["detail_url"] for it in items}
        for fut in cf.as_completed(futs):
            u = futs[fut]
            try:
                by_url[u] = fut.result() or {}
            except Exception as exc:  # noqa: BLE001
                by_url[u] = {"_error": str(exc)}

    for it in items:
        d = by_url.get(it["detail_url"], {})
        if d.get("_error"):
            errors.append(f"solana detail {it['slug']}: {d['_error']}")
        if d.get("description"):
            it["requirements"] = clean(d["description"], 700)
        if d.get("prize_usd") is not None:
            it["prize_usd"] = d["prize_usd"]
            it["prize_text"] = f"${int(d['prize_usd']):,}" if d["prize_usd"] else "$0 (prizes TBA)"
        if d.get("deadline"):
            it["deadline"] = d["deadline"]
        if d.get("closes_text"):
            it["closes_text"] = d["closes_text"]
        if d.get("submissions") is not None:
            it["submissions"] = d["submissions"]
        if d.get("registered") is not None:
            it["registered"] = d["registered"]
        it["eligibility"] = d.get("eligibility", "open")
        it["eligibility_note"] = d.get("eligibility_note", "Open worldwide")
        it["deadline_text"] = it.get("closes_text") or ""
    _save_cache(cache_path, cache)
    return {"items": items, "errors": errors, "meta": {"count": len(items)}}


def fetch_all(cache_path: str | None = None, full: bool = False) -> dict:
    """Fetch all sources in parallel. Returns {items, errors, sources}."""
    sources = {
        "condornest": lambda: fetch_condornest(cache_path, full),
        "superteam": lambda: fetch_superteam(cache_path, full),
        "solana": lambda: fetch_solana_hackathons(cache_path, full),
    }
    result = {"items": [], "errors": [], "sources": {}}
    with cf.ThreadPoolExecutor(max_workers=3) as pool:
        futs = {pool.submit(fn): name for name, fn in sources.items()}
        for fut in cf.as_completed(futs):
            name = futs[fut]
            try:
                res = fut.result()
            except Exception as exc:  # noqa: BLE001
                res = {"items": [], "errors": [str(exc)], "meta": {}}
            result["sources"][name] = {"count": len(res.get("items", [])), "errors": res.get("errors", []), "meta": res.get("meta", {})}
            result["errors"].extend(res.get("errors", []))
            result["items"].extend(res.get("items", []))
    return result
