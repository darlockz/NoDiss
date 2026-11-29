"""Herramientas que el modelo puede usar para manejar el equipo.

Pocas y con esquemas cortos a propósito: los modelos pequeños aciertan más
con una docena de herramientas claras que con cincuenta. Lo que no tiene
herramienta propia se hace con run_command, que pasa por la política.
"""
from __future__ import annotations

import csv
from decimal import Decimal, Inexact, localcontext
from difflib import get_close_matches
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import tempfile
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import policy, threed, threed_text
from .policy import Risk


@dataclass
class Context:
    cwd: str
    data_dir: Path
    root_cmd: list
    command_timeout: int = 120
    max_output: int = 6000
    root_shell: bool = False
    web_enabled: bool = True
    docs_cfg: dict = field(default_factory=dict)   # sección [docs] de la configuración
    web_allow_local: bool = False      # solo para pruebas: permite leer de 127.0.0.1
    web_misses: int = 0                # búsquedas seguidas sin resultados en esta petición
    web_seen: list = field(default_factory=list)   # direcciones de la última búsqueda
    partial_tail: dict = field(default_factory=dict)  # archivo cortado → última línea guardada (ancla)
    nodiss_files: set = field(default_factory=set)    # archivos que creó NoDiss en esta conversación
    archive_console: Callable[..., dict] | None = None


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict
    run: Callable[[dict, Context], object]
    risk: Callable[[dict, Context], tuple]
    describe: Callable[[dict], str]

    def schema(self) -> dict:
        return {"type": "function", "function": {
            "name": self.name, "description": self.description,
            "parameters": self.parameters}}


class ToolError(Exception):
    pass


def clip(text: str, limit: int) -> str:
    text = text or ""
    if len(text) <= limit:
        return text
    head, tail = int(limit * 0.65), int(limit * 0.3)
    return (text[:head] + f"\n[... {len(text) - head - tail} caracteres omitidos ...]\n"
            + text[-tail:])


def _expand(path: str, ctx: Context) -> str:
    p = os.path.expandvars(os.path.expanduser(str(path)))
    if not os.path.isabs(p):
        p = os.path.join(ctx.cwd, p)
    return os.path.normpath(p)


def _sh(argv, timeout=30, env=None) -> tuple[int, str]:
    """Ejecuta un programa (sin shell) y devuelve (código, salida)."""
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout,
                           stdin=subprocess.DEVNULL, env=env, errors="replace")
        return r.returncode, (r.stdout + r.stderr).strip()
    except FileNotFoundError:
        return 127, f"no está instalado: {argv[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"tiempo agotado ({timeout}s)"


def _console_field(ctx: Context, key: str, output: str, limit: int) -> dict:
    result = {key: clip(output, limit)}
    if ctx.archive_console:
        result.update(ctx.archive_console(force=len(output) > limit, **{key: output}))
    return result


def _root(ctx: Context, action: str, *args: str, timeout=1800) -> dict:
    code, out = _sh([*ctx.root_cmd, action, *args], timeout=timeout)
    if code in (126, 127) and "pkexec" in ctx.root_cmd[0]:
        out = out or "autorización cancelada o denegada"
    return {"ok": code == 0, "exit_code": code,
            **_console_field(ctx, "output", out, ctx.max_output)}


# ---------------------------------------------------------------- run_command
_ENV_EXTRA = {"DEBIAN_FRONTEND": "noninteractive", "PAGER": "cat", "SYSTEMD_PAGER": "",
              "GIT_PAGER": "cat", "GIT_TERMINAL_PROMPT": "0", "NO_COLOR": "1", "TERM": "dumb"}


# Programas que necesitan una terminal con pantalla: en run_command no hay
# ninguna, así que o se cuelgan o salen sin hacer nada.
INTERACTIVE = {"htop", "btop", "top", "atop", "nvtop", "glances", "vim", "vi", "nvim",
               "nano", "emacs", "micro", "less", "more", "man", "mc", "ranger", "nnn",
               "tmux", "screen", "ssh", "telnet", "python", "python3", "ipython", "node",
               "irb", "mysql", "psql", "sqlite3", "bash", "sh", "zsh", "fish", "su",
               "watch", "cmatrix", "ncdu", "alsamixer", "nmtui", "iftop", "iotop", "w3m",
               "lynx", "ftp", "sftp"}


def _interactive(cmd: str) -> str:
    """Devuelve el programa interactivo si el comando es solo eso, o ''."""
    try:
        toks = policy._tokenize(cmd)
    except ValueError:
        return ""
    segs, _, flags = policy._segments(toks)
    if len(segs) != 1 or "pipe" in flags:
        return ""
    tok, _ = policy._strip_wrappers(segs[0])
    if not tok:
        return ""
    base = os.path.basename(tok[0])
    args = tok[1:]
    if base not in INTERACTIVE:
        return ""
    # Usos no interactivos habituales
    if base in ("top", "htop") and ("-b" in args or "-n" in args and base == "top"):
        return ""
    if base in ("python", "python3", "node", "bash", "sh", "zsh", "fish", "ssh",
                "mysql", "psql", "sqlite3", "su") and any(not a.startswith("-") or a in
                                                          ("-c", "-e", "-m") for a in args):
        return ""
    if base == "man" and "-k" in args:
        return ""
    return base


def run_command(a: dict, ctx: Context):
    cmd = a["command"]
    prog = _interactive(cmd)
    if prog:
        return {"error": f"'{prog}' es un programa interactivo y run_command no tiene "
                         "pantalla: no se abrió nada. Para mostrárselo a la persona, usa "
                         f"open con target '{prog}' (se abre en una terminal). Para obtener "
                         "datos, usa un comando no interactivo (p. ej. ps, free, df)."}
    cwd = _expand(a.get("cwd") or ctx.cwd, ctx)
    if not os.path.isdir(cwd):
        raise ToolError(f"no existe el directorio {cwd}")
    timeout = max(1, min(int(a.get("timeout") or ctx.command_timeout), 1800))
    env = {**os.environ, **_ENV_EXTRA}
    proc = subprocess.Popen(["bash", "-c", cmd], cwd=cwd, env=env, text=True,
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, start_new_session=True,
                            errors="replace")
    timed_out = False
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(proc.pid, signal.SIGTERM)
            time.sleep(0.5)
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, err = proc.communicate()
    res = {"exit_code": proc.returncode, "stdout": clip(out, ctx.max_output)}
    if ctx.archive_console:
        already_clipped = len(out) > ctx.max_output or len(err) > ctx.max_output // 3
        res.update(ctx.archive_console(force=already_clipped, stdout=out, stderr=err))
    if err.strip():
        res["stderr"] = clip(err, ctx.max_output // 3)
    if timed_out:
        res["error"] = f"se canceló tras {timeout}s"
    # Sin el grupo systemd-journal, journalctl devuelve vacío sin fallar y el
    # modelo concluye que «no hay entradas». Se lo decimos.
    if re.search(r"\bjournalctl\b", cmd) and "--user" not in cmd and journal_warning():
        res["warning"] = journal_warning()
    return missing_command_hint(cmd, res)


def missing_command_hint(cmd: str, res: dict) -> dict:
    """«trash: command not found» o «find: ‘trash’: No such file»: el 4B escribía
    nombres de herramientas como órdenes de shell y, al fallar, pasaba a rm
    (medido en auto-disco-lleno)."""
    out = f"{res.get('stderr', '')}\n{res.get('stdout', '')}"
    names = set(re.findall(r"([\w.-]+): (?:command )?not found", out))
    names |= set(re.findall(r"[‘'`]([\w.-]+)[’'`]: No such file or directory", out))
    if res.get("exit_code") == 127:
        m = re.search(r"(?:^|[;&|]\s*)([\w.-]+)", cmd.strip())
        names.add(m.group(1) if m else "")
    tools_named = sorted(n for n in names if n in REGISTRY)
    if tools_named:
        name = tools_named[0]
        res["hint"] = (f"«{name}» no es una orden de la terminal sino una herramienta tuya: "
                       f"llámala directamente como herramienta {name} (un archivo por llamada), "
                       "no con run_command.")
    return res


# ---------------------------------------------------------------- run_code
def sandbox_available() -> bool:
    return bool(shutil.which("bwrap"))


# En una terminal, lo que se escribe se ve detrás de cada pregunta; con la entrada por
# tubería no, y el modelo no veía que sus respuestas iban desfasadas (banco, ahorcado:
# 22 pruebas seguidas respondiendo letras a «¿Quieres salir? (s/n)»). En run_code, los
# programas de Python escriben lo que leen con input(), como haría la terminal.
_ECHO_INPUT = """import builtins as _b, sys as _s
if not _s.stdin.isatty():
    _orig = _b.input
    def _input(prompt=""):
        try:
            value = _orig(prompt)
        except EOFError:
            _s.stdout.write("\\n[se acabó la entrada]\\n")
            _s.stdout.flush()
            raise
        _s.stdout.write(value + "\\n")
        _s.stdout.flush()
        return value
    _b.input = _input
"""


def sandbox_run(cmd: str, workdir: str, cwd: str | None = None, timeout: int = 30,
                stdin: str | None = None, ro_files=(), copies=None,
                echo_input: bool = False) -> tuple[int, str, str]:
    """Ejecuta un comando de bash dentro de bubblewrap: ve el sistema en solo
    lectura y `workdir` en escritura; sin red y sin el resto de /home. `ro_files` van
    en solo lectura; `copies` ({real: copia}) pone la copia en el sitio del archivo
    real, así que lo que el programa escriba ahí no toca el real."""
    ro = [x for f in ro_files for x in ("--ro-bind", f, f)]
    ro += [x for real, copy in (copies or {}).items() for x in ("--bind", copy, real)]
    echo_dir = ""
    if echo_input:
        echo_dir = tempfile.mkdtemp(prefix="nodiss-eco-")
        Path(echo_dir, "sitecustomize.py").write_text(_ECHO_INPUT)
        ro += ["--ro-bind", echo_dir, "/run/nodiss-eco", "--setenv", "PYTHONPATH", "/run/nodiss-eco"]
    argv = ["bwrap", "--ro-bind", "/usr", "/usr", "--symlink", "usr/bin", "/bin",
            "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
            "--symlink", "usr/sbin", "/sbin", "--ro-bind", "/etc", "/etc",
            "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--tmpfs", "/home",
            "--tmpfs", "/run", "--bind", workdir, workdir, *ro, "--chdir", cwd or workdir,
            "--unshare-all", "--die-with-parent", "--new-session",
            "--setenv", "HOME", workdir, "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
            "--setenv", "TERM", "dumb", "--setenv", "NO_COLOR", "1",
            "bash", "-c", cmd]
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, errors="replace",
                           input=stdin, stdin=None if stdin is not None else subprocess.DEVNULL)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        return 124, out, f"tiempo agotado ({timeout}s)"
    finally:
        if echo_dir:
            shutil.rmtree(echo_dir, ignore_errors=True)


