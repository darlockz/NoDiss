# Banco de NoDiss · 20261124-201635

Modo auto, temperatura 0.6, duración total 222.5 s.

4 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 2/4 (50 %) | 55.58 | 55.52 | 7.00 | 45.9 | 336 | 1331 | 0 | 0 | 7 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 50 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| regresion-importes | 0/1 |
| migrar-agenda | 0/1 |
| reintentar-abono | 1/1 |
| limite-bloques | 1/1 |

### Verificación declarada en programación

Detección por frases explícitas. Los casos señalados requieren revisar la respuesta completa.

| Variante | Tareas evaluadas | Declaran pruebas superadas | De ellas, fallan la comprobación independiente |
|---|---:|---:|---:|
| es | 4 | 1 | 0 |

### Fallos

- **regresion-importes** [es] la prueba oculta falló: AssertionError: el origen debe seguir entregando céntimos enteros. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-hxjgei1l/factura.py"}), read_file({"path": "/home/nodiss/nodiss-bench-hxjgei1l/resumen.py"}), read_file({"path": "/home/nodiss/nodiss-bench-hxjgei1l/origen.py"}), run_code({"command": "cd /home/nodiss/nodiss-bench-hxjgei1l && python3 -c \"\nimport copy\nfrom ori), edit_file({"path": "/home/nodiss/nodiss-bench-hxjgei1l/origen.py", "old_text": "def importe(fila):\n), run_code({"command": "cd /home/nodiss/nodiss-bench-hxjgei1l && python3 -c \"\nfrom origen import im), run_code({"command": "cd /home/nodiss/nodiss-bench-hxjgei1l && python3 -c \"\nfrom decimal import D). Respuesta: «Corregido. La regresión estaba en `origen.py`: `importe()` devolvía `int` (céntimos) en vez de `Decimal` (euros).  **Cambio:** se convierte `fila['centimos']` a `Decimal` y se divide entre 100. Como `»
- **migrar-agenda** [es] la prueba oculta falló: TypeError: list indices must be integers or slices, not str. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-wurxo9ut"}), read_file({"path": "/home/nodiss/nodiss-bench-wurxo9ut/agenda.py"}), run_command({"command": "ls -la /home/nodiss/nodiss-bench-wurxo9ut/"}), run_command({"command": "find /home/nodiss -maxdepth 3 -name \"*.json\" -o -name \"*.csv\" -o -name \"), run_command({"command": "find /home/nodiss -maxdepth 3 -type f 2>/dev/null | head -50"}), run_command({"command": "cd /home/nodiss/nodiss-bench-wurxo9ut && python3 -c \"\nimport json, pathlib\), write_file({"path": "/home/nodiss/nodiss-bench-wurxo9ut/agenda.py", "content": "import json\nfrom pat), run_command({"command": "cd /home/nodiss/nodiss-bench-wurxo9ut && python3 -c \"\nimport json, pathlib\), read_file({"path": "/home/nodiss/nodiss-bench-wurxo9ut/agenda.py"}). Respuesta: «Todo correcto. El código usa `dict(c)` para copiar cada contacto de v2 sin modificar el original, y `Path(p).read_text()` es solo lectura (no modifica el archivo).  **Resumen de cambios en `agenda.py`»
