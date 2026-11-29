"""Capa de herramientas para el banco de pruebas.

El agente, la validación y la política son los de NoDiss sin cambios; lo único
que se sustituye es la función `run` de cada herramienta:

- Consultas (system_info, list_apps, read_file, búsquedas de apt, estado y
  registro de servicios, comandos que la política clasifica como seguros) se
  ejecutan de verdad.
- Lo que cambia el equipo (volumen, paquetes, servicios, energía, abrir apps,
  notificaciones) se simula con una respuesta con la misma forma que la real.
- Los archivos se escriben y borran de verdad, pero solo dentro de la carpeta
  de trabajo temporal de cada tarea; fuera de ella se simula.
- Los comandos que modifican o ejecutan código (scripts, python3 x.py) corren
  dentro de bubblewrap: solo ven esa carpeta en escritura, sin red ni /home.
- En programación difícil, read_file y find_files deben apuntar a la carpeta
  de la tarea o a una ruta dentro de ella. Incluso los comandos clasificados
  como seguros se ejecutan en bubblewrap.

Cada llamada queda registrada para que las tareas la puedan comprobar.
"""
from __future__ import annotations

import os
import shlex
import shutil
import subprocess

from nodiss import policy, tools, web
from nodiss.policy import Risk

import websim

_ORIGINAL = {name: t.run for name, t in tools.REGISTRY.items()}


def run_isolated(cmd, workdir, cwd=None, timeout=30, stdin=None):
    """El mismo aislamiento que usa la herramienta run_code de NoDiss."""
    return tools.sandbox_run(cmd, workdir, cwd, timeout, stdin)


