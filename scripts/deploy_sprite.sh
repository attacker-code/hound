#!/usr/bin/env bash
# Deploy Cazador to a Fly.io Sprite using the Sprites 2 HTTP API.
#
# Usage:
#   SPRITES_TOKEN=fm2_... ./scripts/deploy_sprite.sh
#   SPRITES_TOKEN=fm2_... SPRITE_NAME=cazador ./scripts/deploy_sprite.sh --github-oauth
#
# Get a token at https://fly.io/dashboard/<org>/sprites/tokens (or create one with `fly sprites ...`).
set -euo pipefail

: "${SPRITES_TOKEN:?Set SPRITES_TOKEN (organisation token from the Fly dashboard -> Sprites -> Tokens)}"
NAME="${SPRITE_NAME:-cazador}"
PORT="${CAZADOR_PORT:-8080}"
API="${SPRITES_API:-https://api.sprites.dev/v1}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

auth=(-H "Authorization: Bearer ${SPRITES_TOKEN}" -H "Sprites-Api-Version: 2026-12-01")
json=(-H "Content-Type: application/json")
say() { printf '\n\033[1;33m▸ %s\033[0m\n' "$*"; }

say "1/7 Create (or reuse) Sprite '${NAME}' with label cazador and a public URL"
code=$(curl -sS -o "$TMP/create.json" -w '%{http_code}' -X POST "$API/sprites" "${auth[@]}" "${json[@]}" \
  -d "{\"name\":\"${NAME}\",\"labels\":[\"cazador\"],\"url_settings\":{\"auth\":\"public\"}}")
if [ "$code" != "200" ] && [ "$code" != "201" ]; then
  echo "POST /sprites returned HTTP ${code}: $(head -c 400 "$TMP/create.json")"
  if [ "$code" = "409" ] || grep -qi "exists" "$TMP/create.json"; then
    echo "Sprite already exists — reusing it."
    curl -sS -X PUT "$API/sprites/${NAME}" "${auth[@]}" "${json[@]}" -d '{"url_settings":{"auth":"public"}}' >/dev/null || true
  else
    exit 1
  fi
fi

say "2/7 Package the app (excluding git, local DB, caches and docs)"
tar -czf "$TMP/cazador.tar.gz" -C "$ROOT" \
  --exclude='.git' --exclude='__pycache__' --exclude='*.pyc' \
  --exclude='data/db.json' --exclude='data/db.json.*' --exclude='data/cache_sources.json' \
  --exclude='docs' --exclude='.env' --exclude='.sprite_url'
ls -lh "$TMP/cazador.tar.gz"

say "3/7 Upload tarball to /tmp/cazador.tar.gz"
curl -sS -X PUT "$API/sprites/${NAME}/fs/write?path=/tmp/cazador.tar.gz" "${auth[@]}" \
  -H "Content-Type: application/octet-stream" --data-binary "@$TMP/cazador.tar.gz" | head -c 300; echo

say "4/7 Unpack, ensure Python 3 exists and run a quick self-test"
# exec is a streaming (NDJSON) endpoint; we only need it to finish.
curl -sS -N -X POST "$API/sprites/${NAME}/exec" "${auth[@]}" "${json[@]}" -d "$(cat <<JSON
{"argv":["/bin/sh","-lc","set -e; rm -rf /home/sprite/cazador && mkdir -p /home/sprite/cazador && tar -xzf /tmp/cazador.tar.gz -C /home/sprite/cazador && rm -f /home/sprite/cazador/data/db.json /home/sprite/cazador/data/cache_sources.json && if ! command -v python3 >/dev/null 2>&1; then sudo apt-get update -y >/dev/null && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y python3 >/dev/null; fi && python3 --version && python3 -c \"import sys; sys.path.insert(0, '/home/sprite/cazador'); from agent.scoring import score_opportunity; print('cazador import ok')\""],"timeout_ms":180000}
JSON
)" | tail -12

say "5/7 Register the 'http' service on port ${PORT} and make it restart always"
curl -sS -N -X PUT "$API/sprites/${NAME}/services/http" "${auth[@]}" "${json[@]}" -d "$(cat <<JSON
{"endpoint":{"port":${PORT},"protocol":"http"},"restart":"always","process":{"argv":["python3","/home/sprite/cazador/server.py","--port","${PORT}"],"cwd":"/home/sprite/cazador","env":{"CAZADOR_AUTO_HUNT":"1"}}}
JSON
)" | tail -5

say "6/7 Schedule the morning hunt (08:00 America/Argentina/Buenos_Aires) with a wake automation"
curl -sS -X PUT "$API/sprites/${NAME}/automations/morning-hunt" "${auth[@]}" "${json[@]}" -d "$(cat <<'JSON'
{"when":{"type":"cron","expression":"0 8 * * *","timezone":"America/Argentina/Buenos_Aires"},"action":{"type":"wake"},"enabled":true}
JSON
)" | head -c 500; echo

say "7/7 Discover the public URL and wait for the app + first hunt"
curl -sS "$API/sprites/${NAME}" "${auth[@]}" > "$TMP/sprite.json"
URL="$(python3 - "$TMP/sprite.json" <<'PY'
import json, re, sys
raw = open(sys.argv[1]).read()
try:
    d = json.loads(raw)
except Exception:
    d = {}
candidates = []
def walk(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if isinstance(v, str) and v.startswith("https://") and "sprites.app" in v:
                candidates.append(v.rstrip("/"))
            walk(v)
    elif isinstance(x, list):
        for v in x: walk(v)
walk(d)
candidates += re.findall(r'https://[a-z0-9.-]+\.sprites\.app', raw)
print((candidates or [""])[0])
PY
)"
if [ -z "$URL" ]; then
  echo "Could not read the Sprite URL from the API response:"; head -c 800 "$TMP/sprite.json"; exit 1
fi
echo "$URL" > "$ROOT/.sprite_url"
echo "Public URL: ${URL}/"
for i in $(seq 1 45); do
  if curl -fsS --max-time 4 "${URL}/api/health" >/dev/null 2>&1; then break; fi
  sleep 2
done
curl -sS "${URL}/api/health" || true; echo
for i in $(seq 1 30); do
  RUNNING="$(curl -sS "${URL}/api/state" 2>/dev/null | python3 -c "import sys,json;d=json.load(sys.stdin);m=d['meta'];print('1' if m.get('hunt_running') else ('done' if m.get('last_hunt') else '0'))" 2>/dev/null || echo 0)"
  if [ "$RUNNING" = "done" ]; then break; fi
  sleep 2
done
curl -sS "${URL}/api/state" | python3 -c "import sys,json;d=json.load(sys.stdin);m=d['meta'];print('last hunt:', (m.get('last_hunt') or {}).get('status'), (m.get('last_hunt') or {}).get('finished_at_label'), (m.get('last_hunt') or {}).get('stats'));print('connectors:', [(c['provider'],c['connected']) for c in d['connectors']['connections'] if c['connected']]);print('selfcheck:', d['selfcheck']['keys_in_sprite'], d['selfcheck']['env_secret_names'])" || true

if [ "${1:-}" = "--github-oauth" ]; then
  say "Start GitHub connector OAuth (open the returned URL, approve, then grant the sprite access in the dashboard)"
  curl -sS -X GET "https://api.sprites.dev/v1/oauth/github/authorize?scopes=repo,read:org" "${auth[@]}" | head -c 600; echo
fi
say "Done. Open ${URL}/  (connectors are managed in Fly dashboard -> Sprites -> Connectors)"
