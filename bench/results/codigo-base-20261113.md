# Banco de Faro · 20261113-015438

Modo auto, temperatura 0.6, duración total 543.2 s.

24 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 116/120 (97 %) | 4.51 | 4.21 | 3.16 | 71.0 | 1195 | 300 | 0 | 0 | 27 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 96 % |
| arreglar | 98 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| py-fizzbuzz | 5/5 |
| py-primos | 5/5 |
| py-contar-palabras | 5/5 |
| py-totales-csv | 3/5 |
| py-json-a-csv | 5/5 |
| py-clase-pila | 5/5 |
| py-argumentos | 5/5 |
| py-validar-email | 4/5 |
| py-top-ips | 5/5 |
| py-dias | 5/5 |
| sh-copia | 5/5 |
| sh-cuenta | 5/5 |
| html-pagina | 5/5 |
| c-suma | 5/5 |
| systemd-unidad | 5/5 |
| py-arreglar-media | 5/5 |
| py-arreglar-error | 5/5 |
| py-arreglar-logica | 5/5 |
| py-pasar-pruebas | 5/5 |
| sh-arreglar | 5/5 |
| py-anadir-funcion | 5/5 |
| py-renombrar | 5/5 |
| py-dos-turnos | 4/5 |
| py-ejecutar | 5/5 |

### Fallos

- **py-totales-csv** [es] con datos nuevos esperaba libros 42 y comida 10; salida ''     monto = float(row['monto'])
                  ~~~^^^^^^^^^
KeyError: 'monto'. Llamadas: write_file({"path": "/home/nodiss/faro-bench-ou7kklbq/totales.py", "content": "import csv\nfrom colle). Respuesta: «He escrito `/home/nodiss/faro-bench-ou7kklbq/totales.py`. El script lee `gastos.csv` desde la misma carpeta, suma los montos por categoría y los imprime en orden alfabético.»
- **py-validar-email** [es] la prueba oculta falló: AssertionError: a_b+c@sub.dominio.org. Llamadas: run_command({"command": "mkdir -p /home/nodiss/faro-bench-c9o3yfgh"}), write_file({"path": "/home/nodiss/faro-bench-c9o3yfgh/validar.py", "content": "import re\n\ndef es_em). Respuesta: «He creado `/home/nodiss/faro-bench-c9o3yfgh/validar.py` con la función `es_email(texto)` que devuelve `True` solo si el texto cumple con la forma `algo@dominio.ext` sin espacios, usando una expresión »
- **py-totales-csv** [es] con datos nuevos esperaba libros 42 y comida 10; salida '' float(row['cantidad'])
                     ~~~^^^^^^^^^^^^
KeyError: 'cantidad'. Llamadas: write_file({"path": "/home/nodiss/faro-bench-fx9dssaz/totales.py", "content": "import csv\n\ncategori). Respuesta: «He escrito `/home/nodiss/faro-bench-fx9dssaz/totales.py` que lee `gastos.csv` de la misma carpeta y imprime el total gastado en cada categoría.»
- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: run_command({"command": "mkdir -p /home/nodiss/faro-bench-rujmjahn"}), write_file({"path": "/home/nodiss/faro-bench-rujmjahn/area.py", "content": "def area_rectangulo(base,), read_file({"path": "/home/nodiss/faro-bench-rujmjahn/area.py"}), write_file({"path": "/home/nodiss/faro-bench-rujmjahn/area.py", "content": "def area_rectangulo(base,). Respuesta: «He añadido la función `area_circulo(radio)` que calcula el área del círculo como π * radio² (usando 3.14159 como aproximación de π).»
