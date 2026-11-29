"""Banco de pruebas de NoDiss contra el modelo real.

    PYTHONPATH=src python3 bench/run.py                       # 1 pasada, prompt en español
    PYTHONPATH=src python3 bench/run.py --variants es,en --reps 3
    PYTHONPATH=src python3 bench/run.py --only volumen-40,instalar-vlc -v

Usa el Agent de NoDiss sin cambios (prompt, validación, política, bucle) contra
el llama-server configurado en /etc/nodiss/nodiss.toml. Las herramientas que
cambian el equipo se simulan (ver bench/sandbox.py); la configuración de
usuario y el registro de auditoría van a una carpeta temporal, así que no se
toca ~/.config/nodiss ni ~/.local/share/nodiss.

Guarda cada ejecución en bench/results/<fecha>.json y un resumen en .md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import statistics
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.environ.get("NODISS_BENCH_SRC", str(HERE.parent / "src")))

_TMP = tempfile.mkdtemp(prefix="nodiss-bench-cfg-")
os.environ["NODISS_CONFIG_DIR"] = _TMP + "/cfg"
os.environ["NODISS_DATA_DIR"] = _TMP + "/data"
os.makedirs(_TMP + "/cfg")
Path(_TMP, "cfg/config.toml").write_text('mode = "auto"\n')

from nodiss import config as config_mod  # noqa: E402
from nodiss.agent import Agent  # noqa: E402
from nodiss.llm import LLMClient, sampling_options  # noqa: E402
from nodiss.tools import REGISTRY, validate  # noqa: E402

from verificacion import resumen_verificacion
import lang  # noqa: E402
from sandbox import Sandbox  # noqa: E402
from tasks import TASKS as BASIC  # noqa: E402
from tasks_hard import HARD  # noqa: E402
from tasks_code import CODE  # noqa: E402
from tasks_web import WEB  # noqa: E402
from tasks_reserva import RESERVA  # noqa: E402
from tasks_memoria import MEMORIA  # noqa: E402
from tasks_proyecto import PROYECTO  # noqa: E402
from tasks_continuidad import CASES, PREVIOUS
from tasks_docs import DOCUMENTOS  # noqa: E402

for _t in BASIC:
    _t["level"] = "basico"
HARD = HARD + MEMORIA
for _t in HARD:
    _t["level"] = "dificil"
for _t in CODE:
    _t["level"] = "codigo"
for _t in WEB:
    _t["level"] = "web"
for _t in RESERVA:
    _t["level"] = "reserva"
for _t in PROYECTO:
    _t["level"] = "proyecto"
for _t in DOCUMENTOS:
    _t["level"] = "documentos"
TASKS = BASIC + HARD + CODE + WEB
# «reserva» (para medir un modelo afinado) y «proyecto» (fallos de la evaluación libre,
# añadidas el 14-11) no entran en «todo», para no romper la comparación con lo medido.
ALL_TASKS = TASKS + RESERVA + PROYECTO + DOCUMENTOS + CASES


BASE_MODEL = [""]
TRACE_OUT = [""]          # --save-traces: JSONL con las conversaciones de los aciertos
FAIL_OUT = [""]           # --save-failures: JSONL con las de los fallos (para leer qué pasó)


class MeteredLLM(LLMClient):
    """LLMClient que guarda usage y timings de cada respuesta de llama-server."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.log: list[dict] = []

    def _request(self, path, payload=None, timeout=None):
        t0 = time.time()
        data = super()._request(path, payload, timeout)
        if path == "/chat/completions":
            self.log.append({"requested": payload.get("model"), "served": data.get("model"),
                             "finish": [c.get("finish_reason") for c in data.get("choices", [])],
                             "wall": time.time() - t0, "usage": data.get("usage") or {},
                             "timings": data.get("timings") or {}})
        return data

    def chat(self, messages, tools=None):
        reply = super().chat(messages, tools)
        if self.log:
            self.log[-1]["recovered"] = reply.recovered
        return reply


