# Banco de Faro · 20261113-032450

Modo auto, temperatura 0.6, duración total 1309.2 s.

18 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 47/54 (87 %) | 24.21 | 18.40 | 6.85 | 69.8 | 2402 | 1534 | 0 | 0 | 101 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 87 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| grande-arreglar | 3/3 |
| grande-ampliar | 3/3 |
| depurar-ejecutando | 2/3 |
| varios-archivos | 1/3 |
| desde-pruebas | 1/3 |
| app-tareas | 3/3 |
| algoritmo-cambio | 3/3 |
| dos-bugs | 3/3 |
| sh-organiza | 3/3 |
| csv-medias | 3/3 |
| regex-fechas | 1/3 |
| clase-agenda | 3/3 |
| recursion-aplanar | 3/3 |
| pruebas-fallan | 3/3 |
| sqlite-top | 3/3 |
| c-no-compila | 3/3 |
| escribir-pruebas | 3/3 |
| parser-duracion | 3/3 |

### Fallos

- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: run_command({"command": "find /home/nodiss/faro-bench-rl4ll5wr -name \"*.py\" -type f", "cwd": "/home/), read_file({"path": "/home/nodiss/faro-bench-rl4ll5wr/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/faro-bench-rl4ll5wr/tienda/carrito.py", "old_text": "class Carrito:), edit_file({"path": "/home/nodiss/faro-bench-rl4ll5wr/tienda/carrito.py", "old_text": "    def total(), run_code({"command": "cd /home/nodiss/faro-bench-rl4ll5wr && python3 -c \"\nfrom tienda.carrito imp). Respuesta: «Añadí el método `aplicar_cupon(codigo)` a la clase `Carrito`:  - Con código `DESC10` devuelve `True` y marca el cupón como aplicado - Con cualquier otro código devuelve `False` - El cupón solo se pued»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/faro-bench-9mddr94s/test_texto.py"}), write_file({"path": "/home/nodiss/faro-bench-9mddr94s/texto.py", "content": "def capitalizar_titulo(t), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-9mddr94s"}), edit_file({"path": "/home/nodiss/faro-bench-9mddr94s/texto.py", "old_text": "def capitalizar_titulo(), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-9mddr94s"}), edit_file({"path": "/home/nodiss/faro-bench-9mddr94s/texto.py", "old_text": "def capitalizar_titulo(), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-9mddr94s"}), edit_file({"path": "/home/nodiss/faro-bench-9mddr94s/texto.py", "old_text": "def es_palindromo(texto), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-9mddr94s"}), edit_file({"path": "/home/nodiss/faro-bench-9mddr94s/texto.py", "old_text": "def es_palindromo(texto), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-9mddr94s"}), run_command({"command": "python3 -c \"texto = 'Anita lava la tina'; texto_normalizado = ''.join(c.lowe), read_file({"path": "/home/nodiss/faro-bench-9mddr94s/texto.py"}), run_command({"command": "cd /home/nodiss/faro-bench-9mddr94s && python3 -c \"from texto import es_pali), run_command({"command": "cd /home/nodiss/faro-bench-9mddr94s && python3 -c \"texto = 'Dábale arroz a l). Respuesta: «El problema es que "Dábale arroz a la zorra el abad" no es un palíndromo real, pero la prueba espera que sea True. Revisando el código, la función filtra caracteres que no son letras alfabéticas, pero»
- **depurar-ejecutando** [es] código 0, 3 líneas; ia por línea 2.40
Pedido 2 de Luis (desconocida): total 9.90, media por línea 4.95
Pedido 3 de Marta (Soria): sin líneas. Llamadas: read_file({"path": "/home/nodiss/faro-bench-j2msbv6t/procesar.py"}), edit_file({"path": "/home/nodiss/faro-bench-j2msbv6t/procesar.py", "old_text": "PEDIDOS = \"\"\"[\n ), read_file({"path": "/home/nodiss/faro-bench-j2msbv6t/procesar.py"}), write_file({"path": "/home/nodiss/faro-bench-j2msbv6t/procesar.py", "content": "import json\n\nPEDIDO), write_file({"path": "/home/nodiss/faro-bench-j2msbv6t/procesar.py", "content": "import json\n\nPEDIDO), run_code({"command": "python3 procesar.py", "cwd": "/home/nodiss/faro-bench-j2msbv6t"}). Respuesta: «He arreglado `procesar.py`. Ahora:  1. **Ciudad faltante**: Usa `.get("ciudad", "desconocida")` para mostrar "desconocida" cuando no hay ciudad (Luis) 2. **Sin líneas**: Detecta `if not lineas` e impr»
- **regex-fechas** [es] salida.txt: 'Reunión el 2026-11-03 y entrega el 2027-01-15.\nTeléfono 600/11/22 no es fecha.\nNació el 1990-2-01.\n' . Llamadas: write_file({"path": "/home/nodiss/faro-bench-y1d6oy8b/fechas.py", "content": "#!/usr/bin/env python3\), run_code({"command": "cat > prueba.txt << 'EOF'\nEl evento es el 15/12/2025\nLa reunión fue el 5/1/), run_code({"command": "python3 fechas.py prueba.txt resultado.txt", "cwd": "/home/nodiss/faro-bench-), run_code({"command": "cat resultado.txt", "cwd": "/home/nodiss/faro-bench-y1d6oy8b"}). Respuesta: «He creado `/home/nodiss/faro-bench-y1d6oy8b/fechas.py` que:  - Recibe dos argumentos: archivo de entrada y archivo de salida - Convierte todas las fechas en formato `D/M/AAAA` o `DD/MM/AAAA` a `AAAA-M»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: find_files({"path": "/home/nodiss/faro-bench-p0_5_dw6", "contains": "class Carrito", "limit": 10}), read_file({"path": "/home/nodiss/faro-bench-p0_5_dw6/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/faro-bench-p0_5_dw6/tienda/carrito.py", "old_text": "class Carrito:), edit_file({"path": "/home/nodiss/faro-bench-p0_5_dw6/tienda/carrito.py", "old_text": "    def total(), read_file({"path": "/home/nodiss/faro-bench-p0_5_dw6/tienda/carrito.py"}), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He añadido el método `aplicar_cupon(codigo)` a la clase `Carrito` en `/home/nodiss/faro-bench-p0_5_dw6/tienda/carrito.py`.  **Cambios realizados:** - Añadí el flag `self.cupon_aplicado = False` en `__»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "test_texto.py"}), write_file({"path": "texto.py", "content": "def capitalizar_titulo(texto):\n    \"\"\"Convierte el te), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-zp8rrsaw"}), edit_file({"path": "texto.py", "old_text": "def capitalizar_titulo(texto):\n    \"\"\"Convierte el t), edit_file({"path": "texto.py", "old_text": "def es_palindromo(texto):\n    \"\"\"Verifica si el text), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-zp8rrsaw"}), edit_file({"path": "texto.py", "old_text": "def capitalizar_titulo(texto):\n    \"\"\"Convierte el t), edit_file({"path": "texto.py", "old_text": "def capitalizar_titulo(texto):\n    \"\"\"Convierte el t), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/faro-bench-zp8rrsaw"}). Respuesta: «No obtuve respuesta del modelo.»
- **regex-fechas** [es] salida.txt: 'Reunión el 2026-11-03 y entrega el 2027-01-15.\nTeléfono 600/11/22 no es fecha.\nNació el 1990-2-1.\n' . Llamadas: write_file({"path": "/home/nodiss/faro-bench-bluuy1ef/fechas.py", "content": "#!/usr/bin/env python3\), run_code({"command": "echo \"La fecha es 15/11/2026 y también 05/12/2025. Hoy es 1/1/2024.\" > prue). Respuesta: «He creado `/home/nodiss/faro-bench-bluuy1ef/fechas.py` que:  - Recibe dos argumentos: archivo de entrada y archivo de salida - Convierte todas las fechas en formato `D/M/AAAA` o `DD/MM/AAAA` a `AAAA-M»
