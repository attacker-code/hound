"""Sprites connector gateway client.

The agent never stores provider credentials. Inside a Sprite, calls go to the
Sprites gateway (`http://sprite.internal/v1/gateway/<provider>/<connection>/<path>`)
and the gateway attaches the stored credential. In local development, the
gateway base URLs can be pointed at a mock server for tests.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request

UA = "Hound/1.0"
DEFAULT_GATEWAY_LIST = "http://sprite.internal/v1/gateway/list"

_cache: dict = {"at": 0.0, "data": None}
_llm_state: dict = {"fail_until": 0.0, "last_error": ""}


def _now() -> float:
    return time.time()


def _list_url() -> str:
    return os.environ.get("HOUND_GATEWAY_LIST_URL", DEFAULT_GATEWAY_LIST)


def _http_json(url: str, method: str = "GET", payload=None, timeout: float = 20.0, headers: dict | None = None):
    data = None
    hdrs = {"User-Agent": UA, "Accept": "application/json", **(headers or {})}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(raw) if raw.strip() else {}
            except json.JSONDecodeError:
                parsed = {"_raw": raw[:500]}
            return resp.status, parsed
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw) if raw.strip() else {}
        except json.JSONDecodeError:
            parsed = {"_raw": raw[:500]}
        return exc.code, parsed
    except Exception as exc:  # noqa: BLE001
        return 0, {"error": str(exc)}


def _normalize_provider(name: str) -> str:
    n = (name or "").lower()
    if "github" in n:
        return "github"
    if "openrouter" in n:
        return "openrouter"
    if "deepgram" in n:
        return "deepgram"
    if "pinecone" in n:
        return "pinecone"
    if "box" in n:
        return "box"
    if "workos" in n:
        return "workos"
    if "anthropic" in n:
        return "anthropic"
    return n or "unknown"


def _entry_base(entry: dict) -> str | None:
    if not isinstance(entry, dict):
        return None
    for key in ("gateway_base_url", "gateway_url", "base_url", "url"):
        v = entry.get(key)
        if isinstance(v, str) and v.startswith("http"):
            return v.rstrip("/")
    return None


def _entry_provider(entry: dict) -> str:
    raw = ""
    for key in ("provider", "name", "slug", "id", "connector"):
        v = entry.get(key)
        if isinstance(v, str) and v:
            raw = v
            break
    norm = _normalize_provider(raw)
    if norm in ("custom_api", "custom", "unknown"):
        for key in ("display_name", "provider_account_id", "provider_account_name", "name"):
            v = entry.get(key)
            if isinstance(v, str) and v:
                mapped = _normalize_provider(v)
                if mapped != "unknown" and mapped not in ("custom_api", "custom"):
                    return mapped
    return norm


def _probe_sprite_env(provider: str) -> dict | None:
    exe = shutil.which("sprite-env")
    if not exe:
        return None
    try:
        out = subprocess.run(
            [exe, "connectors", "find", provider, "--json"],
            capture_output=True, text=True, timeout=8,
        )
        text = (out.stdout or "").strip()
        if not text:
            return None
        data = json.loads(text)
        if data.get("match") == "connected":
            conn = data.get("connector") or {}
            base = _entry_base(conn)
            if base:
                return {"provider": provider, "gateway_base_url": base, "raw": conn, "match": "connected"}
        return {"provider": provider, "match": data.get("match"), "next_step": data.get("next_step")}
    except Exception:  # noqa: BLE001
        return None


def discover(force: bool = False) -> dict:
    """Discover connectors available to this Sprite.

    Returns {connections: {provider: {...}}, available: [...], restricted: [...], mode}.
    """
    now = _now()
    if not force and _cache["data"] and now - _cache["at"] < 30:
        return _cache["data"]

    result: dict = {"connections": {}, "available": [], "restricted": [], "mode": "none", "error": None}

    # 1) Local overrides for development / tests.
    for provider, env_key in (("github", "HOUND_GITHUB_GATEWAY"), ("openrouter", "HOUND_OPENROUTER_GATEWAY")):
        base = os.environ.get(env_key)
        if base:
            result["connections"][provider] = {"provider": provider, "gateway_base_url": base.rstrip("/"), "source": "env"}
    if result["connections"]:
        result["mode"] = "env"

    # 2) Sprites 2 HTTP gateway list.
    try:
        status, data = _http_json(_list_url(), timeout=1.8)
    except Exception:  # noqa: BLE001
        status, data = 0, {}
    if status == 200 and isinstance(data, dict):
        result["mode"] = "sprites"
        raw_conns = data.get("connections") or data.get("data") or []
        if isinstance(raw_conns, dict):
            raw_conns = list(raw_conns.values())
        for entry in raw_conns or []:
            if not isinstance(entry, dict):
                continue
            prov = _entry_provider(entry)
            base = _entry_base(entry)
            if base:
                result["connections"][prov] = {
                    "provider": prov,
                    "gateway_base_url": base,
                    "source": "sprites",
                    "managed": bool(entry.get("managed")),
                    "usage_snippet": entry.get("usage_snippet"),
                    "label": entry.get("name") or entry.get("provider") or prov,
                }
        for key in ("available",):
            for entry in data.get(key) or []:
                if isinstance(entry, dict):
                    result["available"].append({
                        "provider": _entry_provider(entry),
                        "name": entry.get("name") or entry.get("display_name") or entry.get("provider"),
                        "managed": bool(entry.get("managed")),
                        "setup_url": entry.get("setup_url"),
                    })
        for entry in data.get("restricted") or []:
            if isinstance(entry, dict):
                result["restricted"].append({
                    "provider": _entry_provider(entry),
                    "gateway_base_url": base if (base := _entry_base(entry)) else None,
                    "manage_url": entry.get("manage_url"),
                    "access_reason": entry.get("access_reason"),
                })
    elif status not in (0,):
        result["error"] = f"gateway list returned HTTP {status}"

    # 3) fallback: sprite-env connectors find (for providers still missing)
    for provider in ("github", "openrouter"):
        if provider not in result["connections"]:
            probed = _probe_sprite_env(provider)
            if probed and probed.get("gateway_base_url"):
                probed["source"] = "sprite-env"
                result["connections"][provider] = probed
                result["mode"] = "sprites"
            elif probed and not result["available"]:
                result["available"].append({"provider": provider, "name": provider, "managed": provider == "openrouter", "setup_url": probed.get("next_step")})

    _cache["at"] = now
    _cache["data"] = result
    return result


def connector_base(provider: str, force: bool = False) -> str | None:
    conns = discover(force=force).get("connections", {})
    entry = conns.get(_normalize_provider(provider))
    return entry.get("gateway_base_url") if entry else None


def public_status(store=None) -> dict:
    d = discover()
    conns = d.get("connections", {})
    out = []
    for provider in ("openrouter", "github", "deepgram", "pinecone", "box", "workos"):
        c = conns.get(provider)
        out.append({
            "provider": provider,
            "connected": bool(c),
            "managed": bool(c.get("managed")) if c else False,
            "source": (c or {}).get("source"),
            "gateway_base_url": (c or {}).get("gateway_base_url") if c else None,
        })
    # include any extra connected providers returned by the gateway
    known = {x["provider"] for x in out}
    for prov, c in conns.items():
        if prov not in known:
            out.append({"provider": prov, "connected": True, "managed": bool(c.get("managed")), "source": c.get("source"), "gateway_base_url": c.get("gateway_base_url")})
    return {
        "mode": d.get("mode"),
        "connections": out,
        "available": d.get("available", []),
        "restricted": d.get("restricted", []),
        "error": d.get("error"),
        "llm": llm_status(store),
    }


# ---------------------------------------------------------------------------
# GitHub through the connector
# ---------------------------------------------------------------------------

def _log(store, connector: str, method: str, path: str, status: int, started: float, note: str = ""):
    if store is not None:
        try:
            store.log_call(connector, method, path, status, int((_now() - started) * 1000), note)
        except Exception:  # noqa: BLE001
            pass


def github_request(store, method: str, path: str, payload=None, timeout: float = 25.0):
    base = connector_base("github")
    if not base:
        return 0, {"error": "GitHub connector is not available in this Sprite"}
    if not path.startswith("/"):
        path = "/" + path
    url = base + path
    started = _now()
    status, data = _http_json(url, method=method, payload=payload, timeout=timeout, headers={"X-GitHub-Api-Version": "2022-11-28"})
    _log(store, "github", method, path.split("?")[0], status, started)
    return status, data


def github_identity(store) -> dict | None:
    status, data = github_request(store, "GET", "/user")
    if status == 200 and isinstance(data, dict) and data.get("login"):
        return {"login": data.get("login"), "name": data.get("name"), "avatar_url": data.get("avatar_url"), "html_url": data.get("html_url")}
    return None


def github_publish_issue(store, title: str, body: str, repo: str | None = None) -> dict:
    """Create (or reuse) a repo and open an issue with the draft/briefing. Returns {url, number, repo}."""
    settings = store.settings() if store is not None else {}
    repo = (repo or settings.get("github_repo") or "attacker-code/hound").strip("/")
    who = github_identity(store)
    if not who:
        raise RuntimeError("GitHub connector is connected but /user failed")
    owner = repo.split("/")[0]
    name = repo.split("/")[1] if "/" in repo else "hound"
    if owner != who["login"]:
        repo = f"{who['login']}/{name}"
        owner = who["login"]
    status, _ = github_request(store, "GET", f"/repos/{repo}")
    created_repo = False
    if status == 404:
        st, data = github_request(store, "POST", "/user/repos", {
            "name": name,
            "description": "Hound — personal opportunity agent on a Fly.io Sprite",
            "private": False,
            "auto_init": True,
        })
        if st not in (200, 201):
            raise RuntimeError(f"could not create repo {repo}: HTTP {st} {str(data)[:160]}")
        created_repo = True
        time.sleep(1.2)
    elif status not in (200,):
        raise RuntimeError(f"could not read repo {repo}: HTTP {status}")
    st, data = github_request(store, "POST", f"/repos/{repo}/issues", {"title": title[:240], "body": body})
    if st not in (200, 201):
        raise RuntimeError(f"GitHub issue failed: HTTP {st} {str(data)[:200]}")
    return {"url": data.get("html_url"), "number": data.get("number"), "repo": repo, "created_repo": created_repo}


# ---------------------------------------------------------------------------
# OpenRouter through the managed connector
# ---------------------------------------------------------------------------

def llm_status(store=None) -> dict:
    base = connector_base("openrouter")
    settings = store.settings() if store is not None else {}
    return {
        "connected": bool(base),
        "available": bool(base) and _llm_state["fail_until"] < _now(),
        "model": settings.get("llm_model", "google/gemini-2.5-flash"),
        "last_error": _llm_state["last_error"],
        "cooldown_seconds": max(0, int(_llm_state["fail_until"] - _now())),
    }


def openrouter_chat(store, messages: list[dict], model: str | None = None, temperature: float = 0.2, max_tokens: int = 800, timeout: float = 60.0) -> str | None:
    base = connector_base("openrouter")
    if not base:
        return None
    if _llm_state["fail_until"] > _now():
        return None
    settings = store.settings() if store is not None else {}
    primary = model or settings.get("llm_model") or "nvidia/nemotron-3.5-lightning:free"
    models = []
    for m in [primary, "nvidia/nemotron-3.5-lightning:free", "prime-intellect/intellect-4:free", "google/gemma-4-31b-it:free"]:
        if m and m not in models:
            models.append(m)
    last_err = ""
    for m in models:
        for extra in ({"reasoning": {"enabled": False}}, {"reasoning": {"max_tokens": 50}}):
            payload = {"model": m, "messages": messages, "temperature": temperature, "max_tokens": max_tokens, **extra}
            status, data = 0, {}
            started = _now()
            for path in ("/v1/chat/completions", "/chat/completions"):
                status, data = _http_json(base + path, method="POST", payload=payload, timeout=timeout)
                _log(store, "openrouter", "POST", path, status, started, m)
                if status == 200:
                    break
                if status not in (404, 405):
                    break
            if status == 200 and isinstance(data, dict):
                try:
                    choice = (data.get("choices") or [{}])[0]
                    msg = choice.get("message") or {}
                    content = msg.get("content")
                    if isinstance(content, list):
                        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
                    content = (content or "").strip()
                    if content:
                        _llm_state["last_error"] = ""
                        return content
                    last_err = f"{m}: empty content (finish={choice.get('finish_reason')})"
                    break  # this variant produced no answer; try the next model
                except Exception:  # noqa: BLE001
                    last_err = f"{m}: unexpected response shape"
                    break
            err = ""
            if isinstance(data, dict):
                err = str(data.get("error") or data.get("message") or data)[:200]
            last_err = f"{m}: HTTP {status} {err}"
            if status == 400:
                continue  # this model rejected the reasoning option; try the other variant
            break  # rate limited / unavailable: move to the next model
    _llm_state["last_error"] = last_err[:300]
    _llm_state["fail_until"] = _now() + 30
    return None


def reset_llm_cooldown() -> None:
    _llm_state["fail_until"] = 0.0
    _llm_state["last_error"] = ""


# ---------------------------------------------------------------------------
# Security self-check: prove no provider keys live in the Sprite
# ---------------------------------------------------------------------------

SECRET_PATTERNS = [
    re.compile(r"sk-or-v1-[A-Za-z0-9]{16,}"),
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{30,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]
ENV_ALLOW = {"HOUND_OPENROUTER_GATEWAY", "HOUND_GITHUB_GATEWAY", "HOUND_GATEWAY_LIST_URL"}


def security_selfcheck(store, app_dir: str) -> dict:
    # 1) Environment variable names that look like credentials (never return values).
    env_names = []
    for k in os.environ:
        if k in ENV_ALLOW or k.startswith("HOUND_"):
            continue
        if re.search(r"(KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL|API_KEY)", k, re.I):
            env_names.append(k)
    # 2) Scan our own source tree for common secret formats.
    matches = 0
    files_scanned = 0
    skip_dirs = {".git", "__pycache__", "node_modules", ".venv", "data"}
    for root, dirs, files in os.walk(app_dir):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for fname in files:
            if fname.endswith((".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".pyc", ".woff", ".woff2")):
                continue
            path = os.path.join(root, fname)
            try:
                if os.path.getsize(path) > 1_500_000:
                    continue
                with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                    content = fh.read()
                files_scanned += 1
                for pat in SECRET_PATTERNS:
                    matches += len(pat.findall(content))
            except OSError:
                continue
    calls = store.snapshot().get("calls", []) if store is not None else []
    today = time.strftime("%Y-%m-%d", time.gmtime())
    calls_today = sum(1 for c in calls if time.strftime("%Y-%m-%d", time.gmtime(c.get("at", 0))) == today)
    on_sprite = os.path.exists("/.fly") or bool(shutil.which("sprite-env"))
    return {
        "on_sprite": on_sprite,
        "hostname": socket.gethostname(),
        "env_secret_names": env_names,
        "workspace_secret_matches": matches,
        "files_scanned": files_scanned,
        "keys_in_sprite": len(env_names) > 0 or matches > 0,
        "gateway_calls_total": len(calls),
        "gateway_calls_today": calls_today,
        "gateway_mode": discover().get("mode"),
        "checks": [
            {"id": "env", "ok": len(env_names) == 0, "label": "No provider credentials in environment"},
            {"id": "files", "ok": matches == 0, "label": "No key-like secrets in the Sprite filesystem"},
            {"id": "gateway", "ok": bool(discover().get("connections")), "label": "Connector gateway is active"},
        ],
    }
