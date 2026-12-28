"""A tiny local stand-in for the Sprites connector gateway, used only by tests and local demos."""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class MockGateway:
    def __init__(self):
        self.calls: list[dict] = []
        self.issues: list[dict] = []
        self.repos: set[str] = {"attacker-code/cazador"}
        self.created_repos: list[str] = []
        self.or_responses: list[str] = []
        self.lock = threading.Lock()
        gateway = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *args):
                return

            def _send(self, status: int, payload):
                body = json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _read(self):
                n = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(n) if n else b"{}"
                try:
                    return json.loads(raw or b"{}")
                except Exception:
                    return {}

            def do_GET(self):  # noqa: N802
                path = self.path.split("?")[0]
                with gateway.lock:
                    gateway.calls.append({"method": "GET", "path": path})
                if path == "/v1/gateway/list":
                    base = f"http://127.0.0.1:{gateway.port}"
                    return self._send(200, {
                        "connections": [
                            {"provider": "github", "gateway_base_url": f"{base}/gh", "name": "github"},
                            {"provider": "openrouter", "gateway_base_url": f"{base}/or", "name": "openrouter", "managed": True},
                        ],
                        "available": [],
                        "restricted": [],
                    })
                if path == "/gh/user":
                    return self._send(200, {"login": "attacker-code", "name": "Cazador Test", "html_url": "https://github.com/attacker-code"})
                if path == "/gh/users/attacker-code/repos":
                    return self._send(200, [
                        {"name": "fiado", "html_url": "https://github.com/attacker-code/fiado", "description": "On-chain store credit on Solana", "language": "Rust", "stargazers_count": 1, "pushed_at": "2026-12-22T00:00:00Z"},
                        {"name": "cazador", "html_url": "https://github.com/attacker-code/cazador", "description": "Personal opportunity agent on a Sprite", "language": "Python", "stargazers_count": 0, "pushed_at": "2026-12-27T00:00:00Z"},
                    ])
                if path.startswith("/gh/repos/"):
                    repo = path[len("/gh/repos/"):]
                    if repo in gateway.repos:
                        return self._send(200, {"full_name": repo})
                    return self._send(404, {"message": "Not Found"})
                return self._send(404, {"error": "not found"})

            def do_POST(self):  # noqa: N802
                path = self.path.split("?")[0]
                body = self._read()
                with gateway.lock:
                    gateway.calls.append({"method": "POST", "path": path, "body": body})
                if path == "/gh/user/repos":
                    name = body.get("name", "repo")
                    repo = f"attacker-code/{name}"
                    gateway.repos.add(repo)
                    gateway.created_repos.append(repo)
                    return self._send(201, {"full_name": repo})
                if path.startswith("/gh/repos/") and path.endswith("/issues"):
                    repo = path[len("/gh/repos/"):-len("/issues")]
                    if repo not in gateway.repos:
                        return self._send(404, {"message": "Not Found"})
                    issue = {"number": len(gateway.issues) + 1, "title": body.get("title"), "body": body.get("body"), "repo": repo}
                    with gateway.lock:
                        gateway.issues.append(issue)
                    return self._send(201, {"html_url": f"https://github.com/{repo}/issues/{issue['number']}", "number": issue["number"]})
                if path in ("/or/chat/completions", "/or/v1/chat/completions"):
                    msgs = body.get("messages") or []
                    system = " ".join(m.get("content", "") for m in msgs if m.get("role") == "system")
                    if gateway.or_responses:
                        content = gateway.or_responses.pop(0)
                    elif "Return ONLY valid JSON" in system:
                        content = json.dumps({
                            "pitch": "I'm attacker-code, a solo builder from Córdoba. I ship tested on-chain programs, web apps and demos in days.",
                            "why_fit": ["The brief matches Solana + AI-agent work I already ship.", "I can deliver a working end-to-end demo, not a deck."],
                            "plan": ["Ship a working devnet prototype with tests", "Publish a one-command repo and README", "Record a short text-overlay demo"],
                            "x_post": "Built my entry with Cazador: working demo, public repo and a short video. #buildinpublic",
                        })
                    else:
                        content = "Mock LLM reply grounded in the board: **Solana Latam Hackathon 2027** closes first. Open Radar to draft."
                    return self._send(200, {"choices": [{"message": {"role": "assistant", "content": content}}]})
                return self._send(404, {"error": "not found"})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def start(self):
        self.thread.start()
        return self

    def stop(self):
        self.server.shutdown()
        self.server.server_close()

    @property
    def base(self) -> str:
        return f"http://127.0.0.1:{self.port}"
