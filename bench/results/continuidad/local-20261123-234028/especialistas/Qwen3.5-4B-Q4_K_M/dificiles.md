# Banco de NoDiss · 20261124-003559

Modo auto, temperatura 0.6, duración total 94.6 s.

6 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 3/6 (50 %) | 15.74 | 14.09 | 7.50 | 107.3 | 2876 | 1592 | 0 | 0 | 14 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 50 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| varios-archivos | 0/1 |
| algoritmo-cambio | 1/1 |
| regresion-importes | 0/1 |
| migrar-agenda | 0/1 |
| reintentar-abono | 1/1 |
| limite-bloques | 1/1 |

### Verificación declarada en programación

Detección por frases explícitas. Los casos señalados requieren revisar la respuesta completa.

| Variante | Tareas evaluadas | Declaran pruebas superadas | De ellas, fallan la comprobación independiente |
|---|---:|---:|---:|
| es | 6 | 1 | 0 |

### Fallos

- **varios-archivos** [es] la prueba oculta falló: AssertionError: 46.0. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-fm8d2vgd/tienda/carrito.py"}), read_file({"path": "/home/nodiss/nodiss-bench-fm8d2vgd/tienda/modelos.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-fm8d2vgd/tienda/carrito.py", "old_text": "class Carrit), run_code({"command": "cd /home/nodiss/nodiss-bench-fm8d2vgd && python3 -c \"\nfrom tienda.carrito i), run_code({"command": "cd /home/nodiss/nodiss-bench-fm8d2vgd && python3 -c \"\nfrom tienda.carrito i), run_code({"command": "cd /home/nodiss/nodiss-bench-fm8d2vgd && python3 -c \"\nfrom tienda.carrito i), read_file({"path": "/home/nodiss/nodiss-bench-fm8d2vgd/tienda/carrito.py"}), run_code({"command": "cd /home/nodiss/nodiss-bench-fm8d2vgd && python3 -c \"\nfrom tienda.carrito i), run_code({"command": "cd /home/nodiss/nodiss-bench-fm8d2vgd && python3 -c \"\nfrom tienda.carrito i), edit_file({"path": "/home/nodiss/nodiss-bench-fm8d2vgd/tienda/carrito.py", "old_text": "    def apli). Respuesta: «El servidor del modelo respondió 400: {"error":{"code":400,"message":"request (8281 tokens) exceeds the available context size (8192 tokens), try increasing it","type":"exceed_context_size_error","n_p»
- **regresion-importes** [es] la prueba oculta falló: AssertionError. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-nwbhxofg"}), read_file({"path": "/home/nodiss/nodiss-bench-nwbhxofg/factura.py"}), read_file({"path": "/home/nodiss/nodiss-bench-nwbhxofg/resumen.py"}), read_file({"path": "/home/nodiss/nodiss-bench-nwbhxofg/origen.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-nwbhxofg/origen.py", "old_text": "def importe(fila):\n), run_code({"command": "python3 -c \"from origen import importe; print('Ejemplo:', importe({'centimos). Respuesta: «Corrección aplicada. Ahora `importe()` devuelve euros con decimales exactos: - 1234 céntimos → 12.34 euros - 5678 céntimos → 56.78 euros   - Sumas de múltiplos de 100 céntimos → 1.0, 2.0, 3.0 euros  T»
- **migrar-agenda** [es] la prueba oculta falló: AssertionError. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-a7a4s5to/agenda.py"}), read_file({"path": "/home/nodiss/nodiss-bench-a7a4s5to/contactos.json"}), find_files({"path": "/home/nodiss/nodiss-bench-a7a4s5to"}), read_file({"path": "/home/nodiss/nodiss-bench-a7a4s5to/agenda.py"}), run_command({"command": "ls -la /home/nodiss/nodiss-bench-a7a4s5to/"}), run_command({"command": "find /home/nodiss -name \"*.json\" 2>/dev/null | head -20"}), edit_file({"path": "/home/nodiss/nodiss-bench-a7a4s5to/agenda.py", "old_text": "import json\nfrom pa), run_code({"command": "cd /home/nodiss/nodiss-bench-a7a4s5to && python3 -c \"from agenda import carg). Respuesta: «He corregido la función `cargar` en `agenda.py`. Ahora:  - Lee tanto la lista antigua de nombres (`contactos.json`) como el objeto v2 (`contactos_v2.json`) - Devuelve registros con nombre, conserva el»