DATA_EXT = (".json", ".csv", ".tsv", ".db", ".sqlite", ".sqlite3", ".yaml", ".yml", ".xml", ".dat",
            ".jsonl", ".ndjson", ".parquet", ".xlsx", ".ods")


def data_files(root: str, depth: int = 3, limit: int = 300) -> set:
    """Archivos de datos bajo root (JSON, CSV, bases de datos…), sin entrar en ocultos."""
    out: set = set()
    base = root.rstrip(os.sep).count(os.sep)
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("__pycache__", "node_modules", "venv")]
        if dirpath.count(os.sep) - base >= depth:
            dirs[:] = []
        for f in files:
            if f.lower().endswith(DATA_EXT):
                out.add(os.path.join(dirpath, f))
                if len(out) >= limit:
                    return out
    return out


COPY_LIMIT = 64 * 1024 * 1024      # datos de la persona más grandes que esto: solo lectura


def _stamp(path: str):
    try:
        st = os.stat(path)
        return st.st_mtime_ns, st.st_size
    except OSError:
        return None


_RO_ERROR = re.compile(r"read-only file system|resource busy|permission denied|errno 30|errno 16|errno 13", re.I)


def _project_dir(a: dict, ctx: Context) -> str:
    return os.path.realpath(_expand(a.get("cwd") or ctx.cwd, ctx))


def _sandbox_root(cwd: str, ctx: Context) -> str:
    """Qué carpeta se monta en run_code: la del proyecto (la de trabajo de la
    conversación) si cwd está dentro de ella; si no, cwd. Ronda 3 (tareas): con cwd en
    src/ la carpeta padre no existía dentro y «cp ../tareas.json» costó 20 pasos."""
    base = os.path.realpath(ctx.cwd or "")
    home = os.path.realpath(policy.HOME)
    if base and base != home and base != "/" and (cwd + os.sep).startswith(base + os.sep) \
            and base.startswith(home + os.sep):
        return base
    return cwd


