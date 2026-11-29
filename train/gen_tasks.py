"""Genera tareas de programación variadas y comprobables para el LoRA v2.

    PYTHONPATH=src python3 train/gen_tasks.py ~/nodiss-train/v2/tareas.jsonl [--n 600]

El LoRA v1 memorizó (43 tareas ×3): hace falta variedad. Cada tarea sale de cruzar
un dominio con un tipo de trabajo; el modelo de programar (el 9B) escribe la
petición, los archivos de partida, una solución de referencia y una prueba oculta.
Solo se guarda si se valida sola, dentro del mismo aislamiento que run_code:

- con la solución, la prueba pasa;
- sin la solución (solo los archivos de partida), la prueba falla.

Se puede interrumpir y reanudar: salta las combinaciones que ya están en el archivo.
Nunca se mira el banco ni las tareas de reserva: los dominios y tipos son otros.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import shutil
import sys
import tempfile
import time
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from nodiss import config as config_mod  # noqa: E402
from nodiss.tools import sandbox_run  # noqa: E402

DOMINIOS = [
    "un videoclub de barrio (películas, socios, alquileres)", "los gastos de un piso compartido",
    "las mediciones de calidad del aire de varias estaciones", "las reservas de un hotel pequeño",
    "recetas de cocina e ingredientes", "una agenda de contactos", "el registro (log) de un servidor web",
    "una lista de canciones y su duración", "horarios de trenes entre estaciones", "los resultados de una encuesta",
    "el almacén de una ferretería", "un carrito de la compra con descuentos", "puntuaciones de un torneo",
    "las cuotas mensuales de un club deportivo", "distancias entre ciudades", "un calendario de turnos de trabajo",
    "los subtítulos de una película (tiempos y líneas)", "la validación de contraseñas", "conversión de unidades",
    "un tablero de tres en raya", "una cola de impresión", "el alquiler de bicicletas por horas",
    "un aparcamiento con plazas y tarifas", "las facturas de un taller con IVA", "los pedidos de un restaurante",
    "un censo de mascotas de una clínica", "las notas de un curso de idiomas", "un huerto con riegos y cosechas",
    "las lecturas de un contador de luz", "un inventario de videojuegos prestados",
]

TIPOS = {
    "funcion": "escribir desde cero un módulo de Python con una o dos funciones bien especificadas "
               "(con casos borde: listas vacías, valores no válidos que lanzan ValueError…)",
    "cli": "escribir un programa de línea de comandos en Python que recibe argumentos (sys.argv o argparse) "
           "e imprime un resultado con un formato exacto que la petición describe",
    "arreglar": "arreglar un programa de Python que ya existe (30-80 líneas) y tiene UN fallo de lógica que da un "
                "resultado incorrecto sin error; la petición describe el síntoma como lo contaría un usuario, sin "
                "decir dónde está el fallo",
    "depurar": "arreglar un programa de Python que ya existe (30-80 líneas) y se cierra con una excepción con "
               "ciertos datos; la petición cuenta qué hizo el usuario y qué pasó",
    "ampliar": "añadir una función o una opción nueva a un programa de Python que ya existe y funciona "
               "(40-100 líneas), sin romper lo que había",
    "pruebas": "escribir el módulo que falta para que pasen unas pruebas de unittest que ya existen "
               "(archivo test_*.py de partida); la petición pide no tocar las pruebas",
    "interactivo": "escribir un programa de Python interactivo que lee órdenes con input() en un bucle (un menú "
                   "o un juego sencillo) hasta «salir»; la prueba le pasa una sesión entera por stdin",
    "datos": "escribir un programa de Python que lee un archivo CSV o JSON de la carpeta (archivo de partida) y "
             "escribe un informe o un archivo de salida con un formato exacto",
    "bash": "escribir un script de bash que trabaja con archivos y carpetas de la carpeta de la tarea "
            "(con nombres con espacios); la prueba lo ejecuta y mira cómo quedan los archivos",
    "clase": "escribir una clase de Python con varios métodos y guardar/cargar su estado en un archivo JSON",
}

ENFOQUES = [
    "ordenar por varios criterios", "agrupar y sumar", "validar datos de entrada", "buscar por texto",
    "detectar duplicados", "convertir de un formato a otro", "filtrar por un rango", "fusionar dos fuentes",
    "calcular medias y extremos", "paginar o trocear resultados", "deshacer la última operación",
    "calcular con fechas u horas", "contar apariciones", "aplicar tarifas por tramos", "detectar conflictos o solapes",
    "generar un informe con formato fijo", "normalizar texto (mayúsculas, tildes, espacios)", "repartir a partes iguales con resto",
    "llevar un historial", "comparar dos estados y listar diferencias",
]

INSTRUCCIONES = """Inventa UNA tarea de programación para entrenar a un asistente que programa en Linux.

