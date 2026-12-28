# Fly.io Hack-mas 2026 — submission pack

Deadline: **before 11:59 PM PST on Friday, January 1** (Google Form says 11:59 PM Pacific; safe target: submit by **Jan 1, 18:00 ART**).
Form: <https://docs.google.com/forms/d/e/1FAIpQLSfyfa0GMCBakU0rt54H54aFKYaVroS7R0yL96fNtbItREuRxg/viewform>

## Google Form answers

- **Your name:** attacker-code
- **Email address:** attacker@keemail.me
- **Email on your Fly.io account (if different):** _(same)_
- **What is your agent called?** Cazador
- **What does your agent do?**
  Cazador is a personal opportunity agent for a solo builder in Córdoba, Argentina. It lives on a Fly.io Sprite, hunts live hackathons, grants and bounties (Condor Nest, Superteam Earn, Solana Hackathons), blocks region-locked listings, scores each one for fit with visible reasons, remembers your decisions, writes first drafts of applications, and publishes them to GitHub — while every provider credential stays in Sprites connectors and never enters the Sprite.
- **Which Sprites connector (or connectors) did you use?** GitHub (OAuth) and OpenRouter (managed).
- **Link to your code:** <https://github.com/attacker-code/cazador>
- **Link to your demo:** `https://<sprite>.sprites.app/` _(fill after deploy)_
- **Link to your post (X, Bluesky, LinkedIn or Reddit, tagging @flydotio):** _(fill after posting)_
- **Anything else you'd like the judges to know?**
  - Sprites features used: persistent disk (`data/db.json`), public `http` service, a Sprites 2 cron **automation** that wakes the Sprite every day at 08:00 ART to run the daily hunt, and two connectors (GitHub + OpenRouter).
  - The Sprite contains **0 provider keys**: the Settings panel shows a self-check (environment names + filesystem scan) and a live gateway call log with every connector request.
  - LLM is optional: without OpenRouter credits the agent still fetches, scores, drafts from templates and answers chat deterministically; with OpenRouter it writes tailored drafts and chat answers.
  - Built during Hack-mas (Dec 26 – Jan 1). Zero-dependency Python stdlib backend, vanilla JS frontend, 21 tests including a mock Sprites gateway. MIT license.
  - It also has a **gloriously tacky Ugly Sweater Mode** toggle if you want a holiday screenshot.

## Short description (one line)

**Cazador — your personal opportunity agent, living on a Fly.io Sprite.** It hunts hackathons, grants and bounties while you sleep, scores them for you (and blocks region-locked ones), drafts the applications, publishes them through GitHub, and never holds a provider key.

## Social post (X / LinkedIn / Reddit) — EN

> I built **Cazador** for Fly.io Hack-mas: a personal opportunity agent that lives on a Fly.io Sprite.
>
> Every morning at 08:00 ART it wakes up, hunts live hackathons, grants and bounties (Condor Nest, Superteam Earn, Solana Hackathons), blocks region-locked listings, scores each one for a solo builder in Córdoba, writes first drafts of applications, and publishes them to GitHub through a Sprites connector.
>
> The Sprite holds 0 provider keys: GitHub and OpenRouter stay in the Sprites gateway, and a live call log + self-check prove it. Plus an Ugly Sweater Mode 🎄.
>
> Code: https://github.com/attacker-code/cazador
> Demo: <LIVE_URL>
>
> @flydotio #Hackmas #FlyIO #AIagents

## Social post — ES (para tu cuenta personal)

> Armé **Cazador** para el Hack-mas de Fly.io: un agente personal de oportunidades que vive en un Fly.io Sprite.
>
> Todos los días a las 8:00 ART despierta, busca hackathons, grants y bounties en vivo (Condor Nest, Superteam Earn, Solana Hackathons), descarta los que no aplican a Argentina, los puntúa según tu perfil, escribe el primer borrador de la postulación y lo publica en GitHub a través de un conector de Sprites. El Sprite no guarda ninguna clave: GitHub y OpenRouter viven en el gateway de Sprites. Y tiene Modo Suéter Feo 🎄.
>
> Código: https://github.com/attacker-code/cazador
> Demo: <LIVE_URL>
>
> @flydotio #Hackmas #FlyIO

## Checklist before submitting

- [ ] Fly account with Sprites access (card added to existing org **or** fresh account from the Hack-mas sign-up link).
- [ ] `SPRITES_TOKEN` created; `./scripts/deploy_sprite.sh` succeeded; public URL works.
- [ ] GitHub connector connected + access policy scoped to `cazador`; OpenRouter (managed) connected + policy scoped.
- [ ] Sprite hunt ran at least once: drafts created, GitHub issue published from the Studio, self-check shows 0 provider keys.
- [ ] Screenshots in `docs/` refreshed from the real Sprite (replace mock-mode ones).
- [ ] Demo video recorded from the real Sprite (text overlays, no voice) and hosted on a public/unlisted URL.
- [ ] Post published on X / LinkedIn / Reddit **tagging @flydotio**; link handy.
- [ ] Google Form submitted before 11:59 PM PST Jan 1 (safe target Jan 1, 18:00 ART).
