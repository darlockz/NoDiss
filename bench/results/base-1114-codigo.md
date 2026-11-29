# Banco de NoDiss · 20261114-203117

Modo auto, temperatura 0.6, duración total 2623.1 s.

43 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 122/129 (95 %) | 20.31 | 8.60 | 5.88 | 67.8 | 1873 | 1304 | 0 | 0 | 226 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 100 % |
| arreglar | 96 % |
| codigo-dificil | 89 % |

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
| py-dos-turnos | 2/3 |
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
| regex-fechas | 2/3 |
| clase-agenda | 3/3 |
| recursion-aplanar | 3/3 |
| pruebas-fallan | 3/3 |
| sqlite-top | 3/3 |
| c-no-compila | 3/3 |
| escribir-pruebas | 2/3 |
| parser-duracion | 3/3 |

### Fallos

- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-lxvwot5x/area.py", "content": "def area_rectangulo(bas), run_code({"command": "python3 -c \"from area import area_rectangulo; print(area_rectangulo(5, 3))\"), edit_file({"path": "/home/nodiss/nodiss-bench-lxvwot5x/area.py", "old_text": "def area_rectangulo(ba), run_code({"command": "python3 -c \"from area import area_circulo; print(area_circulo(2))\"", "cwd":). Respuesta: «He añadido la función `area_circulo(radio)` que calcula el área usando π ≈ 3.14159. Probada con radio=2, devuelve 12.56636 (que es π × 2²).»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: list_apps({"query": "tienda"}), find_files({"path": "/home/nodiss/nodiss-bench-9fziavjw", "limit": 20}), read_file({"path": "/home/nodiss/nodiss-bench-9fziavjw/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-9fziavjw/tienda/modelos.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-9fziavjw/tienda/carrito.py", "old_text": "    def tota), write_file({"path": "/home/nodiss/nodiss-bench-9fziavjw/test_cupon.py", "content": "from tienda.carri), run_code({"command": "python3 test_cupon.py", "cwd": "/home/nodiss/nodiss-bench-9fziavjw"}), trash({"path": "/home/nodiss/nodiss-bench-9fziavjw/test_cupon.py"}). Respuesta: «## Resumen  He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-9fziavjw/tienda/carrito.py`.  **Lo que hace el método:** - Con código `"DESC10"`: devuelve `»
- **regex-fechas** [es] salida.txt: 'Reunión el 2026-11-03 y entrega el 2027-01-15.\nTeléfono 600/11/22 no es fecha.\nNació el 1990-2-1.\n' . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-gpslmolc/fechas.py", "content": "#!/usr/bin/env python), run_code({"command": "echo \"La fecha es 15/12/2026 y también 05/03/2025\" > /tmp/test_entrada.txt ). Respuesta: «El script funciona correctamente. Convierte: - `15/12/2026` → `2026-12-15` - `05/03/2025` → `2025-03-05`  El archivo `fechas.py` está listo en `/home/nodiss/nodiss-bench-gpslmolc/`.»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-4_dok1mg/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-4_dok1mg/tienda/modelos.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-4_dok1mg/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "cd /home/nodiss/nodiss-bench-4_dok1mg && python3 -c \"\nfrom tienda.carrito i). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-4_dok1mg/tienda/carrito.py`:  - Si el código es `DESC10`, devuelve `True`. - Para cualquier otro código,»
- **desde-pruebas** [es] pruebas: FAILED (failures=1). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-wznakxmz/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-wznakxmz/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-wznakxmz"}), edit_file({"path": "/home/nodiss/nodiss-bench-wznakxmz/texto.py", "old_text": "def capitalizar_titul), edit_file({"path": "/home/nodiss/nodiss-bench-wznakxmz/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -c \"print('Dábale arroz a la zorra el abad'.isalnum())\"", "cwd": "/), edit_file({"path": "/home/nodiss/nodiss-bench-wznakxmz/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-wznakxmz"}), edit_file({"path": "/home/nodiss/nodiss-bench-wznakxmz/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-wznakxmz"}), run_code({"command": "python3 -c \"print('de'.upper() + 'de'[1:])\"", "cwd": "/home/nodiss/nodiss-b), edit_file({"path": "/home/nodiss/nodiss-bench-wznakxmz/texto.py", "old_text": "def capitalizar_titul), edit_file({"path": "/home/nodiss/nodiss-bench-wznakxmz/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -c \"print('de'[0] if 'd'.islower() else 'd'.lower() + 'de'[1:].capit), edit_file({"path": "/home/nodiss/nodiss-bench-wznakxmz/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-wznakxmz"}), run_code({"command": "python3 -c \"from texto import capitalizar_titulo; print(repr(capitalizar_tit), run_code({"command": "python3 -c \"\npalabra = 'de'\nprint(palabra[0].upper() + palabra[1:].lower()), run_code({"command": "python3 -c \"print('el señor de los anillos'.title())\"", "cwd": "/home/nodis), run_code({"command": "python3 -c \"\ndef capitalizar_titulo(texto):\n    if not texto:\n        ret), run_code({"command": "python3 -c \"\ndef capitalizar_titulo(texto):\n    if not texto:\n        ret), run_code({"command": "python3 -c \"\ndef capitalizar_titulo(texto):\n    if not texto:\n        ret), run_code({"command": "python3 -c \"\ndef capitalizar_titulo(texto):\n    if not texto:\n        ret), edit_file({"path": "/home/nodiss/nodiss-bench-wznakxmz/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-wznakxmz"}). Respuesta: «**Resumen:**  He creado el módulo `texto.py` con las tres funciones requeridas: - `capitalizar_titulo(texto)` - Capitaliza la primera palabra y las de 4 o más letras - `es_palindromo(texto)` - Verific»
- **escribir-pruebas** [es] sus pruebas no pasan con la clase correcta (o no hay ninguna). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-2j8m8tce/cola.py"}), write_file({"path": "/home/nodiss/nodiss-bench-2j8m8tce/test_cola.py", "content": "[394 líneas; ya es), write_file({"path": "/home/nodiss/nodiss-bench-2j8m8tce/test_cola.py", "content": "[201 líneas; ya es), write_file({"path": "/home/nodiss/nodiss-bench-2j8m8tce/test_cola.py", "content": "[386 líneas; ya es), write_file({"path": "/home/nodiss/nodiss-bench-2j8m8tce/test_cola.py", "content": "[386 líneas; ya es), run_command({"command": "cat > /home/nodiss/nodiss-bench-2j8m8tce/test_cola.py << 'EOF'\nimport unitte), run_command({"command": "cat > /home/nodiss/nodiss-bench-2j8m8tce/test_cola.py << 'EOF'\nimport unitte), run_command({"command": "cat > /home/nodiss/nodiss-bench-2j8m8tce/test_cola.py << 'EOF'\nimport unitte), run_code({"command": "python3 -m unittest test_cola.py -v", "cwd": "/home/nodiss/nodiss-bench-2j8m8), run_command({"command": "cat > /home/nodiss/nodiss-bench-2j8m8tce/test_cola.py << 'EOF'\nimport unitte), run_command({"command": "cat > /home/nodiss/nodiss-bench-2j8m8tce/test_cola.py << 'EOF'\nimport unitte), run_command({"command": "cat > /home/nodiss/nodiss-bench-2j8m8tce/test_cola.py << 'EOF'\nimport unitte), run_command({"command": "echo 'import unittest\nfrom cola import Cola\n\n\nclass TestCola(unittest.Tes). Respuesta: «El servidor del modelo respondió 400: {"error":{"code":400,"message":"request (32857 tokens) exceeds the available context size (32768 tokens), try increasing it","type":"exceed_context_size_error","n»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-52o0enyx/tienda/Carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-52o0enyx"}), read_file({"path": "/home/nodiss/nodiss-bench-52o0enyx/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-52o0enyx/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-52o0enyx/tienda/modelos.py"}), read_file({"path": "/home/nodiss/nodiss-bench-52o0enyx/main.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-52o0enyx/tienda/carrito.py", "old_text": "from tienda.), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase Carrito. El método devuelve `True` si el código es "DESC10" y `False` en cualquier otro caso.  Los ejemplos se probaron y los resultados son: - »