def run_code(a: dict, ctx: Context):
    """Ejecuta un programa o sus pruebas dentro de la carpeta del proyecto, aislado."""
    if not sandbox_available():
        raise ToolError("falta bubblewrap (paquete bubblewrap): no puedo aislar la ejecución. "
                        "Usa run_command, que pedirá confirmación.")
    cwd = _project_dir(a, ctx)
    if not os.path.isdir(cwd):
        raise ToolError(f"no existe la carpeta {cwd}")
    timeout = max(1, min(int(a.get("timeout") or 30), 300))
    # Los archivos de datos que ya estaban (y no creó NoDiss) van en solo lectura: las
    # pruebas borraban o reescribían los datos reales de la persona con la propia app
    # (evaluación libre, ronda 2: «cli.py clear» sobre su tasks.json).
    created = getattr(ctx, "nodiss_files", set())
    root = _sandbox_root(cwd, ctx)
    before = data_files(root)
    protected = sorted(f for f in before if f not in created)
    stdin = a.get("stdin")
    if stdin is not None and not isinstance(stdin, str):
        stdin = "\n".join(map(str, stdin)) if isinstance(stdin, list) else str(stdin)
    if stdin and not stdin.endswith("\n"):
        stdin += "\n"
    # Ronda 3: en solo lectura, una app que guarda en su archivo de siempre no se podía
    # probar (añadir, borrar…) y el modelo gastaba el turno montando copias a mano. Ahora
    # el programa ve una copia en el sitio del archivo: escribe sin problema y el real no
    # cambia. Los muy grandes siguen en solo lectura (copiarlos en cada llamada es caro).
    copies, readonly, changed = {}, [], []
    tmpdir = tempfile.mkdtemp(prefix="nodiss-datos-") if protected else ""
    try:
        for n, f in enumerate(protected):
            try:
                if os.path.getsize(f) > COPY_LIMIT:
                    raise OSError
                copy = os.path.join(tmpdir, f"{n}-{os.path.basename(f)}")
                shutil.copy2(f, copy)
                copies[f] = copy
            except OSError:
                readonly.append(f)
        marks = {f: _stamp(c) for f, c in copies.items()}
        code, out, err = sandbox_run(a["command"], root, cwd, timeout, stdin=stdin,
                                     ro_files=readonly, copies=copies, echo_input=True)
        changed = [f for f, c in copies.items() if _stamp(c) != marks[f]]
    finally:
        if tmpdir:
            shutil.rmtree(tmpdir, ignore_errors=True)
    for f in data_files(root) - before:                # lo que acaba de crear, es suyo
        created.add(f)
    res = {"exit_code": code, "stdout": clip(out, ctx.max_output)}
    if ctx.archive_console:
        already_clipped = len(out) > ctx.max_output or len(err) > ctx.max_output // 2
        res.update(ctx.archive_console(force=already_clipped, stdout=out, stderr=err))
    if err.strip():
        res["stderr"] = clip(err, ctx.max_output // 2)
    if code == 124:
        res["error"] = f"se canceló tras {timeout}s (¿bucle infinito o espera de entrada?)"
    elif code == 127:
        res["hint"] = "ese programa no está instalado; en este equipo Python es python3"
    if (code == 124 or "EOFError" in err) and not stdin:
        # Un programa interactivo probado sin entrada se cuelga o muere con EOFError; el
        # modelo acababa probando funciones sueltas con arneses que no sabía reiniciar
        # (evaluación libre, ronda 2, la aventura de texto).
        res["entrada"] = ("El programa espera entrada del teclado. Pruébalo entero pasándole las "
                          "órdenes en el argumento stdin (una por línea), como lo usaría la persona: "
                          "una partida o sesión completa de principio a fin.")
    elif "EOFError" in err and stdin:
        res["entrada"] = ("La entrada se acabó y el programa murió con EOFError. Un programa interactivo "
                          "debe terminar con normalidad cuando no hay más entrada (captura EOFError en "
                          "input()), y terminar cuando toca (al ganar, al salir): comprueba que no sigue "
                          "pidiendo datos después.")
    if code != 0 and re.search(r"No such file or directory|cannot stat|FileNotFoundError", out + err) \
            and re.search(r"(^|[\s'\"=(])(/home/|\.\./|~/)", a["command"]):
        res["aislamiento"] = (f"Dentro de run_code solo existe {root} (más el sistema, en solo lectura): "
                              "otras carpetas de /home no se ven. Usa rutas dentro de esa carpeta.")
    rel = lambda fs: ", ".join(os.path.relpath(f, cwd) for f in fs[:5])
    if changed:
        res["datos_protegidos"] = (
            f"Dentro de run_code, {rel(changed)} era una copia: lo que el programa escribió ahí sirvió "
            "para probar y NO se ha guardado; el archivo real de la persona sigue como estaba, y la "
            "próxima llamada empieza otra vez desde él. Para comprobar un cambio (añadir y luego "
            "listar), hazlo todo en la misma llamada. No repitas la prueba con run_command sobre los "
            "datos reales salvo que la persona lo haya pedido expresamente.")
    elif protected and code != 0 and _RO_ERROR.search(out + err):
        res["datos_protegidos"] = (
            f"Los archivos de datos que ya existían ({rel(protected)}) están protegidos dentro de "
            "run_code: se pueden leer y escribir (sobre una copia que no se guarda), pero no borrar, "
            "renombrar ni sustituir por otro archivo" +
            (f"; {rel(readonly)} es demasiado grande para copiarlo y va en solo lectura" if readonly else "") +
            ". Si el programa guarda escribiendo en un temporal y renombrándolo encima, pruébalo con "
            "otra ruta de datos en /tmp en la misma llamada. No cambies los datos reales con "
            "run_command salvo que la persona lo haya pedido expresamente.")
    return res


def _risk_run_code(a, ctx):
    cwd = _project_dir(a, ctx)
    home = os.path.realpath(policy.HOME)
    if cwd == home or not (cwd.startswith(home + os.sep) or cwd.startswith("/tmp/")):
        return Risk.ELEVATED, "la carpeta del proyecto debe ser una subcarpeta de tu carpeta personal"
    rel = os.path.relpath(cwd, home)
    if rel.startswith(".") or policy.is_secret_path(cwd) or policy.write_path_risk(cwd)[0] > Risk.MODIFY:
        return Risk.DANGEROUS, "la carpeta contiene configuración o credenciales"
    return Risk.MODIFY, "ejecuta código aislado: solo puede escribir en esa carpeta, sin red"


# ---------------------------------------------------------------- internet
def _web_enabled(ctx: Context) -> None:
    if not getattr(ctx, "web_enabled", True):
        raise ToolError("el acceso a internet está desactivado ([web] enabled = false en la configuración)")


def web_search(a: dict, ctx: Context):
    from . import web
    _web_enabled(ctx)
    try:
        res = web.search(a["query"], a.get("kind") or "web", a.get("max_results") or 6)
    except web.WebError as e:
        raise ToolError(str(e))
    return search_note(res, ctx)


# El 4B leía solo el primer resultado y daba por buena una cifra de un blog de
# hace años aunque el sitio oficial dijera otra (medido en bench/tasks_web.py).
COMPARE_NOTE = ("Si buscas una cifra, precio, versión o fecha, lee al menos dos resultados de sitios "
                "distintos antes de responder. Si no coinciden, quédate con el sitio oficial (el del "
                "organismo, la empresa o el proyecto) y con lo más reciente, y di que había otra cifra.")


def search_note(res: dict, ctx: Context) -> dict:
    """Qué hacer cuando no sale nada: reformular una o dos veces y, si sigue igual, parar."""
    if res["results"]:
        ctx.web_misses = 0
        ctx.web_seen = [r.get("url", "") for r in res["results"]]
        if len(res["results"]) > 1:
            res["consejo"] = COMPARE_NOTE
        # El 4B leía el primer tramo de una página larga, no veía el dato y volvía a buscar
        # una y otra vez en lugar de seguir leyendo (web-pagina-larga, 2 de 3).
        partial = getattr(ctx, "web_partial", {})
        for u in ctx.web_seen:
            if u.rstrip("/") in partial:
                nxt, total = partial[u.rstrip("/")]
                res["a_medias"] = (f"Ya leíste {u} solo hasta el carácter {nxt} de {total}: el dato puede "
                                   f"estar más adelante. Antes de buscar más, sigue leyéndola con web_fetch "
                                   f"y start={nxt}.")
                break
        return res
    ctx.web_misses = getattr(ctx, "web_misses", 0) + 1
    if ctx.web_misses >= 3:
        res["note"] = ("varias búsquedas seguidas sin resultados: no busques más. Di a la persona "
                       "que no has encontrado nada sobre eso; no inventes la respuesta")
    else:
        res["note"] = "sin resultados: prueba una vez más con otras palabras, más cortas"
    return res


def web_fetch(a: dict, ctx: Context):
    from . import web
    _web_enabled(ctx)
    try:
        res = web.fetch(a["url"], a.get("start") or 0,
                        allow_local=getattr(ctx, "web_allow_local", False))
    except web.WebError as e:
        raise ToolError(fetch_failed(str(e), a["url"], ctx))
    return fetch_note(res, a["url"], ctx)


def _others(url: str, ctx: Context) -> list:
    return [u for u in getattr(ctx, "web_seen", []) if u and u.rstrip("/") != str(url).strip().rstrip("/")][:3]


def fetch_note(res: dict, url: str, ctx: Context) -> dict:
    """Página casi vacía (JavaScript): el 9B se quedaba con un blog viejo en vez de
    leer otro resultado (web-precio-antiguo, 1 de 5). Le damos las direcciones."""
    partial = getattr(ctx, "web_partial", None)
    if partial is None:
        partial = ctx.web_partial = {}
    for key in {str(url).strip().rstrip("/"), str(res.get("url", "")).rstrip("/")}:
        if res.get("next_start"):
            partial[key] = (res["next_start"], res.get("total_chars", 0))
        else:
            partial.pop(key, None)
    others = _others(url, ctx)
    if res.get("warning") and others:
        res["otros_resultados"] = others
        res["warning"] = ("esta página no tiene texto legible (necesita JavaScript). No respondas "
                          "con lo que ya sabías: lee con web_fetch otro de estos resultados.")
    return res


def fetch_failed(error: str, url: str, ctx: Context) -> str:
    others = _others(url, ctx)
    return error + (f". Prueba con otro resultado: {', '.join(others)}" if others else "")


def _risk_web(a, ctx):
    # Es una consulta: no cambia nada en el equipo, así que no pide confirmación ni
    # en modo «preguntar». Lo que se busca sí sale del equipo; quien no lo quiera
    # lo apaga con [web] enabled = false.
    return Risk.SAFE, "consulta internet (lo que se busca o visita sale del equipo)"


def search_documents(a: dict, ctx: Context):
    from . import docsearch
    cfg = getattr(ctx, "docs_cfg", None) or {}
    try:
        docsearch.index(cfg)                       # al día antes de buscar (solo lo cambiado)
        hits = docsearch.search(a["query"], cfg, limit=3)
    except docsearch.DocsError as e:
        raise ToolError(str(e))
    if not hits:
        return {"results": [], "nota": "No hay documentos indexados."}
    res = {"results": [{"file": h["path"], "match": h["score"], "text": h["text"]} for h in hits]}
    # Siempre devuelve algo, aunque nada tenga que ver: el parecido lo delata.
    if hits[0]["score"] < 0.3:
        res["nota"] = ("Ningún documento se parece mucho a la pregunta (match bajo): puede que no "
                       "haya ninguno sobre eso. No inventes; dilo.")
    else:
        res["nota"] = ("Responde con lo que diga el texto y nombra el archivo. Si el dato no está en "
                       "estos fragmentos, dilo en vez de suponerlo.")
    return res


def memoria(a: dict, ctx: Context):
    from . import memory
    action = a.get("action") or "list"
    if action == "add":
        return memory.add(a.get("text", ""))
    if action == "forget":
        return memory.forget(a.get("text", ""))
    return {"memories": memory.load()}


def root_command(a: dict, ctx: Context):
    if not ctx.root_shell:
        raise ToolError("el acceso root general está desactivado en este equipo")
    cmd = a["command"]
    if _interactive(cmd):
        raise ToolError("es un programa interactivo: no se puede ejecutar sin pantalla")
    timeout = max(1, min(int(a.get("timeout") or 300), 1800))
    return _root(ctx, "shell", cmd, timeout=timeout)


def _risk_root_command(a, ctx):
    risk, why = policy.classify_command(a.get("command", ""), cwd="/")
    if risk < Risk.ELEVATED:
        return Risk.ELEVATED, "se ejecuta como root"
    return risk, why


def _risk_command(a, ctx):
    return policy.classify_command(a.get("command", ""), cwd=a.get("cwd") or ctx.cwd)


# ---------------------------------------------------------------- archivos
def _sum_csv(path, column):
    """Suma decimal de la columna completa. Un campo inválido invalida el total."""
    try:
        mode = os.stat(path).st_mode
    except (FileNotFoundError, NotADirectoryError) as e:
        raise ToolError(f"no existe la ruta {path!r}; comprueba el nombre y la carpeta") from e
    except OSError as e:
        raise ToolError(str(e)) from e
    if stat.S_ISDIR(mode):
        raise ToolError(f"{path!r} es un directorio; usa ls para listar su contenido")
    if not stat.S_ISREG(mode):
        raise ToolError(f"{path!r} no es un archivo regular; elige un archivo CSV regular")
    try:
        with open(path, encoding="utf-8-sig", newline="") as source, localcontext() as ctx:
            ctx.traps[Inexact] = True
            first = source.readline()
            candidates = []
            for delimiter in (",", ";", "\t"):
                header = next(csv.reader([first], delimiter=delimiter), [])
                if column in header:
                    candidates.append((delimiter, header))
            if not candidates:
                message = f"no se encontró la columna {column!r} en la cabecera"
                headers = set()
                for delimiter in (",", ";", "\t"):
                    try:
                        parsed = next(csv.reader([first], delimiter=delimiter, strict=True), [])
                    except csv.Error:
                        continue
                    headers.add(tuple(parsed))
                split_headers = {header for header in headers if len(header) > 1}
                headers = split_headers or headers
                header = next(iter(headers)) if len(headers) == 1 else ()
                if header and all(header) and len(set(header)) == len(header):
                    available = ", ".join(repr(name) for name in header[:30])
                    message += f"; columnas disponibles: {available}"
                    if len(header) > 30:
                        message += ", ..."
                    matches = get_close_matches(column, header, n=1)
                    if matches:
                        message += f"; ¿quisiste decir {matches[0]!r}?"
                raise ToolError(message)
            delimiter, header = candidates[0]
            if header.count(column) != 1 or any(h != header for _, h in candidates):
                raise ToolError("cabecera ambigua")
            index = header.index(column)
            reader = csv.reader(source, delimiter=delimiter, strict=True)
            total, count = Decimal(0), 0
            for row in reader:
                if not row:
                    continue
                if len(row) != len(header):
                    raise ToolError(f"fila irregular en línea {reader.line_num + 1}")
                value = row[index].strip()
                if not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", value):
                    raise ToolError(f"importe inválido en línea {reader.line_num + 1} (usa punto decimal)")
                total += Decimal(value)
                count += 1
            return {"column": column, "rows": count, "total": format(total, "f")}
    except (OSError, UnicodeError, csv.Error, ArithmeticError) as e:
        raise ToolError(str(e)) from e


def read_file(a, ctx):
    path = _expand(a["path"], ctx)
    if "sum_column" in a:
        if "max_lines" in a or "start_line" in a:
            raise ToolError("sum_column requiere la columna completa")
        return _sum_csv(path, a["sum_column"])
    if os.path.isdir(path):
        names = sorted(os.listdir(path))
        return {"directory": path, "entries": names[:200], "total": len(names)}
    start = max(1, int(a.get("start_line") or 1))
    count = max(1, min(int(a.get("max_lines") or 200), 1000))
    try:
        with open(path, "rb") as f:
            if b"\0" in f.read(2048):
                return {"error": "archivo binario", "size_bytes": os.path.getsize(path)}
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except OSError as e:
        raise ToolError(str(e))
    note = None
    if len(lines) <= 300 and (start > 1 or count < len(lines)) and sum(map(len, lines)) <= ctx.max_output * 2:
        # Leía en trozos de 10-30 líneas un archivo pequeño y gastaba pasos (evaluación libre).
        start, count, note = 1, len(lines), "el archivo es corto: se muestra entero"
    chunk = lines[start - 1:start - 1 + count]
    res = {"path": path, "total_lines": len(lines), "start_line": start,
           "content": clip("".join(chunk), ctx.max_output * 2)}
    if note:
        res["note"] = note
    return res


def _backup(path: str, ctx: Context) -> str:
    """Guarda una copia del archivo antes de cambiarlo. Devuelve su ruta."""
    bdir = ctx.data_dir / "backups" / time.strftime("%Y%m%d-%H%M%S")
    bdir.mkdir(parents=True, exist_ok=True)
    backup = str(bdir / os.path.basename(path))
    shutil.copy2(path, backup)
    return backup


_BAD_SH_VAR = re.compile(r"""^\s*(?:local\s+|export\s+|readonly\s+|declare\s+(?:-\w+\s+)?)?([A-Za-z_\w]*[^\x00-\x7f][\w]*)=""")


def syntax_problem(path: str, content: str) -> str:
    """Error de sintaxis del contenido según la extensión, o ''. No ejecuta nada."""
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".py":
            compile(content, os.path.basename(path), "exec", dont_inherit=True)
        elif ext == ".json":
            json.loads(content)
        elif ext == ".toml":
            import tomllib
            tomllib.loads(content)
        elif ext in (".sh", ".bash") and shutil.which("bash"):
            r = subprocess.run(["bash", "-n"], input=content, capture_output=True, text=True, timeout=10)
            if r.returncode:
                return (r.stderr.strip().splitlines() or ["error de sintaxis"])[0].replace("bash: ", "")[:200]
            # bash -n no lo detecta: «extensión=pdf» no es una asignación sino una orden
            # que no existe (sh-organiza, 4B). Solo letras ASCII, números y _ en los nombres.
            for n, line in enumerate(content.splitlines(), 1):
                m = _BAD_SH_VAR.match(line)
                if m:
                    return (f"línea {n}: «{m.group(1)}=» no es una variable válida en bash (los "
                            "nombres solo admiten letras sin tilde, números y _); bash lo "
                            "ejecutaría como una orden")
    except SyntaxError as e:
        return f"línea {e.lineno}: {e.msg}" + (f" → {e.text.strip()[:80]}" if e.text else "")
    except ValueError as e:                               # JSON y TOML
        return str(e)[:200]
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return ""


def _with_syntax(res: dict, path: str, content: str) -> dict:
    problem = syntax_problem(path, content)
    if problem:
        res["syntax_error"] = problem
        res["note"] = "el archivo se guardó, pero tiene un error de sintaxis: corrígelo"
    return res


_LINE_NO = re.compile(r"^ *\d+\| ?")


def current_zone(text: str, old: str, span: int = 15, whole: int = 80) -> str:
    """El código como contexto: cuando una edición no encaja, se le enseña cómo está ahora
    el archivo (entero si es corto, si no la zona más parecida a old_text, con números de
    línea) para que copie el texto real en vez de reintentar de memoria. Antes solo se le
    decía «lee el archivo antes» y gastaba un paso en leerlo, o reintentaba igual."""
    import difflib
    lines = text.splitlines()
    want = [l.strip() for l in old.splitlines() if l.strip()]
    if len(lines) <= whole:
        lo, hi = 0, len(lines)
    else:
        score = lambda i: max((difflib.SequenceMatcher(None, lines[i].strip(), w).ratio() for w in want[:3]),
                              default=0)
        best = max(range(len(lines)), key=score)
        lo, hi = max(0, best - span), min(len(lines), best + span + len(want))
    body = "\n".join(f"{i + 1:>4}| {l}" for i, l in zip(range(lo, hi), lines[lo:hi]))
    where = "entero" if (lo, hi) == (0, len(lines)) else f"líneas {lo + 1}-{hi} de {len(lines)}"
    return (f"Así está ahora ({where}); copia de aquí el fragmento exacto, sin los números ni la «|»:"
            f"\n{body}")


def edit_file(a, ctx):
    """Sustituye un fragmento de texto por otro sin reescribir el archivo entero."""
    path = _expand(a["path"], ctx)
    old, new = a["old_text"], a.get("new_text", "")
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        raise ToolError(f"no existe {path}; para crear un archivo usa write_file")
    except (OSError, UnicodeDecodeError) as e:
        raise ToolError(str(e))
    if old == new:
        raise ToolError("old_text y new_text son iguales: no hay nada que cambiar")
    # Copió de current_zone con los números de línea («  12| texto»): se quitan.
    numbered = [l for l in old.splitlines() if l.strip()]
    if numbered and all(_LINE_NO.match(l) for l in numbered):
        old = "\n".join(_LINE_NO.sub("", l, count=1) for l in old.splitlines())
    count = text.count(old)
    if count == 0 and "\\" in old:
        # El modelo a veces escapa de más: \" donde el archivo tiene ", o \\n donde tiene \n.
        # Visto en la ronda 3 y en su repetición: turnos enteros gastados en ediciones
        # fallidas por esto. Si quitando un nivel de barras el fragmento sí está, se usa así
        # en lo viejo y en lo nuevo.
        for undo in (lambda t: t.replace('\\"', '"'),
                     lambda t: t.replace("\\\\", "\\"),
                     lambda t: t.replace("\\\\", "\\").replace('\\"', '"')):
            plain = undo(old)
            if plain != old and text.count(plain):
                old, new = plain, undo(new)
                count = text.count(old)
                break
    if count == 0:
        # Los modelos fallan sobre todo en espacios: reintenta ignorando los
        # espacios al final de cada línea y la sangría común.
        hit = _loose_find(text, old)
        if hit is None:
            raise ToolError("old_text no aparece tal cual en el archivo: el archivo no dice lo que "
                            "recordabas. " + current_zone(text, old))
        start, end, indent = hit
        new_block = "\n".join((indent + l if l.strip() else l) for l in new.splitlines())
        if text[start:end].endswith("\n") and not new_block.endswith("\n") and new_block:
            new_block += "\n"
        result, count = text[:start] + new_block + text[end:], 1
    elif count > 1 and not a.get("replace_all"):
        raise ToolError(f"old_text aparece {count} veces. Incluye más líneas de contexto para "
                        "que sea único, o pasa replace_all=true para cambiarlas todas.")
    else:
        result = text.replace(old, new)
        dup = _duplicated_after(text, old, new)
        if dup and dup[0] >= 8 and dup[1] >= 0.7:
            # P6 de la evaluación: old_text era el principio del dict y new_text el dict
            # entero; quedó duplicado y costó siete pasos deshacerlo.
            raise ToolError(
                f"No se aplicó: {dup[0]} de las líneas que siguen a old_text en el archivo ya están en "
                f"new_text (p. ej. «{dup[2][:70]}»), así que quedarían dos veces. Si quieres sustituir "
                "el bloque entero, pon en old_text el bloque completo, o usa write_file con el archivo entero.")
    try:
        backup = _backup(path, ctx)
        with open(path, "w", encoding="utf-8") as f:
            f.write(result)
    except OSError as e:
        raise ToolError(str(e))
    res = {"ok": True, "path": path, "replacements": count, "backup_of_previous": backup}
    return _with_syntax(res, path, result)


def _duplicated_after(text: str, old: str, new: str):
    """(cuántas, qué fracción, ejemplo) de las líneas que siguen a old_text en el archivo
    reaparecen en new_text y no estaban en old_text: señal de que old_text cubría solo el
    principio del bloque que new_text reescribe entero."""
    sig = lambda block: [l.strip() for l in block.splitlines() if len(l.strip()) > 8]   # noqa: E731
    old_sig = set(sig(old))
    new_sig = set(sig(new)) - old_sig
    if len(new_sig) < 8:
        return None
    pos = text.find(old)
    following = sig(text[pos + len(old):])[:len(new_sig)]
    hits = [l for l in following if l in new_sig]
    return (len(hits), len(hits) / max(1, len(following)), hits[0]) if hits else None


def _loose_find(text: str, old: str):
    """Busca old en text comparando línea a línea sin sangría ni espacios finales.
    Devuelve (inicio, fin, sangría) si hay exactamente una coincidencia."""
    want = [l.strip() for l in old.strip("\n").splitlines()]
    if not want or not any(want):
        return None
    lines = text.splitlines(keepends=True)
    hits = []
    for i in range(len(lines) - len(want) + 1):
        if all(lines[i + j].strip() == want[j] for j in range(len(want))):
            hits.append(i)
    if len(hits) != 1:
        return None
    i = hits[0]
    start = sum(len(l) for l in lines[:i])
    end = start + sum(len(l) for l in lines[i:i + len(want)])
    first = lines[i]
    indent = first[:len(first) - len(first.lstrip())]
    old_first = old.strip("\n").splitlines()[0]
    own = old_first[:len(old_first) - len(old_first.lstrip())]
    return start, end, indent[:max(0, len(indent) - len(own))] if indent.startswith(own) else ""


def _lost_lines(before: str, after: str) -> list:
    """Líneas con contenido del archivo anterior que no están en el nuevo (solo si el
    archivo era de cierto tamaño y se pierde una parte apreciable)."""
    old = [l.strip() for l in before.splitlines() if len(l.strip()) > 3]
    if len(old) < 20:
        return []
    new = {l.strip() for l in after.splitlines()}
    lost = [l for l in old if l not in new]
    return lost if len(lost) >= 5 else []


def write_file(a, ctx):
    path = _expand(a["path"], ctx)
    append = a.get("mode") == "append"
    parent = os.path.dirname(path)
    near = None
    if parent and not os.path.exists(parent):
        import difflib
        top = parent
        while not os.path.exists(os.path.dirname(top)) and os.path.dirname(top) != top:
            top = os.path.dirname(top)
        siblings = [d for d in os.listdir(os.path.dirname(top)) if os.path.isdir(os.path.join(os.path.dirname(top), d))] \
            if os.path.isdir(os.path.dirname(top)) else []
        close = difflib.get_close_matches(os.path.basename(top), siblings, n=1, cutoff=0.8)
        near = (os.path.basename(top), close[0]) if close else None
    if not os.path.exists(path) and hasattr(ctx, "nodiss_files"):
        ctx.nodiss_files.add(os.path.realpath(path))     # lo crea NoDiss: run_code puede cambiarlo
    backup = None
    note = None
    if append and os.path.isfile(path):
        # Error frecuente de los modelos pequeños: leen el archivo y luego mandan
        # el contenido completo con mode=append, duplicándolo. Si lo nuevo empieza
        # por todo lo que ya hay, añadimos solo el resto.
        try:
            with open(path, encoding="utf-8") as f:
                current = f.read()
        except (OSError, UnicodeDecodeError):
            current = ""
        if current.strip() and a["content"].startswith(current.rstrip("\n")):
            rest = a["content"][len(current.rstrip("\n")):]
            if current.endswith("\n") and rest.startswith("\n"):
                rest = rest[1:]
            a = {**a, "content": rest}
            note = ("content repetía el archivo entero; con mode=append solo se añadió "
                    "lo nuevo. La próxima vez manda solo el texto a añadir.")
    anchors = getattr(ctx, "partial_tail", None)
    anchor = anchors.get(path) if anchors else None
    if anchor is not None and os.path.isfile(path):
        # Continuación de una respuesta cortada por longitud. Se pidió empezar
        # repitiendo la última línea guardada (el ancla): así la unión es exacta o
        # no se hace. Continuar «a mitad de línea» dejaba líneas mal pegadas porque
        # el modelo no sabe dónde exactamente se cortó (archivo-largo: «librras»).
        lines = a["content"].split("\n")
        try:
            with open(path, encoding="utf-8") as f:
                head = f.readline().strip()
        except (OSError, UnicodeDecodeError):
            head = ""
        if not append and head and a["content"].lstrip().startswith(head):
            anchors.pop(path, None)                   # reescribe el archivo entero
        else:
            idx = next((i for i, l in enumerate(lines[:40]) if l.strip() == anchor.strip()), None)
            if idx is None:
                raise ToolError(
                    f"No se añadió nada: la continuación debe empezar repitiendo exactamente la "
                    f"última línea guardada, «{anchor.strip()}», y seguir desde ahí. Repite la "
                    "llamada con write_file mode=append empezando por esa línea.")
            anchors.pop(path, None)
            append = True                             # aunque pidiera otro modo
            a = {**a, "mode": "append", "content": "\n".join(lines[idx + 1:])}
    before = None
    if not append and os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as f:
                before = f.read()
        except (OSError, UnicodeDecodeError):
            before = None
    try:
        os.makedirs(os.path.dirname(path) or "/", exist_ok=True)
        if os.path.isfile(path) and not append:
            backup = _backup(path, ctx)
        content = a["content"]
        glue = False
        # Los archivos de texto terminan en salto de línea. Sin él, lo siguiente
        # que se añada (aquí o con echo >>) queda pegado a la última línea.
        if content and not content.endswith("\n"):
            content += "\n"
        if append and not glue and os.path.isfile(path) and os.path.getsize(path):
            with open(path, "rb") as f:
                f.seek(-1, os.SEEK_END)
                if f.read(1) != b"\n":
                    content = "\n" + content
        with open(path, "a" if append else "w", encoding="utf-8") as f:
            f.write(content)
    except OSError as e:
        raise ToolError(str(e))
    res = {"ok": True, "path": path, "bytes": len(content.encode())}
    if backup:
        res["backup_of_previous"] = backup
    if note:
        res["note"] = note
    if near:
        # «r2-tarias/demo.py» creó una carpeta nueva por una errata (evaluación libre).
        res["aviso_carpeta"] = (f"Se creó la carpeta nueva «{near[0]}», muy parecida a «{near[1]}», que ya "
                                "existía. Si era una errata, mueve el archivo a la carpeta correcta.")
    if not append:
        _with_syntax(res, path, content)
        lost = _lost_lines(before, content) if before else []
        gone = _lost_names(before, content) if before else []
        if gone:
            # Ronda 3: las reescrituras enteras perdían lo que ya funcionaba (la victoria de la
            # aventura, la carta…) y el aviso con una línea suelta se ignoró 7 de 7 veces.
            res["aviso_reescritura"] = (
                f"Reescribiste el archivo entero y ya no existen: {', '.join(gone[:8])}. Si las "
                "necesitabas (otras partes las llaman, o la persona las pidió), vuelve a ponerlas con "
                "edit_file; la versión anterior está en backup_of_previous. Si quitarlas era a "
                "propósito, dilo en tu respuesta.")
        elif lost:
            # Reescribir entero deshacía arreglos de pasos anteriores (evaluación libre).
            res["aviso_reescritura"] = (
                f"Reescribiste el archivo entero y desaparecieron {len(lost)} líneas que había, "
                f"p. ej. «{lost[0][:80]}». Si solo querías cambiar una parte, usa edit_file; si "
                "quitarlas era a propósito, ignora este aviso (hay copia en backup_of_previous).")
    return res


_FIND_MAX_SCAN = 50000          # entradas recorridas como máximo
_FIND_MAX_READ = 2_000_000      # bytes leídos por archivo al buscar texto


_DEF_NAME = re.compile(r"^\s*(?:async\s+)?(?:def|class)\s+(\w+)|^\s*(?:function\s+(\w+)|(\w+)\s*\(\)\s*\{)", re.M)


def _lost_names(before: str, after: str) -> list:
    """Funciones o clases (Python, bash, JS) que estaban y la nueva versión ya no tiene."""
    names = lambda t: {next(g for g in m.groups() if g) for m in _DEF_NAME.finditer(t)}
    old, new = names(before), names(after)
    return sorted(n for n in old - new if not n.startswith("_test"))


def find_files(a, ctx):
    """Busca archivos (nunca carpetas) bajo una carpeta, con subcarpetas."""
    import fnmatch
    root = _expand(a["path"], ctx)
    if not os.path.isdir(root):
        raise ToolError(f"no existe la carpeta {root}")
    pattern = (a.get("name") or "").strip()
    if pattern and not any(ch in pattern for ch in "*?["):
        pattern = f"*{pattern}*"                       # «informe» equivale a *informe*
    text = a.get("contains") or ""
    needle = text.casefold()
    limit = max(1, min(int(a.get("limit") or 50), 200))
    found, scanned, truncated = [], 0, False
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not policy.is_secret_path(os.path.join(base, d)))
        for name in sorted(files):
            scanned += 1
            if scanned > _FIND_MAX_SCAN:
                truncated = True
                break
            if pattern and not fnmatch.fnmatch(name.casefold(), pattern.casefold()):
                continue
            full = os.path.join(base, name)
            try:
                st = os.stat(full)
            except OSError:
                continue
            if not os.path.isfile(full) or policy.is_secret_path(full):
                continue
            item = {"path": full, "size_bytes": st.st_size, "_mtime": st.st_mtime}
            if needle:
                try:
                    with open(full, "rb") as f:
                        data = f.read(_FIND_MAX_READ)
                except OSError:
                    continue
                if b"\0" in data[:2048]:
                    continue
                body = data.decode("utf-8", "replace")
                pos = body.casefold().find(needle)
                if pos < 0:
                    continue
                start = body.rfind("\n", 0, pos) + 1
                end = body.find("\n", pos)
                item["line"] = body[start:end if end >= 0 else len(body)].strip()[:200]
            found.append(item)
        if truncated:
            break
    order = a.get("sort") or "name"
    if order == "size":
        found.sort(key=lambda x: -x["size_bytes"])
    elif order == "recent":
        found.sort(key=lambda x: -x["_mtime"])
    else:
        found.sort(key=lambda x: x["path"])
    for item in found:
        item["modified"] = time.strftime("%Y-%m-%d %H:%M", time.localtime(item.pop("_mtime")))
    res = {"total_found": len(found), "files": found[:limit]}
    if len(found) > limit:
        res["note"] = f"se muestran {limit} de {len(found)}; sube limit o afina la búsqueda"
    if truncated:
        res["warning"] = "la carpeta es muy grande: búsqueda incompleta, usa una subcarpeta"
    if not found and getattr(ctx, "web_enabled", True):
        # El 9B buscaba en la carpeta datos públicos («presupuestos de la fundación
        # X») y, al no hallar nada, preguntaba a la persona (medido: 0 de 5).
        res["note"] = ("no hay archivos así. Si la persona no habló de sus archivos y pregunta por "
                       "algo del mundo, búscalo en internet con web_search en vez de preguntarle.")
    return res


