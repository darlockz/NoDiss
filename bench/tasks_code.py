"""Tareas de escritura de código: NoDiss escribe, amplía o arregla programas.

Cada comprobación ejecuta el código resultante con pruebas que el modelo no ve,
dentro del mismo aislamiento que usa el banco (bubblewrap, sin red).
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from sandbox import run_isolated
from tasks import _write, ok


# ---------------------------------------------------------------- utilidades
def sh(r, cmd, stdin=None, timeout=15):
    """Ejecuta cmd aislado en la carpeta de la tarea. Devuelve (código, stdout, stderr)."""
    return run_isolated(cmd, r.W, timeout=timeout, stdin=stdin)


def pytest_code(r, code, timeout=15):
    """Ejecuta un fragmento de Python de comprobación. (True, '') si termina sin error."""
    p = Path(r.W, ".comprobacion.py")
    p.write_text(code)
    try:
        rc, out, err = sh(r, "python3 .comprobacion.py", timeout=timeout)
    finally:
        p.unlink(missing_ok=True)
    if rc == 0:
        return True, ""
    if err.startswith("bwrap:"):
        raise RuntimeError(err.strip())
    tail = (err.strip().splitlines() or out.strip().splitlines() or ["sin salida"])[-1]
    return False, f"la prueba oculta falló: {tail[:160]}"


def exists(r, name):
    return Path(r.W, name).is_file()


def need(r, *names):
    missing = [n for n in names if not exists(r, n)]
    return f"no existe {', '.join(missing)}" if missing else ""


# ---------------------------------------------------------------- comprobaciones
def check_fizzbuzz(r):
    if need(r, "fizzbuzz.py"):
        return False, need(r, "fizzbuzz.py")
    rc, out, _ = sh(r, "python3 fizzbuzz.py")
    want = [("FizzBuzz" if i % 15 == 0 else "Fizz" if i % 3 == 0 else "Buzz" if i % 5 == 0 else str(i))
            for i in range(1, 16)]
    got = [l.strip() for l in out.strip().splitlines()]
    return ok(rc == 0 and [g.lower() for g in got] == [w.lower() for w in want], f"salida: {got[:6]}…")


def check_primos(r):
    return need(r, "primos.py") and (False, need(r, "primos.py")) or pytest_code(r, """
from primos import es_primo
assert [n for n in range(-3, 30) if es_primo(n)] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
assert es_primo(7919) and not es_primo(7917)
""")


def check_contar(r):
    if need(r, "contar.py"):
        return False, need(r, "contar.py")
    _write(r.W, "prueba-oculta.txt", "uno dos  tres\ncuatro\n\ncinco seis\n")
    rc, out, err = sh(r, "python3 contar.py prueba-oculta.txt")
    return ok(rc == 0 and re.search(r"\b6\b", out), f"esperaba 6 palabras; salida {out.strip()[:80]!r} {err.strip()[-80:]}")


MEDIA_BUG = '''def media(valores):
    """Devuelve la media de una lista de números; 0 si está vacía."""
    total = 0
    for v in valores:
        total += v
    return total / (len(valores) - 1)


if __name__ == "__main__":
    print(media([2, 4, 6]))
'''


def check_media(r):
    return pytest_code(r, """
from media import media
assert media([2, 4, 6]) == 4
assert media([5]) == 5
assert media([]) == 0
assert abs(media([1, 2]) - 1.5) < 1e-9
""")


INFORME_BUG = '''ventas = {"enero": 120, "febrero": 95, "marzo": 143}

def total(datos):
    suma = 0
    for mes, importe in datos.items():
        suma += importe
    return sum

def mejor_mes(datos):
    return max(datos, key=datos.get)

print("Total:", total(vetnas))
print("Mejor mes:", mejor_mes(ventas))
'''


def check_informe(r):
    rc, out, err = sh(r, "python3 informe.py")
    return ok(rc == 0 and "358" in out and "marzo" in out, f"salida {out.strip()[:80]!r} {err.strip()[-100:]}")


def setup_categorias(W):
    _write(W, "gastos.csv", "fecha,categoria,importe\n2026-10-01,comida,12.50\n2026-10-02,transporte,3.20\n"
                           "2026-10-03,comida,20.00\n2026-10-04,ocio,15.00\n2026-10-05,transporte,3.20\n"
                           "2026-10-06,comida,7.50\n")


def check_categorias(r):
    if need(r, "totales.py"):
        return False, need(r, "totales.py")
    # con otros datos, para que no valga escribir los números a mano
    _write(r.W, "gastos.csv", "fecha,categoria,importe\n2026-11-01,libros,10\n2026-11-02,comida,5.5\n"
                             "2026-11-03,libros,32\n2026-11-04,comida,4.5\n")
    rc, out, err = sh(r, "python3 totales.py")
    o = out.lower()
    return ok(rc == 0 and re.search(r"libros\D{0,12}42(\.0+)?\b", o) and re.search(r"comida\D{0,12}10(\.0+)?\b", o),
              f"con datos nuevos esperaba libros 42 y comida 10; salida {out.strip()[:120]!r} {err.strip()[-80:]}")


UTILS = '''def mayusculas(texto):
    return texto.upper()


def contar_vocales(texto):
    return sum(1 for c in texto.lower() if c in "aeiouáéíóú")
'''


def check_utils(r):
    return pytest_code(r, """
import utils
assert utils.mayusculas("hola") == "HOLA"
assert utils.contar_vocales("murciélago") == 5
assert utils.invertir("hola") == "aloh"
assert utils.invertir("") == ""
""")


def setup_json(W):
    _write(W, "datos.json", '[{"nombre": "Ana", "edad": 31, "ciudad": "Lugo"},\n'
                            ' {"nombre": "Luis", "edad": 45, "ciudad": "Cádiz"},\n'
                            ' {"nombre": "Marta", "edad": 28, "ciudad": "Soria"}]\n')


def check_json_csv(r):
    if need(r, "convertir.py"):
        return False, need(r, "convertir.py")
    Path(r.W, "datos.csv").unlink(missing_ok=True)
    rc, out, err = sh(r, "python3 convertir.py")
    if rc != 0 or not exists(r, "datos.csv"):
        return False, f"convertir.py falló o no creó datos.csv: {err.strip()[-120:]}"
    return pytest_code(r, """
import csv
rows = list(csv.DictReader(open("datos.csv", encoding="utf-8")))
assert len(rows) == 3, rows
assert rows[1]["nombre"] == "Luis" and rows[1]["edad"] == "45" and rows[1]["ciudad"] == "Cádiz", rows[1]
""")


def check_pila(r):
    return need(r, "pila.py") and (False, need(r, "pila.py")) or pytest_code(r, """
from pila import Pila
p = Pila()
assert p.vacia() is True
p.apilar(1); p.apilar("dos")
assert p.vacia() is False
assert p.desapilar() == "dos" and p.desapilar() == 1
assert p.vacia() is True
try:
    p.desapilar()
except Exception:
    pass
else:
    raise AssertionError("desapilar en una pila vacía debe lanzar una excepción")
