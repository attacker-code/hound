"""Chat with Cazador: grounding in the local board, optional OpenRouter connector, rules fallback."""
from __future__ import annotations

import datetime as dt
import re
import time

from . import connectors
from .briefing import compute_stats, reason_text, sorted_opportunities
from .util import clean, now_utc, parse_iso

STOP = {"the", "and", "for", "with", "that", "this", "what", "which", "from", "have", "para", "como", "pero", "sobre", "entre", "cuando", "donde", "puedo", "podés", "podes", "hay", "esta", "este", "esto", "quiero", "dame", "mostra", "mostrar", "decime", "cual", "cuál"}


def _line_opp(o: dict, lang: str) -> str:
    dl = "no deadline" if not o.get("deadline") else str(o["deadline"])[:10]
    days = o.get("days_left")
    when = f"{days:g}d" if isinstance(days, (int, float)) else "?"
    prize = o.get("prize_text") or "—"
    return f"- **{o.get('title')}** · {o.get('kind')} · {prize} · closes {dl} ({when}) · score {o.get('score')}/100 · {o.get('source_label')}"


def _closing(opps: dict, now: dt.datetime, max_days: float = 10, eligible_only: bool = True) -> list[dict]:
    out = []
    for o in opps.values():
        if o.get("expired"):
            continue
        d = o.get("days_left")
        if d is None or d < 0 or d > max_days:
            continue
        if eligible_only and o.get("eligibility") != "open":
            continue
        out.append(o)
    out.sort(key=lambda x: x.get("days_left") or 999)
    return out


def _top(opps: dict, n: int = 3) -> list[dict]:
    now = now_utc()
    ordered = sorted_opportunities(opps, now)
    return [o for o in ordered if o.get("eligibility") == "open" and (o.get("score") or 0) > 0][:n]


