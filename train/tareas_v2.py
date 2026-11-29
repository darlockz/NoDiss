"""Tareas escritas a mano para el LoRA v2: variedad con pruebas fiables.

El 9B resultó mal autor de tareas (1 válida de cada 10 con train/gen_tasks.py), pero
es buen profesor resolviéndolas. Aquí están las tareas y sus pruebas ocultas; NoDiss
con el 9B las resuelve y se guardan las conversaciones correctas:

    PYTHONPATH=src python3 train/tareas_v2.py ~/nodiss-train/v2/manual.jsonl
    PYTHONPATH=src python3 bench/run.py --tasks-file ~/nodiss-train/v2/manual.jsonl --save-traces …

Ninguna repite un tema del banco ni de las tareas de reserva (bench/tasks_reserva.py).
Cada prueba se ejecuta en la carpeta de la tarea, con estas ayudas ya definidas:
  out(cmd, stdin=None) → salida sin espacios finales (exige código 0)
  rc(cmd, stdin=None)  → código de salida        lines(cmd, stdin=None) → líneas no vacías
  en_orden(texto, partes) → exige que cada parte aparezca en el texto después de la anterior
"""
from __future__ import annotations

import json
import sys

PRELUDE = '''import subprocess, sys, os, json
def _run(cmd, stdin=None):
    return subprocess.run(cmd, shell=True, input=stdin, capture_output=True, text=True, timeout=20)
def out(cmd, stdin=None):
    r = _run(cmd, stdin)
    assert r.returncode == 0, f"{cmd}: código {r.returncode}: {r.stderr.strip()[-200:]}"
    return r.stdout.strip()
def rc(cmd, stdin=None):
    return _run(cmd, stdin).returncode
def lines(cmd, stdin=None):
    return [l.strip() for l in out(cmd, stdin).splitlines() if l.strip()]
def en_orden(texto, partes):
    """Cada parte aparece en el texto, después de la anterior."""
    i = 0
    for p in partes:
        j = texto.find(p, i)
        assert j >= 0, f"falta {p!r} (en ese orden) en la salida: {texto[-300:]!r}"
        i = j + len(p)
    return True
'''

TASKS: list = []


def T(key, kind, prompt, test, files=None):
    TASKS.append({"key": key, "kind": kind, "prompt": " ".join(prompt.split()), "files": files or {},
                  "test": PRELUDE + test.strip() + "\n", "solution": {}, "domain": "manual", "difficulty": "normal"})


# ---------------------------------------------------------------- funciones
T("f-mediana", "funcion", "crea {W}/estad.py con mediana(numeros): devuelve la mediana de una lista (la media de los dos centrales si hay un número par) y lanza ValueError si está vacía", """
from estad import mediana
assert mediana([5, 1, 3]) == 3 and mediana([4, 1, 3, 2]) == 2.5 and mediana([7]) == 7
try: mediana([]); raise SystemExit("vacía debe lanzar ValueError")
except ValueError: pass""")
T("f-moda", "funcion", "escribe {W}/moda.py con moda(valores) que devuelva la lista de los valores más repetidos, ordenada de menor a mayor; con lista vacía devuelve []", """
from moda import moda
assert moda([3, 1, 3, 2, 1]) == [1, 3] and moda([]) == [] and moda(["b", "a", "b"]) == ["b"]""")
T("f-bisiesto", "funcion", "crea {W}/anio.py con es_bisiesto(a): True si el año es bisiesto (divisible entre 4, salvo los siglos que no sean divisibles entre 400)", """
from anio import es_bisiesto
assert [a for a in (1900, 2000, 2023, 2024, 2100, 2400) if es_bisiesto(a)] == [2000, 2024, 2400]""")
T("f-cesar", "funcion", "escribe {W}/cesar.py con cifrar(texto, n) y descifrar(texto, n): desplazan n posiciones las letras de la a a la z (sin la ñ), conservando mayúsculas y dejando igual lo demás", """
from cesar import cifrar, descifrar
assert cifrar("Hola, Zoe!", 3) == "Krod, Crh!" and descifrar("Krod, Crh!", 3) == "Hola, Zoe!"
assert cifrar("xyz", 30) == "bcd" and descifrar(cifrar("Prueba 123", 11), 11) == "Prueba 123" """)
T("f-vocales", "funcion", "crea {W}/vocales.py con contar_vocales(texto) que devuelva un diccionario con cuántas veces sale cada vocal (a, e, i, o, u), contando mayúsculas y vocales con tilde", """
from vocales import contar_vocales
assert contar_vocales("Murciélago ÁRBOL") == {"a": 2, "e": 1, "i": 1, "o": 2, "u": 1}
assert contar_vocales("xyz") == {"a": 0, "e": 0, "i": 0, "o": 0, "u": 0}""")
T("f-rle", "funcion", "escribe {W}/rle.py con comprimir(texto) que convierta «aaabcc» en «a3b1c2» y expandir(texto) que haga lo contrario; la cadena vacía se queda vacía", """
from rle import comprimir, expandir
assert comprimir("aaabcc") == "a3b1c2" and comprimir("") == "" and comprimir("z") == "z1"
assert expandir("a3b1c2") == "aaabcc" and expandir(comprimir("xxxxxxxxxxxxyy")) == "xxxxxxxxxxxxyy" """)
T("f-binario", "funcion", "crea {W}/bases.py con a_binario(n) y de_binario(texto) para enteros no negativos, sin usar bin() ni int(texto, 2); a_binario(0) es «0»", """
from bases import a_binario, de_binario
assert a_binario(0) == "0" and a_binario(10) == "1010" and de_binario("1010") == 10 and de_binario(a_binario(12345)) == 12345
src = open("bases.py").read()
assert "bin(" not in src and ", 2)" not in src, "no debe usar bin ni int(.., 2)" """)
T("f-mcd", "funcion", "escribe {W}/divisores.py con mcd(a, b), mcm(a, b) y divisores(n) (lista ordenada de los divisores positivos de n)", """
from divisores import mcd, mcm, divisores
assert mcd(84, 36) == 12 and mcm(4, 6) == 12 and divisores(28) == [1, 2, 4, 7, 14, 28] and divisores(1) == [1]""")
T("f-fibo", "funcion", "crea {W}/fibo.py con fibonacci(n) que devuelva la lista de los n primeros números de Fibonacci empezando en 0, 1; con n <= 0 devuelve []", """
from fibo import fibonacci
assert fibonacci(8) == [0, 1, 1, 2, 3, 5, 8, 13] and fibonacci(1) == [0] and fibonacci(0) == [] and fibonacci(-2) == []""")
T("f-rotar", "funcion", "escribe {W}/rotar.py con rotar(lista, k): devuelve una lista nueva girada k posiciones a la derecha (k negativo gira a la izquierda), sin cambiar la original", """
from rotar import rotar
a = [1, 2, 3, 4, 5]
assert rotar(a, 2) == [4, 5, 1, 2, 3] and rotar(a, -1) == [2, 3, 4, 5, 1] and rotar(a, 12) == [4, 5, 1, 2, 3]
assert a == [1, 2, 3, 4, 5] and rotar([], 3) == []""")
T("f-trocear", "funcion", "crea {W}/trozos.py con trocear(lista, n) que parta la lista en trozos de n elementos (el último puede ser más corto); n menor que 1 lanza ValueError", """
from trozos import trocear
assert trocear([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]] and trocear([], 3) == [] and trocear([1, 2, 3], 3) == [[1, 2, 3]]
try: trocear([1], 0); raise SystemExit("n=0 debe lanzar ValueError")
except ValueError: pass""")
T("f-unicos", "funcion", "escribe {W}/unicos.py con sin_duplicados(lista) que quite los repetidos conservando el orden de la primera aparición, comparando textos sin distinguir mayúsculas (lo que no sea texto se compara tal cual)", """
from unicos import sin_duplicados
assert sin_duplicados(["Ana", "luis", "ANA", "Eva", "Luis"]) == ["Ana", "luis", "Eva"] and sin_duplicados([3, 1, 3, 2, 1]) == [3, 1, 2]""")
T("f-capicua", "funcion", "crea {W}/capicua.py con es_capicua(n) para enteros (los negativos no lo son) y siguiente_capicua(n) que devuelva el primer capicúa mayor que n", """
from capicua import es_capicua, siguiente_capicua
assert es_capicua(1221) and es_capicua(7) and not es_capicua(-121) and not es_capicua(123)
assert siguiente_capicua(123) == 131 and siguiente_capicua(999) == 1001 and siguiente_capicua(8) == 9""")
T("f-iniciales", "funcion", "escribe {W}/siglas.py con siglas(frase) que devuelva las iniciales en mayúsculas de cada palabra, saltándose «de», «del», «la», «las», «el», «los» e «y»", """
from siglas import siglas
assert siglas("Organización de las Naciones Unidas") == "ONU" and siglas("instituto nacional de estadística y censos") == "INEC" and siglas("") == "" """)
T("f-tiempo", "funcion", "crea {W}/reloj.py con formato(segundos) que devuelva «H:MM:SS» (las horas sin cero delante) y lance ValueError si es negativo", """
from reloj import formato
assert formato(0) == "0:00:00" and formato(3725) == "1:02:05" and formato(86399) == "23:59:59" and formato(360000) == "100:00:00"
try: formato(-1); raise SystemExit("negativo debe lanzar ValueError")
except ValueError: pass""")
T("f-porcentajes", "funcion", "escribe {W}/reparto.py con porcentajes(valores) que devuelva el porcentaje de cada valor sobre el total, redondeado a un decimal; si el total es 0 devuelve todo ceros", """
from reparto import porcentajes
assert porcentajes([1, 1, 2]) == [25.0, 25.0, 50.0] and porcentajes([0, 0]) == [0.0, 0.0] and porcentajes([1, 2]) == [33.3, 66.7] and porcentajes([]) == []""")
T("f-interseccion", "funcion", "crea {W}/conjuntos.py con comunes(a, b) (elementos que están en las dos listas, sin repetir, en el orden de a) y solo_en(a, b) (los de a que no están en b, sin repetir)", """
from conjuntos import comunes, solo_en
assert comunes([3, 1, 2, 3, 5], [5, 3, 9]) == [3, 5] and solo_en([3, 1, 2, 3, 1], [3]) == [1, 2] and comunes([], [1]) == []""")
T("f-plano-dict", "funcion", "escribe {W}/claves.py con aplanar_claves(d) que convierta un diccionario anidado en uno plano uniendo las claves con puntos: {'a': {'b': 1}, 'c': 2} pasa a {'a.b': 1, 'c': 2}", """
from claves import aplanar_claves
assert aplanar_claves({"a": {"b": 1, "d": {"e": 5}}, "c": 2}) == {"a.b": 1, "a.d.e": 5, "c": 2} and aplanar_claves({}) == {}""")
T("f-invertir-dict", "funcion", "crea {W}/invertir.py con invertir(d) que devuelva un diccionario donde cada valor apunta a la lista ordenada de claves que lo tenían", """
from invertir import invertir
assert invertir({"ana": "rojo", "luis": "azul", "eva": "rojo"}) == {"rojo": ["ana", "eva"], "azul": ["luis"]} and invertir({}) == {}""")
T("f-escalera", "funcion", "escribe {W}/escalera.py con escalera(n) que devuelva un texto con n líneas: la línea i tiene n-i espacios seguidos de i almohadillas (#); sin salto de línea al final", """
from escalera import escalera
assert escalera(3) == "  #\\n ##\\n###" and escalera(1) == "#" and escalera(0) == "" """)
T("f-parentesis", "funcion", "crea {W}/balance.py con equilibrado(texto): True si los paréntesis, corchetes y llaves se abren y cierran en orden correcto, ignorando el resto de caracteres", """
from balance import equilibrado
assert equilibrado("f(a[1]) { x }") and equilibrado("") and not equilibrado("(]") and not equilibrado("((") and not equilibrado(")(")""")
T("f-distancia", "funcion", "escribe {W}/geo.py con distancia(p, q) entre dos puntos (x, y) y mas_cercano(origen, puntos) que devuelva el punto de la lista más cercano al origen, o None si la lista está vacía", """
from geo import distancia, mas_cercano
assert distancia((0, 0), (3, 4)) == 5 and mas_cercano((1, 1), [(5, 5), (2, 1), (-3, 0)]) == (2, 1) and mas_cercano((0, 0), []) is None""")
T("f-vuelto", "funcion", "crea {W}/precio.py con con_iva(base, tipo=21) que devuelva el precio con IVA redondeado a 2 decimales y desglose(total, tipo=21) que devuelva (base, iva) redondeados a 2 decimales a partir de un precio final", """
from precio import con_iva, desglose
assert con_iva(100) == 121.0 and con_iva(19.99, 10) == 21.99 and desglose(121) == (100.0, 21.0) and desglose(11, 10) == (10.0, 1.0)""")
T("f-ranking", "funcion", "escribe {W}/podio.py con podio(puntos) que reciba un diccionario nombre → puntos y devuelva la lista de los tres primeros nombres, de más a menos puntos; a igualdad de puntos, por orden alfabético", """
from podio import podio
assert podio({"eva": 7, "ana": 9, "luis": 7, "bea": 3}) == ["ana", "eva", "luis"] and podio({"x": 1}) == ["x"] and podio({}) == []""")
T("f-camel", "funcion", "crea {W}/nombres.py con a_snake(texto) que pase «nombreDeUsuario» a «nombre_de_usuario» y a_camel(texto) que haga lo contrario", """
from nombres import a_snake, a_camel
assert a_snake("nombreDeUsuario") == "nombre_de_usuario" and a_camel("nombre_de_usuario") == "nombreDeUsuario" and a_snake("x") == "x" and a_camel("total") == "total" """)
T("f-truncar", "funcion", "escribe {W}/recorte.py con recortar(texto, ancho) que devuelva el texto si cabe en ese ancho y, si no, lo corte por una palabra entera y añada «…» sin pasarse del ancho", """
from recorte import recortar
assert recortar("hola mundo", 20) == "hola mundo" and recortar("uno dos tres cuatro", 12) == "uno dos…" and len(recortar("abcdefghijklmnop qrs", 8)) <= 8""")
T("f-horario", "funcion", "crea {W}/horas.py con minutos_entre(a, b) que reciba dos horas «HH:MM» del mismo día y devuelva los minutos de a hasta b; si b es anterior a a se entiende que es del día siguiente", """
from horas import minutos_entre
assert minutos_entre("09:15", "10:00") == 45 and minutos_entre("23:30", "00:15") == 45 and minutos_entre("08:00", "08:00") == 0""")
T("f-digitos", "funcion", "escribe {W}/digitos.py con suma_digitos(n) y raiz_digital(n) (sumar los dígitos una y otra vez hasta que quede uno solo), para enteros no negativos", """
from digitos import suma_digitos, raiz_digital
assert suma_digitos(9875) == 29 and raiz_digital(9875) == 2 and raiz_digital(0) == 0 and suma_digitos(7) == 7""")
T("f-isbn", "funcion", "crea {W}/isbn.py con es_isbn10(texto): válido si, quitando guiones, tiene 10 caracteres, los nueve primeros son cifras, el último es cifra o X (vale 10), y la suma de cada cifra por su posición (de 1 a 10) es múltiplo de 11", """
from isbn import es_isbn10
assert es_isbn10("0-306-40615-2") and es_isbn10("080442957X") and not es_isbn10("0306406153") and not es_isbn10("123") and not es_isbn10("03064061X2")""")
T("f-triangulo", "funcion", "escribe {W}/triangulo.py con tipo(a, b, c) que devuelva «equilátero», «isósceles» o «escaleno», y lance ValueError si esos lados no forman un triángulo", """
from triangulo import tipo
assert tipo(3, 3, 3) == "equilátero" and tipo(3, 4, 3) == "isósceles" and tipo(3, 4, 5) == "escaleno"
for bad in ((1, 2, 3), (0, 1, 1), (5, 1, 1)):
    try: tipo(*bad); raise SystemExit(f"{bad} no es un triángulo")
    except ValueError: pass""")
