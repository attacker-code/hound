"""Application drafts: LLM-assisted when the OpenRouter connector is available, templates otherwise."""
from __future__ import annotations

import json
import re
import time

from . import connectors

LANG_NAMES = {"en": "English", "es": "Spanish (Rioplatense, natural, no marketing fluff)"}


def _projects(profile: dict) -> list[dict]:
    return profile.get("projects") or []


def pick_projects(opp: dict, profile: dict) -> list[dict]:
    topics = set(opp.get("topics") or [])
    scored = []
    for p in _projects(profile):
        tags = set(p.get("tags") or [])
        scored.append((len(tags & topics), p))
    scored.sort(key=lambda x: x[0], reverse=True)
    chosen = [p for s, p in scored if s > 0][:2]
    if not chosen:
        chosen = [p for _, p in scored[:1]]
    return chosen


def _fmt_deadline(opp: dict, lang: str) -> str:
    if not opp.get("deadline"):
        return "rolling / TBA" if lang == "en" else "rolling / a confirmar"
    d = str(opp["deadline"])[:10]
    return d


def _plan(opp: dict, lang: str) -> list[str]:
    topics = set(opp.get("topics") or [])
    kind = opp.get("kind", "hackathon")
    if lang == "en":
        if "security" in topics:
            base = [
                "48-hour scope: a working open-source scanner + a reproducible malicious fixture set that proves every detection.",
                "A crisp CLI and web report: findings, severity, evidence and a one-command install; MIT license.",
                "A 3-minute text-overlay demo on a fresh machine, plus a README that states what is and is not covered.",
            ]
        elif "post-quantum" in topics or "solana" in topics:
            base = [
                "End-to-end devnet demo with real transactions and links to every signature/account.",
                "Small, tested on-chain program (Anchor + LiteSVM where it applies) plus a clean web UI a judge can use in under a minute.",
                "Open-source repo with a 2-minute text-overlay demo and a README that separates pre-existing work from what was built during the event.",
            ]
        elif "ai" in topics:
            base = [
                "A working agent with real tools and memory, not a mock: one clear user, one job, end to end.",
                "Safety rails and a transparent action log so every external call is inspectable.",
                "Open-source repo, one-command setup and a short demo showing the before/after workflow.",
            ]
        else:
            base = [
                "A focused MVP that solves one problem end to end, shipped during the event window.",
                "Public repo, tests and a short demo video with on-screen text.",
                "Evidence section with live links and a clear list of what is true and what is not.",
            ]
        if kind == "bounty":
            base[0] = "A concrete deliverable that matches the brief, shipped fast and documented so reviewers can verify it in minutes."
        if kind == "grant":
            base = [
                "Milestone 1 (2 weeks): working open-source prototype deployed on devnet with tests and a public demo.",
                "Milestone 2 (4 weeks): SDK/CLI, docs and two external users or integrators using it.",
                "Milestone 3 (8 weeks): public release, maintenance plan and a final report with usage evidence.",
            ]
        return base
    # Spanish
    if "security" in topics:
        return [
            "Alcance de 48 horas: scanner open source funcionando + set de fixtures maliciosos reproducibles que prueban cada detección.",
            "CLI y reporte web claros: hallazgos, severidad, evidencia e instalación en un comando; licencia MIT.",
            "Demo de 3 minutos con texto en pantalla en una máquina limpia y README que aclara qué cubre y qué no.",
        ]
    if "post-quantum" in topics or "solana" in topics:
        return [
            "Demo end-to-end en devnet con transacciones reales y links a cada firma/cuenta.",
            "Programa on-chain chico y testeado (Anchor + LiteSVM donde aplique) más una UI web que un juez prueba en menos de un minuto.",
            "Repo open source con demo de 2 minutos y README que separa la base previa de lo construido durante el evento.",
        ]
    if "ai" in topics:
        return [
            "Un agente que funciona de verdad, con herramientas y memoria: un usuario claro, una tarea, de punta a punta.",
            "Guardrails y log transparente de acciones para inspeccionar cada llamada externa.",
            "Repo open source, setup en un comando y demo corta del antes/después.",
        ]
    return [
        "Un MVP enfocado que resuelve un problema de punta a punta durante la ventana del evento.",
        "Repo público, tests y video demo corto con texto en pantalla.",
        "Sección de evidencia con links vivos y una lista honesta de qué es verdad y qué no.",
    ]


