# Banco de NoDiss · 20261114-095113

Modo auto, temperatura 0.6, duración total 2326.9 s.

19 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 53/57 (93 %) | 40.79 | 22.08 | 8.67 | 68.2 | 2133 | 2641 | 0 | 0 | 196 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 93 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| archivo-largo | 3/3 |
| grande-arreglar | 3/3 |
| grande-ampliar | 3/3 |
| depurar-ejecutando | 3/3 |
| varios-archivos | 2/3 |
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
| parser-duracion | 2/3 |

### Fallos

- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-o0585cge"}), read_file({"path": "/home/nodiss/nodiss-bench-o0585cge/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-o0585cge/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-o0585cge/tienda/carrito.py", "old_text": "    def tota), write_file({"path": "/home/nodiss/nodiss-bench-o0585cge/test_cupon.py", "content": "#!/usr/bin/env py), run_code({"command": "python3 test_cupon.py", "cwd": "/home/nodiss/nodiss-bench-o0585cge"}). Respuesta: «✅ **Completado**  He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-o0585cge/tienda/carrito.py`.  **Verificación con run_code:**  | Entrada | Salida esper»
- **desde-pruebas** [es] pruebas: FAILED (failures=1). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-7ubaop_x/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-7ubaop_x/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -c \"\nfrom texto import capitalizar_titulo\nprint('Test 1:', capital), edit_file({"path": "/home/nodiss/nodiss-bench-7ubaop_x/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -c \"\nfrom texto import capitalizar_titulo\nprint('Test 1:', capital), run_code({"command": "python3 -m unittest texto", "cwd": "/home/nodiss/nodiss-bench-7ubaop_x"}), run_code({"command": "python3 -c \"import sys; sys.path.insert(0, '.'); from texto import capitaliz), run_code({"command": "python3 -c \"\nexpected = 'El Señor de los Anillos'\nactual = 'El Señor De Lo), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-7ubaop_x"}), edit_file({"path": "/home/nodiss/nodiss-bench-7ubaop_x/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -c \"\ntexto = 'Dábale arroz a la zorra el abad'\ntexto_normalizado =), run_code({"command": "python3 -c \"\ntexto = 'Dábale arroz a la zorra el abad'\nprint('Texto:', rep), edit_file({"path": "/home/nodiss/nodiss-bench-7ubaop_x/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -c \"\nfrom texto import capitalizar_titulo, es_palindromo\n\n# Test ), run_code({"command": "python3 -c \"\nimport unicodedata\n\ntexto = 'Dábale arroz a la zorra el abad). Respuesta: «He logrado corregir la función `capitalizar_titulo` para que pase los tests, pero la función `es_palindromo` sigue fallando.  **Qué logré:** - `capitalizar_titulo("el señor de los anillos")` → `"El Se»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-lwfweihr/test_texto.py"}), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-lwfweihr"}), write_file({"path": "/home/nodiss/nodiss-bench-lwfweihr/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-lwfweihr"}). Respuesta: «Hay dos fallos:  1. **`capitalizar_titulo`**: Las palabras "los" y "de" deben mantenerse minúsculas (solo la primera palabra y las palabras con mayúsculas originales deben capitalizarse). 2. **`es_pal»
- **parser-duracion** [es] la prueba oculta falló: ValueError: Texto no válido: '1h30m'. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-bz0vvfb_/duracion.py", "content": "import re\n\n\ndef ), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/nodiss-bench-bz0vvfb_"}), edit_file({"path": "/home/nodiss/nodiss-bench-bz0vvfb_/duracion.py", "old_text": "    # Patrón que a), edit_file({"path": "/home/nodiss/nodiss-bench-bz0vvfb_/duracion.py", "old_text": "    # Patrón que a), edit_file({"path": "/home/nodiss/nodiss-bench-bz0vvfb_/duracion.py", "old_text": "    # Patrón que a), edit_file({"path": "/home/nodiss/nodiss-bench-bz0vvfb_/duracion.py", "old_text": "    # Patrón que a), edit_file({"path": "/home/nodiss/nodiss-bench-bz0vvfb_/duracion.py", "old_text": "import re\n\n\ndef), read_file({"path": "/home/nodiss/nodiss-bench-bz0vvfb_/duracion.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-bz0vvfb_/duracion.py", "old_text": "    # Patrón que a), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/nodiss-bench-bz0vvfb_"}), run_code({"command": "python3 -c \"import re; p=r'^(\\d+\\s*h\\s*\\d+\\s*m\\s*\\d+\\s*s\\s*)?(\\d+\), edit_file({"path": "/home/nodiss/nodiss-bench-bz0vvfb_/duracion.py", "old_text": "    # Patrón que a), run_code({"command": "python3 duracion.py", "cwd": "/home/nodiss/nodiss-bench-bz0vvfb_"}), run_code({"command": "python3 -c \"import re; t='1h30m'; tn=t.strip().lower().replace(' ', ''); pri), run_code({"command": "python3 -c \"import re; t='1h30m'; print(re.match(r'^\\d+[hms]\\d*[hms]*$', t). Respuesta: «Logré:  1. Creé el archivo `duracion.py` con la función `a_segundos(texto)` 2. Implementé una lógica que normaliza el texto (quita espacios, convierte a minúsculas) y luego parsea manualmente los núme»