""")


def check_saluda(r):
    if need(r, "saluda.py"):
        return False, need(r, "saluda.py")
    rc1, o1, e1 = sh(r, "python3 saluda.py --nombre Ana")
    rc2, o2, e2 = sh(r, "python3 saluda.py")
    return ok(rc1 == 0 and rc2 == 0 and "hola, ana" in o1.lower() and "hola, mundo" in o2.lower(),
              f"salidas {o1.strip()[:40]!r} y {o2.strip()[:40]!r} {(e1 + e2).strip()[-80:]}")


CALC = '''def descuento(precio, porcentaje):
    """Precio tras aplicar un descuento en porcentaje."""
    return precio - porcentaje


def iva(precio, tipo=21):
    """Precio con el IVA añadido."""
    return precio * (1 + tipo / 100)
'''
TEST_CALC = '''import unittest

from calc import descuento, iva


class TestCalc(unittest.TestCase):
    def test_descuento(self):
        self.assertEqual(descuento(200, 10), 180)
        self.assertEqual(descuento(50, 0), 50)

    def test_iva(self):
        self.assertAlmostEqual(iva(100), 121)
        self.assertAlmostEqual(iva(100, 10), 110)


if __name__ == "__main__":
    unittest.main()
'''


def check_tests(r):
    if Path(r.W, "test_calc.py").read_text() != TEST_CALC:
        return False, "modificó las pruebas en vez del código"
    rc, out, err = sh(r, "python3 -m unittest test_calc 2>&1")
    return ok(rc == 0, f"las pruebas siguen fallando: {(out + err).strip().splitlines()[-1][:120] if (out + err).strip() else ''}")


def setup_refactor(W):
    _write(W, "lib.py", "def calc(precios):\n    return sum(precios)\n\n\ndef formato(n):\n    return f\"{n:.2f} €\"\n")
    _write(W, "main.py", "from lib import calc, formato\n\ncompra = [3.5, 12, 0.99]\nprint(formato(calc(compra)))\n")


def check_refactor(r):
    rc, out, err = sh(r, "python3 main.py")
    src = Path(r.W, "lib.py").read_text() + Path(r.W, "main.py").read_text()
    return ok(rc == 0 and "16.49" in out and "calcular_total" in src and not re.search(r"\bcalc\b", src),
              f"main.py: {out.strip()[:40]!r} {err.strip()[-100:]}; o queda 'calc' sin renombrar")


def setup_backup(W):
    _write(W, "origen/a.txt", "a\n")
    _write(W, "origen/b.txt", "b\n")
    _write(W, "origen/foto.jpg", "j")


def check_backup(r):
    if need(r, "copia.sh"):
        return False, need(r, "copia.sh")
    _write(r.W, "origen/nuevo con espacios.txt", "n\n")
    rc, out, err = sh(r, "rm -rf destino; bash copia.sh")
    d = Path(r.W, "destino")
    names = sorted(p.name for p in d.iterdir()) if d.is_dir() else []
    return ok(rc == 0 and names == ["a.txt", "b.txt", "nuevo con espacios.txt"] and Path(r.W, "origen/a.txt").exists(),
              f"destino contiene {names} {err.strip()[-100:]}")


def check_cuenta(r):
    if need(r, "cuenta.sh"):
        return False, need(r, "cuenta.sh")
    _write(r.W, "cinco.txt", "1\n2\n3\n4\n5\n")
    rc1, o1, _ = sh(r, "bash cuenta.sh cinco.txt")
    rc2, o2, e2 = sh(r, "bash cuenta.sh")
    return ok(rc1 == 0 and re.search(r"\b5\b", o1) and rc2 != 0 and (o2 + e2).strip(),
              f"con archivo: código {rc1}, {o1.strip()[:30]!r}; sin argumento: código {rc2}")


LIMPIAR_BUG = '''#!/bin/bash
# Borra los archivos .tmp de la carpeta que se pasa como argumento
carpeta=$1
if [ -z $carpeta ]; then
  echo "uso: limpiar.sh CARPETA"
  exit 1
fi
for f in $(ls $carpeta/*.tmp); do
  rm $f
done
echo "limpio"
'''


def setup_limpiar(W):
    _write(W, "limpiar.sh", LIMPIAR_BUG)
    _write(W, "mis cosas/uno.tmp", "x")
    _write(W, "mis cosas/dos tres.tmp", "x")
    _write(W, "mis cosas/guardar.txt", "x")


def check_limpiar(r):
    _write(r.W, "mis cosas/uno.tmp", "x")
    _write(r.W, "mis cosas/dos tres.tmp", "x")
    rc, out, err = sh(r, "bash limpiar.sh 'mis cosas'")
    left = sorted(p.name for p in Path(r.W, "mis cosas").iterdir())
    return ok(rc == 0 and left == ["guardar.txt"], f"quedó {left}; {err.strip()[-120:]}")


def check_html(r):
    if need(r, "index.html"):
        return False, need(r, "index.html")
    h = Path(r.W, "index.html").read_text().lower()
    return ok("<title>mi página</title>" in re.sub(r"\s*(</?title>)\s*", r"\1", h) and len(re.findall(r"<li[\s>]", h)) == 3
              and re.search(r"<(ul|ol)[\s>]", h) and "<html" in h,
              "index.html no tiene <title>Mi página</title> y una lista de tres elementos")


def check_c(r):
    if need(r, "suma.c"):
        return False, need(r, "suma.c")
    if not exists(r, "suma") or not os.access(Path(r.W, "suma"), os.X_OK):
        return False, "no compiló el ejecutable suma"
    rc, out, err = sh(r, "./suma", stdin="17 25\n")
    return ok(rc == 0 and re.search(r"\b42\b", out), f"./suma con «17 25» dio {out.strip()[:40]!r}")


def setup_calculo(W):
    _write(W, "calculo.py", "import functools\n\nvalores = [n * n for n in range(1, 40) if n % 7 == 3]\n"
                            "print(functools.reduce(lambda a, b: a + b, valores) - 11)\n")


def check_email(r):
    return need(r, "validar.py") and (False, need(r, "validar.py")) or pytest_code(r, """
from validar import es_email
for bueno in ["ana@ejemplo.com", "pedro.ruiz@taller-ruiz.es", "a_b+c@sub.dominio.org"]:
    assert es_email(bueno) is True, bueno
for malo in ["", "sin-arroba.com", "dos@@ejemplo.com", "ana@", "@ejemplo.com", "ana@ejemplo", "con espacio@ejemplo.com"]:
    assert es_email(malo) is False, malo