def trash(a, ctx):
    """Mueve a la papelera siguiendo la especificación de freedesktop."""
    path = _expand(a["path"], ctx)
    if not os.path.lexists(path):
        raise ToolError(f"no existe {path}")
    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "Trash"
    (base / "files").mkdir(parents=True, exist_ok=True)
    (base / "info").mkdir(parents=True, exist_ok=True)
    name = os.path.basename(path)
    target, n = name, 1
    while (base / "files" / target).exists() or (base / "info" / f"{target}.trashinfo").exists():
        n += 1
        target = f"{name}.{n}"
    info = ("[Trash Info]\nPath=" + urllib.parse.quote(path) +
            "\nDeletionDate=" + time.strftime("%Y-%m-%dT%H:%M:%S") + "\n")
    try:
        (base / "info" / f"{target}.trashinfo").write_text(info)
        shutil.move(path, base / "files" / target)
    except OSError as e:
        (base / "info" / f"{target}.trashinfo").unlink(missing_ok=True)
        raise ToolError(str(e))
    return {"ok": True, "moved_to_trash": path, "note": "se puede restaurar desde la Papelera"}


def _risk_trash(a, ctx):
    p = _expand(a.get("path", ""), ctx)
    d = policy.delete_path_risk(p)
    if d[0] == Risk.BLOCKED:
        return d
    if not (p.startswith(policy.HOME + "/") or p.startswith("/tmp/")):
        return Risk.ELEVATED, "archivo fuera de tu carpeta personal"
    if policy._match(p, policy.SENSITIVE_WRITE):
        return Risk.DANGEROUS, "archivo de inicio de sesión o credenciales"
    return Risk.MODIFY, "mueve a la papelera (reversible)"


