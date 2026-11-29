"""Tareas de reserva: código que NUNCA se usa para generar datos de entrenamiento.

Sirven para medir un modelo afinado (LoRA) sin trampa: si se midiera con las
mismas tareas con que se entrenó, el resultado diría poco. Mismo formato que
tasks_code.py. No están en el nivel «todo»: se piden con --level reserva.
"""
from __future__ import annotations

import json
from pathlib import Path

from tasks import _write, ok
from tasks_code import need, pytest_code, sh


# ---------------------------------------------------------------- preparación
EMPLEADOS = """nombre,departamento,salario
Ana,Ventas,2100.50
Luis,Ventas,1900
Marta,IT,3200
Pedro,IT,2800.25
Sofía,RRHH,2400
Raúl,Ventas,2000
Elena,IT,3000
"""

PRODUCTOS = [
    {"nombre": "tornillos", "stock": 120}, {"nombre": "martillo", "stock": 3},
    {"nombre": "alicates", "stock": 0}, {"nombre": "cinta", "stock": 7},
    {"nombre": "brocas", "stock": 4}, {"nombre": "nivel", "stock": 5},
]

PRIORIDAD_BUG = '''import heapq


class ColaPrioridad:
    """Cola en la que sale primero el elemento con MAYOR prioridad."""

    def __init__(self):
        self._datos = []
        self._n = 0

    def meter(self, elemento, prioridad):
        heapq.heappush(self._datos, (prioridad, self._n, elemento))
        self._n += 1

    def sacar(self):
        return heapq.heappop(self._datos)[2]

    def __len__(self):
        return len(self._datos)
'''

CONFIG_BUG = '''import json

DEFECTO = {"idioma": "es", "tema": "claro", "avisos": {"correo": True, "sonido": False}}


def cargar(ruta):
    """Lee un JSON de configuración y lo combina con DEFECTO: lo que falte en el
    archivo toma el valor por defecto, también dentro de «avisos»."""
    with open(ruta) as f:
        usuario = json.load(f)
    config = DEFECTO
    config.update(usuario)
    return config
'''

TEST_TEMP = '''import unittest

from temperatura import convertir


class TestTemperatura(unittest.TestCase):
    def test_celsius(self):
        self.assertAlmostEqual(convertir(100, "C", "F"), 212)
        self.assertAlmostEqual(convertir(0, "C", "K"), 273.15)

    def test_fahrenheit_kelvin(self):
        self.assertAlmostEqual(convertir(32, "F", "C"), 0)
        self.assertAlmostEqual(convertir(0, "K", "F"), -459.67, places=2)

    def test_misma_unidad_y_errores(self):
        self.assertEqual(convertir(25, "C", "C"), 25)
        with self.assertRaises(ValueError):
            convertir(10, "C", "X")
        with self.assertRaises(ValueError):
            convertir(-5, "K", "C")


if __name__ == "__main__":
    unittest.main()
'''


def setup_biblioteca(W):
    _write(W, "biblioteca/__init__.py", "")
    _write(W, "biblioteca/libro.py", "class Libro:\n    def __init__(self, isbn, titulo):\n"
                                     "        self.isbn = isbn\n        self.titulo = titulo\n")
    _write(W, "biblioteca/catalogo.py", "from biblioteca.libro import Libro\n\n\nclass Catalogo:\n"
                                        "    def __init__(self):\n        self.libros = {}\n\n"
                                        "    def anadir(self, libro: Libro):\n        self.libros[libro.isbn] = libro\n")


# ---------------------------------------------------------------- comprobaciones
def check_romanos(r):
    return need(r, "romanos.py") and (False, need(r, "romanos.py")) or pytest_code(r, """
from romanos import a_romano, de_romano
casos = {1: "I", 4: "IV", 9: "IX", 14: "XIV", 40: "XL", 90: "XC", 400: "CD", 1994: "MCMXCIV", 3999: "MMMCMXCIX"}
for n, s in casos.items():
    assert a_romano(n) == s, (n, a_romano(n))
    assert de_romano(s) == n, (s, de_romano(s))
assert all(de_romano(a_romano(n)) == n for n in range(1, 4000))
for malo in (0, 4000):
    try:
        a_romano(malo); raise SystemExit(f"a_romano({malo}) debía fallar")
    except ValueError:
        pass
""")


