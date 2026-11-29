"""Rutina desatendida: el equipo se revisa solo.

La lanza nodiss-autopilot.timer. No hay nadie para confirmar, así que solo se
ejecuta lo que la política permite sin supervisión; el resto queda en cola
(`nodiss pending`) y se avisa con una notificación.
"""
from __future__ import annotations

import json
import subprocess
import time

from . import config as config_mod
from .agent import Agent
from .llm import LLMClient
from .tools import Context, journal_warning, system_info


def _out(argv, timeout=30) -> str:
    try:
        return subprocess.run(argv, capture_output=True, text=True, timeout=timeout,
                              stdin=subprocess.DEVNULL).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def snapshot() -> dict:
    """Estado del equipo recogido de forma determinista, sin pasar por el modelo."""
    ctx = Context(cwd="/", data_dir=config_mod.data_dir(), root_cmd=[])
    snap = system_info({}, ctx)
    for k in ("user", "home", "desktop", "hostname", "cpu_threads"):
        snap.pop(k, None)
    snap["failed_system_units"] = [
        l.split()[0] for l in _out(["systemctl", "--failed", "--no-legend", "--plain"]).splitlines()
        if l.strip()][:10]
    snap["failed_user_units"] = [
        l.split()[0] for l in _out(["systemctl", "--user", "--failed", "--no-legend",
                                    "--plain"]).splitlines() if l.strip()][:10]
    up = [l for l in _out(["apt", "list", "--upgradable"], 60).splitlines() if "/" in l]
    snap["upgradable_packages"] = len(up)
    snap["security_updates"] = sum("security" in l for l in up)
    errs = _out(["journalctl", "-q", "-p", "err", "--since", "-1h", "--no-pager", "-o", "cat"])
    lines = [l for l in errs.splitlines() if l.strip()]
    snap["errors_last_hour"] = {"count": len(lines), "sample": list(dict.fromkeys(lines))[-5:]}
    if journal_warning():
        snap["errors_last_hour"]["warning"] = journal_warning()
    return snap


def _save(result: dict) -> None:
    try:
        (config_mod.data_dir() / "autopilot-last.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=1))
    except OSError:
        pass


def findings(snap: dict) -> list[str]:
    """Asuntos que atender, detectados por reglas fijas sobre el estado.

    Un modelo pequeño pasa por alto datos sueltos de un JSON largo (por ejemplo,
    responde «todo en orden» con actualizaciones de seguridad pendientes). Por eso
    detectar es cosa del código; al modelo solo le queda atender cada asunto.
    """
    out = []
    units = snap.get("failed_user_units") or []
    if units:
        out.append(f"Servicios de usuario caídos: {', '.join(units)}. Reinicia cada uno una vez con "
                   "service (action=restart, scope=user) y comprueba cómo quedó; si vuelve a fallar, "
                   "no insistas y cuenta qué dice su registro.")
    units = snap.get("failed_system_units") or []
    if units:
        out.append(f"Servicios del sistema caídos: {', '.join(units)}. No los reinicies sin permiso: "
                   "mira su registro con service (action=logs) y cuenta qué pasa.")
    for mount, d in (snap.get("disks") or {}).items():
        if d.get("used_pct", 0) >= 90:
            out.append(f"El disco {mount} está al {d['used_pct']} % (quedan {d.get('free_gb', '?')} GB). "
                       "Limpia solo cachés y temporales, con trash y nunca con rm; no toques documentos, "
                       "fotos ni proyectos. Di cuánto se liberó.")
    sec = snap.get("security_updates") or 0
    if sec:
        out.append(f"Hay {sec} actualizaciones de seguridad pendientes "
                   f"({snap.get('upgradable_packages', sec)} paquetes en total). No las instales: "
                   "avisa a la persona con notify para que decida.")
    errs = snap.get("errors_last_hour") or {}
    if errs.get("count", 0) >= 20:
        out.append(f"{errs['count']} errores en el registro en la última hora. Resume los más repetidos "
                   "y a qué programa apuntan.")
    ram = snap.get("ram_mb") or {}
    if ram.get("total") and ram.get("available") is not None and ram["available"] < ram["total"] * 0.08:
        out.append(f"Queda poca memoria ({ram['available']} MB de {ram['total']}). Mira qué procesos "
                   "usan más con run_command y cuéntalo; no cierres nada.")
    return out


def build_prompt(snap: dict, instructions: str) -> str:
    items = findings(snap)
    if items:
        todo = ("Asuntos que atender en esta revisión, uno por uno:\n"
                + "\n".join(f"{i}. {t}" for i, t in enumerate(items, 1))
                + "\n\nAl terminar, resume en pocas líneas qué hiciste con cada asunto.")
    else:
        todo = "No hay nada que atender: no hagas nada y dilo en una línea."
    return (f"{instructions}\n\nEstado actual del equipo:\n"
            f"{json.dumps(snap, ensure_ascii=False, indent=1)}\n\n{todo}")


def run(cfg=None, llm=None, on_event=None) -> dict:
    cfg = cfg or config_mod.load()
    snap = snapshot()
    instructions = cfg.section("autopilot").get("instructions", "")
    custom = instructions != config_mod.DEFAULTS["autopilot"]["instructions"]
    if not findings(snap) and not custom:
        # Nada que atender y sin instrucciones propias: no hace falta despertar al modelo.
        result = {"when": time.strftime("%Y-%m-%d %H:%M"), "summary": "Todo en orden.", "queued": []}
        _save(result)
        return result
    llm = llm or LLMClient.from_config(cfg)
    agent = Agent(cfg, llm, approver=None, on_event=on_event, unattended=True,
                  origin="autopilot")
    prompt = build_prompt(snap, instructions)
    summary = agent.run(prompt)
    result = {"when": time.strftime("%Y-%m-%d %H:%M"), "summary": summary,
              "queued": agent.queued}
    _save(result)
    if agent.queued:
        n = len(agent.queued)
        subprocess.run(["notify-send", "-a", "NoDiss", "-i", "nodiss",
                        f"NoDiss: {n} acción(es) esperan tu aprobación",
                        "Ábrelas con «nodiss pending» o desde la barra de NoDiss."],
                       capture_output=True, check=False)
    return result
