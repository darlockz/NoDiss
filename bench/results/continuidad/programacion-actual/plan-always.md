# Banco de NoDiss · 20261124-201426

Modo auto, temperatura 0.6, duración total 124.0 s.

2 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 0/2 (0 %) | 61.94 | 61.94 | 10.50 | 47.0 | 340 | 1652 | 0 | 0 | 3 |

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

- **regresion-importes** [es] la prueba oculta falló: AssertionError: el origen debe seguir entregando céntimos enteros. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-io6b1wx5/src/origen.py"}), read_file({"path": "/home/nodiss/nodiss-bench-io6b1wx5/src/facturar.py"}), read_file({"path": "/home/nodiss/nodiss-bench-io6b1wx5/src/__init__.py"}), read_file({"path": "/home/nodiss/nodiss-bench-io6b1wx5"}), read_file({"path": "/home/nodiss/nodiss-bench-io6b1wx5/origen.py"}), read_file({"path": "/home/nodiss/nodiss-bench-io6b1wx5/factura.py"}), read_file({"path": "/home/nodiss/nodiss-bench-io6b1wx5/resumen.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-io6b1wx5/origen.py", "old_text": "def importe(fila):\n), run_code({"cwd": "/home/nodiss/nodiss-bench-io6b1wx5", "command": "python3 -c \"\nfrom origen impor), edit_file({"old_text": "def importe(fila):\n    return fila['centimos'] / 100", "path": "/home/nodis), run_code({"cwd": "/home/nodiss/nodiss-bench-io6b1wx5", "command": "python3 -c \"\nfrom origen impor). Respuesta: «Corregido. El problema era que `origen.py` devolvía los céntimos como enteros sin convertir a euros.  **Cambio realizado en `origen.py`:** - `importe()` ahora divide `fila['centimos']` entre 100 usand»
- **migrar-agenda** [es] la prueba oculta falló: TypeError: list indices must be integers or slices, not str. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-3v1hgpls"}), read_file({"path": "/home/nodiss/nodiss-bench-3v1hgpls/agenda.py"}), find_files({"path": "/home/nodiss/nodiss-bench-3v1hgpls", "limit": 50}), run_command({"command": "find /home/nodiss/nodiss-bench-3v1hgpls -type f 2>/dev/null"}), run_command({"command": "ls -la /home/nodiss/nodiss-bench-3v1hgpls/"}), write_file({"path": "/home/nodiss/nodiss-bench-3v1hgpls/agenda.py", "content": "import json\nfrom pat), run_code({"command": "cd /home/nodiss/nodiss-bench-3v1hgpls && python3 -c \"\nimport json, tempfile), read_file({"path": "/home/nodiss/nodiss-bench-3v1hgpls/agenda.py"}). Respuesta: «Listo. He corregido `agenda.py`:  - **Antes:** la función solo devolvía `data['contactos']`, que no existe en la estructura esperada. - **Ahora:** lee el JSON, acciona a `data['v2']` y devuelve una co»