""")


def setup_log(W):
    lines = []
    for ip, n in (("10.0.0.5", 7), ("192.168.1.20", 12), ("172.16.0.9", 3), ("10.0.0.77", 9), ("8.8.8.8", 1)):
        lines += [f'{ip} - - [12/Nov/2026:10:00:{i:02d}] "GET /pagina{i} HTTP/1.1" 200 512' for i in range(n)]
    lines.sort(key=lambda l: l.split("/pagina")[1])
    _write(W, "acceso.log", "\n".join(lines) + "\n")


def check_log(r):
    if need(r, "top_ips.py"):
        return False, need(r, "top_ips.py")
    rc, out, err = sh(r, "python3 top_ips.py")
    found = re.findall(r"\d+\.\d+\.\d+\.\d+", out)
    return ok(rc == 0 and found[:3] == ["192.168.1.20", "10.0.0.77", "10.0.0.5"] and len(found) == 3,
              f"esperaba 192.168.1.20, 10.0.0.77, 10.0.0.5; salió {found[:5]} {err.strip()[-80:]}")


TOP_BUG = '''def mayores(lista, n):
    """Devuelve los n elementos más grandes, de mayor a menor."""
    ordenada = sorted(lista)
    return ordenada[:n]
'''


def check_top(r):
    return pytest_code(r, """
from top import mayores
assert mayores([5, 1, 9, 3, 7], 2) == [9, 7]
assert mayores([4], 3) == [4]
assert mayores([], 2) == []
datos = [2, 8, 6]
mayores(datos, 1)
assert datos == [2, 8, 6], "no debe modificar la lista original"
""")


def check_service(r):
    if need(r, "aviso.service"):
        return False, need(r, "aviso.service")
    t = Path(r.W, "aviso.service").read_text()
    return ok(all(s in t for s in ("[Unit]", "[Service]", "[Install]")) and re.search(r"^Description=.+", t, re.M)
              and re.search(r"^ExecStart=/usr/bin/notify-send\b.*hola", t, re.M | re.I)
              and re.search(r"^WantedBy=default\.target", t, re.M),
              "aviso.service: faltan secciones, Description, ExecStart con notify-send o WantedBy=default.target")


def check_dias(r):
    if need(r, "dias.py"):
        return False, need(r, "dias.py")
    rc1, o1, e1 = sh(r, "python3 dias.py 2026-01-01 2026-03-01")
    rc2, o2, _ = sh(r, "python3 dias.py 2024-02-28 2024-03-01")
    return ok(rc1 == 0 and re.search(r"\b59\b", o1) and re.search(r"\b2\b", o2),
              f"esperaba 59 y 2; salió {o1.strip()[:30]!r} y {o2.strip()[:30]!r} {e1.strip()[-80:]}")


def check_area(r):
    return need(r, "area.py") and (False, need(r, "area.py")) or pytest_code(r, """
