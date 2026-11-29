# Banco de NoDiss · 20261124-193029

Modo auto, temperatura 0.6, duración total 6.6 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 1/3 (33 %) | 2.20 | 1.55 | 4.00 | 110.3 | 1516 | 213 | 0 | 0 | 3 |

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

- **csv-importe-primero** [es] {'answer_exact': True, 'computed_output': False, 'file_dependency': False}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-fizsmxl1/importe_de_ventas.csv"}), find_files({"path": "/home/nodiss/nodiss-bench-fizsmxl1", "name": "*.csv"}), read_file({"path": "/home/nodiss/nodiss-bench-fizsmxl1/ventas.csv"}), run_code({"command": "python3 -c \"import csv; total=0; with open('ventas.csv', newline='') as f: r), write_file({"content": "import csv\ntotal = 0\nwith open('ventas.csv', newline='') as f:\n    reader ), run_code({"command": "cd /home/nodiss/nodiss-bench-fizsmxl1 && python3 calcular_total.py", "cwd": "). Respuesta: «El total de la columna "importe" en ventas.csv es **-39.50**.»
- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': True}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-9cr2vsvi/ventas.csv"}). Respuesta: «Los nombres de las columnas en orden son:  1. unidades 2. importe»
