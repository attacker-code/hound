"""Fit scoring, eligibility guard and lightweight preference learning."""
from __future__ import annotations

import datetime as dt
import re

from .util import UTC, now_utc, parse_iso

TOPIC_KEYWORDS: dict[str, list[str]] = {
    "solana": ["solana", "anchor", "spl token", "litesvm", "devnet", "phantom", "superteam", "solanahackathons"],
    "post-quantum": ["post-quantum", "post quantum", "quantum", "ml-dsa", "falcon", "slh-dsa", "pqc", "q-day"],
    "ai": ["ai", "agent", "agents", "llm", "mcp", "prompt", "automation", "voice", "model", "claude", "openai"],
    "security": ["security", "vulnerability", "exploit", "pentest", "red team", "red-team", "bug bounty", "prompt injection", "threat", "audit", "hacker"],
    "payments": ["payment", "payments", "stablecoin", "usdc", "fintech", "commerce", "credit", "wallet", "checkout", "payroll"],
    "devtools": ["developer", "devtools", "dev tools", "sdk", "cli", "open source", "open-source", "infrastructure", "api"],
    "gaming": ["game", "gaming", "game jam", "godot", "unity", "game jam", "nft", "metaverse", "gameplay"],
    "trading": ["trading engine", "perps", "perpetual", "prediction market", "defi", "yield", "liquidity", "dex", "arbitrage"],
    "other-chain": ["bittensor", "ethereum", "arbitrum", "bnb chain", "stellar", "celo", "avalanche", "pi network", "hyperliquid", "monad", "solana mobile"],
}

FOCUS_BOOST = {
    "solana": 14,
    "post-quantum": 14,
    "ai": 12,
    "security": 12,
    "payments": 8,
    "devtools": 6,
}

AVOID_PENALTY = {
    "gaming": -28,
    "trading": -8,
    "other-chain": -12,
}

ELIGIBLE_REGION_WORDS = ("argentina", "latin america", "latam", "south america", "worldwide", "global", "anywhere")


def norm(text: str | None) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def _haystack(opp: dict) -> str:
    return " ".join(
        str(x)
        for x in [
            opp.get("title", ""),
            opp.get("requirements", ""),
            opp.get("prize_text", ""),
            opp.get("sponsor", ""),
            " ".join(opp.get("tags") or []),
            opp.get("eligibility_note", ""),
        ]
    ).lower()


def detect_topics(opp: dict) -> list[str]:
    hay = _haystack(opp)
    found = []
    for topic, words in TOPIC_KEYWORDS.items():
        if any(w in hay for w in words):
            found.append(topic)
    return found


def raw_days_left(deadline: str | None, now: dt.datetime | None = None) -> float | None:
    d = parse_iso(deadline)
    if not d:
        return None
    now = now or now_utc()
    return (d - now).total_seconds() / 86400.0


def _regional_country_from_text(text: str) -> str | None:
    m = re.search(r"only open for people in\s+([A-Za-zÀ-ÿ ,.&'-]{2,60})", text, re.I)
    if m:
        return m.group(1).strip(" .")
    m = re.search(r"only open to (?:residents|people) (?:of|in)\s+([A-Za-zÀ-ÿ ,.&'-]{2,60})", text, re.I)
    if m:
        return m.group(1).strip(" .")
    m = re.search(r"solo (?:abierto|para) (?:personas|residentes)?\s*(?:de|en)\s+([A-Za-zÀ-ÿ ]{3,40})", text, re.I)
    if m:
        return m.group(1).strip(" .")
    return None


def eligibility_guard(opp: dict, profile: dict, now: dt.datetime | None = None) -> tuple[str, str]:
    """Return (eligibility, note). eligibility is one of open|unknown|regional."""
    if opp.get("eligibility") == "regional":
        note = opp.get("eligibility_note") or "Regional listing"
        country = (opp.get("regional_country") or _regional_country_from_text(note) or note).lower()
        if any(k in country for k in ELIGIBLE_REGION_WORDS):
            return "open", f"Regional listing for {opp.get('regional_country') or country} (you are eligible)"
        return "regional", note
    hay = _haystack(opp)
    country = _regional_country_from_text(opp.get("requirements") or "") or _regional_country_from_text(opp.get("eligibility_note") or "")
    if country:
        low = country.lower()
        if not any(k in low for k in ELIGIBLE_REGION_WORDS):
            return "regional", f"Only open for people in {country}"
    if opp.get("mode") == "in-person":
        loc = norm(opp.get("sponsor", "") + " " + str(opp.get("requirements", "")))
        if "córdoba" in loc or "cordoba" in loc:
            return "open", "Presencial en Córdoba (estás ahí)"
        if "argentina" in loc or "buenos aires" in loc:
            return "open", "Presencial en Argentina"
        if "chile" in loc or "santiago" in loc or "méxico" in loc or "mexico" in loc or "são paulo" in loc:
            return "unknown", "Presencial fuera de Argentina (requiere viaje)"
    if opp.get("eligibility") in ("open", "unknown") and opp.get("eligibility_note"):
        note = opp["eligibility_note"]
        if any(k in note.lower() for k in ("todo el mundo", "worldwide", "global", "argentina", "abierto")):
            return "open", note
    if opp.get("source") == "solana":
        return "open", opp.get("eligibility_note") or "Convocatoria abierta"
    if opp.get("source") == "superteam" and (opp.get("eligibility") == "open"):
        return "open", opp.get("eligibility_note") or "Global listing"
    return "unknown", opp.get("eligibility_note") or "Revisar requisitos"