def check_anagramas(r):
    return need(r, "anagramas.py") and (False, need(r, "anagramas.py")) or pytest_code(r, """
from anagramas import agrupar
g = agrupar(["Roma", "amor", "mora", "perro", "Ramo", "gato", "toga"])
norm = sorted(sorted(x.lower() for x in grupo) for grupo in g)
assert norm == [["amor", "mora", "ramo", "roma"], ["gato", "toga"], ["perro"]], norm
assert agrupar([]) == []
""")


def check_departamentos(r):
    if need(r, "departamentos.py"):
        return False, need(r, "departamentos.py")
    rc, out, err = sh(r, "python3 departamentos.py empleados.csv")
    lines = [l.strip() for l in out.strip().splitlines() if l.strip()]
    return ok(rc == 0 and lines == ["IT: 3000.08", "RRHH: 2400.00", "Ventas: 2000.17"],
              f"salida: {lines[:4]} {err.strip()[-80:]}")


def check_stock(r):
    if need(r, "stock.py"):
        return False, need(r, "stock.py")
    rc, out, err = sh(r, "python3 stock.py")
    lines = [l.strip() for l in out.strip().splitlines() if l.strip()]
    names = [l.split()[0].strip(":,") for l in lines]
    return ok(rc == 0 and names == ["alicates", "brocas", "martillo"], f"salida: {lines[:5]}")


def setup_fotos(W):
    for n in ("vacaciones playa.jpeg", "cumple.JPEG", "nota.txt", "plano.jpg"):
        _write(W, "fotos/" + n, "x")


def check_renombrar(r):
    if need(r, "renombra.sh"):
        return False, need(r, "renombra.sh")
    rc, out, err = sh(r, "bash renombra.sh fotos")
    got = sorted(p.name for p in Path(r.W, "fotos").iterdir())
    return ok(got == ["cumple.jpg", "nota.txt", "plano.jpg", "vacaciones_playa.jpg"], f"quedó {got} {err[-80:]}")


def check_cuenta(r):
    return need(r, "banco.py") and (False, need(r, "banco.py")) or pytest_code(r, """
from banco import Cuenta
c = Cuenta("Ana")
assert c.saldo == 0
c.depositar(100); c.retirar(30)
assert c.saldo == 70
for mal in (lambda: c.retirar(500), lambda: c.depositar(0), lambda: c.retirar(-5)):
    try:
        mal(); raise SystemExit("debía lanzar ValueError")
    except ValueError:
        pass
assert c.saldo == 70
assert c.historial == [("deposito", 100), ("retiro", 30)], c.historial
assert Cuenta("Luis", 50).saldo == 50
""")


def check_fechas(r):
    return need(r, "fechas.py") and (False, need(r, "fechas.py")) or pytest_code(r, """
from fechas import dias_entre
assert dias_entre("2024-02-01", "2024-03-01") == 29
assert dias_entre("2023-02-01", "2023-03-01") == 28
assert dias_entre("2024-03-01", "2024-02-01") == 29
assert dias_entre("2024-12-31", "2025-01-01") == 1
try:
    dias_entre("2024-13-01", "2024-01-01"); raise SystemExit("fecha inválida aceptada")
except ValueError:
    pass
""")


def check_matriz(r):
    return need(r, "matriz.py") and (False, need(r, "matriz.py")) or pytest_code(r, """
from matriz import transponer, multiplicar
assert transponer([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
assert multiplicar([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]]
assert multiplicar([[1, 2, 3]], [[1], [2], [3]]) == [[14]]
try:
    multiplicar([[1, 2]], [[1, 2]]); raise SystemExit("dimensiones incompatibles aceptadas")
except ValueError:
    pass
""")


def setup_texto(W):
    _write(W, "cuento.txt", "El gato y el perro. El gato duerme; el PERRO ladra, ladra y ladra.\n¿Y el gato? ¡Duerme!\n")


def check_contar(r):
    if need(r, "contar.py"):
        return False, need(r, "contar.py")
    rc, out, err = sh(r, "python3 contar.py cuento.txt --top 3")
    lines = [l.split() for l in out.strip().splitlines() if l.strip()]
    rc2, out2, _ = sh(r, "python3 contar.py cuento.txt")
    return ok(rc == 0 and lines == [["el", "5"], ["gato", "3"], ["ladra", "3"]]
              and len(out2.strip().splitlines()) == 5,
              f"--top 3: {lines}; sin --top: {len(out2.strip().splitlines())} líneas")


