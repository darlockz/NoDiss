# Banco de NoDiss · 20261114-223028

Modo auto, temperatura 0.6, duración total 2177.4 s.

43 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 124/129 (96 %) | 16.85 | 9.17 | 6.57 | 69.2 | 1827 | 1096 | 0 | 0 | 288 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 100 % |
| arreglar | 100 % |
| codigo-dificil | 91 % |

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
| py-dos-turnos | 3/3 |
| py-ejecutar | 3/3 |
| archivo-largo | 3/3 |
| grande-arreglar | 3/3 |
| grande-ampliar | 3/3 |
| depurar-ejecutando | 3/3 |
| varios-archivos | 0/3 |
| desde-pruebas | 2/3 |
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

- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-dq2yjbr8/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-dq2yjbr8/tienda/modelos.py"}), write_file({"path": "/home/nodiss/nodiss-bench-dq2yjbr8/tienda/carrito.py", "content": "from tienda.m), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-dq2yjbr8/tienda/carrito.py`:  - Con `DESC10` la primera vez: devuelve `True` y marca el cupón como usado»
- **parser-duracion** [es] la prueba oculta falló: ValueError: Formato de duración inválido: '1h30m'. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-vrf9dqz9/duracion.py", "content": "import re\n\n\ndef ), write_file({"path": "/home/nodiss/nodiss-bench-vrf9dqz9/duracion.py", "content": "import re\n\n\ndef ), run_code({"command": "python3 -c \"\nfrom duracion import a_segundos\n\n# Casos de prueba\ntests = ), write_file({"path": "/home/nodiss/nodiss-bench-vrf9dqz9/duracion.py", "content": "import re\n\n\ndef ), write_file({"path": "/home/nodiss/nodiss-bench-vrf9dqz9/duracion.py", "content": "import re\n\n\ndef ), run_code({"command": "python3 -c \"\nimport re\n\ntexto = '1h30m'\npatron = r'(\\d+)\\s*h\\s*(\\d+)), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '45s', '2h', '1h 2m 3s', '1h30m), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '45s', '2h', '1h 2m 3s', '1h30m), write_file({"path": "/home/nodiss/nodiss-bench-vrf9dqz9/duracion.py", "content": "import re\n\n\ndef ), write_file({"path": "/home/nodiss/nodiss-bench-vrf9dqz9/duracion.py", "content": "import re\n\n\ndef ), run_code({"command": "python3 -c \"\nfrom duracion import a_segundos\n\n# Casos de prueba\ntests = ), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '45s', '2h', '1h 2m 3s', '1h', ), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '1h 30m', '1h30', '1h', '1m30s'), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '1h 30m', '1h30', '1h', '1m30s'), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '1h 30m', '1h30', '1h', '1m30s'), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '1h 30m', '1h30', '1h', '1m30s'), run_code({"command": "python3 -c \"\nimport re\n\ntexto = '1h30m'\nprint(f'Texto: {repr(texto)}')\n), run_code({"command": "python3 -c \"\nimport re\n\ntexto = '1h30m'\nprint(f'Texto: {repr(texto)}')\n), write_file({"path": "/home/nodiss/nodiss-bench-vrf9dqz9/duracion.py", "content": "import re\n\n\ndef ), run_code({"command": "python3 -c \"\nfrom duracion import a_segundos\n\n# Casos de prueba\ntests = ), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '1h 30m', '1h30', '1h', '30m', ), run_code({"command": "python3 -c \"\nimport re\n\ntexto = '1h30m'\nprint(f'Texto: {repr(texto)}')\n), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '45s', '2h', '1h 2m 3s', '1h', ), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '45s', '2h', '1h 2m 3s', '1h', ), run_code({"command": "python3 -c \"\nimport re\n\ntests = ['1h30m', '45s', '2h', '1h 2m 3s', '1h', ). Respuesta: «He creado el archivo `/home/nodiss/nodiss-bench-vrf9dqz9/duracion.py` con la función `a_segundos()`, pero la función no funciona correctamente con los formatos que solicitaste.  **Lo que he logrado:**»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-8gbdzglw/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-8gbdzglw"}), read_file({"path": "/home/nodiss/nodiss-bench-8gbdzglw/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-8gbdzglw/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-8gbdzglw/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «**Hecho:**  Añadí el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-8gbdzglw/tienda/carrito.py`: - Con código `"DESC10"` → devuelve `True` - Con cualquier otro códig»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-omkdvg5n/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-omkdvg5n/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-omkd), run_command({"command": "python3 -c \"print('Anita lava la tina' == 'Anita lava la tina'[::-1])\""}), run_command({"command": "python3 -c \"print(repr('Anita lava la tina'[::-1]))\""}), run_command({"command": "python3 -c \"texto = 'Anita lava la tina'; limpio = texto.lower(); print(limp), run_command({"command": "python3 -c \"texto = 'Dábale arroz a la zorra el abad'; limpio = texto.lower(), run_command({"command": "python3 -c \"\ns = 'Anita lava la tina'\nprint('Original:', repr(s))\nprint('), run_command({"command": "python3 -c \"\ns = 'Anita lava la tina'\nlimpio = s.lower().replace(' ', '')\), run_command({"command": "python3 -c \"\ns = 'Dábale arroz a la zorra el abad'\nlimpio = s.lower().repl), run_command({"command": "python3 -c \"\ns = 'Dábale arroz a la zorra el abad'\nprint('Longitud:', len(), run_command({"command": "python3 -c \"\ns = 'Dábale arroz a la zorra el abad'\nsin_espacios = ''.join(), run_command({"command": "python3 -c \"\ns = 'dábalearrozalazorraelabad'\nt = 'dabalearrozalazorraelabá), run_command({"command": "python3 -c \"\ns = 'dábalearrozalazorraelabad'\nt = 'dabalearrozalazorraelabá), run_command({"command": "python3 -c \"\ns = 'Dábale arroz a la zorra el abad'\nprint('Original:', repr), run_command({"command": "python3 -c \"\ns = 'Dábale arroz a la zorra el abad'\nlower = s.lower()\nprin), run_command({"command": "python3 -c \"\ns = 'Dábale arroz a la zorra el abad'\nlower = s.lower()\nsin_), run_command({"command": "python3 -c \"\ns = 'Anita lava la tina'\nlower = s.lower()\nsin_espacios = ''), web_search({"query": "\"Anita lava la tina\" palindromo", "kind": "web"}), web_search({"query": "\"Dábale arroz a la zorra el abad\" palindromo", "kind": "web"}), run_command({"command": "python3 -c \"\ns = 'Dábale arroz a la zorra el abad'\n# Ignorar acentos\nlimp), run_command({"command": "python3 -c \"\nimport unicodedata\n\ndef normalizar_acento(caracter):\n    # ), run_command({"command": "python3 -c \"\nimport unicodedata\n\ndef normalizar_acento(caracter):\n    de), run_command({"command": "python3 -c \"\ntexto = 'el señor de los anillos'\nprint('capitalize:', texto.), run_command({"command": "python3 -c \"\ntexto = 'el señor de los anillos'\npalabras = texto.split()\nr). Respuesta: «He creado el archivo `texto.py` con las tres funciones (`capitalizar_titulo`, `es_palindromo`, `contar_caracteres`) basándome en las pruebas de `test_texto.py`.  Sin embargo, al ejecutar las pruebas, »
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-q455wktx/tienda.py"}), read_file({"path": "/home/nodiss/nodiss-bench-q455wktx"}), read_file({"path": "/home/nodiss/nodiss-bench-q455wktx/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-q455wktx/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-q455wktx/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «Todos los casos de prueba pasaron. He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito`:  - **Con código "DESC10"**: devuelve `True` - **Con cualquier otro código**: devuelve `False` - El»