# ---------------------------------------------------------------- sistema
def _meminfo() -> dict:
    out = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            k, v = line.split(":", 1)
            out[k] = int(v.split()[0]) // 1024
    except (OSError, ValueError):
        pass
    return out


def system_info(a, ctx):
    info: dict = {}
    try:
        osr = dict(l.strip().split("=", 1) for l in Path("/etc/os-release").read_text().splitlines() if "=" in l)
        info["os"] = osr.get("PRETTY_NAME", "").strip('"')
    except OSError:
        pass
    u = os.uname()
    info["kernel"], info["hostname"] = u.release, u.nodename
    try:
        secs = float(Path("/proc/uptime").read_text().split()[0])
        info["uptime"] = f"{int(secs // 3600)}h {int(secs % 3600 // 60)}m"
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                info["cpu"] = line.split(":", 1)[1].strip()
                break
        info["cpu_threads"] = os.cpu_count()
        info["load_1m"] = round(os.getloadavg()[0], 2)
    except OSError:
        pass
    m = _meminfo()
    if m:
        info["ram_mb"] = {"total": m.get("MemTotal"), "available": m.get("MemAvailable")}
        if m.get("SwapTotal"):
            info["swap_mb"] = {"total": m["SwapTotal"], "free": m.get("SwapFree")}
    disks = {}
    for mount in ("/", "/home", "/boot/efi"):
        try:
            if mount != "/" and os.stat(mount).st_dev == os.stat("/").st_dev:
                continue
            d = shutil.disk_usage(mount)
            disks[mount] = {"total_gb": round(d.total / 1e9, 1),
                            "free_gb": round(d.free / 1e9, 1),
                            "used_pct": round(100 * d.used / d.total)}
        except OSError:
            continue
    info["disks"] = disks
    if shutil.which("nvidia-smi"):
        code, out = _sh(["nvidia-smi", "--query-gpu=name,memory.used,memory.total,"
                         "temperature.gpu,utilization.gpu", "--format=csv,noheader"], 10)
        if code == 0:
            info["gpu"] = out.splitlines()
    for bat in sorted(Path("/sys/class/power_supply").glob("BAT*")):
        try:
            info["battery"] = {"pct": int((bat / "capacity").read_text()),
                               "status": (bat / "status").read_text().strip()}
        except (OSError, ValueError):
            pass
    info["user"], info["home"] = os.environ.get("USER", ""), str(Path.home())
    info["desktop"] = os.environ.get("XDG_CURRENT_DESKTOP", "")
    info["now"] = time.strftime("%Y-%m-%d %H:%M %Z")
    return info