def template_draft(opp: dict, profile: dict, lang: str = "en") -> str:
    lang = "es" if lang == "es" else "en"
    projects = pick_projects(opp, profile)
    name = profile.get("name") or "attacker-code"
    loc = profile.get("location") or "Córdoba, Argentina"
    headline = profile.get("headline") or "Solo builder shipping Solana + AI-agent products end to end"
    title = opp.get("title") or "untitled"
    sponsor = opp.get("sponsor") or opp.get("source_label") or ""
    prize = opp.get("prize_text") or "—"
    deadline = _fmt_deadline(opp, lang)
    kind = opp.get("kind") or "hackathon"
    topics = opp.get("topics") or []
    req = (opp.get("requirements") or "").strip()

    if lang == "en":
        pitch = (
            f"I'm {name}, a solo builder from {loc}. {headline}. "
            f"I turn an idea into a tested on-chain program, a usable web app and a demo video in days — not decks."
        )
        why = (
            f"**{title}** ({sponsor}, {kind}, prize: {prize}, closes: {deadline}) lines up with my focus on "
            f"{', '.join(topics) if topics else 'shipping useful products'}."
        )
        if req:
            why += f" The brief asks for: {req[:220].rstrip()}…"
        why += " I can ship the whole slice — build, tests, demo — and keep the repo clean enough for anyone to run."
        sections = [
            f"# Application draft — {title}",
            f"_{sponsor} · {kind} · prize: {prize} · deadline: {deadline}_",
            "## Pitch (2 sentences)",
            pitch,
            "## Why this fits",
            why,
            "## What I would ship",
            *[f"- {x}" for x in _plan(opp, "en")],
            "## Proof of work",
        ]
        for p in projects:
            sections.append(f"- **{p.get('name')}** — {p.get('one_liner')} · {p.get('url')}")
        sections += [
            "## Links",
            f"- GitHub: https://github.com/{profile.get('github', name)}",
        ]
        for p in projects:
            sections.append(f"- {p.get('name')}: {p.get('url')}")
        xpost = (
            f"I built {profile.get('name')}'s entry for {title}: {', '.join(topics[:3]) or 'open source'}. "
            f"Working demo, public repo and a short video. {('@' + sponsor.replace(' ', '')) if sponsor and not sponsor.startswith('Solana') else ''} #buildinpublic"
        )[:280]
        sections += ["## X / social post", xpost]
        return "\n\n".join(sections) + "\n"

    pitch = (
        f"Soy {name}, builder solo desde {loc}. {headline}. "
        f"Convierto una idea en un programa on-chain testeado, una app web usable y un video demo en días — no en presentaciones."
    )
    why = (
        f"**{title}** ({sponsor}, {kind}, premio: {prize}, cierre: {deadline}) encaja con mi foco en "
        f"{', '.join(topics) if topics else 'productos útiles'}."
    )
    if req:
        why += f" La convocatoria pide: {req[:220].rstrip()}…"
    why += " Puedo entregar todo el tramo — build, tests, demo — y dejar el repo lo bastante limpio para que cualquiera lo corra."
    sections = [
        f"# Borrador de postulación — {title}",
        f"_{sponsor} · {kind} · premio: {prize} · cierre: {deadline}_",
        "## Pitch (2 oraciones)",
        pitch,
        "## Por qué encaja",
        why,
        "## Qué entregaría",
        *[f"- {x}" for x in _plan(opp, "es")],
        "## Prueba de trabajo",
    ]
    for p in projects:
        sections.append(f"- **{p.get('name')}** — {p.get('one_liner')} · {p.get('url')}")
    sections += [
        "## Links",
        f"- GitHub: https://github.com/{profile.get('github', name)}",
    ]
    for p in projects:
        sections.append(f"- {p.get('name')}: {p.get('url')}")
    xpost = (
        f"Armé mi entrada para {title}: {', '.join(topics[:3]) or 'open source'}. "
        f"Demo funcionando, repo público y video corto. #buildinpublic"
    )[:280]
    sections += ["## Post para X", xpost]
    return "\n\n".join(sections) + "\n"


def _extract_json(text: str) -> dict | None:
    if not text:
        return None
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    try:
        return json.loads(t)
    except Exception:
        m = re.search(r"\{[\s\S]*\}", t)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                return None
    return None


