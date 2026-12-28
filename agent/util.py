"""Shared helpers: HTTP, HTML cleaning, and forgiving date parsing (ES/EN)."""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import socket
import urllib.error
import urllib.request

UA = "Hound/1.0 (+https://github.com/attacker-code/hound)"
ART = dt.timezone(dt.timedelta(hours=-3))
UTC = dt.timezone.utc

MONTHS_ES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
    "julio": 7, "agosto": 8, "septiembre": 9, "setiembre": 9, "octubre": 10,
    "noviembre": 11, "diciembre": 12,
}
MONTHS_EN = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11,
    "december": 12, "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7,
    "aug": 8, "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
}


def now_utc() -> dt.datetime:
    return dt.datetime.now(UTC)


def iso(d: dt.datetime | None) -> str | None:
    if d is None:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=UTC)
    return d.astimezone(UTC).isoformat(timespec="seconds")


def parse_iso(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    try:
        v = value.strip()
        if v.endswith("Z"):
            v = v[:-1] + "+00:00"
        d = dt.datetime.fromisoformat(v)
        if d.tzinfo is None:
            d = d.replace(tzinfo=UTC)
        return d
    except Exception:
        return None


def http_get(url: str, timeout: float = 18.0, headers: dict[str, str] | None = None) -> str:
    last_exc: Exception | None = None
    for attempt in range(3):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*", "Connection": "close", **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                charset = resp.headers.get_content_charset() or "utf-8"
                return resp.read().decode(charset, errors="replace")
        except urllib.error.HTTPError:
            raise
        except Exception as exc:  # noqa: BLE001 - transient disconnects / timeouts get a retry
            last_exc = exc
            import time as _time
            _time.sleep(0.4 + attempt * 0.6)
    raise last_exc if last_exc else RuntimeError("http_get failed")


def http_json(url: str, timeout: float = 18.0, headers: dict[str, str] | None = None):
    return json.loads(http_get(url, timeout=timeout, headers=headers))


def strip_tags(s: str) -> str:
    s = re.sub(r"<script[\s\S]*?</script>", " ", s)
    s = re.sub(r"<style[\s\S]*?</style>", " ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def clean(s: str, limit: int | None = None) -> str:
    s = html.unescape(s or "")
    s = re.sub(r"\s+", " ", s).strip()
    if limit and len(s) > limit:
        return s[: limit - 1].rstrip() + "…"
    return s


def _year_for(month: int, day: int, now: dt.datetime, hour: int = 23, minute: int = 59) -> dt.datetime:
    """Pick the next occurrence of month/day (same year, or next year if already past)."""
    year = now.year
    cand = dt.datetime(year, month, day, hour, minute, tzinfo=ART)
    if cand < now - dt.timedelta(days=1):
        try:
            cand = dt.datetime(year + 1, month, day, hour, minute, tzinfo=ART)
        except ValueError:
            cand = dt.datetime(year + 1, month, day, 23, 59, tzinfo=ART)
    return cand


def parse_human_deadline(text: str, now: dt.datetime | None = None) -> dt.datetime | None:
    """Parse the deadline phrasing found on Condor Nest, Superteam and Solana cards."""
    if not text:
        return None
    now = now or now_utc()
    t = clean(text)

    # 1) Already ISO-ish
    m = re.search(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?(?:[+-]\d{2}:?\d{2}|Z)?)", t)
    if m:
        d = parse_iso(m.group(1))
        if d:
            return d

    # 2) dd/mm [HH:MM] (Condor Nest local time, ART)
    m = re.search(r"\b(\d{1,2})/(\d{1,2})\b(?:\s+(\d{1,2}):(\d{2}))?", t)
    if m:
        day, month = int(m.group(1)), int(m.group(2))
        hour = int(m.group(3)) if m.group(3) is not None else 23
        minute = int(m.group(4)) if m.group(4) is not None else 59
        if 1 <= month <= 12 and 1 <= day <= 31 and hour < 24 and minute < 60:
            return _year_for(month, day, now, hour, minute)

    # 3) Spanish: "17 de enero" / "31 de diciembre a las 20:59"
    m = re.search(
        r"\b(\d{1,2})\s+de\s+(" + "|".join(MONTHS_ES) + r")\b(?:\s+(?:a\s+las\s+)?(\d{1,2}):(\d{2}))?",
        t.lower(),
    )
    if m:
        day = int(m.group(1))
        month = MONTHS_ES[m.group(2)]
        hour = int(m.group(3)) if m.group(3) is not None else 23
        minute = int(m.group(4)) if m.group(4) is not None else 59
        return _year_for(month, day, now, hour, minute)

    # 4) English: "22 February, 4:00pm ET" or "January 1, 2027 11:59 PM PT"
    m = re.search(
        r"\b(?:\w+day,?\s+)?(\d{1,2})\s+(" + "|".join(MONTHS_EN) + r")(?:,?\s+(\d{4}))?(?:,?\s+(\d{1,2}):(\d{2})\s*(am|pm)?)?(?:\s*(ET|EST|EDT|PT|PST|PDT|CET|UTC))?",
        t,
        re.I,
    )
    if not m:
        m2 = re.search(
            r"\b(" + "|".join(MONTHS_EN) + r")\s+(\d{1,2})(?:,?\s+(\d{4}))?(?:,?\s+(\d{1,2}):(\d{2})\s*(am|pm)?)?(?:\s*(ET|EST|EDT|PT|PST|PDT|CET|UTC))?",
            t,
            re.I,
        )
        if m2:
            month = MONTHS_EN[m2.group(1).lower()]
            day = int(m2.group(2))
            year = int(m2.group(3)) if m2.group(3) else None
            hour = int(m2.group(4)) if m2.group(4) is not None else 23
            minute = int(m2.group(5)) if m2.group(5) is not None else 59
            ampm = (m2.group(6) or "").lower()
            tz = (m2.group(7) or "").upper()
        else:
            return None
    else:
        day = int(m.group(1))
        month = MONTHS_EN[m.group(2).lower()]
        year = int(m.group(3)) if m.group(3) else None
        hour = int(m.group(4)) if m.group(4) is not None else 23
        minute = int(m.group(5)) if m.group(5) is not None else 59
        ampm = (m.group(6) or "").lower()
        tz = (m.group(7) or "").upper()

    if ampm == "pm" and hour < 12:
        hour += 12
    if ampm == "am" and hour == 12:
        hour = 0
    offsets = {"ET": -5, "EST": -5, "EDT": -4, "PT": -8, "PST": -8, "PDT": -7, "CET": 1, "UTC": 0}
    tzi = dt.timezone(dt.timedelta(hours=offsets.get(tz, -3)))
    if year is None:
        cand = dt.datetime(now.year, month, day, hour, minute, tzinfo=tzi)
        if cand < now - dt.timedelta(days=1):
            cand = dt.datetime(now.year + 1, month, day, hour, minute, tzinfo=tzi)
        return cand
    return dt.datetime(year, month, day, hour, minute, tzinfo=tzi)


def find_json_ld(html_text: str) -> list[dict]:
    out: list[dict] = []
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>([\s\S]*?)</script>', html_text):
        try:
            data = json.loads(m.group(1).strip())
        except Exception:
            continue
        out.append(data)
    return out


def tcp_open(host: str, port: int, timeout: float = 0.4) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False
