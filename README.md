# Hound

**Your personal opportunity agent, living on a Fly.io Sprite.**

Hound is a personal agent for a solo builder in Córdoba, Argentina. It lives on a [Fly.io Sprite](https://fly.io/sprites), hunts hackathons, grants and bounties while you sleep, scores each listing against your profile and the eligibility rules that actually apply to you, remembers what you have seen, writes first drafts of applications, and publishes them to GitHub — **without a single provider credential ever entering the Sprite**.

Built for **Fly.io Hack-mas 2026** (December 26 – January 1).

- **Code:** https://github.com/attacker-code/hound
- **Live demo:** **https://hound-b7b6n.sprites.app/** (public Fly.io Sprite service)
- **Demo video (1:35, English text overlays, no voice):** **https://hound-b7b6n.sprites.app/hound-hackmas-demo.mp4**
- **Launch post (X, tagging @flydotio):** **https://x.com/x0agent2045/status/2137386277322547259**
- **Build story:** this repo was built during Hack-mas 2026 (Dec 26 – Jan 1) for a solo builder in Córdoba, Argentina.

![Hound — briefing](docs/01-briefing.png)

| Radar | Studio |
|---|---|
| ![Radar](docs/02-radar.png) | ![Studio](docs/03-studio.png) |

| Connectors & key-free proof | Ugly Sweater Mode 🎄 |
|---|---|
| ![Connections](docs/04-connections.png) | ![Ugly sweater mode](docs/05-ugly-sweater.png) |

---

## The problem

A solo builder in LatAm has no shortage of opportunities — and no shortage of ways to lose them. Hackathons, bounties and grants are spread across dozens of sites; half of them are **region-locked** (only Malaysia, only Ukraine, only the UK); some “prizes” are illiquid tokens; some require production volume you do not have; deadlines arrive quietly. Doing this in a spreadsheet every week is a part-time job, and generic job boards do not know that you are in Córdoba, that you ship Solana + AI-agent products in days, or that a $300 prize paid in a microcap token is not a prize.

The second problem is trust: a personal agent that reads your GitHub and calls an LLM needs credentials. Pasting long-lived API keys into the agent’s computer is exactly what you should not do with code an LLM can generate or a prompt injection can steer.

## What Hound does

1. **Hunts live.** Every run fetches **Condor Nest** (LatAm-curated hackathons, bounties and grants), **Superteam Earn** (global listings API) and **Solana Hackathons** (official Solana Foundation hackathons), with detail pages where needed. Cross-posted Superteam listings are merged instead of duplicated.
2. **Guards eligibility.** It reads the listing, the detail page and the regional rules, and blocks what is not open to Argentina — e.g. *AI in Action* (“only open for people in Ukraine”) and *Superteam UK Internships* (“United Kingdom”) — while keeping global and LatAm calls eligible. It also flags traction-gated listings (“needs $100k production volume”), illiquid token prizes (NOID, G$) and research benchmarks.
3. **Scores for you.** A transparent rule-based fit score (topics in your focus, prize size, deadline urgency, competition count, eligibility, red flags) plus a light preference learner: shortlisting, applying or skipping an opportunity nudges the topic weights. Every score shows its reasons — no black box.
4. **Drafts applications.** For high-fit eligible picks Hound proactively writes application drafts after each hunt: a 2-sentence pitch, why it fits, what you would ship, proof of work, links and a social post. With the **OpenRouter connector** the draft is written by an LLM from your profile and projects; without it, a deterministic template keeps the agent useful offline.
5. **Publishes through a connector.** One click opens a GitHub issue with the draft (or the whole hunt report) in your repo using the **GitHub connector**. The Sprite never holds the GitHub token — the Sprites gateway attaches it on the way out.
6. **Remembers and talks.** Your profile, decisions, notes, drafts, chat history, run history and call log live on the Sprite’s durable disk. Ask Hound what closes this week, what is best today, what it ruled out and why, or which drafts are waiting. With OpenRouter connected, chat answers are LLM-generated over the saved board; otherwise, deterministic rules answer.
7. **Wakes up by itself.** Hound runs as a supervised long-lived service on its Sprite with a daily scheduler inside the process: at **08:00 ART** (`America/Argentina/Buenos_Aires`) it fetches sources, scores, drafts two applications and updates the dashboard. On boot it catches up if today’s hunt has not run yet. On Sprites 2 the same app can also be woken by a native cron automation.
8. **English-only interface.** One language for judges and users: English, with deadlines rendered in clear dates and Argentina time (ART). Source pages in other languages are parsed internally for dates and prizes; raw source excerpts are never shown in the UI.
9. **Has an Ugly Sweater Mode 🎄.** A toggle turns the editorial “hunting journal” interface into a gloriously tacky Christmas sweater: striped background, blinking lights, Comic Sans headings, tinsel, twenty kinds of snow and a blinking ribbon. Because Hack-mas.

### A note on what “agent” means here

Hound is not a chat wrapper around a search box. The unit of work is a **hunt**: fetch → dedupe → guard → score → draft → persist → report. It runs without being asked, remembers across runs, changes its ranking based on your decisions, generates artifacts (drafts) on its own, and takes an external action (publishing an issue) through a credential it cannot read. Chat is the interface on top, not the product.

---

## How it works

```text
                    ┌────────────────────────── Fly.io Sprites gateway ──────────────────────────┐
                    │  GitHub token (encrypted)                OpenRouter API credential          │
                    └───────────────▲──────────────────────────────────────▲────────────────────┘
                                    │  /repos/... /user /issues             │  /chat/completions
                                    │                                       │
   Condor Nest ─┐                   │                                       │
   Superteam API ├─► fetch ─► dedupe ─► eligibility guard ─► score ─► LLM draft ─► JSON store (Sprite disk)
   Solana Hacks ┘                   (public HTTP)                │         │              │
                                                                 ▼         ▼              ▼
                                                          reasons    OpenRouter     / (web UI, public URL)
                                                                                         │
                                                              daily scheduler: 08:00 ART ┘
```

### Sources

| Source | What it gives | Notes |
|---|---|---|
| [Condor Nest](https://condor-nest.lat/) | ~45 open LatAm-friendly hackathons, bounties and grants, with Argentine-time deadlines, prize, mode and eligibility tags | HTML cards + JSON-LD detail pages; detail cache 12 h |
| [Superteam Earn](https://earn.superteam.fun/) | Global open listings API (prize, token, deadline, submissions, sponsor) | Listing pages are fetched to catch `REGIONAL LISTING — only open for people in …` |
| [Solana Hackathons](https://hackathons.solana.com/hackathons) | Official Solana Foundation hackathons, status, prize pool, registered/submissions counts and submission deadline | Skips completed hackathons |

### Eligibility guard

- Superteam listing pages with `only open for people in <country>` are **blocked** unless the country is Argentina / LatAm / global.
- Condor Nest detail pages are read for “abierto a participantes de todo el mundo / Argentina incluida” or regional restrictions; in-person events abroad are flagged as travel-required.
- Requirement text is checked for traction gates (`production volume`, `$100,000`), research benchmarks (Kaggle) and in-person travel.
- Blocked listings stay visible in the **Radar → Ruled out** filter with the exact reason and score 0, so the user can audit the decision.

### Scoring

`score = clamp(42 + focus + prize + deadline + competition + eligibility + flags + learned_preferences, 0, 100)`

| Signal | Example effect |
|---|---|
| Focus match (Solana, post-quantum, AI, security, payments, devtools) | up to **+26** |
| Prize ≥ $5,000 / ≥ $1,000 / ≥ $250 | +10 / +6 / +3 |
| Deadline ≤ 3 / ≤ 7 / ≤ 14 / ≤ 30 days | +12 / +9 / +5 / +2 |
| Submissions ≤ 10 / ≤ 30 / ≤ 100 | +10 / +7 / +3 |
| Crowded (301–1000 / >1000 submissions) | −9 / −16 |
| Eligible / unknown / region-blocked | +8 / −5 / **0 & blocked** |
| Traction gate / seeking sponsors / illiquid token prize | −28 / −15 / −18 |
| Learned topic weight (from shortlist / applied / skipped) | ±2 per decision, capped ±16 |

Labels: **priority** (≥75), **good** (≥55), **review** (≥38), **low**, **blocked**, **expired**. The UI shows the exact contributions as signed reasons.

### Connectors and credential isolation

Sprites connectors store a service credential in Fly’s control plane and route calls from an authorized Sprite through a gateway. The Sprite only knows a URL.

- **GitHub:** read the authenticated profile (`GET /user`) and recent repos to enrich the profile, create a repo if missing (`POST /user/repos`), and open issues (`POST /repos/{owner}/{repo}/issues`) with drafts and hunt reports. The live deployment uses a Sprites **Custom API** connector pointed at `https://api.github.com` with a GitHub token; native GitHub OAuth works with the same code when configured from the dashboard.
- **OpenRouter:** LLM calls for application drafts and chat. The live deployment uses an OpenRouter API-key connector with a free model (`nvidia/nemotron-3.5-lightning:free`) and automatic model fallbacks; if the connector is rate-limited or unavailable, the agent falls back to deterministic templates and rules instead of failing.

Inside a Sprite, requests go to:

```text
http://sprite.internal/v1/gateway/<provider>/<connection_id>/<path>
```

No `Authorization` header is sent by the app. The gateway authenticates the Sprite and attaches the stored credential. The **Settings → Connections & security** panel shows:

- every configured connector (and whether it is managed / via gateway),
- a **key-free proof**: environment-variable name check + filesystem scan for common key formats (values are never printed), and whether the process is running on a Sprite,
- a live **gateway call log**: every external connector call with timestamp, provider, method, path, HTTP status and latency (no tokens, no bodies).

Connector policy should be scoped to the Sprite name prefix `hound` (the deploy script labels the Sprite `hound` and names it `hound`). Optional endpoint allowlists can narrow GitHub to `/user`, `/users/*`, `/repos/attacker-code/*`, `/user/repos`.

### Sprites-specific design

| Sprite capability | How Hound uses it |
|---|---|
| Persistent durable disk | `data/db.json` — profile, opportunities, decisions, drafts, runs, call log, chat — survives sleep/restart. `data/seed_opportunities.json` is a committed snapshot for first boot/offline fallback. |
| Own public URL + services | The `http` service runs `python3 server.py --port 8080`; the app is a single public page with API routes. |
| Daily scheduler | The supervised `web` service runs `server.py`; an in-process scheduler triggers the hunt at 08:00 ART (and catches up on boot if today’s hunt is missing). On Sprites 2 the same app can additionally be woken by a native cron automation. |
| Hardware-isolated Linux | Agent, scraper, templating, static UI and JSON store all run inside one microVM; no serverless cold-start hacks, no external database. |
| Connectors | GitHub + OpenRouter credentials never enter the VM; all calls are logged and visible in the UI. |

---

## Repository layout

```text
hound/
├── server.py                 # zero-dependency stdlib HTTP server + JSON API + static UI
├── agent/
│   ├── store.py              # crash-safe JSON store (atomic replace, lock)
│   ├── sources.py            # Condor Nest / Superteam Earn / Solana Hackathons fetchers + parsers
│   ├── scoring.py            # eligibility guard, transparent fit score, topic feedback
│   ├── drafting.py           # LLM drafts via OpenRouter connector + template fallback
│   ├── briefing.py           # stats, reasons, English hunt report markdown
│   ├── chat.py               # grounded chat: OpenAI-compatible connector or deterministic rules
│   ├── connectors.py         # Sprites gateway discovery/calls, call log, key-free self-check
│   ├── hunt.py               # fetch → merge → score → draft → persist pipeline + CLI
│   └── util.py               # HTTP, HTML/JSON-LD, deadline parsing
├── public/                   # index.html + app.js + styles.css + favicon (vanilla, no build step)
├── data/
│   ├── profile.json          # starter profile (Córdoba, focus topics, projects)
│   └── seed_opportunities.json  # clean snapshot captured 27 Dec 2026 (49 live listings)
├── scripts/deploy_sprite.sh  # Sprites 2 HTTP API deploy helper (automation + service)
├── tests/
│   ├── test_agent.py         # 21 unit/integration tests incl. mock gateway
│   └── mock_gateway.py       # local stand-in for Sprites connectors (tests/local demos)
├── docs/                     # screenshots
├── LICENSE                   # MIT
└── README.md
```

The app is **Python 3 standard library only** and the frontend is **vanilla JS/CSS with no build step**. No `pip install`, no `npm install`, no database server. That makes it easy to audit and fast to boot on a fresh Sprite.

---

## Run locally

Requires Python 3.10+ (tested on 3.14; no third-party packages).

```bash
cd hound
python3 server.py --port 8080
# open http://localhost:8080/
```

The first boot loads the committed `data/seed_opportunities.json` snapshot so the dashboard is immediately useful. Press **Hunt now** (or run `python3 -m agent.hunt --full`) to fetch live sources, re-score and write fresh drafts. Without a Sprites gateway, connectors show as not connected and LLM/templates fall back to rules; GitHub publishing is disabled with a clear error.

### Tests

```bash
python3 -m unittest discover -s tests -v
```

24 tests cover date and prize parsing, HTML parsers, cross-source dedupe, regional eligibility blocking, scoring and feedback, store persistence, template and LLM drafts, chat fallback, publishing to a mock gateway, connector discovery, call logging and the key-free self-check.

### Local connector demo (optional)

To exercise the real GitHub publish / LLM paths without a Sprite, run the mock gateway and point the app at it:

```bash
# terminal 1
python3 -c "import sys,time; sys.path.insert(0,'.'); from tests.mock_gateway import MockGateway; g=MockGateway().start(); print(g.port); time.sleep(3600)"

# terminal 2  (use the port printed above)
HOUND_GATEWAY_LIST_URL=http://127.0.0.1:<port>/v1/gateway/list \
  HOUND_DATA_DIR=/tmp/hound-local python3 server.py --port 8080
```

In that mode the Settings panel will honestly show `running on: local dev / non-Sprite`; on a real Sprite it shows `Fly.io Sprite`.

### Environment variables

| Variable | Purpose |
|---|---|
| `PORT` | HTTP port (default `8080`; Sprites `http` service uses 8080) |
| `HOUND_DATA_DIR` | Where `db.json` lives (default `./data`) |
| `HOUND_AUTO_HUNT` | `1` (default) runs today’s hunt on boot/after a scheduled wake; `0` disables |
| `HOUND_GATEWAY_LIST_URL` | Gateway list endpoint (default `http://sprite.internal/v1/gateway/list`) |
| `HOUND_GITHUB_GATEWAY` / `HOUND_OPENROUTER_GATEWAY` | Direct gateway base URLs for local mocks (never real credentials) |
| `OPENROUTER_MODEL` | Default LLM model for drafts/chat (also editable in Settings) |
| `HOUND_GITHUB_REPO` | Default repo for published drafts (default `attacker-code/hound`) |

No environment variable holds a provider API key, by design.

---

## Deploy to a Fly.io Sprite

The live demo runs on a **Sprites 1** backend Sprite named `hound` at `https://hound-b7b6n.sprites.app/` because the Fly organisation already had Sprites history. Everything below is exactly what was done (and works the same on Sprites 2 with the included helper script).

### What the live Sprite runs

```text
Sprite: hound (label hound, public URL https://hound-b7b6n.sprites.app)
Service: web — /.sprite/bin/python3 server.py --port 8080
  dir: /home/sprite/hound
  env: HOUND_AUTO_HUNT=1
       HOUND_GATEWAY_LIST_URL=https://api.sprites.dev/v1/gateway/list
  http_port: 8080 (the Sprite proxy routes the public URL to it)
Connectors (Fly gateway, 0 keys in the Sprite):
  GitHub    custom_api connector -> https://api.github.com   (name_prefix: hound)
  OpenRouter openrouter api_key connector                    (name_prefix: hound)
Data: /home/sprite/hound/data/db.json on the Sprite's durable disk
```

### One-time setup

1. **Fly.io account on the Free plan** (Hack-mas compute runs on Free). Sign up at <https://fly.io/app/sign-up?s=hackmas>.
2. **Create the Sprite and make its URL public**:
   - CLI: `fly sprites create hound --label hound --skip-console`, then `fly sprites config update -o <org> hound --url-auth public`
   - or API: `POST /v1/sprites` with `{"name":"hound","labels":["hound"],"url_settings":{"auth":"public"}}`.
3. **Connectors** (Fly dashboard → organisation → Sprites → Connectors, or the Sprites API):
   - **GitHub** — native OAuth (`repo, read:org`) or a Custom API connector at `https://api.github.com` with a GitHub token; scope the access policy with name prefix `hound`.
   - **OpenRouter** — API-key connector with an OpenRouter key (the key is stored encrypted by Fly; it never reaches the Sprite) or managed access; same `hound` policy.
   - Nothing can use a connector until its access policy grants access.

### Upload and start the app (Sprites 1)

```bash
cd hound
tar -czf /tmp/hound.tar.gz --exclude='.git' --exclude='__pycache__' --exclude='data/db.json' \
  --exclude='data/cache_sources.json' --exclude='docs' .
fly sprites api "/v1/sprites/hound/fs/write?path=/tmp/hound.tar.gz" \
  -H "Sprites-Api-Version: 2026-12-01" -X PUT -H "Content-Type: application/octet-stream" \
  --data-binary @/tmp/hound.tar.gz

fly sprites exec -o <org> -s hound -- sh -lc '
  mkdir -p /home/sprite/hound && tar -xzf /tmp/hound.tar.gz -C /home/sprite/hound
  cd /home/sprite/hound && sprite-env services create web \
    --cmd /.sprite/bin/python3 --args "server.py,--port,8080" \
    --dir /home/sprite/hound --http-port 8080 --no-stream \
    --env "HOUND_GATEWAY_LIST_URL=https://api.sprites.dev/v1/gateway/list,HOUND_AUTO_HUNT=1"
'
```

The `web` service starts on port 8080, the Sprite proxy exposes it at the Sprite URL, and the public `https://hound-b7b6n.sprites.app/` page loads. `fly sprites exec ... sprite-env services list` shows the running service; after a code update, extract the tarball over `/home/sprite/hound` and run `sprite-env services restart web`.

### Sprites 2 helper

`scripts/deploy_sprite.sh` automates the equivalent flow through the Sprites 2 HTTP API (create Sprite, upload, register service, create the `morning-hunt` cron automation, print the URL). Use it when the organisation creates Sprites 2 backends; `SPRITES_TOKEN` is an organisation token from the Fly dashboard. If Fly returns HTTP 402 "Add a credit card to use this feature", the account is still on the trial without a card — adding a card or using a fresh Free account from the Hack-mas sign-up link resolves it.

### Verifying the live setup

```bash
curl -s https://hound-b7b6n.sprites.app/api/health
curl -s https://hound-b7b6n.sprites.app/api/state | python3 -m json.tool | less
# inside the Sprite:
#   sprite-env services list
#   curl -sS https://api.sprites.dev/v1/gateway/list
# or open Settings -> Connections & security in the app:
#   GitHub connected · OpenRouter connected · 0 provider keys in this Sprite · live gateway call log
```

## Security model and honest limits

- **No provider keys in the Sprite.** Credentials live in Fly’s connector store; the Sprite calls the gateway. The self-check scans the process environment (names only) and the app tree for key patterns and reports counts; it never prints values.
- **No secrets in logs.** The call log stores provider, method, path, status and latency — no headers, no request bodies that could contain tokens.
- **Publishing is explicit.** Hound drafts automatically but never submits applications, never posts on social media and never opens GitHub issues without a click. The operator stays in the loop.
- **LLM is optional.** All scraping, eligibility logic, scoring, briefing, templates and chat fallback work without any LLM. If OpenRouter fails (no credit, 4xx), the agent keeps working and reports mode `rules`.
- **Scoring is heuristic, not magic.** Reasons are shown; the user can override any status. Feedback weights are simple nudges, not a learned model.
- **Scraping is best-effort.** Source markup can change; the committed seed snapshot keeps the board usable and the hunt reports per-source errors instead of wiping data.
- **Privacy.** Your profile, decisions and drafts are stored on your Sprite’s disk (`data/db.json`, gitignored). The public demo shows the operator’s own profile; do not put secrets in profile notes.
- **No real money involved.** Prizes and listings belong to their organisers; Hound only links to them.

---

## Hack-mas checklist

- [x] Built during Hack-mas (new project, first commit Dec 27).
- [x] Personal agent that runs on a Fly.io Sprite (supervised service + daily scheduler + persistent disk).
- [x] Uses Sprites connectors (GitHub + OpenRouter) with zero credentials in the Sprite.
- [x] Public code repo (MIT).
- [x] Public live demo: https://hound-b7b6n.sprites.app/
- [x] Launch post on X tagging @flydotio: https://x.com/x0agent2045/status/2137386277322547259
- [x] Submitted through the Hack-mas Google Form (Dec 28, 2026).
- [x] Ugly Sweater Mode 🎄.

## Roadmap

- More sources (EU/LatAm AI funds, grant pages) and change detection on deadlines/prizes.
- Deepgram connector for a voice “morning briefing” and voice-to-draft input.
- Box connector to read CV/brag documents as extra proof of work; Pinecone for semantic memory across hunts; WorkOS AuthKit for private team boards.
- One-click export of a draft to a `.md` file or a GitHub PR; calendar `.ics` for deadlines.
- A “clarify” step that asks two questions before drafting when the profile is thin.
- Post-quantum readiness module: track Solana PQ bounties/grants as a dedicated lane (the operator’s next build).

## License

MIT © 2026 attacker-code
