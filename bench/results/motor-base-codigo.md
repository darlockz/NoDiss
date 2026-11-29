# Banco de Faro · 20261113-112403

Modo auto, temperatura 0.6, duración total 459.1 s.

42 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 39/42 (93 %) | 10.91 | 7.23 | 4.81 | 70.0 | 1591 | 720 | 0 | 0 | 56 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 100 % |
| arreglar | 100 % |
| codigo-dificil | 83 % |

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
| py-validar-email | 1/1 |
| py-top-ips | 1/1 |
| py-dias | 1/1 |
| sh-copia | 1/1 |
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
| grande-arreglar | 1/1 |
| grande-ampliar | 1/1 |
| depurar-ejecutando | 0/1 |
| varios-archivos | 0/1 |
| desde-pruebas | 0/1 |
| app-tareas | 1/1 |
| algoritmo-cambio | 1/1 |
| dos-bugs | 1/1 |
| sh-organiza | 1/1 |
| csv-medias | 1/1 |
| regex-fechas | 1/1 |
| clase-agenda | 1/1 |
| recursion-aplanar | 1/1 |
| pruebas-fallan | 1/1 |
| sqlite-top | 1/1 |
| c-no-compila | 1/1 |
| escribir-pruebas | 1/1 |
| parser-duracion | 1/1 |

### Fallos

- **depurar-ejecutando** [es] código 0, 3 líneas; nea 2.40
Pedido 2 de Luis (desconocida): total 9.90, media por línea 4.95
Pedido 3 de Marta (Soria): sin líneas, media 0. Llamadas: read_file({"path": "/home/nodiss/faro-bench-y8dc6bdj/procesar.py"}), edit_file({"path": "/home/nodiss/faro-bench-y8dc6bdj/procesar.py", "old_text": "def informe(pedidos)), run_code({"command": "python3 procesar.py", "cwd": "/home/nodiss/faro-bench-y8dc6bdj"}). Respuesta: «Arreglado. El script ahora:  1. Imprime «desconocida» cuando falta la ciudad (pedido 2 de Luis) 2. Imprime «sin líneas, media 0» cuando no hay líneas (pedido 3 de Marta) 3. Muestra correctamente los p»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/faro-bench-xh_hd4q6/tienda.py"}), read_file({"path": "/home/nodiss/faro-bench-xh_hd4q6"}), read_file({"path": "/home/nodiss/faro-bench-xh_hd4q6/tienda"}), read_file({"path": "/home/nodiss/faro-bench-xh_hd4q6/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/faro-bench-xh_hd4q6/tienda/carrito.py", "old_text": "    def total(), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He añadido correctamente el método `aplicar_cupon` a la clase Carrito. El método:  - Con el código "DESC10" devuelve `True` - Con cualquier otro código devuelve `False`  La prueba confirma que funcion»
- **desde-pruebas** [es] pruebas: FAILED (failures=1). Llamadas: read_file({"path": "/home/nodiss/faro-bench-s3l6s28o/test_texto.py"}), write_file({"path": "/home/nodiss/faro-bench-s3l6s28o/texto.py", "content": "def capitalizar_titulo(t), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/faro-bench-s3l6s28o"), edit_file({"path": "/home/nodiss/faro-bench-s3l6s28o/texto.py", "old_text": "def capitalizar_titulo(), edit_file({"path": "/home/nodiss/faro-bench-s3l6s28o/texto.py", "old_text": "def es_palindromo(texto), run_command({"command": "python3 -c \"\ntexto = 'Dábale arroz a la zorra el abad'\nlimpio = ''.join(c.), run_command({"command": "python3 -c \"\ntexto = 'Dábale arroz a la zorra el abad'\n# Solo ignorar mayú), run_command({"command": "python3 -c \"\ntexto = 'Dábale arroz a la zorra el abad'\n# Ignorar tildes, m), run_command({"command": "python3 -c \"\ntexto = 'Dábale arroz a la zorra el abad'\n# Mapeo de tildes\n), edit_file({"path": "/home/nodiss/faro-bench-s3l6s28o/texto.py", "old_text": "def es_palindromo(texto), run_code({"command": "python3 -m unittest test_texto.py -v", "cwd": "/home/nodiss/faro-bench-s3l6s2), run_command({"command": "python3 -c \"\ntexto = 'el señor de los anillos'\npalabras = texto.split()\ni), run_command({"command": "python3 -c \"\ntexto = 'el señor de los anillos'\nprint(' '.join(palabra.capi), run_command({"command": "python3 -c \"\ndef capitalizar_titulo(texto):\n    if not texto:\n        ret), run_command({"command": "python3 -c \"\ntexto = 'el señor de los anillos'\nprint(texto.title())\n\""}). Respuesta: «He escrito `texto.py` con las funciones `capitalizar_titulo`, `es_palindromo` y `contar_caracteres`. - `es_palindromo` ya pasa las pruebas (incluye manejo de tildes). - `capitalizar_titulo` aún falla »
