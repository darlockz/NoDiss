# Banco de NoDiss · 20261117-124734

Modo auto, temperatura 0.6, duración total 1399.6 s.

43 tareas × 2 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 82/86 (95 %) | 16.25 | 8.84 | 6.00 | 69.2 | 1709 | 1066 | 0 | 0 | 172 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 100 % |
| arreglar | 100 % |
| codigo-dificil | 89 % |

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
| py-arreglar-logica | 2/2 |
| py-pasar-pruebas | 2/2 |
| sh-arreglar | 2/2 |
| py-anadir-funcion | 2/2 |
| py-renombrar | 2/2 |
| py-dos-turnos | 2/2 |
| py-ejecutar | 2/2 |
| archivo-largo | 2/2 |
| grande-arreglar | 2/2 |
| grande-ampliar | 2/2 |
| depurar-ejecutando | 2/2 |
| varios-archivos | 1/2 |
| desde-pruebas | 1/2 |
| app-tareas | 2/2 |
| algoritmo-cambio | 2/2 |
| dos-bugs | 2/2 |
| sh-organiza | 1/2 |
| csv-medias | 2/2 |
| regex-fechas | 1/2 |
| clase-agenda | 2/2 |
| recursion-aplanar | 2/2 |
| pruebas-fallan | 2/2 |
| sqlite-top | 2/2 |
| c-no-compila | 2/2 |
| escribir-pruebas | 2/2 |
| parser-duracion | 2/2 |

### Fallos

- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-ecdvz5sm/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-ecdvz5sm/tienda/modelos.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-ecdvz5sm/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "cd /home/nodiss/nodiss-bench-ecdvz5sm && python3 -c \"\nfrom tienda.carrito i). Respuesta: «He añadido el método `aplicar_cupon` a la clase `Carrito` en `/home/nodiss/nodiss-bench-ecdvz5sm/tienda/carrito.py`.  **Lo que hace el método:** - Con código `"DESC10"` devuelve `True` (descuento del »
- **sh-organiza** [es] quedó ['LEEME', 'organizado/.jpg/foto 1.jpg', 'organizado/.jpg/foto2.jpg', 'organizado/.pdf/informe final.pdf', 'organizado/.txt/notas.txt'] . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-xheazw36/organiza.sh", "content": "#!/bin/bash\n\n# Re), run_command({"command": "chmod +x /home/nodiss/nodiss-bench-xheazw36/organiza.sh"}). Respuesta: «He creado `/home/nodiss/nodiss-bench-xheazw36/organiza.sh`. El script:  - Recibe una carpeta como argumento - Crea un directorio `organizado` en esa carpeta - Para cada archivo, extrae la extensión (e»
- **desde-pruebas** [es] pruebas: FAILED (failures=1). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-d72x28kx/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-d72x28kx/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-d72x), edit_file({"path": "/home/nodiss/nodiss-bench-d72x28kx/texto.py", "old_text": "def capitalizar_titul), edit_file({"path": "/home/nodiss/nodiss-bench-d72x28kx/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-d72x), run_code({"command": "python3 -c \"print('Anita lava la tina'[::-1])\"", "cwd": "/home/nodiss/nodis), run_code({"command": "python3 -c \"import unicodedata; texto='Anita lava la tina'; texto_normalizad), run_code({"command": "python3 -c \"texto='Dábale arroz a la zorra el abad'; print(texto.lower(), te), run_code({"command": "python3 -c \"texto='Anita lava la tina'; texto_sin_espacios = texto.replace('), run_code({"command": "python3 -c \"texto='Anita lava la tina'; texto_lower = texto.lower(); texto_s), run_code({"command": "python3 -c \"texto='Dábale arroz a la zorra el abad'; texto_lower = texto.low), run_code({"command": "python3 -c \"import unicodedata; texto='Dábale arroz a la zorra el abad'; tex), run_code({"command": "python3 -c \"import unicodedata; texto='Dábale arroz a la zorra el abad'; tex), edit_file({"path": "/home/nodiss/nodiss-bench-d72x28kx/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/nodiss-bench-d72x), run_code({"command": "python3 -c \"texto='el señor de los anillos'; palabras = texto.split(); resul), run_code({"command": "python3 -c \"texto='el señor de los anillos'; palabras = texto.split(); resul), run_code({"command": "python3 -c \"texto='el señor de los anillos'; palabras = texto.split(); resul), run_code({"command": "python3 -c \"texto='el señor de los anillos'; palabras = texto.split(); resul), run_code({"command": "python3 -c \"texto='el señor de los anillos'; palabras = texto.split(); resul), run_code({"command": "python3 -c \"texto='el señor de los anillos'; palabras = texto.split(); resul), run_code({"command": "python3 -c \"texto='el señor de los anillos'; palabras = texto.split(); resul), run_code({"command": "python3 -c \"texto='la casa de papel'; palabras = texto.split(); resultado = ), run_code({"command": "python3 -c \"print('de' == 'De', 'de'.upper(), 'DE' == 'de')\"", "cwd": "/hom). Respuesta: «He creado el módulo `texto.py` con las funciones `capitalizar_titulo`, `es_palindromo` y `contar_caracteres`.   **Estado actual:** - `test_contar`: ✅ PASA - `test_palindromo`: ✅ PASA   - `test_titulo`»
- **regex-fechas** [es] salida.txt: 'Reunión el 2026-11-03 y entrega el 2027-01-15.\nTeléfono 600/11/22 no es fecha.\nNació el 1990-2-1.\n' . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-dbkoiu_8/fechas.py", "content": "#!/usr/bin/env python), run_code({"command": "python3 fechas.py", "cwd": "/home/nodiss/nodiss-bench-dbkoiu_8"}), run_code({"command": "echo \"12/05/2026 - Prueba de fecha\" > prueba_entrada.txt && python3 fechas.), run_code({"command": "echo \"01/01/2025 y 31/12/2024\" > prueba_entrada2.txt && python3 fechas.py p), run_code({"command": "echo \"Texto normal sin fechas\" > prueba_entrada3.txt && python3 fechas.py p). Respuesta: «El error que aparece es el esperado: el script muestra el mensaje de uso cuando no se proporcionan los argumentos requeridos. Esto es correcto porque el script necesita dos argumentos (archivo de entr»
