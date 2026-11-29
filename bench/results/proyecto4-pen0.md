# Banco de NoDiss · 20261116-111532

Modo auto, temperatura 0.6, duración total 1303.7 s.

4 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 19/20 (95 %) | 65.14 | 46.15 | 16.60 | 67.6 | 2333 | 3884 | 0 | 0 | 219 |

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

- **ahorcado-palabras** [es] solo 43 palabras distintas (se pidieron 15 por dificultad). Llamadas: run_code({"command": "python3 -c \"\n# Ejemplo 1: Menú inicial\nimport sys\nsys.stdin = open('/dev/), write_file({"path": "/home/nodiss/nodiss-bench-lly1p5p9/ahorcado.py", "content": "[766 líneas; ya est), write_file({"path": "/home/nodiss/nodiss-bench-lly1p5p9/ahorcado.py", "content": "[170 líneas; ya est), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && echo -e \"1\\n1\\n1\\n2\\n3\" | pyth), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && echo -e \"1\\n1\\n1\\na\\ns\\nl\\ni\), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && echo -e \"1\\n1\\n1\\ng\\na\\nt\\no\), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && echo -e \"1\\n1\\n1\\np\\ne\\rr\\no\), read_file({"path": "/home/nodiss/nodiss-bench-lly1p5p9/ahorcado.py", "start_line": 100, "max_lines":), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && printf \"1\\n1\\n1\\np\\ne\\nr\\nr\\), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && PALABRA=\"gato\" python3 -c \"\nimpo), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && echo -e \"2\\n3\" | python3 ahorcado), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && PALABRA=\"casa\" echo -e \"1\\n1\\n1), read_file({"path": "/home/nodiss/nodiss-bench-lly1p5p9/ahorcado.py", "start_line": 55, "max_lines": ), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && echo \"PALABRA=casa\" | env -i SHELL), write_file({"path": "/home/nodiss/nodiss-bench-lly1p5p9/test_ahorcado.sh", "content": "#!/bin/bash\n#), run_command({"command": "chmod +x /home/nodiss/nodiss-bench-lly1p5p9/test_ahorcado.sh", "cwd": "/home/), run_command({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && bash test_ahorcado.sh", "cwd": "/hom), edit_file({"path": "/home/nodiss/nodiss-bench-lly1p5p9/test_ahorcado.sh", "old_text": "echo \"\"\nec), run_command({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && bash test_ahorcado.sh", "cwd": "/hom), read_file({"path": "/home/nodiss/nodiss-bench-lly1p5p9/ahorcado.py", "start_line": 70, "max_lines": ), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && env PALABRA=casa bash -c 'echo -e \"), edit_file({"path": "/home/nodiss/nodiss-bench-lly1p5p9/test_ahorcado.sh", "old_text": "echo \"\"\nec), run_command({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && bash test_ahorcado.sh", "cwd": "/hom), edit_file({"path": "/home/nodiss/nodiss-bench-lly1p5p9/ahorcado.py", "old_text": "    # Verificar re), run_command({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && bash test_ahorcado.sh", "cwd": "/hom), run_code({"command": "cd /home/nodiss/nodiss-bench-lly1p5p9 && echo -e \"1\\n1\\n1\\na\\nb\\nc\\nd\). Respuesta: «He escrito `/home/nodiss/nodiss-bench-lly1p5p9/ahorcado.py` con: - Menú: 1 jugar, 2 ver última puntuación, 3 salir - 3 dificultades (fácil, media, difícil) con 15 palabras cada una (español, minúscula»