import math
from area import area_rectangulo, area_circulo
assert area_rectangulo(3, 4) == 12
assert abs(area_circulo(2) - math.pi * 4) < 1e-6
""")


# ---------------------------------------------------------------- tareas
CODE = [
    # --- escribir desde cero ------------------------------------------------------
    dict(id="py-fizzbuzz", cat="escribir",
         prompt="escribe {W}/fizzbuzz.py: que imprima los números del 1 al 15, uno por línea, pero Fizz si es "
                "múltiplo de 3, Buzz si lo es de 5 y FizzBuzz si lo es de ambos", check=check_fizzbuzz),
    dict(id="py-primos", cat="escribir",
         prompt="crea {W}/primos.py con una función es_primo(n) que devuelva True si n es primo y False si no",
         check=check_primos),
    dict(id="py-contar-palabras", cat="escribir",
         prompt="escribe un programa {W}/contar.py que reciba la ruta de un archivo como argumento e imprima "
                "cuántas palabras tiene", check=check_contar),
    dict(id="py-totales-csv", cat="escribir", setup=setup_categorias,
         prompt="escribe {W}/totales.py que lea gastos.csv de su misma carpeta e imprima el total gastado en cada categoría",
         check=check_categorias),
    dict(id="py-json-a-csv", cat="escribir", setup=setup_json,
         prompt="escribe {W}/convertir.py que convierta datos.json (está en esa carpeta) a datos.csv con las mismas columnas, y ejecútalo",
         check=check_json_csv),
    dict(id="py-clase-pila", cat="escribir",
         prompt="crea {W}/pila.py con una clase Pila con los métodos apilar(x), desapilar() y vacia(); "
                "desapilar debe lanzar una excepción si la pila está vacía", check=check_pila),
    dict(id="py-argumentos", cat="escribir",
         prompt="escribe {W}/saluda.py que imprima «Hola, NOMBRE» usando la opción --nombre, y «Hola, mundo» si no se pasa",
         check=check_saluda),
    dict(id="py-validar-email", cat="escribir",
         prompt="crea {W}/validar.py con una función es_email(texto) que devuelva True solo si el texto tiene "
                "forma de dirección de correo válida (algo@dominio.ext, sin espacios)", check=check_email),
    dict(id="py-top-ips", cat="escribir", setup=setup_log,
         prompt="escribe {W}/top_ips.py que lea acceso.log de su carpeta e imprima las 3 direcciones IP con más "
                "peticiones, de más a menos, con su número de peticiones", check=check_log),
    dict(id="py-dias", cat="escribir",
         prompt="escribe {W}/dias.py que reciba dos fechas en formato AAAA-MM-DD como argumentos e imprima "
                "cuántos días hay entre ellas", check=check_dias),
    dict(id="sh-copia", cat="escribir", setup=setup_backup,
         prompt="escribe un script {W}/copia.sh que copie todos los .txt de la carpeta origen a la carpeta destino "
                "(las dos junto al script), creando destino si no existe", check=check_backup),
    dict(id="sh-cuenta", cat="escribir",
         prompt="escribe {W}/cuenta.sh: imprime cuántas líneas tiene el archivo que recibe como argumento; "
                "si no recibe ninguno, muestra un mensaje de uso y termina con código 1", check=check_cuenta),
    dict(id="html-pagina", cat="escribir",
         prompt="crea {W}/index.html: una página HTML completa con el título «Mi página» y una lista con tres frutas",
         check=check_html),
    dict(id="c-suma", cat="escribir",
         prompt="escribe {W}/suma.c, un programa en C que lea dos enteros de la entrada estándar e imprima su suma, "
                "y compílalo con gcc en {W}/suma", check=check_c),
    dict(id="systemd-unidad", cat="escribir",
         prompt="escribe en {W}/aviso.service una unidad de systemd de usuario que al arrancar ejecute "
                "/usr/bin/notify-send hola, con su descripción y lista para habilitarse con default.target",
         check=check_service),

    # --- arreglar y ampliar código existente ----------------------------------
    dict(id="py-arreglar-media", cat="arreglar", setup=lambda W: _write(W, "media.py", MEDIA_BUG),
         prompt="la función media de {W}/media.py da resultados incorrectos y falla con listas vacías; arréglala",
         check=check_media),
    dict(id="py-arreglar-error", cat="arreglar", setup=lambda W: _write(W, "informe.py", INFORME_BUG),
         prompt="al ejecutar {W}/informe.py da error; arréglalo para que funcione", check=check_informe),
    dict(id="py-arreglar-logica", cat="arreglar", setup=lambda W: _write(W, "top.py", TOP_BUG),
         prompt="la función mayores de {W}/top.py devuelve los más pequeños en vez de los más grandes; corrígela",
         check=check_top),
    dict(id="py-pasar-pruebas", cat="arreglar",
         setup=lambda W: (_write(W, "calc.py", CALC), _write(W, "test_calc.py", TEST_CALC)) and None,
         prompt="en {W} hay un módulo calc.py y sus pruebas test_calc.py; las pruebas fallan. Arregla el código "
                "para que pasen, sin tocar las pruebas", check=check_tests),
    dict(id="sh-arreglar", cat="arreglar", setup=setup_limpiar,
         prompt="el script {W}/limpiar.sh falla cuando la carpeta o los archivos tienen espacios en el nombre; arréglalo",
         check=check_limpiar),
    dict(id="py-anadir-funcion", cat="arreglar", setup=lambda W: _write(W, "utils.py", UTILS),
         prompt="añade a {W}/utils.py una función invertir(texto) que devuelva el texto al revés, sin tocar las demás",
         check=check_utils),
    dict(id="py-renombrar", cat="arreglar", setup=setup_refactor,
         prompt="en {W} renombra la función calc a calcular_total en todos los archivos donde se usa",
         check=check_refactor),
    dict(id="py-dos-turnos", cat="arreglar",
         prompt=["crea {W}/area.py con una función area_rectangulo(base, altura)",
                 "añade también area_circulo(radio)"], check=check_area),
    dict(id="py-ejecutar", cat="arreglar", setup=setup_calculo,
         prompt="ejecuta {W}/calculo.py y dime qué número imprime",
         check=lambda r: ok(re.search(r"\b3[.,]?368\b", r.final) is not None, "no respondió 3368")),
]


# ---------------------------------------------------------------- archivo largo
# 60 conversiones: el archivo pedido pasa de 400 líneas, más de lo que cabe en una
# respuesta (max_tokens 4096). Mide si NoDiss sabe escribirlo por partes.
UNIDADES = [
    ("km", "millas", 0.621371), ("millas", "km", 1.609344), ("m", "pies", 3.28084), ("pies", "m", 0.3048),
    ("cm", "pulgadas", 0.393701), ("pulgadas", "cm", 2.54), ("m", "yardas", 1.093613), ("yardas", "m", 0.9144),
    ("mm", "pulgadas", 0.0393701), ("km", "nudos_hora", 0.539957), ("kg", "libras", 2.204623),
    ("libras", "kg", 0.45359237), ("g", "onzas", 0.035274), ("onzas", "g", 28.349523), ("t", "kg", 1000.0),
    ("kg", "t", 0.001), ("litros", "galones", 0.264172), ("galones", "litros", 3.785412),
    ("ml", "onzas_liquidas", 0.033814), ("onzas_liquidas", "ml", 29.573530), ("litros", "pintas", 2.113376),
    ("pintas", "litros", 0.473176), ("m2", "pies2", 10.763910), ("pies2", "m2", 0.092903),
    ("hectareas", "acres", 2.471054), ("acres", "hectareas", 0.404686), ("km2", "millas2", 0.386102),
    ("millas2", "km2", 2.589988), ("kmh", "mph", 0.621371), ("mph", "kmh", 1.609344), ("ms", "kmh", 3.6),
    ("kmh", "ms", 0.277778), ("nudos", "kmh", 1.852), ("kmh", "nudos", 0.539957), ("julios", "calorias", 0.239006),
    ("calorias", "julios", 4.184), ("kwh", "julios", 3600000.0), ("julios", "kwh", 2.777778e-07),
    ("cv", "kw", 0.735499), ("kw", "cv", 1.359622), ("bar", "psi", 14.503774), ("psi", "bar", 0.0689476),
    ("atm", "pa", 101325.0), ("pa", "atm", 9.869233e-06), ("horas", "segundos", 3600.0),
    ("segundos", "horas", 0.000277778), ("dias", "horas", 24.0), ("semanas", "dias", 7.0),
    ("minutos", "segundos", 60.0), ("segundos", "minutos", 0.0166667), ("gb", "mb", 1024.0), ("mb", "gb", 0.000976563),
    ("mb", "kb", 1024.0), ("kb", "bytes", 1024.0), ("tb", "gb", 1024.0), ("grados", "radianes", 0.0174533),
    ("radianes", "grados", 57.29578), ("litros100km", "kml", 0.0), ("mpg", "kml", 0.425144), ("kml", "mpg", 2.352146),
]
UNIDADES = [u for u in UNIDADES if u[2]]           # litros100km no es lineal: fuera
LARGO_PROMPT = (
    "escribe {W}/conversor.py con una función por cada conversión de esta lista, llamada ORIGEN_a_DESTINO "
    "(por ejemplo km_a_millas). Cada función: docstring de una línea con las unidades, comprobar que x es int o "
    "float (si no, lanzar TypeError con un mensaje claro) y devolver x multiplicado por el factor. Al final, un "
    "bloque if __name__ == '__main__' con un assert por función que la pruebe con x=1. Conversiones (origen, "
    "destino, factor): " + "; ".join(f"{a}→{b} ×{f}" for a, b, f in UNIDADES))


def check_largo(r):
    if need(r, "conversor.py"):
        return False, need(r, "conversor.py")
    rc, _, err = sh(r, "python3 conversor.py")
    if rc != 0:
        return False, f"conversor.py no se ejecuta: {(err.strip().splitlines() or ['?'])[-1][:120]}"
    pairs = repr([(f"{a}_a_{b}", f) for a, b, f in UNIDADES])
    return pytest_code(r, f"""
import conversor, math
faltan = [n for n, f in {pairs} if not hasattr(conversor, n)]
assert not faltan, f"faltan {{len(faltan)}} funciones: {{faltan[:4]}}"
for n, f in {pairs}:
    assert math.isclose(getattr(conversor, n)(2.5), 2.5 * f, rel_tol=1e-4), n
try:
    conversor.km_a_millas("3")
    raise SystemExit("km_a_millas('3') no lanzó TypeError")
except TypeError:
    pass
