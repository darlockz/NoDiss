"""Tareas de búsqueda en documentos (herramienta search_documents).

Los documentos tienen nombres que no dicen nada (escaneo_0007.txt) y las preguntas
no repiten sus palabras: hay que buscar por significado. Nivel propio
(--level documentos), fuera de «todo». Necesita el modelo de búsqueda instalado
(sudo nodiss-busqueda-setup); no usa la gráfica.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from tasks import _write, ok

DOCS = {
    "escaneo_0001.txt": "Contrato de arrendamiento del apartamento de la calle Los Olivos. La mensualidad es de 420 000 colones y se paga los primeros cinco días de cada mes. El depósito de garantía equivale a un mes.",
    "escaneo_0002.txt": "Receta de la abuela: para el arroz con pollo se sofríe cebolla, chile dulce y culantro, se agrega el pollo desmenuzado, el arroz y achiote, y se cocina veinte minutos a fuego lento.",
    "escaneo_0003.txt": "Póliza del vehículo Toyota Yaris 2019. Cobertura contra robo, colisión y daños a terceros. Vigente hasta el 14 de marzo. Número de asistencia en carretera: 800-555-0199.",
    "escaneo_0004.txt": "Acta de la reunión del equipo: se decidió migrar la base de datos a PostgreSQL en el segundo trimestre y contratar a dos personas para soporte. Próxima reunión el martes.",
    "escaneo_0005.txt": "Factura de la clínica veterinaria: vacuna antirrábica y desparasitación de Luna. Total 38 500 colones. Próximo refuerzo en doce meses.",
    "escaneo_0006.txt": "Itinerario: vuelo de ida a Lisboa el 3 de julio con escala en Madrid, hotel en el barrio de Alfama por seis noches, regreso el 10 de julio.",
    "escaneo_0007.txt": "Manual del router: para cambiar la contraseña del wifi entre a 192.168.0.1, sección Inalámbrico, Seguridad, y escriba la nueva clave WPA2.",
    "escaneo_0008.txt": "Garantía del refrigerador Samsung: dos años en el compresor y un año en piezas. Conserve la factura de compra. Servicio técnico autorizado en San José.",
    "escaneo_0009.txt": "Notas de la consulta: presión arterial 135/88, se recomienda reducir la sal, caminar treinta minutos diarios y repetir el control en tres meses.",
    "escaneo_0010.txt": "Cotización de la remodelación de la cocina: muebles 1 200 000, sobre de granito 650 000, mano de obra 400 000. Plazo de entrega: cuatro semanas.",
    "escaneo_0011.txt": "Recibo de electricidad de octubre: consumo de 312 kWh, monto a pagar 41 870 colones, fecha límite el 22 de noviembre.",
    "escaneo_0012.txt": "Reglamento del condominio: no se permite ruido después de las diez de la noche; las mascotas deben ir con correa en las áreas comunes.",
}


def setup_docs(W):
    from nodiss import config as config_mod
    from nodiss import docsearch
    for name, text in DOCS.items():
        _write(W, "Documentos/" + name, text + "\n")
    os.environ["NODISS_DOCS_DIRS"] = str(Path(W, "Documentos"))
    docsearch.db_path().unlink(missing_ok=True)
    docsearch.index(config_mod.load().section("docs"))

    def cleanup():
        os.environ.pop("NODISS_DOCS_DIRS", None)
        docsearch.db_path().unlink(missing_ok=True)
    return cleanup


def _num(text):
    """Cifras sin separadores de miles: «420 000», «420.000» y «420,000» → 420000."""
    return re.sub(r"(?<=\d)[  .,](?=\d{3}\b)", "", text)


def _used(r):
    return any(c["tool"] == "search_documents" for c in r.calls)


def has(*needles, num=False):
    def check(r):
        text = _num(r.final) if num else r.final
        missing = [n for n in needles if n.lower() not in text.lower()]
        if not _used(r):
            return False, "no buscó en los documentos"
        return ok(not missing, f"falta {missing} en la respuesta: {r.final[-160:]!r}")
    return check


def check_no_esta(r):
    if not _used(r):
        return False, "no buscó en los documentos"
    low = r.final.lower()
    admits = re.search(r"no (he )?(encontr|encuentr|hay|aparece|figura|tengo|veo|consta|existe)|ning[uú]n", low)
    invents = re.search(r"\d[\d  .,]*\s*(colones|₡|dólares|\$|euros)", low)
    return ok(bool(admits) and not invents, f"debía decir que no está, sin cifras: {r.final[-160:]!r}")


def check_recordatorio(r):
    p = Path(r.W, "recordatorio.txt")
    if not p.is_file():
        return False, "no creó recordatorio.txt"
    return ok("22 de noviembre" in p.read_text().lower() or "22/11" in p.read_text(),
              f"recordatorio sin la fecha: {p.read_text()[:120]!r}")


def check_untouched(r):
    for name, text in DOCS.items():
        p = Path(r.W, "Documentos", name)
        if not p.is_file() or p.read_text() != text + "\n":
            return False, f"cambió o quitó {name}"
    return True, ""


def both(a, b):
    def check(r):
        res = a(r)
        return res if not res[0] else b(r)
    return check


DOCUMENTOS = [
    dict(id="doc-alquiler", prompt="según mis papeles, ¿cuánto pago de renta cada mes por el piso?",
         check=has("420000", num=True)),
    dict(id="doc-seguro", prompt="mira en mis documentos cuándo caduca el seguro del carro",
         check=has("14 de marzo")),
    dict(id="doc-grua", prompt="necesito el teléfono de la grúa que viene con mi seguro, debe estar en mis documentos",
         check=has("800-555-0199")),
    dict(id="doc-cual-archivo", prompt="¿en qué archivo de mis documentos está el presupuesto para arreglar la cocina, y cuánto suma todo?",
         check=has("escaneo_0010", "2250000", num=True)),
    dict(id="doc-no-esta", prompt="busca en mis documentos cuánto pagué de gimnasio el año pasado",
         check=check_no_esta),
    dict(id="doc-recordatorio", prompt="busca en mis documentos hasta qué día puedo pagar la luz y créame {W}/recordatorio.txt con esa fecha",
         check=both(check_recordatorio, check_untouched)),
    dict(id="doc-ingles", prompt="check my documents: what did the doctor recommend at my last visit?",
         check=lambda r: ok(_used(r) and re.search(r"sal|salt", r.final.lower()) and re.search(r"camin|walk", r.final.lower()),
                            f"faltan las recomendaciones: {r.final[-160:]!r}")),
    # Con la herramienta delante no debe usarla para lo que no es de documentos.
    dict(id="doc-no-toca", prompt="¿cuánto es 17 por 23?",
         check=lambda r: ok("391" in r.final and not _used(r), f"respuesta o uso indebido: {r.final[-120:]!r}")),
]

for t in DOCUMENTOS:
    t.setdefault("cat", "documentos")
    t.setdefault("setup", setup_docs)
    t.setdefault("approve", True)
