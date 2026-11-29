# Banco de NoDiss · 20261124-193505

Modo auto, temperatura 0.6, duración total 6.5 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 1/3 (33 %) | 2.17 | 2.59 | 4.33 | 110.9 | 1674 | 207 | 0 | 0 | 0 |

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

- **csv-importe-primero** [es] {'answer_exact': False, 'computed_output': False, 'file_dependency': False}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-huspfk02/importe de ventas.csv", "sum_column": "import), read_file({"path": "/home/nodiss/nodiss-bench-huspfk02/importe de ventas.csv"}), find_files({"path": "/home/nodiss/nodiss-bench-huspfk02", "name": "*.csv"}), read_file({"path": "/home/nodiss/nodiss-bench-huspfk02/ventas.csv", "sum_column": "importe de ventas), read_file({"path": "/home/nodiss/nodiss-bench-huspfk02/ventas.csv"}). Respuesta: «El archivo se llama `ventas.csv` y la columna se llama `importe`, no `importe de ventas`. Aquí está el total de la columna de importes:  **Total: 14.50**  (Cálculo: -48.70 + 7.03 + 2.19 + (-0.02) = 14»
- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': True}. Llamadas: read_file({"path": "ventas.csv"}). Respuesta: «Los nombres de las columnas en orden son:  1. unidades 2. importe»