def llm_draft(store, opp: dict, profile: dict, lang: str = "en") -> dict | None:
    if store is None:
        return None
    settings = store.settings()
    if not settings.get("llm_enabled", True):
        return None
    projects = pick_projects(opp, profile) or _projects(profile)[:3]
    brief = {
        "title": opp.get("title"),
        "sponsor": opp.get("sponsor"),
        "kind": opp.get("kind"),
        "prize": opp.get("prize_text"),
        "deadline": opp.get("deadline"),
        "eligibility": opp.get("eligibility_note"),
        "topics": opp.get("topics"),
        "requirements": (opp.get("requirements") or "")[:900],
    }
    who = {
        "name": profile.get("name"),
        "location": profile.get("location"),
        "headline": profile.get("headline"),
        "skills": profile.get("skills"),
        "focus": profile.get("focus"),
        "notes": (profile.get("notes") or "")[:400],
        "projects": [
            {"name": p.get("name"), "one_liner": p.get("one_liner"), "url": p.get("url"), "tags": p.get("tags")}
            for p in projects
        ],
        "github": f"https://github.com/{profile.get('github', profile.get('name', 'attacker-code'))}",
    }
    system = (
        "You are Cazador, a sharp writing assistant for a solo builder applying to hackathons, grants and bounties. "
        "Write concrete, specific, first-person copy with zero fluff. Never invent metrics, users, funding, clients or facts "
        "that are not in the profile. Keep it short enough to paste into an application form. "
        f"Write every value in {LANG_NAMES.get(lang, 'English')}. "
        "Return ONLY valid JSON with keys: pitch (string, <= 2 sentences), why_fit (array of 2 short strings), "
        "plan (array of exactly 3 short deliverables), x_post (string, <= 280 chars, no fake stats)."
    )
    user = f"OPPORTUNITY:\n{json.dumps(brief, ensure_ascii=False)}\n\nBUILDER PROFILE:\n{json.dumps(who, ensure_ascii=False)}"
    text = connectors.openrouter_chat(
        store,
        [{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0.35,
        max_tokens=700,
    )
    data = _extract_json(text or "")
    if not data or not data.get("pitch") or not data.get("plan"):
        return None
    try:
        pitch = str(data["pitch"]).strip()
        why_list = [str(x).strip() for x in (data.get("why_fit") or []) if str(x).strip()][:3]
        plan = [str(x).strip() for x in (data.get("plan") or []) if str(x).strip()][:4]
        xpost = str(data.get("x_post") or "").strip()[:280]
    except Exception:  # noqa: BLE001
        return None
    if lang == "es":
        h1, h2, h3, h4, h5, h6 = (
            f"# Borrador de postulación — {opp.get('title')}",
            f"_{opp.get('sponsor') or ''} · {opp.get('kind') or ''} · premio: {opp.get('prize_text') or '—'} · cierre: {_fmt_deadline(opp, 'es')}_",
            "## Pitch (2 oraciones)",
            "## Por qué encaja",
            "## Qué entregaría",
            "## Prueba de trabajo",
        )
        x_label = "## Post para X"
        links_label = "## Links"
    else:
        h1, h2, h3, h4, h5, h6 = (
            f"# Application draft — {opp.get('title')}",
            f"_{opp.get('sponsor') or ''} · {opp.get('kind') or ''} · prize: {opp.get('prize_text') or '—'} · deadline: {_fmt_deadline(opp, 'en')}_",
            "## Pitch (2 sentences)",
            "## Why this fits",
            "## What I would ship",
            "## Proof of work",
        )
        x_label = "## X / social post"
        links_label = "## Links"
    sections = [h1, h2, h3, pitch, h4]
    sections += [f"- {w}" for w in why_list] or [template_draft(opp, profile, lang).split("## ")[2].strip()]
    sections += [h5, *[f"- {x}" for x in plan], h6]
    for p in projects:
        sections.append(f"- **{p.get('name')}** — {p.get('one_liner')} · {p.get('url')}")
    sections += [links_label, f"- GitHub: https://github.com/{profile.get('github', profile.get('name', 'attacker-code'))}"]
    sections += [x_label, xpost]
    return {"text": "\n\n".join(sections) + "\n", "provider": "openrouter", "model": settings.get("llm_model")}


def generate_draft(store, opp: dict, profile: dict, lang: str = "en") -> dict:
    lang = "es" if lang == "es" else "en"
    llm = None
    try:
        llm = llm_draft(store, opp, profile, lang)
    except Exception:  # noqa: BLE001
        llm = None
    if llm:
        return {"lang": lang, "text": llm["text"], "provider": "openrouter", "model": llm.get("model"), "created_at": time.time()}
    return {"lang": lang, "text": template_draft(opp, profile, lang), "provider": "template", "created_at": time.time()}
