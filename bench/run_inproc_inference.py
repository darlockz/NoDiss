"""Execute the existing 17-case benchmark with a local libllama CPU worker."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import re
from subprocess import PIPE, Popen
from tempfile import TemporaryDirectory
from time import monotonic

from jinja2 import Environment

from real_inference import (
    MAX_REQUESTS, MODES, RESULTS, ROOT, Session, make_row, validate_inputs,
)

CONTEXT = 32768
CALL = re.compile(r"<tool_call>\s*<function=([^>]+)>\s*(.*?)</function>\s*</tool_call>", re.S)
PARAM = re.compile(r"<parameter=([^>]+)>\r?\n?(.*?)\r?\n?</parameter>", re.S)


def response_message(answer, tools):
    if not tools:
        return {"content": answer}
    schemas = {tool["function"]["name"]: tool["function"]["parameters"] for tool in tools}
    calls = []
    for match in CALL.finditer(answer):
        name, parameters = match.groups()
        properties = schemas.get(name, {}).get("properties", {})
        arguments = {}
        for key, value in PARAM.findall(parameters):
            if properties.get(key, {}).get("type") in ("integer", "number", "boolean", "object", "array"):
                try:
                    value = json.loads(value)
                except ValueError:
                    pass
            arguments[key] = value
        calls.append({"function": {"name": name, "arguments": json.dumps(arguments, ensure_ascii=False)}})
    return {"content": CALL.sub("", answer).strip(), "tool_calls": calls}


def run_case(session, rep, worker, template, limit):
    begin = monotonic()
    answer = ""
    for index in range(MAX_REQUESTS):
        start = monotonic()
        body = session.request_body(20261126 + rep)
        messages = deepcopy(body["messages"])
        tools = body.get("tools", [])
        for message in messages:
            for call in message.get("tool_calls", []):
                function = call["function"]
                function["arguments"] = json.loads(function["arguments"])
        request = {
            "prompt": template.render(messages=messages, tools=tools, enable_thinking=False,
                                      add_generation_prompt=True),
            "limit": limit,
        }
        if "response_format" in body:
            request["schema"] = body["response_format"]["schema"]
        worker.stdin.write(json.dumps(request, ensure_ascii=False) + "\n")
        worker.stdin.flush()
        line = worker.stdout.readline()
        if not line:
            raise RuntimeError("El proceso libllama cerró stdout")
        reply = json.loads(line)
        if "error" in reply:
            return make_row(session, rep, monotonic() - begin, answer, False, reply["error"])
        session.requests.append({
            "tokens_prompt": reply["prompt_tokens"], "tokens_salida": reply["completion_tokens"],
            "latencia_s": round(monotonic() - start, 6), "fin": reply["finish_reason"],
        })
        message = response_message(reply["content"], tools)
        result = session.step(message, index)
        if result is not None:
            return make_row(session, rep, monotonic() - begin, result, session.success(result))
    return make_row(session, rep, monotonic() - begin, answer, False, "Límite de peticiones alcanzado")


def write_reports(data, output, scratch):
    rows = data["ejecuciones"]
    per_rep = data["ejecuciones_previstas"] // data["repeticiones"]
    counts = Counter(row["repeticion"] for row in rows)
    data["repeticiones_completadas"] = sum(count == per_rep for count in counts.values())
    lines = [
        "# Inferencia real en CPU con libllama", "",
        f"Modelo `{data['modelo']}`. Sesiones {len(rows)}/{data['ejecuciones_previstas']}. "
        f"Repeticiones completas {data['repeticiones_completadas']}/{data['repeticiones']}.",
        f"{data['hilos']} hilos, contexto {data['contexto']}, temperatura 0, "
        f"hasta {data['max_tokens']} tokens de salida y {MAX_REQUESTS} turnos por sesión.", "",
        "| Ensayo | Condición | Sesiones | Aciertos | Tokens de entrada | Tokens de salida | Latencia media (s) |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for study, mode in sorted({(row["ensayo"], row["modo"]) for row in rows}):
        group = [row for row in rows if (row["ensayo"], row["modo"]) == (study, mode)]
        totals = [sum(row[field] for row in group)
                  for field in ("exito", "tokens_prompt", "tokens_salida", "latencia_s")]
        lines.append(f"| {study} | {mode} | {len(group)} | {totals[0]} | "
                     f"{totals[1]} | {totals[2]} | {totals[3] / len(group):.3f} |")
    lines.extend(["", "La latencia abarca la sesión completa y excluye la carga inicial del modelo.",
                  "Los tokens de salida incluyen el token de fin cuando se genera.",
                  "El JSON conserva cada sesión, petición y llamada.", ""])
    for extension, content in (
        (".json", json.dumps(data, ensure_ascii=False, indent=2) + "\n"),
        (".md", "\n".join(lines)),
    ):
        draft = scratch / ("informe" + extension)
        draft.write_text(content, encoding="utf-8")
        draft.replace(output.with_suffix(extension))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("worker", type=Path)
    parser.add_argument("template", type=Path)
    parser.add_argument("--model", type=Path, default=ROOT / "models/Qwen3.5-2B-Q4_K_M.gguf")
    parser.add_argument("--threads", type=int, required=True)
    parser.add_argument("--limit", type=int, default=192)
    parser.add_argument("--repetitions", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--resume-date", type=date.fromisoformat,
                        help="Reanuda el informe existente de la fecha indicada (AAAA-MM-DD).")
    args = parser.parse_args()
    if args.threads < 1 or not 1 <= args.limit < CONTEXT:
        parser.error("El número de hilos y el límite de tokens deben ser positivos y caber en contexto.")
    plan, traces = validate_inputs(args.worker, args.model)
    model = args.model.resolve()
    if not model.is_relative_to(ROOT):
        parser.error("El modelo debe estar dentro de la copia.")
    environment = Environment()
    environment.policies["json.dumps_kwargs"] = {"ensure_ascii": False}
    template = environment.from_string(args.template.read_text(encoding="utf-8"))
    day = args.resume_date or date.today()
    output = RESULTS / f"inferencia_real_{day:%Y%m%d}"
    if args.resume_date and not output.with_suffix(".json").is_file():
        parser.error(f"No existe el informe para reanudar: {output.with_suffix('.json')}")
    data = {
        "fecha": day.isoformat(), "backend": "libllama CPU (subproceso, stdin/stdout)",
        "modelo": str(model.relative_to(ROOT)), "plantilla": str(args.template),
        "contexto": CONTEXT, "hilos": args.threads, "temperatura": 0, "max_tokens": args.limit,
        "repeticiones": args.repetitions, "ejecuciones_previstas": len(plan) * 2 * args.repetitions,
        "ejecuciones": [],
    }
    if output.with_suffix(".json").exists():
        previous = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))
        for key in ("modelo", "plantilla", "hilos", "contexto", "max_tokens", "temperatura"):
            if previous[key] != data[key]:
                parser.error(f"El informe existente tiene otro valor para {key}.")
        data["ejecuciones"] = previous["ejecuciones"]
        if args.repetitions < previous["repeticiones"]:
            parser.error("Indica al menos las repeticiones del informe existente.")
    rows = data["ejecuciones"]
    completed = {(row["repeticion"], row["ensayo"], row["caso"], row["modo"]) for row in rows}
    with TemporaryDirectory(prefix=".inproc-cases.", dir=ROOT / "bench") as directory:
        scratch = Path(directory)
        with (scratch / "libllama.log").open("w+", encoding="utf-8") as log:
            with Popen([args.worker, model, str(args.threads), str(CONTEXT)], stdin=PIPE,
                       stdout=PIPE, stderr=log, text=True, encoding="utf-8") as worker:
                try:
                    if worker.stdout.readline().strip() != "ready":
                        raise RuntimeError("El proceso libllama no pudo cargar el modelo")
                    for rep in range(1, args.repetitions + 1):
                        for study, case, prompt in plan:
                            for mode in MODES if rep % 2 else MODES[::-1]:
                                if (rep, study, case, mode) in completed:
                                    continue
                                print(f"[{len(rows) + 1}/{data['ejecuciones_previstas']}] "
                                      f"{study} {case} {mode} rep. {rep}", flush=True)
                                session = Session(study, case, prompt, mode, scratch / str(len(rows)), traces)
                                session.setup()
                                row = run_case(session, rep, worker, template, args.limit)
                                row["semilla"] = None  # Greedy sampling does not use a random seed.
                                rows.append(row)
                                write_reports(data, output, scratch)
                except (OSError, RuntimeError):
                    log.seek(0)
                    print(log.read()[-6000:], flush=True)
                    raise
                finally:
                    worker.stdin.close()
                if worker.wait() != 0:
                    raise RuntimeError("El proceso libllama terminó con error")
        write_reports(data, output, scratch)
    print(f"{len(rows)} sesiones. Repeticiones completas: {data['repeticiones_completadas']}.")


if __name__ == "__main__":
    main()
