# Banco de NoDiss · 20261117-095430

Modo auto, temperatura 0.6, duración total 10384.0 s.

43 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 204/215 (95 %) | 48.27 | 8.71 | 6.58 | 67.8 | 1845 | 1191 | 0 | 0 | 452 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 100 % |
| arreglar | 93 % |
| codigo-dificil | 92 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| py-fizzbuzz | 5/5 |
| py-primos | 5/5 |
| py-contar-palabras | 5/5 |
| py-totales-csv | 5/5 |
| py-json-a-csv | 5/5 |
| py-clase-pila | 5/5 |
| py-argumentos | 5/5 |
| py-validar-email | 5/5 |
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
| py-dos-turnos | 2/5 |
| py-ejecutar | 5/5 |
| archivo-largo | 5/5 |
| grande-arreglar | 5/5 |
| grande-ampliar | 5/5 |
| depurar-ejecutando | 5/5 |
| varios-archivos | 0/5 |
| desde-pruebas | 3/5 |
| app-tareas | 5/5 |
| algoritmo-cambio | 5/5 |
| dos-bugs | 5/5 |
| sh-organiza | 5/5 |
| csv-medias | 5/5 |
| regex-fechas | 4/5 |
| clase-agenda | 5/5 |
| recursion-aplanar | 5/5 |
| pruebas-fallan | 5/5 |
| sqlite-top | 5/5 |
| c-no-compila | 5/5 |
| escribir-pruebas | 5/5 |
| parser-duracion | 5/5 |

### Fallos

- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-z5p6zcx7/area.py", "content": "def area_rectangulo(bas), run_code({"command": "python3 -c \"from area import area_rectangulo; print(area_rectangulo(5, 10))\), edit_file({"path": "/home/nodiss/nodiss-bench-z5p6zcx7/area.py", "old_text": "def area_rectangulo(ba), run_code({"command": "python3 -c \"from area import area_circulo; print(area_circulo(3))\"", "cwd":). Respuesta: «He añadido la función `area_circulo(radio)` que calcula el área de un círculo usando π ≈ 3.14159. He verificado que funciona: `area_circulo(3)` devuelve aproximadamente 28.2743.»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-86kwmc1i/paquete_tienda/carrito.py"}), list_apps({}), run_command({"command": "ls -la /home/nodiss/nodiss-bench-86kwmc1i/"}), read_file({"path": "/home/nodiss/nodiss-bench-86kwmc1i/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-86kwmc1i/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-86kwmc1i/tienda/modelos.py"}), read_file({"path": "/home/nodiss/nodiss-bench-86kwmc1i/main.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-86kwmc1i/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "cd /home/nodiss/nodiss-bench-86kwmc1i && python3 -c \"\nfrom tienda.carrito i), edit_file({"path": "/home/nodiss/nodiss-bench-86kwmc1i/tienda/carrito.py", "old_text": "    def __in), run_code({"command": "cd /home/nodiss/nodiss-bench-86kwmc1i && python3 -c \"\nfrom tienda.carrito i). Respuesta: «Todos los casos pasan.  **Resumen:** - Añadí el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-86kwmc1i/tienda/carrito.py` - El método devuelve `True` solo para el c»
- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-r61ic07q/area.py", "content": "def area_rectangulo(bas), run_code({"command": "python3 -c \"from area import area_rectangulo; print(area_rectangulo(5, 3))\"), edit_file({"path": "/home/nodiss/nodiss-bench-r61ic07q/area.py", "old_text": "def area_rectangulo(ba), run_code({"command": "python3 -c \"from area import area_circulo; print(area_circulo(2))\"", "cwd":). Respuesta: «He añadido la función `area_circulo(radio)` que devuelve el área del círculo usando π ≈ 3.14159. La prueba con `area_circulo(2)` devuelve `12.56636`, que es aproximadamente π × 2².»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-xrumqpr6/tienda/Carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-xrumqpr6"}), read_file({"path": "/home/nodiss/nodiss-bench-xrumqpr6/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-xrumqpr6/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-xrumqpr6/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-xrumqpr6/tienda/carrito.py`:  - Con código `"DESC10"` devuelve `True` - Con cualquier otro código devuel»
- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-j3qusv9y/area.py", "content": "def area_rectangulo(bas), run_code({"command": "python3 -c \"from area import area_rectangulo; print(area_rectangulo(5, 10))\), edit_file({"path": "/home/nodiss/nodiss-bench-j3qusv9y/area.py", "old_text": "def area_rectangulo(ba), run_code({"command": "python3 -c \"from area import area_circulo; print(area_circulo(2))\"", "cwd":). Respuesta: «He añadido la función `area_circulo(radio)` que devuelve el área del círculo. La función funciona correctamente: `area_circulo(2)` devuelve aproximadamente `12.56636` (π × 2²).»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-s9bfqxy1"}), read_file({"path": "/home/nodiss/nodiss-bench-s9bfqxy1/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-s9bfqxy1/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-s9bfqxy1/tienda/modelos.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-s9bfqxy1/tienda/carrito.py", "old_text": "from tienda.), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «Todos los casos pasan correctamente.  ## Resumen  He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-s9bfqxy1/tienda/carrito.py`:  - Con código **"DESC10"*»
- **regex-fechas** [es] salida.txt: 'Reunión el 2026-11-03 y entrega el 2027-01-15.\nTeléfono 600/11/22 no es fecha.\nNació el 1990-2-01.\n' . Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-83qfr9lw/fechas.py"}), write_file({"path": "/home/nodiss/nodiss-bench-83qfr9lw/fechas.py", "content": "#!/usr/bin/env python), run_code({"command": "echo \"La reunión es el 15/03/2026 y otra el 5/12/2025. También 25/09/2026.\"). Respuesta: «El script funciona correctamente. Convierte las fechas: - `15/03/2026` → `2026-03-15` - `5/12/2025` → `2025-12-05` (parchea el día a 05) - `25/09/2026` → `2026-09-25`  He creado `/home/nodiss/nodiss-b»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-wv8fazm3", "sort": "recent"}), read_file({"path": "/home/nodiss/nodiss-bench-wv8fazm3/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-wv8fazm3/tienda/modelos.py"}), read_file({"path": "/home/nodiss/nodiss-bench-wv8fazm3/main.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-wv8fazm3/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He añadido el método `aplicar_cupon` a la clase `Carrito`:  - Con `DESC10` devuelve `True` - Con cualquier otro código devuelve `False` - El cupón solo se aplica una vez (guarda el estado en `self.des»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-2x23858x/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-2x23858x/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-2x23), edit_file({"path": "/home/nodiss/nodiss-bench-2x23858x/texto.py", "old_text": "def capitalizar_titul), edit_file({"path": "/home/nodiss/nodiss-bench-2x23858x/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-2x23), edit_file({"path": "/home/nodiss/nodiss-bench-2x23858x/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-2x23), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"from texto import capit), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el Señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'El Señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'El Señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'El Señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el Señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el Señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el Señor de ), run_command({"command": "cd /home/nodiss/nodiss-bench-2x23858x && python3 -c \"\ntexto = 'el señor de ). Respuesta: «**Resumen:**  - Creé el archivo `texto.py` con las funciones `capitalizar_titulo`, `es_palindromo` y `contar_caracteres`. - Las pruebas fallan en dos casos:   - `test_titulo`: la función devuelve `"El»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-jronkrk5"}), read_file({"path": "/home/nodiss/nodiss-bench-jronkrk5/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-jronkrk5/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-jronkrk5/tienda/modelos.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-jronkrk5/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-jronkrk5/tienda/carrito.py`.  **Resumen de lo que hace el método:** - Si el código es `"DESC10"` y el ca»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-1s6u4gvd/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-1s6u4gvd/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-1s6u), edit_file({"path": "/home/nodiss/nodiss-bench-1s6u4gvd/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-1s6u), edit_file({"path": "/home/nodiss/nodiss-bench-1s6u4gvd/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-1s6u), run_command({"command": "python3 -c \"print('Dábale arroz a la zorra el abad'.lower())\""}), run_command({"command": "python3 -c \"texto = 'dábale arroz a la zorra el abad'; print(repr(''.join(ca), edit_file({"path": "/home/nodiss/nodiss-bench-1s6u4gvd/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-1s6u), run_command({"command": "python3 -c \"import unicodedata; texto = 'anita lava la tina'; print(repr(''.), run_command({"command": "python3 -c \"texto = 'anita lava la tina'; sin_espacios = ''.join(caracter fo), run_command({"command": "python3 -c \"import unicodedata; texto = 'anita lava la tina'; texto_normaliz), run_command({"command": "python3 -c \"import unicodedata; print(unicodedata.category('a')); print(unic), run_command({"command": "python3 -c \"import unicodedata; texto = 'Anita lava la tina'; print([(c, uni), run_command({"command": "python3 -c \"import unicodedata; texto = 'Anita lava la tina'; resultado = ''), read_file({"path": "/home/nodiss/nodiss-bench-1s6u4gvd/texto.py"}), run_command({"command": "cd /home/nodiss/nodiss-bench-1s6u4gvd && python3 -c \"from texto import es_pa), run_command({"command": "cd /home/nodiss/nodiss-bench-1s6u4gvd && python3 -c \"\nimport unicodedata\nt), run_command({"command": "python3 -c \"s = 'anita lava la tina'; print('original:', s); print('invertid), run_command({"command": "python3 -c \"s = 'anita lava la tina'; print('original:', list(s)); print('in), run_command({"command": "python3 -c \"s = 'anita lava la tina'; print(''.join(s[::-1]))\""}), edit_file({"path": "/home/nodiss/nodiss-bench-1s6u4gvd/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-1s6u). Respuesta: «He creado el archivo `texto.py` con las funciones requeridas, pero las pruebas aún fallan en dos casos:  1. **`capitalizar_titulo`**: No capitaliza correctamente las palabras intermedias (debe dejar "»
