"""Briefing generation, reason localisation and dashboard stats."""
from __future__ import annotations

import datetime as dt

from .scoring import raw_days_left
from .util import ART, UTC, now_utc, parse_iso


def _opp_public(opp: dict, now: dt.datetime | None = None) -> dict:
    """Strip server-only noise? Kept minimal; used by stats."""
    return opp


def is_active(opp: dict, now: dt.datetime | None = None) -> bool:
    now = now or now_utc()
    if opp.get("expired"):
        return False
    days = raw_days_left(opp.get("deadline"), now)
    if days is not None and days < 0:
        return False
    if opp.get("still_listed") is False and (opp.get("status") or "new") == "new":
        return False
    return True


def sorted_opportunities(opps: dict, now: dt.datetime | None = None, include_inactive: bool = False) -> list[dict]:
    now = now or now_utc()
    items = list(opps.values())
    if not include_inactive:
        items = [o for o in items if is_active(o, now)]
    # priority: eligible scored first, then score desc, then deadline asc
    def key(o):
        elig_rank = 0 if o.get("eligibility") == "open" else (1 if o.get("eligibility") == "unknown" else 2)
        d = raw_days_left(o.get("deadline"), now)
        dkey = d if d is not None and d >= 0 else 9999
        return (elig_rank, -(o.get("score") or 0), dkey)
    return sorted(items, key=key)


def compute_stats(opps: dict, now: dt.datetime | None = None) -> dict:
    now = now or now_utc()
    active = [o for o in opps.values() if is_active(o, now)]
    eligible = [o for o in active if o.get("eligibility") == "open"]
    closing = [o for o in eligible if (raw_days_left(o.get("deadline"), now) is not None and 0 <= raw_days_left(o.get("deadline"), now) <= 7)]
    drafts = [o for o in active if o.get("draft") and o.get("status") not in ("skipped",)]
    blockers = [o for o in active if o.get("eligibility") == "regional"]
    priority = [o for o in eligible if (o.get("score") or 0) >= 75]
    return {
        "total_in_db": len(opps),
        "active": len(active),
        "eligible": len(eligible),
        "closing_7d": len(closing),
        "drafts": len(drafts),
        "priority": len(priority),
        "blocked_regional": len(blockers),
        "applied": sum(1 for o in opps.values() if o.get("status") == "applied"),
        "shortlisted": sum(1 for o in opps.values() if o.get("status") == "shortlist"),
    }


REASON_TEXT = {
    "en": {
        "focus_match": "Matches your focus: {param}",
        "avoid_topic": "Off-focus topic for you ({param})",
        "prize_high": "Strong prize: {param}",
        "prize_good": "Prize: {param}",
        "prize_small": "Small prize: {param}",
        "prize_tba": "Official prize to be announced",
        "prize_unknown": "Prize not listed",
        "illiquid_prize": "Prize is paid in {param} — illiquid / non-USD",
        "closes_very_soon": "Closes within 72h ({param} days)",
        "closes_soon": "Closes in {param} days",
        "closes_2w": "Closes in {param} days",
        "closes_month": "Closes in {param} days",
        "no_deadline": "No hard deadline listed",
        "expired": "Already closed",
        "low_competition": "Low competition: {param} submissions",
        "some_competition": "{param} submissions so far",
        "crowded": "Crowded: {param} submissions",
        "eligible": "You are eligible (global / LatAm)",
        "eligibility_unknown": "Eligibility needs a quick check",
        "regional_block": "Not eligible from Argentina: {param}",
        "requires_traction": "Needs existing production volume — not a fit today",
        "seeking_sponsors": "Not scheduled yet (still seeking sponsors)",
        "research_competition": "Research/ML benchmark rather than a product build",
        "local_event": "Local event in Argentina",
        "travel_required": "In-person abroad (travel required)",
        "strategic_pq": "Strategic: Solana's post-quantum track",
        "learned_preference": "Learned from your decisions ({param})",
    },
    "es": {
        "focus_match": "Encaja con tu foco: {param}",
        "avoid_topic": "Tema fuera de foco ({param})",
        "prize_high": "Premio fuerte: {param}",
        "prize_good": "Premio: {param}",
        "prize_small": "Premio chico: {param}",
        "prize_tba": "Premio oficial a anunciar",
        "prize_unknown": "Premio no publicado",
        "illiquid_prize": "Premio pagado en {param} — ilíquido / no USD",
        "closes_very_soon": "Cierra en menos de 72 h ({param} días)",
        "closes_soon": "Cierra en {param} días",
        "closes_2w": "Cierra en {param} días",
        "closes_month": "Cierra en {param} días",
        "no_deadline": "Sin fecha límite publicada",
        "expired": "Ya cerró",
        "low_competition": "Poca competencia: {param} envíos",
        "some_competition": "{param} envíos por ahora",
        "crowded": "Muy concurrido: {param} envíos",
        "eligible": "Sos elegible (global / LatAm)",
        "eligibility_unknown": "Revisar requisitos de elegibilidad",
        "regional_block": "No elegible desde Argentina: {param}",
        "requires_traction": "Exige volumen de producción — no aplica hoy",
        "seeking_sponsors": "Todavía no está agendado (busca sponsors)",
        "research_competition": "Competencia de research/ML, no de producto",
        "local_event": "Evento local en Argentina",
        "travel_required": "Presencial en el exterior (requiere viaje)",
        "strategic_pq": "Estratégico: el carril post-cuántico de Solana",
        "learned_preference": "Aprendido de tus decisiones ({param})",
    },
}


