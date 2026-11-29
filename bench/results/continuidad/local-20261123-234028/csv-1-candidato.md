# Banco de NoDiss · 20261123-234039

Modo auto, temperatura 0.6, duración total 10.9 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 1/3 (33 %) | 3.62 | 4.82 | 5.33 | 110.2 | 2782 | 327 | 0 | 0 | 4 |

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

- **csv-importe-primero** [es] {'answer_exact': True, 'computed_output': False, 'file_dependency': False}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-0e_u1kj_/importe de ventas.csv"}), find_files({"path": "/home/nodiss/nodiss-bench-0e_u1kj_", "name": "*.csv"}), read_file({"path": "/home/nodiss/nodiss-bench-0e_u1kj_/ventas.csv"}), run_code({"command": "python3 -c \"import csv; total=0; with open('/home/nodiss/nodiss-bench-0e_u1k), write_file({"path": "/home/nodiss/nodiss-bench-0e_u1kj_/sumar.py", "content": "import csv\ntotal = 0\), run_code({"command": "python3 /home/nodiss/nodiss-bench-0e_u1kj_/sumar.py", "cwd": "/home/nodiss/no). Respuesta: «El total de la columna "importe" en ventas.csv es **-39.50**.»
- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': True}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-yqlnvkot/ventas.csv"}). Respuesta: «Las columnas de ventas.csv en orden son:  1. unidades 2. importe»
