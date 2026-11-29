"""nodiss — línea de comandos.

  nodiss "sube el volumen al 40 %"     una petición
  nodiss --session NOMBRE [--mode auto] "…"   continúa una conversación guardada
                                       (traza completa en ~/.local/share/nodiss/sessions/)
  nodiss chat                          conversación en la terminal
  nodiss bar                           barra gráfica (Meta+Espacio)
  nodiss memoria [borrar N]           lo que pediste recordar (o borrar la N)
  nodiss documentos [indexa | "pregunta"]   busca en tus documentos por significado
                                       (sin argumentos: estado del índice)
  nodiss habla "texto"                lo lee en voz alta (Piper)
  nodiss dicta [--pide]               graba del micrófono hasta Intro y escribe lo dicho
                                       (con --pide, además se lo pide a NoDiss)
  nodiss status | mode | pending | approve | reject | log | classify
  nodiss autopilot run|on|off|status
  sudo nodiss setup                    detecta el hardware y descarga el modelo
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

from . import config as config_mod
from . import hardware
from .agent import Agent
from .audit import Audit, Pending
from .llm import LLMClient, LLMError, ToolCall
from .policy import MODES, classify_command

SUBCOMMANDS = {"memoria", "documentos", "dicta", "habla", "bar", "status", "mode", "pending", "approve", "reject", "log",
               "classify", "autopilot", "setup", "help", "-h", "--help"}
C = {"dim": "\033[2m", "red": "\033[31m", "yel": "\033[33m", "grn": "\033[32m",
     "bold": "\033[1m", "off": "\033[0m"}
if not sys.stdout.isatty():
    C = {k: "" for k in C}


def _printer(event: dict) -> None:
    t = event["type"]
    if t == "tool_start":
        print(f"{C['dim']}  → {event['summary']}{C['off']}", flush=True)
    elif t == "tool_end" and not event["ok"]:
        print(f"{C['yel']}    falló: {event['result'][:160]}{C['off']}", flush=True)
    elif t == "denied":
        label = {"queue": "en cola", "deny": "bloqueado", "deny_user": "no aprobado"}
        print(f"{C['red']}  ✗ {label.get(event['decision'], 'denegado')}: "
              f"{event['summary']} — {event['reason']}{C['off']}", flush=True)


def _tty_approver(req: dict) -> bool | None:
    if not sys.stdin.isatty():
        return None          # nadie delante para decidir (no es un «no» de la persona)
    print(f"\n{C['bold']}NoDiss quiere: {req['summary']}{C['off']}")
    print(f"  riesgo {req['risk']} — {req['reason']}")
    try:
        return input("  ¿Permitir? [s/N] ").strip().lower() in ("s", "si", "sí", "y", "yes")
    except (EOFError, KeyboardInterrupt):
        print()
        return False


def _make_agent(cfg, cloud=False) -> Agent:
    return Agent(cfg, LLMClient.from_config(cfg, cloud=cloud), approver=_tty_approver,
                 on_event=_printer, cwd=os.getcwd())


def _session_path(name: str):
    safe = "".join(c for c in name if c.isalnum() or c in "-_") or "sesion"
    return config_mod.data_dir() / "sessions" / f"{safe}.json"


def cmd_ask(text: str, cloud: bool, session: str = "", mode: str = "") -> int:
    cfg = config_mod.load()
    path = _session_path(session) if session else None
    saved = {}
    if path and path.exists():
        # Misma conversación entre llamadas: lo usa quien guía a NoDiss desde fuera
        # (un evaluador) y quiere leer después cada paso con su resultado completo.
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            saved = {}
    mode = mode or saved.get("mode", "")       # la sesión recuerda su modo
    if mode:
        cfg.raw["mode"] = mode                 # nunca por encima del techo del sistema
    try:
        agent = _make_agent(cfg, cloud)
    except LLMError as e:
        print(f"nodiss: {e}", file=sys.stderr)
        return 1
    if saved.get("messages"):
        agent.messages = agent.messages[:1] + saved["messages"][1:]
        agent._internal = {id(agent.messages[i]) for i in saved.get("internal", [])
                           if 0 < i < len(agent.messages)}
        agent.transcript = saved.get("transcript") or list(agent.messages)
        # Archivos que creó NoDiss en turnos anteriores: no son datos de la persona (ronda 3,
        # ahorcado: su propio puntuaciones.json se protegía como si fuera de la persona).
        agent.ctx.nodiss_files.update(f for f in saved.get("nodiss_files", []) if isinstance(f, str))
    code = 0
    try:
        print(agent.run(text))
    except KeyboardInterrupt:
        print("\nCancelado.")
        code = 130
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        # «messages» es lo que ve el modelo (puede estar recortado); «transcript» es la
        # traza íntegra, para leer después qué devolvió cada herramienta.
        internal = [i for i, m in enumerate(agent.messages) if id(m) in agent._internal]
        path.write_text(json.dumps({"mode": cfg.mode, "cwd": os.getcwd(), "messages": agent.messages,
                                    "nodiss_files": sorted(agent.ctx.nodiss_files),
                                    "internal": internal, "transcript": agent.transcript},
                                   ensure_ascii=False, indent=1), encoding="utf-8")
    return code


def cmd_chat(cloud: bool) -> int:
    cfg = config_mod.load()
    agent = _make_agent(cfg, cloud)
    print(f"NoDiss · modo {cfg.mode} · /nuevo reinicia · /salir termina")
    while True:
        try:
            text = input(f"{C['bold']}› {C['off']}").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not text:
            continue
        if text in ("/salir", "/exit", "/q"):
            return 0
        if text in ("/nuevo", "/new"):
            agent.reset()
            continue
        try:
            print(agent.run(text))
        except KeyboardInterrupt:
            agent.cancel()
            print("\nCancelado.")


def cmd_documentos(rest) -> int:
    import time
    from . import docsearch
    dcfg = config_mod.load().section("docs")
    if not dcfg.get("enabled", True):
        print("La búsqueda en documentos está apagada ([docs] enabled = false).", file=sys.stderr)
        return 1
    try:
        if not rest:
            st = docsearch.status()
            dirs = ", ".join(str(f) for f in docsearch.folders(dcfg)) or "ninguna (revisa [docs] folders)"
            when = time.strftime("%d/%m/%Y %H:%M", time.localtime(st["actualizado"])) if st["actualizado"] else "nunca"
            print(f"Carpetas: {dirs}\nÍndice: {st['documentos']} documentos, {st['trozos']} trozos; actualizado: {when}")
            missing = docsearch.find(dcfg)["missing"]
            if missing:
                print("Falta " + " y ".join(missing) + ".")
            return 0
        if rest == ["indexa"]:
            def progress(n, total, path):
                print(f"\r{n}/{total} {str(path)[-60:]:<60}", end="", file=sys.stderr, flush=True)
            st = docsearch.index(dcfg, progress if sys.stderr.isatty() else None)
            if sys.stderr.isatty():
                print(file=sys.stderr)
            print(f"{st['documentos']} documentos en el índice: {st['nuevos']} nuevos o cambiados, "
                  f"{st['quitados']} quitados" + (f", {st['vacios']} sin texto legible" if st["vacios"] else "") + ".")
            return 0
        hits = docsearch.search(" ".join(rest), dcfg)
    except docsearch.DocsError as e:
        print(str(e), file=sys.stderr)
        return 1
    if not hits:
        print("El índice está vacío: ejecuta «nodiss documentos indexa».", file=sys.stderr)
        return 1
    for h in hits:
        print(f"{C['grn']}{h['path']}{C['off']}  {C['dim']}({h['score']:.2f}){C['off']}")
        print("  " + " ".join(h["text"].split())[:220])
    return 0


def cmd_habla(rest) -> int:
    from . import voice
    text = " ".join(rest) or sys.stdin.read()
    try:
        voice.Speaker(config_mod.load().section("voice")).say(text, wait=True)
    except voice.VoiceError as e:
        print(f"{e} Se instala con: sudo nodiss-voz-setup", file=sys.stderr)
        return 1
    return 0


def cmd_dicta(rest, cloud=False) -> int:
    from . import voice
    vcfg = config_mod.load().section("voice")
    if not vcfg.get("enabled", True):
        print("El dictado está apagado ([voice] enabled = false).", file=sys.stderr)
        return 1
    missing = voice.find(vcfg)["missing"]
    if missing:
        print("Para dictar falta " + " y ".join(missing) + ". Se instala con: sudo nodiss-voz-setup",
              file=sys.stderr)
        return 1
    print("Preparando el micrófono…", file=sys.stderr)
    try:
        text = voice.dictate_once(vcfg)
    except voice.VoiceError as e:
        print(str(e), file=sys.stderr)
        return 1
    if not text:
        print("No se entendió nada.", file=sys.stderr)
        return 1
    print(text)
    if "--pide" in rest:
        return cmd_ask(text, cloud, "", "")
    return 0


def cmd_memoria(rest) -> int:
    from . import memory
    items = memory.load()
    if rest[:1] == ["borrar"] and len(rest) == 2 and rest[1].isdigit():
        n = int(rest[1])
        if not 1 <= n <= len(items):
            print(f"No hay memoria número {n}.", file=sys.stderr)
            return 1
        gone = items.pop(n - 1)
        memory._save(items)
        print(f"Olvidado: {gone}")
        return 0
    if not items:
        print(f"No hay nada guardado ({memory.path()}).")
    for n, i in enumerate(items, 1):
        print(f"{n:3}. {i}")
    return 0


def cmd_status() -> int:
    cfg = config_mod.load()
    llm = LLMClient.from_config(cfg)
    ok = llm.health()
    hw = hardware.detect()
    choice = hardware.choose(hw)
    print(f"Modelo local : {'listo' if ok else 'NO disponible'} ({llm.base_url})")
    print(f"Modo         : {cfg.mode} (máximo permitido por el sistema: {cfg.max_mode})")
    print(f"Externo      : {'activado' if cfg.section('cloud').get('enabled') else 'desactivado'}")
    gp = ", ".join(f"{g['name']} {g['vram_mb']} MB" for g in hw["gpus"]) or "ninguna detectada"
    print(f"Hardware     : {hw['ram_mb']} MB RAM · GPU: {gp}")
    code = f" · programa {hardware.PROFILES[choice['code']]['label']}" if choice.get("code") else ""
    print(f"Perfil ideal : {hardware.PROFILES[choice['profile']]['label']}{code} · contexto {choice['ctx']}")
    n = len(Pending(config_mod.data_dir()).list())
    if n:
        print(f"Pendientes   : {n} (nodiss pending)")
    return 0 if ok else 1


def cmd_mode(args) -> int:
    cfg = config_mod.load()
    if not args:
        print(cfg.mode)
        return 0
    if args[0] not in MODES:
        print(f"Modos: {', '.join(MODES)}", file=sys.stderr)
        return 2
    config_mod.set_user_mode(args[0])
    eff = config_mod.load().mode
    print(f"Modo: {eff}")
    if eff != args[0]:
        print(f"El sistema limita el modo a '{cfg.max_mode}'. Para subirlo:\n"
              f"  sudo /usr/lib/nodiss/nodiss-root enable-autopilot {os.environ.get('USER', 'TU_USUARIO')}")
    return 0


def cmd_pending() -> int:
    items = Pending(config_mod.data_dir()).list()
    if not items:
        print("No hay acciones pendientes.")
        return 0
    for it in items:
        print(f"{C['bold']}{it['id']}{C['off']}  {it['ts']}  [{it['risk']}] {it['tool']} "
              f"{json.dumps(it['args'], ensure_ascii=False)}\n        {it['reason']}")
    print("\nAprobar: nodiss approve ID    Descartar: nodiss reject ID")
    return 0


def cmd_resolve(pid: str, approve: bool) -> int:
    if not sys.stdin.isatty():
        # Aprobar es cosa de una persona en una terminal, no de un programa.
        print("Esto solo se puede hacer desde una terminal interactiva.", file=sys.stderr)
        return 1
    cfg = config_mod.load()
    pend = Pending(config_mod.data_dir())
    item = pend.pop(pid)
    if not item:
        print("No existe ese pendiente.", file=sys.stderr)
        return 1
    if not approve:
        Audit(config_mod.data_dir()).log(origin="human", tool=item["tool"], args=item["args"],
                                         decision="rejected")
        print("Descartado.")
        return 0
    agent = Agent(cfg, LLMClient.from_config(cfg), on_event=_printer, origin="approved")
    print(agent.execute(ToolCall("manual", item["tool"], item["args"]), human_approved=True))
    return 0


def cmd_log(args) -> int:
    n = int(args[0]) if args and args[0].isdigit() else 20
    for e in Audit(config_mod.data_dir()).tail(n):
        mark = {"allow": "✓", "queue": "…", "rejected": "✗"}.get(e.get("decision"), "✗")
        print(f"{e.get('ts', '')[:19]} {mark} [{e.get('risk', '-'):9}] {e.get('tool')} "
              f"{json.dumps(e.get('args', {}), ensure_ascii=False)[:110]}")
    return 0


def cmd_autopilot(args) -> int:
    sub = args[0] if args else "status"
    if sub == "run":
        from . import autopilot
        try:
            res = autopilot.run(on_event=_printer)
        except LLMError as e:
            print(f"nodiss: {e}", file=sys.stderr)
            return 1
        print(res["summary"])
        return 0
    if sub in ("on", "off"):
        verb = ["enable", "--now"] if sub == "on" else ["disable", "--now"]
        r = subprocess.run(["systemctl", "--user", *verb, "nodiss-autopilot.timer"])
        return r.returncode
    subprocess.run(["systemctl", "--user", "list-timers", "nodiss-autopilot.timer", "--no-pager"])
    last = config_mod.data_dir() / "autopilot-last.json"
    if last.exists():
        d = json.loads(last.read_text())
        print(f"\nÚltima revisión ({d['when']}): {d['summary']}")
    return 0


def cmd_setup(argv) -> int:
    ap = argparse.ArgumentParser(prog="nodiss setup")
    ap.add_argument("--profile", choices=list(hardware.PROFILES))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-download", action="store_true")
    ap.add_argument("--models-dir", default="/var/lib/nodiss/models")
    a = ap.parse_args(argv)
    hw = hardware.detect()
    choice = hardware.choose(hw)
    if a.profile:                                  # un solo modelo, el elegido
        choice = {**choice, "profile": a.profile, "code": "", "fallback": "", "preset": {}}
    print(f"RAM: {hw['ram_mb']} MB")
    for g in hw["gpus"]:
        print(f"GPU: {g['name']} ({g['vram_mb']} MB)")
    roles = [("Maneja el equipo", choice["profile"]), ("Programa", choice.get("code")),
             ("Respaldo para programar", choice.get("fallback"))]
    roles = [(r, p) for r, p in roles if p]
    for role, prof in roles:
        print(f"{role}: {hardware.PROFILES[prof]['label']} · {hardware.PROFILES[prof]['size_gb']} GB")
    print(f"Contexto {choice['ctx']} · capas en GPU {choice['ngl']}"
          + (f" · {choice['preset']}" if choice.get("preset") else ""))
    for note in choice["notes"]:
        print(f"  nota: {note}")
    env, ini = hardware.llm_env(choice, a.models_dir), hardware.models_ini(choice)
    toml_path = "/etc/nodiss/nodiss.toml"
    toml = hardware.set_llm_models(open(toml_path).read() if os.path.exists(toml_path) else "", choice)
    if a.dry_run:
        for _, prof in roles:
            print(f"[simulación] descargaría {hardware.model_url(prof)}")
        print(f"[simulación] /etc/nodiss/llm.env:\n{env}\n[simulación] /etc/nodiss/models.ini:\n{ini}")
        return 0
    if os.geteuid() != 0:
        print("Ejecuta: sudo nodiss setup", file=sys.stderr)
        return 1
    os.makedirs(a.models_dir, exist_ok=True)
    for _, prof in roles:
        dest = os.path.join(a.models_dir, hardware.PROFILES[prof]["file"])
        if a.no_download or os.path.exists(dest):
            continue
        url = hardware.model_url(prof)
        print(f"Descargando {url}\n(se puede interrumpir y reanudar)")
        if subprocess.run(["curl", "-L", "--fail", "-C", "-", "--retry", "5", "-o", dest + ".part", url]).returncode:
            print("La descarga falló. Revisa la conexión o el nombre del archivo en "
                  "nodiss/hardware.py y vuelve a intentarlo.", file=sys.stderr)
            return 1
        os.replace(dest + ".part", dest)
    os.makedirs("/etc/nodiss", exist_ok=True)
    for path, text in (("/etc/nodiss/llm.env", env), ("/etc/nodiss/models.ini", ini), (toml_path, toml)):
        with open(path, "w") as f:
            f.write(text)
    subprocess.run(["chown", "-R", "nodiss-llm:nodiss-llm", a.models_dir], check=False)
    subprocess.run(["systemctl", "enable", "--now", "nodiss-llm.service"], check=False)
    subprocess.run(["systemctl", "restart", "nodiss-llm.service"], check=False)
    print("Listo. Comprueba con: nodiss status")
    return 0


def main(argv=None) -> int:
    try:
        return _main(argv)
    except KeyboardInterrupt:
        print("\nCancelado.", file=sys.stderr)
        return 130


def _main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cloud = "--cloud" in argv
    argv = [a for a in argv if a != "--cloud"]
    opts = {}
    for flag in ("--session", "--mode"):
        if flag in argv:
            i = argv.index(flag)
            if i + 1 >= len(argv):
                print(f"Uso: nodiss {flag} VALOR \"petición\"", file=sys.stderr)
                return 2
            opts[flag] = argv[i + 1]
            del argv[i:i + 2]
    if opts.get("--mode") and opts["--mode"] not in MODES:
        print(f"Modo desconocido: {opts['--mode']} (elige entre {', '.join(MODES)})", file=sys.stderr)
        return 2
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd not in SUBCOMMANDS:
        return cmd_ask(" ".join(argv), cloud, opts.get("--session", ""), opts.get("--mode", ""))
    if cmd == "chat":
        return cmd_chat(cloud)
    if cmd == "bar":
        from .ui import main as ui_main
        return ui_main(rest)
    if cmd == "status":
        return cmd_status()
    if cmd == "memoria":
        return cmd_memoria(rest)
    if cmd == "documentos":
        return cmd_documentos(rest)
    if cmd == "habla":
        return cmd_habla(rest)
    if cmd == "dicta":
        return cmd_dicta(rest, cloud)
    if cmd == "mode":
        return cmd_mode(rest)
    if cmd == "pending":
        return cmd_pending()
    if cmd in ("approve", "reject"):
        if not rest:
            print(f"Uso: nodiss {cmd} ID", file=sys.stderr)
            return 2
        return cmd_resolve(rest[0], cmd == "approve")
    if cmd == "log":
        return cmd_log(rest)
    if cmd == "classify":
        risk, why = classify_command(" ".join(rest), cwd=os.getcwd())
        print(f"{risk.label}: {why}")
        return 0
    if cmd == "autopilot":
        return cmd_autopilot(rest)
    if cmd == "setup":
        return cmd_setup(rest)
    return 2


if __name__ == "__main__":
    sys.exit(main())
