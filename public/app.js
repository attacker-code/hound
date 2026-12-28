/* Cazador front-end — vanilla JS, no build step. */
"use strict";

/* ------------------------------------------------------------------ i18n */
const I18N = {
  en: {
    ribbon: "personal opportunity agent · lives on a Fly.io Sprite",
    nav_briefing: "Briefing", nav_radar: "Radar", nav_pipeline: "Pipeline", nav_studio: "Studio", nav_chat: "Ask", nav_settings: "Settings",
    hunt_btn: "Hunt now", hunting: "Hunting…", conn_ok: "{n} connectors · 0 keys", conn_none: "no connectors yet",
    hero_kicker: "hunt report", hero_h1a: "Good morning. I hunted", hero_h1b: "while you slept.",
    hero_lede: "I scanned live sources and found <b>{active} open opportunities</b>: <b>{eligible} are eligible for you</b>, <b>{closing} close within 7 days</b> and I left <b>{drafts} draft(s)</b> ready. I ruled out <b>{blocked}</b> that are not open to Argentina.",
    hero_hunt: "Hunt again", hero_publish: "Publish report to GitHub", hero_view_radar: "Open full radar",
    hero_note: "Last run: {when} · {sources} · generated {mode}",
    stat_active: "open opportunities", stat_eligible: "eligible for you", stat_closing: "close within 7d", stat_drafts: "drafts ready", stat_blocked: "ruled out by region",
    stat_active_h: "live in your board", stat_eligible_h: "global or LatAm", stat_closing_h: "need a decision now", stat_drafts_h: "written for you", stat_blocked_h: "not open to Argentina",
    picks_title: "Today's catch", picks_sub: "Top picks for your profile — show your work and let the agent write the first draft.", picks_stamp: "ranked for you",
    no_picks: "Nothing scored yet.", no_picks_sub: "Hit Hunt now to fetch live opportunities.",
    pick_open: "Open", pick_draft: "Draft", pick_shortlist: "★ Shortlist", pick_drafted: "Draft ready",
    closing_title: "Closing soon", closing_sub: "Eligible opportunities with a deadline in the next 14 days", closing_empty: "Nothing closes in the next 14 days.",
    blocked_title: "Ruled out for you", blocked_sub: "Region-locked listings caught by the eligibility guard",
    radar_title: "Radar", radar_desc: "Every live listing, scored against your profile. Blips are colored by fit.", radar_top: "top score",
    leg_priority: "priority", leg_good: "good fit", leg_review: "review", leg_blocked: "ruled out",
    run_title: "Last run", run_mode: "mode", run_sources: "sources", run_drafts: "new drafts", run_duration: "took",
    run_none: "No hunt yet. Press Hunt now.", run_seed: "Showing the seed snapshot captured {when}. Press Hunt now to refresh live.", run_failed: "Last hunt failed: {err}",
    progress_title: "Hunting live…", progress_hint: "Fetching Condor Nest, Superteam Earn and Solana Hackathons, scoring, drafting.",
    conn_mini_title: "Connectors", conn_mini_note: "Provider keys stay in Fly's control plane — 0 keys inside the Sprite.", conn_manage: "Security proof →",
    cc_connected: "connected", cc_off: "not connected", cc_managed: "managed by Sprites", cc_gateway: "via gateway", cc_env: "local mock",
    footer_note: "A personal agent living on a Fly.io Sprite. Credentials stay outside. dUSDC-free, no real money involved.",
    radar_kicker: "the radar", radar_h1a: "Every open call,", radar_h1b: "scored for you.",
    radar_lede: "Live listings from Condor Nest, Superteam Earn and Solana Hackathons. The eligibility guard blocks region-only listings; your decisions tune the ranking.",
    f_all: "All", f_eligible: "Eligible", f_closing: "Closing ≤10d", f_drafts: "Drafts", f_blocked: "Ruled out", f_hackathon: "Hackathons", f_bounty: "Bounties", f_grant: "Grants",
    sort_score: "Sort: best fit", sort_deadline: "Sort: deadline", sort_prize: "Sort: prize", sort_new: "Sort: newly seen",
    search_ph: "Search title, topic or sponsor…", showing: "{n} shown",
    empty_title: "No matches in the current filter.", empty_text: "Try another filter or clear the search.",
    m_prize: "prize", m_closes: "closes", m_score: "fit", m_submissions: "subs", m_registered: "registered", no_deadline: "no deadline", closed: "closed", tba: "TBA",
    a_draft: "Draft", a_redraft: "Redraft", a_open: "Open ↗", a_publish: "Publish to GitHub", a_unpublish: "…",
    draft_ready: "draft ready", view_draft: "Edit draft →", published_on: "Published on GitHub",
    req_more: "Requirements", unknown_elig: "Check eligibility", ineligible: "Not eligible from Argentina", expired: "Closed",
    st_new: "New", st_shortlist: "Shortlist", st_drafting: "Drafting", st_applied: "Applied", st_won: "Won", st_lost: "Lost", st_skipped: "Skipped",
    pipe_kicker: "the pipeline", pipe_h1a: "From radar", pipe_h1b: "to submitted.", pipe_lede: "Move opportunities as you act on them. Your choices teach Cazador which topics you care about.",
    pipe_new: "Radar", pipe_shortlist: "Shortlist", pipe_drafting: "Drafting", pipe_applied: "Applied", pipe_results: "Results / skipped", pipe_empty: "Nothing here yet",
    studio_kicker: "the studio", studio_h1a: "First drafts,", studio_h1b: "ready to send.", studio_lede: "Cazador drafts applications from your profile and proof of work. Edit, regenerate in EN/ES, then publish to GitHub through the connector — the token never enters the Sprite.",
    studio_none_title: "Pick an opportunity to open the studio.", studio_none_text: "Drafts appear here automatically after a hunt for high-fit picks.",
    studio_empty: "No opportunities available yet.",
    gen_en: "Write EN", gen_es: "Write ES", tab_edit: "Edit", tab_preview: "Preview", save: "Save changes", save_publish: "Save & publish", copy: "Copy", download: ".md", open_source: "Open listing ↗",
    provider_template: "rules template", provider_openrouter: "OpenRouter connector", provider_manual: "edited by you", draft_lang: "lang",
    published_link: "Published on GitHub", no_draft_yet: "No draft yet for this listing. Generate one in English or Spanish.",
    saved_toast: "Draft saved", copied_toast: "Copied to clipboard", published_toast: "Issue opened on GitHub", generated_toast: "Draft ready",
    generate_first: "Write the first draft to edit it.",
    publish_hint: "Publishes as a GitHub issue in {repo} through the Sprites gateway.",
    chat_kicker: "ask cazador", chat_h1a: "Talk to the", chat_h1b: "agent.", chat_lede: "Answers are grounded in your saved board. With OpenRouter connected it uses the LLM; otherwise it falls back to deterministic rules.",
    chat_ph: "Ask about deadlines, fit, regions, drafts…", chat_send: "Send", chat_empty_t: "Ask me what to do next.",
    chat_empty_s: "I know every listing on your board, what closes soon, what I ruled out and which drafts are waiting.",
    q1: "What closes this week?", q2: "What are my best picks today?", q3: "What did you rule out by region?", q4: "Which drafts are ready?",
    chat_rules: "rules mode", chat_llm: "openrouter connector", typing: "Cazador is thinking…",
    set_kicker: "profile & security", set_h1a: "Tune the hunter.", set_h1b: "Keep keys out.",
    set_lede: "Your profile and feedback shape the scores. The Sprite holds memory, the board and the drafts — never a provider credential.",
    prof_title: "Your profile", prof_sub: "Used for scoring, drafts and chat context",
    p_name: "handle", p_location: "location", p_headline: "headline", p_focus: "focus topics (comma separated)", p_avoid: "avoid topics",
    p_skills: "skills", p_notes: "notes for drafts", p_github: "GitHub handle", p_hours: "hours / week", p_min_prize: "min prize (USD)",
    p_projects: "proof of work", p_add_project: "+ Add project", p_proj_name: "name", p_proj_url: "url", p_proj_desc: "one-liner", p_proj_tags: "tags",
    save_profile: "Save profile", profile_saved: "Profile saved — scores recomputed",
    conn_title: "Connectors", conn_sub: "Credential isolation is the point: the Sprite calls the gateway, Fly attaches the key.",
    conn_refresh: "Refresh", conn_how: "Inside this Sprite every call goes to http://sprite.internal/v1/gateway/<provider>/<connection>/<path>. Nothing is stored locally.",
    conn_hint_off: "Add it in the Fly dashboard → Sprites → Connectors and grant access to sprites named cazador* or with the right label.",
    proof_title: "Key-free proof", proof_big: "{n} provider keys in this Sprite", proof_scan: "{files} files scanned · env vars checked · secrets are never printed",
    sc_title: "Self-check", sc_env: "No provider credentials in environment", sc_files: "No key-like secrets in the Sprite filesystem", sc_gateway: "Connector gateway is active",
    calls_title: "Gateway call log", calls_sub: "Every external call made through a connector (no tokens logged)", calls_none: "No connector calls yet.",
    settings_title: "Agent settings", s_llm: "Use OpenRouter connector for drafts and chat", s_model: "OpenRouter model", s_repo: "GitHub repo for published drafts", save_settings: "Save settings", settings_saved: "Settings saved",
    auto_title: "While you sleep", auto_text: "A Sprite automation wakes Cazador every day at <b>08:00 ART</b>. On wake it fetches sources, scores, drafts two applications and updates this dashboard — then the Sprite can go back to sleep.",
    auto_schedule: "cron", auto_tz: "timezone", auto_sprite: "running on", auto_local: "local dev / non-Sprite", auto_sprite_yes: "Fly.io Sprite", auto_next: "next wake",
    selfcheck_zero: "0 keys", selfcheck_has: "CHECK", prove_more: "Full details in Connections & security →",
    chat_clear: "Clear chat",
    confirm_reset: "Reset?",
  },
  es: {
    ribbon: "agente personal de oportunidades · vive en un Fly.io Sprite",
    nav_briefing: "Parte", nav_radar: "Radar", nav_pipeline: "Pipeline", nav_studio: "Estudio", nav_chat: "Preguntar", nav_settings: "Ajustes",
    hunt_btn: "Cazar ahora", hunting: "Cazando…", conn_ok: "{n} conectores · 0 claves", conn_none: "sin conectores",
    hero_kicker: "parte de caza", hero_h1a: "Buen día. Salí a cazar", hero_h1b: "mientras dormías.",
    hero_lede: "Escaneé fuentes en vivo y encontré <b>{active} oportunidades abiertas</b>: <b>{eligible} son elegibles para vos</b>, <b>{closing} cierran en 7 días</b> y te dejé <b>{drafts} borrador(es)</b> listos. Descarté <b>{blocked}</b> que no están abiertas a Argentina.",
    hero_hunt: "Cazar de nuevo", hero_publish: "Publicar parte en GitHub", hero_view_radar: "Abrir radar completo",
    hero_note: "Última corrida: {when} · {sources} · generado en modo {mode}",
    stat_active: "oportunidades abiertas", stat_eligible: "elegibles para vos", stat_closing: "cierran en 7 días", stat_drafts: "borradores listos", stat_blocked: "descartadas por región",
    stat_active_h: "vivas en tu tablero", stat_eligible_h: "globales o LatAm", stat_closing_h: "necesitan decisión ya", stat_drafts_h: "escritos para vos", stat_blocked_h: "no abiertas a Argentina",
    picks_title: "Presas de hoy", picks_sub: "Mejores opciones para tu perfil — mostrales tu trabajo y dejá que el agente escriba el primer borrador.", picks_stamp: "rankeadas para vos",
    no_picks: "Todavía no hay nada puntuado.", no_picks_sub: "Tocá Cazar ahora para traer oportunidades en vivo.",
    pick_open: "Abrir", pick_draft: "Borrador", pick_shortlist: "★ Guardar", pick_drafted: "Borrador listo",
    closing_title: "Cierran pronto", closing_sub: "Oportunidades elegibles con fecha en los próximos 14 días", closing_empty: "No cierra nada en los próximos 14 días.",
    blocked_title: "Descartadas para vos", blocked_sub: "Listados solo-regionales detectados por el guard de elegibilidad",
    radar_title: "Radar", radar_desc: "Todos los listados vivos, puntuados contra tu perfil. Los puntos se colorean por encaje.", radar_top: "mejor score",
    leg_priority: "prioridad", leg_good: "buen encaje", leg_review: "revisar", leg_blocked: "descartada",
    run_title: "Última corrida", run_mode: "modo", run_sources: "fuentes", run_drafts: "borradores nuevos", run_duration: "tardó",
    run_none: "Todavía no cazó. Tocá Cazar ahora.", run_seed: "Mostrando la foto semilla capturada el {when}. Tocá Cazar ahora para refrescar en vivo.", run_failed: "La última caza falló: {err}",
    progress_title: "Cazando en vivo…", progress_hint: "Trayendo Condor Nest, Superteam Earn y Solana Hackathons, puntuando y redactando.",
    conn_mini_title: "Conectores", conn_mini_note: "Las claves viven en el plano de control de Fly — 0 claves dentro del Sprite.", conn_manage: "Prueba de seguridad →",
    cc_connected: "conectado", cc_off: "sin conectar", cc_managed: "manejado por Sprites", cc_gateway: "vía gateway", cc_env: "mock local",
    footer_note: "Agente personal viviendo en un Fly.io Sprite. Las credenciales quedan afuera. Sin dinero real de por medio.",
    radar_kicker: "el radar", radar_h1a: "Cada convocatoria,", radar_h1b: "puntuada para vos.",
    radar_lede: "Listados en vivo de Condor Nest, Superteam Earn y Solana Hackathons. El guard de elegibilidad bloquea los solo-regionales; tus decisiones ajustan el ranking.",
    f_all: "Todas", f_eligible: "Elegibles", f_closing: "Cierran ≤10d", f_drafts: "Borradores", f_blocked: "Descartadas", f_hackathon: "Hackathons", f_bounty: "Bounties", f_grant: "Grants",
    sort_score: "Orden: mejor encaje", sort_deadline: "Orden: cierre", sort_prize: "Orden: premio", sort_new: "Orden: nuevas",
    search_ph: "Buscá título, tema o sponsor…", showing: "{n} mostradas",
    empty_title: "No hay resultados con este filtro.", empty_text: "Probá otro filtro o limpiá la búsqueda.",
    m_prize: "premio", m_closes: "cierra", m_score: "encaje", m_submissions: "envíos", m_registered: "inscriptos", no_deadline: "sin fecha", closed: "cerrada", tba: "a anunciar",
    a_draft: "Borrador", a_redraft: "Rehacer", a_open: "Abrir ↗", a_publish: "Publicar en GitHub", a_unpublish: "…",
    draft_ready: "borrador listo", view_draft: "Editar borrador →", published_on: "Publicado en GitHub",
    req_more: "Requisitos", unknown_elig: "Revisar elegibilidad", ineligible: "No elegible desde Argentina", expired: "Cerrada",
    st_new: "Nueva", st_shortlist: "Guardada", st_drafting: "Redactando", st_applied: "Enviada", st_won: "Ganada", st_lost: "Perdida", st_skipped: "Descartada",
    pipe_kicker: "el pipeline", pipe_h1a: "Del radar", pipe_h1b: "a enviada.", pipe_lede: "Mové las oportunidades a medida que actuás. Tus decisiones le enseñan a Cazador qué temas te importan.",
    pipe_new: "Radar", pipe_shortlist: "Guardadas", pipe_drafting: "Redactando", pipe_applied: "Enviadas", pipe_results: "Resultados / descartadas", pipe_empty: "Nada por acá todavía",
    studio_kicker: "el estudio", studio_h1a: "Primeros borradores,", studio_h1b: "listos para enviar.", studio_lede: "Cazador redacta postulaciones con tu perfil y prueba de trabajo. Editá, regenerá en EN/ES y publicá en GitHub por el conector — el token nunca entra al Sprite.",
    studio_none_title: "Elegí una oportunidad para abrir el estudio.", studio_none_text: "Los borradores aparecen acá solos después de una caza para las mejores opciones.",
    studio_empty: "Todavía no hay oportunidades disponibles.",
    gen_en: "Escribir EN", gen_es: "Escribir ES", tab_edit: "Editar", tab_preview: "Vista", save: "Guardar cambios", save_publish: "Guardar y publicar", copy: "Copiar", download: ".md", open_source: "Abrir listado ↗",
    provider_template: "plantilla por reglas", provider_openrouter: "conector OpenRouter", provider_manual: "editado por vos", draft_lang: "idioma",
    published_link: "Publicado en GitHub", no_draft_yet: "Todavía no hay borrador para este listado. Generá uno en inglés o español.",
    saved_toast: "Borrador guardado", copied_toast: "Copiado al portapapeles", published_toast: "Issue creado en GitHub", generated_toast: "Borrador listo",
    generate_first: "Escribí el primer borrador para editarlo.",
    publish_hint: "Se publica como issue de GitHub en {repo} a través del gateway de Sprites.",
    chat_kicker: "preguntale a cazador", chat_h1a: "Hablá con", chat_h1b: "el agente.", chat_lede: "Las respuestas se basan en tu tablero guardado. Con OpenRouter conectado usa el LLM; si no, cae a reglas determinísticas.",
    chat_ph: "Preguntá por cierres, encaje, regiones, borradores…", chat_send: "Enviar", chat_empty_t: "Preguntame qué hacer ahora.",
    chat_empty_s: "Conozco cada listado de tu tablero, lo que cierra pronto, lo que descarté y qué borradores esperan.",
    q1: "¿Qué cierra esta semana?", q2: "¿Cuáles son mis mejores presas hoy?", q3: "¿Qué descartaste por región?", q4: "¿Qué borradores tengo?",
    chat_rules: "modo reglas", chat_llm: "conector openrouter", typing: "Cazador está pensando…",
    set_kicker: "perfil y seguridad", set_h1a: "Ajustá al cazador.", set_h1b: "Sacá las claves.",
    set_lede: "Tu perfil y tus decisiones moldean los scores. El Sprite guarda memoria, el tablero y los borradores — nunca una credencial de proveedor.",
    prof_title: "Tu perfil", prof_sub: "Se usa para puntuar, redactar y dar contexto al chat",
    p_name: "usuario", p_location: "ubicación", p_headline: "titular", p_focus: "temas de foco (separados por coma)", p_avoid: "temas a evitar",
    p_skills: "skills", p_notes: "notas para borradores", p_github: "usuario de GitHub", p_hours: "horas / semana", p_min_prize: "premio mínimo (USD)",
    p_projects: "prueba de trabajo", p_add_project: "+ Agregar proyecto", p_proj_name: "nombre", p_proj_url: "url", p_proj_desc: "una línea", p_proj_tags: "tags",
    save_profile: "Guardar perfil", profile_saved: "Perfil guardado — scores recalculados",
    conn_title: "Conectores", conn_sub: "El aislamiento de credenciales es el punto: el Sprite llama al gateway, Fly adjunta la clave.",
    conn_refresh: "Refrescar", conn_how: "Dentro de este Sprite cada llamada va a http://sprite.internal/v1/gateway/<provider>/<connection>/<path>. No se guarda nada localmente.",
    conn_hint_off: "Agregalo en el dashboard de Fly → Sprites → Connectors y dale acceso a sprites llamados cazador* o con el label correcto.",
    proof_title: "Prueba sin claves", proof_big: "{n} claves de proveedor en este Sprite", proof_scan: "{files} archivos escaneados · variables de entorno revisadas · los secretos nunca se imprimen",
    sc_title: "Auto-chequeo", sc_env: "Sin credenciales de proveedor en el entorno", sc_files: "Sin secretos en el filesystem del Sprite", sc_gateway: "El gateway de conectores está activo",
    calls_title: "Log de llamadas al gateway", calls_sub: "Cada llamada externa hecha por un conector (no se loguean tokens)", calls_none: "Todavía no hay llamadas a conectores.",
    settings_title: "Ajustes del agente", s_llm: "Usar conector OpenRouter para borradores y chat", s_model: "Modelo en OpenRouter", s_repo: "Repo GitHub para borradores publicados", save_settings: "Guardar ajustes", settings_saved: "Ajustes guardados",
    auto_title: "Mientras dormís", auto_text: "Una automatización del Sprite despierta a Cazador todos los días a las <b>08:00 ART</b>. Al despertar trae fuentes, puntúa, redacta dos postulaciones y actualiza este tablero — y el Sprite puede volver a dormir.",
    auto_schedule: "cron", auto_tz: "zona horaria", auto_sprite: "corriendo en", auto_local: "dev local / no-Sprite", auto_sprite_yes: "Fly.io Sprite", auto_next: "próximo despertar",
    selfcheck_zero: "0 claves", selfcheck_has: "REVISAR", prove_more: "Detalle completo en Conexiones y seguridad →",
    chat_clear: "Limpiar chat",
    confirm_reset: "¿Reiniciar?",
  },
};

