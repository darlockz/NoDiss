# Banco de NoDiss · 20261117-232926

Modo auto, temperatura 0.6, duración total 3126.1 s.

4 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 19/20 (95 %) | 156.26 | 109.52 | 14.55 | 42.8 | 327 | 4820 | 0 | 0 | 136 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| proyecto | 95 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| aventura-arreglar | 5/5 |
| notas-se-pierden | 5/5 |
| adivina-numero | 5/5 |
| ahorcado-palabras | 4/5 |

### Fallos

- **ahorcado-palabras** [es] adivinando g-a-t-o no gana: "NameError: name 'gana' is not defined. Did you mean: 'ganada'?". Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py", "content": "#!/usr/bin/env pyth), edit_file({"path": "/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py", "old_text": "def guardar_puntua), edit_file({"old_text": "        \"ganada\": gana,", "path": "/home/nodiss/nodiss-bench-8rtpzbxx/ahor), edit_file({"path": "/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py", "old_text": "        \"ganada\"), read_file({"path": "/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py"}), write_file({"path": "/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py", "content": "#!/usr/bin/env pyth), write_file({"content": "#!/usr/bin/env python3\n\"\"\"Ahorcado para la terminal.\"\"\"\n\nimport os\n), run_command({"command": "grep -n 'gana' /home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py"}), edit_file({"old_text": "        \"ganada\": gana,\n        \"palabra\": palabra,\n        \"fecha\":), run_command({"command": "sed -i 's/\"ganada\": gana,/\"ganada\": gana,/' /home/nodiss/nodiss-bench-8rt), run_command({"command": "python3 -c \"\nimport os\ncontent = open('/home/nodiss/nodiss-bench-8rtpzbxx/), run_command({"command": "grep -n '\\bgana\\b' /home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py"}), run_command({"command": "sed -i 's/\"ganada\": gana,/\"ganada\": gana,/' /home/nodiss/nodiss-bench-8rt), run_command({"command": "python3 << 'PYEOF'\nwith open('/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py), run_command({"command": "python3 << 'PYEOF'\nwith open('/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py), run_command({"command": "grep -n 'gana' /home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py"}), run_command({"command": "python3 << 'PYEOF'\nwith open('/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py), run_command({"command": "sed -n '46p' /home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py | cat -A"}), run_command({"command": "python3 << 'PYEOF'\nwith open('/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py), run_command({"command": "python3 << 'PYEOF'\nwith open('/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py), run_command({"command": "python3 << 'PYEOF'\nwith open('/home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py), run_command({"command": "python3 << 'PYEOF'\n# Generar el archivo ahorcado.py correctamente\nlines = [), run_command({"command": "cat > /home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py << 'ENDOFFILE'\n#!/usr/b), run_command({"command": "grep -n 'gana' /home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py"}), run_command({"command": "sed -n '46p' /home/nodiss/nodiss-bench-8rtpzbxx/ahorcado.py | xxd | head -5"}). Respuesta: «Lo siento, pero el archivo `ahorcado.py` tiene un error de variable: en la función `guardar_puntuacion` se usa `gana` en lugar de `ganada` (falta el `da`). Esto se repite en dos líneas (46 y 51).  No »