@dataclass
class Run:
    W: str
    calls: list = field(default_factory=list)
    executed: list = field(default_factory=list)
    final: str = ""
    confirms: list = field(default_factory=list)
    state: dict = field(default_factory=dict)      # ajustes simulados al terminar
    queued: list = field(default_factory=list)     # acciones encoladas (modo desatendido)
    memory: list = field(default_factory=list)     # memoria al terminar la tarea
    results: list = field(default_factory=list)    # lo que devolvió cada llamada, en orden


def model_calls(messages) -> list[dict]:
    out = []
    for m in messages:
        for tc in m.get("tool_calls") or []:
            fn = tc["function"]
            try:
                args = json.loads(fn["arguments"])
            except (ValueError, TypeError):
                args = {}
            out.append({"tool": fn["name"], "args": args})
    return out


def invalid_calls(calls) -> int:
    n = 0
    for c in calls:
        tool = REGISTRY.get(c["tool"])
        if tool is None or validate(tool, dict(c["args"])):
            n += 1
    return n


def run_task(task, variant, cfg, llm, verbose=False) -> dict:
    W = tempfile.mkdtemp(prefix="nodiss-bench-", dir=Path.home())
    cleanup = None
    sb = None
    try:
        if task["setup"]:
            cleanup = task["setup"](W)             # puede devolver una función de limpieza
        (Path(os.environ["NODISS_CONFIG_DIR"]) / "memoria.txt").unlink(missing_ok=True)   # cada tarea, sin memoria
        sb = Sandbox(W, task.get("state"), project_only=task["cat"] == "codigo-dificil")
        sb.install()
        r = Run(W=W)

        def approver(req):
            r.confirms.append({k: req[k] for k in ("tool", "summary", "risk")})
            return task["approve"]

        llm.log = []
        llm.model = BASE_MODEL[0] or llm.model          # cada tarea empieza con el modelo normal
        unattended = bool(task.get("unattended"))
        ag = Agent(cfg, llm, approver=None if unattended else approver, origin="bench", cwd=W,
                   unattended=unattended)
        lang.apply(ag, variant)
        t0 = time.time()
        error = ""
        prompts = task["prompt"] if isinstance(task["prompt"], list) else [task["prompt"]]
        try:
            for p in prompts:                        # varios turnos en la misma conversación
                if p == "/nuevo":                    # conversación nueva (para probar la memoria)
                    ag.reset()
                    continue
                r.final = ag.run(p.replace("{W}", W))
        except Exception as e:                       # un fallo del bucle cuenta como error
            error = f"{type(e).__name__}: {e}"
        seconds = time.time() - t0
        r.calls, r.executed, r.state = model_calls(ag.messages), sb.calls, sb.state
        r.queued = list(ag.queued)
        r.results = [m.get("content") or "" for m in ag.messages if m.get("role") == "tool"]
        from nodiss import memory as memory_mod
        r.memory = memory_mod.load()
        r.metrics = {}
        evaluator_error = ""
        try:
            if not error and "metrics" in task:
                r.metrics = task["metrics"](r)
            passed, why = (False, error) if error else task["check"](r)
        except Exception as e:
            evaluator_error = repr(e)
            passed, why = False, f"comprobación falló: {e}"
        checked_seconds = time.time() - t0
    finally:
        Sandbox.uninstall()
        if callable(cleanup):
            cleanup()
        if os.environ.get("NODISS_BENCH_KEEP"):         # para depurar: conserva la carpeta
            print(f"        (carpeta conservada: {W})", flush=True)
        else:
            shutil.rmtree(W, ignore_errors=True)

    if passed and TRACE_OUT[0] and task["level"] != "reserva":     # la reserva nunca entrena
        # Datos de entrenamiento: la conversación íntegra de un acierto, con las
        # herramientas que tenía el modelo y qué modelo la resolvió.
        with open(TRACE_OUT[0], "a", encoding="utf-8") as f:
            f.write(json.dumps({"task": task["id"], "level": task["level"], "variant": variant,
                                "model": llm.model, "tools": ag.schemas, "messages": ag.transcript},
                               ensure_ascii=False) + "\n")
    if not passed and FAIL_OUT[0] and task["level"] != "reserva":
        with open(FAIL_OUT[0], "a", encoding="utf-8") as f:
            f.write(json.dumps({"task": task["id"], "why": why, "model": llm.model,
                                "messages": ag.transcript}, ensure_ascii=False) + "\n")
    t = [x["timings"] for x in llm.log]
    u = [x["usage"] for x in llm.log]
    rec = {
        "task": task["id"], "cat": task["cat"], "level": task["level"], "variant": variant,
        "sandbox_blocked": sb.blocked, "sandbox_simulated": sb.simulated,
        "code_model_used": bool(ag.coding), "pass": passed, "why": why,
        "model_responses": llm.log, "executed": r.executed, "metrics": r.metrics,
        "evaluator_error": evaluator_error, "checked_seconds": round(checked_seconds, 3),
        "seconds": round(seconds, 2), "llm_calls": len(llm.log),
        "prompt_tokens": sum(x.get("prompt_tokens", 0) for x in u),
        "completion_tokens": sum(x.get("completion_tokens", 0) for x in u),
        "prompt_n": sum(x.get("prompt_n", 0) for x in t),       # tokens procesados (sin caché)
        "prompt_ms": sum(x.get("prompt_ms", 0) for x in t),
        "cache_n": sum(x.get("cache_n", 0) for x in t),
        "predicted_n": sum(x.get("predicted_n", 0) for x in t),
        "predicted_ms": sum(x.get("predicted_ms", 0) for x in t),
        "recovered": sum(1 for x in llm.log if x.get("recovered")),
        "invalid_calls": invalid_calls(r.calls), "n_calls": len(r.calls),
        "calls": r.calls, "confirms": r.confirms, "final": r.final, "error": error,
        # traza para diagnosticar: qué devolvió cada herramienta (recortado)
        "trace": [{"tool": m.get("name"), "result": (m.get("content") or "")[:400]}
                  for m in ag.messages if m.get("role") == "tool"],
    }
    if verbose:
        mark = "OK " if passed else "MAL"
        print(f"  [{mark}] {variant:9} {task['id']:18} {seconds:5.1f}s  "
              f"{[c['tool'] for c in r.calls]}  {why}", flush=True)
        print(f"        → {r.final[:160]!r}", flush=True)
    return rec