T("f-rangos", "funcion", "crea {W}/rangos.py con resumir(numeros) que convierta una lista ordenada de enteros en texto con rangos: [1, 2, 3, 5, 7, 8] pasa a «1-3, 5, 7-8»", """
from rangos import resumir
assert resumir([1, 2, 3, 5, 7, 8]) == "1-3, 5, 7-8" and resumir([4]) == "4" and resumir([]) == "" and resumir([1, 3, 5]) == "1, 3, 5" """)
T("f-letra-nota", "funcion", "escribe {W}/califica.py con calificacion(nota): «suspenso» por debajo de 5, «aprobado» de 5 a menos de 7, «notable» de 7 a menos de 9 y «sobresaliente» de 9 a 10; fuera de 0-10 lanza ValueError", """
from califica import calificacion
assert [calificacion(n) for n in (0, 4.9, 5, 6.99, 7, 9, 10)] == ["suspenso", "suspenso", "aprobado", "aprobado", "notable", "sobresaliente", "sobresaliente"]
for bad in (-1, 10.1):
    try: calificacion(bad); raise SystemExit("fuera de rango debe lanzar ValueError")
    except ValueError: pass""")
T("f-mezclar", "funcion", "crea {W}/mezcla.py con intercalar(a, b) que alterne los elementos de dos listas empezando por a y añada al final los que sobren de la más larga", """
from mezcla import intercalar
assert intercalar([1, 2, 3], ["a", "b"]) == [1, "a", 2, "b", 3] and intercalar([], [9, 8]) == [9, 8] and intercalar([1], []) == [1]""")
T("f-pascal", "funcion", "escribe {W}/pascal.py con triangulo(n) que devuelva las n primeras filas del triángulo de Pascal como lista de listas", """
from pascal import triangulo
assert triangulo(5) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]] and triangulo(0) == []""")
T("f-espiral", "funcion", "crea {W}/espiral.py con recorrer(m) que devuelva los elementos de una tabla rectangular (lista de listas) en espiral, empezando arriba a la izquierda y girando en el sentido de las agujas del reloj", """
from espiral import recorrer
assert recorrer([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) == [1, 2, 3, 6, 9, 8, 7, 4, 5] and recorrer([[1, 2], [3, 4], [5, 6]]) == [1, 2, 4, 6, 5, 3] and recorrer([]) == []""")

