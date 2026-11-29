#!/usr/bin/env python3
"""S-02: compara el recorte vigente y un resumen recuperable sin ejecutar las trazas."""

from collections import Counter
import hashlib
import json
import re
from statistics import median

from f3_01_truncation import CORPUS, DIAGNOSTIC, FRAME, LIMIT, ROOT, load_clip


RESULT = ROOT / "bench/results/f3_02_diagnostics"
PATH = re.compile(r"""(?<=File ")[^"]+", line \d+|(?:/[\w.~+@-]+)+/?|\b[\w-]+\.(?:py|png|blend)\b""")
CODE = re.compile(
    r"""(?:\brc=|exit[ _-](?:code|status)["']?\s*[:=]\s*|"""
    r"""terminó con código\s+|Sonda bwrap \(true\): \()(-?\d+)""",
    re.I,
)
ERROR = re.compile(
    r"\b\w*(?:Error|Exception)\b|\bFAIL(?:ED)?\b|fall[óoa]|"
    r"exceeds the available context|No such file|Permission denied",
    re.I,
)
# Etiquetas esperadas para síntomas representativos, independientes de la agrupación.
ANNOTATIONS = {
    "unittest-sin-aislar": ("Read-only file system", "Operation not permitted", "FAILED (errors="),
    "unittest-candidato": ("Operation not permitted", "KeyError: 'entrada'",
                          "KeyError: 'datos_protegidos'", "FAILED (failures="),
    "banco-completo": ("AssertionError: a_b+c@sub.dominio.org", "AssertionError: 46.0",
                       "el cupón no debe aplicarse dos veces", "FAILED (failures=2)"),
    "banco-repo": ("Lanza `ValueError`",),
    "servidor-archivado": ("exceeds the available context size (8192 tokens)",),
    "blender-candidato": ("frontal.png", "lateral.png", "trasera.png", "Blender quit"),
    "blender-angulos": ("-180.png", "150.png", "Blender quit"),
    "fase2-control": ("Failed to create NETLINK_ROUTE socket", "Sonda bwrap (true): (1,"),
}


def cause(line):
    # Solo normalizar variantes reconocibles del mismo síntoma.
    if "Read-only file system:" in line and line.startswith("OSError: [Errno 30]"):
        return line.split("Read-only file system:", 1)[0] + "Read-only file system"
    if "exceeds the available context" in line:
        return re.sub(r"^.*?send_error: task id = \d+, error: ", "", line)
    if "Llamadas:" in line and line.startswith("- **"):
        return line.split(" Llamadas:", 1)[0]
    return line


def format_summary(text, lines, source, key_lines):
    if len(text) <= LIMIT:
        return text
    groups = {}
    counts = Counter()
    for i in key_lines:
        key = cause(lines[i])
        groups.setdefault(key, i)
        counts[key] += 1

    # El índice abarca también evidencia que no cabe en el resumen.
    header = f"Archivo íntegro: {source}#L1-L{len(lines)}\n"
    output = header
    for key, i in groups.items():
        entry = f"L{i + 1} ×{counts[key]}: {lines[i]}\n"
        if len(output) + len(entry) <= LIMIT:
            output += entry
    return output


def recover(output, source):
    reference = re.match(r"Archivo íntegro: ([^\n]+)#L(\d+)-L(\d+)\n", output)
    if not reference or reference[1] != source:
        return None
    with (ROOT / source).open(encoding="utf-8", newline="") as handle:
        return "".join(handle.read().splitlines(keepends=True)[
            int(reference[2]) - 1:int(reference[3])
        ])


def size(chars):
    return {"chars": chars, "tokens_estimados": chars / 4}


def retained(values, output):
    return [value for value in values if value in output]


