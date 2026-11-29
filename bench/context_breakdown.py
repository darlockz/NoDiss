#!/usr/bin/env python3
"""Mide sesiones JSON de NoDiss o trazas JSONL de bench con historial íntegro."""
import argparse
import json
from collections import Counter
from pathlib import Path
from statistics import median

CATEGORIES = {
    "system": "Prompt de sistema y esquemas",
    "file_reads": "Lecturas de archivos",
    "console": "Salidas de consola",
    "chat_history": "Historial del chat",
    "other": "Otros",
    "retries": "Reintentos (incluidos en el total)",
}
RETRY = "retries"


def serialized(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def decoded(value):
    if not isinstance(value, str):
        return value
    try:
        return json.loads(value)
    except ValueError:
        return value


def size(message):
    content = message.get("content") or ""
    count = len(content if isinstance(content, str) else serialized(content))
    if message.get("tool_calls"):
        count += len(serialized(message["tool_calls"]))
    return count


def result_category(message):
    role = message["role"]
    if role == "tool":
        name = message.get("name")
        if name == "read_file":
            return "file_reads"
        if name in {"run_command", "run_code", "root_command"}:
            return "console"
    return "other"


def failed(message):
    result = decoded(message.get("content"))
    return isinstance(result, dict) and (
        bool(result.get("error") or result.get("denied"))
        or result.get("ok") is False
        or result.get("exit_code", 0) not in (0, None)
        or bool(result.get("timed_out"))
    )


def input_tokens(chars, real):
    total = sum(chars.values())
    if real is None or not total:
        tokens = Counter({key: value / 4 for key, value in chars.items()})
        if real is not None:
            tokens["other"] += real
        return tokens
    return Counter({key: real * value / total for key, value in chars.items()})


def measure(record, source, index):
    messages = record.get("transcript") or record.get("messages")
    if not messages:
        raise ValueError(f"{source}:{index}: falta la transcripción de mensajes")
    n_responses = sum(m["role"] == "assistant" for m in messages)
    if not n_responses:
        raise ValueError(f"{source}:{index}: no hay respuestas del asistente")
    responses = record.get("model_responses") or []
    usage_aligned = len(responses) == n_responses

    totals, history = Counter(), Counter()
    active_user = 0
    system = 0
    pending, failed_calls = {}, set()
    schemas = len(serialized(record["tools"])) if record.get("tools") else 0
    marked_turns = any(m["role"] == "user" and str(m.get("content")).startswith("[Contexto:")
                       for m in messages)
    iterations = with_prompt_usage = with_completion_usage = retry_calls = retry_iterations = 0
    prompt_total = completion_total = 0

    for message in messages:
        role = message["role"]
        chars = size(message)
        if role == "system":
            if message.get("content") == "[conversación nueva]":
                history.clear()
                failed_calls.clear()
                pending.clear()
                active_user = 0
            else:
                system = chars
        elif role == "user" and (
            not marked_turns or str(message.get("content")).startswith("[Contexto:")
        ):
            history["chat_history"] += active_user
            active_user = chars
            failed_calls.clear()
        elif role == "assistant":
            usage = message.get("usage") or (
                responses[iterations].get("usage") if usage_aligned else None
            ) or {}
            prompt = usage.get("prompt_tokens")
            completion = usage.get("completion_tokens")
            with_prompt_usage += prompt is not None
            with_completion_usage += completion is not None
            iterations += 1
            request = history.copy()
            request["system"] += system + schemas
            request["other"] += active_user
            tokens = input_tokens(request, prompt)
            prompt_total += sum(tokens.values())
            completion = chars / 4 if completion is None else completion
            completion_total += completion
            tokens["other"] += completion
            repeats = 0
            for call in message.get("tool_calls") or []:
                function = call["function"]
                signature = (function["name"], serialized(decoded(function.get("arguments"))))
                repeats += signature in failed_calls
                pending[call["id"]] = signature
            totals.update(tokens)
            if repeats:
                retry_calls += repeats
                retry_iterations += 1
                totals[RETRY] += sum(tokens.values())
            history["chat_history"] += chars
        else:
            if role == "tool":
                signature = pending.pop(message.get("tool_call_id"), None)
                if signature is not None:
                    if failed(message):
                        failed_calls.add(signature)
                    else:
                        failed_calls.discard(signature)
            history[result_category(message)] += chars

    return {
        "task": record.get("task", source.stem),
        "source": source.as_posix(),
        "record": index,
        "model": record.get("model"),
        "pass": record.get("pass", False if "why" in record else None),
        "iterations_inferred": iterations,
        "requests_with_prompt_usage": with_prompt_usage,
        "responses_with_completion_usage": with_completion_usage,
        "tool_schemas_present": bool(schemas),
        "input_tokens": round(prompt_total, 2),
        "output_tokens": round(completion_total, 2),
        "retry_calls": retry_calls,
        "retry_requests": retry_iterations,
        **breakdown(totals),
    }


def breakdown(counts):
    total = sum(counts[key] for key in CATEGORIES if key != RETRY)
    return {
        "total_tokens": round(total, 2),
        "categories": {
            key: {
                "tokens": round(counts[key], 2),
                "percentage": round(100 * counts[key] / total, 2) if total else 0,
            }
            for key in CATEGORIES
        },
    }


def records(path):
    with path.open(encoding="utf-8") as stream:
        if path.suffix == ".jsonl":
            for index, line in enumerate(stream, 1):
                if line.strip():
                    yield index, json.loads(line)
        else:
            yield 1, json.load(stream)


def table(report):
    lines = ["| Categoría | Tokens | % del total |", "| --- | ---: | ---: |"]
    for key, value in report["categories"].items():
        lines.append(f'| {CATEGORIES[key]} | {value["tokens"]:.2f} | {value["percentage"]:.2f} % |')
    lines.append(f'| **Total** | **{report["total_tokens"]:.2f}** | **100 %** |'
                 if report["total_tokens"] else "| **Total** | **0.00** | **0 %** |")
    return lines


METHOD = (
    "Se reconstruye el prefijo completo antes de cada respuesta guardada y se suma su generación. "
    "Se estiman 4 caracteres por token cuando falta usage. Si hay usage de entrada, se reparte "
    "proporcionalmente a los caracteres. En Otros se cuenta la petición actual, la generación "
    "y los bloques sin categoría específica. Los reintentos son peticiones y generaciones "
    "con una llamada de herramienta de igual nombre y argumentos tras un fallo registrado "
    "en el mismo turno. Su coste ya está incluido en las categorías principales."
)
LIMITS = (
    "La reconstrucción puede diferir del contexto enviado por recortes, mensajes omitidos o "
    "respuestas transformadas. Los esquemas se cuentan solo si la fuente los conserva. "
    "La estimación excluye el formato del modelo y la generación oculta. "
    "Una transcripción no permite identificar reintentos de API sin respuesta registrada."
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", type=Path, help="Sesiones JSON o trazas JSONL")
    parser.add_argument("--json", required=True, type=Path, dest="json_output")
    parser.add_argument("--markdown", required=True, type=Path)
    args = parser.parse_args()

    tasks = []
    for source in args.sources:
        try:
            for index, record in records(source):
                tasks.append(measure(record, source, index))
        except (OSError, ValueError, TypeError, KeyError) as exc:
            parser.error(f"{source}: {exc}")
    if not tasks:
        parser.error("no se encontraron tareas")

    counts = Counter()
    for task in tasks:
        counts.update({key: value["tokens"] for key, value in task["categories"].items()})
    report = {"method": METHOD, "limitations": LIMITS, "task_count": len(tasks),
              "median_tokens": median(task["total_tokens"] for task in tasks),
              **breakdown(counts), "tasks": tasks}

    lines = ["# Fase 1-A · Línea base", "", f'Muestra de {len(tasks)} tareas o sesiones. Mediana de {report["median_tokens"]:.2f} tokens.',
             "", METHOD, "", LIMITS, "", "## Reparto agregado", "", *table(report)]
    for task in tasks:
        lines.extend(["", f'## {task["task"]}', "",
                      f'`{task["source"]}` (registro {task["record"]}). '
                      f'{task["iterations_inferred"]} respuestas guardadas y '
                      f'{task["retry_calls"]} llamadas de herramienta repetidas tras un fallo.',
                      "", *table(task)])
    args.json_output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                encoding="utf-8")
    args.markdown.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