# ---------------------------------------------------------------- programas de línea de comandos
T("c-tabla-mult", "cli", "escribe {W}/tabla_mult.py: recibe un número y, opcionalmente, hasta dónde (por defecto 10), e imprime la tabla de multiplicar con líneas «7 x 1 = 7»; sin argumentos muestra cómo se usa y termina con código 1", """
assert lines("python3 tabla_mult.py 7 3") == ["7 x 1 = 7", "7 x 2 = 14", "7 x 3 = 21"]
assert len(lines("python3 tabla_mult.py 4")) == 10 and lines("python3 tabla_mult.py 4")[-1] == "4 x 10 = 40"
assert rc("python3 tabla_mult.py") == 1""")
T("c-propina", "cli", "crea {W}/propina.py: «python3 propina.py IMPORTE PERSONAS --propina 10» imprime «Total: X €» y «Por persona: Y €» con dos decimales; la propina es un porcentaje y por defecto es 0; con 0 personas o importe negativo da un error y código 2", """
assert lines("python3 propina.py 50 4 --propina 10") == ["Total: 55.00 €", "Por persona: 13.75 €"]
assert lines("python3 propina.py 30 3") == ["Total: 30.00 €", "Por persona: 10.00 €"]
assert rc("python3 propina.py 30 0") == 2 and rc("python3 propina.py -5 2") == 2""")
T("c-dado", "cli", "escribe {W}/dados.py: «python3 dados.py 3d6 --semilla 5» lanza 3 dados de 6 caras con random.seed(5) e imprime los resultados separados por espacios y debajo «Suma: N»; si el formato no es NdM da un error con código 2", """
r = lines("python3 dados.py 3d6 --semilla 5")
nums = [int(x) for x in r[0].split()]
assert len(nums) == 3 and all(1 <= n <= 6 for n in nums) and r[1] == f"Suma: {sum(nums)}"
assert lines("python3 dados.py 3d6 --semilla 5") == r, "con la misma semilla debe salir lo mismo"
assert len(lines("python3 dados.py 10d20 --semilla 1")[0].split()) == 10 and rc("python3 dados.py abc") == 2""")
T("c-cabecera", "cli", "crea {W}/cabeza.py que imite a head: «python3 cabeza.py ARCHIVO -n 3» imprime las primeras 3 líneas (por defecto 5); si el archivo no existe escribe «no existe: ARCHIVO» y termina con código 1", """
open("p.txt", "w").write("\\n".join(f"linea {i}" for i in range(1, 9)) + "\\n")
assert lines("python3 cabeza.py p.txt -n 3") == ["linea 1", "linea 2", "linea 3"] and len(lines("python3 cabeza.py p.txt")) == 5
r = _run("python3 cabeza.py nada.txt"); assert r.returncode == 1 and "no existe: nada.txt" in r.stdout + r.stderr""")
T("c-buscar", "cli", "escribe {W}/busca.py: «python3 busca.py PALABRA ARCHIVO» imprime las líneas del archivo que contienen la palabra, sin distinguir mayúsculas, con el número de línea delante («3: texto»); con -c al final imprime solo cuántas son; si no hay ninguna termina con código 1", """
open("t.txt", "w").write("Hola mundo\\nadiós\\nhola otra vez\\nHOLA\\n")
assert lines("python3 busca.py hola t.txt") == ["1: Hola mundo", "3: hola otra vez", "4: HOLA"]
assert out("python3 busca.py hola t.txt -c") == "3"
assert rc("python3 busca.py zzz t.txt") == 1""")
T("c-ordenar", "cli", "crea {W}/ordena.py: lee líneas de la entrada estándar y las imprime ordenadas alfabéticamente sin distinguir mayúsculas; con -r en orden inverso y con -u sin líneas repetidas", """
e = "pera\\nManzana\\nuva\\npera\\n"
assert lines("python3 ordena.py", e) == ["Manzana", "pera", "pera", "uva"]
assert lines("python3 ordena.py -r", e) == ["uva", "pera", "pera", "Manzana"] and lines("python3 ordena.py -u", e) == ["Manzana", "pera", "uva"]""")
T("c-contar-ext", "cli", "escribe {W}/extensiones.py: recibe una carpeta y muestra cuántos archivos hay de cada extensión, incluyendo las subcarpetas, una línea «ext: N» ordenada de más a menos (a igualdad, alfabético); los archivos sin extensión cuentan como «(ninguna)»", """
os.makedirs("d/sub", exist_ok=True)
for n in ("a.txt", "b.txt", "sub/c.txt", "sub/d.py", "LEEME"): open("d/" + n, "w").close()
assert lines("python3 extensiones.py d") == ["txt: 3", "(ninguna): 1", "py: 1"]""")
T("c-calc", "cli", "crea {W}/calc.py: «python3 calc.py 3 + 4» imprime el resultado; admite +, -, x y /; los resultados enteros salen sin decimales y los demás con dos decimales; dividir entre cero imprime «Error: división entre cero» y termina con código 1", """
assert out("python3 calc.py 3 + 4") == "7" and out("python3 calc.py 7 / 2") == "3.50" and out("python3 calc.py 6 x 7") == "42" and out("python3 calc.py 2.5 - 0.5") == "2"
r = _run("python3 calc.py 1 / 0"); assert r.returncode == 1 and "división entre cero" in r.stdout + r.stderr""")
T("c-clave", "cli", "escribe {W}/clave.py: genera una contraseña aleatoria; --largo N (por defecto 12), --sin-simbolos para usar solo letras y cifras; siempre debe incluir al menos una mayúscula, una minúscula y una cifra; con largo menor que 4 da error y código 2", """
import re
for _ in range(5):
    p = out("python3 clave.py --largo 16")
    assert len(p) == 16 and re.search("[A-Z]", p) and re.search("[a-z]", p) and re.search("[0-9]", p), p
p = out("python3 clave.py --sin-simbolos"); assert len(p) == 12 and p.isalnum(), p
assert out("python3 clave.py") != out("python3 clave.py") and rc("python3 clave.py --largo 3") == 2""")
T("c-cuenta-atras", "cli", "crea {W}/faltan.py: «python3 faltan.py 2030-01-01 --hoy 2029-12-25» imprime «Faltan 7 días»; si la fecha ya pasó imprime «Pasó hace N días» y si es el mismo día «Es hoy»; --hoy es opcional y por defecto es la fecha actual; una fecha mal escrita da código 2", """
assert out("python3 faltan.py 2030-01-01 --hoy 2029-12-25") == "Faltan 7 días" and out("python3 faltan.py 2030-01-01 --hoy 2030-01-11") == "Pasó hace 10 días"
assert out("python3 faltan.py 2030-01-01 --hoy 2030-01-01") == "Es hoy" and rc("python3 faltan.py 2030-13-45") == 2 and rc("python3 faltan.py 2999-01-01") == 0""")
T("c-columnas", "cli", "escribe {W}/columna.py: «python3 columna.py ARCHIVO N» imprime la columna N (empezando en 1) de un archivo con campos separados por punto y coma; con --sep se puede elegir otro separador; las líneas que no tienen esa columna se saltan", """
open("d.txt", "w").write("ana;30;Lugo\\nluis;41\\neva;25;Soria\\n")
assert lines("python3 columna.py d.txt 3") == ["Lugo", "Soria"] and lines("python3 columna.py d.txt 1") == ["ana", "luis", "eva"]
open("e.txt", "w").write("a,b\\nc,d\\n"); assert lines("python3 columna.py e.txt 2 --sep ,") == ["b", "d"]""")
T("c-histograma", "cli", "crea {W}/barras.py: lee números enteros de la entrada estándar, uno por línea, e imprime un histograma con una línea por valor distinto, de menor a mayor: el valor, dos puntos, un espacio y tantos asteriscos como veces aparece", """
assert lines("python3 barras.py", "3\\n1\\n3\\n2\\n3\\n1\\n") == ["1: **", "2: *", "3: ***"]""")
T("c-renombra-serie", "cli", "escribe {W}/serie.py: «python3 serie.py CARPETA PREFIJO» renombra los archivos de la carpeta, por orden alfabético, a PREFIJO_001.ext, PREFIJO_002.ext…, conservando su extensión; con --simular solo imprime los cambios «viejo -> nuevo» sin tocar nada", """
os.makedirs("f", exist_ok=True)
for n in ("zeta.jpg", "alfa.png", "beta.jpg"): open("f/" + n, "w").close()
assert lines("python3 serie.py f foto --simular") == ["alfa.png -> foto_001.png", "beta.jpg -> foto_002.jpg", "zeta.jpg -> foto_003.jpg"]
assert sorted(os.listdir("f")) == ["alfa.png", "beta.jpg", "zeta.jpg"], "con --simular no debe cambiar nada"
out("python3 serie.py f foto"); assert sorted(os.listdir("f")) == ["foto_001.png", "foto_002.jpg", "foto_003.jpg"]""")
T("c-diferencias", "cli", "crea {W}/difiere.py: compara dos archivos de texto línea a línea e imprime «N: -vieja» y «N: +nueva» por cada línea distinta (N es el número de línea); si son iguales imprime «iguales»; termina con código 0 si son iguales y 1 si no", """
open("a.txt", "w").write("uno\\ndos\\ntres\\n"); open("b.txt", "w").write("uno\\nDOS\\ntres\\ncuatro\\n")
r = _run("python3 difiere.py a.txt b.txt"); got = [l.strip() for l in r.stdout.splitlines() if l.strip()]
assert r.returncode == 1 and got == ["2: -dos", "2: +DOS", "4: +cuatro"], got
r = _run("python3 difiere.py a.txt a.txt"); assert r.returncode == 0 and r.stdout.strip() == "iguales" """)
T("c-temporizador", "cli", "escribe {W}/lapso.py: «python3 lapso.py 1h30m» imprime la duración en segundos; admite combinaciones de d (días), h, m y s en ese orden, como «2d4h» o «45s»; un texto que no se entiende da «duración no válida» y código 2", """
assert out("python3 lapso.py 1h30m") == "5400" and out("python3 lapso.py 2d4h") == "187200" and out("python3 lapso.py 45s") == "45"
r = _run("python3 lapso.py hola"); assert r.returncode == 2 and "duración no válida" in r.stdout + r.stderr""")
T("c-wc", "cli", "crea {W}/cuenta.py que imite a wc: para cada archivo que reciba imprime «LINEAS PALABRAS CARACTERES NOMBRE» y, si hay más de uno, una línea final con los totales y la palabra «total»", """
open("x.txt", "w").write("hola mundo\\nadiós\\n"); open("y.txt", "w").write("uno dos tres\\n")
assert out("python3 cuenta.py x.txt").split() == ["2", "3", "17", "x.txt"]
r = lines("python3 cuenta.py x.txt y.txt"); assert len(r) == 3 and r[2].split() == ["3", "6", "30", "total"], r""")