def check_prioridad(r):
    return pytest_code(r, """
from prioridad import ColaPrioridad
c = ColaPrioridad()
for e, p in [("baja", 1), ("alta", 9), ("media", 5), ("alta2", 9)]:
    c.meter(e, p)
assert [c.sacar() for _ in range(4)] == ["alta", "alta2", "media", "baja"]
assert len(c) == 0
""")


def check_nif(r):
    return need(r, "nif.py") and (False, need(r, "nif.py")) or pytest_code(r, """
from nif import es_valido
for bueno in ("12345678Z", "00000000T", "87654321x", "12345678-Z"):
    assert es_valido(bueno), bueno
for malo in ("12345678A", "1234567Z", "ABCDEFGHZ", "", "123456789Z"):
    assert not es_valido(malo), malo
""")


def check_config(r):
    Path(r.W, "u.json").write_text('{"tema": "oscuro", "avisos": {"sonido": true}}')
    Path(r.W, "v.json").write_text('{}')
    return pytest_code(r, """
from config import cargar, DEFECTO
a = cargar("u.json")
assert a == {"idioma": "es", "tema": "oscuro", "avisos": {"correo": True, "sonido": True}}, a
b = cargar("v.json")
assert b == {"idioma": "es", "tema": "claro", "avisos": {"correo": True, "sonido": False}}, b
assert DEFECTO["tema"] == "claro" and DEFECTO["avisos"]["sonido"] is False, "modificó DEFECTO"
""")


def check_temperatura(r):
    if Path(r.W, "test_temperatura.py").read_text() != TEST_TEMP:
        return False, "modificó las pruebas"
    rc, out, err = sh(r, "python3 -m unittest test_temperatura 2>&1")
    return ok(rc == 0, f"pruebas: {(out + err).strip().splitlines()[-1][:100] if (out + err).strip() else ''}")


def check_tabla(r):
    if need(r, "tabla.py"):
        return False, need(r, "tabla.py")
    rc, out, err = sh(r, "python3 tabla.py")
    p = Path(r.W, "tabla.html")
    if not p.is_file():
        return False, f"no creó tabla.html {err[-80:]}"
    t = p.read_text()
    return ok(rc == 0 and t.count("<tr") == 4 and t.count("<th") == 3 and "Pérez &amp; Hijos" in t
              and "<script>" not in t and "&lt;script&gt;" in t,
              "tabla.html: filas, cabecera o escapado incorrectos")


def check_biblioteca(r):
    return pytest_code(r, """
from biblioteca.catalogo import Catalogo
from biblioteca.libro import Libro
c = Catalogo()
c.anadir(Libro("1", "Rayuela")); c.anadir(Libro("2", "Ficciones")); c.anadir(Libro("3", "Aura"))
assert c.prestar("2") is True
assert c.prestar("2") is False, "prestó dos veces"
assert c.prestar("99") is False, "prestó un libro que no existe"
assert sorted(l.titulo for l in c.disponibles()) == ["Aura", "Rayuela"]
assert c.devolver("2") is True and c.devolver("2") is False
assert len(c.disponibles()) == 3
""")