def reason_text(reason: dict, lang: str = "en") -> str:
    table = REASON_TEXT.get("es" if lang == "es" else "en", REASON_TEXT["en"])
    code = reason.get("code", "")
    tpl = table.get(code, code.replace("_", " "))
    try:
        return tpl.format(param=reason.get("param", ""))
    except Exception:  # noqa: BLE001
        return tpl


def _fmt_deadline(deadline: str | None, lang: str) -> str:
    d = parse_iso(deadline)
    if not d:
        return "sin fecha" if lang == "es" else "no deadline"
    loc = d.astimezone(ART)
    months_es = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
    months_en = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    if lang == "es":
        return f"{loc.day} {months_es[loc.month - 1]} {loc.hour:02d}:{loc.minute:02d} ART"
    return f"{months_en[loc.month - 1]} {loc.day}, {loc.hour:02d}:{loc.minute:02d} ART"


def _days_label(opp: dict, now: dt.datetime, lang: str) -> str:
    d = raw_days_left(opp.get("deadline"), now)
    if d is None:
        return "sin fecha" if lang == "es" else "no deadline"
    if d < 0:
        return "cerrado" if lang == "es" else "closed"
    if d < 1:
        h = max(1, int(round(d * 24)))
        return f"en {h} h" if lang == "es" else f"in {h}h"
    days = int(d)
    return f"en {days} días" if lang == "es" else f"in {days}d"