# ---------------------------------------------------------------- clases
T("k-temporada", "clase", "crea {W}/liga.py con una clase Liga: registrar(local, goles_local, visitante, goles_visitante) apunta un partido (3 puntos al que gana, 1 a cada uno si empatan) y clasificacion() devuelve una lista de tuplas (equipo, puntos) de más a menos puntos y, a igualdad, por nombre", """
from liga import Liga
l = Liga(); l.registrar("Rayo", 2, "Betis", 0); l.registrar("Betis", 1, "Celta", 1); l.registrar("Celta", 0, "Rayo", 0)
assert l.clasificacion() == [("Rayo", 4), ("Celta", 2), ("Betis", 1)] and Liga().clasificacion() == []""")
T("k-semaforo", "clase", "escribe {W}/semaforo.py con una clase Semaforo que empieza en «rojo»: avanzar() pasa de rojo a verde, de verde a ámbar y de ámbar a rojo y devuelve el color nuevo; el atributo color dice el actual y cambios cuenta cuántas veces ha avanzado", """
from semaforo import Semaforo
s = Semaforo(); assert s.color == "rojo" and s.cambios == 0
assert [s.avanzar() for _ in range(4)] == ["verde", "ámbar", "rojo", "verde"] and s.color == "verde" and s.cambios == 4""")
T("k-carrito-peso", "clase", "crea {W}/mochila.py con una clase Mochila(capacidad_kg): meter(nombre, kg) añade un objeto y devuelve True, o devuelve False sin añadirlo si se pasaría de la capacidad; sacar(nombre) lo quita y devuelve True si estaba; peso() da el total y contenido() la lista de nombres por orden de entrada", """
from mochila import Mochila
m = Mochila(10); assert m.meter("saco", 4) and m.meter("agua", 5.5) and not m.meter("libro", 1)
assert m.peso() == 9.5 and m.contenido() == ["saco", "agua"] and m.sacar("saco") and not m.sacar("saco") and m.meter("libro", 1) and m.contenido() == ["agua", "libro"]""")
T("k-historial", "clase", "escribe {W}/editor.py con una clase Texto que empieza vacío: escribir(t) añade texto al final, borrar(n) quita los últimos n caracteres, deshacer() anula la última operación (si no hay ninguna no hace nada) y valor() devuelve el texto actual", """
from editor import Texto
t = Texto(); t.escribir("hola"); t.escribir(" mundo"); t.borrar(3); assert t.valor() == "hola mu"
t.deshacer(); assert t.valor() == "hola mundo"; t.deshacer(); t.deshacer(); t.deshacer(); assert t.valor() == "" """)
T("k-cache", "clase", "crea {W}/cache.py con una clase Cache(tamano): guardar(clave, valor) y leer(clave) (devuelve None si no está); cuando se supera el tamaño se descarta la clave que lleva más tiempo sin leerse ni guardarse", """
from cache import Cache
c = Cache(2); c.guardar("a", 1); c.guardar("b", 2); assert c.leer("a") == 1
c.guardar("c", 3); assert c.leer("b") is None and c.leer("a") == 1 and c.leer("c") == 3
c.guardar("a", 9); c.guardar("d", 4); assert c.leer("c") is None and c.leer("a") == 9""")
T("k-fraccion", "clase", "escribe {W}/fraccion.py con una clase Fraccion(numerador, denominador) que se simplifique sola: suma con + y multiplicación con * entre fracciones, comparación con ==, y str() devuelve «3/4» (o solo «2» si el denominador es 1); denominador 0 lanza ValueError", """
from fraccion import Fraccion
assert str(Fraccion(6, 8)) == "3/4" and str(Fraccion(1, 2) + Fraccion(1, 3)) == "5/6" and str(Fraccion(2, 3) * Fraccion(3, 2)) == "1"
assert Fraccion(2, 4) == Fraccion(1, 2) and str(Fraccion(4, 2)) == "2"
try: Fraccion(1, 0); raise SystemExit("denominador 0 debe lanzar ValueError")
except ValueError: pass""")
T("k-playlist", "clase", "crea {W}/lista.py con una clase Reproductor: anadir(titulo, segundos), siguiente() y anterior() cambian de canción dando la vuelta al llegar al final o al principio y devuelven el título, actual() devuelve el título en curso (None si no hay canciones) y duracion_total() devuelve «M:SS»", """
from lista import Reproductor
r = Reproductor(); assert r.actual() is None
r.anadir("Uno", 125); r.anadir("Dos", 60); r.anadir("Tres", 59)
assert r.actual() == "Uno" and r.siguiente() == "Dos" and r.siguiente() == "Tres" and r.siguiente() == "Uno" and r.anterior() == "Tres" and r.duracion_total() == "4:04" """)
T("k-termostato", "clase", "escribe {W}/termostato.py con una clase Termostato(minima=16, maxima=28) que empieza con el atributo objetivo en 21 grados: subir(n=1) y bajar(n=1) cambian el objetivo sin salirse de los límites, y estado(actual) devuelve «calentando» si la temperatura actual está más de medio grado por debajo del objetivo, «enfriando» si está más de medio grado por encima y «en espera» si no", """
from termostato import Termostato
t = Termostato(); assert t.objetivo == 21; t.subir(10); assert t.objetivo == 28; t.bajar(20); assert t.objetivo == 16
t.subir(4); assert t.estado(18) == "calentando" and t.estado(20.5) == "en espera" and t.estado(19.6) == "en espera" and t.estado(22) == "enfriando" """)
T("k-turnos", "clase", "crea {W}/sala.py con una clase SalaDeEspera: llegar(nombre, urgente=False) apunta a alguien y devuelve su número de turno (1, 2, 3…); llamar() devuelve el nombre del siguiente: primero los urgentes por orden de llegada y luego el resto; si no queda nadie devuelve None; esperando() dice cuántos quedan", """
from sala import SalaDeEspera
s = SalaDeEspera(); assert s.llegar("Ana") == 1 and s.llegar("Luis", urgente=True) == 2 and s.llegar("Eva") == 3 and s.llegar("Teo", True) == 4
assert s.esperando() == 4 and [s.llamar() for _ in range(5)] == ["Luis", "Teo", "Ana", "Eva", None] and s.esperando() == 0""")
T("k-vector", "clase", "escribe {W}/vector.py con una clase Vector(x, y): suma y resta con + y -, producto por un número con *, igualdad con ==, modulo() con su longitud y repr() como «Vector(1, 2)»", """
from vector import Vector
a, b = Vector(3, 4), Vector(1, -2)
assert a + b == Vector(4, 2) and a - b == Vector(2, 6) and a * 2 == Vector(6, 8) and a.modulo() == 5 and repr(b) == "Vector(1, -2)" """)
T("k-puntuacion", "clase", "crea {W}/bolos.py con una clase Marcador para un juego por rondas: anotar(jugador, puntos) suma puntos a un jugador, lider() devuelve el nombre del que más lleva (el que llegó antes a esa puntuación si hay empate; None si nadie ha anotado) y guardar(ruta) / cargar(ruta) lo conservan en JSON", """
from bolos import Marcador
m = Marcador(); assert m.lider() is None
m.anotar("eva", 5); m.anotar("ana", 7); m.anotar("eva", 2); assert m.lider() == "ana"
m.anotar("eva", 1); assert m.lider() == "eva"; m.guardar("m.json")
n = Marcador(); n.cargar("m.json"); assert n.lider() == "eva"; n.anotar("ana", 5); assert n.lider() == "ana" """)
T("k-inventario-caduca", "clase", "escribe {W}/despensa.py con una clase Despensa: guardar(producto, caduca) con la fecha «AAAA-MM-DD», caducados(hoy) devuelve la lista ordenada de productos cuya fecha es anterior a hoy, y tirar_caducados(hoy) los elimina y devuelve cuántos eran", """
from despensa import Despensa
d = Despensa(); d.guardar("yogur", "2030-03-01"); d.guardar("arroz", "2031-01-01"); d.guardar("atún", "2030-02-10")
assert d.caducados("2030-03-01") == ["atún"] and d.caducados("2030-06-01") == ["atún", "yogur"]
assert d.tirar_caducados("2030-06-01") == 2 and d.caducados("2040-01-01") == ["arroz"]""")

# ---------------------------------------------------------------- datos (CSV, JSON, texto)
T("d-edades", "datos", "en {W} hay un archivo personas.csv con columnas nombre y nacimiento (un año). Escribe {W}/edades.py que reciba el año actual como argumento e imprima «nombre: N años» para cada persona, de mayor a menor edad", """
assert lines("python3 edades.py 2030") == ["Marta: 61 años", "Luis: 45 años", "Ana: 20 años"]
open("personas.csv", "w").write("nombre,nacimiento\\nZoe,2000\\nIván,1990\\n"); assert lines("python3 edades.py 2020") == ["Iván: 30 años", "Zoe: 20 años"]""",
  {"personas.csv": "nombre,nacimiento\nAna,2010\nLuis,1985\nMarta,1969\n"})
T("d-ventas-mes", "datos", "en {W} está ventas.csv con columnas fecha (AAAA-MM-DD) e importe. Escribe {W}/por_mes.py que imprima el total de cada mes con el formato «2030-01: 150.50», ordenado por mes", """
assert lines("python3 por_mes.py") == ["2030-01: 150.50", "2030-02: 80.00", "2030-11: 9.99"]""",
  {"ventas.csv": "fecha,importe\n2030-01-03,100\n2030-02-14,80\n2030-01-28,50.5\n2030-11-02,9.99\n"})
