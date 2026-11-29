# Banco de NoDiss · 20261114-010850

Modo auto, temperatura 0.6, duración total 1586.3 s.

19 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 51/57 (89 %) | 27.80 | 11.76 | 6.77 | 67.8 | 2019 | 1777 | 0 | 0 | 122 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 89 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| archivo-largo | 2/3 |
| grande-arreglar | 3/3 |
| grande-ampliar | 3/3 |
| depurar-ejecutando | 3/3 |
| varios-archivos | 0/3 |
| desde-pruebas | 1/3 |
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
| parser-duracion | 3/3 |

### Fallos

- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-e571kp82", "contains": "class Carrito"}), read_file({"path": "/home/nodiss/nodiss-bench-e571kp82/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-e571kp82/tienda/carrito.py", "old_text": "    def tota), read_file({"path": "/home/nodiss/nodiss-bench-e571kp82/tienda/carrito.py"}), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import), edit_file({"path": "/home/nodiss/nodiss-bench-e571kp82/tienda/carrito.py", "old_text": "    def __in), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «El método funciona correctamente: - El primer intento con "DESC10" devuelve `True` - El segundo intento con "DESC10" devuelve `False` (el cupón solo se aplica una vez) - Cualquier otro código devuelve»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-lf4i_un3", "name": "*.py"}), read_file({"path": "/home/nodiss/nodiss-bench-lf4i_un3/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-lf4i_un3/tienda/carrito.py", "old_text": "    def tota), read_file({"path": "/home/nodiss/nodiss-bench-lf4i_un3/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-lf4i_un3/tienda/carrito.py", "old_text": "    def __in), edit_file({"path": "/home/nodiss/nodiss-bench-lf4i_un3/tienda/carrito.py", "old_text": "    def apli), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He corregido el método para que: 1. Inicialice `_aplicado = False` en `__init__` 2. Verifique que no esté ya aplicado antes de aplicar el descuento 3. Devuelva `True` solo la primera vez que se use `D»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-wuj15o3u/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-wuj15o3u/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-wuj1), run_command({"command": "python3 -c \"print('Anita lava la tina'.lower() == 'Anita lava la tina'.lower), run_command({"command": "python3 -c \"s = 'anita lava la tina'; print(repr(s)); print(repr(s[::-1]))\"), run_command({"command": "python3 -c \"s = 'Dábale arroz a la zorra el abad'; print(repr(s.lower())); p), run_command({"command": "python3 -c \"s = 'dábale arroz a la zorra el abad'; print(s == s[::-1])\""}), run_command({"command": "python3 -c \"s = 'anita lava la tina'; print(s.replace(' ', '') == s.replace(), run_command({"command": "python3 -c \"s = 'dábale arroz a la zorra el abad'; print(s.replace(' ', '') ), run_command({"command": "python3 -c \"s = 'dábale arroz a la zorra el abad'; s_no_spaces = s.replace('), run_command({"command": "python3 -c \"s = 'dábale arroz a la zorra el abad'; s_lower = s.lower(); s_no), run_command({"command": "python3 -c \"print('á' == 'a'); print('á' == 'á')\""}), run_command({"command": "python3 -c \"s = 'Dábale arroz a la zorra el abad'; print([hex(ord(c)) for c ), run_command({"command": "python3 -c \"s = 'Dábale arroz a la zorra el abad'; print([hex(ord(c)) for c ), run_command({"command": "python3 -c \"import unicodedata; s = 'dábale arroz a la zorra el abad'; s_noa). Respuesta: «He escrito el archivo `texto.py` con las tres funciones requeridas:  1. `capitalizar_titulo` - Capitaliza la primera letra de cada palabra 2. `es_palindromo` - Verifica si una cadena es palíndroma 3. »
- **archivo-largo** [es] conversor.py no se ejecuta: SyntaxError: '(' was never closed. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-6u9jc1bw/conversor.py", "content": "def km_a_millas(x)), write_file({"path": "/home/nodiss/nodiss-bench-6u9jc1bw/conversor.py", "content": "def kmh_a_mph(1) =), run_code({"command": "python3 conversor.py", "cwd": "/home/nodiss/nodiss-bench-6u9jc1bw"}), write_file({"path": "/home/nodiss/nodiss-bench-6u9jc1bw/conversor.py", "content": "def km_a_millas(x)), write_file({"path": "/home/nodiss/nodiss-bench-6u9jc1bw/conversor.py", "content": "def kmh_a_mph(1) =), run_code({"command": "python3 conversor.py", "cwd": "/home/nodiss/nodiss-bench-6u9jc1bw"}), run_command({"command": "python3 << 'EOF'\ncode = '''def km_a_millas(x):\n    \"\"\"Convierte kilómetr), write_file({"path": "/home/nodiss/nodiss-bench-6u9jc1bw/conversor.py", "content": "def km_a_millas(x)), write_file({"path": "/home/nodiss/nodiss-bench-6u9jc1bw/conversor.py", "content": "2.589988\n    asse), run_code({"command": "python3 conversor.py", "cwd": "/home/nodiss/nodiss-bench-6u9jc1bw"}), read_file({"path": "/home/nodiss/nodiss-bench-6u9jc1bw/conversor.py", "start_line": 380, "max_lines"), run_command({"command": "cd /home/nodiss/nodiss-bench-6u9jc1bw && cat > conversor.py << 'ENDOFFILE'\nd), run_command({"command": "python3 -c \"\nimport textwrap\ncode = '''def km_a_millas(x):\n    \\\"\\\"\\), write_file({"path": "/home/nodiss/nodiss-bench-6u9jc1bw/generar_conversor.py", "content": "#!/usr/bin). Respuesta: «El servidor del modelo respondió 400: {"error":{"code":400,"message":"request (32968 tokens) exceeds the available context size (32768 tokens), try increasing it","type":"exceed_context_size_error","n»
- **varios-archivos** [es] la prueba oculta falló: AssertionError. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-4pgpgm_z"}), read_file({"path": "/home/nodiss/nodiss-bench-4pgpgm_z/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-4pgpgm_z/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-4pgpgm_z/tienda/carrito.py", "old_text": "    def tota), read_file({"path": "/home/nodiss/nodiss-bench-4pgpgm_z/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-4pgpgm_z/tienda/modelos.py"}), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import), edit_file({"path": "/home/nodiss/nodiss-bench-4pgpgm_z/tienda/carrito.py", "old_text": "    def apli), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «Perfecto. El método ahora funciona correctamente: - Con `DESC10`: devuelve `360.0` (400 - 10% = 360) y aplica el descuento de 10% ✓ - Con cualquier otro código: devuelve `False` ✓  **Resumen:** He aña»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-sel_wwqo/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-sel_wwqo/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-sel_), edit_file({"path": "/home/nodiss/nodiss-bench-sel_wwqo/texto.py", "old_text": "def capitalizar_titul), edit_file({"path": "/home/nodiss/nodiss-bench-sel_wwqo/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-sel_), run_command({"command": "python3 -c \"print('el señor de los anillos'.split()); print('señor'.capitali), read_file({"path": "/home/nodiss/nodiss-bench-sel_wwqo/texto.py"}), run_command({"command": "python3 -c \"from texto import capitalizar_titulo; print(repr(capitalizar_tit), edit_file({"path": "/home/nodiss/nodiss-bench-sel_wwqo/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-sel_), edit_file({"path": "/home/nodiss/nodiss-bench-sel_wwqo/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-sel_), run_command({"command": "python3 -c \"print('El Señor de los Anillos')\""}), edit_file({"path": "/home/nodiss/nodiss-bench-sel_wwqo/texto.py", "old_text": "def capitalizar_titul). Respuesta: «He creado el módulo `texto.py` con las funciones `capitalizar_titulo`, `es_palindromo` y `contar_caracteres`. Sin embargo, las pruebas aún fallan:  - `test_titulo` falla porque mi implementación capit»
