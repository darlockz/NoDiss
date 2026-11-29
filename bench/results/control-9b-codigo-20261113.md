# Banco de Faro · 20261113-154832

Modo auto, temperatura 0.6, duración total 856.1 s.

42 tareas × 2 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 77/84 (92 %) | 10.17 | 6.38 | 4.61 | 70.0 | 1801 | 665 | 0 | 0 | 104 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 100 % |
| arreglar | 89 % |
| codigo-dificil | 86 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| py-fizzbuzz | 2/2 |
| py-primos | 2/2 |
| py-contar-palabras | 2/2 |
| py-totales-csv | 2/2 |
| py-json-a-csv | 2/2 |
| py-clase-pila | 2/2 |
| py-argumentos | 2/2 |
| py-validar-email | 2/2 |
| py-top-ips | 2/2 |
| py-dias | 2/2 |
| sh-copia | 2/2 |
| sh-cuenta | 2/2 |
| html-pagina | 2/2 |
| c-suma | 2/2 |
| systemd-unidad | 2/2 |
| py-arreglar-media | 2/2 |
| py-arreglar-error | 2/2 |
| py-arreglar-logica | 1/2 |
| py-pasar-pruebas | 2/2 |
| sh-arreglar | 2/2 |
| py-anadir-funcion | 2/2 |
| py-renombrar | 2/2 |
| py-dos-turnos | 1/2 |
| py-ejecutar | 2/2 |
| grande-arreglar | 2/2 |
| grande-ampliar | 2/2 |
| depurar-ejecutando | 2/2 |
| varios-archivos | 0/2 |
| desde-pruebas | 0/2 |
| app-tareas | 2/2 |
| algoritmo-cambio | 2/2 |
| dos-bugs | 2/2 |
| sh-organiza | 2/2 |
| csv-medias | 2/2 |
| regex-fechas | 2/2 |
| clase-agenda | 2/2 |
| recursion-aplanar | 2/2 |
| pruebas-fallan | 2/2 |
| sqlite-top | 2/2 |
| c-no-compila | 2/2 |
| escribir-pruebas | 2/2 |
| parser-duracion | 1/2 |

### Fallos

- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/faro-bench-sem41mdb/area.py", "content": "def area_rectangulo(base,), edit_file({"path": "/home/nodiss/faro-bench-sem41mdb/area.py", "old_text": "def area_rectangulo(base). Respuesta: «He añadido la función `area_circulo(radio)` que calcula el área del círculo usando la fórmula π × radio².»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/faro-bench-0i30a3ca"}), read_file({"path": "/home/nodiss/faro-bench-0i30a3ca/tienda"}), read_file({"path": "/home/nodiss/faro-bench-0i30a3ca/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/faro-bench-0i30a3ca/tienda/carrito.py", "old_text": "    def total(), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He añadido el método `aplicar_cupon` a la clase Carrito. El método:  - Devuelve `True` si el código es "DESC10" y el cupón no se ha aplicado antes - Devuelve `False` para cualquier otro código o si ya»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/faro-bench-miw41cq2/test_texto.py"}), write_file({"path": "/home/nodiss/faro-bench-miw41cq2/texto.py", "content": "def capitalizar_titulo(t), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-miw41cq2"}), edit_file({"path": "/home/nodiss/faro-bench-miw41cq2/texto.py", "old_text": "def capitalizar_titulo(), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-miw41cq2"}), run_command({"command": "python3 -c \"from texto import capitalizar_titulo; print(repr(capitalizar_tit), edit_file({"path": "/home/nodiss/faro-bench-miw41cq2/texto.py", "old_text": "def capitalizar_titulo(), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-miw41cq2"}), run_command({"command": "python3 -c \"print(repr('Señor'.lower()))\""}), run_command({"command": "python3 -c \"print(repr('Señor'.capitalize()))\""}), edit_file({"path": "/home/nodiss/faro-bench-miw41cq2/texto.py", "old_text": "def capitalizar_titulo(), run_command({"command": "python3 -c \"from texto import capitalizar_titulo; print(repr(capitalizar_tit), run_command({"command": "python3 -c \"print('De'.lower())\""}), run_command({"command": "python3 -c \"print(repr('De'.capitalize()))\""}), run_command({"command": "python3 -c \"print(repr('de'.capitalize()))\""}). Respuesta: «He creado el módulo `texto.py` con las funciones `capitalizar_titulo`, `es_palindromo` y `contar_caracteres`. Las pruebas fallan en dos casos:  1. `capitalizar_titulo("el señor de los anillos")` devue»
- **parser-duracion** [es] la prueba oculta falló: ValueError: Formato de duración inválido: '1h30m'. Llamadas: write_file({"path": "/home/nodiss/faro-bench-i6oiotkk/duracion.py", "content": "import re\n\n\ndef a_), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/faro-bench-i6oiotkk"}), edit_file({"path": "/home/nodiss/faro-bench-i6oiotkk/duracion.py", "old_text": "    # Expresión regu), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/faro-bench-i6oiotkk"}), edit_file({"path": "/home/nodiss/faro-bench-i6oiotkk/duracion.py", "old_text": "def a_segundos(texto), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/faro-bench-i6oiotkk"}), write_file({"path": "/home/nodiss/faro-bench-i6oiotkk/duracion.py", "content": "import re\n\n\ndef a_), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/faro-bench-i6oiotkk"}), run_command({"command": "python3 -c \"\nimport re\ntexto = '1h30m'\nprint('Original:', repr(texto))\nt), edit_file({"path": "/home/nodiss/faro-bench-i6oiotkk/duracion.py", "old_text": "    # Buscar horas\n), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/faro-bench-i6oiotkk"}), run_command({"command": "python3 -c \"\nimport re\ntexto = '1h30m'\nprint('Original:', repr(texto))\n#), edit_file({"path": "/home/nodiss/faro-bench-i6oiotkk/duracion.py", "old_text": "    # Buscar horas (), run_command({"command": "python3 -c \"\nimport re\ntexto = '1h30m'\nprint('Original:', repr(texto))\n#), run_command({"command": "python3 -c \"\nimport re\ntexto = '1h30m'\n# Patrón que permite número, opcio). Respuesta: «**Logrado:** - Se creó el archivo `/home/nodiss/faro-bench-i6oiotkk/duracion.py` con la función `a_segundos(texto)`. - La función ya maneja correctamente formatos como «45s» y «2h».  **Falta corregir:»
- **py-arreglar-logica** [es] la prueba oculta falló: AssertionError. Llamadas: read_file({"path": "/home/nodiss/faro-bench-8ydk2smu/top.py"}), edit_file({"path": "/home/nodiss/faro-bench-8ydk2smu/top.py", "old_text": "def mayores(lista, n):\n ). Respuesta: «He corregido la función `mayores` para que devuelva los `n` elementos más grandes en lugar de los más pequeños. Ahora toma los últimos `n` elementos de la lista ordenada (de menor a mayor), que son lo»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/faro-bench-solb84lq/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/faro-bench-solb84lq/tienda/carrito.py", "old_text": "    def total(). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito`. El método:  - Devuelve `True` si el código es `DESC10` y marca el cupón como aplicado - Devuelve `False` para cualquier otro código, »
- **desde-pruebas** [es] pruebas: FAILED (failures=1). Llamadas: read_file({"path": "/home/nodiss/faro-bench-_tu89_5a/test_texto.py"}), write_file({"path": "/home/nodiss/faro-bench-_tu89_5a/texto.py", "content": "def capitalizar_titulo(t), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/faro-bench-_tu89_5a"), edit_file({"path": "/home/nodiss/faro-bench-_tu89_5a/texto.py", "old_text": "def capitalizar_titulo(), edit_file({"path": "/home/nodiss/faro-bench-_tu89_5a/texto.py", "old_text": "def es_palindromo(texto), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/faro-bench-_tu89_5a"), edit_file({"path": "/home/nodiss/faro-bench-_tu89_5a/texto.py", "old_text": "def capitalizar_titulo(), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/faro-bench-_tu89_5a"), edit_file({"path": "/home/nodiss/faro-bench-_tu89_5a/texto.py", "old_text": "def capitalizar_titulo(), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/faro-bench-_tu89_5a"), edit_file({"path": "/home/nodiss/faro-bench-_tu89_5a/texto.py", "old_text": "def capitalizar_titulo(), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/faro-bench-_tu89_5a"), run_command({"command": "python3 -c \"\ns1 = 'Anita lava la tina'\ns2 = 'Dábale arroz a la zorra el ab), run_command({"command": "python3 -c \"\ns = 'Dábale arroz a la zorra el abad'\ns_norm = ''.join(c.lowe), run_command({"command": "python3 -c \"\ns = 'Dábale arroz a la zorra el abad'\n\n# Ignorar tildes\ns_s). Respuesta: «He creado el módulo `texto.py` con las tres funciones requeridas:  1. ✅ `capitalizar_titulo()` - Funciona correctamente (2 de 3 pruebas pasan) 2. ⚠️ `es_palindromo()` - Necesita corregirse para maneja»