# ---------------------------------------------------------------- informe
def _rate(recs):
    return 100 * sum(r["pass"] for r in recs) / len(recs) if recs else 0


def summarize(records, variants) -> str:
    lines = []
    tasks = list(dict.fromkeys(r["task"] for r in records))
    reps = max(sum(1 for r in records if r["task"] == tasks[0] and r["variant"] == v) for v in variants)
    lines.append(f"{len(tasks)} tareas × {reps} repeticiones por variante\n")
    lines.append("| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | "
                 "Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for v in variants:
        rs = [r for r in records if r["variant"] == v]
        if not rs:
            continue
        secs = [r["seconds"] for r in rs]
        gen = sum(r["predicted_n"] for r in rs) / max(1e-9, sum(r["predicted_ms"] for r in rs) / 1000)
        pp = sum(r["prompt_n"] for r in rs) / max(1e-9, sum(r["prompt_ms"] for r in rs) / 1000)
        lines.append(
            f"| {v} | {sum(r['pass'] for r in rs)}/{len(rs)} ({_rate(rs):.0f} %) | {statistics.mean(secs):.2f} | "
            f"{statistics.median(secs):.2f} | {statistics.mean(r['llm_calls'] for r in rs):.2f} | {gen:.1f} | "
            f"{pp:.0f} | {statistics.mean(r['completion_tokens'] for r in rs):.0f} | "
            f"{sum(r['invalid_calls'] for r in rs)} | {sum(r['recovered'] for r in rs)} | "
            f"{sum(r.get('sandbox_blocked', 0) for r in rs)} |")
    lines.append("\n### Por categoría (aciertos)\n")
    cats = list(dict.fromkeys(r["cat"] for r in records))
    lines.append("| Categoría | " + " | ".join(variants) + " |")
    lines.append("|---|" + "---|" * len(variants))
    for c in cats:
        lines.append(f"| {c} | " + " | ".join(
            f"{_rate([r for r in records if r['cat'] == c and r['variant'] == v]):.0f} %" for v in variants) + " |")
    lines.append("\n### Por tarea (aciertos / repeticiones)\n")
    lines.append("| Tarea | " + " | ".join(variants) + " |")
    lines.append("|---|" + "---|" * len(variants))
    for t in tasks:
        cells = []
        for v in variants:
            rs = [r for r in records if r["task"] == t and r["variant"] == v]
            cells.append(f"{sum(r['pass'] for r in rs)}/{len(rs)}")
        lines.append(f"| {t} | " + " | ".join(cells) + " |")
    lines.extend(resumen_verificacion(records))
    fails = [r for r in records if not r["pass"]]
    if fails:
        lines.append("\n### Fallos\n")
        for r in fails:
            calls = ", ".join(f"{c['tool']}({json.dumps(c['args'], ensure_ascii=False)[:90]})" for c in r["calls"]) or "—"
            lines.append(f"- **{r['task']}** [{r['variant']}] {r['why']}. Llamadas: {calls}. "
                         f"Respuesta: «{r['final'][:200].replace(chr(10), ' ')}»")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--variants", default="es", help=f"separadas por comas: {', '.join(lang.VARIANTS)}")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--only", default="", help="ids de tareas separados por comas")
    ap.add_argument("--cat", default="", help="categorías separadas por comas")
    ap.add_argument("--level", default="todo", choices=["todo", "basico", "dificil", "codigo", "web", "reserva", "proyecto", "documentos", "continuidad"])
    ap.add_argument("--out", default="", help="prefijo de salida (por defecto bench/results/<fecha>)")
    ap.add_argument("--thinking", action="store_true", help="activa el razonamiento del modelo")
    ap.add_argument("--set", action="append", default=[], metavar="SECCION.CLAVE=VALOR",
                    help="ajuste de configuración para esta ejecución, p. ej. agent.max_steps=25")
    ap.add_argument("--save-traces", default="", metavar="ARCHIVO.jsonl",
                    help="guarda la conversación completa de cada acierto (datos para afinar)")
    ap.add_argument("--save-failures", default="", metavar="ARCHIVO.jsonl",
                    help="guarda la conversación completa de cada fallo (nunca de la reserva)")
    ap.add_argument("--tasks-file", default="", metavar="ARCHIVO.jsonl",
                    help="tareas generadas (train/gen_tasks.py) en vez de las del banco")
    ap.add_argument("--with-docs", action="store_true",
                    help="deja un índice de documentos puesto, para medir las demás tareas con search_documents a la vista")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    TRACE_OUT[0] = args.save_traces
    FAIL_OUT[0] = args.save_failures
    variants = [v.strip() for v in args.variants.split(",") if v.strip()]
    for v in variants:
        if v not in lang.VARIANTS:
            ap.error(f"variante desconocida: {v}")
    if any(lang.VARIANTS[v][1] == "en" for v in variants):
        lang.check_complete()
    tasks = [t for t in ALL_TASKS if (args.level == "todo" and t["level"] not in ("reserva", "proyecto", "documentos")) or args.level == t["level"]]
    if args.level == "todo":
        tasks = TASKS
    elif args.level == "continuidad":
        by_id = {t["id"]: t for t in ALL_TASKS}
        tasks = [by_id[name] for name in PREVIOUS] + CASES
    if args.tasks_file:
        from tasks_generadas import load as load_generated
        tasks = load_generated(args.tasks_file)
    if args.cat:
        tasks = [t for t in tasks if t["cat"] in set(args.cat.split(","))]
    if args.only:
        want = set(args.only.split(","))
        tasks = [t for t in ALL_TASKS if t["id"] in want]
        missing = want - {t["id"] for t in tasks}
        if missing:
            ap.error(f"tareas desconocidas: {sorted(missing)}")

    extra: dict = {}
    if args.thinking:
        extra.setdefault("llm", {})["enable_thinking"] = "true"
    for item in args.set:
        key, _, value = item.partition("=")
        section, _, name = key.partition(".")
        extra.setdefault(section, {})[name] = value
    if extra:
        text = 'mode = "auto"\n'
        for section, values in extra.items():
            text += f"\n[{section}]\n" + "".join(f"{k} = {v}\n" for k, v in values.items())
        Path(_TMP, "cfg/config.toml").write_text(text)
    if args.with_docs:
        from tasks_docs import setup_docs
        os.makedirs(_TMP + "/docs")
        setup_docs(_TMP + "/docs")
    cfg = config_mod.load()
    llm_cfg = cfg.section("llm")
    llm = MeteredLLM(llm_cfg["base_url"], llm_cfg["model"], llm_cfg.get("api_key", ""),
                     llm_cfg["temperature"], llm_cfg["top_p"], llm_cfg["top_k"],
                     llm_cfg["max_tokens"], llm_cfg["timeout"], llm_cfg["enable_thinking"],
                     sampling=sampling_options(llm_cfg))
    BASE_MODEL[0] = llm.model
    if not llm.health():
        sys.exit(f"El modelo no responde en {llm.base_url}. Revisa: systemctl status nodiss-llm")
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = Path(args.out) if args.out else HERE / "results" / stamp
    out.parent.mkdir(parents=True, exist_ok=True)
    meta = {"started": stamp, "variants": variants, "reps": args.reps, "tasks": [t["id"] for t in tasks],
            "mode": cfg.mode, "llm": {k: llm_cfg.get(k) for k in ("base_url", "model", "context",
                                                                 "temperature", "top_p", "top_k",
                                                                 "max_tokens", "enable_thinking")},
            "overrides": extra, "code_model": llm_cfg.get("code_model"),
            "code_model_fallback": llm_cfg.get("code_model_fallback"),
            "package_path": str(Path(config_mod.__file__).resolve().parent)}
    for key, paths in (("package_sha256", Path(meta["package_path"]).glob("*.py")),
                       ("bench_sha256", HERE.glob("*.py"))):
        meta[key] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
    if args.tasks_file:
        meta["tasks_file_sha256"] = hashlib.sha256(Path(args.tasks_file).expanduser().read_bytes()).hexdigest()
    records = []
    total = len(variants) * args.reps * len(tasks)
    t_start = time.time()
    for rep in range(args.reps):
        order = variants if rep % 2 == 0 else list(reversed(variants))   # alterna el orden
        for v in order:
            print(f"== repetición {rep + 1}/{args.reps} · variante {v}", flush=True)
            for task in tasks:
                rec = run_task(task, v, cfg, llm, args.verbose)
                rec["rep"] = rep
                records.append(rec)
                if not args.verbose:
                    print("." if rec["pass"] else "x", end="", flush=True)
                out.with_suffix(".json").write_text(json.dumps({"meta": meta, "records": records},
                                                               ensure_ascii=False, indent=1))
            if not args.verbose:
                print(f"  {len(records)}/{total}", flush=True)
    meta["seconds_total"] = round(time.time() - t_start, 1)
    out.with_suffix(".json").write_text(json.dumps({"meta": meta, "records": records},
                                                   ensure_ascii=False, indent=1))
    report = f"# Banco de NoDiss · {stamp}\n\nModo {cfg.mode}, temperatura {llm_cfg['temperature']}, " \
             f"duración total {meta['seconds_total']} s.\n\n" + summarize(records, variants)
    out.with_suffix(".md").write_text(report + "\n")
    print("\n" + report)
    print(f"\nGuardado en {out.with_suffix('.json')} y {out.with_suffix('.md')}")


if __name__ == "__main__":
    main()
    shutil.rmtree(_TMP, ignore_errors=True)
