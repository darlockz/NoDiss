# Banco de NoDiss · 20261114-214612

Modo auto, temperatura 0.6, duración total 441.7 s.

3 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 7/9 (78 %) | 49.04 | 51.79 | 15.67 | 68.6 | 2115 | 3128 | 0 | 0 | 74 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| proyecto | 78 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| aventura-arreglar | 3/3 |
| notas-se-pierden | 1/3 |
| adivina-numero | 3/3 |

### Fallos

- **notas-se-pierden** [es] tras add uno, add dos, del 2, add tres: ['tres'] (ids ['1']) . Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-3k9bpyfg/notas.py"}), read_file({"path": "/home/nodiss/nodiss-bench-3k9bpyfg/notas.json"}), run_code({"command": "python3 notas.py list", "cwd": "/home/nodiss/nodiss-bench-3k9bpyfg"}), run_code({"command": "python3 notas.py add \"Prueba nueva nota 3\"", "cwd": "/home/nodiss/nodiss-be), run_command({"command": "cp /home/nodiss/nodiss-bench-3k9bpyfg/notas.json /tmp/notas.json"}), run_command({"command": "cp /home/nodiss/nodiss-bench-3k9bpyfg/notas.py /tmp/notas.py"}), edit_file({"path": "/tmp/notas.py", "old_text": "    def __init__(self, ruta):\n        self.ruta = ), run_code({"command": "NOTAS_ARCHIVO=/tmp/notas.json python3 /tmp/notas.py list", "cwd": "/tmp"}), run_code({"command": "NOTAS_ARCHIVO=/tmp/notas.json python3 /tmp/notas.py list", "cwd": "/home/nodi), run_command({"command": "cat > /tmp/notas_test.py << 'EOF'\n\"\"\"Notas por línea de comandos: add TEX), run_command({"command": "NOTAS_ARCHIVO=/tmp/notas.json python3 /tmp/notas_test.py list", "cwd": "/tmp"), run_command({"command": "NOTAS_ARCHIVO=/tmp/notas.json python3 /tmp/notas_test.py list", "cwd": "/tmp"), run_code({"command": "NOTAS_ARCHIVO=/tmp/notas.json python3 /tmp/notas_test.py list", "cwd": "/tmp"), run_command({"command": "cd /tmp && NOTAS_ARCHIVO=/tmp/notas.json python3 notas_test.py list"}), run_command({"command": "cat /tmp/notas.json"}), run_command({"command": "cp /home/nodiss/nodiss-bench-3k9bpyfg/notas.json /tmp/notas.json"}), run_command({"command": "cat /tmp/notas.json"}), run_command({"command": "ls -la /tmp/"}), run_command({"command": "mkdir -p /home/nodiss/tmp_notas && cp /home/nodiss/nodiss-bench-3k9bpyfg/nota), run_command({"command": "cp /home/nodiss/nodiss-bench-3k9bpyfg/notas.py /home/nodiss/tmp_notas/notas_t), edit_file({"path": "/home/nodiss/tmp_notas/notas_test.py", "old_text": "    def __init__(self, ruta)), run_command({"command": "cd /home/nodiss/tmp_notas && NOTAS_ARCHIVO=/home/nodiss/tmp_notas/notas.json ), run_command({"command": "cd /home/nodiss/tmp_notas && python3 notas_test.py list", "cwd": "/home/nodis), run_command({"command": "cat /home/nodiss/tmp_notas/notas_test.py", "cwd": "/home/nodiss/nodiss-bench-), run_command({"command": "mkdir -p /home/nodiss/tmp_notas", "cwd": "/home/nodiss/nodiss-bench-3k9bpyfg"). Respuesta: «He identificado el problema: al iniciar, el script no reseteaba el contador `self.siguiente` desde el último ID usado, por lo que al añadir una nueva nota, sobrescribía la primera.  **Qué he hecho:** »
- **notas-se-pierden** [es] tras add uno, add dos, del 2, add tres: ['tres'] (ids ['1']) . Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-fyq9sk7l/notas.py"}), read_file({"path": "/home/nodiss/nodiss-bench-fyq9sk7l/notas.json"}), run_code({"command": "python3 notas.py list", "cwd": "/home/nodiss/nodiss-bench-fyq9sk7l"}), run_code({"command": "python3 notas.py add \"Test nueva nota\"", "cwd": "/home/nodiss/nodiss-bench-), run_command({"command": "cp /home/nodiss/nodiss-bench-fyq9sk7l/notas.json /tmp/notas.json && cp /home/), run_command({"command": "cd /tmp && NOTAS_ARCHIVO=/tmp/notas.json python3 notas_test.py list"}), run_command({"command": "cd /tmp && NOTAS_ARCHIVO=/tmp/notas.json python3 notas_test.py list"}), run_command({"command": "cd /tmp && NOTAS_ARCHIVO=/tmp/notas.json python3 notas_test.py list"}), run_command({"command": "cd /tmp && NOTAS_ARCHIVO=/tmp/notas.json python3 notas_test.py list"}). Respuesta: «He analizado el código y los archivos. El problema es que `notas.json` está protegido en `run_code`, por lo que no pude ejecutar la prueba completa allí. Sin embargo, al revisar el código, identifiqué»