Tema: {dominio}.
Tipo: {tipo}.
Dificultad: {dificultad}.
Operación principal: {enfoque}.

Responde SOLO con estas secciones, en este orden, cada una empezando por su marca en una línea propia:

===PETICION===
Lo que escribe una persona (en español, natural, 1-4 frases). La carpeta de trabajo se escribe {{W}}
(por ejemplo «crea {{W}}/reservas.py…»). Debe decir todo lo que la prueba va a comprobar: nombres de
archivos, de funciones y de argumentos, formato exacto de la salida y reglas. Puede dar un ejemplo,
pero la prueba debe usar datos distintos del ejemplo. No menciones pruebas, semillas ni estas
instrucciones. Si la tarea es arreglar o depurar, cuenta solo lo que la persona ve (qué hizo y qué
salió mal), NUNCA la causa ni la línea del fallo.
===INICIAL nombre_de_archivo===
(cero o más secciones así: archivos que ya existen antes de empezar, con su contenido completo)
===SOLUCION nombre_de_archivo===
(una o más secciones: el contenido completo y correcto de cada archivo creado o cambiado)
===PRUEBA===
Un programa de Python que comprueba la solución desde la carpeta de trabajo (el directorio actual) con
assert. Puede importar los módulos o ejecutarlos con subprocess (python3 / bash, y input= para stdin).
No uses red ni rutas fuera de la carpeta. Si va bien, termina sin error; si no, falla con un assert
que explique qué esperaba. Usa datos distintos de los de la petición. Empieza con todos los import
que uses. Ejecuta los programas tal como están en el directorio actual (no los copies a otra carpeta);
si necesitas archivos de datos de prueba, créalos en el directorio actual con otro nombre y pásalos
por argumento, o guarda y restaura el original. Comprueba returncode y la salida exacta que pide la
petición. No captures excepciones para esconder fallos.
===FIN===
"""


def chat(base_url: str, model: str, prompt: str, temperature: float, timeout: int = 600) -> str:
    return chat_messages(base_url, model, [{"role": "user", "content": prompt}], temperature, timeout)


def chat_messages(base_url: str, model: str, messages: list, temperature: float, timeout: int = 600) -> str:
    body = json.dumps({"model": model, "messages": messages,
                       "temperature": temperature, "max_tokens": 6000,
                       "chat_template_kwargs": {"enable_thinking": False}}).encode()
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"] or ""


_SECTION = re.compile(r"^===(PETICION|INICIAL|SOLUCION|PRUEBA|FIN)\b[ \t]*([^\n=]*?)[ \t]*=*[ \t]*$", re.M)


def parse(text: str) -> dict | None:
    text = re.sub(r"^```\w*\n|\n```\s*$", "", text.strip())
    marks = list(_SECTION.finditer(text))
    if not marks:
        return None
    out = {"prompt": "", "files": {}, "solution": {}, "test": ""}
    for i, m in enumerate(marks):
        kind, name = m.group(1), m.group(2).strip().strip("`")
        body = text[m.end() + 1: marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        body = re.sub(r"^```\w*\n", "", body.strip("\n"))
        body = re.sub(r"\n```\s*$", "", body) + "\n"
        if kind == "PETICION":
            out["prompt"] = body.strip()
        elif kind in ("INICIAL", "SOLUCION"):
            if not name or "/" in name or name.startswith(".") or len(name) > 60:
                return None
            out["files" if kind == "INICIAL" else "solution"][name] = body
        elif kind == "PRUEBA":
            out["test"] = body
    if not out["prompt"] or not out["solution"] or not out["test"] or "{W}" not in out["prompt"]:
        return None
    return out


def _run_test(task: dict, with_solution: bool, workroot: str) -> tuple[bool, str]:
    W = tempfile.mkdtemp(prefix="gen-", dir=workroot)
    try:
        for name, body in task["files"].items():
            with open(os.path.join(W, name), "w") as f:
                f.write(body)
        if with_solution:
            for name, body in task["solution"].items():
                with open(os.path.join(W, name), "w") as f:
                    f.write(body)
        with open(os.path.join(W, ".prueba_oculta.py"), "w") as f:
            f.write(task["test"])
        code, out, err = sandbox_run("python3 .prueba_oculta.py", W, W, 60)
        tail = (err.strip() or out.strip()).splitlines()
        return code == 0, (tail[-1][:200] if tail else "")
    finally:
        shutil.rmtree(W, ignore_errors=True)


# Nombres de las tareas de reserva (bench/tasks_reserva.py): una tarea generada que se les
# parezca contaminaría la medida del modelo afinado.
RESERVA = re.compile(r"romanos?\.py|a_romano|de_romano|anagramas?\.py|departamentos\.py|stock\.py|renombra\.sh|"
                     r"banco\.py|fechas\.py|dias_entre|matriz\.py|transponer|contar\.py|prioridad\.py|nif\.py|"
                     r"es_valido\(nif|config\.py|temperatura\.py|tabla\.(py|html)|biblioteca|catalogo", re.I)


def validate(task: dict, workroot: str) -> str:
    """'' si la tarea vale; si no, el motivo."""
    names = " ".join([task["prompt"], *task["files"], *task["solution"]])
    if RESERVA.search(names):
        return "se parece a una tarea de reserva: " + RESERVA.search(names).group(0)
    if len(task["prompt"]) > 900:
        return "petición demasiado larga"
    if re.search(r"semilla|prueba oculta|===", task["prompt"], re.I):
        return "la petición habla de la generación"
    if any(n.startswith("test_") for n in task["solution"]) and task["kind"] != "pruebas":
        return "la solución son pruebas"
    if task["kind"] == "pruebas" and not any(n.startswith("test_") for n in task["files"]):
        return "tipo pruebas sin archivo de pruebas de partida"
    if task["kind"] in ("arreglar", "depurar", "ampliar") and not task["files"]:
        return "tipo que cambia un archivo sin archivo de partida"
    ok, why = _run_test(task, True, workroot)
    if not ok:
        return "la referencia no pasa: " + why
    ok, _ = _run_test(task, False, workroot)
    if ok:
        return "la prueba pasa sin solución"
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=600, help="intentos de generación")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    cfg = config_mod.load()
    llm = cfg.section("llm")
    base_url, model = llm["base_url"], llm.get("code_model") or llm["model"]
    workroot = os.path.expanduser("~/nodiss-train/v2/tmp")
    os.makedirs(workroot, exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    rejected_path = args.out.replace(".jsonl", "") + "-rechazadas.jsonl"
    done = set()
    for path in (args.out, rejected_path):
        if os.path.exists(path):
            for line in open(path):
                try:
                    done.add(json.loads(line)["key"])
                except (ValueError, KeyError):
                    pass
    rng = random.Random(args.seed)
    combos = [(d, k, dif, s) for s in range(3) for d in DOMINIOS for k in TIPOS for dif in ("normal", "difícil")]
    rng.shuffle(combos)
    kept = sum(1 for _ in open(args.out)) if os.path.exists(args.out) else 0
    tried = 0
    for dominio, kind, dif, s in combos:
        if tried >= args.n:
            break
        key = hashlib.sha1(f"{dominio}|{kind}|{dif}|{s}".encode()).hexdigest()[:12]
        if key in done:
            continue
        tried += 1
        prompt = INSTRUCCIONES.format(dominio=dominio, tipo=TIPOS[kind], dificultad=dif, enfoque=rng.choice(ENFOQUES))
        t0 = time.time()
        try:
            text = chat(base_url, model, prompt, temperature=0.8)
        except Exception as e:                          # noqa: BLE001
            print(f"[{tried}] error del modelo: {e}", flush=True)
            time.sleep(5)
            continue
        task = parse(text)
        why = "no se pudo leer la respuesta" if task is None else ""
        if task:
            task.update(key=key, kind=kind, domain=dominio, difficulty=dif)
            why = validate(task, workroot)
        if task and why.startswith(("la referencia no pasa", "la prueba pasa sin")):
            # Una ronda de reparación: el fallo suele estar en la prueba (rutas, formato).
            fix = (f"Al validar tu tarea: {why}.\nLa prueba se ejecuta en la carpeta de trabajo con los archivos "
                   "INICIAL y SOLUCION ya escritos, y debe fallar si solo están los INICIAL. Corrige lo que "
                   "esté mal (la solución o la prueba) y responde otra vez con TODAS las secciones completas.")
            try:
                text2 = chat_messages(base_url, model, [
                    {"role": "user", "content": prompt}, {"role": "assistant", "content": text},
                    {"role": "user", "content": fix}], temperature=0.4)
                task2 = parse(text2)
            except Exception:                           # noqa: BLE001
                task2 = None
            if task2:
                task2.update(key=key, kind=kind, domain=dominio, difficulty=dif, repaired=True)
                why2 = validate(task2, workroot)
                if not why2:
                    task, why = task2, ""
        rec = task or {"key": key}
        rec["key"] = key
        if why:
            rec["rechazo"] = why
            with open(rejected_path, "a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        else:
            kept += 1
            with open(args.out, "a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"[{tried}] {kind:11} {dif:7} {time.time() - t0:5.0f}s  "
              f"{'OK' if not why else why[:70]}  (válidas: {kept})", flush=True)


if __name__ == "__main__":
    main()
