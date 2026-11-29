"""Tareas generadas por train/gen_tasks.py (datos para el LoRA v2), con el formato del banco.

    PYTHONPATH=src python3 bench/run.py --tasks-file ~/nodiss-train/v2/tareas.jsonl --save-traces trazas.jsonl

Cada tarea trae sus archivos de partida, la petición y una prueba oculta que el
modelo no ve; la comprobación la ejecuta en la carpeta de la tarea, aislada.
"""
from __future__ import annotations

import json
from pathlib import Path

from tasks import _write
from tasks_code import pytest_code


def _task(rec: dict) -> dict:
    files, test = rec.get("files") or {}, rec["test"]

    def setup(W):
        for name, body in files.items():
            _write(W, name, body)

    def check(r):
        return pytest_code(r, test, timeout=60)

    return dict(id="gen-" + rec["key"], cat="gen-" + rec.get("kind", "?"), level="generadas",
                prompt=rec["prompt"], setup=setup if files else None, check=check, approve=True)


def load(path: str) -> list:
    return [_task(json.loads(line)) for line in Path(path).expanduser().read_text().splitlines() if line.strip()]