const REASONS = {
  en: {
    focus_match: "Matches your focus: {param}", avoid_topic: "Off-focus topic for you ({param})",
    prize_high: "Strong prize: {param}", prize_good: "Prize: {param}", prize_small: "Small prize: {param}", prize_tba: "Official prize to be announced", prize_unknown: "Prize not listed",
    illiquid_prize: "Prize is paid in {param} — illiquid / non-USD", closes_very_soon: "Closes within 72h ({param} days)", closes_soon: "Closes in {param} days", closes_2w: "Closes in {param} days", closes_month: "Closes in {param} days",
    no_deadline: "No hard deadline listed", expired: "Already closed", low_competition: "Low competition: {param} submissions", some_competition: "{param} submissions so far", crowded: "Crowded: {param} submissions",
    eligible: "You are eligible (global / LatAm)", eligibility_unknown: "Eligibility needs a quick check", regional_block: "Not eligible from Argentina: {param}",
    requires_traction: "Needs existing production volume — not a fit today", seeking_sponsors: "Not scheduled yet (still seeking sponsors)", research_competition: "Research/ML benchmark rather than a product build",
    local_event: "Local event in Argentina", travel_required: "In-person abroad (travel required)", strategic_pq: "Strategic: Solana's post-quantum track", learned_preference: "Learned from your decisions ({param})",
  },
  es: {
    focus_match: "Encaja con tu foco: {param}", avoid_topic: "Tema fuera de foco ({param})",
    prize_high: "Premio fuerte: {param}", prize_good: "Premio: {param}", prize_small: "Premio chico: {param}", prize_tba: "Premio oficial a anunciar", prize_unknown: "Premio no publicado",
    illiquid_prize: "Premio pagado en {param} — ilíquido / no USD", closes_very_soon: "Cierra en menos de 72 h ({param} días)", closes_soon: "Cierra en {param} días", closes_2w: "Cierra en {param} días", closes_month: "Cierra en {param} días",
    no_deadline: "Sin fecha límite publicada", expired: "Ya cerró", low_competition: "Poca competencia: {param} envíos", some_competition: "{param} envíos por ahora", crowded: "Muy concurrido: {param} envíos",
    eligible: "Sos elegible (global / LatAm)", eligibility_unknown: "Revisar requisitos de elegibilidad", regional_block: "No elegible desde Argentina: {param}",
    requires_traction: "Exige volumen de producción — no aplica hoy", seeking_sponsors: "Todavía no está agendado (busca sponsors)", research_competition: "Competencia de research/ML, no de producto",
    local_event: "Evento local en Argentina", travel_required: "Presencial en el exterior (requiere viaje)", strategic_pq: "Estratégico: el carril post-cuántico de Solana", learned_preference: "Aprendido de tus decisiones ({param})",
  },
};

