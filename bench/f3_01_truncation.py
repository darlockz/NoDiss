#!/usr/bin/env python3
"""F3-01: compara dos recortes de texto sobre trazas archivadas, offline."""

import ast
import json
from pathlib import Path
import re
from statistics import median


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "bench/results/f3_01_truncation"
LIMIT = 6000  # Context.max_output y agent.max_output_chars por defecto
HEAD_LINES = 12
TAIL_LINES = 8
CORPUS = (
    ("unittest-sin-aislar", "bench/results/continuidad/tests-sin-aislar.log"),
    ("unittest-candidato", "bench/results/continuidad/tests-candidato.log"),
    ("banco-completo", "bench/results/completo-3x-20261115.log"),
    ("banco-repo", "bench/results/continuidad/precision-decimal-WDLEur/banco-repo.log"),
    ("servidor-archivado", "bench/results/continuidad/local-20261123-234028/especialistas/Qwen3.5-4B-Q4_K_M/servidor.log"),
    ("blender-candidato", "salidas/elefante-render-01/comparacion/candidato/blender.log"),
    ("blender-angulos", "salidas/goku-denoise-8xC21QhJ/angulos-original.log"),
    ("fase2-control", "bench/results/fase2_run1/ejecucion.log"),
)
FRAME = r'\bFile "[^"]+", line \d+\b'
DIAGNOSTIC = re.compile(
    rf"\b(?:Traceback|\w*(?:Error|Exception)|FAILED|FAIL|assert)\b|"
    rf"\brc=|\bexit[ _]code\b|No such file|Permission denied|{FRAME}",
    re.IGNORECASE,
)


def load_clip():
    """Carga solo la definición original, sin importar ni iniciar NoDiss."""
    path = ROOT / "src/nodiss/tools.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    clip = next(node for node in tree.body
                if isinstance(node, ast.FunctionDef) and node.name == "clip")
    namespace = {}
    exec(compile(ast.Module(body=[clip], type_ignores=[]), str(path), "exec"), namespace)
    return namespace["clip"]


def render(lines, keep):
    parts = []
    previous = -1
    for index in sorted(keep | {len(lines)}):
        omitted = index - previous - 1
        if omitted:
            parts.append(f"[... {omitted} lineas omitidas ...]\n")
        if index < len(lines):
            parts.append(lines[index])
        previous = index
    return "".join(parts)


def diagnostic_clip(text, lines, keys, diagnostics):
    if len(text) <= LIMIT:
        return text, set(range(len(lines))), False

    edges = list(range(HEAD_LINES))
    edges += list(range(len(lines) - 1, max(-1, len(lines) - TAIL_LINES - 1), -1))
    # Preferir el resumen final y otros errores a marcos aislados si falta espacio.
    important = sorted(diagnostics, key=lambda i: (bool(re.match(FRAME, keys[i].lstrip(), re.I)), -i))

    candidates = []
    seen = set()
    for index in [i for i in edges if i < len(lines)] + important:
        if index in diagnostics and keys[index] in seen:
            continue
        if index in diagnostics:
            seen.add(keys[index])
        candidates.append(index)

    keep = set(candidates)
    output = render(lines, keep)
    if len(output) <= LIMIT:
        return output, keep, False

    keep = set()
    for index in candidates:
        proposed = keep | {index}
        if len(render(lines, proposed)) <= LIMIT:
            keep = proposed
    return render(lines, keep), keep, True


def metrics(chars, retained, total):
    return {
        "chars": chars,
        "estimated_tokens": chars / 4,
        "diagnostics_retained": retained,
        "diagnostic_retention_pct": 100 * retained / total if total else None,
    }


def measure(name, source, clip):
    with (ROOT / source).open(encoding="utf-8", newline="") as handle:
        text = handle.read()
    lines = text.splitlines(keepends=True)
    keys = text.splitlines()
    diagnostics = {i for i, line in enumerate(keys) if DIAGNOSTIC.search(line)}
    unique = {keys[i] for i in diagnostics}

    a = clip(text, LIMIT)
    # Verificar pertenencia a los tramos de A por posición. Una línea
    # parcialmente cortada no cuenta, aunque el patrón aún sea visible.
    a_head = len(text) if len(text) <= LIMIT else int(LIMIT * 0.65)
    a_tail = len(text) - int(LIMIT * 0.3)
    retained_a = set()
    offset = 0
    for i, (line, key) in enumerate(zip(lines, keys)):
        if i in diagnostics and (offset + len(key) <= a_head or offset >= a_tail):
            retained_a.add(key)
        offset += len(line)
    b, indices_b, overflow = diagnostic_clip(text, lines, keys, diagnostics)
    retained_b = {keys[i] for i in diagnostics & indices_b}
    assert len(a) <= LIMIT and len(b) <= LIMIT
    assert overflow or retained_b == unique
    return {
        "sample": name,
        "source": source,
        "synthetic": False,
        "input_chars": len(text),
        "input_estimated_tokens": len(text) / 4,
        "diagnostic_lines": len(unique),
        "diagnostic_occurrences": len(diagnostics),
        "b_candidate_overflow": overflow,
        "a": metrics(len(a), len(retained_a), len(unique)),
        "b": metrics(len(b), len(retained_b), len(unique)),
    }


