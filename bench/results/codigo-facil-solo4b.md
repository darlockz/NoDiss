# Banco de NoDiss · 20261114-130052

Modo auto, temperatura 0.6, duración total 200.4 s.

24 tareas × 2 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 45/48 (94 %) | 4.16 | 3.68 | 4.54 | 109.4 | 2117 | 412 | 0 | 0 | 59 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 90 % |
| arreglar | 100 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| py-fizzbuzz | 2/2 |
| py-primos | 2/2 |
| py-contar-palabras | 2/2 |
| py-totales-csv | 2/2 |
| py-json-a-csv | 2/2 |
| py-clase-pila | 2/2 |
| py-argumentos | 0/2 |
| py-validar-email | 2/2 |
| py-top-ips | 2/2 |
| py-dias | 2/2 |
| sh-copia | 1/2 |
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

### Fallos

- **py-argumentos** [es] salidas 'Hola, --nombre' y 'Hola, mundo' . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-acpm9nny/saluda.py", "content": "#!/usr/bin/env python), run_code({"command": "python3 saluda.py --nombre", "cwd": "/home/nodiss/nodiss-bench-acpm9nny"}), run_code({"command": "python3 saluda.py", "cwd": "/home/nodiss/nodiss-bench-acpm9nny"}). Respuesta: «He creado el archivo `/home/nodiss/nodiss-bench-acpm9nny/saluda.py` que imprime «Hola, NOMBRE» cuando se pasa la opción `--nombre` y «Hola, mundo» si no se pasa.  Prueba confirmada: - `python3 saluda.»
- **sh-copia** [es] destino contiene [] cp: cannot stat './*.txt': No such file or directory. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-npr1wtl5/copia.sh", "content": "#!/bin/bash\n\n# Copia), run_command({"command": "chmod +x /home/nodiss/nodiss-bench-npr1wtl5/copia.sh"}). Respuesta: «He creado el script `/home/nodiss/nodiss-bench-npr1wtl5/copia.sh` que: - Copia todos los archivos `.txt` de la carpeta actual (origen) a una carpeta llamada `destino` - Crea la carpeta `destino` si no»
- **py-argumentos** [es] salidas 'Hola, --nombre' y 'Hola, mundo' . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-ntubnfol/saluda.py", "content": "#!/usr/bin/env python), run_code({"command": "python3 saluda.py", "cwd": "/home/nodiss/nodiss-bench-ntubnfol"}), run_code({"command": "python3 saluda.py Juan", "cwd": "/home/nodiss/nodiss-bench-ntubnfol"}). Respuesta: «He creado el archivo `saluda.py` que imprime «Hola, mundo» si no se pasa argumento y «Hola, NOMBRE» si se pasa la opción `--nombre` (o simplemente un nombre como argumento).  He probado: - `python3 sa»