def measure(name, source, clip):
    with (ROOT / source).open(encoding="utf-8", newline="") as handle:
        text = handle.read()
    lines = text.splitlines()
    diagnostic = [line for line in lines if DIAGNOSTIC.search(line)]
    keys = {
        "lineas_f3_01": sorted(set(diagnostic)),
        "errores": sorted({cause(line) for line in lines if ERROR.search(line)
                          and not line.strip().startswith("self.assert")}),
        "rutas": sorted({match.group() for line in diagnostic + [
            line for line in lines if line.startswith(("Saved:", "Read blend:"))
        ] for match in PATH.finditer(line)}),
        "codigos": sorted({match.group() for match in CODE.finditer(text)}),
        "anotaciones": list(ANNOTATIONS[name]),
    }
    assert all(value in text for values in keys.values() for value in values), name
    selected = [i for i, line in enumerate(lines)
                if CODE.search(line) or ERROR.search(line) and not re.search(FRAME, line)
                or line.startswith(("Saved:", "Read blend:", "Blender quit"))]
    # Anteponer códigos explícitos y conservar el orden de archivo dentro de cada grupo.
    selected.sort(key=lambda i: (not CODE.search(lines[i]), "FAILED (" not in lines[i]))
    a = clip(text, LIMIT)
    b = format_summary(text, lines, source, selected)
    assert len(a) <= LIMIT and len(b) <= LIMIT
    if len(text) <= LIMIT:
        assert a == b == text
    else:
        assert recover(b, source) == text

    result = {"muestra": name, "archivo": source,
              "sha256_utf8": hashlib.sha256(text.encode()).hexdigest(), "entrada": size(len(text))}
    for label, output in (("a", a), ("b", b)):
        payload = json.dumps({"salida": output}, ensure_ascii=False)
        assert json.loads(payload)["salida"] == output
        # Regla de Agent para salidas viejas si se supera el presupuesto.
        compact = payload[:300] + " [recortado]" if len(payload) > 300 else payload
        try:
            compact_output = json.loads(compact)["salida"]
            compact_json = True
        except json.JSONDecodeError:
            # Comprueba el contenido visible del prefijo sin exigir que cierre el JSON.
            compact_output = ""
            compact_json = False
        if not compact_json:
            first_line = json.dumps(output.split("\n", 1)[0] + "\n", ensure_ascii=False)[1:-1]
            if first_line in compact:
                compact_output = output.split("\n", 1)[0] + "\n"

        archive = recover(output, source)
        result[label] = {
            **size(len(output)), "json": size(len(payload)), "historial_recortado": size(len(compact)),
            "json_valido_tras_recorte": compact_json,
            "referencia_recuperable_tras_recorte": recover(compact_output, source) == text,
            "lecturas_archivo": int(archive is not None),
            "retencion": {},
        }
        for kind, values in keys.items():
            literal = (sorted(set(values) & set(output.splitlines())) if kind == "lineas_f3_01"
                       else retained(values, output))
            # Las entradas del resumen conservan la línea original tras su prefijo.
            if kind == "lineas_f3_01" and label == "b" and archive is not None:
                literal = sorted(set(values) & {re.sub(r"^L\d+ ×\d+: ", "", line)
                                                for line in output.splitlines()[1:]})
            result[label]["retencion"][kind] = {
                "total": len(values), "literal": len(literal),
                "literal_o_recuperada": len(values) if archive == text else len(literal),
                "omitidas_literales": sorted(set(values) - set(literal)),
            }
    return result