def aggregate(rows):
    total = sum(row["diagnostic_lines"] for row in rows)
    result = {"samples": len(rows), "diagnostic_lines": total}
    for variant in ("a", "b"):
        chars = [row[variant]["chars"] for row in rows]
        retained = sum(row[variant]["diagnostics_retained"] for row in rows)
        result[variant] = metrics(sum(chars), retained, total)
        result[variant]["median_chars"] = median(chars)
        result[variant]["median_estimated_tokens"] = median(chars) / 4
    result["median_size_reduction_pct"] = 100 * (
        1 - result["b"]["median_chars"] / result["a"]["median_chars"]
    )
    return result


def cells(m):
    pct = m["diagnostic_retention_pct"]
    retention = "—" if pct is None else f"{pct:.2f} %"
    return f'{m["chars"]} | {m["estimated_tokens"]:.2f} | {m["diagnostics_retained"]} ({retention})'


def report(data):
    rows = data["samples"]
    lines = [
        "# F3-01 · Recorte de salidas de consola",
        "",
        f"Presupuesto por salida de {LIMIT} caracteres. A ejecuta `clip` de"
        " `src/nodiss/tools.py` sobre texto de consola. B conserva hasta"
        f" {HEAD_LINES} líneas iniciales, {TAIL_LINES} finales y las coincidencias"
        " de diagnóstico en orden original. Los huecos se indican por número de líneas.",
        "",
        "Al superar el presupuesto, B prioriza cabecera y cola, después los"
        " diagnósticos del final hacia el principio, con los marcos `File` al final"
        " de la selección. Se mide cada línea diagnóstica completa por texto exacto"
        " y una sola vez por muestra. Las salidas cortas pasan íntegras en ambos"
        " formatos. Los tokens se estiman dividiendo caracteres por cuatro.",
        "",
        "El corpus contiene siete trazas largas y un control corto de Fase 2."
        " Son logs reales archivados, incluidos logs de ejecuciones simuladas del"
        " banco. El ensayo evalúa texto plano y deja fuera la serialización JSON"
        " y el recorte adicional del historial compacto.",
        "",
        "| Muestra | Caracteres de entrada | Diagnósticos únicos | A caracteres | A tokens | A retenidos | B caracteres | B tokens | B retenidos | Desborde B |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in rows:
        overflow = "Sí" if row["b_candidate_overflow"] else "—"
        lines.append(f'| [{row["sample"]}](../../{row["source"]}) | {row["input_chars"]} | '
                     f'{row["diagnostic_lines"]} | {cells(row["a"])} | {cells(row["b"])} | {overflow} |')

    lines += [
        "",
        "| Agregado | Muestras | Diagnósticos únicos | A caracteres | A tokens | A retenidos | B caracteres | B tokens | B retenidos | Reducción de mediana |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, group in data["aggregates"].items():
        lines.append(f'| {label} | {group["samples"]} | {group["diagnostic_lines"]} | '
                     f'{cells(group["a"])} | {cells(group["b"])} | {group["median_size_reduction_pct"]:.2f} % |')
    long = data["aggregates"]["Salidas largas"]
    lines += [
        "",
        f'La mediana de las salidas largas pasó de {long["a"]["median_chars"]} a'
        f' {long["b"]["median_chars"]} caracteres. La auditoría de Fase 3 exige'
        " reducir la mediana al menos un 25 % y retener todos los diagnósticos"
        " antes de llevar la variante a una evaluación con el 4B.",
        "",
    ]
    return "\n".join(lines)


def main():
    clip = load_clip()
    rows = [measure(name, source, clip) for name, source in CORPUS]
    data = {
        "limit_chars": LIMIT,
        "head_lines": HEAD_LINES,
        "tail_lines": TAIL_LINES,
        "diagnostic_pattern": DIAGNOSTIC.pattern,
        "samples": rows,
        "aggregates": {
            "Corpus completo": aggregate(rows),
            "Salidas largas": aggregate([row for row in rows if row["input_chars"] > LIMIT]),
        },
    }
    RESULT.with_suffix(".json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    RESULT.with_suffix(".md").write_text(report(data), encoding="utf-8")


if __name__ == "__main__":
    main()