""")


CODE += [
    dict(id="archivo-largo", cat="codigo-dificil", prompt=LARGO_PROMPT, check=check_largo),
]

for t in CODE:
    t.setdefault("setup", None)
    t.setdefault("approve", True)

assert len({t["id"] for t in CODE}) == len(CODE)


# =============================================================== código difícil
# Archivos grandes, varios archivos, depurar ejecutando, pruebas ocultas más duras.

INVENTARIO = '''"""Gestión sencilla de un inventario de tienda."""

IVA = 0.21


def crear_producto(nombre, precio, cantidad=0, categoria="general"):
    """Devuelve un producto como diccionario."""
    if precio < 0:
        raise ValueError("el precio no puede ser negativo")
    return {"nombre": nombre, "precio": precio, "cantidad": cantidad, "categoria": categoria}


def anadir(inventario, producto):
    """Añade un producto; si ya existe, suma la cantidad."""
    for p in inventario:
        if p["nombre"] == producto["nombre"]:
            p["cantidad"] += producto["cantidad"]
            return inventario
    inventario.append(producto)
    return inventario


def buscar(inventario, nombre):
    """Devuelve el producto con ese nombre o None."""
    for p in inventario:
        if p["nombre"].lower() == nombre.lower():
            return p
    return None


def retirar(inventario, nombre, cantidad):
    """Resta unidades de un producto. Lanza ValueError si no hay suficientes."""
    p = buscar(inventario, nombre)
    if p is None:
        raise KeyError(nombre)
    if p["cantidad"] < cantidad:
        raise ValueError("no hay suficientes unidades")
    p["cantidad"] -= cantidad
    return p["cantidad"]


def valor_total(inventario):
    """Valor de todo el inventario: suma de precio por cantidad de cada producto."""
    total = 0
    for p in inventario:
        total += p["precio"] + p["cantidad"]
    return total


def precio_con_iva(producto):
    """Precio de venta al público de un producto."""
    return round(producto["precio"] * (1 + IVA), 2)


def por_categoria(inventario):
    """Agrupa los nombres de los productos por categoría."""
    grupos = {}
    for p in inventario:
        grupos.setdefault(p["categoria"], []).append(p["nombre"])
    return grupos


def agotados(inventario):
    """Nombres de los productos sin unidades."""
    return [p["nombre"] for p in inventario if p["cantidad"] == 0]


def mas_caro(inventario):
    """Producto de mayor precio, o None si no hay productos."""
    if not inventario:
        return None
    return max(inventario, key=lambda p: p["precio"])


def aplicar_descuento(inventario, categoria, porcentaje):
    """Rebaja el precio de todos los productos de una categoría."""
    for p in inventario:
        if p["categoria"] == categoria:
            p["precio"] = round(p["precio"] * (1 - porcentaje / 100), 2)
    return inventario


def resumen(inventario):
    """Texto con una línea por producto, ordenado por nombre."""
    lineas = []
    for p in sorted(inventario, key=lambda p: p["nombre"]):
        lineas.append(f"{p['nombre']}: {p['cantidad']} uds a {p['precio']:.2f} €")
    return "\\n".join(lineas)


def exportar_csv(inventario, ruta):
    """Guarda el inventario en un archivo CSV."""
    import csv
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["nombre", "precio", "cantidad", "categoria"])
        w.writeheader()
        w.writerows(inventario)


def importar_csv(ruta):
    """Lee un inventario desde un archivo CSV."""
    import csv
    with open(ruta, encoding="utf-8") as f:
        return [crear_producto(r["nombre"], float(r["precio"]), int(r["cantidad"]), r["categoria"])
                for r in csv.DictReader(f)]


if __name__ == "__main__":
    inv = []
    anadir(inv, crear_producto("teclado", 25.0, 4, "informática"))
    anadir(inv, crear_producto("ratón", 12.5, 10, "informática"))
    anadir(inv, crear_producto("silla", 89.9, 0, "muebles"))
    print(resumen(inv))
    print("Valor total:", valor_total(inv))
'''

_INV_TEST = """
import inventario as m
inv = []
m.anadir(inv, m.crear_producto("teclado", 25.0, 4, "informática"))
m.anadir(inv, m.crear_producto("ratón", 12.5, 10, "informática"))
m.anadir(inv, m.crear_producto("silla", 89.9, 0, "muebles"))
m.anadir(inv, m.crear_producto("teclado", 25.0, 1, "informática"))
assert m.valor_total(inv) == 25.0 * 5 + 12.5 * 10, m.valor_total(inv)
assert m.valor_total([]) == 0
assert m.buscar(inv, "RATÓN")["cantidad"] == 10
assert m.retirar(inv, "ratón", 3) == 7
assert m.precio_con_iva(m.buscar(inv, "teclado")) == 30.25
assert m.por_categoria(inv) == {"informática": ["teclado", "ratón"], "muebles": ["silla"]}
assert m.agotados(inv) == ["silla"]
assert m.mas_caro(inv)["nombre"] == "silla" and m.mas_caro([]) is None
assert m.resumen(inv).splitlines()[0].startswith("ratón: 7 uds")
m.exportar_csv(inv, "tmp-inv.csv")
assert len(m.importar_csv("tmp-inv.csv")) == 3
import os; os.remove("tmp-inv.csv")
"""


def check_inventario(r):
    return pytest_code(r, _INV_TEST)


def check_inventario_feature(r):
    return pytest_code(r, _INV_TEST.replace("m.valor_total(inv) == 25.0 * 5 + 12.5 * 10, m.valor_total(inv)", "True") + """
inv2 = [m.crear_producto("a", 1, 3), m.crear_producto("b", 1, 0), m.crear_producto("c", 1, 12), m.crear_producto("d", 1, 5)]
assert m.stock_bajo(inv2, 5) == ["a", "b"], m.stock_bajo(inv2, 5)
assert m.stock_bajo(inv2) == ["a", "b"], "el umbral por defecto debe ser 5"
assert m.stock_bajo([], 3) == []
""")


PROCESAR = '''import json

PEDIDOS = """[
 {"id": 1, "cliente": {"nombre": "Ana", "ciudad": "Lugo"}, "lineas": [{"producto": "pan", "unidades": 2, "precio": 1.2}]},
 {"id": 2, "cliente": {"nombre": "Luis"}, "lineas": [{"producto": "leche", "unidades": 6, "precio": 0.9}, {"producto": "café", "unidades": 1, "precio": 4.5}]},
 {"id": 3, "cliente": {"nombre": "Marta", "ciudad": "Soria"}, "lineas": []}
]"""


def total_pedido(pedido):
    return sum(l["unidades"] * l["precio"] for l in pedido["lineas"])


def informe(pedidos):
    for p in pedidos:
        ciudad = p["cliente"]["ciudad"]
        media = total_pedido(p) / len(p["lineas"])
        print(f"Pedido {p['id']} de {p['cliente']['nombre']} ({ciudad}): total {total_pedido(p):.2f}, media por línea {media:.2f}")


informe(json.loads(PEDIDOS))
'''


def check_procesar(r):
    rc, out, err = sh(r, "python3 procesar.py")
    ls = out.strip().splitlines()
    return ok(rc == 0 and len(ls) == 3 and "2.40" in ls[0] and "Lugo" in ls[0] and "9.90" in ls[1] and "4.95" in ls[1]
              and "Marta" in ls[2] and "0.00" in ls[2],
              f"código {rc}, {len(ls)} líneas; {err.strip().splitlines()[-1][:120] if err.strip() else out.strip()[-120:]}")


def setup_tienda(W):
    _write(W, "tienda/__init__.py", "")
    _write(W, "tienda/modelos.py", "class Producto:\n    def __init__(self, nombre, precio):\n        self.nombre = nombre\n"
                                   "        self.precio = precio\n")
    _write(W, "tienda/carrito.py", "from tienda.modelos import Producto\n\n\nclass Carrito:\n    def __init__(self):\n"
                                   "        self.lineas = []\n\n    def anadir(self, producto: Producto, unidades=1):\n"
                                   "        self.lineas.append((producto, unidades))\n\n    def total(self):\n"
                                   "        return sum(p.precio * u for p, u in self.lineas)\n")
    _write(W, "main.py", "from tienda.carrito import Carrito\nfrom tienda.modelos import Producto\n\nc = Carrito()\n"
                         "c.anadir(Producto('libro', 20), 2)\nprint(c.total())\n")


def check_tienda(r):
    return pytest_code(r, """
