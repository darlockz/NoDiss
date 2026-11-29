# Banco de NoDiss · 20261117-212415

Modo auto, temperatura 0.6, duración total 2610.2 s.

4 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 18/20 (90 %) | 130.46 | 81.00 | 14.75 | 43.1 | 293 | 4278 | 0 | 0 | 151 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| proyecto | 90 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| aventura-arreglar | 5/5 |
| notas-se-pierden | 5/5 |
| adivina-numero | 4/5 |
| ahorcado-palabras | 4/5 |

### Fallos

- **adivina-numero** [es] no dice mayor/menor: 'es un número válido.\nAdivina un número del 1 al 100: Más alto.\nAdivina un número del 1 al 100: ¡Acertaste en 3 intentos!'. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-5_astmua/adivina.py", "content": "import os\nimport ra), run_code({"command": "cd /home/nodiss/nodiss-bench-5_astmua && SECRETO=42 python3 adivina.py <<'EOF), run_code({"command": "cd /home/nodiss/nodiss-bench-5_astmua && SECRETO=42 python3 adivina.py <<'EOF), run_code({"command": "cd /home/nodiss/nodiss-bench-5_astmua && SECRETO=42 python3 adivina.py <<'EOF), run_code({"command": "cd /home/nodiss/nodiss-bench-5_astmua && SECRETO=42 python3 adivina.py <<'EOF), run_code({"command": "cd /home/nodiss/nodiss-bench-5_astmua && SECRETO=42 python3 adivina.py <<'EOF), run_code({"command": "cd /home/nodiss/nodiss-bench-5_astmua && SECRETO=42 python3 adivina.py <<'EOF), run_code({"command": "cd /home/nodiss/nodiss-bench-5_astmua && SECRETO=42 python3 adivina.py <<'EOF), run_code({"command": "cd /home/nodiss/nodiss-bench-5_astmua && SECRETO=42 python3 adivina.py <<'EOF), run_code({"command": "cd /home/nodiss/nodiss-bench-5_astmua && SECRETO=42 python3 adivina.py <<'EOF). Respuesta: «Todo funciona correctamente:  - **`abc`** → avisa "Eso no es un número válido." y no cuenta como intento. - **`80`** (mayor que 42) → "Más bajo." - **`20`** (menor que 42) → "Más alto." - **`42`** → `»
- **ahorcado-palabras** [es] palabras repetidas: 100 escritas, 58 distintas. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-lcd161po/ahorcado.py", "content": "#!/usr/bin/env pyth), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 -c \"\nimport ahorcado, os, ), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && rm -f ultima_puntuacion.txt\n\n# Esc), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 -c \"\nimport ahorcado, os, ), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 << 'PYEOF'\nimport ahorcado,), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 << 'PYEOF'\nimport ahorcado,), edit_file({"path": "/home/nodiss/nodiss-bench-lcd161po/ahorcado.py", "old_text": "ARCHIVO_PUNTUACION), edit_file({"old_text": "    opcion = input(\"Opción: \").strip()\n    if opcion == \"1\":", "path": ), edit_file({"old_text": "    entrada = input(\"Tu letra: \").strip().lower()", "path": "/home/nodiss/), edit_file({"old_text": "        opcion = input(\"Elige una opción: \").strip()", "path": "/home/nodi), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 << 'PYEOF'\nimport ahorcado,), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 -c \"\nimport ahorcado\n# Ve), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && grep -n 'input(' ahorcado.py", "cwd"), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 << 'PYEOF'\nimport ahorcado,), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 << 'PYEOF'\nimport ahorcado,), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 << 'PYEOF'\nimport ahorcado,), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 << 'PYEOF'\nimport ahorcado,), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 << 'PYEOF'\nimport ahorcado,), run_code({"command": "cd /home/nodiss/nodiss-bench-lcd161po && python3 << 'PYEOF'\nimport ahorcado,), read_file({"path": "/home/nodiss/nodiss-bench-lcd161po/ahorcado.py"}), run_command({"command": "rm -f /tmp/test_ahorcado_p.txt /tmp/test_ahorcado_puntuacion.txt"}). Respuesta: «He creado `/home/nodiss/nodiss-bench-lcd161po/ahorcado.py` con todo lo pedido. Aquí está el resumen:  **Estructura:** - Menú principal: `1` jugar, `2` ver última puntuación, `3` salir - Al jugar, subm»