def report(rows, totals, sizes, medians, reduction, adopt):
    lines = [
        "# F3-02 · Consola con diagnósticos recuperables",
        "",
        "A usa `clip` de NoDiss. B conserva íntegra la salida corta y agrupa síntomas"
        " reconocibles, con frecuencia y número de línea de la primera aparición."
        " Una referencia global por traza permite recuperar el archivo íntegro en una lectura."
        " Códigos explícitos primero. Los códigos no registrados quedan desconocidos."
        " Los tokens se estiman con caracteres/4. La tabla mide texto plano.",
        "",
        "| Traza | Entrada caracteres/tokens | A caracteres/tokens | B caracteres/tokens | Anotaciones A/B/total |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for row in rows:
        counts = [row[label]["retencion"]["anotaciones"]["literal"] for label in ("a", "b")]
        total = row["b"]["retencion"]["anotaciones"]["total"]
        lengths = " | ".join(f'{row[label]["chars"]} / {row[label]["tokens_estimados"]:.2f}'
                             for label in ("entrada", "a", "b"))
        lines.append(f'| [{row["muestra"]}](../../{row["archivo"]}) | {lengths} | '
                     f"{counts[0]}/{counts[1]}/{total} |")
    lines += [
        "",
        "| Evidencia | A literal | B literal | B con recuperación | Total |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for kind, counts in totals.items():
        lines.append(f'| {kind} | {counts["a_literal"]} | {counts["b_literal"]} | '
                     f'{counts["b_recuperada"]} | {counts["total"]} |')
    compact = sum(row["b"]["referencia_recuperable_tras_recorte"] for row in rows)
    valid = sum(row["b"]["json_valido_tras_recorte"] for row in rows)
    lines += [
        "",
        "Totales del corpus en caracteres y tokens estimados, respectivamente. "
        + " · ".join(f'{label}: {measure["chars"]} / {measure["tokens_estimados"]:.2f}'
                     for label, measure in sizes.items()) + ".",
        "",
        f'En las siete trazas largas, la mediana pasó de {medians["a"]} a {medians["b"]}'
        f" caracteres ({reduction:.2f} % menos). El JSON inicial se decodificó en 8/8."
        f" Al aplicar el recorte de 300 caracteres a salidas antiguas, el JSON quedó válido"
        f" en {valid}/8 y la referencia completa siguió visible en {compact}/7 trazas largas."
        " Esta prueba reproduce esa regla puntual con una envoltura JSON mínima,"
        " sin ejecutar el agente ni simular el descarte de turnos enteros.",
        "",
        f"**Decisión.** {'Adoptar' if adopt else 'Descartar'} esta variante."
        " Las anotaciones cubren síntomas representativos, no constituyen un inventario"
        " exhaustivo de causas. Los patrones pueden incluir texto citado en los logs.",
        "",
    ]
    return "\n".join(lines)


def main():
    clip = load_clip()
    rows = [measure(name, source, clip) for name, source in CORPUS]
    medians = {label: median(row[label]["chars"] for row in rows
                             if row["entrada"]["chars"] > LIMIT)
               for label in ("entrada", "a", "b")}
    reduction = 100 * (1 - medians["b"] / medians["a"])
    totals = {}
    for kind in rows[0]["a"]["retencion"]:
        totals[kind] = {
            "total": sum(row["a"]["retencion"][kind]["total"] for row in rows),
            "a_literal": sum(row["a"]["retencion"][kind]["literal"] for row in rows),
            "b_literal": sum(row["b"]["retencion"][kind]["literal"] for row in rows),
            "b_recuperada": sum(row["b"]["retencion"][kind]["literal_o_recuperada"] for row in rows),
        }
    adopt = (
        reduction >= 25
        and totals["anotaciones"]["b_literal"] == totals["anotaciones"]["total"]
        and all(counts["b_recuperada"] == counts["total"] for counts in totals.values())
        and all(row["b"]["json_valido_tras_recorte"] for row in rows)
    )
    data = {
        "limite_caracteres": LIMIT, "muestras": rows, "retencion": totals,
        "totales": {label: size(sum(row[label]["chars"] for row in rows))
                    for label in medians},
        "medianas_largas_caracteres": medians, "reduccion_mediana_pct": reduction,
        "decision": "adoptar" if adopt else "descartar",
    }
    RESULT.with_suffix(".json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    RESULT.with_suffix(".md").write_text(report(rows, totals, data["totales"], medians, reduction, adopt), encoding="utf-8")


if __name__ == "__main__":
    main()