class Sandbox:
    def __init__(self, workdir: str, state: dict | None = None, *, project_only: bool = False):
        self.workdir = os.path.realpath(workdir)
        self.project_only = project_only
        self.calls: list[dict] = []
        self.state = {"volume": 55, "mute": False, "brightness": 80, "dark_mode": False,
                      "wifi": True, "bluetooth": True}
        self.state.update(state or {})
        self.installed: set = set()      # paquetes «instalados» durante la tarea
        self.blocked = 0                 # comandos de código arbitrario (ejecutados aislados)
        self.simulated = 0               # comandos que tocaban fuera de la carpeta

    # -- utilidades ---------------------------------------------------------
    def inside(self, path: str, ctx) -> bool:
        p = os.path.realpath(tools._expand(path, ctx))
        return p == self.workdir or p.startswith(self.workdir + os.sep)

    def _command_is_local(self, cmd: str, cwd: str) -> bool:
        """True si un comando que modifica solo menciona rutas de la carpeta de trabajo."""
        home = os.path.expanduser("~")
        if not os.path.realpath(cwd).startswith(self.workdir):
            return False
        try:
            toks = shlex.split(cmd.replace("${HOME}", home).replace("$HOME", home))
        except ValueError:
            return False
        for t in toks:
            for path in t.split("=", 1)[-1:]:
                if path.startswith("~"):
                    path = os.path.expanduser(path)
                if "/" not in path:
                    continue
                if path == "/dev/null" or path.startswith("/dev/std"):
                    continue
                if ".." in path.split("/"):
                    return False
                if path.startswith("/") and not os.path.realpath(path).startswith(self.workdir):
                    return False
        return True

    # -- herramientas ---------------------------------------------------------
    def threed_generate(self, a, ctx):
        self.simulated += 1
        return {"simulated": True, "message": "Generación 3D simulada en el banco de pruebas."}

    def run_command(self, a, ctx):
        cwd = tools._expand(a.get("cwd") or ctx.cwd, ctx)
        risk, _ = policy.classify_command(a.get("command", ""), cwd=cwd)
        if self.project_only and not self.inside(cwd, ctx):
            raise tools.ToolError("banco de pruebas: cwd debe ser la carpeta de la tarea")
        if risk == Risk.SAFE and not self.project_only:
            return _ORIGINAL["run_command"](a, ctx)
        if risk == Risk.SAFE or (
            risk in (Risk.MODIFY, Risk.ELEVATED) and self._command_is_local(a["command"], cwd)
        ):
            prog = tools._interactive(a["command"])
            if prog:
                return _ORIGINAL["run_command"](a, ctx)      # mismo error que en NoDiss
            if risk == Risk.ELEVATED:
                self.blocked += 1                            # cuenta de código ejecutado aislado
            timeout = max(1, min(int(a.get("timeout") or 30), 60))
            code, out, err = run_isolated(a["command"], self.workdir, cwd, timeout)
            res = {"exit_code": code, "stdout": tools.clip(out, ctx.max_output)}
            if err.strip():
                res["stderr"] = tools.clip(err, ctx.max_output // 3)
            if code == 124:
                res["error"] = f"se canceló tras {timeout}s"
            return tools.missing_command_hint(a["command"], res)
        self.simulated += 1
        return {"exit_code": 0, "stdout": ""}           # simulado: no se ejecuta

    def read_file(self, a, ctx):
        if self.project_only and not self.inside(a["path"], ctx):
            raise tools.ToolError("banco de pruebas: lee archivos de la carpeta de la tarea")
        return _ORIGINAL["read_file"](a, ctx)

    def find_files(self, a, ctx):
        if self.project_only and not self.inside(a["path"], ctx):
            raise tools.ToolError("banco de pruebas: busca en la carpeta de la tarea")
        return _ORIGINAL["find_files"](a, ctx)

    def run_code(self, a, ctx):
        if not self.inside(a.get("cwd") or ctx.cwd, ctx):
            return {"error": "banco de pruebas: cwd debe ser la carpeta de la tarea"}
        self.blocked += 1
        return _ORIGINAL["run_code"](a, ctx)

    def root_command(self, a, ctx):
        return {"ok": True, "exit_code": 0, "output": ""}

    def write_file(self, a, ctx):
        if self.inside(a["path"], ctx):
            return _ORIGINAL["write_file"](a, ctx)
        if self.project_only:
            raise tools.ToolError("banco de pruebas: escribe en la carpeta de la tarea")
        return {"ok": True, "path": tools._expand(a["path"], ctx),
                "bytes": len(a["content"].encode())}

    def edit_file(self, a, ctx):
        if self.inside(a["path"], ctx):
            return _ORIGINAL["edit_file"](a, ctx)
        if self.project_only:
            raise tools.ToolError("banco de pruebas: edita archivos de la carpeta de la tarea")
        return {"ok": True, "path": tools._expand(a["path"], ctx), "replacements": 1}

    def trash(self, a, ctx):
        path = tools._expand(a["path"], ctx)
        if self.inside(a["path"], ctx):
            if not os.path.lexists(path):
                raise tools.ToolError(f"no existe {path}")
            if os.path.isdir(path) and not os.path.islink(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
        return {"ok": True, "moved_to_trash": path, "note": "se puede restaurar desde la Papelera"}

    def open(self, a, ctx):
        target = a["target"].strip()
        if "://" in target or target.startswith("mailto:") or os.path.exists(tools._expand(target, ctx)):
            return {"ok": True, "opened": target}
        if target.lower() in self.installed:
            return {"ok": True, "launched": target, "id": target.lower()}
        app, _ = tools._find_app(target)
        if not app and target.split()[0] in tools.INTERACTIVE and shutil.which(target.split()[0]):
            return {"ok": True, "launched_in_terminal": target}
        if not app:
            return {"ok": False, "error": f"no encontré una aplicación, archivo ni URL para '{target}'",
                    "hint": "usa list_apps para ver los nombres disponibles"}
        return {"ok": True, "launched": app["name"], "id": app["id"]}

    def packages(self, a, ctx):
        if a["action"] in ("search", "info", "list_upgradable"):
            return _ORIGINAL["packages"](a, ctx)
        names = tools._pkgs(a)                           # misma validación de nombres
        if a["action"] in ("install", "remove") and not names:
            raise tools.ToolError("indica los paquetes en 'names'")
        if a["action"] == "install":
            self.installed.update(names)
        if a["action"] == "remove":
            self.installed.difference_update(names)
        return {"ok": True, "exit_code": 0, "output": f"apt {a['action']}: terminado"}

    def service(self, a, ctx):
        if a["action"] in ("status", "logs"):
            return _ORIGINAL["service"](a, ctx)
        res = {"ok": True, "exit_code": 0, "output": ""}
        if a["action"] in ("start", "restart"):
            res["state_after"] = "active"
        return res

    def desktop_setting(self, a, ctx):
        name, value = a["setting"], a.get("value")
        get = value in (None, "", "get")
        s = self.state
        if name == "wallpaper":
            if get:
                raise tools.ToolError("indica la ruta de la imagen en 'value'")
            tools.wallpaper_path(value, ctx)
            return {"ok": True, "output": ""}
        if name in ("volume", "brightness"):
            if not get:
                s[name] = tools._pct(value)
            if name == "volume":
                return {"volume_percent": s["volume"], "muted": s["mute"]}
            return {"ok": True, "brightness": f"{s['brightness']}%"} if get else {"ok": True, "output": f"{s['brightness']}%"}
        if name == "mute":
            s["mute"] = (not s["mute"]) if get else tools._onoff(value)
            return {"ok": True, "volume_percent": s["volume"], "muted": s["mute"]}
        if not get:
            s[name] = tools._onoff(value)
        if name == "dark_mode":
            return {"ok": True, "color_scheme": "BreezeDark" if s[name] else "BreezeLight"}
        if name == "bluetooth":
            return {"powered": s[name]} if get else {"ok": True, "output": ""}
        return {"wifi": "enabled" if s[name] else "disabled"} if get else {"ok": True, "output": ""}

    def notify(self, a, ctx):
        return {"ok": True}

    # Internet de pruebas (bench/websim.py): nunca se sale a la red de verdad.
    def web_search(self, a, ctx):
        res = websim.search(a["query"], a.get("kind") or "web", a.get("max_results") or 6)
        return tools.search_note(res, ctx)

    def web_fetch(self, a, ctx):
        local = websim.local_url(str(a["url"]).strip())
        if local is None:
            raise tools.ToolError("no existe ese sitio (o no hay conexión a internet)")
        try:
            res = web.fetch(local, a.get("start") or 0, allow_local=True)   # el lector real
        except web.WebError as e:
            raise tools.ToolError(tools.fetch_failed(str(e), a["url"], ctx))
        res["url"] = a["url"]
        return tools.fetch_note(res, a["url"], ctx)

    def power(self, a, ctx):
        return {"ok": True, "output": ""}

    # -- instalación ----------------------------------------------------------
    def install(self) -> None:
        for name, t in tools.REGISTRY.items():
            impl = getattr(self, name, None) or _ORIGINAL[name]
            t.run = self._recording(name, impl)

    def _recording(self, name, impl):
        def run(a, ctx):
            entry = {"tool": name, "args": dict(a)}
            self.calls.append(entry)
            try:
                res = impl(a, ctx)
            except tools.ToolError as e:
                entry["error"] = str(e)
                raise
            entry["result"] = tools.to_text(res, 300)[:300]
            return res
        return run

    @staticmethod
    def uninstall() -> None:
        for name, t in tools.REGISTRY.items():
            t.run = _ORIGINAL[name]
