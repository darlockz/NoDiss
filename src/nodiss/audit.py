"""Registro de auditoría y cola de acciones pendientes de aprobación."""
from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path


class Audit:
    """Una línea JSON por cada acción que el agente intentó, se ejecutara o no."""

    def __init__(self, directory: Path):
        self.path = Path(directory) / "audit.jsonl"

    def log(self, **entry) -> None:
        entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **entry}
        try:
            fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
            with os.fdopen(fd, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")
        except OSError:
            pass                      # la auditoría nunca debe tumbar al agente

    def tail(self, n: int = 20) -> list:
        try:
            lines = self.path.read_text(encoding="utf-8").splitlines()[-n:]
        except OSError:
            return []
        out = []
        for line in lines:
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
        return out


class Pending:
    """Acciones que el piloto automático quiso hacer sin nadie delante."""

    def __init__(self, directory: Path):
        self.path = Path(directory) / "pending.json"

    def _load(self) -> list:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []

    def _save(self, items: list) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, self.path)

    def add(self, tool: str, args: dict, risk: str, reason: str, origin: str = "") -> str:
        items = self._load()
        for it in items:               # no duplicar la misma petición
            if it["tool"] == tool and it["args"] == args:
                return it["id"]
        pid = uuid.uuid4().hex[:6]
        items.append({"id": pid, "ts": time.strftime("%Y-%m-%d %H:%M"), "tool": tool,
                      "args": args, "risk": risk, "reason": reason, "origin": origin})
        self._save(items[-50:])
        return pid

    def list(self) -> list:
        return self._load()

    def pop(self, pid: str):
        items = self._load()
        for i, it in enumerate(items):
            if it["id"] == pid:
                items.pop(i)
                self._save(items)
                return it
        return None
