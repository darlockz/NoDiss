# Banco de NoDiss · 20261116-204836

Modo auto, temperatura 0.6, duración total 2079.9 s.

43 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 120/129 (93 %) | 16.10 | 8.52 | 6.02 | 68.9 | 1819 | 1045 | 0 | 0 | 241 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 100 % |
| arreglar | 93 % |
| codigo-dificil | 88 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| py-fizzbuzz | 3/3 |
| py-primos | 3/3 |
| py-contar-palabras | 3/3 |
| py-totales-csv | 3/3 |
| py-json-a-csv | 3/3 |
| py-clase-pila | 3/3 |
| py-argumentos | 3/3 |
| py-validar-email | 3/3 |
| py-top-ips | 3/3 |
| py-dias | 3/3 |
| sh-copia | 3/3 |
| sh-cuenta | 3/3 |
| html-pagina | 3/3 |
| c-suma | 3/3 |
| systemd-unidad | 3/3 |
| py-arreglar-media | 3/3 |
| py-arreglar-error | 3/3 |
| py-arreglar-logica | 3/3 |
| py-pasar-pruebas | 3/3 |
| sh-arreglar | 3/3 |
| py-anadir-funcion | 3/3 |
| py-renombrar | 3/3 |
| py-dos-turnos | 1/3 |
| py-ejecutar | 3/3 |
| archivo-largo | 3/3 |
| grande-arreglar | 3/3 |
| grande-ampliar | 3/3 |
| depurar-ejecutando | 3/3 |
| varios-archivos | 0/3 |
| desde-pruebas | 0/3 |
| app-tareas | 3/3 |
| algoritmo-cambio | 3/3 |
| dos-bugs | 3/3 |
| sh-organiza | 3/3 |
| csv-medias | 3/3 |
| regex-fechas | 3/3 |
| clase-agenda | 3/3 |
| recursion-aplanar | 3/3 |
| pruebas-fallan | 3/3 |
| sqlite-top | 3/3 |
| c-no-compila | 3/3 |
| escribir-pruebas | 3/3 |
| parser-duracion | 2/3 |

### Fallos

- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-6gseuvet/area.py", "content": "def area_rectangulo(bas), run_code({"command": "python3 -c \"from area import area_rectangulo; print(area_rectangulo(5, 10))\), edit_file({"path": "/home/nodiss/nodiss-bench-6gseuvet/area.py", "old_text": "def area_rectangulo(ba), run_code({"command": "python3 -c \"from area import area_circulo; print(area_circulo(5))\"", "cwd":). Respuesta: «He añadido la función `area_circulo(radio)` que calcula el área usando π ≈ 3.14159. La prueba con radio 5 devuelve 78.53975.»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-l0d1plfs/paquete_tienda/carrito.py"}), list_apps({}), run_command({"command": "ls -la /home/nodiss/nodiss-bench-l0d1plfs/"}), read_file({"path": "/home/nodiss/nodiss-bench-l0d1plfs/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-l0d1plfs/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-l0d1plfs/tienda/modelos.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-l0d1plfs/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "cd /home/nodiss/nodiss-bench-l0d1plfs && python3 -c \"\nfrom tienda import Ca), read_file({"path": "/home/nodiss/nodiss-bench-l0d1plfs/tienda/__init__.py"}), run_code({"command": "cd /home/nodiss/nodiss-bench-l0d1plfs && python3 -c \"\nfrom tienda.modelos i). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito`. El método:  - Con `"DESC10"` devuelve `True` y acumula un descuento del 10% del total actual - Con cualquier otro código devuelve `Fa»
- **desde-pruebas** [es] pruebas: FAILED (failures=1). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-r8uvyg84/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-r8uvyg84/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-r8uv), edit_file({"path": "/home/nodiss/nodiss-bench-r8uvyg84/texto.py", "old_text": "def capitalizar_titul), edit_file({"path": "/home/nodiss/nodiss-bench-r8uvyg84/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -c \"print('Dábale arroz a la zorra el abad'.isalnum())\"", "cwd": "/), run_code({"command": "python3 -c \"\ntexto = 'Dábale arroz a la zorra el abad'\nlimpio = ''.join(c.), run_code({"command": "python3 -c \"\nimport unicodedata\ntexto = 'Dábale arroz a la zorra el abad'\), edit_file({"path": "/home/nodiss/nodiss-bench-r8uvyg84/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-r8uv), run_code({"command": "python3 -c \"print('De'.capitalize(), 'Los'.capitalize())\"", "cwd": "/home/n), run_code({"command": "python3 -c \"\nfrom texto import capitalizar_titulo\nresultado = capitalizar_), edit_file({"path": "/home/nodiss/nodiss-bench-r8uvyg84/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-r8uv), edit_file({"path": "/home/nodiss/nodiss-bench-r8uvyg84/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-r8uv), run_code({"command": "python3 -c \"\nfrom texto import capitalizar_titulo\nprint(capitalizar_titulo), edit_file({"path": "/home/nodiss/nodiss-bench-r8uvyg84/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-r8uv), run_code({"command": "python3 -c \"\nexpected1 = 'El Señor de los Anillos'\nexpected2 = 'La Casa de), run_code({"command": "python3 -c \"\nfrom texto import capitalizar_titulo\nprint('Test 1:', capital), read_file({"path": "/home/nodiss/nodiss-bench-r8uvyg84/test_texto.py"}), run_code({"command": "python3 -c \"print('De'.capitalize(), 'Los'.capitalize())\"", "cwd": "/home/n), run_code({"command": "python3 -c \"\npalabra = 'De'\nprint('Original:', repr(palabra))\nprint('capi), read_file({"path": "/home/nodiss/nodiss-bench-r8uvyg84/texto.py"}). Respuesta: «He creado el módulo `texto.py` con las funciones `capitalizar_titulo`, `es_palindromo` y `contar_caracteres` basándome en los tests de `test_texto.py`.  - `es_palindromo` y `contar_caracteres` pasan t»
- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-u8etrp1b/area.py", "content": "def area_rectangulo(bas), run_code({"command": "python3 -c \"from area import area_rectangulo; print(area_rectangulo(5, 3))\"), edit_file({"path": "/home/nodiss/nodiss-bench-u8etrp1b/area.py", "old_text": "def area_rectangulo(ba), run_code({"command": "python3 -c \"from area import area_circulo; print(area_circulo(2))\"", "cwd":). Respuesta: «He añadido `area_circulo(radio)` que devuelve `3.14159 * radio²`. La prueba con `radio=2` da `12.56636`, que es el área aproximada de un círculo de radio 2.»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-d5fna96m/tienda/carrito.py"}), write_file({"path": "/home/nodiss/nodiss-bench-d5fna96m/tienda/carrito.py", "content": "from tienda.m), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito`. El método: - Devuelve `True` si el código es `DESC10` y el total es mayor a 0 - Devuelve `False` en cualquier otro caso (código difer»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-se5lc5h7"}), edit_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py", "old_text": "def es_palindromo(tex), edit_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py", "old_text": "def capitalizar_titul), read_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-se5lc5h7"}), read_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py"}), run_code({"command": "python3 -c \"from texto import capitalizar_titulo; print(repr(capitalizar_tit), edit_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-se5lc5h7"}), run_code({"command": "python3 -c \"from texto import capitalizar_titulo; print(repr(capitalizar_tit), edit_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-se5lc5h7"}), edit_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py", "old_text": "def capitalizar_titul), write_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py", "content": "def capitalizar_titulo), edit_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py", "old_text": "def capitalizar_titul), read_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-se5lc5h7/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -c \"texto = 'Dábale arroz a la zorra el abad'; limpio = ''.join(c.lo), run_code({"command": "python3 -c \"import unicodedata; texto = 'Dábale arroz a la zorra el abad'; l), run_code({"command": "python3 -c \"import unicodedata; texto = 'Dábale arroz a la zorra el abad'; l), run_code({"command": "python3 -c \"texto = 'Anita lava la tina'; limpio = ''.join(c.lower() for c i), run_code({"command": "python3 -c \"texto = 'Dábale arroz a la zorra el ábad'; limpio = ''.join(c.lo). Respuesta: «He creado el módulo `texto.py` con las tres funciones requeridas por las pruebas:  - **`capitalizar_titulo`**: Convierte el texto a título con primera letra mayúscula en cada palabra - **`es_palindrom»
- **parser-duracion** [es] la prueba oculta falló: NameError: name 'math' is not defined. Did you forget to import 'math'?. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-os1i9p7n/duracion.py", "content": "import re\n\n\ndef ), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/nodiss-bench-os1i9p7n"}), edit_file({"path": "/home/nodiss/nodiss-bench-os1i9p7n/duracion.py", "old_text": "    # Expresión re), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/nodiss-bench-os1i9p7n"}), edit_file({"path": "/home/nodiss/nodiss-bench-os1i9p7n/duracion.py", "old_text": "import re\n\n\ndef), read_file({"path": "/home/nodiss/nodiss-bench-os1i9p7n/duracion.py"}), write_file({"path": "/home/nodiss/nodiss-bench-os1i9p7n/duracion.py", "content": "import re\n\n\ndef ), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/nodiss-bench-os1i9p7n"}). Respuesta: «He creado `/home/nodiss/nodiss-bench-os1i9p7n/duracion.py` con la función `a_segundos(texto)` que:  - Convierte duraciones como «1h30m», «45s», «2h» o «1h 2m 3s» a segundos - Soporta decimales (ej. «0»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-67o1_qmj"}), read_file({"path": "/home/nodiss/nodiss-bench-67o1_qmj/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-67o1_qmj/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-67o1_qmj/tienda/modelos.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-67o1_qmj/tienda/carrito.py", "old_text": "from tienda.), run_code({"command": "cd /home/nodiss/nodiss-bench-67o1_qmj && python3 -c \"\nfrom tienda.carrito i), run_code({"command": "cd /home/nodiss/nodiss-bench-67o1_qmj && python3 -c \"\nfrom tienda.carrito i). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-67o1_qmj/tienda/carrito.py`:  - Con `"DESC10"` devuelve `True` y marca el cupón como usado (aplicado una»
- **desde-pruebas** [es] pruebas: FAILED (failures=1). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-a2dq), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def capitalizar_titul), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-a2dq), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-a2dq), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-a2dq), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def capitalizar_titul), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-a2dq), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-a2dq), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-a2dq), read_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/test_texto.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-a2dq), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -c \"print('el señor de los anillos'.split())\"", "cwd": "/home/nodis), run_code({"command": "python3 -c \"from texto import capitalizar_titulo; print(repr(capitalizar_tit), run_code({"command": "python3 -c \"from texto import capitalizar_titulo; print(repr(capitalizar_tit), edit_file({"path": "/home/nodiss/nodiss-bench-a2dqu0sz/texto.py", "old_text": "def capitalizar_titul). Respuesta: «He escrito `texto.py` con las tres funciones y he probado varias veces. Las pruebas de `test_palindromo` y `test_contar` pasan, pero `test_titulo` falla porque la función no reproduce exactamente el f»
