# Banco de NoDiss · 20261124-204940

Modo auto, temperatura 0.6, duración total 139.2 s.

2 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 1/2 (50 %) | 69.58 | 69.58 | 11.00 | 42.1 | 149 | 1859 | 0 | 0 | 4 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 50 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| regresion-importes | 0/1 |
| migrar-agenda | 1/1 |

### Verificación declarada en programación

Detección por frases explícitas. Los casos señalados requieren revisar la respuesta completa.

| Variante | Tareas evaluadas | Declaran pruebas superadas | De ellas, fallan la comprobación independiente |
|---|---:|---:|---:|
| es | 2 | 0 | 0 |

### Fallos

- **regresion-importes** [es] la prueba oculta falló: AssertionError. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-1aaplqlh"}), read_file({"path": "/home/nodiss/nodiss-bench-1aaplqlh/origen.py"}), read_file({"path": "/home/nodiss/nodiss-bench-1aaplqlh/factura.py"}), read_file({"path": "/home/nodiss/nodiss-bench-1aaplqlh/resumen.py"}), write_file({"path": "/home/nodiss/nodiss-bench-1aaplqlh/test_regresion.py", "content": "\"\"\"Prueba ), run_code({"command": "python3 test_regresion.py", "cwd": "/home/nodiss/nodiss-bench-1aaplqlh"}), edit_file({"old_text": "from origen import importe\ndef factura(fila):\n    return importe(fila)", "), edit_file({"old_text": "from origen import importe\ndef resumen(filas):\n    return sum(importe(f) f), run_code({"command": "python3 test_regresion.py", "cwd": "/home/nodiss/nodiss-bench-1aaplqlh"}), read_file({"path": "/home/nodiss/nodiss-bench-1aaplqlh/factura.py"}), read_file({"path": "/home/nodiss/nodiss-bench-1aaplqlh/resumen.py"}). Respuesta: «Corregido. El problema era que `origen.importe()` devuelve céntimos como entero, pero ni `factura` ni `resumen` convertían a euros.  **Cambios realizados:**  - **`factura.py`**: convierte el entero de»