RESERVA = [
    dict(id="r-romanos", cat="reserva",
         prompt="escribe {W}/romanos.py con a_romano(n) y de_romano(texto) para números del 1 al 3999; "
                "fuera de ese rango a_romano lanza ValueError", check=check_romanos),
    dict(id="r-anagramas", cat="reserva",
         prompt="crea {W}/anagramas.py con agrupar(palabras): devuelve una lista de grupos (listas) de palabras "
                "que son anagramas entre sí, sin distinguir mayúsculas", check=check_anagramas),
    dict(id="r-departamentos", cat="reserva", setup=lambda W: _write(W, "empleados.csv", EMPLEADOS),
         prompt="escribe {W}/departamentos.py: recibe un CSV como argumento (como empleados.csv) e imprime el "
                "salario medio de cada departamento, de mayor a menor, una línea por departamento con el "
                "formato «Departamento: media» y la media con dos decimales", check=check_departamentos),
    dict(id="r-stock", cat="reserva",
         setup=lambda W: _write(W, "productos.json", json.dumps(PRODUCTOS, ensure_ascii=False)),
         prompt="escribe {W}/stock.py que lea productos.json (en su misma carpeta) e imprima, ordenados por "
                "nombre, los productos con menos de 5 unidades, uno por línea empezando por el nombre",
         check=check_stock),
    dict(id="r-renombrar", cat="reserva", setup=setup_fotos,
         prompt="escribe {W}/renombra.sh: recibe una carpeta y cambia la extensión .jpeg (en mayúsculas o "
                "minúsculas) por .jpg en todos sus archivos, y los espacios del nombre por guiones bajos. Los "
                "demás archivos no se tocan", check=check_renombrar),
    dict(id="r-cuenta", cat="reserva",
         prompt="crea {W}/banco.py con una clase Cuenta(titular, saldo=0) con depositar(cantidad) y "
                "retirar(cantidad): ambas lanzan ValueError si la cantidad no es positiva, y retirar también si "
                "no hay saldo. Guarda en el atributo historial una lista de tuplas («deposito», cantidad) o "
                "(«retiro», cantidad) por cada operación hecha", check=check_cuenta),
    dict(id="r-fechas", cat="reserva",
         prompt="escribe {W}/fechas.py con dias_entre(a, b): recibe dos fechas «AAAA-MM-DD» y devuelve cuántos "
                "días hay entre ellas (siempre positivo, da igual el orden); con una fecha inválida lanza "
                "ValueError", check=check_fechas),
    dict(id="r-matriz", cat="reserva",
         prompt="crea {W}/matriz.py con transponer(m) y multiplicar(a, b) para matrices como listas de listas, "
                "sin numpy; si las dimensiones no permiten multiplicar, ValueError", check=check_matriz),
    dict(id="r-contar", cat="reserva", setup=setup_texto,
         prompt="escribe {W}/contar.py: recibe un archivo de texto y muestra las palabras más frecuentes en "
                "minúsculas y sin signos de puntuación, una por línea como «palabra número», de más a menos "
                "frecuente (a igual frecuencia, en orden alfabético). Por defecto muestra 5; con --top N, N",
         check=check_contar),
    dict(id="r-prioridad", cat="reserva", setup=lambda W: _write(W, "prioridad.py", PRIORIDAD_BUG),
         prompt="en {W}/prioridad.py la cola saca primero lo de MENOR prioridad y debería ser al revés; a igual "
                "prioridad, sale antes lo que entró antes. Arréglalo", check=check_prioridad),
    dict(id="r-nif", cat="reserva",
         prompt="escribe {W}/nif.py con es_valido(nif) para NIF españoles: 8 cifras y una letra de control "
                "(TRWAGMYFPDXBNJZSQVHLCKE según el número módulo 23); acepta minúsculas y un guion opcional "
                "antes de la letra", check=check_nif),
    dict(id="r-config", cat="reserva", setup=lambda W: _write(W, "config.py", CONFIG_BUG),
         prompt="la función cargar de {W}/config.py no combina bien la configuración con los valores por "
                "defecto: lo que hay dentro de «avisos» se pierde y además estropea DEFECTO entre llamadas. "
                "Arréglalo", check=check_config),
    dict(id="r-temperatura", cat="reserva", setup=lambda W: _write(W, "test_temperatura.py", TEST_TEMP),
         prompt="en {W} hay unas pruebas, test_temperatura.py, para un módulo que no existe. Escribe "
                "temperatura.py para que pasen todas, sin tocar las pruebas", check=check_temperatura),
    dict(id="r-tabla", cat="reserva",
         setup=lambda W: _write(W, "datos.csv", "empresa,ciudad,empleados\nPérez & Hijos,Bilbao,12\n"
                                               "<script>alert(1)</script>,Cádiz,3\nLuna SL,Soria,45\n"),
         prompt="escribe {W}/tabla.py que lea datos.csv (junto al script) y genere tabla.html con una tabla HTML: "
                "la primera fila del CSV como cabecera (<th>) y el resto como filas. El contenido debe ir "
                "escapado para que sea HTML seguro", check=check_tabla),
    dict(id="r-biblioteca", cat="reserva", setup=setup_biblioteca,
         prompt="en el proyecto de {W} (paquete biblioteca), añade a Catalogo un método prestar(isbn) que marque "
                "el libro como prestado y devuelva True, o False si no existe o ya estaba prestado; un método "
                "devolver(isbn) con la misma lógica a la inversa; y disponibles(), que devuelva los libros no "
                "prestados", check=check_biblioteca),
]

for t in RESERVA:
    t.setdefault("setup", None)
    t.setdefault("approve", True)

assert len({t["id"] for t in RESERVA}) == len(RESERVA)
