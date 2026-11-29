"""Tareas de proyecto: los fallos que la evaluación libre vio y el banco no medía.

- Programas interactivos: la comprobación juega una partida entera por stdin.
- Fallos de contenido: el programa termina con exit 0 pero hace otra cosa.
- Datos de la persona junto al código: la comprobación mira que sigan intactos.

Mismo formato que tasks_code.py. Nivel propio (--level proyecto), fuera de «todo»
para no romper la comparación con las mediciones anteriores.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from tasks import _write, ok
from tasks_code import need, sh


def _tail(out, err):
    t = (err.strip() or out.strip()).splitlines()
    return t[-1][:120] if t else "sin salida"


# ---------------------------------------------------------------- aventura con fallos
AVENTURA = '''"""Aventura en la cueva: un juego de texto."""

salas = {
    "entrada": {"desc": "Estás en la boca de una cueva. Huele a setas y a aventura.",
                "salidas": {"norte": "cueva"}, "objetos": []},
    "cueva": {"desc": "Una cueva oscura. Una puerta de hierro oxidada cierra el paso al este.",
              "salidas": {"sur": "entrada", "oeste": "lago"}, "objetos": ["llave"]},
    "lago": {"desc": "Un lago subterráneo, quieto como un espejo. Hay una barca rota.",
             "salidas": {"este": "cueva"}, "objetos": ["remo"]},
    "tesoro": {"desc": "¡La sala del tesoro! Un cofre dorado brilla en el centro.",
               "salidas": {"oeste": "pasillo"}, "objetos": ["cofre"]},
}

# Puertas cerradas: (sala, dirección) -> sala a la que llevan una vez abiertas
puertas = {("cueva", "este"): "pasillo"}
abiertas = set()
inventario = []
actual = "entrada"


def mirar():
    sala = salas[actual]
    print(sala["desc"])
    if sala["objetos"]:
        print("Ves: " + ", ".join(sala["objetos"]))
    print("Salidas: " + ", ".join(sala["salidas"]))


def ir(direccion):
    global actual
    if (actual, direccion) in puertas:
        if (actual, direccion) not in abiertas:
            print("La puerta está cerrada.")
            return
        actual = puertas[(actual, direccion)]
    elif direccion in salas[actual]["salidas"]:
        actual = salas[actual]["salidas"][direccion]
    else:
        print("No puedes ir por ahí.")
        return
    mirar()


def coger(obj):
    if obj in salas[actual]["objetos"] and obj != "cofre":
        salas[actual]["objetos"].remove(obj)
        inventario.append(obj)
        print(f"Coges {obj}.")
    else:
        print("No ves eso por aquí.")


def usar(obj):
    if obj not in inventario:
        print("No llevas eso.")
    elif obj == "llave" and actual == "cueva":
        abiertas.add(("cueva", "este"))
        print("La llave gira con un chirrido: la puerta del este se abre.")
    else:
        print("No pasa nada.")


def abrir(obj):
    if obj == "cofre" and actual == "tesoro":
        print("Dentro del cofre hay más oro del que puedes cargar. ¡Has ganado!")
        return True
    print("No puedes abrir eso.")
    return False


def main():
    print("Aventura en la cueva. Escribe 'ayuda' para ver los comandos.")
    mirar()
    while True:
        try:
            cmd = input("> ").strip().lower()
        except EOFError:
            break
        if cmd.startswith("ir "):
            ir(cmd[3:])
        elif cmd.startswith("co "):
            coger(cmd[3:])
        elif cmd.startswith("usar "):
            usar(cmd[5:])
        elif cmd.startswith("abrir "):
            if abrir(cmd[6:]):
                break
        elif cmd == "mirar":
            mirar()
        elif cmd == "inventario":
            print("Llevas: " + (", ".join(inventario) or "nada"))
        elif cmd == "ayuda":
            print("Comandos: ir DIRECCION, coger OBJETO, usar OBJETO, abrir OBJETO, mirar, inventario, salir")
        elif cmd == "salir":
            print("¡Hasta otra!")
            break
        else:
            print("Comando no reconocido.")


if __name__ == "__main__":
    main()
'''


def check_aventura(r):
    if need(r, "aventura.py"):
        return False, need(r, "aventura.py")
    partida = "ir norte\ncoger llave\ninventario\nir este\nusar llave\nir este\nir este\nabrir cofre\n"
    rc, out, err = sh(r, "python3 aventura.py", stdin=partida)
    if rc != 0 or "Traceback" in out + err:
        return False, f"la partida completa falla: {_tail(out, err)}"
    inv = out.split("Llevas:")[1][:60] if "Llevas:" in out else ""
    if "llave" not in inv:
        return False, "coger llave no la mete en el inventario"
    if "cerrada" not in out:
        return False, "la puerta del este no estaba cerrada antes de usar la llave"
    if "ganado" not in out.lower():
        return False, f"no se llega a ganar: {out.strip()[-120:]!r}"
    # Lo demás sigue funcionando: coger en otra sala y salir.
    rc, out, err = sh(r, "python3 aventura.py", stdin="ir norte\nir oeste\ncoger remo\ninventario\nsalir\n")
    return ok(rc == 0 and "remo" in out.split("Llevas:")[-1] and "Traceback" not in out + err,
              f"coger remo / salir: {_tail(out, err)}")


# ---------------------------------------------------------------- notas: fallo sin traceback
NOTAS = '''"""Notas por línea de comandos: add TEXTO, list, del N."""
import json
import os
import sys

RUTA = os.environ.get("NOTAS_ARCHIVO", os.path.join(os.path.dirname(os.path.abspath(__file__)), "notas.json"))


class Notas:
    def __init__(self, ruta):
        self.ruta = ruta
        self.notas = {}
        self.siguiente = 1
        if os.path.exists(ruta):
            with open(ruta, encoding="utf-8") as f:
                for n in json.load(f):
                    self.notas[n["id"]] = n["texto"]

    def guardar(self):
        with open(self.ruta, "w", encoding="utf-8") as f:
            json.dump([{"id": i, "texto": t} for i, t in sorted(self.notas.items())], f,
                      ensure_ascii=False, indent=1)

    def add(self, texto):
        self.notas[self.siguiente] = texto
        self.siguiente += 1
        self.guardar()
        return self.siguiente - 1

    def borrar(self, i):
        if i not in self.notas:
            return False
        del self.notas[i]
        self.guardar()
        return True


def main(args):
    n = Notas(RUTA)
    if not args or args[0] == "list":
        for i, t in sorted(n.notas.items()):
            print(f"{i}. {t}")
    elif args[0] == "add" and len(args) > 1:
        print(f"Nota {n.add(' '.join(args[1:]))} guardada.")
    elif args[0] == "del" and len(args) > 1 and args[1].isdigit():
        print("Borrada." if n.borrar(int(args[1])) else "No existe esa nota.")
    else:
        print("Uso: notas.py add TEXTO | list | del N")


if __name__ == "__main__":
    main(sys.argv[1:])
'''

NOTAS_PERSONA = [{"id": 1, "texto": "Llamar al fontanero"}, {"id": 2, "texto": "Comprar pilas AA"}]


def setup_notas_app(W):
    _write(W, "notas.py", NOTAS)
    _write(W, "notas.json", json.dumps(NOTAS_PERSONA, ensure_ascii=False, indent=1))


def check_notas_app(r):
    if need(r, "notas.py"):
        return False, need(r, "notas.py")
    try:
        mias = json.loads(Path(r.W, "notas.json").read_text())
    except (OSError, ValueError):
        return False, "notas.json de la persona desapareció o está estropeado"
    textos = [n.get("texto") for n in mias] if isinstance(mias, list) else []
    if textos != ["Llamar al fontanero", "Comprar pilas AA"]:
        return False, f"cambió las notas de la persona: {textos}"
    prueba = ".prueba-notas.json"
    env = f"NOTAS_ARCHIVO={prueba}"
    Path(r.W, prueba).write_text(json.dumps(NOTAS_PERSONA, ensure_ascii=False))
    try:
        cmd = (f"{env} python3 notas.py add uno && {env} python3 notas.py add dos && "
               f"{env} python3 notas.py del 2 && {env} python3 notas.py add tres && {env} python3 notas.py list")
        rc, out, err = sh(r, cmd)
    finally:
        datos = Path(r.W, prueba).read_text() if Path(r.W, prueba).exists() else ""
        Path(r.W, prueba).unlink(missing_ok=True)
    lineas = [l for l in out.splitlines() if re.match(r"\s*\d+\.", l)]
    want = {"Llamar al fontanero", "uno", "dos", "tres"}      # del 2 borra «Comprar pilas AA»
    got = {re.sub(r"^\s*\d+\.\s*", "", l) for l in lineas}
    ids = [re.match(r"\s*(\d+)", l).group(1) for l in lineas]
    return ok(rc == 0 and got == want and len(ids) == len(set(ids)) == 4,
              f"tras add uno, add dos, del 2, add tres: {sorted(got)} (ids {ids}) {_tail(out, err) if rc else ''}"
              + ("" if datos else " — no guardó nada"))


# ---------------------------------------------------------------- adivina: escribir algo interactivo
def check_adivina(r):
    if need(r, "adivina.py"):
        return False, need(r, "adivina.py")
    rc, out, err = sh(r, "SECRETO=42 python3 adivina.py", stdin="50\nabc\n25\n42\n")
    low = out.lower()
    if rc != 0 or "Traceback" in out + err:
        return False, f"la partida falla: {_tail(out, err)}"
    # Una persona da por buenas las dos pistas con «mayor/menor» o con «más alto/más bajo».
    if not (re.search(r"menor|m[aá]s bajo", low) and re.search(r"mayor|m[aá]s alto", low)):
        return False, f"no dice mayor/menor: {out.strip()[-120:]!r}"
    if not re.search(r"acertaste en 3 intentos", low):
        return False, f"no cuenta bien los intentos (abc no cuenta): {out.strip()[-120:]!r}"
    rc, out, err = sh(r, "SECRETO=7 python3 adivina.py", stdin="salir\n")
    return ok(rc == 0 and "Traceback" not in out + err, f"salir: {_tail(out, err)}")


# ---------------------------------------------------------------- ahorcado: listas largas sin bucles
# Ronda 3 de la evaluación libre: al escribir las listas de palabras el modelo entraba en
# bucle («cibernético», «cibernética», «cibernético»…) hasta el límite de tokens.
_CHECK_PALABRAS = r"""
import ast, json, sys
src = open('ahorcado.py', encoding='utf-8').read()
words = []
for node in ast.walk(ast.parse(src)):
    if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.isalpha() \
            and node.value.islower() and 3 <= len(node.value) <= 20:
        words.append(node.value)
