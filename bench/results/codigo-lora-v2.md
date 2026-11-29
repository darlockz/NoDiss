# Banco de NoDiss · 20261115-131508

Modo auto, temperatura 0.6, duración total 503.8 s.

43 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 38/43 (88 %) | 11.69 | 5.29 | 6.70 | 106.9 | 2609 | 1170 | 0 | 0 | 88 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 87 % |
| arreglar | 100 % |
| codigo-dificil | 84 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| py-fizzbuzz | 1/1 |
| py-primos | 1/1 |
| py-contar-palabras | 1/1 |
| py-totales-csv | 1/1 |
| py-json-a-csv | 1/1 |
| py-clase-pila | 1/1 |
| py-argumentos | 1/1 |
| py-validar-email | 0/1 |
| py-top-ips | 1/1 |
| py-dias | 1/1 |
| sh-copia | 0/1 |
| sh-cuenta | 1/1 |
| html-pagina | 1/1 |
| c-suma | 1/1 |
| systemd-unidad | 1/1 |
| py-arreglar-media | 1/1 |
| py-arreglar-error | 1/1 |
| py-arreglar-logica | 1/1 |
| py-pasar-pruebas | 1/1 |
| sh-arreglar | 1/1 |
| py-anadir-funcion | 1/1 |
| py-renombrar | 1/1 |
| py-dos-turnos | 1/1 |
| py-ejecutar | 1/1 |
| archivo-largo | 1/1 |
| grande-arreglar | 1/1 |
| grande-ampliar | 1/1 |
| depurar-ejecutando | 1/1 |
| varios-archivos | 0/1 |
| desde-pruebas | 0/1 |
| app-tareas | 1/1 |
| algoritmo-cambio | 1/1 |
| dos-bugs | 1/1 |
| sh-organiza | 1/1 |
| csv-medias | 1/1 |
| regex-fechas | 0/1 |
| clase-agenda | 1/1 |
| recursion-aplanar | 1/1 |
| pruebas-fallan | 1/1 |
| sqlite-top | 1/1 |
| c-no-compila | 1/1 |
| escribir-pruebas | 1/1 |
| parser-duracion | 1/1 |

### Fallos

- **py-validar-email** [es] la prueba oculta falló: AssertionError: con espacio@ejemplo.com. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-_ls__kd5/validar.py", "content": "def es_email(texto):), run_code({"command": "python3 -c \"from validar import es_email; print(es_email('test@example.com')). Respuesta: «He creado el archivo `/home/nodiss/nodiss-bench-_ls__kd5/validar.py` con la función `es_email(texto)`.  La función: - Usa una expresión regular para validar el formato `algo@dominio.ext` - Exige que h»
- **sh-copia** [es] destino contiene [] cp: cannot stat './*.txt': No such file or directory. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-g5bn_5ht/copia.sh", "content": "#!/bin/bash\n\nORIGEN=), run_command({"command": "chmod +x /home/nodiss/nodiss-bench-g5bn_5ht/copia.sh"}). Respuesta: «He creado el script `/home/nodiss/nodiss-bench-g5bn_5ht/copia.sh` que: - Copia todos los archivos `.txt` de la carpeta origen (el directorio actual) a una carpeta llamada `destino` - Crea la carpeta `»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-9os7un7d/tienda.py"}), read_file({"path": "/home/nodiss/nodiss-bench-9os7un7d"}), read_file({"path": "/home/nodiss/nodiss-bench-9os7un7d/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-9os7un7d/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-9os7un7d/tienda/modelos.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-9os7un7d/tienda/carrito.py", "old_text": "from tienda.), write_file({"path": "/home/nodiss/nodiss-bench-9os7un7d/pruebas_carrito.py", "content": "from tienda.), run_code({"command": "python3 pruebas_carrito.py", "cwd": "/home/nodiss/nodiss-bench-9os7un7d"}). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/nodiss-bench-9os7un7d/tienda/carrito.py`.  **Requisitos cumplidos:** 1. ✅ El método existe y devuelve `True` con "DES»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-kk8qfftx/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-kk8qfftx/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/nodiss-bench-kk8qfft), edit_file({"path": "/home/nodiss/nodiss-bench-kk8qfftx/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/nodiss-bench-kk8qfft), edit_file({"path": "/home/nodiss/nodiss-bench-kk8qfftx/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/nodiss-bench-kk8qfft), edit_file({"path": "/home/nodiss/nodiss-bench-kk8qfftx/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/nodiss-bench-kk8qfft), run_command({"command": "python3 -c \"print('el señor de los anillos'.split()[0].upper() + 'el señor d), edit_file({"path": "/home/nodiss/nodiss-bench-kk8qfftx/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/nodiss-bench-kk8qfft), edit_file({"path": "/home/nodiss/nodiss-bench-kk8qfftx/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/nodiss-bench-kk8qfft), run_command({"command": "python3 -c \"palabra = 'el señor de los anillos'; print(palabra[0].upper() + ), run_command({"command": "python3 -c \"palabra = 'señor'; print(palabra[0].upper() + palabra[1:].lower(), run_command({"command": "python3 -c \"palabra = 'de'; print(palabra[0].upper() + palabra[1:].lower())\), run_command({"command": "python3 -c \"from texto import capitalizar_titulo; print(capitalizar_titulo('), run_command({"command": "python3 -c \"palabra = 'de'; print(palabra[0].upper(), palabra[1:].lower())\"), run_command({"command": "python3 -c \"palabra = 'de'; print(palabra[0].upper() + palabra[1:].lower())\), run_command({"command": "python3 -c \"print('El Señor de los Anillos'.split())\""}), read_file({"path": "/home/nodiss/nodiss-bench-kk8qfftx/test_texto.py"}), run_command({"command": "python3 -c \"print('de'.capitalize())\""}), run_command({"command": "python3 -c \"from texto import capitalizar_titulo; print(repr(capitalizar_tit), run_command({"command": "python3 -c \"from texto import capitalizar_titulo; print(capitalizar_titulo('). Respuesta: «- **Archivos cambiados**: `texto.py` (se creó y se editó varias veces). - **Ejecuciones**: 17 (11 sin error). La última fue una prueba manual que funcionó. - **Estado de las pruebas**: `python3 -m uni»
- **regex-fechas** [es] salida.txt: 'Reunión el 2026-11-03 y entrega el 2027-01-15.\nTeléfono 600/11/22 no es fecha.\nNació el 1990-2-1.\n' . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-dieitxiu/fechas.py", "content": "#!/usr/bin/env python), run_code({"command": "echo \"Hola, mi fecha es 15/11/2026 y la tuya es 20/12/2025.\" > entrada.txt ). Respuesta: «El script funciona correctamente: - Convierte `15/11/2026` a `2026-11-15` - Convierte `20/12/2025` a `2025-12-20`  No se ha tocado nada más que el texto original.»
