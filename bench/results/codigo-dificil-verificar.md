# Banco de NoDiss · 20261113-235724

Modo auto, temperatura 0.6, duración total 1273.9 s.

19 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 51/57 (89 %) | 22.32 | 11.87 | 6.44 | 69.4 | 1858 | 1480 | 3 | 0 | 114 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 89 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| archivo-largo | 3/3 |
| grande-arreglar | 3/3 |
| grande-ampliar | 3/3 |
| depurar-ejecutando | 2/3 |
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

- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-dgreai7_/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-dgreai7_/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-dgreai7_/tienda/carrito.py", "old_text": "    def tota), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import), run_code({"command": "python3 -c \"\nimport sys\nsys.path.insert(0, '.')\nfrom carrito import Carri), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import), read_file({"path": "/home/nodiss/nodiss-bench-dgreai7_/tienda/modelos.py"}), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «El método funciona correctamente: - Con `DESC10`: devuelve `True` y aplica el 10% de descuento (200.0 → 180.0) - Con otro código: devuelve `False` y no aplica descuento (None)  **Resumen:** He añadido»
- **desde-pruebas** [es] pruebas: FAILED (failures=1). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-22uj8ge5/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-22uj8ge5/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-22uj8ge5"}), edit_file({"path": "/home/nodiss/nodiss-bench-22uj8ge5/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-22uj8ge5"}), edit_file({"path": "/home/nodiss/nodiss-bench-22uj8ge5/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-22uj8ge5"}), edit_file({"path": "/home/nodiss/nodiss-bench-22uj8ge5/texto.py", "old_text": "def es_palindromo(tex), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-22uj8ge5"}), edit_file({"path": "/home/nodiss/nodiss-bench-22uj8ge5/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-22uj8ge5"}), read_file({"path": "/home/nodiss/nodiss-bench-22uj8ge5/texto.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-22uj8ge5/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 test_texto.py", "cwd": "/home/nodiss/nodiss-bench-22uj8ge5"}), edit_file({"path": "/home/nodiss/nodiss-bench-22uj8ge5/texto.py", "old_text": "def capitalizar_titul). Respuesta: «He creado el módulo `texto.py` con las funciones `capitalizar_titulo`, `es_palindromo` y `contar_caracteres`.  **Estado actual:** - ✅ `es_palindromo` pasa las pruebas - ✅ `contar_caracteres` pasa las »
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-et87bt_e/paquete_tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-et87bt_e"}), read_file({"path": "/home/nodiss/nodiss-bench-et87bt_e/tienda"}), read_file({"path": "/home/nodiss/nodiss-bench-et87bt_e/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-et87bt_e/tienda/carrito.py", "old_text": "    def tota), read_file({"path": "/home/nodiss/nodiss-bench-et87bt_e/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-et87bt_e/tienda/modelos.py"}), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import), edit_file({"path": "/home/nodiss/nodiss-bench-et87bt_e/tienda/carrito.py", "old_text": "class Carrit), edit_file({"path": "/home/nodiss/nodiss-bench-et87bt_e/tienda/carrito.py", "old_text": "    def apli), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «He corregido el código. Ahora: - `aplicar_cupon("DESC10")` devuelve `True` y marca el cupón como aplicado - `aplicar_cupon("OTRO")` devuelve `False` - Una segunda llamada con "DESC10" devuelve `False`»
- **desde-pruebas** [es] pruebas: FAILED (failures=2). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-t80dggy5/test_texto.py"}), write_file({"path": "/home/nodiss/nodiss-bench-t80dggy5/texto.py", "content": "def capitalizar_titulo), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/nodiss-bench-t80dggy), edit_file({"path": "/home/nodiss/nodiss-bench-t80dggy5/texto.py", "old_text": "def es_palindromo(tex), edit_file({"path": "/home/nodiss/nodiss-bench-t80dggy5/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/nodiss-bench-t80dggy), read_file({"path": "/home/nodiss/nodiss-bench-t80dggy5/texto.py"}), run_command({"command": "cd /home/nodiss/nodiss-bench-t80dggy5 && python3 -c \"from texto import es_pa), run_command({"command": "cd /home/nodiss/nodiss-bench-t80dggy5 && python3 -c \"\ntexto = 'Anita lava l), run_command({"command": "cd /home/nodiss/nodiss-bench-t80dggy5 && python3 -c \"\ntexto = 'Anita lava l), edit_file({"path": "/home/nodiss/nodiss-bench-t80dggy5/texto.py", "old_text": "def es_palindromo(tex), run_command({"command": "cd /home/nodiss/nodiss-bench-t80dggy5 && python3 -c \"\ntexto = 'el señor de ), edit_file({"path": "/home/nodiss/nodiss-bench-t80dggy5/texto.py", "old_text": "def capitalizar_titul), run_code({"command": "python3 -m unittest test_texto.py", "cwd": "/home/nodiss/nodiss-bench-t80dggy), read_file({"path": "/home/nodiss/nodiss-bench-t80dggy5/texto.py"}). Respuesta: «**Logrado:** - Creé el archivo `texto.py` con las tres funciones requeridas: `capitalizar_titulo`, `es_palindromo` y `contar_caracteres`. - Las funciones `contar_caracteres` y `capitalizar_titulo` est»
- **depurar-ejecutando** [es] código 0, 3 líneas; nea 2.40
Pedido 2 de Luis (desconocida): total 9.90, media por línea 4.95
Pedido 3 de Marta (Soria): sin líneas, media 0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-_278rdc2/procesar.py"}), run_command({"command": "cd /home/nodiss/nodiss-bench-_278rdc2 && python3 procesar.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-_278rdc2/procesar.py", "old_text": "def informe(pedido), run_command({"command": "cd /home/nodiss/nodiss-bench-_278rdc2 && python3 procesar.py"}). Respuesta: «Arreglado: ahora imprime una línea por cada pedido, usando «desconocida» cuando falta la ciudad y mostrando «sin líneas, media 0» cuando no hay líneas.»
- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-u3zwo0wk", "contains": "class Carrito"}), read_file({"path": "/home/nodiss/nodiss-bench-u3zwo0wk/tienda/carrito.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-u3zwo0wk/tienda/carrito.py", "old_text": "    def tota), read_file({"path": "/home/nodiss/nodiss-bench-u3zwo0wk/tienda/carrito.py"}), run_code({"command": "python3 -c \"\nfrom tienda.carrito import Carrito\nfrom tienda.modelos import). Respuesta: «El método funciona correctamente: - `aplicar_cupon("DESC10")` devuelve `True` - `aplicar_cupon("OTRO10")` devuelve `False`»