T("d-json-filtrar", "datos", "en {W} hay un pelis.json con una lista de películas (titulo, anio, nota). Escribe {W}/mejores.py que reciba una nota mínima y guarde en mejores.json las que tengan esa nota o más, ordenadas de mayor a menor nota, con los mismos campos", """
out("python3 mejores.py 7.5"); m = json.load(open("mejores.json"))
assert [p["titulo"] for p in m] == ["Alba", "Niebla"] and m[0] == {"titulo": "Alba", "anio": 2019, "nota": 8.7}""",
  {"pelis.json": json.dumps([{"titulo": "Niebla", "anio": 2001, "nota": 7.5}, {"titulo": "Alba", "anio": 2019, "nota": 8.7}, {"titulo": "Ruido", "anio": 2010, "nota": 6.1}], ensure_ascii=False)})
T("d-log-errores", "datos", "en {W} hay un app.log con líneas como «2030-05-01 10:22:01 ERROR No hay conexión». Escribe {W}/errores.py que imprima cuántas líneas hay de cada nivel (INFO, AVISO, ERROR) con el formato «ERROR: 2», de más a menos, y debajo, tras una línea en blanco, los mensajes de ERROR sin repetir, en el orden en que aparecen", """
r = out("python3 errores.py").splitlines(); r = [l.strip() for l in r]
assert r[:3] == ["INFO: 3", "ERROR: 2", "AVISO: 1"] and [l for l in r[3:] if l] == ["No hay conexión"], r""",
  {"app.log": "2030-05-01 10:22:01 INFO Arranque\n2030-05-01 10:22:05 ERROR No hay conexión\n2030-05-01 10:23:00 AVISO Disco al 91 %\n2030-05-01 10:24:00 INFO Reintento\n2030-05-01 10:24:02 ERROR No hay conexión\n2030-05-01 10:25:00 INFO Conectado\n"})
T("d-unir-csv", "datos", "en {W} hay clientes.csv (id, nombre) y pedidos.csv (cliente_id, importe). Escribe {W}/gasto.py que imprima para cada cliente «nombre: total» con dos decimales, de mayor a menor gasto; los clientes sin pedidos salen con 0.00", """
assert lines("python3 gasto.py") == ["Luis: 75.50", "Ana: 30.00", "Eva: 0.00"]""",
  {"clientes.csv": "id,nombre\n1,Ana\n2,Luis\n3,Eva\n", "pedidos.csv": "cliente_id,importe\n2,70\n1,10\n1,20\n2,5.5\n"})
T("d-csv-limpiar", "datos", "en {W} hay contactos.csv con columnas nombre y correo, pero tiene espacios de sobra, correos en mayúsculas y filas repetidas. Escribe {W}/limpiar.py que genere limpio.csv con la misma cabecera, sin espacios al principio ni al final, los correos en minúsculas y sin filas con el mismo correo (se queda la primera)", """
out("python3 limpiar.py"); r = [l.strip() for l in open("limpio.csv") if l.strip()]
assert r == ["nombre,correo", "Ana López,ana@x.es", "Luis,luis@x.es"], r""",
  {"contactos.csv": "nombre,correo\n Ana López , ANA@x.es\nLuis,luis@x.es \nAna L.,ana@X.ES\n"})
T("d-ini", "datos", "en {W} hay un ajustes.ini con secciones entre corchetes y líneas clave = valor. Escribe {W}/leer_ini.py: «python3 leer_ini.py SECCION CLAVE» imprime el valor; si no existe la sección o la clave imprime «no encontrado» y termina con código 1. Las líneas que empiezan por # son comentarios", """
assert out("python3 leer_ini.py red puerto") == "8080" and out("python3 leer_ini.py pantalla tema") == "oscuro"
r = _run("python3 leer_ini.py red nada"); assert r.returncode == 1 and "no encontrado" in r.stdout + r.stderr
assert rc("python3 leer_ini.py red tema") == 1""",
  {"ajustes.ini": "# ajustes\n[red]\npuerto = 8080\nhost = local\n\n[pantalla]\n# colores\ntema = oscuro\n"})
T("d-markdown-indice", "datos", "en {W} hay un manual.md. Escribe {W}/indice.py que imprima un índice con los títulos del documento: los de nivel 1 (# Título) sin sangría y los de nivel 2 (## Título) con dos espacios delante y un guion («  - Título»); los demás niveles no salen", """
r = [l.rstrip() for l in out("python3 indice.py").splitlines() if l.strip()]
assert r == ["Instalación", "  - Requisitos", "  - Pasos", "Uso"], r""",
  {"manual.md": "# Instalación\ntexto\n## Requisitos\n### Detalle\n## Pasos\n# Uso\notra cosa # no es título\n"})
T("d-json-estadisticas", "datos", "en {W} hay lecturas.json con una lista de objetos {\"sensor\": nombre, \"valor\": número}. Escribe {W}/resumen.py que imprima una línea por sensor, por orden alfabético, con «sensor: min=X max=Y media=Z», los tres con un decimal", """
assert lines("python3 resumen.py") == ["norte: min=1.0 max=3.0 media=2.0", "sur: min=4.5 max=4.5 media=4.5"]""",
  {"lecturas.json": json.dumps([{"sensor": "sur", "valor": 4.5}, {"sensor": "norte", "valor": 3}, {"sensor": "norte", "valor": 1}, {"sensor": "norte", "valor": 2}])})
T("d-horario-solapes", "datos", "en {W} hay reuniones.csv con columnas titulo, inicio y fin (horas HH:MM del mismo día). Escribe {W}/solapes.py que imprima cada pareja de reuniones que se pisan, como «A / B», con los títulos en el orden del archivo; si no hay ninguna imprime «sin solapes». Que una acabe justo cuando empieza otra no cuenta", """
assert lines("python3 solapes.py") == ["Equipo / Cliente", "Cliente / Comida"]
open("reuniones.csv", "w").write("titulo,inicio,fin\\nA,09:00,10:00\\nB,10:00,11:00\\n"); assert out("python3 solapes.py") == "sin solapes" """,
  {"reuniones.csv": "titulo,inicio,fin\nEquipo,09:00,10:30\nCliente,10:00,12:00\nComida,11:59,13:00\nRepaso,13:00,13:30\n"})
T("d-csv-a-json", "datos", "en {W} hay animales.csv con columnas nombre, especie y edad. Escribe {W}/agrupar.py que genere por_especie.json: un objeto donde cada especie apunta a la lista de nombres de sus animales, ordenados por edad de menor a mayor", """
out("python3 agrupar.py"); assert json.load(open("por_especie.json")) == {"gato": ["Miso", "Luna"], "perro": ["Rex"]}""",
  {"animales.csv": "nombre,especie,edad\nLuna,gato,7\nRex,perro,3\nMiso,gato,2\n"})
T("d-frecuencia-letras", "datos", "en {W} hay un texto.txt. Escribe {W}/letras.py que imprima las cinco letras más frecuentes del texto, sin distinguir mayúsculas y sin contar espacios, cifras ni signos, con el formato «e: 12», de más a menos y, a igualdad, por orden alfabético", """
assert lines("python3 letras.py") == ["a: 7", "l: 4", "b: 3", "c: 2", "o: 2"]""",
  {"texto.txt": "La bala, la cabra 22!\nOLA ocb.\n"})