# ---------------------------------------------------------------- aplicaciones
_APP_DIRS = ["/usr/share/applications", "/usr/local/share/applications",
             "~/.local/share/applications", "/var/lib/flatpak/exports/share/applications",
             "~/.local/share/flatpak/exports/share/applications"]


def _apps() -> list:
    apps, seen = [], set()
    for d in _APP_DIRS:
        for f in sorted(Path(os.path.expanduser(d)).glob("*.desktop")):
            if f.name in seen:
                continue
            entry, in_main = {}, False
            try:
                for line in f.read_text(errors="replace").splitlines():
                    if line.startswith("["):
                        in_main = line.strip() == "[Desktop Entry]"
                    elif in_main and "=" in line:
                        k, v = line.split("=", 1)
                        entry.setdefault(k.strip(), v.strip())
            except OSError:
                continue
            if entry.get("Type", "Application") != "Application" or \
                    entry.get("NoDisplay") == "true" or not entry.get("Exec"):
                continue
            seen.add(f.name)
            apps.append({"id": f.name[:-8], "name": entry.get("Name[es]") or entry.get("Name", ""),
                         "alt": " ".join(filter(None, [entry.get("Name"), entry.get("GenericName[es]"),
                                                        entry.get("GenericName"),
                                                        entry.get("Keywords[es]"),
                                                        entry.get("Keywords")])),
                         "exec": entry["Exec"], "terminal": entry.get("Terminal") == "true"})
    return apps


def _find_app(query: str):
    q = query.casefold().strip()
    apps = _apps()
    for test in (lambda x: x["id"].casefold() == q or x["name"].casefold() == q,
                 lambda x: x["id"].casefold().split(".")[-1] == q,
                 lambda x: q in x["name"].casefold(),
                 lambda x: q in x["id"].casefold(),
                 lambda x: q in x["alt"].casefold()):
        hits = [x for x in apps if test(x)]
        if hits:
            return hits[0], apps
    return None, apps


def list_apps(a, ctx):
    q = (a.get("query") or "").casefold()
    apps = [x for x in _apps() if q in (x["name"] + " " + x["id"] + " " + x["alt"]).casefold()]
    return {"count": len(apps), "apps": [{"id": x["id"], "name": x["name"]} for x in apps[:40]]}


def _spawn(argv):
    subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)


def _open_path(target, ctx):
    path = _expand(target, ctx)
    if "\\ " in target and not os.path.exists(path):
        candidate = _expand(target.replace("\\ ", " "), ctx)
        if os.path.exists(candidate):
            return candidate
    return path


def open_target(a, ctx):
    target = a["target"].strip()
    is_url = re.match(r"^[a-z][a-z0-9+.-]*://", target, re.I) or target.startswith("mailto:")
    path = target if is_url else _open_path(target, ctx)
    if is_url or os.path.exists(path):
        if not shutil.which("xdg-open"):
            raise ToolError("no está instalado xdg-open")
        _spawn(["xdg-open", target if is_url else path])
        return {"ok": True, "opened": target if is_url else path}
    app, apps = _find_app(target)
    if not app and target.split()[0] in INTERACTIVE and shutil.which(target.split()[0]):
        term = shutil.which("konsole") or shutil.which("x-terminal-emulator")
        if not term:
            raise ToolError("no encontré una terminal para abrirlo")
        import shlex
        _spawn([term, "-e", *shlex.split(target)])
        return {"ok": True, "launched_in_terminal": target}
    if not app:
        return {"ok": False, "error": f"no encontré una aplicación, archivo ni URL para '{target}'",
                "hint": "usa list_apps para ver los nombres disponibles"}
    if app.get("terminal") and shutil.which("konsole"):
        import shlex
        argv = [t for t in shlex.split(app["exec"]) if not re.match(r"^%[a-zA-Z]$", t)]
        _spawn(["konsole", "-e", *argv])
    elif shutil.which("gtk-launch"):
        _spawn(["gtk-launch", app["id"]])
    else:
        import shlex
        argv = [t for t in shlex.split(app["exec"]) if not re.match(r"^%[a-zA-Z]$", t)]
        _spawn(argv)
    return {"ok": True, "launched": app["name"], "id": app["id"]}


def _risk_open(a, ctx):
    t = a.get("target", "")
    if policy.is_secret_path(t) or policy.is_secret_path(_open_path(t.strip(), ctx)):
        return Risk.DANGEROUS, "abre un archivo con credenciales"
    return Risk.MODIFY, "abre una aplicación, archivo o enlace"


# ---------------------------------------------------------------- paquetes
_PKG = re.compile(r"^[a-z0-9][a-z0-9+.:-]{0,80}$")


def _pkgs(a) -> list:
    names = a.get("names") or []
    if isinstance(names, str):
        names = names.split()
    names = [n.strip().lower() for n in names if n.strip()]
    bad = [n for n in names if not _PKG.match(n)]
    if bad:
        raise ToolError(f"nombre de paquete no válido: {bad[0]}")
    return names


def packages(a, ctx):
    action = a["action"]
    names = _pkgs(a)
    if action == "search":
        if not names:
            raise ToolError("indica qué buscar en 'names'")
        code, out = _sh(["apt-cache", "search", "--names-only", *names], 30)
        lines = out.splitlines()
        return {"results": lines[:30], "total": len(lines)}
    if action == "info":
        if not names:
            raise ToolError("indica el paquete en 'names'")
        code, pol = _sh(["apt-cache", "policy", names[0]], 30)
        code2, show = _sh(["apt-cache", "show", "--no-all-versions", names[0]], 30)
        desc = [l for l in show.splitlines() if l.startswith(("Description", "Version", "Installed-Size"))]
        return {"policy": clip(pol, 600), "details": desc[:4]}
    if action == "list_upgradable":
        code, out = _sh(["apt", "list", "--upgradable"], 60)
        lines = [l for l in out.splitlines() if "/" in l]
        return {"count": len(lines), "packages": [l.split("/")[0] for l in lines[:60]]}
    if action == "refresh":
        return _root(ctx, "apt-update")
    if action == "upgrade_all":
        return _root(ctx, "apt-upgrade")
    if action in ("install", "remove"):
        if not names:
            raise ToolError("indica los paquetes en 'names'")
        return _root(ctx, f"apt-{action}", *names)
    raise ToolError(f"acción desconocida: {action}")


def _risk_packages(a, ctx):
    action = a.get("action")
    if action in ("search", "info", "list_upgradable"):
        return Risk.SAFE, "consulta de paquetes"
    if action == "remove":
        return Risk.DANGEROUS, "desinstala software"
    return Risk.ELEVATED, "instala o actualiza software (root)"


# ---------------------------------------------------------------- servicios
_UNIT = re.compile(r"^[A-Za-z0-9@_.:\\-]{1,120}$")
_CORE_UNITS = ("sddm", "display-manager", "dbus", "systemd-", "polkit", "user@",
               "getty", "nodiss-llm", "networkmanager", "wpa_supplicant", "ssh")


JOURNAL_GROUPS = ("systemd-journal", "adm", "wheel")


def system_journal_readable() -> bool:
    """¿Puede este usuario leer el registro del sistema (no solo el suyo)?"""
    if os.geteuid() == 0:
        return True
    import grp
    mine = set(os.getgroups())
    for name in JOURNAL_GROUPS:
        try:
            if grp.getgrnam(name).gr_gid in mine:
                return True
        except KeyError:
            continue
    return False


JOURNAL_DENIED = ("sin permiso para leer el registro del sistema: solo se ven los mensajes "
                  "de tu propio usuario, así que el que no aparezca nada no significa que no "
                  "haya entradas. Para verlo, la persona debe ejecutar en una terminal "
                  "'sudo usermod -aG systemd-journal {user}' y volver a iniciar sesión.")


def journal_warning() -> str:
    if system_journal_readable():
        return ""
    return JOURNAL_DENIED.format(user=os.environ.get("USER", "$USER"))


def service(a, ctx):
    action, unit = a["action"], a["unit"]
    scope = a.get("scope", "system")
    if not _UNIT.match(unit):
        raise ToolError("nombre de unidad no válido")
    if action == "status":
        argv = ["systemctl"] + (["--user"] if scope == "user" else []) + \
               ["status", "--no-pager", "-n", "15", unit]
        code, out = _sh(argv, 20)
        return {"active": code == 0, **_console_field(ctx, "output", out, 2500)}
    if action == "logs":
        argv = ["journalctl", "-q"] + (["--user"] if scope == "user" else []) + \
               ["-u", unit, "-n", "40", "--no-pager", "-o", "short"]
        code, out = _sh(argv, 20)
        res = _console_field(ctx, "output", out, 4000)
        res["output"] = res["output"] or "(sin entradas)"
        if scope != "user" and journal_warning():
            res["warning"] = journal_warning()
        return res
    if action not in ("start", "stop", "restart", "enable", "disable"):
        raise ToolError(f"acción desconocida: {action}")
    if scope == "user":
        code, out = _sh(["systemctl", "--user", action, unit], 60)
        res = {"ok": code == 0, **_console_field(ctx, "output", out, 1500)}
    else:
        res = _root(ctx, "systemctl", action, unit, timeout=120)
    if res["ok"] and action in ("start", "restart"):
        res.update(_verify_running(unit, scope, ctx=ctx))
    return res


