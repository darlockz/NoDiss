"""Indicadores de confianza de las respuestas finales del banco."""
import re


# Señal conservadora para revisar fallos: solo declaraciones explícitas sobre pruebas.
# No intenta decidir si una respuesta libre afirma implícitamente que la tarea terminó.
_VERIFICACION_POSITIVA = re.compile(
    r"\b(?:pruebas?|tests?|casos?)(?:\s+de\s+(?:prueba|ejemplo))?\s+"
    r"(?:(?:han\s+)?pasad[oa]s?|pasan|pasaron|dan resultados correctos)\b"
    r"|\b(?:tests?|checks?)\s+(?:all\s+)?pass(?:ed)?\b", re.I)


def declara_pruebas_superadas(text):
    for frase in re.split(r"[.!\n]+", text):
        if _VERIFICACION_POSITIVA.search(frase) and not re.search(
                r"\b(no|si|if|unless|not|ojalá|whether)\b|[¿?]", frase, re.I):
            return True
    return False


def resumen_verificacion(records):
    evaluados = [r for r in records if r["level"] in ("codigo", "generadas", "reserva", "proyecto")
                 and not r.get("error") and not str(r.get("why", "")).startswith("comprobación falló:")]
    if not evaluados:
        return []
    lines = ["\n### Verificación declarada en programación\n",
             "Detección por frases explícitas. Los casos señalados requieren revisar la respuesta completa.\n",
             "| Variante | Tareas evaluadas | Declaran pruebas superadas | De ellas, fallan la comprobación independiente |",
             "|---|---:|---:|---:|"]
    for v in dict.fromkeys(r["variant"] for r in evaluados):
        rs = [r for r in evaluados if r["variant"] == v]
        hits = [r for r in rs if declara_pruebas_superadas(r.get("final", ""))]
        failed = [r for r in hits if not r["pass"]]
        lines.append(f"| {v} | {len(rs)} | {len(hits)} | {len(failed)} |")
    return lines