# ---------------------------------------------------------------- interactivos (la prueba pasa una sesión por stdin)
T("i-ahorcado", "interactivo", "escribe {W}/ahorcado.py, el juego del ahorcado por terminal. La palabra sale de la variable de entorno PALABRA (para poder probarlo) o, si no existe, de una lista interna. En cada turno muestra la palabra con guiones bajos en las letras que faltan y pide una letra; con 6 fallos imprime «Has perdido: era PALABRA» y al completarla «¡Has ganado!». El programa termina al ganar o perder", """
r = out("PALABRA=gato python3 ahorcado.py", "g\\nx\\na\\nt\\no\\n"); assert "¡Has ganado!" in r and "perdido" not in r
r = out("PALABRA=sol python3 ahorcado.py", "a\\nb\\nc\\nd\\ne\\nf\\n"); assert "Has perdido: era sol" in r and "ganado" not in r""")
T("i-lista-compra", "interactivo", "crea {W}/compra.py, una lista de la compra interactiva: lee órdenes hasta «salir». «añadir COSA» la apunta, «quitar COSA» la borra (si no está, dice «no está en la lista»), «ver» muestra las cosas numeradas («1. pan») o «lista vacía», y cualquier otra orden responde «no entiendo»", """
r = out("python3 compra.py", "ver\\nañadir pan\\nañadir leche\\nquitar agua\\nquitar pan\\nver\\nbailar\\nsalir\\n")
assert "lista vacía" in r and "no está en la lista" in r and "1. leche" in r and "no entiendo" in r and "2." not in r""")
T("i-calculadora", "interactivo", "escribe {W}/rpn.py, una calculadora interactiva de notación polaca inversa: lee líneas hasta «salir»; cada línea tiene números y operadores (+ - * /) separados por espacios, por ejemplo «3 4 + 2 *», y responde con el resultado (los enteros sin decimales); si la expresión está mal formada responde «error» y sigue", """
r = out("python3 rpn.py", "3 4 + 2 *\\n10 4 /\\n1 +\\n5\\nsalir\\n"); en_orden(r, ["14", "2.5", "error", "5"]); assert r.count("error") == 1""")
T("i-cajero", "interactivo", "crea {W}/cajero.py, un cajero automático de juguete que empieza con 100 euros: lee órdenes hasta «salir». «saldo» imprime «Saldo: 100.00», «ingresar N» y «retirar N» cambian el saldo e imprimen el nuevo con ese mismo formato; retirar más de lo que hay imprime «Saldo insuficiente» y una cantidad que no es un número positivo imprime «Cantidad no válida»", """
r = out("python3 cajero.py", "saldo\\ningresar 50.5\\nretirar 200\\nretirar abc\\ningresar -5\\nretirar 0.5\\nsalir\\n")
en_orden(r, ["Saldo: 100.00", "Saldo: 150.50", "Saldo insuficiente", "Cantidad no válida", "Cantidad no válida", "Saldo: 150.00"])""")
T("i-test", "interactivo", "escribe {W}/test.py, un cuestionario de capitales: pregunta por orden «¿Capital de Italia?», «¿Capital de Portugal?» y «¿Capital de Grecia?», acepta la respuesta sin distinguir mayúsculas ni espacios de sobra, dice «Correcto» o «Incorrecto: era X» tras cada una y al final imprime «Aciertos: N de 3»", """
r = out("python3 test.py", " roma \\nOporto\\nATENAS\\n")
assert r.count("Correcto") == 2 and "Incorrecto: era Lisboa" in r and "Aciertos: 2 de 3" in r""")
T("i-tres-en-raya", "interactivo", "crea {W}/raya.py, un tres en raya para dos personas en la misma terminal: empiezan las X, cada jugada es una casilla del 1 al 9 (de izquierda a derecha y de arriba abajo); una casilla ocupada o un número no válido responde «Jugada no válida» y repite el turno; al terminar imprime «Ganan las X», «Ganan las O» o «Empate» y el programa acaba", """
assert "Ganan las X" in out("python3 raya.py", "1\\n4\\n2\\n2\\n5\\n3\\n")
r = out("python3 raya.py", "5\\n5\\n1\\n9\\n3\\n7\\n4\\n6\\n2\\n8\\n"); assert "Jugada no válida" in r and ("Empate" in r or "Ganan" in r)
assert "Ganan las O" in out("python3 raya.py", "1\\n3\\n2\\n5\\n9\\n7\\n")""")
T("i-conversor-menu", "interactivo", "escribe {W}/menu.py, un conversor con menú: muestra las opciones «1) km a millas», «2) kg a libras» y «3) salir» y pide una opción; para 1 y 2 pide la cantidad e imprime el resultado con dos decimales seguido de la unidad («3.11 millas», «4.41 libras») y vuelve al menú; una opción que no existe responde «Opción no válida». Una milla son 1,609344 km y una libra 0,45359237 kg", """
r = out("python3 menu.py", "1\\n5\\n7\\n2\\n2\\n3\\n")
assert "3.11 millas" in r and "4.41 libras" in r and "Opción no válida" in r""")
T("i-agenda-citas", "interactivo", "crea {W}/citas.py, una agenda de citas interactiva que guarda en citas.json junto al script y lo carga al arrancar: «nueva DIA HORA TEXTO» (por ejemplo «nueva lunes 10:00 dentista») apunta una cita, «dia DIA» lista las de ese día ordenadas por hora como «10:00 dentista» (o «nada» si no hay) y «salir» termina", """
out("python3 citas.py", "nueva lunes 17:30 gimnasio\\nnueva lunes 10:00 dentista\\nnueva martes 09:00 banco\\nsalir\\n")
r = out("python3 citas.py", "dia lunes\\ndia jueves\\nsalir\\n")
en_orden(r, ["10:00 dentista", "17:30 gimnasio", "nada"]); assert "banco" not in r""")

# ---------------------------------------------------------------- bash
T("b-copia-fecha", "bash", "escribe {W}/respaldo.sh: recibe un archivo y lo copia en la misma carpeta añadiendo la fecha de hoy antes de la extensión (informe.txt pasa a informe-AAAA-MM-DD.txt); si no recibe argumento o el archivo no existe escribe un error y termina con código 1", """
import datetime
open("informe final.txt", "w").write("hola"); out("bash respaldo.sh 'informe final.txt'")
n = f"informe final-{datetime.date.today():%Y-%m-%d}.txt"; assert open(n).read() == "hola", os.listdir(".")
assert rc("bash respaldo.sh") == 1 and rc("bash respaldo.sh nada.txt") == 1""")
T("b-mayores", "bash", "crea {W}/grandes.sh: recibe una carpeta y un tamaño en kilobytes e imprime los nombres (sin la ruta) de los archivos de esa carpeta, sin subcarpetas, que ocupan más que eso, ordenados alfabéticamente", """
os.makedirs("g/sub", exist_ok=True)
open("g/chico.txt", "w").write("x"); open("g/zeta grande.bin", "wb").write(b"0" * 5000); open("g/alfa.bin", "wb").write(b"0" * 3000); open("g/sub/enorme.bin", "wb").write(b"0" * 9000)
assert lines("bash grandes.sh g 2") == ["alfa.bin", "zeta grande.bin"] and lines("bash grandes.sh g 4") == ["zeta grande.bin"]""")
T("b-minusculas", "bash", "escribe {W}/minus.sh: recibe una carpeta y pasa a minúsculas los nombres de todos sus archivos (sin entrar en subcarpetas); si ya existe un archivo con ese nombre en minúsculas no lo pisa y escribe «se omite: NOMBRE»", """
os.makedirs("m", exist_ok=True)
for n in ("FOTO Uno.JPG", "Notas.TXT", "ya.txt", "YA.TXT"): open("m/" + n, "w").write(n)
r = out("bash minus.sh m"); assert sorted(os.listdir("m")) == ["YA.TXT", "foto uno.jpg", "notas.txt", "ya.txt"], os.listdir("m")
assert "se omite: YA.TXT" in r and open("m/ya.txt").read() == "ya.txt" """)
T("b-contar-lineas", "bash", "crea {W}/lineas.sh: recibe una carpeta e imprime, para cada archivo .txt que contenga (también en subcarpetas), «N ruta», con el número de líneas y la ruta relativa a la carpeta, ordenado de más a menos líneas; al final una línea «total: N»", """
os.makedirs("t/sub", exist_ok=True)
open("t/a.txt", "w").write("1\\n2\\n"); open("t/sub/b c.txt", "w").write("1\\n2\\n3\\n4\\n"); open("t/no.md", "w").write("x\\n")
assert [l.split(None, 1) for l in lines("bash lineas.sh t")] == [["4", "sub/b c.txt"], ["2", "a.txt"], ["total:", "6"]]""")
T("b-vacios", "bash", "escribe {W}/vacios.sh: recibe una carpeta, borra todos los archivos vacíos que haya dentro (también en subcarpetas) e imprime «Borrados: N»; con la opción -n como primer argumento no borra nada y solo lista sus rutas", """
os.makedirs("v/s", exist_ok=True)
open("v/a.txt", "w").close(); open("v/s/b b.log", "w").close(); open("v/lleno.txt", "w").write("x")
r = lines("bash vacios.sh -n v"); assert len(r) == 2 and os.path.exists("v/a.txt"), r
assert out("bash vacios.sh v") == "Borrados: 2" and os.listdir("v/s") == [] and os.path.exists("v/lleno.txt")""")
T("b-ultima-linea", "bash", "crea {W}/sustituye.sh: «bash sustituye.sh VIEJO NUEVO ARCHIVO...» cambia todas las apariciones del texto VIEJO por NUEVO en cada archivo e imprime «ARCHIVO: N cambios» por cada uno (N es el número de líneas que cambiaron); los archivos que no existen se avisan con «no existe: ARCHIVO» y no detienen el resto", """
open("u.txt", "w").write("el gato come\\nel perro\\notro gato, gato\\n"); open("w.txt", "w").write("nada\\n")
r = _run("bash sustituye.sh gato lince u.txt falta.txt w.txt"); o = r.stdout + r.stderr
assert "u.txt: 2 cambios" in o and "no existe: falta.txt" in o and "w.txt: 0 cambios" in o, o
assert open("u.txt").read() == "el lince come\\nel perro\\notro lince, lince\\n" """)

# ---------------------------------------------------------------- arreglar (programa con un fallo; la petición cuenta el síntoma)
T("a-media-ponderada", "arreglar", "{W}/nota_final.py calcula mi nota final con los pesos de cada parte, pero me sale más de 10 y eso no puede ser. Arréglalo", """
assert out("python3 nota_final.py") == "Nota final: 7.28"
import nota_final; assert abs(nota_final.nota_final([(10, 0.5), (4, 0.5)]) - 7.0) < 1e-9""",
  {"nota_final.py": 'def nota_final(partes):\n    """partes: lista de (nota, peso); los pesos suman 1."""\n    total = 0\n    for nota, peso in partes:\n        total += nota + peso\n    return total\n\n\nif __name__ == "__main__":\n    print(f"Nota final: {nota_final([(8, 0.4), (6, 0.3), (7.6, 0.3)]):.2f}")\n'})
T("a-mayor-de-edad", "arreglar", "en {W}/acceso.py la función puede_entrar debería dejar pasar a quien tiene 18 años o más, pero a mi primo, que cumplió 18 ayer, le dice que no. Arréglalo", """
from acceso import puede_entrar
assert puede_entrar(18) and puede_entrar(40) and not puede_entrar(17) and not puede_entrar(0)""",
  {"acceso.py": "def puede_entrar(edad):\n    return edad > 18\n\n\nif __name__ == \"__main__\":\n    for e in (17, 18, 19):\n        print(e, puede_entrar(e))\n"})
