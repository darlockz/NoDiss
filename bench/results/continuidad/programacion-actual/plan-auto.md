# Banco de NoDiss · 20261124-201243

Modo auto, temperatura 0.6, duración total 103.1 s.

2 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 0/2 (0 %) | 51.50 | 51.50 | 8.50 | 46.3 | 320 | 1208 | 0 | 0 | 3 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 0 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| regresion-importes | 0/1 |
| migrar-agenda | 0/1 |

### Verificación declarada en programación

Detección por frases explícitas. Los casos señalados requieren revisar la respuesta completa.

| Variante | Tareas evaluadas | Declaran pruebas superadas | De ellas, fallan la comprobación independiente |
|---|---:|---:|---:|
| es | 2 | 0 | 0 |

### Fallos

- **regresion-importes** [es] la prueba oculta falló: AssertionError: el origen debe seguir entregando céntimos enteros. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-0s5kx4we/origen.py"}), read_file({"path": "/home/nodiss/nodiss-bench-0s5kx4we/factura.py"}), read_file({"path": "/home/nodiss/nodiss-bench-0s5kx4we/resumen.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-0s5kx4we/origen.py", "old_text": "def importe(fila):\n), read_file({"path": "/home/nodiss/nodiss-bench-0s5kx4we/tests.py"}), find_files({"path": "/home/nodiss/nodiss-bench-0s5kx4we", "name": "*.py"}), run_code({"command": "cd /home/nodiss/nodiss-bench-0s5kx4we && python3 -c \"\nfrom origen import im). Respuesta: «La regresión está corregida. El cambio fue en `origen.py`: `importe()` ahora divide los céntimos entre 100, devolviendo euros. Como `factura()` y `resumen()` llaman a `importe()`, ambos consumidores d»
- **migrar-agenda** [es] la prueba oculta falló: AssertionError. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-3axy4ozv"}), read_file({"path": "/home/nodiss/nodiss-bench-3axy4ozv/agenda.py"}), find_files({"path": "/home/nodiss/nodiss-bench-3axy4ozv", "name": "*", "limit": 50}), run_command({"command": "ls -la /home/nodiss/nodiss-bench-3axy4ozv/"}), run_command({"command": "python3 -c \"\nimport json, sys\n# Probemos con un JSON sin la clave 'contact), edit_file({"path": "/home/nodiss/nodiss-bench-3axy4ozv/agenda.py", "old_text": "import json\nfrom pa), run_code({"command": "cd /home/nodiss/nodiss-bench-3axy4ozv && python3 -c \"\nimport json, tempfile), read_file({"path": "/home/nodiss/nodiss-bench-3axy4ozv/agenda.py"}). Respuesta: «Corregido. El problema era que `cargar()` hacía `['contactos']` de forma directa, lo que fallaba si el JSON era una lista de nombres o un objeto sin esa clave.  Ahora la función: - Si el JSON es una *»
