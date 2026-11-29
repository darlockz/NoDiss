"""Memoria entre conversaciones: cosas que la persona pidió recordar.

Un archivo de texto (~/.config/nodiss/memoria.txt), una memoria por línea, que la
persona puede leer y corregir. Reglas, por seguridad y para que no se llene de
conclusiones erróneas del propio modelo:

- Solo se guarda lo que la persona pide guardar en ese turno («recuerda que…»);
  nunca en un turno en que se ha leído internet, ni sin nadie delante. El agente
  lo comprueba antes de ejecutar la herramienta (agent.py).
- Antes de cada petición se añaden al mensaje las memorias relevantes, con un
  tope de tamaño; si son pocas, todas.
"""
from __future__ import annotations

import re
import unicodedata

from . import config as config_mod

MAX_LINE = 300          # caracteres por memoria
MAX_MEMORIES = 200
BUDGET = 700            # caracteres de memoria que se añaden a cada petición

_STOP = set("a al algo con como cual de del donde el ella en es esa ese esta este hay la las le lo los "
            "me mi mis muy no o para pero por que se si sin su sus te tu tus un una uno y ya yo "
            "the a an and of to in is my me you it for on".split())


def path():
    return config_mod.config_dir() / "memoria.txt"


def load() -> list[str]:
    try:
        lines = path().read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return []
    return [l[2:].strip() if l.startswith("- ") else l.strip()
            for l in lines if l.strip() and not l.lstrip().startswith("#")]


def _save(items: list[str]) -> None:
    p = path()
    p.parent.mkdir(parents=True, exist_ok=True)
    head = ("# Memoria de NoDiss: lo que pediste recordar. Una línea por memoria;\n"
            "# puedes editar o borrar líneas a mano.\n")
    p.write_text(head + "".join(f"- {i}\n" for i in items), encoding="utf-8")


def _words(text: str) -> set[str]:
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return {w[:-1] if len(w) > 4 and w.endswith("s") else w
            for w in re.findall(r"[a-z0-9_./-]+", t) if w not in _STOP and len(w) > 2}


def add(text: str) -> dict:
    text = " ".join(str(text).split())[:MAX_LINE]
    if len(text) < 3:
        return {"ok": False, "error": "no hay nada que recordar"}
    items = load()
    if any(_words(text) == _words(i) for i in items):
        return {"ok": True, "note": "ya lo recordaba", "memories": len(items)}
    items.append(text)
    _save(items[-MAX_MEMORIES:])
    return {"ok": True, "saved": text, "memories": len(items)}


def forget(text: str) -> dict:
    items = load()
    want = _words(text)
    keep, gone = [], []
    for i in items:
        w = _words(i)
        (gone if want and len(want & w) >= max(1, min(len(want), len(w)) * 2 // 3) else keep).append(i)
    if not gone:
        return {"ok": False, "error": "no encontré esa memoria", "memories": items}
    _save(keep)
    return {"ok": True, "forgotten": gone}


def select(user_text: str, budget: int = BUDGET) -> list[str]:
    """Las memorias que hay que tener delante para esta petición."""
    items = load()
    if sum(len(i) + 4 for i in items) <= budget:
        return items
    want = _words(user_text)
    scored = sorted(((len(want & _words(i)), -n, i) for n, i in enumerate(items)), reverse=True)
    out, used = [], 0
    for score, _, i in scored:
        if score == 0 or used + len(i) + 4 > budget:
            continue
        out.append(i)
        used += len(i) + 4
    return out


def context_block(user_text: str) -> str:
    sel = select(user_text)
    if not sel:
        return ""
    return ("[Memoria (lo que la persona pidió recordar en conversaciones anteriores): "
            + " · ".join(sel) + "]\n")