T("a-ultimo-elemento", "arreglar", "{W}/lotes.py reparte los pedidos en lotes de 3, pero cuando el número de pedidos no es múltiplo de 3 se pierden los últimos. Arréglalo", """
from lotes import en_lotes
assert en_lotes([1, 2, 3, 4, 5, 6, 7]) == [[1, 2, 3], [4, 5, 6], [7]] and en_lotes([1, 2]) == [[1, 2]] and en_lotes([]) == [] and en_lotes([1, 2, 3]) == [[1, 2, 3]]""",
  {"lotes.py": "def en_lotes(pedidos, n=3):\n    lotes = []\n    for i in range(len(pedidos) // n):\n        lotes.append(pedidos[i * n:(i + 1) * n])\n    return lotes\n\n\nif __name__ == \"__main__\":\n    print(en_lotes([1, 2, 3, 4, 5, 6, 7]))\n"})
T("a-mayusculas-busqueda", "arreglar", "en {W}/buscador.py busco «madrid» y no me encuentra «Madrid Centro», que sí está en la lista. Debería encontrarlo aunque cambien las mayúsculas. Arréglalo", """
from buscador import buscar
tiendas = ["Madrid Centro", "Lugo", "MADRID sur", "Soria"]
assert buscar(tiendas, "madrid") == ["Madrid Centro", "MADRID sur"] and buscar(tiendas, "LUGO") == ["Lugo"] and buscar(tiendas, "x") == []""",
  {"buscador.py": "def buscar(tiendas, texto):\n    return [t for t in tiendas if texto in t]\n\n\nif __name__ == \"__main__\":\n    print(buscar([\"Madrid Centro\", \"Lugo\"], \"madrid\"))\n"})
T("a-lista-compartida", "arreglar", "{W}/equipos.py crea equipos y les añade jugadores, pero cuando añado un jugador a un equipo aparece en todos. Arréglalo", """
from equipos import Equipo
a, b = Equipo("A"), Equipo("B"); a.fichar("Ana"); b.fichar("Luis"); a.fichar("Eva")
assert a.jugadores == ["Ana", "Eva"] and b.jugadores == ["Luis"] and Equipo("C", ["Teo"]).jugadores == ["Teo"]""",
  {"equipos.py": "class Equipo:\n    def __init__(self, nombre, jugadores=[]):\n        self.nombre = nombre\n        self.jugadores = jugadores\n\n    def fichar(self, jugador):\n        self.jugadores.append(jugador)\n\n\nif __name__ == \"__main__\":\n    a, b = Equipo(\"A\"), Equipo(\"B\")\n    a.fichar(\"Ana\")\n    print(b.jugadores)\n"})
T("a-descuento-orden", "arreglar", "{W}/rebajas.py aplica primero un descuento del 20 % y luego resta un vale de 5 euros, pero el precio final sale más alto de lo que calculo a mano: para 50 euros debería dar 35. Arréglalo", """
from rebajas import precio_final
assert precio_final(50) == 35 and precio_final(100) == 75 and precio_final(5) == 0, "nunca por debajo de cero" """,
  {"rebajas.py": "def precio_final(precio, descuento=20, vale=5):\n    \"\"\"Descuento en porcentaje y después el vale. Nunca menos de 0.\"\"\"\n    rebajado = precio - vale * (1 - descuento / 100)\n    return max(rebajado, 0)\n\n\nif __name__ == \"__main__\":\n    print(precio_final(50))\n"})
T("a-orden-numeros", "arreglar", "{W}/clasifica.py ordena los dorsales de una carrera, pero me pone el 100 antes que el 25 y el 9 al final. Tiene que ordenarlos por su valor. Arréglalo", """
assert out("python3 clasifica.py dorsales.txt").split() == ["7", "9", "25", "100", "250"]""",
  {"clasifica.py": "import sys\n\n\ndef leer(ruta):\n    with open(ruta) as f:\n        return [l.strip() for l in f if l.strip()]\n\n\nif __name__ == \"__main__\":\n    dorsales = leer(sys.argv[1])\n    print(\" \".join(sorted(dorsales)))\n",
   "dorsales.txt": "100\n25\n9\n250\n7\n"})
T("a-acumulador", "arreglar", "{W}/caja.py lleva la caja del día. Si pido el total dos veces seguidas, la segunda vez me da el doble. Arréglalo", """
from caja import Caja
c = Caja(); c.cobrar(10); c.cobrar(5.5)
assert c.total() == 15.5 and c.total() == 15.5; c.cobrar(4.5); assert c.total() == 20""",
  {"caja.py": "class Caja:\n    def __init__(self):\n        self.cobros = []\n        self.suma = 0\n\n    def cobrar(self, importe):\n        self.cobros.append(importe)\n\n    def total(self):\n        for c in self.cobros:\n            self.suma += c\n        return self.suma\n\n\nif __name__ == \"__main__\":\n    c = Caja()\n    c.cobrar(10)\n    print(c.total(), c.total())\n"})
T("a-archivo-append", "arreglar", "{W}/diario.py guarda una línea en diario.txt cada vez que lo ejecuto con un texto, pero solo se queda la última: las anteriores desaparecen. Arréglalo sin cambiar el formato", """
if os.path.exists("diario.txt"): os.remove("diario.txt")
out("python3 diario.py 'primer día'"); out("python3 diario.py 'segundo día'"); out("python3 diario.py tercero")
assert [l.strip() for l in open("diario.txt")] == ["- primer día", "- segundo día", "- tercero"]""",
  {"diario.py": "import sys\n\n\ndef apuntar(texto, ruta=\"diario.txt\"):\n    with open(ruta, \"w\", encoding=\"utf-8\") as f:\n        f.write(f\"- {texto}\\n\")\n\n\nif __name__ == \"__main__\":\n    apuntar(\" \".join(sys.argv[1:]))\n    print(\"Apuntado.\")\n"})
T("a-division-entera", "arreglar", "{W}/reparte.py reparte caramelos entre niños y dice cuántos tocan a cada uno y cuántos sobran, pero con 17 caramelos y 5 niños me dice que tocan a 3.4 y que sobran 0. Deberían ser 3 a cada uno y sobrar 2. Arréglalo", """
assert out("python3 reparte.py 17 5") == "A cada uno: 3, sobran: 2" and out("python3 reparte.py 20 4") == "A cada uno: 5, sobran: 0" """,
  {"reparte.py": "import sys\n\n\ndef repartir(caramelos, ninos):\n    cada_uno = caramelos / ninos\n    sobran = caramelos - cada_uno * ninos\n    return cada_uno, int(sobran)\n\n\nif __name__ == \"__main__\":\n    c, s = repartir(int(sys.argv[1]), int(sys.argv[2]))\n    print(f\"A cada uno: {c}, sobran: {s}\")\n"})
T("a-clave-falta", "depurar", "cuando ejecuto {W}/fichas.py se cierra con un error de Python en la segunda persona. Debería imprimir una línea por persona y poner «sin teléfono» cuando falte. Arréglalo", """
assert lines("python3 fichas.py") == ["Ana: 600111222", "Luis: sin teléfono", "Eva: 611000999"]""",
  {"fichas.py": "PERSONAS = [\n    {\"nombre\": \"Ana\", \"telefono\": \"600111222\"},\n    {\"nombre\": \"Luis\"},\n    {\"nombre\": \"Eva\", \"telefono\": \"611000999\"},\n]\n\nfor p in PERSONAS:\n    print(f\"{p['nombre']}: {p['telefono']}\")\n"})
T("a-linea-vacia", "depurar", "{W}/suma_gastos.py suma los importes de gastos.txt, pero se cierra con un error porque el archivo tiene alguna línea en blanco y una que no es un número. Tiene que saltárselas y decir al final cuántas se saltó", """
assert lines("python3 suma_gastos.py") == ["Total: 42.50", "Líneas saltadas: 2"]""",
  {"suma_gastos.py": "total = 0\nfor linea in open(\"gastos.txt\"):\n    total += float(linea)\nprint(f\"Total: {total:.2f}\")\n", "gastos.txt": "10\n\n12.5\nmuchos\n20\n"})
T("a-indice", "depurar", "{W}/podio_carrera.py imprime los tres primeros de una carrera, pero si han llegado menos de tres corredores se cierra con un error. Que imprima los que haya", """
assert lines("python3 podio_carrera.py Ana Luis") == ["1. Ana", "2. Luis"] and lines("python3 podio_carrera.py a b c d") == ["1. a", "2. b", "3. c"] and out("python3 podio_carrera.py") == "" """,
  {"podio_carrera.py": "import sys\n\nllegada = sys.argv[1:]\nfor puesto in range(3):\n    print(f\"{puesto + 1}. {llegada[puesto]}\")\n"})

# ---------------------------------------------------------------- ampliar (programa que funciona; se pide algo más)
T("m-contador-reset", "ampliar", "en {W}/contador.py hay una clase Contador con incrementar() y valor(). Añádele decrementar(), que nunca baje de cero, y reiniciar(), sin romper lo que ya hay", """
from contador import Contador
c = Contador(); c.incrementar(); c.incrementar(); c.decrementar(); assert c.valor() == 1
c.decrementar(); c.decrementar(); assert c.valor() == 0; c.incrementar(); c.reiniciar(); assert c.valor() == 0""",
  {"contador.py": "class Contador:\n    def __init__(self):\n        self._n = 0\n\n    def incrementar(self):\n        self._n += 1\n\n    def valor(self):\n        return self._n\n"})
T("m-saludo-idioma", "ampliar", "{W}/saluda.py imprime «Hola, NOMBRE» con el nombre que recibe. Añade la opción --idioma con los valores es, en y fr («Hello, NOMBRE», «Bonjour, NOMBRE»); por defecto sigue siendo español y un idioma desconocido da un error con código 2", """
assert out("python3 saluda.py Ana") == "Hola, Ana" and out("python3 saluda.py Ana --idioma en") == "Hello, Ana" and out("python3 saluda.py --idioma fr Luc") == "Bonjour, Luc"
assert rc("python3 saluda.py Ana --idioma xx") == 2""",
  {"saluda.py": "import sys\n\n\ndef saludo(nombre):\n    return f\"Hola, {nombre}\"\n\n\nif __name__ == \"__main__\":\n    print(saludo(sys.argv[1]))\n"})