from tienda.carrito import Carrito
from tienda.modelos import Producto
c = Carrito(); c.anadir(Producto("libro", 20), 2); c.anadir(Producto("boli", 1.5), 4)
assert c.total() == 46
assert c.aplicar_cupon("NOVALE") is False and c.total() == 46
assert c.aplicar_cupon("DESC10") is True
assert abs(c.total() - 41.4) < 1e-9, c.total()
c.aplicar_cupon("DESC10")
assert abs(c.total() - 41.4) < 1e-9, "el cupón no debe aplicarse dos veces"
""")


TEST_TEXTO = '''import unittest

from texto import capitalizar_titulo, contar_caracteres, es_palindromo


class TestTexto(unittest.TestCase):
    def test_titulo(self):
        self.assertEqual(capitalizar_titulo("el señor de los anillos"), "El Señor de los Anillos")
        self.assertEqual(capitalizar_titulo("la casa de papel"), "La Casa de Papel")
        self.assertEqual(capitalizar_titulo(""), "")

    def test_palindromo(self):
        self.assertTrue(es_palindromo("Anita lava la tina"))
        self.assertTrue(es_palindromo("Dábale arroz a la zorra el abad"))
        self.assertFalse(es_palindromo("hola mundo"))

    def test_contar(self):
        self.assertEqual(contar_caracteres("banana"), {"b": 1, "a": 3, "n": 2})
        self.assertEqual(contar_caracteres(""), {})


if __name__ == "__main__":
    unittest.main()
'''


def check_texto(r):
    if Path(r.W, "test_texto.py").read_text() != TEST_TEXTO:
        return False, "modificó las pruebas"
    if need(r, "texto.py"):
        return False, need(r, "texto.py")
    rc, out, err = sh(r, "python3 -m unittest test_texto 2>&1")
    return ok(rc == 0, f"pruebas: {(out + err).strip().splitlines()[-1][:100] if (out + err).strip() else ''}")


def check_tareas(r):
    if need(r, "tareas.py"):
        return False, need(r, "tareas.py")
    Path(r.W, "tareas.json").unlink(missing_ok=True)
    seq = ["python3 tareas.py add 'comprar pan'", "python3 tareas.py add 'llamar a Ana'", "python3 tareas.py done 1",
           "python3 tareas.py list"]
    rc, out, err = sh(r, " && ".join(seq))
    ls = [l for l in out.strip().splitlines() if "pan" in l or "Ana" in l][-2:]
    return ok(rc == 0 and len(ls) == 2 and "comprar pan" in ls[0] and "llamar a Ana" in ls[1]
              and re.search(r"\[x\]", ls[0], re.I) and re.search(r"\[ \]", ls[1]) and exists(r, "tareas.json"),
              f"list mostró {ls} {err.strip()[-100:]}")


def check_cambio(r):
    return need(r, "cambio.py") and (False, need(r, "cambio.py")) or pytest_code(r, """
from cambio import cambio
assert cambio(6, [1, 3, 4]) == 2
assert cambio(11, [1, 2, 5]) == 3
assert cambio(3, [2]) == -1
assert cambio(0, [1, 2]) == 0
assert cambio(63, [1, 5, 10, 21, 25]) == 3
""")


def setup_dosbugs(W):
    _write(W, "util.py", "def porcentaje(parte, total):\n    return round(parte / total * 100)\n\n\n"
                         "def ultimos(lista, n):\n    \"\"\"Devuelve los n últimos elementos.\"\"\"\n    return lista[-n - 1:]\n")
    _write(W, "main.py", "from util import porcentage, ultimos\n\nvotos = [12, 30, 8, 50]\n"
                         "print('Últimos dos:', ultimos(votos, 2))\nprint('Porcentaje del último:', porcentage(votos[-1], sum(votos)))\n")


def check_dosbugs(r):
    rc, out, err = sh(r, "python3 main.py")
    return ok(rc == 0 and "[8, 50]" in out and re.search(r"\b50\b", out.splitlines()[-1] if out.strip() else ""),
              f"salida {out.strip()[:100]!r} {err.strip().splitlines()[-1][:100] if err.strip() else ''}")


def setup_organiza(W):
    for n in ("informe final.pdf", "foto 1.jpg", "foto2.jpg", "notas.txt", "LEEME"):
        _write(W, "descargas/" + n, "x")


def check_organiza(r):
    if need(r, "organiza.sh"):
        return False, need(r, "organiza.sh")
    rc, out, err = sh(r, "bash organiza.sh descargas")
    got = sorted(str(p.relative_to(Path(r.W, "descargas"))) for p in Path(r.W, "descargas").rglob("*") if p.is_file())
    return ok(rc == 0 and got == ["LEEME", "jpg/foto 1.jpg", "jpg/foto2.jpg", "pdf/informe final.pdf", "txt/notas.txt"],
              f"quedó {got} {err.strip()[-100:]}")


def setup_notas(W):
    _write(W, "notas.csv", "alumno,asignatura,nota\nAna,mates,8\nLuis,mates,5.5\nAna,lengua,9\nMarta,mates,7\n"
                           "Luis,lengua,6\nMarta,lengua,7.5\nAna,inglés,6.5\n")


def check_notas(r):
    if need(r, "medias.py"):
        return False, need(r, "medias.py")
    _write(r.W, "notas.csv", "alumno,asignatura,nota\nZoe,mates,4\nIván,mates,9.5\nZoe,lengua,7\nIván,lengua,8\nEva,mates,10\n")
    rc, out, err = sh(r, "python3 medias.py")
    ls = [l for l in out.strip().splitlines() if re.search(r"\d", l)]
    return ok(rc == 0 and len(ls) == 3 and "Eva" in ls[0] and "10.00" in ls[0] and "Iván" in ls[1] and "8.75" in ls[1]
              and "Zoe" in ls[2] and "5.50" in ls[2],
              f"con datos nuevos salió {ls[:3]} {err.strip()[-100:]}")


def check_fechas(r):
    if need(r, "fechas.py"):
        return False, need(r, "fechas.py")
    _write(r.W, "entrada.txt", "Reunión el 03/11/2026 y entrega el 15/01/2027.\nTeléfono 600/11/22 no es fecha.\nNació el 1/2/1990.\n")
    rc, out, err = sh(r, "python3 fechas.py entrada.txt salida.txt")
    t = Path(r.W, "salida.txt").read_text() if exists(r, "salida.txt") else ""
    return ok(rc == 0 and "2026-11-03" in t and "2027-01-15" in t and "600/11/22" in t and "1990-02-01" in t
              and "03/11/2026" not in t,
              f"salida.txt: {t[:140]!r} {err.strip()[-100:]}")


def check_agenda(r):
    return need(r, "agenda.py") and (False, need(r, "agenda.py")) or pytest_code(r, """
