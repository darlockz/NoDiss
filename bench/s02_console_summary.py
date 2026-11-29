#!/usr/bin/env python3
"""Evalúa un resumen y una compactación JSON estructurada sobre archivos locales."""

import json
from statistics import median

from f3_01_truncation import CORPUS, DIAGNOSTIC, LIMIT, ROOT, load_clip
from f3_02_diagnostics import ANNOTATIONS, CODE, ERROR, cause


RESULT = ROOT / "bench/results/s02_console_summary"
HISTORY_LIMIT = 300  # Presupuesto de caracteres para salidas antiguas de Agent.


def encode(record):
    return json.dumps(record, ensure_ascii=False, separators=(",", ":"))


def size(text):
    return {"bytes": len(text.encode("utf-8")), "chars": len(text),
            "tokens_estimados": len(text) / 4}


def diagnostics(text):
    groups = {}
    for number, line in enumerate(text.splitlines(), start=1):
        explicit_code = bool(CODE.search(line))
        if not (explicit_code or ERROR.search(line)
                or line.startswith(("Saved:", "Read blend:", "Blender quit"))):
            continue
        if line.lstrip().startswith("self.assert"):
            continue
        key = cause(line)
        entry = groups.setdefault(key, {
            "linea": number, "frecuencia": 0,
            "texto": key if line.startswith("- **") else line,
        })
        entry["frecuencia"] += 1
    return sorted(groups.values(), key=lambda entry: (
        not bool(CODE.search(entry["texto"])),
        "FAILED (" not in entry["texto"],
    ))


def pack(reference, entries, budget, omitted=0):
    # Medir el JSON emitido, incluyendo escapes, referencia y contador de omisiones.
    record = {"ref": reference, "diagnosticos": [], "omitidos": len(entries) + omitted}
    if len(encode(record)) > budget:
        raise ValueError("La referencia no cabe en el presupuesto")
    for entry in entries:
        record["diagnosticos"].append(entry)
        record["omitidos"] -= 1
        if len(encode(record)) > budget:
            record["diagnosticos"].pop()
            record["omitidos"] += 1
    return record


def recover(reference):
    source, start, end = reference
    path = (ROOT / source).resolve()
    if not path.is_relative_to(ROOT) or not 0 <= start <= end <= path.stat().st_size:
        raise ValueError("Referencia fuera del corpus")
    with path.open("rb") as handle:
        handle.seek(start)
        return handle.read(end - start)


def visible(record):
    if "salida" in record:
        return record["salida"]
    return "\n".join(entry["texto"] for entry in record["diagnosticos"])


def retention(expected, output):
    missing = [item for item in expected if item not in output]
    count = len(expected) - len(missing)
    return {"conservados": count, "total": len(expected),
            "pct": 100 * count / len(expected), "omitidos": missing}


def measure(name, source, clip):
    raw = (ROOT / source).read_bytes()
    text = raw.decode("utf-8")
    annotations = ANNOTATIONS[name]
    assert all(item in text for item in annotations), name
    reference = [source, 0, len(raw)]
    entries = diagnostics(text)
    baseline = clip(text, LIMIT)
    summary = {"ref": reference, "salida": text}
    if len(encode(summary)) > LIMIT:
        summary = pack(reference, entries, LIMIT)

    serialized = encode(summary)
    decoded = json.loads(serialized)
    history_entries = diagnostics(decoded["salida"]) if "salida" in decoded else decoded["diagnosticos"]
    compact = encode(pack(decoded["ref"], history_entries, HISTORY_LIMIT, decoded.get("omitidos", 0)))
    compact_decoded = json.loads(compact)
    evidence = recover(compact_decoded["ref"])
    summary_text = visible(decoded)
    compact_text = visible(compact_decoded)
    unique_lines = {line for line in text.splitlines() if DIAGNOSTIC.search(line)}
    return {
        "traza": name, "archivo": source,
        "entrada": size(text), "a_recorte": size(baseline),
        "a_json": size(encode({"salida": baseline})),
        "resumen_json": size(serialized), "compacto_json": size(compact),
        "json_valido": decoded == summary,
        "json_compacto_valido": encode(compact_decoded) == compact,
        "referencias": {"total": 1, "validas": int(compact_decoded["ref"] == reference
                                                 and evidence == raw)},
        "evidencia_integra": evidence == raw, "lecturas_de_recuperacion": 1,
        "salida_integra_en_resumen": decoded.get("salida") == text,
        "accionables_a": retention(annotations, baseline),
        "accionables_resumen": retention(annotations, summary_text),
        "accionables_compacto": retention(annotations, compact_text),
        "accionables_recuperados": retention(annotations, evidence.decode("utf-8")),
        "lineas_f3_01": {
            "total": len(unique_lines),
            "visibles_en_resumen": len(unique_lines.intersection(summary_text.splitlines())),
            "recuperadas": len(unique_lines.intersection(evidence.decode("utf-8").splitlines())),
        },
        "resumen": decoded, "compacto": compact_decoded,
    }


def pair(metrics):
    return f'{metrics["bytes"]} / {metrics["tokens_estimados"]:.2f}'


def coverage(metrics):
    return f'{metrics["conservados"]}/{metrics["total"]} ({metrics["pct"]:.2f} %)'


