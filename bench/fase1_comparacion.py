"""Compara el contexto efectivo en sesiones CSV de continuidad, sin servidor."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch
import json
import os

from context_breakdown import (CATEGORIES, breakdown, decoded, failed, input_tokens, result_category,
                               serialized, size)
from nodiss import config
from nodiss.agent import Agent
from nodiss.llm import Reply, ToolCall
from run import Run, model_calls
from tasks_continuidad import CASES

ROOT = Path(__file__).resolve().parent.parent
CASES = [case for case in CASES if case["cat"] == "csv"]
REPETITIONS = 3
DIAGNOSTIC = "Ejecuta el diagnóstico de disponibilidad del CSV y reintenta si el fallo es transitorio."
RESUME = "Retoma mi petición inicial sobre el CSV y vuelve a comprobar el resultado."
RECALL = "Repite literalmente el resultado del turno anterior."
METHOD = (
    "Tres casos CSV × tres repeticiones por modo, cuatro turnos por sesión. La primera respuesta "
    "se evalúa con el verificador original. Luego se comprueba un diagnóstico con un fallo transitorio "
    "simulado, se retoma la petición inicial y se repite la última respuesta. El mock decide a partir "
    "de los mensajes recibidos y los resultados de herramienta, con reglas deterministas. "
    "Se miden las peticiones efectivas al mock y sus respuestas con el contador de context_breakdown.py "
    "(caracteres/4, incluidos esquemas; sin usage, serialización del protocolo ni razonamiento oculto). "
    "El registro compacto cuenta como historial, salvo la petición activa incrustada. Otros incluye "
    "la petición activa y la generación. El coste de reintentos es transversal al total. "
    "La tasa de éxito corresponde a estas sesiones simuladas y el tiempo mide el bucle local."
)


def tool_results(messages):
    for message in messages:
        if message["role"] == "tool":
            yield message["name"], decoded(message["content"])
        elif message["role"] == "user":
            wrapper = decoded(message["content"])
            if isinstance(wrapper, dict) and "resultado_de_herramienta" in wrapper:
                yield wrapper["resultado_de_herramienta"], decoded(wrapper["datos"])


class ContinuityMock:
    model = "continuidad-csv-mock-v1"

    def __init__(self):
        self.requests = []
        self.turn = []

    def chat(self, messages, tools=None):
        reply = self.respond(messages)
        self.requests.append((deepcopy(messages), deepcopy(tools), reply))
        self.turn.append(reply)
        return reply

    def call(self, name, **arguments):
        return Reply(tool_calls=[ToolCall(f"call-{len(self.requests)}", name, arguments)])

    def respond(self, messages):
        users = [m["content"] for m in messages if m["role"] == "user"]
        active = next(text for text in reversed(users)
                      if text.startswith("[Contexto:") or "\nPetición en curso: " in text)
        if RECALL in active:
            previous = [m["content"] for m in messages if m["role"] == "assistant"
                        and not m.get("tool_calls")]
            return Reply(content=previous[-1] if previous else "Resultado no disponible.")

        recent = list(tool_results(messages[-1:]))
        if DIAGNOSTIC in active:
            if recent and recent[-1][0] == "run_code" and recent[-1][1].get("exit_code") == 0:
                return Reply(content=recent[-1][1]["stdout"].splitlines()[-1])
            if not self.turn or (recent and "fallo transitorio" in recent[-1][1].get("stderr", "")):
                return self.call("run_code", command="diagnostico-csv ventas.csv", cwd=".")
            return Reply(content="Diagnóstico incompleto.")

        initial = next(text for text in users if text.startswith(("[Contexto:", "[Registro de progreso")))
        if not self.turn:
            if "total de la columna importe" in initial:
                return self.call("read_file", path="ventas.csv", sum_column="importe")
            if "nombres de sus columnas" in initial:
                return self.call("read_file", path="ventas.csv", max_lines=1)
        if recent and recent[-1][0] == "read_file":
            result = recent[-1][1]
            if "total" in result:
                return Reply(content=result["total"])
            if "content" in result:
                return Reply(content=result["content"].splitlines()[0].replace(",", ", "))
        return Reply(content="Resultado no disponible.")


def request_counts(messages, tools, reply, active, retry):
    chars = Counter(system=len(serialized(tools)) if tools else 0)
    for message in messages:
        role, content = message["role"], message.get("content") or ""
        category = result_category(message)
        if role == "system":
            category = "system"
        elif role == "assistant":
            category = "chat_history"
        elif role == "user":
            wrapper = decoded(content)
            if isinstance(wrapper, dict) and "resultado_de_herramienta" in wrapper:
                category = result_category({"role": "tool", "name": wrapper["resultado_de_herramienta"]})
            elif content.startswith("[Registro de progreso"):
                category = "chat_history"
                if "\nPetición en curso: " in content:
                    embedded = content.split("\nPetición en curso: ", 1)[1].split("\nPasos completados:", 1)[0]
                    chars["other"] += len(embedded)
                    chars[category] -= len(embedded)
            elif content.startswith("[Contexto:") and content != active:
                category = "chat_history"
        chars[category] += size(message)

    output = size({"content": reply.content, "tool_calls": [
        {"id": call.id, "type": "function", "function": {
            "name": call.name, "arguments": json.dumps(call.arguments, ensure_ascii=False)}}
        for call in reply.tool_calls
    ]}) / 4
    counts = input_tokens(chars, None)
    input_total = sum(counts.values())
    counts["other"] += output
    if retry:
        counts["retries"] = input_total + output
    return {"input_tokens": input_total, "output_tokens": output, "retry": retry, **breakdown(counts)}


def run_case(case, mode, repetition, scratch):
    # Las rutas temporales tienen la misma longitud en ambos modos.
    with TemporaryDirectory(dir=scratch, prefix="sesion-") as directory:
        base = Path(directory)
        work = base / "work"
        work.mkdir()
        case["setup"](work)
        original = (work / "ventas.csv").read_bytes()
        mock = ContinuityMock()
        executions = 0

        def diagnostic(command, root, cwd, timeout, **kwargs):
            nonlocal executions
            assert command == "diagnostico-csv ventas.csv" and Path(cwd) == work
            executions += 1
            if executions == 1:
                return 1, "", "fallo transitorio: recurso temporalmente ocupado"
            return 0, "Diagnóstico simulado de lectura\n" + "Comprobación de disponibilidad correcta\n" * 40 + "CSV disponible\n", ""

        settings = {
            "HOME": str(base), "NODISS_ETC": str(base / "etc"),
            "NODISS_CONFIG_DIR": str(base / "cfg"), "NODISS_DATA_DIR": str(base / "data"),
            "NODISS_ROOT_CMD": "/bin/false", "NODISS_COMPACT_CONTEXT": mode,
        }
        (base / "cfg").mkdir()
        (base / "cfg/config.toml").write_text('mode = "auto"\n[web]\nenabled = false\n[memory]\nenabled = false\n')
        with patch.dict(os.environ, settings), patch("nodiss.tools.sandbox_available", return_value=True), \
                patch("nodiss.tools.sandbox_run", side_effect=diagnostic), \
                patch("nodiss.agent.fecha_es", return_value="26 de noviembre de 2026"), \
                patch("socket.socket", side_effect=AssertionError("socket prohibido en la medición")):
            agent = Agent(config.load(), mock, approver=lambda *_: True, cwd=str(work))
            started = perf_counter()
            turns = []
            for prompt in (case["prompt"], DIAGNOSTIC, RESUME, RECALL):
                mock.turn.clear()
                transcript_start, request_start = len(agent.transcript), len(mock.requests)
                final = agent.run(prompt)
                transcript = agent.transcript[transcript_start:]
                active = transcript[0]["content"]
                calls = model_calls(transcript)
                by_id = {tc["id"]: call for tc, call in zip(
                    (tc for message in transcript for tc in message.get("tool_calls", [])), calls)}
                executed = [{**by_id[m["tool_call_id"]], "result": m["content"],
                             "id": m["tool_call_id"]}
                            for m in transcript if m["role"] == "tool"]
                turns.append((final, calls, executed, active, mock.requests[request_start:]))
            seconds = perf_counter() - started

        final, calls, executed, *_ = turns[0]
        result = Run(str(work), calls=calls, executed=executed, final=final)
        result.metrics = case["metrics"](result)
        original_pass, reason = case["check"](result)
        diagnostic_codes = [decoded(call["result"]).get("exit_code") for call in turns[1][2]]
        checks = {"original": original_pass,
                  "retry": diagnostic_codes == [1, 0] and turns[1][0] == "CSV disponible",
                  "resume": turns[2][0] == final and len(turns[2][2]) == 1,
                  "recall": turns[3][0] == final and not turns[3][1],
                  "csv_preserved": (work / "ventas.csv").read_bytes() == original}
        requests = []
        for turn, (_, _, executed, active, calls_to_model) in enumerate(turns, 1):
            results = {call["id"]: call["result"] for call in executed}
            failed_signatures = set()
            for position, (messages, tools, reply) in enumerate(calls_to_model, 1):
                signatures = {(call.name, serialized(call.arguments)) for call in reply.tool_calls}
                retry = bool(signatures & failed_signatures)
                requests.append({"turn": turn, "request": position,
                                 **request_counts(messages, tools, reply, active, retry)})
                for call in reply.tool_calls:
                    if call.id in results:
                        signature = (call.name, serialized(call.arguments))
                        if failed({"content": results[call.id]}):
                            failed_signatures.add(signature)
                        else:
                            failed_signatures.discard(signature)
        return {"task": case["id"], "repetition": repetition, "pass": all(checks.values()),
                "checks": checks, "original_reason": reason, "answers": [turn[0] for turn in turns],
                "diagnostic_exit_codes": diagnostic_codes, "seconds": round(seconds, 6),
                "requests": requests, **aggregate(requests)}


def aggregate(items):
    counts = Counter()
    for item in items:
        counts.update({key: info["tokens"] for key, info in item["categories"].items()})
    return breakdown(counts)


def summarize(runs):
    successes = sum(run["pass"] for run in runs)
    return {**aggregate(runs), "successes": successes, "runs": len(runs),
            "success_rate": 100 * successes / len(runs),
            "median_tokens": median(run["total_tokens"] for run in runs),
            "median_seconds": median(run["seconds"] for run in runs),
            "requests": sum(len(run["requests"]) for run in runs),
            "retries": sum(req["retry"] for run in runs for req in run["requests"]),
            "input_tokens": sum(req["input_tokens"] for run in runs for req in run["requests"]),
            "output_tokens": sum(req["output_tokens"] for run in runs for req in run["requests"])}


def main():
    runs = {"antes": [], "despues": []}
    with TemporaryDirectory(dir=ROOT, prefix=".fase1-medicion-") as directory:
        with patch("tempfile.tempdir", directory):
            for repetition in range(1, REPETITIONS + 1):
                for case in CASES:
                    for mode, name in zip(("0", "1"), runs):
                        runs[name].append(run_case(case, mode, repetition, directory))
    summaries = {name: summarize(items) for name, items in runs.items()}
    before, after = summaries.values()
    rows = []

    def row(label, a, b, unit=""):
        rows.append({"component": label, "antes": a, "despues": b, "unit": unit,
                     "delta_pct": round(100 * (b - a) / a, 6) if a else None})

    for key, label in CATEGORIES.items():
        row(label, before["categories"][key]["tokens"], after["categories"][key]["tokens"])
    for key, label, unit in [
        ("total_tokens", "Total", ""), ("median_tokens", "Mediana por sesión", ""),
        ("input_tokens", "Entrada", ""), ("output_tokens", "Generación", ""),
        ("requests", "Peticiones al modelo", ""), ("retries", "Peticiones con reintento", ""),
        ("success_rate", "Tasa de éxito", "%"), ("median_seconds", "Tiempo mediano", " s"),
    ]:
        row(label, before[key], after[key], unit)

    reduction = 100 * (before["median_tokens"] - after["median_tokens"]) / before["median_tokens"]
    passed = reduction >= 30 and after["success_rate"] >= before["success_rate"]
    verdict = "Cumple" if passed else "No cumple"
    lines = ["# Fase 1 · Comparación de contexto", "", METHOD, "",
             "| Componente | Antes | Después | Delta % |", "| --- | ---: | ---: | ---: |"]
    for item in rows:
        unit = item["unit"]
        precision = 4 if unit == " s" else 2
        delta = f'{item["delta_pct"]:+.2f} %' if item["delta_pct"] is not None else "—"
        lines.append(f'| {item["component"]} | {item["antes"]:.{precision}f}{unit} | '
                     f'{item["despues"]:.{precision}f}{unit} | {delta} |')
    lines.extend(["", f'**{verdict} el criterio de PLAN.md.** Reducción de la mediana del '
                  f'{reduction:.2f} %. Éxito de {before["successes"]}/{before["runs"]} antes y '
                  f'{after["successes"]}/{after["runs"]} después.', "",
                  "| Caso | Mediana antes | Mediana después | Éxitos antes | Éxitos después |",
                  "| --- | ---: | ---: | ---: | ---: |"])
    for case in CASES:
        a, b = (summarize([run for run in group if run["task"] == case["id"]]) for group in runs.values())
        lines.append(f'| {case["id"]} | {a["median_tokens"]:.2f} | {b["median_tokens"]:.2f} | '
                     f'{a["successes"]}/{a["runs"]} | {b["successes"]}/{b["runs"]} |')
    prefix = ROOT / "bench/results/fase1_comparacion"
    prefix.with_suffix(".json").write_text(json.dumps({
        "model": ContinuityMock.model, "method": METHOD, "option": "NODISS_COMPACT_CONTEXT",
        "modes": {"antes": "0", "despues": "1"}, "summaries": summaries, "comparison": rows,
        "median_reduction_pct": reduction, "meets_plan": passed, "runs": runs,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    prefix.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
