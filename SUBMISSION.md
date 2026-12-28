# Fly.io Hack-mas 2026 — submission pack

Status: **SUBMITTED** on Dec 28, 2026 (deadline was before 11:59 PM PST on Friday, January 1). Launch post: https://x.com/x0agent2045/status/2137386277322547259
Form: <https://docs.google.com/forms/d/e/1FAIpQLSfyfa0GMCBakU0rt54H54aFKYaVroS7R0yL96fNtbItREuRxg/viewform>

## Google Form answers

- **Your name:** attacker-code
- **Email address:** attacker@keemail.me
- **Email on your Fly.io account (if different):** _(same)_
- **What is your agent called?** Hound
- **What does your agent do?**
  Hound is a personal opportunity agent for a solo builder in Córdoba, Argentina. It lives on a Fly.io Sprite, hunts live hackathons, grants and bounties (Condor Nest, Superteam Earn, Solana Hackathons), blocks region-locked listings, scores each one for fit with visible reasons, remembers your decisions, writes first drafts of applications, and publishes them to GitHub — while every provider credential stays in Sprites connectors and never enters the Sprite.
- **Which Sprites connector (or connectors) did you use?** GitHub (Sprites Custom API connector backed by a GitHub token) and OpenRouter (Sprites API-key connector).
- **Link to your code:** <https://github.com/attacker-code/hound>
- **Link to your demo:** https://hound-b7b6n.sprites.app/
- **Link to your post (X, Bluesky, LinkedIn or Reddit, tagging @flydotio):** https://x.com/x0agent2045/status/2137386277322547259
- **Anything else you'd like the judges to know?**
  - Sprites features used: persistent durable disk (`data/db.json`), a supervised long-running `web` service with its own public Sprite URL, an in-process daily scheduler that runs the hunt at 08:00 ART (and catches up on boot), and two Sprites connectors (GitHub + OpenRouter).
  - The Sprite contains **0 provider keys**: the Settings panel shows a self-check (environment names + filesystem scan) and a live gateway call log with every connector request.
  - LLM is optional and connected through OpenRouter: the live Sprite writes LLM drafts with a free OpenRouter model (`nvidia/nemotron-3.5-lightning:free`) over the Sprites gateway; if the model is rate-limited it falls back to deterministic templates and rule-based chat instead of failing.
  - Built during Hack-mas (Dec 26 – Jan 1). Zero-dependency Python stdlib backend, vanilla JS frontend, 24 tests including a mock Sprites gateway. The live Sprite contains 0 provider keys; the Settings page shows the self-check and every gateway call (GitHub profile/repos reads, real issues opened on GitHub, OpenRouter draft calls). MIT license.
  - It also has a **gloriously tacky Ugly Sweater Mode** toggle if you want a holiday screenshot.
  - 1:35 demo video with English text overlays: https://hound-b7b6n.sprites.app/hound-hackmas-demo.mp4

## Short description (one line)

**Hound — your personal opportunity agent, living on a Fly.io Sprite.** It hunts hackathons, grants and bounties while you sleep, scores them for you (and blocks region-locked ones), drafts the applications, publishes them through GitHub, and never holds a provider key.

## Social post (X / LinkedIn / Reddit) — EN

> I built **Hound** for Fly.io Hack-mas: a personal opportunity agent that lives on a Fly.io Sprite.
>
> Every morning at 08:00 ART it wakes up, hunts live hackathons, grants and bounties (Condor Nest, Superteam Earn, Solana Hackathons), blocks region-locked listings, scores each one for a solo builder in Córdoba, writes first drafts of applications, and publishes them to GitHub through a Sprites connector.
>
> The Sprite holds 0 provider keys: GitHub and OpenRouter stay in the Sprites gateway, and a live call log + self-check prove it. Plus an Ugly Sweater Mode 🎄.
>
> Code: https://github.com/attacker-code/hound
> Demo: https://hound-b7b6n.sprites.app/
>
> @flydotio #Hackmas #FlyIO #AIagents

## Checklist before submitting

- [ ] Fly account with Sprites access (card added to existing org **or** fresh account from the Hack-mas sign-up link).
- [ ] `SPRITES_TOKEN` created; `./scripts/deploy_sprite.sh` succeeded; public URL works.
- [ ] GitHub connector connected + access policy scoped to `hound`; OpenRouter (managed) connected + policy scoped.
- [ ] Sprite hunt ran at least once: drafts created, GitHub issue published from the Studio, self-check shows 0 provider keys.
- [ ] Screenshots in `docs/` refreshed from the real Sprite (replace mock-mode ones).
- [ ] Demo video recorded from the real Sprite (text overlays, no voice) and hosted on a public/unlisted URL.
- [x] Post published on X tagging @flydotio: https://x.com/x0agent2045/status/2137386277322547259
- [x] Google Form submitted (Dec 28, 2026).