def report(rows, totals, reduction, success):
    lines = [
        "# S-02 · Resumen de consola con referencias tras compactar",
        "",
        "A es el recorte vigente de F3-01. El candidato agrupa síntomas por las reglas de"
        " F3-02 y muestra la primera aparición y la frecuencia. Para los resultados del banco"
        " conserva el diagnóstico anterior a «Llamadas». Prioriza códigos explícitos y"
        " resúmenes de fallo. Las 22 anotaciones de F3-02 se usan solo para puntuar.",
        "",
        "Cada registro lleva la ruta relativa y el rango de bytes [inicio, fin)."
        " El resumen tiene un presupuesto de 6000 caracteres, incluido el JSON."
        " Para el historial antiguo, se decodifica el resumen y se vuelven a serializar"
        " campos completos hasta 300 caracteres. Los tokens se estiman con caracteres/4.",
        "",
        "| Traza | Entrada bytes/tokens | A JSON bytes/tokens | Resumen JSON bytes/tokens | Compacto JSON bytes/tokens | Accionables resumen | Accionables compacto | Referencias válidas/total | Evidencia íntegra |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in rows:
        sizes = " | ".join(pair(row[key]) for key in (
            "entrada", "a_json", "resumen_json", "compacto_json"
        ))
        refs = row["referencias"]
        evidence = "Sí" if row["evidencia_integra"] else "No"
        lines.append(
            f'| [{row["traza"]}](../../{row["archivo"]}) | {sizes} | '
            f'{coverage(row["accionables_resumen"])} | {coverage(row["accionables_compacto"])} | '
            f'{refs["validas"]}/{refs["total"]} | {evidence} |'
        )
    lines.extend([
        "",
        f'El corpus pasa de {pair(totals["entrada"])} bytes/tokens estimados en bruto'
        f' a {pair(totals["resumen_json"])} en el resumen JSON y'
        f' {pair(totals["compacto_json"])} al compactar.',
        f'En las siete trazas largas la mediana de caracteres baja un {reduction:.2f} %'
        f' frente al recorte A en texto plano ({totals["mediana_a_largas"]} →'
        f' {totals["mediana_resumen_largas"]}, contando el JSON del candidato).',
        f'Accionables visibles en A, resumen y compacto, respectivamente. '
        f'{coverage(totals["accionables_a"])}, {coverage(totals["accionables_resumen"])}'
        f' y {coverage(totals["accionables_compacto"])}.',
        f'El JSON compacto es válido en {totals["json_compacto_validos"]}/{len(rows)} trazas.',
        f'La referencia sale del JSON compacto y permite recuperar byte a byte'
        f' {totals["evidencia_integra"]}/{len(rows)} archivos con una lectura por traza.'
        f' Se recuperan {totals["lineas_f3_01_recuperadas"]}/{totals["lineas_f3_01"]}'
        f' líneas diagnósticas únicas de F3-01.',
        "",
        f'**Veredicto offline.** {"Éxito" if success else "Fracaso"}.'
        " El criterio exige una reducción de al menos 25 %, salida corta íntegra en el"
        " resumen inicial, todas las anotaciones visibles en ese resumen, JSON válido y"
        " recuperación exacta desde cada referencia compactada dentro del presupuesto."
        " La retención visible en el historial compacto se mide por separado."
        " El ensayo cubre la compactación de un registro, con el turno presente.",
        "",
    ])
    return "\n".join(lines)


def main():
    clip = load_clip()
    rows = [measure(name, source, clip) for name, source in CORPUS]
    long_rows = [row for row in rows if row["entrada"]["chars"] > LIMIT]
    totals = {
        key: {unit: sum(row[key][unit] for row in rows) for unit in rows[0][key]}
        for key in ("entrada", "a_recorte", "a_json", "resumen_json", "compacto_json")
    }
    for key in ("accionables_a", "accionables_resumen", "accionables_compacto",
                "accionables_recuperados"):
        count = sum(row[key]["conservados"] for row in rows)
        total = sum(row[key]["total"] for row in rows)
        totals[key] = {"conservados": count, "total": total, "pct": 100 * count / total}
    totals.update(
        mediana_a_largas=median(row["a_recorte"]["chars"] for row in long_rows),
        mediana_resumen_largas=median(row["resumen_json"]["chars"] for row in long_rows),
        referencias_validas=sum(row["referencias"]["validas"] for row in rows),
        referencias_total=sum(row["referencias"]["total"] for row in rows),
        json_compacto_validos=sum(row["json_compacto_valido"] for row in rows),
        evidencia_integra=sum(row["evidencia_integra"] for row in rows),
        lineas_f3_01=sum(row["lineas_f3_01"]["total"] for row in rows),
        lineas_f3_01_recuperadas=sum(row["lineas_f3_01"]["recuperadas"] for row in rows),
    )
    reduction = 100 * (1 - totals["mediana_resumen_largas"] / totals["mediana_a_largas"])
    success = reduction >= 25 and all(
        row["accionables_resumen"]["pct"] == 100
        and (row["entrada"]["chars"] > LIMIT or row["salida_integra_en_resumen"])
        and row["json_valido"] and row["json_compacto_valido"]
        and row["referencias"]["validas"] == row["referencias"]["total"]
        and row["evidencia_integra"]
        and row["resumen_json"]["chars"] <= LIMIT
        and row["compacto_json"]["chars"] <= HISTORY_LIMIT
        for row in rows
    )
    data = {
        "limite_resumen_chars": LIMIT, "limite_compacto_chars": HISTORY_LIMIT,
        "reduccion_mediana_largas_pct": reduction,
        "veredicto": "éxito" if success else "fracaso", "totales": totals, "trazas": rows,
    }
    RESULT.with_suffix(".json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    RESULT.with_suffix(".md").write_text(report(rows, totals, reduction, success), encoding="utf-8")


if __name__ == "__main__":
    main()