def _rules_reply(message: str, lang: str, db: dict) -> str:
    es = lang == "es"
    opps = db.get("opportunities", {})
    now = now_utc()
    stats = compute_stats(opps, now)
    m = message.lower()

    if re.search(r"\b(help|ayuda|qué podés|que podes|what can you|how do you work|cómo funciona|como funciona|hola|hi|hello)\b", m):
        if es:
            return (
                "Soy **Cazador**. Vivo en un Sprite y busco hackathons, grants y bounties por vos.\n\n"
                f"Ahora mismo tengo **{stats['active']} oportunidades abiertas**, **{stats['eligible']} elegibles** y **{stats['closing_7d']} que cierran en 7 días**.\n\n"
                "Podés preguntarme:\n"
                "- ¿Qué cierra esta semana?\n"
                "- ¿Cuáles son las mejores para mí hoy?\n"
                "- ¿Qué descartaste por región y por qué?\n"
                "- ¿Qué borradores tengo listos?\n"
                "- Buscá algo con una palabra clave (ej. “security”, “Solana”, “grant”)."
            )
        return (
            "I'm **Cazador**. I live on a Sprite and hunt hackathons, grants and bounties for you.\n\n"
            f"Right now I track **{stats['active']} open opportunities**, **{stats['eligible']} eligible for you**, and **{stats['closing_7d']} closing within 7 days**.\n\n"
            "You can ask me:\n"
            "- What closes this week?\n"
            "- What are my best picks today?\n"
            "- What did you rule out by region, and why?\n"
            "- Which drafts are ready?\n"
            "- Search by keyword (e.g. “security”, “Solana”, “grant”)."
        )

    if re.search(r"(cierr|clos|deadline|semana|week|urgent|pronto)", m):
        items = _closing(opps, now, 10, True)[:5]
        if not items:
            return "No eligible opportunities close in the next 10 days right now." if not es else "No hay oportunidades elegibles que cierren en los próximos 10 días ahora mismo."
        header = "**Closing in the next 10 days (eligible for you):**" if not es else "**Cierran en los próximos 10 días (elegibles para vos):**"
        return header + "\n" + "\n".join(_line_opp(o, lang) for o in items) + ("\n\nOpen **Radar** to shortlist or draft." if not es else "\n\nAbrí **Radar** para marcar o borrar.")

    if re.search(r"(\btop\b|mejores|best|picks?|presas|prioridad|hoy|today|recomend)", m):
        top = _top(opps, 3)
        if not top:
            return "No scored opportunities yet. Hit Hunt now." if not es else "Todavía no hay oportunidades puntuadas. Tocá Cazar ahora."
        header = "**Best picks for you today:**" if not es else "**Mejores presas para vos hoy:**"
        tail = "\n\nAsk me “what closes this week?” or open **Radar** for the full list." if not es else "\n\nPreguntame “¿qué cierra esta semana?” o abrí **Radar** para ver todo."
        return header + "\n" + "\n".join(_line_opp(o, lang) for o in top) + tail

    if re.search(r"(descart|región|region|regional|no elegible|ineligib|bloque|elegib|eligib)", m):
        blocked = [o for o in opps.values() if o.get("eligibility") == "regional" and not o.get("expired")]
        blocked.sort(key=lambda o: -(o.get("score") or 0))
        if not blocked:
            return "I have not flagged any regional-only listings yet." if not es else "Todavía no marqué listados solo-regionales."
        if es:
            header = "**Descartadas para vos por región:**"
            lines = [f"- {o.get('title')} — {o.get('eligibility_note')}" for o in blocked[:6]]
            return header + "\n" + "\n".join(lines) + "\n\nSolo muestro regiones que excluyen Argentina; LatAm y globales cuentan como elegibles."
        header = "**Ruled out for you because of region:**"
        lines = [f"- {o.get('title')} — {o.get('eligibility_note')}" for o in blocked[:6]]
        return header + "\n" + "\n".join(lines) + "\n\nI only block listings whose region excludes Argentina; LatAm and global listings count as eligible."

    if re.search(r"(borrador|draft|borradores|drafts|aplicación|aplicacion|application)", m):
        drafted = [o for o in opps.values() if o.get("draft")]
        if not drafted:
            return "No drafts yet — hit **Hunt now** and I will leave up to two ready for you." if not es else "Todavía no hay borradores — tocá **Cazar ahora** y te dejo hasta dos listos."
        drafted.sort(key=lambda o: -(o.get("score") or 0))
        if es:
            lines = [f"- **{o.get('title')}** — borrador en {o['draft'].get('lang')} ({o['draft'].get('provider')})" for o in drafted[:6]]
            return "**Borradores listos:**\n" + "\n".join(lines) + "\n\nAbrí **Estudio** para editarlos o publicarlos en GitHub."
        lines = [f"- **{o.get('title')}** — draft in {o['draft'].get('lang')} ({o['draft'].get('provider')})" for o in drafted[:6]]
        return "**Drafts ready:**\n" + "\n".join(lines) + "\n\nOpen **Studio** to edit or publish to GitHub."

    if re.search(r"(github|publicar|publish|conector|connector|secreto|secret|key|clave)", m):
        if es:
            return (
                "Los conectores viven en **Conexiones**. El token de GitHub y la API key de OpenRouter nunca entran al Sprite: "
                "Cazador llama al gateway de Sprites (`http://sprite.internal/v1/gateway/...`) y el gateway adjunta la credencial. "
                "Desde **Estudio → Publicar en GitHub** el agente abre un issue en tu repo usando el conector, y en **Conexiones** ves el self-check con 0 secretos en disco."
            )
        return (
            "Connectors live under **Connections**. The GitHub token and the OpenRouter key never enter the Sprite: "
            "Cazador calls the Sprites gateway (`http://sprite.internal/v1/gateway/...`) and the gateway attaches the credential. "
            "From **Studio → Publish to GitHub** the agent opens an issue in your repo through the connector; the **Connections** panel shows the self-check with 0 secrets on disk."
        )

    # keyword search
    words = [w for w in re.findall(r"[a-z0-9áéíóúñ-]{3,}", m) if w not in STOP and w not in {"qué", "que", "con", "por", "los", "las", "una", "uno", "del", "más", "mas"}]
    if words:
        hits = []
        for o in opps.values():
            if o.get("expired"):
                continue
            hay = " ".join(str(o.get(k, "")) for k in ("title", "requirements", "sponsor", "prize_text")) .lower() + " " + " ".join(o.get("topics") or [])
            score = sum(1 for w in words if w in hay)
            if score:
                hits.append((score, o))
        if hits:
            hits.sort(key=lambda x: (-x[0], -(x[1].get("score") or 0)))
            top = [o for _, o in hits[:4]]
            head = "**Matches in your board:**" if not es else "**Coincidencias en tu tablero:**"
            tail = "\n\nAsk me about one by name for details." if not es else "\n\nPreguntame por una por nombre para ver el detalle."
            return head + "\n" + "\n".join(_line_opp(o, lang) for o in top) + tail

    top = _top(opps, 3)
    if not top:
        return "The board is empty. Hit **Hunt now** to fetch live listings." if not es else "El tablero está vacío. Tocá **Cazar ahora** para traer listados en vivo."
    if es:
        return (
            f"**{stats['active']} abiertas · {stats['eligible']} elegibles · {stats['closing_7d']} cierran en 7 días.**\n\n"
            "Mis mejores presas para hoy:\n" + "\n".join(_line_opp(o, lang) for o in top) +
            "\n\nPreguntame “¿qué cierra esta semana?” o “¿qué descartaste por región?”."
        )
    return (
        f"**{stats['active']} open · {stats['eligible']} eligible · {stats['closing_7d']} closing within 7 days.**\n\n"
        "My best picks for today:\n" + "\n".join(_line_opp(o, lang) for o in top) +
        "\n\nAsk me “what closes this week?” or “what did you rule out by region?”."
    )