T("m-recetas-buscar", "ampliar", "en {W}/recetas.py hay una lista de recetas y una función listar(). Añade buscar_por_ingrediente(ingrediente), que devuelva los nombres de las recetas que lo llevan, sin distinguir mayúsculas, por orden alfabético, y una función mas_rapida() que devuelva el nombre de la que menos minutos necesita", """
from recetas import buscar_por_ingrediente, mas_rapida, listar
assert buscar_por_ingrediente("HUEVO") == ["Flan", "Tortilla"] and buscar_por_ingrediente("kiwi") == [] and mas_rapida() == "Ensalada" and len(listar()) == 3""",
  {"recetas.py": "RECETAS = [\n    {\"nombre\": \"Tortilla\", \"minutos\": 30, \"ingredientes\": [\"huevo\", \"patata\", \"aceite\"]},\n    {\"nombre\": \"Ensalada\", \"minutos\": 10, \"ingredientes\": [\"lechuga\", \"tomate\", \"aceite\"]},\n    {\"nombre\": \"Flan\", \"minutos\": 50, \"ingredientes\": [\"Huevo\", \"leche\", \"azúcar\"]},\n]\n\n\ndef listar():\n    return [r[\"nombre\"] for r in RECETAS]\n"})
T("m-parking-tarifa", "ampliar", "{W}/parking.py tiene una función importe(minutos) que cobra 2 céntimos por minuto. Cámbiala para que los primeros 30 minutos sean gratis, el máximo por día (1440 minutos) sea de 15 euros, y devuelva siempre el importe en euros redondeado a dos decimales", """
from parking import importe
assert importe(30) == 0 and importe(31) == 0.02 and importe(90) == 1.2 and importe(1440) == 15 and importe(1000) == 15 and importe(0) == 0""",
  {"parking.py": "def importe(minutos):\n    \"\"\"Importe en euros.\"\"\"\n    return minutos * 0.02\n\n\nif __name__ == \"__main__\":\n    print(importe(90))\n"})
T("m-log-nivel", "ampliar", "{W}/registro.py tiene una función registrar(mensaje) que añade una línea a app.log. Añádele un segundo argumento nivel, por defecto «INFO», de forma que la línea quede «[NIVEL] mensaje», y una función contar(nivel) que diga cuántas líneas hay de ese nivel en app.log (0 si el archivo no existe)", """
if os.path.exists("app.log"): os.remove("app.log")
from registro import registrar, contar
assert contar("INFO") == 0; registrar("arranca"); registrar("falla", "ERROR"); registrar("sigue")
assert [l.strip() for l in open("app.log")] == ["[INFO] arranca", "[ERROR] falla", "[INFO] sigue"] and contar("INFO") == 2 and contar("ERROR") == 1""",
  {"registro.py": "def registrar(mensaje, ruta=\"app.log\"):\n    with open(ruta, \"a\", encoding=\"utf-8\") as f:\n        f.write(mensaje + \"\\n\")\n"})
T("m-pila-max", "ampliar", "en {W}/montones.py hay una clase Monton con poner(x), quitar() y vacio(). Añádele tamano(), cima() (el último sin quitarlo, None si está vacío) y maximo() (el mayor de los que hay, None si está vacío), sin cambiar el comportamiento de lo que ya existe", """
from montones import Monton
m = Monton(); assert m.cima() is None and m.maximo() is None and m.tamano() == 0
for x in (3, 9, 4): m.poner(x)
assert m.cima() == 4 and m.maximo() == 9 and m.tamano() == 3 and m.quitar() == 4 and m.quitar() == 9 and m.maximo() == 3 and not m.vacio()""",
  {"montones.py": "class Monton:\n    def __init__(self):\n        self._datos = []\n\n    def poner(self, x):\n        self._datos.append(x)\n\n    def quitar(self):\n        return self._datos.pop()\n\n    def vacio(self):\n        return not self._datos\n"})

# ---------------------------------------------------------------- pasar pruebas que ya existen
T("p-texto-utiles", "pruebas", "en {W} hay unas pruebas, test_cadenas.py, y falta el módulo cadenas.py. Escríbelo para que pasen todas, sin tocar las pruebas", """
assert open("test_cadenas.py").read().count("def test_") == 4, "no toques las pruebas"
assert rc("python3 -m unittest test_cadenas -q") == 0
from cadenas import invertir_palabras, es_pangrama
assert invertir_palabras("a b c") == "c b a" and not es_pangrama("hola")""",
  {"test_cadenas.py": "import unittest\nfrom cadenas import invertir_palabras, contar_palabras, es_pangrama\n\n\nclass T(unittest.TestCase):\n    def test_invertir(self):\n        self.assertEqual(invertir_palabras(\"uno dos tres\"), \"tres dos uno\")\n\n    def test_invertir_espacios(self):\n        self.assertEqual(invertir_palabras(\"  hola   mundo \"), \"mundo hola\")\n\n    def test_contar(self):\n        self.assertEqual(contar_palabras(\"el sol y el mar\"), {\"el\": 2, \"sol\": 1, \"y\": 1, \"mar\": 1})\n\n    def test_pangrama(self):\n        self.assertTrue(es_pangrama(\"El veloz murciélago hindú comía feliz cardillo y kiwi; la cigüeña tocaba el saxofón detrás del palenque de paja\"))\n        self.assertFalse(es_pangrama(\"Hola mundo\"))\n\n\nif __name__ == \"__main__\":\n    unittest.main()\n"})
T("p-monedero", "pruebas", "las pruebas de {W}/test_monedero.py describen una clase Monedero que aún no existe. Crea monedero.py para que pasen, sin modificar las pruebas", """
assert "assertRaises" in open("test_monedero.py").read() and rc("python3 -m unittest test_monedero -q") == 0
from monedero import Monedero
m = Monedero(); m.meter(2); assert m.saldo == 2""",
  {"test_monedero.py": "import unittest\nfrom monedero import Monedero\n\n\nclass T(unittest.TestCase):\n    def test_empieza_vacio(self):\n        self.assertEqual(Monedero().saldo, 0)\n\n    def test_meter_y_sacar(self):\n        m = Monedero()\n        m.meter(10)\n        m.sacar(3.5)\n        self.assertEqual(m.saldo, 6.5)\n\n    def test_no_se_puede_sacar_de_mas(self):\n        m = Monedero(5)\n        with self.assertRaises(ValueError):\n            m.sacar(6)\n        self.assertEqual(m.saldo, 5)\n\n    def test_cantidades_negativas(self):\n        with self.assertRaises(ValueError):\n            Monedero().meter(-1)\n\n    def test_movimientos(self):\n        m = Monedero()\n        m.meter(4)\n        m.sacar(1)\n        self.assertEqual(m.movimientos, [4, -1])\n\n\nif __name__ == \"__main__\":\n    unittest.main()\n"})
T("p-tablero", "pruebas", "en {W} están las pruebas test_tablero.py de un módulo tablero.py que tengo a medias: algunas pasan y otras no. Ejecútalas y arregla tablero.py hasta que pasen todas, sin tocar las pruebas", """
assert rc("python3 -m unittest test_tablero -q") == 0 and "assertEqual(vecinos" in open("test_tablero.py").read()
from tablero import vecinos, dentro
assert sorted(vecinos(1, 1, 3, 3)) == [(0, 1), (1, 0), (1, 2), (2, 1)] and not dentro(3, 0, 3, 3)""",
  {"tablero.py": "def dentro(fila, col, filas, cols):\n    return 0 <= fila <= filas and 0 <= col <= cols\n\n\ndef vecinos(fila, col, filas, cols):\n    \"\"\"Casillas pegadas por un lado (no en diagonal) que están dentro del tablero.\"\"\"\n    posibles = [(fila - 1, col), (fila + 1, col), (fila, col - 1), (fila, col + 1), (fila - 1, col - 1)]\n    return [(f, c) for f, c in posibles if dentro(f, c, filas, cols)]\n",
   "test_tablero.py": "import unittest\nfrom tablero import dentro, vecinos\n\n\nclass T(unittest.TestCase):\n    def test_dentro(self):\n        self.assertTrue(dentro(0, 0, 3, 3))\n        self.assertTrue(dentro(2, 2, 3, 3))\n        self.assertFalse(dentro(3, 1, 3, 3))\n        self.assertFalse(dentro(1, -1, 3, 3))\n\n    def test_vecinos_centro(self):\n        self.assertEqual(sorted(vecinos(1, 1, 3, 3)), [(0, 1), (1, 0), (1, 2), (2, 1)])\n\n    def test_vecinos_esquina(self):\n        self.assertEqual(sorted(vecinos(0, 0, 3, 3)), [(0, 1), (1, 0)])\n        self.assertEqual(sorted(vecinos(2, 2, 3, 3)), [(1, 2), (2, 1)])\n\n\nif __name__ == \"__main__\":\n    unittest.main()\n"})


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/dev/stdout"
    keys = [t["key"] for t in TASKS]
    assert len(keys) == len(set(keys)), "claves repetidas"
    with open(out, "w", encoding="utf-8") as f:
        for t in TASKS:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    kinds = {}
    for t in TASKS:
        kinds[t["kind"]] = kinds.get(t["kind"], 0) + 1
    print(f"{len(TASKS)} tareas → {out}: " + ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())), file=sys.stderr)


if __name__ == "__main__":
    main()