/* ------------------------------------------------------------------ state */
let state = null;
let lang = (() => {
  const q = new URLSearchParams(location.search).get("lang");
  if (q === "en" || q === "es") return q;
  const saved = localStorage.getItem("cazador.lang");
  if (saved === "en" || saved === "es") return saved;
  return (navigator.language || "en").toLowerCase().startsWith("es") ? "es" : "en";
})();
let view = (() => {
  const h = (location.hash || "").replace("#", "");
  return ["briefing", "radar", "pipeline", "studio", "chat", "settings"].includes(h) ? h : "briefing";
})();
let radarFilter = "all", radarSort = "score", search = "";
let studioSel = null, studioTab = "edit";
let draftEdit = {};
let busyDraft = null, busyPublish = null, busyBriefing = false;
let chatPending = false, pendingUser = null;
let pollTimer = null;
let wasRunning = false;
let ugly = localStorage.getItem("cazador.ugly") === "1";

const $ = (id) => document.getElementById(id);
function t(key, vars) {
  let s = (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key;
  if (vars) for (const k of Object.keys(vars)) s = s.replaceAll("{" + k + "}", String(vars[k]));
  return s;
}
function esc(s) {
  return String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
function attr(s) { return esc(s).replace(/\n/g, " "); }
function safeId(id) { return String(id).replace(/[^a-zA-Z0-9_:-]/g, ""); }

async function api(method, path, body) {
  const res = await fetch(path, { method, headers: body ? { "content-type": "application/json" } : undefined, body: body ? JSON.stringify(body) : undefined });
  let data = {};
  try { data = await res.json(); } catch (_) { data = { error: res.statusText }; }
  if (!res.ok) throw new Error(data.error || data.detail || `HTTP ${res.status}`);
  return data;
}

function toast(msg, tone = "ok", link) {
  const host = $("toastHost");
  const el = document.createElement("div");
  el.className = "toast " + (tone === "err" ? "err" : "ok");
  el.innerHTML = `<span>${esc(msg)}</span>` + (link ? ` <a href="${attr(link)}" target="_blank" rel="noreferrer">↗</a>` : "");
  host.appendChild(el);
  setTimeout(() => { el.style.opacity = "0"; el.style.transition = "opacity .3s"; setTimeout(() => el.remove(), 320); }, link ? 8000 : 4200);
}

/* ------------------------------------------------------------------ format helpers */
function reasonText(r) {
  const table = REASONS[lang] || REASONS.en;
  const tpl = table[r.code] || String(r.code || "").replaceAll("_", " ");
  return tpl.replaceAll("{param}", r.param == null ? "" : String(r.param));
}
function reasonsFor(o, limit = 3, skipEligible = true) {
  let rs = (o.reasons || []).filter((r) => !(skipEligible && r.code === "eligible"));
  rs = rs.filter((r) => r.code !== "prize_unknown");
  return rs.slice(0, limit);
}
function reasonsHtml(o, limit = 3) {
  return reasonsFor(o, limit).map((r) => {
    const d = Number(r.delta || 0);
    const cls = d > 0 ? "pos" : d < 0 ? "neg" : "";
    return `<div class="why-line ${cls}">${esc(reasonText(r))}</div>`;
  }).join("");
}
function fmtDeadline(iso, withTime = true) {
  if (!iso) return t("no_deadline");
  const d = new Date(iso);
  if (isNaN(d)) return String(iso).slice(0, 10);
  try {
    const opts = { day: "numeric", month: "short", timeZone: "America/Argentina/Buenos_Aires" };
    if (withTime) { opts.hour = "2-digit"; opts.minute = "2-digit"; opts.hour12 = false; }
    return new Intl.DateTimeFormat(lang === "es" ? "es-AR" : "en-US", opts).format(d).replace(",", "") + (withTime ? " ART" : "");
  } catch (_) { return String(d).slice(0, 16); }
}
function daysLabel(o) {
  if (o.expired) return t("closed");
  const d = o.days_left;
  if (d == null) return t("no_deadline");
  if (d < 0) return t("closed");
  if (d < 1) return lang === "es" ? `en ${Math.max(1, Math.round(d * 24))} h` : `in ${Math.max(1, Math.round(d * 24))}h`;
  return lang === "es" ? `en ${Math.round(d)} días` : `in ${Math.round(d)}d`;
}
function kindLabel(k) {
  const map = { hackathon: lang === "es" ? "hackathon" : "hackathon", bounty: "bounty", grant: "grant", project: "project" };
  return map[k] || k || "";
}
function fmtPrize(o) {
  const s = (o.prize_text || "").trim();
  if (!s) return t("tba");
  return s.length > 34 ? s.slice(0, 32) + "…" : s;
}
function fmtWhen(ts) {
  if (!ts) return "—";
  const d = new Date(ts);
  return d.toLocaleTimeString(lang === "es" ? "es-AR" : "en-US", { hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false, timeZone: "America/Argentina/Buenos_Aires" });
}
function validUrl(u) { return /^https?:\/\//i.test(u || ""); }

function md(text) {
  const lines = String(text || "").replace(/\r/g, "").split("\n");
  let html = "", inList = false;
  const inline = (s) => {
    let x = esc(s);
    x = x.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    x = x.replace(/(^|[\s(])_([^_]+)_/g, "$1<em>$2</em>");
    x = x.replace(/(https?:\/\/[^\s<)]+)/g, (m) => `<a href="${m}" target="_blank" rel="noreferrer">${m}</a>`);
    return x;
  };
  for (let raw of lines) {
    const line = raw.replace(/\s+$/, "");
    if (/^###\s+/.test(line)) { if (inList) { html += "</ul>"; inList = false; } html += `<h3>${inline(line.slice(4))}</h3>`; }
    else if (/^##\s+/.test(line)) { if (inList) { html += "</ul>"; inList = false; } html += `<h2>${inline(line.slice(3))}</h2>`; }
    else if (/^#\s+/.test(line)) { if (inList) { html += "</ul>"; inList = false; } html += `<h1>${inline(line.slice(2))}</h1>`; }
    else if (/^\s*[-*]\s+/.test(line)) { if (!inList) { html += "<ul>"; inList = true; } html += `<li>${inline(line.replace(/^\s*[-*]\s+/, ""))}</li>`; }
    else if (line.trim() === "") { if (inList) { html += "</ul>"; inList = false; } }
    else { if (inList) { html += "</ul>"; inList = false; } html += `<p>${inline(line)}</p>`; }
  }
  if (inList) html += "</ul>";
  return html;
}

function ringHtml(o, size = 64) {
  const score = Math.max(0, Math.min(100, Number(o.score || 0)));
  const r = 27, c = 2 * Math.PI * r, off = c * (1 - score / 100);
  const label = o.score_label || "low";
  const title = `${t("m_score")} ${score}/100`;
  return `<div class="ring ${label}" style="width:${size}px;height:${size}px" title="${attr(title)}">
    <svg viewBox="0 0 64 64" width="${size}" height="${size}">
      <circle class="ring-track" cx="32" cy="32" r="${r}" fill="none" stroke-width="3.6"></circle>
      <circle class="ring-val" cx="32" cy="32" r="${r}" fill="none" stroke-width="3.6" stroke-dasharray="${c.toFixed(1)}" stroke-dashoffset="${off.toFixed(1)}"></circle>
    </svg>
    <span class="ring-num" style="font-size:${Math.round(size * 0.33)}px">${Math.round(score)}</span>
  </div>`;
}

function badgesHtml(o) {
  const out = [];
  if (o.eligibility === "regional") out.push(`<span class="stamp stamp-red">${esc(t("ineligible"))}</span>`);
  else if (o.expired) out.push(`<span class="stamp stamp-gray">${esc(t("expired"))}</span>`);
  else if (o.eligibility === "unknown") out.push(`<span class="stamp stamp-gold">${esc(t("unknown_elig"))}</span>`);
  else if ((o.score || 0) >= 75) out.push(`<span class="stamp stamp-rust">${lang === "es" ? "apta · prioridad" : "eligible · priority"}</span>`);
  else if ((o.score || 0) >= 55) out.push(`<span class="stamp stamp-forest">${lang === "es" ? "apta" : "eligible"}</span>`);
  else out.push(`<span class="stamp stamp-ink">${lang === "es" ? "revisar" : "review"}</span>`);
  if (o.status && ["shortlist", "drafting", "applied", "won", "lost"].includes(o.status)) out.push(`<span class="stamp stamp-blue">${esc(t("st_" + o.status))}</span>`);
  if (o.status === "skipped") out.push(`<span class="stamp stamp-gray">${esc(t("st_skipped"))}</span>`);
  return out.join("");
}

function isTyping() {
  const el = document.activeElement;
  return !!(el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA" || el.isContentEditable));
}

/* ------------------------------------------------------------------ data derived */
function activeList() { return (state.opportunities || []).filter((o) => !o.expired && !(o.still_listed === false && (o.status || "new") === "new")); }
function eligibleTop(n = 3) {
  return activeList().filter((o) => o.eligibility === "open" && (o.score || 0) > 0).sort((a, b) => (b.score || 0) - (a.score || 0)).slice(0, n);
}
function eligibleClosing(maxDays = 14) {
  return activeList().filter((o) => o.eligibility === "open" && typeof o.days_left === "number" && o.days_left >= 0 && o.days_left <= maxDays)
    .sort((a, b) => (a.days_left || 0) - (b.days_left || 0));
}

/* ------------------------------------------------------------------ chrome */
const NAV = [["briefing", "nav_briefing", "◉"], ["radar", "nav_radar", "⌖"], ["pipeline", "nav_pipeline", "▤"], ["studio", "nav_studio", "✎"], ["chat", "nav_chat", "✉"], ["settings", "nav_settings", "⚙"]];

function renderChrome() {
  if (!state) return;
  const nav = $("mainNav");
  const counts = {
    radar: state.stats.eligible || 0,
    studio: state.stats.drafts || 0,
  };
  nav.innerHTML = NAV.map(([k, key]) => `<button class="nav-btn ${view === k ? "active" : ""}" onclick="go('${k}')">${esc(t(key))}${counts[k] ? ` <span class="nav-count">${counts[k]}</span>` : ""}</button>`).join("");
  const conns = (state.connectors && state.connectors.connections) || [];
  const nConnected = conns.filter((c) => c.connected).length;
  const pill = $("connPill");
  pill.className = "pill pill-conn" + (nConnected ? "" : " warn");
  pill.innerHTML = `<span class="dot"></span>${esc(nConnected ? t("conn_ok", { n: nConnected }) : t("conn_none"))}`;
  const btn = $("huntBtn");
  const running = !!(state.meta && state.meta.hunt_running);
  btn.disabled = running;
  btn.innerHTML = running ? `<span class="spin-ico">◌</span> ${esc(t("hunting"))}` : `⌖ ${esc(t("hunt_btn"))}`;
  $("langToggle").textContent = lang === "es" ? "EN" : "ES";
  $("ribbonText").textContent = ugly ? "🎄 ¡MODO SUÉTER FEO ACTIVADO! 🎅 CAZADOR NAVIDEÑO 🎁" : t("ribbon");
  document.title = ugly ? "🎄 Cazador — Ugly Sweater Mode 🎅" : "Cazador — personal opportunity agent on a Sprite";
  $("footerNote").textContent = t("footer_note");
  $("footerVersion").textContent = "v" + (state.version || "1.0");
  document.documentElement.lang = lang;
  document.body.classList.toggle("ugly", ugly);
}

function render() {
  if (!state) return;
  const main = $("main");
  let html = "";
  if (view === "briefing") html = renderBriefing();
  else if (view === "radar") html = renderRadar();
  else if (view === "pipeline") html = renderPipeline();
  else if (view === "studio") html = renderStudio();
  else if (view === "chat") html = renderChat();
  else if (view === "settings") html = renderSettings();
  main.innerHTML = html;
  renderChrome();
  if (view === "chat") { const box = $("chatMessages"); if (box) box.scrollTop = box.scrollHeight; const inp = $("chatInput"); if (inp && !chatPending) inp.focus(); }
}

/* ------------------------------------------------------------------ briefing */
function progressBox() {
  if (!state.meta || !state.meta.hunt_running) return "";
  const prog = (state.meta.hunt_progress || []).slice(-6);
  return `<div class="hunt-progress">
    <div class="hp-title"><span class="blink"></span>${esc(t("progress_title"))}</div>
    <div style="font-size:11px;color:var(--ink-2);margin-top:4px">${esc(t("progress_hint"))}</div>
    <ul>${prog.map((p) => `<li>${fmtWhen(p.at)} — ${esc(p.label)}</li>`).join("")}</ul>
  </div>`;
}

function pickHtml(o, idx) {
  const id = safeId(o.id);
  const draftBtn = busyDraft === o.id
    ? `<button class="btn btn-xs btn-primary" disabled><span class="spin-ico">◌</span></button>`
    : o.draft
      ? `<button class="btn btn-xs" onclick="makeDraft('${id}','${o.draft.lang}')">${esc(t("pick_drafted"))} ↻</button>`
      : `<button class="btn btn-xs btn-primary" onclick="makeDraft('${id}')">${esc(t("pick_draft"))}</button>`;
  const shortlisted = ["shortlist", "drafting", "applied"].includes(o.status);
  return `<div class="pick">
    <div class="pick-rank">0${idx + 1}</div>
    <div class="pick-body">
      <div class="pick-badges">${badgesHtml(o)} <span class="opp-source">${esc(o.source_label)}</span></div>
      <div class="pick-title"><a href="${attr(o.url)}" target="_blank" rel="noreferrer">${esc(o.title)}</a></div>
      <div class="pick-meta">
        <span>${esc(t("m_prize"))} <b>${esc(fmtPrize(o))}</b></span>
        <span>${esc(t("m_closes"))} <b>${esc(fmtDeadline(o.deadline))}</b></span>
        <span>${esc(daysLabel(o))}</span>
        <span>${esc(o.sponsor || o.source_label)}</span>
      </div>
      <div class="pick-why">${reasonsHtml(o, 3)}</div>
    </div>
    <div class="pick-side">
      ${ringHtml(o, 56)}
      <div class="pick-actions">
        ${draftBtn}
        ${shortlisted ? "" : `<button class="btn btn-xs btn-outline" onclick="setStatus('${id}','shortlist')" title="${attr(t("pick_shortlist"))}">★</button>`}
        <a class="btn btn-xs btn-ghost" href="${attr(o.url)}" target="_blank" rel="noreferrer">↗</a>
      </div>
    </div>
  </div>`;
}

function hashStr(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return Math.abs(h); }

function radarSvgHtml() {
  const items = activeList().filter((o) => o.eligibility === "open" && (o.score || 0) > 0).sort((a, b) => (b.score || 0) - (a.score || 0)).slice(0, 14);
  const colors = { priority: "#c2561c", good: "#2d6a46", review: "#b8861f", low: "#817767" };
  const blips = items.map((o, i) => {
    const h = hashStr(o.id);
    const ang = ((h % 360) * Math.PI) / 180;
    const rad = 16 + (h % 66);
    const cx = 100 + Math.cos(ang) * rad, cy = 100 + Math.sin(ang) * rad;
    const col = colors[o.score_label] || colors.low;
    const r = (o.score || 0) >= 75 ? 5 : (o.score || 0) >= 55 ? 4 : 3;
    return `<circle class="blip" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${r}" fill="${col}" style="animation-delay:${(i * 0.22).toFixed(2)}s"><title>${esc(o.title)} — ${Math.round(o.score)}/100</title></circle>`;
  }).join("");
  return `<div class="radar-svg-box">
    <svg viewBox="0 0 200 200" aria-hidden="true">
      <defs>
        <linearGradient id="sweepG" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stop-color="#c2561c" stop-opacity="0.35"/><stop offset="1" stop-color="#c2561c" stop-opacity="0"/>
        </linearGradient>
      </defs>
      <circle cx="100" cy="100" r="88" fill="none" stroke="#c9bca4" stroke-width="1"/>
      <circle cx="100" cy="100" r="64" fill="none" stroke="#ddd3c0" stroke-width="1"/>
      <circle cx="100" cy="100" r="40" fill="none" stroke="#ddd3c0" stroke-width="1"/>
      <circle cx="100" cy="100" r="16" fill="none" stroke="#ddd3c0" stroke-width="1"/>
      <line x1="12" y1="100" x2="188" y2="100" stroke="#e0d6c3" stroke-width="1"/>
      <line x1="100" y1="12" x2="100" y2="188" stroke="#e0d6c3" stroke-width="1"/>
      <g class="radar-sweep"><path d="M100 100 L100 12 A88 88 0 0 1 176 56 Z" fill="url(#sweepG)"/><line x1="100" y1="100" x2="100" y2="12" stroke="#c2561c" stroke-width="1.6"/></g>
      ${blips}
      <circle cx="100" cy="100" r="3.2" fill="#1f3a2d"/>
    </svg>
  </div>`;
}

function renderBriefing() {
  const stats = state.stats;
  const top = eligibleTop(3);
  const closing = eligibleClosing(14).slice(0, 6);
  const blocked = activeList().filter((o) => o.eligibility === "regional").slice(0, 3);
  const last = state.meta.last_hunt;
  const running = !!state.meta.hunt_running;
  const priCount = activeList().filter((o) => o.eligibility === "open" && (o.score || 0) >= 75).length;
  const goodCount = activeList().filter((o) => o.eligibility === "open" && (o.score || 0) >= 55 && (o.score || 0) < 75).length;
  const revCount = activeList().filter((o) => o.eligibility === "open" && (o.score || 0) > 0 && (o.score || 0) < 55).length;
  const sourceSummary = last && last.sources ? Object.entries(last.sources).map(([k, v]) => `${k} ${v.count}`).join(" · ") : "—";
  const modeLabel = last ? (last.llm_mode === "openrouter" ? "OpenRouter LLM" : (lang === "es" ? "reglas (sin LLM)" : "rules (no LLM)")) : "—";
  const con = (state.connectors && state.connectors.connections) || [];
  const cc = (prov) => con.find((c) => c.provider === prov) || { provider: prov, connected: false };

  const closingHtml = closing.length ? closing.map((o) => `<div class="conn-mini-row">
      <span style="min-width:0"><a href="${attr(o.url)}" target="_blank" rel="noreferrer" style="text-decoration:none"><b class="serif" style="font-size:15px">${esc(o.title)}</b></a>
      <span class="num" style="font-size:8px;color:var(--ink-3);text-transform:uppercase;letter-spacing:.06em;display:block">${esc(fmtDeadline(o.deadline))} · ${esc(fmtPrize(o))}</span></span>
      <span class="stamp ${o.days_left <= 3 ? "stamp-red" : "stamp-gold"}" style="flex:none">${esc(daysLabel(o))}</span>
    </div>`).join("") : `<div class="muted" style="font-size:11.5px">${esc(t("closing_empty"))}</div>`;

  const blockedHtml = blocked.length ? `<div class="sheet sheet-pad" style="margin-top:16px">
      <div class="side-title-row"><div><div class="kicker">${esc(t("blocked_title"))}</div><div class="side-title" style="margin-top:4px">${esc(t("blocked_sub"))}</div></div></div>
      ${blocked.map((o) => `<div class="conn-mini-row"><span><b style="font-size:12px">${esc(o.title)}</b><br><span class="num" style="font-size:8px;text-transform:uppercase;letter-spacing:.05em;color:var(--ink-3)">${esc(o.eligibility_note || "")}</span></span><span class="stamp stamp-red" style="flex:none">✕</span></div>`).join("")}
    </div>` : "";

  return `<div class="rise">
    <div class="sheet sheet-ruled hero sheet-double">
      <div class="hero-kicker"><span class="kicker">${esc(t("hero_kicker"))}</span><span class="line"></span><span class="kicker">${esc(new Intl.DateTimeFormat(lang === "es" ? "es-AR" : "en-US", { weekday: "long", day: "numeric", month: "long", timeZone: "America/Argentina/Buenos_Aires" }).format(new Date()))}</span><span class="stamp stamp-forest" style="margin-left:6px">Fly.io Sprite</span></div>
      <h1>${esc(t("hero_h1a"))}<br><em>${esc(t("hero_h1b"))}</em></h1>
      <p class="hero-lede">${t("hero_lede", { active: stats.active, eligible: stats.eligible, closing: stats.closing_7d, drafts: stats.drafts, blocked: stats.blocked_regional })}</p>
      <div class="hero-actions">
        <button class="btn btn-primary" onclick="huntNow()" ${running ? "disabled" : ""}>${running ? `<span class="spin-ico">◌</span> ${esc(t("hunting"))}` : `⌖ ${esc(t("hero_hunt"))}`}</button>
        <button class="btn" onclick="publishBriefing()" ${busyBriefing ? "disabled" : ""}>${busyBriefing ? "…" : `⇪ ${esc(t("hero_publish"))}`}</button>
        <button class="btn btn-ghost" onclick="go('radar')">${esc(t("hero_view_radar"))} →</button>
      </div>
      <div class="hero-note">${last ? esc(t("hero_note", { when: last.finished_at_label || fmtWhen(last.finished_at), sources: sourceSummary, mode: modeLabel })) : esc(t("run_none"))}</div>
      ${progressBox()}
    </div>

    <div class="stats-strip" style="margin-top:18px">
      <div class="stat-cell"><div class="kicker">${esc(t("stat_active"))}</div><div class="stat-num">${stats.active}</div><div class="stat-hint">${esc(t("stat_active_h"))}</div></div>
      <div class="stat-cell"><div class="kicker">${esc(t("stat_eligible"))}</div><div class="stat-num forest">${stats.eligible}</div><div class="stat-hint">${esc(t("stat_eligible_h"))}</div></div>
      <div class="stat-cell"><div class="kicker">${esc(t("stat_closing"))}</div><div class="stat-num rust">${stats.closing_7d}</div><div class="stat-hint">${esc(t("stat_closing_h"))}</div></div>
      <div class="stat-cell"><div class="kicker">${esc(t("stat_drafts"))}</div><div class="stat-num">${stats.drafts}</div><div class="stat-hint">${esc(t("stat_drafts_h"))}</div></div>
      <div class="stat-cell"><div class="kicker">${esc(t("stat_blocked"))}</div><div class="stat-num" style="color:var(--red)">${stats.blocked_regional}</div><div class="stat-hint">${esc(t("stat_blocked_h"))}</div></div>
    </div>

    <div class="grid-brief">
      <div>
        <div class="section-head">
          <div><h2>${esc(t("picks_title"))}</h2><div class="sub">${esc(t("picks_sub"))}</div></div>
          <span class="stamp stamp-rust stamp-anim">${esc(t("picks_stamp"))}</span>
        </div>
        <div class="pick-list">${top.length ? top.map((o, i) => pickHtml(o, i)).join("") : `<div class="empty-state"><div class="big">${esc(t("no_picks"))}</div><div>${esc(t("no_picks_sub"))}</div></div>`}</div>

        <div class="sheet sheet-pad" style="margin-top:18px">
          <div class="side-title-row"><div><div class="kicker">${esc(t("closing_title"))}</div><div class="side-title" style="margin-top:4px">${esc(t("closing_sub"))}</div></div><span class="num" style="font-size:9px;color:var(--ink-3)">${closing.length}</span></div>
          ${closingHtml}
        </div>
        ${blockedHtml}
      </div>

      <div class="side-stack">
        <div class="sheet sheet-pad">
          <div class="side-title-row"><div class="side-title">${esc(t("radar_title"))}</div><button class="btn btn-xs btn-ghost" onclick="go('radar')">${esc(t("hero_view_radar"))} →</button></div>
          <div class="radar-wrap">
            ${radarSvgHtml()}
            <div class="radar-side">
              <div class="kicker">${esc(t("radar_top"))}</div>
              <div class="radar-top-score">${top[0] ? Math.round(top[0].score) : "—"}<span style="font-size:15px;color:var(--ink-3)">/100</span></div>
              <p>${top[0] ? esc(top[0].title) : esc(t("no_picks"))}</p>
              <div class="radar-legend">
                <span><i style="background:#c2561c"></i>${esc(t("leg_priority"))} · ${priCount}</span>
                <span><i style="background:#2d6a46"></i>${esc(t("leg_good"))} · ${goodCount}</span>
                <span><i style="background:#b8861f"></i>${esc(t("leg_review"))} · ${revCount}</span>
                <span><i style="background:#ad3529"></i>${esc(t("leg_blocked"))} · ${stats.blocked_regional}</span>
              </div>
            </div>
          </div>
        </div>

        <div class="sheet sheet-pad">
          <div class="side-title-row"><div class="side-title">${esc(t("run_title"))}</div><span class="stamp ${last && last.llm_mode === "openrouter" ? "stamp-forest" : "stamp-ink"}">${scrollModeLabel(last)}</span></div>
          ${running ? progressBox() : ""}
          ${state.meta.last_hunt_error ? `<div class="muted" style="color:var(--red);font-size:11px">${esc(t("run_failed", { err: state.meta.last_hunt_error }))}</div>` : ""}
          <ul class="log-list">
            ${(state.meta.hunt_progress || []).slice(-7).map((p) => `<li><span class="d"></span><span class="t">${fmtWhen(p.at)}</span><span>${esc(p.label)}</span></li>`).join("") || `<li><span class="t">—</span><span>${esc(t("run_none"))}</span></li>`}
          </ul>
          ${last ? `<div class="run-meta">
            <span>${esc(t("run_sources"))} <b>${esc(sourceSummary)}</b></span>
            <span>${esc(t("run_drafts"))} <b>${(last.drafts_created || []).length}</b></span>
            <span>${esc(t("run_duration"))} <b>${((last.duration_ms || 0) / 1000).toFixed(1)}s</b></span>
          </div>` : (state.meta.seeded_at ? `<div class="muted" style="font-size:10.5px;margin-top:8px">${esc(t("run_seed", { when: String(state.meta.seeded_at).slice(0, 10) }))}</div>` : "")}
        </div>

        <div class="sheet sheet-pad">
          <div class="side-title-row"><div class="side-title">${esc(t("conn_mini_title"))}</div><button class="btn btn-xs btn-ghost" onclick="go('settings')">${esc(t("conn_manage"))}</button></div>
          <div class="conn-mini">
            ${["openrouter", "github"].map((p) => { const c = cc(p); return `<div class="conn-mini-row"><span>${p === "openrouter" ? "OpenRouter (LLM)" : "GitHub"}</span><span class="state ${c.connected ? "" : "off"}"><span class="d"></span>${esc(c.connected ? (c.source === "env" ? t("cc_env") : t("cc_connected")) : t("cc_off"))}</span></div>`; }).join("")}
          </div>
          <div class="zero-keys"><b>0</b> ${esc(t("conn_mini_note"))}</div>
        </div>
      </div>
    </div>
  </div>`;
}

function scrollModeLabel(last) {
  if (!last) return "—";
  return last.llm_mode === "openrouter" ? "LLM" : (lang === "es" ? "REGLAS" : "RULES");
}

/* ------------------------------------------------------------------ radar */
function filterOpps() {
  let list = (state.opportunities || []).slice();
  if (radarFilter === "all") { list = list.filter((o) => !o.expired || ["shortlist", "drafting", "applied", "won"].includes(o.status)); }
  else if (radarFilter === "eligible") list = list.filter((o) => o.eligibility === "open" && !o.expired && (o.still_listed !== false || (o.status || "new") !== "new"));
  else if (radarFilter === "closing") list = list.filter((o) => o.eligibility === "open" && !o.expired && typeof o.days_left === "number" && o.days_left >= 0 && o.days_left <= 10);
  else if (radarFilter === "drafts") list = list.filter((o) => !!o.draft);
  else if (radarFilter === "blocked") list = list.filter((o) => o.eligibility === "regional");
  else if (radarFilter.startsWith("kind:")) { const k = radarFilter.slice(5); list = list.filter((o) => o.kind === k && (o.still_listed !== false || (o.status || "new") !== "new")); }
  if (search.trim()) {
    const q = search.trim().toLowerCase();
    list = list.filter((o) => [o.title, o.sponsor, o.requirements, (o.topics || []).join(" "), o.source_label].join(" ").toLowerCase().includes(q));
  }
  if (radarSort === "deadline") list.sort((a, b) => (a.days_left == null ? 9999 : a.days_left < 0 ? 9998 : a.days_left) - (b.days_left == null ? 9999 : b.days_left < 0 ? 9998 : b.days_left));
  else if (radarSort === "prize") list.sort((a, b) => (b.prize_usd || 0) - (a.prize_usd || 0));
  else if (radarSort === "new") list.sort((a, b) => String(b.first_seen || "").localeCompare(String(a.first_seen || "")));
  else list.sort((a, b) => (b.score || 0) - (a.score || 0) || String(a.deadline || "z").localeCompare(String(b.deadline || "z")));
  return list;
}

function statusSelect(o) {
  const id = safeId(o.id);
  const opts = ["new", "shortlist", "drafting", "applied", "won", "lost", "skipped"];
  return `<select class="select" onchange="setStatus('${id}', this.value)" title="status">${opts.map((s) => `<option value="${s}" ${o.status === s ? "selected" : ""}>${esc(t("st_" + s))}</option>`).join("")}</select>`;
}

function oppCardHtml(o) {
  const id = safeId(o.id);
  const blocked = o.eligibility === "regional" || o.expired;
  const draft = o.draft;
  const busy = busyDraft === o.id;
  const pub = busyPublish === o.id;
  const draftBtn = busy
    ? `<button class="btn btn-sm btn-primary" disabled><span class="spin-ico">◌</span></button>`
    : `<button class="btn btn-sm ${draft ? "" : "btn-primary"}" onclick="makeDraft('${id}')">${esc(draft ? t("a_redraft") : t("a_draft"))}</button>`;
  const reasons = reasonsHtml(o, 3);
  const metaBits = [];
  if (o.submissions != null) metaBits.push(`${t("m_submissions")} <b>${o.submissions}</b>`);
  if (o.registered != null) metaBits.push(`${t("m_registered")} <b>${o.registered}</b>`);
  if (o.also_on && o.also_on.length) metaBits.push(o.also_on.map(esc).join(" + "));
  const req = (o.requirements || "").trim();
  const pubLine = (o.published && o.published.url) ? `<div class="opp-draft-line"><span>✓ ${esc(t("published_on"))} #${esc(o.published.number || "")}</span><a href="${attr(o.published.url)}" target="_blank" rel="noreferrer">${esc(t("a_open"))}</a></div>` : "";
  const draftLine = draft ? `<div class="opp-draft-line"><span>✎ ${esc(t("draft_ready"))} · ${esc(draft.lang.toUpperCase())} · ${esc(providerLabel(draft.provider))}</span><button onclick="openStudio('${id}')">${esc(t("view_draft"))}</button></div>` : "";
  return `<article class="sheet opp-card ${blocked ? "blocked" : ""}">
    <div class="opp-top">
      <div class="opp-tags">${badgesHtml(o)}<span class="stamp stamp-gray">${esc(kindLabel(o.kind))}</span></div>
      <span class="opp-source">${esc(o.source_label)}${o.sponsor && o.sponsor !== o.source_label ? " · " + esc(o.sponsor) : ""}</span>
    </div>
    <h3 class="opp-title"><a href="${attr(o.url)}" target="_blank" rel="noreferrer">${esc(o.title)}</a></h3>
    <div class="opp-metrics">
      <div class="metric"><span class="m-label">${esc(t("m_prize"))}</span><span class="m-val">${esc(fmtPrize(o))}</span></div>
      <div class="metric"><span class="m-label">${esc(t("m_closes"))}</span><span class="m-val" style="font-size:17px">${esc(fmtDeadline(o.deadline, false))}</span><span class="m-label">${esc(daysLabel(o))}</span></div>
      ${metaBits.length ? `<div class="metric"><span class="m-label">${esc(metaBits.join(" · ").replace(/<[^>]+>/g, ""))}</span></div>` : ""}
      <div class="metric-score">${ringHtml(o, 58)}</div>
    </div>
    <div class="opp-why">${reasons || `<div class="why-line">${esc(t("unknown_elig"))}</div>`}</div>
    ${req ? `<div class="opp-req" title="${attr(req)}">${esc(req)}</div>` : ""}
    ${o.eligibility_note ? `<div class="num" style="font-size:8px;text-transform:uppercase;letter-spacing:.06em;color:${o.eligibility === "regional" ? "var(--red)" : "var(--ink-3)"}">${esc(o.eligibility_note)}</div>` : ""}
    ${o.note ? `<div class="opp-note">${esc(o.note)}</div>` : ""}
    ${draftLine}
    ${pubLine}
    <div class="opp-actions">
      ${blocked ? "" : draftBtn}
      <a class="btn btn-sm btn-ghost" href="${attr(o.url)}" target="_blank" rel="noreferrer">${esc(t("a_open"))}</a>
      <span class="spacer"></span>
      ${statusSelect(o)}
    </div>
  </article>`;
}

function providerLabel(p) {
  if (p === "openrouter") return t("provider_openrouter");
  if (p === "manual") return t("provider_manual");
  return t("provider_template");
}

function renderRadar() {
  const list = filterOpps();
  const chips = [["all", t("f_all")], ["eligible", t("f_eligible")], ["closing", t("f_closing")], ["drafts", t("f_drafts")], ["blocked", t("f_blocked")], ["kind:hackathon", t("f_hackathon")], ["kind:bounty", t("f_bounty")], ["kind:grant", t("f_grant")]];
  return `<div class="rise">
    <div class="page-head">
      <div>
        <div class="kicker">${esc(t("radar_kicker"))}</div>
        <h1 class="page-title">${esc(t("radar_h1a"))} <em>${esc(t("radar_h1b"))}</em></h1>
        <p class="page-lede">${esc(t("radar_lede"))}</p>
      </div>
      <div class="row"><span class="stamp stamp-ink">${esc(t("showing", { n: list.length }))}</span></div>
    </div>
    <div class="toolbar">
      <div class="chip-row">${chips.map(([k, label]) => `<button class="chip ${radarFilter === k ? "active" : ""}" onclick="setFilter('${k}')">${esc(label)}</button>`).join("")}</div>
      <input class="search-input" id="radarSearch" placeholder="${attr(t("search_ph"))}" value="${attr(search)}" oninput="onSearch(this.value)" />
      <select class="select" onchange="setSort(this.value)">
        ${[["score", "sort_score"], ["deadline", "sort_deadline"], ["prize", "sort_prize"], ["new", "sort_new"]].map(([v, k]) => `<option value="${v}" ${radarSort === v ? "selected" : ""}>${esc(t(k))}</option>`).join("")}
      </select>
    </div>
    ${list.length ? `<div class="cards-grid">${list.map(oppCardHtml).join("")}</div>` : `<div class="empty-state"><div class="big">${esc(t("empty_title"))}</div><div>${esc(t("empty_text"))}</div></div>`}
  </div>`;
}

/* ------------------------------------------------------------------ pipeline */
const PIPE_COLS = [
  ["new", "pipe_new", ["new"]],
  ["shortlist", "pipe_shortlist", ["shortlist"]],
  ["drafting", "pipe_drafting", ["drafting"]],
  ["applied", "pipe_applied", ["applied"]],
  ["results", "pipe_results", ["won", "lost", "skipped"]],
];

function renderPipeline() {
  const opps = state.opportunities || [];
  const cols = PIPE_COLS.map(([key, labelKey, statuses]) => {
    let items = opps.filter((o) => statuses.includes(o.status || "new"));
    if (key === "new") items = items.filter((o) => !o.expired && o.still_listed !== false).sort((a, b) => (b.score || 0) - (a.score || 0)).slice(0, 14);
    else if (key === "results") items = items.sort((a, b) => (b.status_changed_at || 0) - (a.status_changed_at || 0)).slice(0, 14);
    else items = items.sort((a, b) => (b.score || 0) - (a.score || 0));
    const cards = items.map((o) => `<div class="pipe-card">
      <div class="pc-title">${esc(o.title)}</div>
      <div class="pc-meta">${esc(fmtPrize(o))}<br>${esc(daysLabel(o))} · ${esc(t("m_score"))} ${Math.round(o.score || 0)}</div>
      <div class="pc-actions">${statusSelect(o)}<button class="btn btn-xs btn-ghost" onclick="openStudio('${safeId(o.id)}')">✎</button></div>
    </div>`).join("");
    return `<div class="col">
      <div class="col-head"><span class="cname">${esc(t(labelKey))}</span><span class="cnum">${items.length}</span></div>
      <div class="col-body">${cards || `<div class="pipe-empty">${esc(t("pipe_empty"))}</div>`}</div>
    </div>`;
  }).join("");
  return `<div class="rise">
    <div class="page-head">
      <div>
        <div class="kicker">${esc(t("pipe_kicker"))}</div>
        <h1 class="page-title">${esc(t("pipe_h1a"))} <em>${esc(t("pipe_h1b"))}</em></h1>
        <p class="page-lede">${esc(t("pipe_lede"))}</p>
      </div>
    </div>
    <div class="pipeline">${cols}</div>
  </div>`;
}

/* ------------------------------------------------------------------ studio */
function studioList() {
  const opps = (state.opportunities || []).filter((o) => !o.expired || o.draft);
  const withDraft = opps.filter((o) => o.draft).sort((a, b) => (b.score || 0) - (a.score || 0));
  const rest = opps.filter((o) => !o.draft && o.eligibility === "open" && (o.score || 0) >= 50).sort((a, b) => (b.score || 0) - (a.score || 0)).slice(0, 22);
  return [...withDraft, ...rest];
}

function currentStudioOpp() {
  const list = studioList();
  if (!list.length) return null;
  if (!studioSel || !list.some((o) => o.id === studioSel)) {
    studioSel = (list.find((o) => o.draft) || list[0]).id;
  }
  return list.find((o) => o.id === studioSel);
}

function renderStudio() {
  const list = studioList();
  const opp = currentStudioOpp();
  if (!list.length) {
    return `<div class="rise"><div class="page-head"><div><div class="kicker">${esc(t("studio_kicker"))}</div><h1 class="page-title">${esc(t("studio_h1a"))} <em>${esc(t("studio_h1b"))}</em></h1></div></div><div class="empty-state"><div class="big">${esc(t("studio_empty"))}</div></div></div>`;
  }
  const listHtml = list.map((o) => `<button class="studio-item ${opp && o.id === opp.id ? "active" : ""}" onclick="studioSelect('${safeId(o.id)}')">
    <span class="si-title">${esc(o.title)}</span>
    <span class="si-meta"><span>${esc(o.source_label)}</span><span>${esc(fmtPrize(o))}</span><span>${o.draft ? `✎ ${esc(providerLabel(o.draft.provider))} · ${esc(o.draft.lang.toUpperCase())}` : (lang === "es" ? "sin borrador" : "no draft")}</span></span>
  </button>`).join("");

  let editor = "";
  if (opp) {
    const id = safeId(opp.id);
    const draft = opp.draft;
    const text = draftEdit[opp.id] !== undefined ? draftEdit[opp.id] : (draft ? draft.text : "");
    const edited = draft && draftEdit[opp.id] !== undefined && draftEdit[opp.id] !== draft.text;
    const genBtns = `<button class="btn btn-sm ${draft ? "" : "btn-primary"}" onclick="makeDraft('${id}','en')" ${busyDraft === opp.id ? "disabled" : ""}>${esc(t("gen_en"))}</button>
      <button class="btn btn-sm" onclick="makeDraft('${id}','es')" ${busyDraft === opp.id ? "disabled" : ""}>${esc(t("gen_es"))}</button>`;
    editor = `<div class="sheet studio-editor">
      <div class="editor-head">
        <div style="min-width:0">
          <div class="pick-badges">${badgesHtml(opp)}<span class="stamp stamp-gray">${esc(kindLabel(opp.kind))}</span></div>
          <div class="editor-title" style="margin-top:7px">${esc(opp.title)}</div>
          <div class="editor-sub">${esc(opp.source_label)}${opp.sponsor ? " · " + esc(opp.sponsor) : ""} · ${esc(t("m_prize"))}: ${esc(fmtPrize(opp))} · ${esc(t("m_closes"))}: ${esc(fmtDeadline(opp.deadline))} (${esc(daysLabel(opp))})</div>
        </div>
        <div class="editor-tabs">
          <button class="tab-btn ${studioTab === "edit" ? "active" : ""}" onclick="studioTabSet('edit')">${esc(t("tab_edit"))}</button>
          <button class="tab-btn ${studioTab === "preview" ? "active" : ""}" onclick="studioTabSet('preview')">${esc(t("tab_preview"))}</button>
        </div>
      </div>
      <div class="editor-actions">
        ${genBtns}
        <a class="btn btn-sm btn-ghost" href="${attr(opp.url)}" target="_blank" rel="noreferrer">${esc(t("open_source"))}</a>
        ${draft ? `<span class="draft-flag">${esc(providerLabel(draft.provider))}${draft.model ? " · " + esc(draft.model) : ""} · ${esc(t("draft_lang"))} ${esc(draft.lang)}${edited ? " · ●" : ""}</span>` : ""}
      </div>
      ${draft ? (
        studioTab === "edit"
          ? `<textarea class="draft-area" id="draftArea" spellcheck="false" oninput="draftEdit['${attr(opp.id)}']=this.value;">${esc(text)}</textarea>`
          : `<div class="draft-preview">${md(text)}</div>`
      ) : `<div class="empty-state" style="padding:34px 18px"><div class="big">${esc(t("no_draft_yet"))}</div><div>${esc(t("publish_hint", { repo: (state.settings && state.settings.github_repo) || "attacker-code/cazador" }))}</div></div>`}
      ${opp.published && opp.published.url ? `<div class="draft-published"><span>✓ ${esc(t("published_link"))}</span> — <a href="${attr(opp.published.url)}" target="_blank" rel="noreferrer">#${esc(opp.published.number || "")} ${esc(opp.published.repo || "")} ↗</a></div>` : ""}
      <div class="editor-actions">
        ${draft ? `<button class="btn btn-sm" onclick="saveDraft('${id}')" ${busyDraft === opp.id ? "disabled" : ""}>${esc(t("save"))}</button>
        <button class="btn btn-sm btn-ghost" onclick="copyDraft('${id}')">${esc(t("copy"))}</button>
        <button class="btn btn-sm btn-ghost" onclick="downloadDraft('${id}')">${esc(t("download"))}</button>` : ""}
        <span class="spacer"></span>
        ${draft ? `<button class="btn btn-sm btn-dark" onclick="publishDraft('${id}')" ${busyPublish === opp.id ? "disabled" : ""}>${busyPublish === opp.id ? "…" : `⇪ ${esc(t("a_publish"))}`}</button>` : ""}
      </div>
      ${draft ? `<div class="muted" style="font-size:10.5px">${esc(t("publish_hint", { repo: (state.settings && state.settings.github_repo) || "attacker-code/cazador" }))}</div>` : ""}
    </div>`;
  }
  return `<div class="rise">
    <div class="page-head">
      <div>
        <div class="kicker">${esc(t("studio_kicker"))}</div>
        <h1 class="page-title">${esc(t("studio_h1a"))} <em>${esc(t("studio_h1b"))}</em></h1>
        <p class="page-lede">${esc(t("studio_lede"))}</p>
      </div>
    </div>
    <div class="studio">
      <div class="sheet studio-list">${listHtml}</div>
      ${editor}
    </div>
  </div>`;
}

/* ------------------------------------------------------------------ chat */
function renderChat() {
  const chat = (state.chat || []);
  const msgs = [];
  for (const m of chat) {
    const isUser = m.role === "user";
    msgs.push(`<div class="msg ${isUser ? "user" : "assistant"}">${isUser ? `<p>${esc(m.text)}</p>` : md(m.text)}${!isUser && m.mode ? `<span class="msg-mode">${esc(m.mode === "openrouter" ? t("chat_llm") : t("chat_rules"))}</span>` : ""}</div>`);
  }
  if (pendingUser) msgs.push(`<div class="msg user"><p>${esc(pendingUser)}</p></div>`);
  if (chatPending) msgs.push(`<div class="msg assistant"><span class="typing"><i></i><i></i><i></i></span> <span style="font-size:11px;color:var(--ink-3)">${esc(t("typing"))}</span></div>`);
  const empty = !chat.length && !pendingUser && !chatPending;
  return `<div class="rise">
    <div class="page-head">
      <div>
        <div class="kicker">${esc(t("chat_kicker"))}</div>
        <h1 class="page-title">${esc(t("chat_h1a"))} <em>${esc(t("chat_h1b"))}</em></h1>
        <p class="page-lede">${esc(t("chat_lede"))}</p>
      </div>
      <div class="row"><span class="stamp ${(state.connectors && state.connectors.llm && state.connectors.llm.connected && state.settings.llm_enabled) ? "stamp-forest" : "stamp-ink"}">${esc((state.connectors && state.connectors.llm && state.connectors.llm.connected && state.settings.llm_enabled) ? "OpenRouter ON" : t("chat_rules"))}</span></div>
    </div>
    <div class="sheet chat-shell">
      <div class="chat-head">
        <div><div class="side-title">Cazador</div><div class="kicker" style="margin-top:4px">${esc(state.profile && state.profile.location || "")} · ${esc(state.stats.active)} open · ${esc(state.stats.eligible)} eligible</div></div>
        <button class="btn btn-xs btn-ghost" onclick="clearChat()">${esc(t("chat_clear"))}</button>
      </div>
      <div class="chat-messages" id="chatMessages">
        ${empty ? `<div class="chat-empty"><div class="big">${esc(t("chat_empty_t"))}</div><div style="max-width:420px;font-size:12px">${esc(t("chat_empty_s"))}</div></div>` : ""}
        ${msgs.join("")}
      </div>
      <div class="chat-chips">${["q1", "q2", "q3", "q4"].map((k) => `<button class="chip" onclick="sendChat(${JSON.stringify(t(k)).replace(/"/g, "&quot;")})">${esc(t(k))}</button>`).join("")}</div>
      <div class="chat-row">
        <input class="chat-input" id="chatInput" placeholder="${attr(t("chat_ph"))}" onkeydown="if(event.key==='Enter'){sendChat()}" ${chatPending ? "disabled" : ""} />
        <button class="btn btn-primary" onclick="sendChat()" ${chatPending ? "disabled" : ""}>${esc(t("chat_send"))}</button>
      </div>
    </div>
  </div>`;
}

/* ------------------------------------------------------------------ settings */
function projectRowHtml(p = {}) {
  return `<div class="project-row">
    <input class="pr-name" placeholder="${attr(t("p_proj_name"))}" value="${attr(p.name || "")}" />
    <input class="pr-url" placeholder="${attr(t("p_proj_url"))}" value="${attr(p.url || "")}" />
    <input class="pr-desc" placeholder="${attr(t("p_proj_desc"))}" value="${attr(p.one_liner || "")}" />
    <input class="pr-tags" placeholder="${attr(t("p_proj_tags"))}" value="${attr((p.tags || []).join(", "))}" />
    <button class="rm" type="button" onclick="this.parentElement.remove()" title="remove">✕</button>
  </div>`;
}

function renderSettings() {
  const p = state.profile || {};
  const con = (state.connectors && state.connectors.connections) || [];
  const sc = state.selfcheck || { checks: [], env_secret_names: [], workspace_secret_matches: 0, files_scanned: 0, keys_in_sprite: false, gateway_calls_today: 0, gateway_calls_total: 0, on_sprite: false, hostname: "" };
  const calls = state.calls || [];
  const s = state.settings || {};
  const connRows = ["openrouter", "github", "deepgram", "pinecone", "box", "workos"].map((prov) => {
    const c = con.find((x) => x.provider === prov) || { provider: prov, connected: false };
    return `<div class="connector-card">
      <div style="min-width:0">
        <div class="cc-name">${prov === "openrouter" ? "OpenRouter" : prov === "github" ? "GitHub" : prov === "box" ? "Box" : prov === "workos" ? "WorkOS" : prov === "pinecone" ? "Pinecone" : "Deepgram"}</div>
        <div class="cc-sub">${c.connected ? esc(c.source === "env" ? t("cc_env") : (c.managed ? t("cc_managed") : t("cc_gateway"))) + (c.gateway_base_url ? " · " + esc(c.gateway_base_url.replace(/^https?:\/\//, "").slice(0, 64)) : "") : esc(t("cc_off"))}</div>
      </div>
      <span class="stamp ${c.connected ? "stamp-forest" : "stamp-gray"}" style="flex:none">${esc(c.connected ? t("cc_connected") : t("cc_off"))}</span>
    </div>`;
  }).join("");
  const checks = (sc.checks || []).map((c) => `<div class="check-row ${c.ok ? "" : "fail"}"><span class="ck">${c.ok ? "✓" : "!"}</span><span>${esc(lang === "es" ? ({ env: t("sc_env"), files: t("sc_files"), gateway: t("sc_gateway") }[c.id] || c.label) : c.label)}</span></div>`).join("");
  const callRows = calls.length ? calls.map((c) => `<div class="call-row"><span>${fmtWhen(c.at)}</span><span class="meth">${esc(c.connector)}</span><span title="${attr(c.path)}" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(c.path)}</span><span class="st ${c.status >= 200 && c.status < 300 ? "" : "err"}">${esc(c.status)}</span><span style="text-align:right">${esc(c.ms)}ms</span></div>`).join("") : `<div class="muted" style="font-size:11px">${esc(t("calls_none"))}</div>`;

  return `<div class="rise">
    <div class="page-head">
      <div>
        <div class="kicker">${esc(t("set_kicker"))}</div>
        <h1 class="page-title">${esc(t("set_h1a"))} <em>${esc(t("set_h1b"))}</em></h1>
        <p class="page-lede">${esc(t("set_lede"))}</p>
      </div>
    </div>
    <div class="settings-grid">
      <div class="settings-col">
        <div class="sheet sheet-pad">
          <div class="side-title-row"><div><div class="kicker">${esc(t("set_kicker"))}</div><div class="side-title" style="margin-top:4px">${esc(t("prof_title"))}</div><div class="muted" style="font-size:10.5px;margin-top:3px">${esc(t("prof_sub"))}</div></div></div>
          <form onsubmit="saveProfile(event)">
            <div class="form-grid">
              <div class="field"><label>${esc(t("p_name"))}</label><input type="text" id="p_name" value="${attr(p.name || "")}" /></div>
              <div class="field"><label>${esc(t("p_location"))}</label><input type="text" id="p_location" value="${attr(p.location || "")}" /></div>
              <div class="field" style="grid-column:1/-1"><label>${esc(t("p_headline"))}</label><input type="text" id="p_headline" value="${attr(p.headline || "")}" /></div>
              <div class="field" style="grid-column:1/-1"><label>${esc(t("p_focus"))}</label><input type="text" id="p_focus" value="${attr((p.focus || []).join(", "))}" /></div>
              <div class="field"><label>${esc(t("p_avoid"))}</label><input type="text" id="p_avoid" value="${attr((p.avoid || []).join(", "))}" /></div>
              <div class="field"><label>${esc(t("p_skills"))}</label><input type="text" id="p_skills" value="${attr((p.skills || []).join(", "))}" /></div>
              <div class="field"><label>${esc(t("p_github"))}</label><input type="text" id="p_github" value="${attr(p.github || "")}" /></div>
              <div class="field"><label>${esc(t("p_hours"))}</label><input type="number" id="p_hours" value="${attr(p.hours_per_week == null ? "" : p.hours_per_week)}" /></div>
              <div class="field"><label>${esc(t("p_min_prize"))}</label><input type="number" id="p_min_prize" value="${attr(p.min_prize_usd == null ? "" : p.min_prize_usd)}" /></div>
              <div class="field"><label>${esc(t("p_notes"))}</label><textarea id="p_notes">${esc(p.notes || "")}</textarea></div>
            </div>
            <div class="field" style="margin-top:14px"><label>${esc(t("p_projects"))}</label>
              <div id="projectRows">${(p.projects || []).map(projectRowHtml).join("")}</div>
              <div><button type="button" class="btn btn-xs btn-ghost" onclick="addProjectRow()">${esc(t("p_add_project"))}</button></div>
            </div>
            <div class="mt-12"><button class="btn btn-primary" type="submit">${esc(t("save_profile"))}</button></div>
          </form>
        </div>

        <div class="sheet sheet-pad">
          <div class="side-title-row"><div class="side-title">${esc(t("settings_title"))}</div></div>
          <form onsubmit="saveSettings(event)">
            <div class="field" style="margin-bottom:10px"><label style="display:flex;gap:8px;align-items:center;text-transform:none;letter-spacing:0;font-family:Inter,sans-serif;font-size:12px;color:var(--ink-2)"><input type="checkbox" id="s_llm" ${s.llm_enabled ? "checked" : ""} /> ${esc(t("s_llm"))}</label></div>
            <div class="form-grid">
              <div class="field"><label>${esc(t("s_model"))}</label><input type="text" id="s_model" value="${attr(s.llm_model || "")}" /></div>
              <div class="field"><label>${esc(t("s_repo"))}</label><input type="text" id="s_repo" value="${attr(s.github_repo || "")}" /></div>
            </div>
            <div class="mt-12"><button class="btn" type="submit">${esc(t("save_settings"))}</button></div>
          </form>
          <div class="auto-box" style="margin-top:16px">
            <div class="ab-clock">08:00</div>
            <div class="ab-text"><b>${esc(t("auto_title"))}</b><br>${t("auto_text")}<br><span class="num" style="font-size:8px;text-transform:uppercase;letter-spacing:.06em;color:var(--ink-3)">${esc(t("auto_schedule"))}: ${esc(s.schedule || "0 8 * * *")} · ${esc(t("auto_tz"))}: ${esc(s.timezone || "America/Argentina/Buenos_Aires")} · ${esc(t("auto_sprite"))}: ${esc(sc.on_sprite ? t("auto_sprite_yes") : t("auto_local"))}</span></div>
          </div>
        </div>
      </div>

      <div class="settings-col">
        <div class="sheet sheet-pad">
          <div class="side-title-row"><div><div class="kicker">${esc(t("conn_mini_title"))}</div><div class="side-title" style="margin-top:4px">${esc(t("conn_title"))}</div><div class="muted" style="font-size:10.5px;margin-top:3px">${esc(t("conn_sub"))}</div></div></div>
          <div class="connector-list">${connRows}</div>
          <p class="muted" style="font-size:10.5px;line-height:1.5;margin-top:10px">${esc(t("conn_how"))} <a href="https://docs.fly.io/sprites/concepts/connectors" target="_blank" rel="noreferrer" style="color:var(--rust)">docs ↗</a></p>
          <div class="proof-box">
            <div class="pb-big">${sc.keys_in_sprite ? t("selfcheck_has") : t("selfcheck_zero")}</div>
            <div class="pb-label">${esc(t("proof_title"))} · ${esc(sc.hostname || "")}</div>
            <p>${esc(t("proof_big", { n: (sc.env_secret_names || []).length + (sc.workspace_secret_matches || 0) }))} · ${esc(t("proof_scan", { files: sc.files_scanned || 0 }))}</p>
            <p>${esc(t("auto_sprite"))}: <b>${esc(sc.on_sprite ? t("auto_sprite_yes") : t("auto_local"))}</b> · gateway: <b>${esc((state.connectors && state.connectors.mode) || "none")}</b> · ${esc(t("calls_title"))}: <b>${sc.gateway_calls_today || 0}</b> ${lang === "es" ? "hoy" : "today"} / ${sc.gateway_calls_total || 0}</p>
          </div>
          <div class="mt-16"><div class="kicker" style="margin-bottom:7px">${esc(t("sc_title"))}</div><div class="selfcheck">${checks}</div></div>
          ${(sc.env_secret_names || []).length ? `<div class="mt-8 num" style="font-size:9px;color:var(--red)">env names: ${esc(sc.env_secret_names.join(", "))}</div>` : ""}
        </div>

        <div class="sheet sheet-pad">
          <div class="side-title-row"><div><div class="side-title">${esc(t("calls_title"))}</div><div class="muted" style="font-size:10.5px;margin-top:2px">${esc(t("calls_sub"))}</div></div><button class="btn btn-xs btn-ghost" onclick="loadState()">${esc(t("conn_refresh"))}</button></div>
          <div class="calls-list">${callRows}</div>
        </div>
      </div>
    </div>
  </div>`;
}

/* ------------------------------------------------------------------ actions */
function go(v) {
  view = v;
  history.replaceState(null, "", "#" + v);
  render();
  window.scrollTo({ top: 0, behavior: "instant" });
}

function toggleLang() {
  lang = lang === "es" ? "en" : "es";
  localStorage.setItem("cazador.lang", lang);
  render();
}

function toggleUgly() {
  ugly = !ugly;
  localStorage.setItem("cazador.ugly", ugly ? "1" : "0");
  applyUgly();
  renderChrome();
  if (ugly) snowOn(); else snowOff();
  toast(ugly ? "🎄 ¡Modo suéter feo activado! 🎅" : (lang === "es" ? "Modo normal" : "Back to normal mode"), "ok");
}

function applyUgly() {
  document.body.classList.toggle("ugly", ugly);
  if (ugly) snowOn(); else snowOff();
}
function snowOn() {
  const host = $("snowHost");
  if (host.childElementCount) { host.classList.add("on"); return; }
  const glyphs = ["❄", "❄", "❄", "🎁", "⭐", "🍬", "🔔"];
  for (let i = 0; i < 34; i++) {
    const s = document.createElement("span");
    s.className = "flake";
    s.textContent = glyphs[i % glyphs.length];
    s.style.left = Math.random() * 100 + "vw";
    s.style.fontSize = (12 + Math.random() * 16) + "px";
    s.style.animationDuration = (6 + Math.random() * 8) + "s";
    s.style.animationDelay = (-Math.random() * 10) + "s";
    host.appendChild(s);
  }
  host.classList.add("on");
}
function snowOff() { $("snowHost").classList.remove("on"); }

async function loadState(renderIt = true) {
  try {
    const s = await api("GET", "/api/state");
    const runningNow = !!(s.meta && s.meta.hunt_running);
    const finished = wasRunning && !runningNow;
    wasRunning = runningNow;
    state = s;
    if (renderIt && !isTyping()) render();
    else renderChrome();
    if (renderIt && isTyping() && (view === "briefing" || view === "radar")) { /* keep focus; next poll will not render while typing */ }
    if (finished && s.meta.last_hunt) {
      const l = s.meta.last_hunt;
      if (l.status === "ok") toast(lang === "es" ? `Caza lista: ${l.stats.active} abiertas, ${l.stats.eligible} elegibles, ${(l.drafts_created || []).length} borradores nuevos` : `Hunt done: ${l.stats.active} open, ${l.stats.eligible} eligible, ${(l.drafts_created || []).length} new drafts`, "ok");
      else toast((lang === "es" ? "La caza falló: " : "Hunt failed: ") + (l.error || "error"), "err");
      render();
    }
  } catch (e) {
    if (!state) $("main").innerHTML = `<div class="empty-state"><div class="big">No se pudo cargar</div><div>${esc(e.message)}</div></div>`;
  } finally {
    clearTimeout(pollTimer);
    pollTimer = setTimeout(() => loadState(false).then(() => { if (state && state.meta && state.meta.hunt_running && !isTyping()) render(); }), state && state.meta && state.meta.hunt_running ? 1000 : 5000);
  }
}

async function huntNow() {
  if (!state || state.meta.hunt_running) return;
  try {
    await api("POST", "/api/hunt", { full: false });
    wasRunning = true;
    toast(lang === "es" ? "Salí a cazar. En unos segundos actualizo el tablero." : "Hunting live. The board will update in a few seconds.", "ok");
    await loadState();
  } catch (e) { toast(e.message, "err"); }
}

async function publishBriefing() {
  if (busyBriefing) return;
  busyBriefing = true; render();
  try {
    const res = await api("POST", "/api/briefing/publish", { lang });
    toast(lang === "es" ? "Parte publicado como issue en GitHub" : "Report published as a GitHub issue", "ok", res.url);
  } catch (e) { toast(e.message, "err"); }
  busyBriefing = false; await loadState();
}

async function setStatus(id, status) {
  try {
    await api("POST", `/api/opportunities/${encodeURIComponent(id)}/status`, { status });
    await loadState();
    toast(`${lang === "es" ? "Estado" : "Status"}: ${t("st_" + status)}`, "ok");
  } catch (e) { toast(e.message, "err"); }
}

async function makeDraft(id, forLang) {
  if (busyDraft) return;
  busyDraft = id; render();
  try {
    const res = await api("POST", `/api/opportunities/${encodeURIComponent(id)}/draft`, { lang: forLang || lang });
    draftEdit[id] = res.draft.text;
    studioSel = id; studioTab = "edit";
    toast(t("generated_toast") + " · " + providerLabel(res.draft.provider), "ok");
    await loadState();
    go("studio");
  } catch (e) { toast(e.message, "err"); }
  busyDraft = null; render();
}

async function saveDraft(id, silent = false) {
  const text = draftEdit[id];
  if (text == null) return;
  busyDraft = id; if (!silent) render();
  try {
    const res = await api("POST", `/api/opportunities/${encodeURIComponent(id)}/draft`, { text, lang: (currentStudioOpp() && currentStudioOpp().draft && currentStudioOpp().draft.lang) || lang });
    draftEdit[id] = res.draft.text;
    if (!silent) toast(t("saved_toast"), "ok");
    await loadState();
  } catch (e) { toast(e.message, "err"); }
  busyDraft = null; if (!silent) render();
}

async function publishDraft(id) {
  if (busyPublish) return;
  if (draftEdit[id] !== undefined) await saveDraft(id, true);
  busyPublish = id; render();
  try {
    const res = await api("POST", `/api/opportunities/${encodeURIComponent(id)}/publish`, {});
    toast(t("published_toast"), "ok", res.published && res.published.url);
    await loadState();
  } catch (e) { toast(e.message, "err"); }
  busyPublish = null; render();
}

function copyDraft(id) {
  const text = draftEdit[id] !== undefined ? draftEdit[id] : ((state.opportunities || []).find((o) => o.id === id) || {}).draft?.text || "";
  navigator.clipboard?.writeText(text).then(() => toast(t("copied_toast"), "ok")).catch(() => toast("Clipboard unavailable", "err"));
}
function downloadDraft(id) {
  const text = draftEdit[id] !== undefined ? draftEdit[id] : ((state.opportunities || []).find((o) => o.id === id) || {}).draft?.text || "";
  const blob = new Blob([text], { type: "text/markdown;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${id.replace(/[^a-z0-9]+/gi, "-")}.md`;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}

function studioSelect(id) { studioSel = id; studioTab = "edit"; render(); }
function studioTabSet(tab) { studioTab = tab; render(); }
function openStudio(id) { studioSel = id; studioTab = "edit"; go("studio"); }

function setFilter(f) { radarFilter = f; render(); }
function setSort(s) { radarSort = s; render(); }
let searchTimer = null;
function onSearch(v) {
  search = v;
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => { render(); const el = $("radarSearch"); if (el) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); } }, 220);
}

async function sendChat(textOpt) {
  if (chatPending) return;
  let text = textOpt;
  if (text == null) { const el = $("chatInput"); text = el ? el.value.trim() : ""; }
  if (!text) return;
  chatPending = true; pendingUser = text;
  render();
  try {
    await api("POST", "/api/chat", { message: text, lang });
  } catch (e) { toast(e.message, "err"); }
  chatPending = false; pendingUser = null;
  await loadState();
  render();
  const inp = $("chatInput"); if (inp) inp.focus();
}

async function clearChat() {
  try {
    await api("POST", "/api/chat/clear", {});
    await loadState();
  } catch (e) { toast(e.message, "err"); }
}

async function saveProfile(ev) {
  ev.preventDefault();
  const val = (id) => { const el = $(id); return el ? el.value : ""; };
  const projects = [...document.querySelectorAll("#projectRows .project-row")].map((row) => ({
    name: row.querySelector(".pr-name")?.value.trim() || "",
    url: row.querySelector(".pr-url")?.value.trim() || "",
    one_liner: row.querySelector(".pr-desc")?.value.trim() || "",
    tags: (row.querySelector(".pr-tags")?.value || "").split(",").map((x) => x.trim()).filter(Boolean),
  })).filter((p) => p.name || p.one_liner);
  const body = {
    name: val("p_name"), location: val("p_location"), headline: val("p_headline"),
    focus: val("p_focus"), avoid: val("p_avoid"), skills: val("p_skills"), github: val("p_github"),
    notes: val("p_notes"), projects,
  };
  const h = Number(val("p_hours")); if (!isNaN(h) && val("p_hours")) body.hours_per_week = h;
  const mp = Number(val("p_min_prize")); if (!isNaN(mp) && val("p_min_prize")) body.min_prize_usd = mp;
  try {
    await api("POST", "/api/profile", body);
    toast(t("profile_saved"), "ok");
    await loadState();
  } catch (e) { toast(e.message, "err"); }
}
function addProjectRow() {
  const host = $("projectRows");
  if (!host) return;
  const div = document.createElement("div");
  div.innerHTML = projectRowHtml({});
  host.appendChild(div.firstElementChild);
}
async function saveSettings(ev) {
  ev.preventDefault();
  try {
    await api("POST", "/api/settings", {
      llm_enabled: $("s_llm") ? $("s_llm").checked : true,
      llm_model: $("s_model") ? $("s_model").value.trim() : "",
      github_repo: $("s_repo") ? $("s_repo").value.trim() : "",
    });
    toast(t("settings_saved"), "ok");
    await loadState();
  } catch (e) { toast(e.message, "err"); }
}

/* ------------------------------------------------------------------ boot */
window.addEventListener("hashchange", () => {
  const h = (location.hash || "").replace("#", "");
  if (["briefing", "radar", "pipeline", "studio", "chat", "settings"].includes(h) && h !== view) { view = h; if (state) render(); }
});
document.addEventListener("keydown", (e) => {
  if (e.key === "/" && !isTyping()) { e.preventDefault(); if (view !== "radar") go("radar"); const el = $("radarSearch"); if (el) el.focus(); }
});
applyUgly();
if (ugly) snowOn();
loadState().then(() => { if (isTyping()) render(); });