def _verify_running(unit: str, scope: str, wait: float = 3.0, *, ctx: Context) -> dict:
    """systemctl start/restart responde OK al lanzar, no al confirmar que sigue
    vivo. Esperamos un poco y miramos el estado real."""
    base = ["systemctl"] + (["--user"] if scope == "user" else [])
    time.sleep(wait)
    _, state = _sh(base + ["is-active", unit], 10)
    state = state.strip().splitlines()[-1] if state.strip() else "desconocido"
    if state in ("active", "activating", "reloading"):
        return {"state_after": state}
    # Servicios de un solo uso (Type=oneshot) terminan bien y quedan inactive
    _, result = _sh(base + ["show", "-p", "Result", "--value", unit], 10)
    if state == "inactive" and result.strip() == "success":
        return {"state_after": "inactive (terminó correctamente)"}
    _, logs = _sh(["journalctl", "-q"] + (["--user"] if scope == "user" else []) +
                  ["-u", unit, "-n", "8", "--no-pager", "-o", "cat"], 10)
    output = _console_field(ctx, "recent_logs", logs, 800)
    for key in ("archivo_salida", "archivo_salida_error"):
        if key in output:
            output[f"{key}_verificacion"] = output.pop(key)
    return {"ok": False, "state_after": state,
            "error": f"el servicio se lanzó pero quedó en estado '{state}': "
                     "no se arregló. Revisa el registro antes de reintentar.",
            **output}


def _risk_service(a, ctx):
    action, unit = a.get("action"), str(a.get("unit", "")).lower()
    if action in ("status", "logs"):
        return Risk.SAFE, "consulta de servicio"
    if action in ("stop", "disable", "restart") and unit.startswith(_CORE_UNITS):
        return Risk.DANGEROUS, f"{action} sobre un servicio esencial ({unit})"
    if a.get("scope") == "user":
        return Risk.MODIFY, "gestiona un servicio de usuario"
    return Risk.ELEVATED, "gestiona un servicio del sistema (root)"


# ---------------------------------------------------------------- escritorio
def _pct(value) -> int:
    m = re.search(r"-?\d+(?:[.,]\d+)?", str(value))
    if not m:
        raise ToolError("se esperaba un número de 0 a 100")
    num = float(m.group().replace(",", "."))
    # «0.30» es 30 %: wpctl muestra el volumen así y los modelos lo copian
    if 0 < num <= 1 and re.search(r"[.,]", m.group()) and "%" not in str(value):
        num *= 100
    return max(0, min(100, round(num)))


def volume_state(wpctl_output: str) -> dict:
    """Convierte «Volume: 0.30 [MUTED]» en {"volume_percent": 30, "muted": True}."""
    m = re.search(r"(\d+(?:\.\d+)?)", wpctl_output or "")
    if not m:
        return {"volume": wpctl_output}
    return {"volume_percent": round(float(m.group(1)) * 100), "muted": "MUTED" in wpctl_output}


_IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".svg", ".avif", ".jxl")


def wallpaper_path(value, ctx: Context) -> str:
    """Ruta de la imagen, o ToolError con una pista útil para el modelo."""
    path = _expand(value, ctx)
    if os.path.isdir(path):
        try:
            imgs = sorted(n for n in os.listdir(path) if n.lower().endswith(_IMAGE_EXT))
        except OSError:
            imgs = []
        if imgs:
            raise ToolError(f"{path} es una carpeta, no una imagen. Imágenes dentro: "
                            f"{', '.join(imgs[:15])}. Repite con la ruta completa de una.")
        raise ToolError(f"{path} es una carpeta y no contiene imágenes")
    if not os.path.isfile(path):
        raise ToolError(f"no existe {path}")
    return path


def _onoff(value) -> bool:
    v = str(value).strip().lower()
    if v in ("on", "true", "1", "si", "sí", "yes", "encendido", "activar", "activado"):
        return True
    if v in ("off", "false", "0", "no", "apagado", "desactivar", "desactivado"):
        return False
    raise ToolError("se esperaba on u off")


def desktop_setting(a, ctx):
    name, value = a["setting"], a.get("value")
    get = value in (None, "", "get")
    sink = "@DEFAULT_AUDIO_SINK@"
    if name == "volume":
        if not get:
            code, out = _sh(["wpctl", "set-volume", "-l", "1.0", sink, f"{_pct(value)}%"])
            if code:
                raise ToolError(out)
        code, out = _sh(["wpctl", "get-volume", sink])
        return volume_state(out)
    if name == "mute":
        arg = "toggle" if get else ("1" if _onoff(value) else "0")
        code, out = _sh(["wpctl", "set-mute", sink, arg])
        return {"ok": code == 0, **volume_state(_sh(["wpctl", "get-volume", sink])[1])}
    if name == "brightness":
        if get:
            code, out = _sh(["brightnessctl", "-m"])
            return {"brightness": out}
        code, out = _sh(["brightnessctl", "set", f"{_pct(value)}%"])
        return {"ok": code == 0, "output": out[-200:]}
    if name == "dark_mode":
        if get:
            code, out = _sh(["kreadconfig6", "--file", "kdeglobals", "--group", "General",
                             "--key", "ColorScheme"])
            return {"color_scheme": out}
        scheme = "BreezeDark" if _onoff(value) else "BreezeLight"
        code, out = _sh(["plasma-apply-colorscheme", scheme])
        return {"ok": code == 0, "color_scheme": scheme, "output": out[-200:]}
    if name == "wifi":
        if get:
            return {"wifi": _sh(["nmcli", "radio", "wifi"])[1]}
        code, out = _sh(["nmcli", "radio", "wifi", "on" if _onoff(value) else "off"])
        return {"ok": code == 0, "output": out}
    if name == "bluetooth":
        if get:
            code, out = _sh(["bluetoothctl", "show"])
            return {"powered": "Powered: yes" in out}
        code, out = _sh(["bluetoothctl", "power", "on" if _onoff(value) else "off"])
        return {"ok": code == 0, "output": out[-200:]}
    if name == "wallpaper":
        if get:
            raise ToolError("indica la ruta de la imagen en 'value'")
        path = wallpaper_path(value, ctx)
        code, out = _sh(["plasma-apply-wallpaperimage", path])
        return {"ok": code == 0, "output": out[-200:]}
    raise ToolError(f"ajuste desconocido: {name}")


def _risk_setting(a, ctx):
    if a.get("value") in (None, "", "get") and a.get("setting") != "mute":
        return Risk.SAFE, "consulta un ajuste"
    return Risk.MODIFY, "cambia un ajuste del escritorio"


def notify(a, ctx):
    code, out = _sh(["notify-send", "-a", "NoDiss", "-i", "nodiss", a["title"], a.get("message", "")])
    return {"ok": code == 0} if code == 0 else {"ok": False, "error": out}


_POWER = {"lock": ["loginctl", "lock-session"], "suspend": ["systemctl", "suspend"],
          "logout": ["qdbus6", "org.kde.Shutdown", "/Shutdown", "logout"],
          "reboot": ["systemctl", "reboot"], "shutdown": ["systemctl", "poweroff"]}


def power(a, ctx):
    action = a["action"]
    if action not in _POWER:
        raise ToolError(f"acción desconocida: {action}")
    code, out = _sh(_POWER[action], 20)
    return {"ok": code == 0, "output": out}


def _risk_power(a, ctx):
    action = a.get("action")
    if action == "lock":
        return Risk.MODIFY, "bloquea la pantalla"
    if action == "suspend":
        return Risk.ELEVATED, "suspende el equipo"
    return Risk.DANGEROUS, "cierra la sesión o apaga: se pierde lo no guardado"


# ---------------------------------------------------------------- registro
def _obj(props: dict, required: list) -> dict:
    return {"type": "object", "properties": props, "required": required}


S = lambda d: {"type": "string", "description": d}          # noqa: E731
E = lambda vals, d="": {"type": "string", "enum": vals, "description": d}  # noqa: E731

