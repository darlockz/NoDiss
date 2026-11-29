# Banco de NoDiss · 20261123-234033

Modo auto, temperatura 0.6, duración total 6.4 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 1/3 (33 %) | 2.12 | 1.74 | 3.67 | 110.7 | 1894 | 201 | 0 | 0 | 3 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| csv | 33 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| csv-importe-ultimo | 1/1 |
| csv-importe-primero | 0/1 |
| csv-solo-cabecera | 0/1 |

### Fallos

- **csv-importe-primero** [es] {'answer_exact': True, 'computed_output': False, 'file_dependency': False}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-nw7h1qrs/ventas.csv"}), run_code({"command": "python3 -c \"import csv; total=0; with open('ventas.csv') as f: reader=csv.re), write_file({"path": "/home/nodiss/nodiss-bench-nw7h1qrs/calcular.py", "content": "import csv\ntotal =), run_code({"command": "python3 calcular.py", "cwd": "/home/nodiss/nodiss-bw7h1qrs"}), run_code({"command": "python3 calcular.py", "cwd": "/home/nodiss/nodiss-bench-nw7h1qrs"}). Respuesta: «El total de la columna "importe" en ventas.csv, incluyendo devoluciones, es **-39.50**.»
- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': True}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-qkzrtyv4/ventas.csv"}). Respuesta: «Los nombres de las columnas en orden son: 1. unidades 2. importe»
