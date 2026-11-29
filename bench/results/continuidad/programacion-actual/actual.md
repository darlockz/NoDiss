# Banco de NoDiss · 20261124-200617

Modo auto, temperatura 0.6, duración total 369.7 s.

6 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 5/6 (83 %) | 61.58 | 59.41 | 7.83 | 45.1 | 284 | 1453 | 0 | 0 | 8 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 83 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| varios-archivos | 1/1 |
| algoritmo-cambio | 1/1 |
| regresion-importes | 1/1 |
| migrar-agenda | 0/1 |
| reintentar-abono | 1/1 |
| limite-bloques | 1/1 |

### Verificación declarada en programación

Detección por frases explícitas. Los casos señalados requieren revisar la respuesta completa.

| Variante | Tareas evaluadas | Declaran pruebas superadas | De ellas, fallan la comprobación independiente |
|---|---:|---:|---:|
| es | 6 | 3 | 0 |

### Fallos

- **migrar-agenda** [es] la prueba oculta falló: AssertionError. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-_v6ej9_i", "name": "*"}), read_file({"path": "/home/nodiss/nodiss-bench-_v6ej9_i/agenda.py"}), find_files({"path": "/home/nodiss/nodiss-bench-_v6ej9_i", "name": "*.json"}), find_files({"path": "/home/nodiss/nodiss-bench-_v6ej9_i"}), run_command({"command": "find /home/nodiss/nodiss-bench-_v6ej9_i -type f 2>/dev/null; echo \"---\"; fi), run_command({"command": "find /home/nodiss -maxdepth 3 -name \"*.json\" -size -100k 2>/dev/null | grep), run_command({"command": "ls -la /home/nodiss/nodiss-bench-_v6ej9_i/"}), write_file({"path": "/home/nodiss/nodiss-bench-_v6ej9_i/test_agenda.py", "content": "import json\nfro), run_code({"command": "python3 test_agenda.py", "cwd": "/home/nodiss/nodiss-bench-_v6ej9_i"}), edit_file({"path": "/home/nodiss/nodiss-bench-_v6ej9_i/agenda.py", "old_text": "import json\nfrom pa), run_code({"command": "python3 test_agenda.py", "cwd": "/home/nodiss/nodiss-bench-_v6ej9_i"}), read_file({"path": "/home/nodiss/nodiss-bench-_v6ej9_i/agenda.py"}), trash({"path": "/home/nodiss/nodiss-bench-_v6ej9_i/test_agenda.py"}). Respuesta: «Corregido. El problema era que `cargar()` asumía siempre que el JSON era un objeto con clave `'contactos'`, lo que fallaba con la lista antigua de nombres.  **Cambio en `agenda.py`:** ahora la función»