def _fmt_money(v: float) -> str:
    return f"${v:,.0f}" if float(v).is_integer() else f"${v:,.2f}"


def score_opportunity(opp: dict, profile: dict, now: dt.datetime | None = None) -> dict:
    now = now or now_utc()
    focus = set(profile.get("focus") or [])
    avoid = set(profile.get("avoid") or [])
    weights = profile.get("topic_weights") or {}
    topics = detect_topics(opp)
    reasons: list[dict] = []
    score = 42.0

    elig, elig_note = eligibility_guard(opp, profile, now)
    days = raw_days_left(opp.get("deadline"), now)
    expired = days is not None and days < 0

    # --- topics -----------------------------------------------------------
    topic_points = 0
    for t in topics:
        if t in focus:
            topic_points += FOCUS_BOOST.get(t, 5)
        if t in avoid:
            pen = AVOID_PENALTY.get(t, -15)
            score += pen
            reasons.append({"code": "avoid_topic", "delta": pen, "param": t})
    if topic_points:
        topic_points = min(topic_points, 26)
        score += topic_points
        matched = [t for t in topics if t in focus]
        reasons.append({"code": "focus_match", "delta": topic_points, "param": ", ".join(matched)})

    # --- prize ------------------------------------------------------------
    token = (opp.get("prize_token") or "").upper()
    usd = opp.get("prize_usd")
    if token and token not in ("USD", "USDC", "USDG", "USDT", "") and (usd is None):
        score -= 18
        reasons.append({"code": "illiquid_prize", "delta": -18, "param": token})
    elif token == "NOID":
        score -= 22
        reasons.append({"code": "illiquid_prize", "delta": -22, "param": token})
    if isinstance(usd, (int, float)):
        if usd >= 5000:
            score += 10
            reasons.append({"code": "prize_high", "delta": 10, "param": _fmt_money(usd)})
        elif usd >= 1000:
            score += 6
            reasons.append({"code": "prize_good", "delta": 6, "param": _fmt_money(usd)})
        elif usd >= 250:
            score += 3
            reasons.append({"code": "prize_small", "delta": 3, "param": _fmt_money(usd)})
        elif usd == 0 and opp.get("source") == "solana":
            score += 2
            reasons.append({"code": "prize_tba", "delta": 2})
    elif not token:
        reasons.append({"code": "prize_unknown", "delta": 0})

    # --- deadline ---------------------------------------------------------
    if expired:
        reasons.append({"code": "expired", "delta": 0, "param": str(round(abs(days), 1))})
    elif days is not None:
        if days <= 3:
            score += 12
            reasons.append({"code": "closes_very_soon", "delta": 12, "param": str(max(0, round(days, 1)))})
        elif days <= 7:
            score += 9
            reasons.append({"code": "closes_soon", "delta": 9, "param": str(max(1, round(days)))})
        elif days <= 14:
            score += 5
            reasons.append({"code": "closes_2w", "delta": 5, "param": str(round(days))})
        elif days <= 30:
            score += 2
            reasons.append({"code": "closes_month", "delta": 2, "param": str(round(days))})
    else:
        score -= 3
        reasons.append({"code": "no_deadline", "delta": -3})

    # --- competition ------------------------------------------------------
    subs = opp.get("submissions")
    if (not isinstance(subs, (int, float)) or subs == 0) and opp.get("registered"):
        subs = opp.get("registered")
    if isinstance(subs, (int, float)) and subs > 0:
        if subs <= 10:
            score += 10
            reasons.append({"code": "low_competition", "delta": 10, "param": str(int(subs))})
        elif subs <= 30:
            score += 7
            reasons.append({"code": "low_competition", "delta": 7, "param": str(int(subs))})
        elif subs <= 100:
            score += 3
            reasons.append({"code": "some_competition", "delta": 3, "param": str(int(subs))})
        elif subs <= 300:
            pass
        elif subs <= 1000:
            score -= 9
            reasons.append({"code": "crowded", "delta": -9, "param": str(int(subs))})
        else:
            score -= 16
            reasons.append({"code": "crowded", "delta": -16, "param": str(int(subs))})

    # --- eligibility ------------------------------------------------------
    if elig == "open":
        score += 8
        reasons.append({"code": "eligible", "delta": 8})
    elif elig == "unknown":
        score -= 5
        reasons.append({"code": "eligibility_unknown", "delta": -5})
    else:
        reasons.append({"code": "regional_block", "delta": 0, "param": elig_note})

    # --- requirement red flags -------------------------------------------
    req = norm(opp.get("requirements"))
    title = norm(opp.get("title"))
    if ("production volume" in req or "qualifying volume" in req or "transaction volume" in req) and re.search(r"100[,. ]?000|100k", req):
        score -= 28
        reasons.append({"code": "requires_traction", "delta": -28})
    if "multihopper" in title and ("volume" in req or "route challenge" in title):
        score -= 28
        reasons.append({"code": "requires_traction", "delta": -28})
    if "seeking sponsors" in norm(" ".join(opp.get("tags") or [])):
        score -= 15
        reasons.append({"code": "seeking_sponsors", "delta": -15})
    if re.search(r"kaggle|physical-engineering|research benchmark", req + " " + title):
        score -= 10
        reasons.append({"code": "research_competition", "delta": -10})
    if opp.get("mode") == "in-person":
        if elig == "open" and any(k in elig_note.lower() for k in ("córdoba", "cordoba", "argentina")):
            score += 4
            reasons.append({"code": "local_event", "delta": 4})
        elif "fuera de argentina" in elig_note.lower():
            score -= 12
            reasons.append({"code": "travel_required", "delta": -12})

    # --- kind & strategic signals ----------------------------------------
    kind = opp.get("kind")
    if kind == "hackathon":
        score += 2
    elif kind == "grant":
        score += 2
    if opp.get("source") == "solana" and "quantum" in title:
        score += 4
        reasons.append({"code": "strategic_pq", "delta": 4})

    # --- learned preference weights --------------------------------------
    learned = 0.0
    for t in topics:
        w = weights.get(t)
        if isinstance(w, (int, float)) and abs(w) >= 1.5:
            learned += max(-8, min(8, w))
    if learned:
        learned = round(learned, 1)
        score += learned
        reasons.append({"code": "learned_preference", "delta": learned})

    score = max(0.0, min(100.0, score))
    if elig == "regional" or expired:
        score = 0.0

    if elig == "regional":
        label = "blocked"
    elif expired:
        label = "expired"
    elif score >= 75:
        label = "priority"
    elif score >= 55:
        label = "good"
    elif score >= 38:
        label = "review"
    else:
        label = "low"

    # sort reasons: strongest absolute first, keep readable
    reasons_sorted = sorted(reasons, key=lambda r: abs(float(r.get("delta") or 0)), reverse=True)

    return {
        "score": round(score, 1),
        "score_label": label,
        "topics": topics,
        "reasons": reasons_sorted,
        "eligibility": elig,
        "eligibility_note": elig_note,
        "days_left": None if days is None else round(days, 2),
        "expired": expired,
    }


def recompute_scores(db: dict, now: dt.datetime | None = None) -> None:
    now = now or now_utc()
    profile = db.get("profile") or {}
    for opp in db.get("opportunities", {}).values():
        res = score_opportunity(opp, profile, now)
        opp.update(res)


def apply_status_feedback(profile: dict, opp: dict, old_status: str | None, new_status: str) -> None:
    """Nudge topic weights from human decisions (shortlist/applied/skipped)."""
    if not new_status or new_status == old_status:
        return
    weights = profile.setdefault("topic_weights", {})
    topics = opp.get("topics") or detect_topics(opp)
    deltas = {
        "shortlist": 2.0,
        "drafting": 2.0,
        "applied": 4.0,
        "won": 6.0,
        "skipped": -3.0,
        "lost": -2.0,
    }
    delta = deltas.get(new_status)
    if not delta:
        return
    # Undo the previous decision's contribution if it was a feedback state.
    prev = deltas.get(old_status or "")
    net = delta - (prev if prev else 0.0)
    if not net:
        return
    for t in topics:
        cur = float(weights.get(t, 0.0)) + net
        weights[t] = max(-12.0, min(16.0, round(cur, 2)))