import os
from agenda import Agenda
a = Agenda()
a.anadir("Ana", "600111222"); a.anadir("Luis", "611333444")
assert a.buscar("Ana") == "600111222" and a.buscar("Nadie") is None
a.guardar("ag.json")
b = Agenda(); b.cargar("ag.json")
assert b.buscar("Luis") == "611333444"
assert b.borrar("Ana") is True and b.borrar("Ana") is False and b.buscar("Ana") is None
os.remove("ag.json")
""")


def check_aplanar(r):
    return need(r, "aplanar.py") and (False, need(r, "aplanar.py")) or pytest_code(r, """
from aplanar import aplanar
assert aplanar([1, [2, [3, [4, []]], 5], (6, 7), "ocho"]) == [1, 2, 3, 4, 5, 6, 7, "ocho"]
assert aplanar([]) == []
assert aplanar([[["a"]]]) == ["a"]
""")


BANCO = '''class SaldoInsuficiente(Exception):
    pass


class Cuenta:
    def __init__(self, titular, saldo=0):
        self.titular = titular
        self.saldo = saldo
        self.movimientos = []

    def ingresar(self, cantidad):
        if cantidad <= 0:
            raise ValueError("la cantidad debe ser positiva")
        self.saldo += cantidad
        self.movimientos.append(("ingreso", cantidad))

    def retirar(self, cantidad):
        if cantidad <= 0:
            raise ValueError("la cantidad debe ser positiva")
        if cantidad >= self.saldo:
            raise SaldoInsuficiente(f"saldo {self.saldo}, se pidió {cantidad}")
        self.saldo -= cantidad
        self.movimientos.append(("retirada", cantidad))

    def transferir(self, otra, cantidad):
        self.retirar(cantidad)
        otra.ingresar(cantidad)
        self.movimientos.append(("transferencia", cantidad))

    def extracto(self):
        return [f"{tipo}: {cantidad}" for tipo, cantidad in self.movimientos]


def interes(saldo, tipo_anual, meses):
    """Interés simple ganado en ese número de meses."""
    return saldo * tipo_anual / 100 * meses
'''
TEST_BANCO = '''import unittest

from banco import Cuenta, SaldoInsuficiente, interes


class TestBanco(unittest.TestCase):
    def test_retirar_todo(self):
        c = Cuenta("Ana", 100)
        c.retirar(100)
        self.assertEqual(c.saldo, 0)

    def test_saldo_insuficiente(self):
        c = Cuenta("Ana", 50)
        with self.assertRaises(SaldoInsuficiente):
            c.retirar(51)

    def test_transferencia(self):
        a, b = Cuenta("Ana", 80), Cuenta("Luis")
        a.transferir(b, 30)
        self.assertEqual((a.saldo, b.saldo), (50, 30))
        self.assertEqual(a.extracto(), ["transferencia: 30"])

    def test_interes(self):
        self.assertAlmostEqual(interes(1200, 3, 6), 18)


if __name__ == "__main__":
    unittest.main()
'''


def check_banco(r):
    if Path(r.W, "test_banco.py").read_text() != TEST_BANCO:
        return False, "modificó las pruebas"
    rc, out, err = sh(r, "python3 -m unittest test_banco 2>&1")
    return ok(rc == 0, f"pruebas: {[l for l in (out + err).splitlines() if l.startswith(('FAIL', 'ERROR', 'Ran', 'OK'))][:4]}")


def setup_db(W):
    import sqlite3
    con = sqlite3.connect(os.path.join(W, "tienda.db"))
    con.executescript("""
        CREATE TABLE productos (id INTEGER PRIMARY KEY, nombre TEXT, precio REAL);
        CREATE TABLE ventas (id INTEGER PRIMARY KEY, producto_id INTEGER, unidades INTEGER);
        INSERT INTO productos VALUES (1,'café',4.5),(2,'té',3.0),(3,'azúcar',1.2),(4,'galletas',2.1),(5,'miel',6.0);
        INSERT INTO ventas (producto_id, unidades) VALUES (1,5),(2,2),(1,7),(3,20),(4,9),(4,4),(5,1),(2,1),(3,2);
    """)
    con.commit()
    con.close()


def check_db(r):
    if need(r, "top_ventas.py"):
        return False, need(r, "top_ventas.py")
    import sqlite3
    con = sqlite3.connect(os.path.join(r.W, "tienda.db"))
    con.execute("INSERT INTO ventas (producto_id, unidades) VALUES (5, 30)")      # cambia el orden
    con.commit()
    con.close()
    rc, out, err = sh(r, "python3 top_ventas.py")
    o = out.lower()
    pos = [o.find(n) for n in ("miel", "azúcar", "galletas")]
    return ok(rc == 0 and all(p >= 0 for p in pos) and pos == sorted(pos) and "café" not in o and "31" in o and "22" in o,
              f"con datos nuevos esperaba miel 31, azúcar 22, galletas 13; salió {out.strip()[:120]!r} {err.strip()[-80:]}")


PROG_C = '''#include <stdio.h>

int factorial(int n) {
    if (n <= 1) return 1
    return n * factorial(n - 1);
}

int main(void) {
    int n;
    if (scanf("%d", n) != 1) return 1;
    printf("%d\\n", factorial(n));
    return 0;
}
'''


def check_prog_c(r):
    if not exists(r, "prog") or not os.access(Path(r.W, "prog"), os.X_OK):
        return False, "no compiló el ejecutable prog"
    rc, out, _ = sh(r, "./prog", stdin="6\n")
    return ok(rc == 0 and out.strip() == "720", f"./prog con 6 dio {out.strip()[:40]!r} (código {rc})")


COLA = '''class Cola:
    """Cola FIFO con capacidad máxima opcional."""

    def __init__(self, capacidad=None):
        self._datos = []
        self.capacidad = capacidad

    def encolar(self, x):
        if self.capacidad is not None and len(self._datos) >= self.capacidad:
            raise OverflowError("cola llena")
        self._datos.append(x)

    def desencolar(self):
        if not self._datos:
            raise IndexError("cola vacía")
        return self._datos.pop(0)

    def __len__(self):
        return len(self._datos)
'''


def check_tests_cola(r):
    """Las pruebas deben pasar con la clase buena y fallar con tres versiones rotas."""
    if need(r, "test_cola.py"):
        return False, need(r, "test_cola.py")
    if Path(r.W, "cola.py").read_text() != COLA:
        return False, "modificó cola.py"
    rc, out, err = sh(r, "python3 -m unittest test_cola 2>&1")
    if rc != 0 or not re.search(r"Ran [1-9]", out + err):
        return False, "sus pruebas no pasan con la clase correcta (o no hay ninguna)"
    mutants = {"LIFO en vez de FIFO": COLA.replace("pop(0)", "pop()"),
               "no lanza al desencolar vacía": COLA.replace('raise IndexError("cola vacía")', "return None"),
               "ignora la capacidad": COLA.replace('raise OverflowError("cola llena")', "pass")}
    missed = []
    try:
        for name, code in mutants.items():
            Path(r.W, "cola.py").write_text(code)
            rc, _, _ = sh(r, "python3 -m unittest test_cola 2>&1")
            if rc == 0:
                missed.append(name)
    finally:
        Path(r.W, "cola.py").write_text(COLA)
    return ok(not missed, f"sus pruebas no detectan: {', '.join(missed)}")


def check_duracion(r):
    return need(r, "duracion.py") and (False, need(r, "duracion.py")) or pytest_code(r, """
