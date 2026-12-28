"""Tiny crash-safe JSON store with a process-wide lock (no database dependency)."""
from __future__ import annotations

import copy
import json
import os
import threading
import time


class Store:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.db_path = os.path.join(data_dir, "db.json")
        self.profile_path = os.path.join(data_dir, "profile.json")
        self.seed_path = os.path.join(data_dir, "seed_opportunities.json")
        self.lock = threading.RLock()
        self.data = self._load()

    # -- persistence -------------------------------------------------------
    def _load(self) -> dict:
        default = {
            "meta": {
                "created_at": time.time(),
                "last_hunt": None,
                "hunt_running": False,
                "hunt_progress": [],
            },
            "profile": self._default_profile(),
            "opportunities": {},
            "runs": [],
            "calls": [],
            "chat": [],
            "settings": {
                "llm_enabled": True,
                "llm_model": os.environ.get("OPENROUTER_MODEL", "nvidia/nemotron-3.5-lightning:free"),
                "schedule": "0 8 * * *",
                "timezone": "America/Argentina/Buenos_Aires",
                "github_repo": os.environ.get("HOUND_GITHUB_REPO", "attacker-code/hound"),
            },
        }
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, encoding="utf-8") as fh:
                    loaded = json.load(fh)
                for k, v in default.items():
                    loaded.setdefault(k, v)
                loaded["meta"].setdefault("created_at", time.time())
                loaded["meta"]["hunt_running"] = False  # a crash must never leave it stuck
                loaded["settings"].setdefault("llm_model", default["settings"]["llm_model"])
                loaded["settings"].setdefault("github_repo", default["settings"]["github_repo"])
                return loaded
            except Exception:
                # keep a copy of the broken file, then start fresh
                try:
                    os.replace(self.db_path, self.db_path + f".broken.{int(time.time())}")
                except OSError:
                    pass
        data = default
        # first boot: load the seed snapshot if present
        if os.path.exists(self.seed_path):
            try:
                with open(self.seed_path, encoding="utf-8") as fh:
                    seed = json.load(fh)
                for opp in seed.get("opportunities", []):
                    opp = dict(opp)
                    opp["seen_in_last_hunt"] = False
                    opp.setdefault("status", "new")
                    data["opportunities"][opp["id"]] = opp
                data["meta"]["seeded_at"] = seed.get("fetched_at")
            except Exception:
                pass
        return data

    def _default_profile(self) -> dict:
        if os.path.exists(self.profile_path):
            try:
                with open(self.profile_path, encoding="utf-8") as fh:
                    return json.load(fh)
            except Exception:
                pass
        return {
            "name": "builder",
            "location": "Córdoba, Argentina",
            "focus": ["solana", "ai", "security"],
            "avoid": ["gaming"],
            "skills": ["Solana", "Anchor", "TypeScript", "Python"],
            "projects": [],
            "topic_weights": {},
        }

    def save(self) -> None:
        with self.lock:
            tmp = self.db_path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(self.data, fh, ensure_ascii=False, separators=(",", ":"))
            os.replace(tmp, self.db_path)

    # -- accessors ---------------------------------------------------------
    def snapshot(self) -> dict:
        with self.lock:
            return copy.deepcopy(self.data)

    def mutate(self, fn):
        """Run fn(data) under the lock and persist. Rolls back in-memory state if fn raises."""
        with self.lock:
            backup = copy.deepcopy(self.data)
            try:
                out = fn(self.data)
            except Exception:
                self.data = backup
                raise
            self.save()
            return out

    def profile(self) -> dict:
        with self.lock:
            return copy.deepcopy(self.data["profile"])

    def opportunities(self) -> dict:
        with self.lock:
            return copy.deepcopy(self.data["opportunities"])

    def settings(self) -> dict:
        with self.lock:
            return copy.deepcopy(self.data["settings"])

    def log_call(self, connector: str, method: str, path: str, status: int, ms: int, note: str = "") -> None:
        def _do(data):
            calls = data.setdefault("calls", [])
            calls.append({
                "at": time.time(),
                "connector": connector,
                "method": method,
                "path": path[:180],
                "status": status,
                "ms": ms,
                "note": note,
            })
            if len(calls) > 120:
                del calls[:-120]
        with self.lock:
            _do(self.data)
            self.save()