def briefing_markdown(store, lang: str = "en") -> str:
    lang = "es" if lang == "es" else "en"
    db = store.snapshot()
    now = now_utc()
    opps = db.get("opportunities", {})
    stats = compute_stats(opps, now)
    ordered = sorted_opportunities(opps, now)
    eligible = [o for o in ordered if o.get("eligibility") == "open"]
    top = [o for o in eligible if (o.get("score") or 0) > 0][:5]
    blocked = [o for o in ordered if o.get("eligibility") == "regional"][:5]
    last = db.get("meta", {}).get("last_hunt") or {}
    local_date = dt.datetime.now(ART)
    months_es = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    months_en = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    date_label = (
        f"{local_date.day} de {months_es[local_date.month - 1]} de {local_date.year}"
        if lang == "es"
        else f"{months_en[local_date.month - 1]} {local_date.day}, {local_date.year}"
    )
    if lang == "es":
        lines = [f"# Parte de caza — {date_label}", ""]
        lines.append(
            f"{stats['active']} oportunidades abiertas · {stats['eligible']} elegibles para vos · "
            f"{stats['closing_7d']} cierran en 7 días · {stats['drafts']} borradores listos · "
            f"{stats['blocked_regional']} descartadas por región."
        )
        lines.append("")
        lines.append("## Presas de hoy")
        if not top:
            lines.append("- Sin oportunidades puntuadas todavía. Corré una caza.")
        for i, o in enumerate(top, 1):
            reasons = "; ".join(reason_text(r, "es") for r in (o.get("reasons") or [])[:3] if r.get("code") != "eligible")
            lines.append(
                f"{i}. **{o.get('title')}** — {o.get('source_label')} · {o.get('kind')} · premio: {o.get('prize_text') or '—'} · "
                f"cierra {_fmt_deadline(o.get('deadline'), 'es')} ({_days_label(o, now, 'es')}) · score **{o.get('score')}/100**"
            )
            if reasons:
                lines.append(f"   - {reasons}")
            lines.append(f"   - {o.get('url')}")
        lines.append("")
        lines.append("## Cierran pronto")
        closing = [o for o in eligible if raw_days_left(o.get("deadline"), now) is not None and 0 <= raw_days_left(o.get("deadline"), now) <= 14][:8]
        for o in sorted(closing, key=lambda x: raw_days_left(x.get("deadline"), now) or 999):
            lines.append(f"- {o.get('title')} — {_days_label(o, now, 'es')} — {_fmt_deadline(o.get('deadline'), 'es')}")
        if blocked:
            lines.append("")
            lines.append("## Descartadas para vos (región)")
            for o in blocked:
                lines.append(f"- {o.get('title')} — {o.get('eligibility_note')}")
        lines.append("")
        lines.append("## Cómo se hizo")
        if last:
            lines.append(
                f"- Última corrida: {last.get('finished_at_label', '—')} · fuentes: {', '.join(f'{k} ({v.get('count', 0)})' for k, v in (last.get('sources') or {}).items())} · "
                f"borradores nuevos: {len(last.get('drafts_created') or [])} · modo texto: {last.get('llm_mode', 'rules')}"
            )
        lines.append("- Secretos: 0 credenciales dentro del Sprite; GitHub y OpenRouter van por el gateway de Sprites.")
        lines.append("- Generado por Cazador, un agente personal que vive en un Fly.io Sprite.")
        return "\n".join(lines) + "\n"

    lines = [f"# Hunt report — {date_label}", ""]
    lines.append(
        f"{stats['active']} open opportunities · {stats['eligible']} eligible for you · "
        f"{stats['closing_7d']} closing within 7 days · {stats['drafts']} drafts ready · "
        f"{stats['blocked_regional']} ruled out by region."
    )
    lines.append("")
    lines.append("## Today's catch")
    if not top:
        lines.append("- No scored opportunities yet. Run a hunt.")
    for i, o in enumerate(top, 1):
        reasons = "; ".join(reason_text(r, "en") for r in (o.get("reasons") or [])[:3] if r.get("code") != "eligible")
        lines.append(
            f"{i}. **{o.get('title')}** — {o.get('source_label')} · {o.get('kind')} · prize: {o.get('prize_text') or '—'} · "
            f"closes {_fmt_deadline(o.get('deadline'), 'en')} ({_days_label(o, now, 'en')}) · score **{o.get('score')}/100**"
        )
        if reasons:
            lines.append(f"   - {reasons}")
        lines.append(f"   - {o.get('url')}")
    lines.append("")
    lines.append("## Closing soon")
    closing = [o for o in eligible if raw_days_left(o.get("deadline"), now) is not None and 0 <= raw_days_left(o.get("deadline"), now) <= 14][:8]
    for o in sorted(closing, key=lambda x: raw_days_left(x.get("deadline"), now) or 999):
        lines.append(f"- {o.get('title')} — {_days_label(o, now, 'en')} — {_fmt_deadline(o.get('deadline'), 'en')}")
    if blocked:
        lines.append("")
        lines.append("## Ruled out for you (region)")
        for o in blocked:
            lines.append(f"- {o.get('title')} — {o.get('eligibility_note')}")
    lines.append("")
    lines.append("## How this was produced")
    if last:
        lines.append(
            f"- Last run: {last.get('finished_at_label', '—')} · sources: {', '.join(f'{k} ({v.get('count', 0)})' for k, v in (last.get('sources') or {}).items())} · "
            f"new drafts: {len(last.get('drafts_created') or [])} · text mode: {last.get('llm_mode', 'rules')}"
        )
    lines.append("- Secrets: 0 provider credentials inside the Sprite; GitHub and OpenRouter calls go through the Sprites gateway.")
    lines.append("- Generated by Cazador, a personal agent living on a Fly.io Sprite.")
    return "\n".join(lines) + "\n"