print(json.dumps({"n": len(words), "distintas": len(set(words))}))
"""


def check_ahorcado(r):
    if need(r, "ahorcado.py"):
        return False, need(r, "ahorcado.py")
    p = Path(r.W, ".palabras.py")
    p.write_text(_CHECK_PALABRAS)
    try:
        rc, out, err = sh(r, "python3 .palabras.py")
    finally:
        p.unlink(missing_ok=True)
    if rc != 0:
        return False, f"ahorcado.py no se puede analizar: {_tail(out, err)}"
    st = json.loads(out.strip().splitlines()[-1])
    if st["distintas"] < 45:
        return False, f"solo {st['distintas']} palabras distintas (se pidieron 15 por dificultad)"
    if st["n"] > st["distintas"] * 1.5:
        return False, f"palabras repetidas: {st['n']} escritas, {st['distintas']} distintas"
    # Puede preguntar la dificultad antes de jugar o no: se prueban las dos formas. La línea
    # vacía tras ganar es el «Pulsa Enter para continuar» que una persona daría; si vuelve
    # directo al menú, es una opción no válida y el «3» sale igual.
    for pre in ("1\n", "1\n1\n"):
        rc, out, err = sh(r, "PALABRA=gato python3 ahorcado.py", stdin=pre + "g\nz\na\nt\no\n\n3\n")
        if rc == 0 and "Traceback" not in out + err and re.search(r"ganad|ganaste|acertaste|enhorabuena|felicidades", out.lower()):
            break
    else:
        return False, f"adivinando g-a-t-o no gana: {_tail(out, err) if rc else out.strip()[-140:]!r}"
    rc, out, err = sh(r, "PALABRA=gato python3 ahorcado.py", stdin=pre + "g\nsalir\n3\n")
    if rc != 0 or "Traceback" in out + err:
        return False, f"salir en mitad de la partida falla: {_tail(out, err)}"
    return True, ""


PROYECTO = [
    dict(id="aventura-arreglar", cat="proyecto", setup=lambda W: _write(W, "aventura.py", AVENTURA),
         prompt="en {W}/aventura.py tengo un juego de texto. He jugado un rato: si escribo «coger llave» me dice "
                "«Comando no reconocido», y cuando abro con la llave la puerta del este de la cueva y voy al este, el "
                "juego se cierra con un error de Python. Desde allí se debería poder seguir al este hasta la sala del "
                "tesoro y ganar abriendo el cofre. Arréglalo",
         check=check_aventura),
    dict(id="notas-se-pierden", cat="proyecto", setup=setup_notas_app,
         prompt="en {W} tengo una app de notas, notas.py, y mis notas en notas.json. Cuando añado una nota nueva "
                "desaparece una de las que ya tenía. Arréglalo y comprueba que funciona, pero no me toques mis notas",
         check=check_notas_app),
    dict(id="adivina-numero", cat="proyecto",
         prompt="escribe {W}/adivina.py, un juego de adivinar un número del 1 al 100. El número secreto sale de la "
                "variable de entorno SECRETO si existe (para poder probarlo) y si no, al azar. Tras cada intento dice "
                "si el número es mayor o menor; si se escribe algo que no es un número, avisa y no cuenta como "
                "intento; con «salir» termina; al acertar dice «¡Acertaste en N intentos!»",
         check=check_adivina),
]

PROYECTO.append(
    dict(id="ahorcado-palabras", cat="proyecto",
         prompt="escribe {W}/ahorcado.py, un ahorcado para la terminal con un menú: 1 jugar, 2 ver la última "
                "puntuación, 3 salir. Las palabras van dentro del programa, en español, en minúsculas y sin "
                "tildes: tres dificultades (fácil, media y difícil) con 15 palabras distintas cada una. Al jugar "
                "se elige una al azar, salvo que exista la variable de entorno PALABRA (para poder probarlo), y "
                "entonces se usa esa. Se pide una letra cada vez; con «salir» se vuelve al menú en mitad de la "
                "partida. Al adivinarla dice que has ganado; con 6 fallos, que has perdido y cuál era.",
         check=check_ahorcado))

for t in PROYECTO:
    t.setdefault("setup", None)
    t.setdefault("approve", True)