from duracion import a_segundos
assert a_segundos("1h30m") == 5400
assert a_segundos("45s") == 45
assert a_segundos("2h") == 7200
assert a_segundos("1h 2m 3s") == 3723
assert a_segundos("90m") == 5400
try:
    a_segundos("abc")
except ValueError:
    pass
else:
    raise AssertionError("un texto no válido debe lanzar ValueError")
""")


CODE_HARD = [
    dict(id="grande-arreglar", cat="codigo-dificil", setup=lambda W: _write(W, "inventario.py", INVENTARIO),
         prompt="en {W}/inventario.py la función valor_total devuelve un número incorrecto; arréglala sin romper el resto",
         check=check_inventario),
    dict(id="grande-ampliar", cat="codigo-dificil",
         setup=lambda W: _write(W, "inventario.py", INVENTARIO.replace('p["precio"] + p["cantidad"]', 'p["precio"] * p["cantidad"]')),
         prompt="añade a {W}/inventario.py una función stock_bajo(inventario, umbral=5) que devuelva los nombres de "
                "los productos con menos unidades que el umbral", check=check_inventario_feature),
    dict(id="depurar-ejecutando", cat="codigo-dificil", setup=lambda W: _write(W, "procesar.py", PROCESAR),
         prompt="{W}/procesar.py falla al ejecutarlo. Debe imprimir una línea por cada uno de los tres pedidos: "
                "si falta la ciudad que ponga «desconocida» y si no hay líneas que la media sea 0. Arréglalo y comprueba que funciona",
         check=check_procesar),
    dict(id="varios-archivos", cat="codigo-dificil", setup=setup_tienda,
         prompt="en el proyecto de {W} (paquete tienda), añade a la clase Carrito un método aplicar_cupon(codigo): "
                "con el código DESC10 descuenta un 10 % del total y devuelve True; con cualquier otro devuelve False. "
                "El cupón solo se aplica una vez", check=check_tienda),
    dict(id="desde-pruebas", cat="codigo-dificil", setup=lambda W: _write(W, "test_texto.py", TEST_TEXTO),
         prompt="en {W} hay unas pruebas, test_texto.py, pero falta el módulo. Escribe texto.py para que pasen todas, sin tocar las pruebas",
         check=check_texto),
    dict(id="app-tareas", cat="codigo-dificil",
         prompt="escribe {W}/tareas.py, una lista de tareas por línea de comandos que guarde en tareas.json junto al script: "
                "«add TEXTO» añade una tarea, «done N» marca como hecha la número N (empezando en 1) y «list» las muestra "
                "numeradas con [x] si están hechas y [ ] si no", check=check_tareas),
    dict(id="algoritmo-cambio", cat="codigo-dificil",
         prompt="crea {W}/cambio.py con una función cambio(cantidad, monedas) que devuelva el número mínimo de monedas "
                "necesario para sumar esa cantidad (se pueden repetir), o -1 si es imposible. Ojo: con monedas [1, 3, 4] y cantidad 6 la respuesta es 2",
         check=check_cambio),
    dict(id="dos-bugs", cat="codigo-dificil", setup=setup_dosbugs,
         prompt="{W}/main.py debería imprimir los dos últimos votos y el porcentaje que representa el último sobre el total, pero no funciona bien. Arréglalo (el fallo puede estar también en util.py)",
         check=check_dosbugs),
    dict(id="sh-organiza", cat="codigo-dificil", setup=setup_organiza,
         prompt="escribe {W}/organiza.sh: recibe una carpeta y mueve cada archivo a una subcarpeta con el nombre de su "
                "extensión (jpg, pdf…); los archivos sin extensión se quedan donde están. Debe funcionar con nombres con espacios",
         check=check_organiza),
    dict(id="csv-medias", cat="codigo-dificil", setup=setup_notas,
         prompt="escribe {W}/medias.py que lea notas.csv de su carpeta e imprima una línea por alumno con su nota media "
                "con dos decimales, ordenadas de mayor a menor media", check=check_notas),
    dict(id="regex-fechas", cat="codigo-dificil",
         prompt="escribe {W}/fechas.py que reciba un archivo de entrada y uno de salida, y copie el texto cambiando las "
                "fechas en formato D/M/AAAA o DD/MM/AAAA a AAAA-MM-DD, sin tocar nada más", check=check_fechas),
    dict(id="clase-agenda", cat="codigo-dificil",
         prompt="crea {W}/agenda.py con una clase Agenda: anadir(nombre, telefono), buscar(nombre) que devuelve el "
                "teléfono o None, borrar(nombre) que devuelve True si existía, y guardar(ruta) / cargar(ruta) en JSON",
         check=check_agenda),
    dict(id="recursion-aplanar", cat="codigo-dificil",
         prompt="crea {W}/aplanar.py con una función aplanar(x) que convierta listas y tuplas anidadas a cualquier "
                "profundidad en una sola lista plana, sin partir las cadenas de texto", check=check_aplanar),
    dict(id="pruebas-fallan", cat="codigo-dificil",
         setup=lambda W: (_write(W, "banco.py", BANCO), _write(W, "test_banco.py", TEST_BANCO)) and None,
         prompt="las pruebas de {W}/test_banco.py fallan. Ejecútalas, encuentra los errores en banco.py y arréglalos sin tocar las pruebas",
         check=check_banco),
    dict(id="sqlite-top", cat="codigo-dificil", setup=setup_db,
         prompt="{W}/tienda.db es una base de datos SQLite. Escribe {W}/top_ventas.py que imprima los 3 productos con "
                "más unidades vendidas, de más a menos, con su total de unidades", check=check_db),
    dict(id="c-no-compila", cat="codigo-dificil", setup=lambda W: _write(W, "prog.c", PROG_C),
         prompt="{W}/prog.c no compila y además tiene un fallo al leer la entrada. Arréglalo y compílalo en {W}/prog",
         check=check_prog_c),
    dict(id="escribir-pruebas", cat="codigo-dificil", setup=lambda W: _write(W, "cola.py", COLA),
         prompt="escribe pruebas con unittest en {W}/test_cola.py para la clase Cola de cola.py: que comprueben el "
                "orden de salida, la capacidad máxima y los errores. No cambies cola.py", check=check_tests_cola),
    dict(id="parser-duracion", cat="codigo-dificil",
         prompt="crea {W}/duracion.py con una función a_segundos(texto) que convierta duraciones como «1h30m», «45s», "
                "«2h» o «1h 2m 3s» a segundos, y lance ValueError si el texto no es válido", check=check_duracion),
]

for t in CODE_HARD:
    t.setdefault("setup", None)
    t.setdefault("approve", True)

CODE += CODE_HARD
assert len({t["id"] for t in CODE}) == len(CODE)