def _llm_context(db: dict, lang: str) -> str:
    opps = db.get("opportunities", {})
    now = now_utc()
    stats = compute_stats(opps, now)
    ordered = sorted_opportunities(opps, now)
    lines = []
    for o in ordered[:20]:
        reasons = "; ".join(reason_text(r, lang) for r in (o.get("reasons") or [])[:3])
        lines.append(
            f"- id={o.get('id')} | {o.get('title')} | {o.get('kind')} | prize={o.get('prize_text')} | deadline={str(o.get('deadline'))[:16]} | "
            f"days_left={o.get('days_left')} | score={o.get('score')} | elig={o.get('eligibility')} ({o.get('eligibility_note')}) | "
            f"status={o.get('status')} | source={o.get('source_label')} | why: {reasons}"
        )
    blocked = [o for o in opps.values() if o.get("eligibility") == "regional"][:5]
    prof = db.get("profile", {})
    last = (db.get("meta") or {}).get("last_hunt") or {}
    return (
        f"Stats: {stats}\n"
        f"Profile: name={prof.get('name')}, location={prof.get('location')}, focus={prof.get('focus')}, avoid={prof.get('avoid')}, "
        f"github={prof.get('github')}, projects={[p.get('name') for p in (prof.get('projects') or [])]}\n"
        f"Last hunt: {last.get('finished_at_label')} sources={last.get('sources')} drafts={len(last.get('drafts_created') or [])}\n"
        f"Top opportunities:\n" + "\n".join(lines) + "\n"
        f"Ruled out by region: {[{'title': o.get('title'), 'note': o.get('eligibility_note')} for o in blocked]}\n"
    )


def handle_chat(store, message: str, lang: str = "en") -> dict:
    lang = "es" if lang == "es" else "en"
    message = clean(message or "", 1800)
    if not message:
        return {"reply": "Write me something first." if lang == "en" else "Escribime algo primero.", "mode": "rules"}
    db = store.snapshot()
    rules = _rules_reply(message, lang, db)
    reply = None
    mode = "rules"
    settings = store.settings()
    if settings.get("llm_enabled", True) and connectors.connector_base("openrouter"):
        history = []
        for msg in (db.get("chat") or [])[-6:]:
            role = "user" if msg.get("role") == "user" else "assistant"
            history.append({"role": role, "content": str(msg.get("text", ""))[:1200]})
        system = (
            "You are Cazador, a personal opportunity agent living on a Fly.io Sprite for a solo builder. "
            "Answer using ONLY the board context below; never invent opportunities, prizes, deadlines or facts. "
            "Be concise (max ~160 words), use short markdown bullets, mention titles, scores, deadlines and what to do next. "
            f"Reply in {'Spanish (Rioplatense, natural)' if lang == 'es' else 'English'}. "
            "You cannot take actions in chat; tell the user which button or tab to use.\n\n"
            "BOARD CONTEXT:\n" + _llm_context(db, lang)
        )
        messages = [{"role": "system", "content": system}] + history + [{"role": "user", "content": message}]
        try:
            llm_reply = connectors.openrouter_chat(store, messages, temperature=0.2, max_tokens=500)
        except Exception:  # noqa: BLE001
            llm_reply = None
        if llm_reply:
            reply = llm_reply
            mode = "openrouter"
    if not reply:
        reply = rules

    def _save(data):
        chat = data.setdefault("chat", [])
        chat.append({"role": "user", "text": message, "at": time.time(), "lang": lang})
        chat.append({"role": "assistant", "text": reply, "at": time.time(), "lang": lang, "mode": mode})
        data["chat"] = chat[-40:]
    store.mutate(_save)
    return {"reply": reply, "mode": mode}