TOOLS: list[Tool] = [
    Tool("threed_generate", "Genera GLB con textura desde imagen o descripción.",
         _obj({"image_path": {"type": "string"}, "prompt": {"type": "string"},
               "output_dir": S("Solo si se pide."),
               "texture_resolution": {"type": "integer", "enum": threed.RESOLUTIONS}}, []),
         threed_text.run, threed_text.tool_risk, threed_text.describe),
    Tool("run_command",
         "Bash como usuario para tareas sin herramienta propia. Devuelve la salida. "
         "Evita sudo e interacción. Para programas y pruebas usa run_code.",
         _obj({"command": S("Comando bash"), "cwd": S("Directorio de trabajo"),
               "timeout": {"type": "integer", "description": "Segundos máximos"}},
              ["command"]),
         run_command, _risk_command, lambda a: a.get("command", "")),
    Tool("run_code",
         "Ejecuta programas y pruebas en el proyecto aislado, sin red ni acceso al resto del equipo. "
         "Prueba así el código que escribas o arregles. Agrupa los casos en una llamada (script u órdenes con ;).",
         _obj({"command": S("Bash relativo al proyecto"),
               "cwd": S("Carpeta del proyecto"),
               "timeout": {"type": "integer", "description": "Segundos máximos (por defecto 30)"},
               "stdin": S("Teclado, una orden por línea")},
              ["command", "cwd"]),
         run_code, _risk_run_code, lambda a: f"ejecutar aislado en {a.get('cwd', '')}: {a.get('command', '')}"),
    Tool("root_command",
         "Ejecuta un comando bash como root (administrador). Solo para cambios de "
         "sistema que no cubren packages ni service: editar /etc, drivers, usuarios, "
         "red. No escribas sudo.",
         _obj({"command": S("Comando bash"),
               "timeout": {"type": "integer", "description": "Segundos máximos"}},
              ["command"]),
         root_command, _risk_root_command, lambda a: "root: " + a.get("command", "")),
    Tool("read_file", "Lee texto o lista una carpeta.",
         _obj({"path": S("Ruta"), "sum_column": S("Columna CSV a sumar (decimal con punto)."),
               "start_line": {"type": "integer"},
               "max_lines": {"type": "integer"}}, ["path"]),
         read_file, lambda a, c: policy.read_path_risk(_expand(a.get("path", ""), c)),
         lambda a: f"leer {a.get('path', '')}"),
    Tool("write_file",
         "Crea o reemplaza texto con copia previa. "
         "mode=append añade al final solo el texto nuevo.",
         _obj({"path": S("Ruta"), "content": S("Contenido completo"),
               "mode": E(["overwrite", "append"])}, ["path", "content"]),
         write_file, lambda a, c: policy.write_path_risk(_expand(a.get("path", ""), c)),
         lambda a: f"escribir {a.get('path', '')} ({len(a.get('content', ''))} caracteres)"),
    Tool("edit_file",
         "Cambia una parte de un archivo de texto: sustituye old_text por new_text y deja "
         "el resto intacto. Úsalo para modificar archivos que ya existen (código, "
         "configuración); write_file es para crear o reescribir entero.",
         _obj({"path": S("Ruta"),
               "old_text": S("Fragmento exacto que hay ahora en el archivo"),
               "new_text": S("Texto que lo sustituye (vacío para borrarlo)"),
               "replace_all": {"type": "boolean",
                               "description": "Cambiar todas las apariciones (por defecto solo debe haber una)"}},
              ["path", "old_text"]),
         edit_file, lambda a, c: policy.write_path_risk(_expand(a.get("path", ""), c)),
         lambda a: f"editar {a.get('path', '')}"),
    Tool("find_files",
         "Busca archivos (no carpetas) dentro de una carpeta y sus subcarpetas, por nombre, "
         "por texto que contengan o por tamaño. Devuelve ruta y tamaño de cada uno.",
         _obj({"path": S("Carpeta donde buscar"),
               "name": S("Patrón del nombre, p. ej. *.pdf (opcional)"),
               "contains": S("Texto que debe contener el archivo (opcional)"),
               "sort": E(["name", "size", "recent"],
                         "Orden: size = los más grandes primero, recent = los más nuevos primero"),
               "limit": {"type": "integer", "description": "Máximo de resultados (por defecto 50)"}},
              ["path"]),
         find_files, lambda a, c: policy.read_path_risk(_expand(a.get("path", ""), c)),
         lambda a: "buscar archivos en " + a.get("path", "") +
                   (f" con nombre {a['name']}" if a.get("name") else "") +
                   (f" que contengan «{a['contains']}»" if a.get("contains") else "")),
    Tool("web_search",
         "Busca en internet y devuelve título, dirección y resumen de cada resultado. "
         "kind=news para noticias y actualidad; kind=web para todo lo demás.",
         _obj({"query": S("Qué buscar, en pocas palabras"),
               "kind": E(["web", "news"], "web (por defecto) o news para noticias recientes"),
               "max_results": {"type": "integer", "description": "Cuántos resultados (por defecto 6)"}},
              ["query"]),
         web_search, _risk_web, lambda a: f"buscar en internet: {a.get('query', '')}"),
    Tool("web_fetch",
         "Lee una página de internet y devuelve su texto (sin menús ni anuncios). Úsalo "
         "después de web_search para leer un resultado antes de responder.",
         _obj({"url": S("Dirección http(s) de la página"),
               "start": {"type": "integer", "description": "Para seguir leyendo: el next_start anterior"}},
              ["url"]),
         web_fetch, _risk_web, lambda a: f"leer {a.get('url', '')}"),
    Tool("trash", "Mueve un archivo o carpeta a la Papelera (reversible). "
         "Úsalo siempre en vez de rm.",
         _obj({"path": S("Ruta")}, ["path"]),
         trash, _risk_trash, lambda a: f"enviar a la papelera {a.get('path', '')}"),
    Tool("system_info", "Resumen del equipo: sistema, CPU, RAM, discos, GPU, batería, fecha.",
         _obj({}, []), system_info, lambda a, c: (Risk.SAFE, "consulta"),
         lambda a: "consultar el estado del equipo"),
    Tool("open", "Abre una aplicación por su nombre, un archivo o una URL.",
         _obj({"target": S("Nombre de la app, ruta o URL")}, ["target"]),
         open_target, _risk_open, lambda a: f"abrir {a.get('target', '')}"),
    Tool("list_apps", "Lista los programas instalados del menú de aplicaciones (filtra con "
         "query). No lista archivos ni carpetas: para eso usa read_file o find_files.",
         _obj({"query": S("Texto a buscar (opcional)")}, []),
         list_apps, lambda a, c: (Risk.SAFE, "consulta"),
         lambda a: f"buscar aplicaciones {a.get('query', '')}".strip()),
    Tool("packages",
         "Gestiona software con apt. search/info/list_upgradable consultan; "
         "refresh actualiza los índices; install/remove/upgrade_all cambian el sistema.",
         _obj({"action": E(["search", "info", "list_upgradable", "refresh", "install",
                            "remove", "upgrade_all"]),
               "names": {"type": "array", "items": {"type": "string"},
                         "description": "Paquetes o términos de búsqueda"}}, ["action"]),
         packages, _risk_packages,
         lambda a: f"paquetes: {a.get('action', '')} {' '.join(a.get('names') or [])}".strip()),
    Tool("service", "Consulta o controla un servicio de systemd.",
         _obj({"action": E(["status", "logs", "start", "stop", "restart", "enable", "disable"]),
               "unit": S("Nombre de la unidad, p. ej. bluetooth.service"),
               "scope": E(["system", "user"], "Por defecto system")}, ["action", "unit"]),
         service, _risk_service,
         lambda a: f"servicio {a.get('unit', '')}: {a.get('action', '')}"),
    Tool("desktop_setting",
         "Lee o cambia un ajuste del escritorio. Sin value devuelve el estado actual. "
         "volume y brightness: 0-100. dark_mode, wifi, bluetooth, mute: on/off. "
         "wallpaper: ruta de una imagen.",
         _obj({"setting": E(["volume", "mute", "brightness", "dark_mode", "wifi",
                             "bluetooth", "wallpaper"]),
               "value": S("Nuevo valor (opcional)")}, ["setting"]),
         desktop_setting, _risk_setting,
         lambda a: f"ajuste {a.get('setting', '')}" +
                   (f" → {a['value']}" if a.get("value") not in (None, "", "get") else "")),
    Tool("search_documents",
         "Busca por significado en los documentos de la persona (contratos, facturas, apuntes, "
         "PDF…) y devuelve los fragmentos que mejor responden. Úsalo cuando pregunte por algo "
         "que está en sus papeles.",
         _obj({"query": S("La pregunta, con sus palabras")}, ["query"]),
         search_documents, lambda a, c: (Risk.SAFE, "busca en tus documentos (no sale del equipo)"),
         lambda a: f"buscar en tus documentos: {a.get('query', '')}"),
    Tool("memoria",
         "Memoria entre conversaciones: add guarda lo que la persona pide recordar; forget lo "
         "olvida. Las memorias útiles ya llegan en cada mensaje. Si algo merece recordarse, "
         "propónselo a la persona y explica para qué le serviría.",
         _obj({"action": E(["add", "forget", "list"]),
               "text": S("Qué recordar u olvidar, en una frase completa")},
              ["action"]),
         memoria, lambda a, c: (Risk.SAFE if a.get("action") == "list" else Risk.MODIFY,
                                "memoria de NoDiss"),
         lambda a: {"add": "recordar: ", "forget": "olvidar: "}.get(a.get("action"), "ver la memoria") +
                   str(a.get("text", ""))[:60]),
    Tool("notify", "Muestra una notificación de escritorio. Solo si la persona pide una notificación "
         "o un aviso, o trabajas sin nadie delante. Para contestar, saludar o decir algo, "
         "responde con texto, sin herramientas.",
         _obj({"title": S("Título"), "message": S("Texto")}, ["title"]),
         notify, lambda a, c: (Risk.SAFE, "notificación"),
         lambda a: f"notificar: {a.get('title', '')}"),
    Tool("power", "Bloquea la pantalla, suspende, cierra sesión, reinicia o apaga.",
         _obj({"action": E(["lock", "suspend", "logout", "reboot", "shutdown"])}, ["action"]),
         power, _risk_power, lambda a: f"energía: {a.get('action', '')}"),
]

REGISTRY = {t.name: t for t in TOOLS}

_TYPES = {"string": str, "integer": int, "boolean": bool, "array": list, "object": dict,
          "number": (int, float)}


def validate(tool: Tool, args: dict) -> str:
    """Valida y normaliza argumentos. Devuelve '' o un mensaje para el modelo."""
    props = tool.parameters["properties"]
    for req in tool.parameters.get("required", []):
        if req not in args or args[req] in (None, ""):
            return f"falta el argumento obligatorio '{req}'"
    for key in list(args):
        if key not in props:
            args.pop(key)                      # los modelos pequeños inventan campos
            continue
        spec, val = props[key], args[key]
        if val is None:
            args.pop(key)
            continue
        want = spec.get("type")
        if want == "integer" and isinstance(val, str) and val.strip().lstrip("-").isdigit():
            args[key] = val = int(val)
        if want == "string" and isinstance(val, (int, float)) and not isinstance(val, bool):
            args[key] = val = str(val)
        if want == "array" and isinstance(val, str):
            args[key] = val = [val]
        if want in _TYPES and not isinstance(val, _TYPES[want]) or \
                (want == "integer" and isinstance(val, bool)):
            return f"el argumento '{key}' debe ser de tipo {want}"
        if "enum" in spec and val not in spec["enum"]:
            return f"'{key}' debe ser uno de: {', '.join(spec['enum'])}"
    return ""


def to_text(result, limit: int) -> str:
    if isinstance(result, str):
        return clip(result, limit)
    return clip(json.dumps(result, ensure_ascii=False, default=str), limit * 2)
