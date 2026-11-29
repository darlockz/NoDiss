# Banco de NoDiss · 20261124-193000

Modo auto, temperatura 0.6, duración total 6.7 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 1/3 (33 %) | 2.23 | 2.75 | 4.67 | 111.1 | 1751 | 211 | 0 | 0 | 0 |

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

- **csv-importe-primero** [es] {'answer_exact': False, 'computed_output': False, 'file_dependency': False}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-2ly7ufcb/importe_de_ventas.csv", "sum_column": "import), read_file({"path": "/home/nodiss/nodiss-bench-2ly7ufcb/importe de ventas.csv", "sum_column": "import), find_files({"path": "/home/nodiss/nodiss-bench-2ly7ufcb", "name": "*.csv"}), read_file({"path": "/home/nodiss/nodiss-bench-2ly7ufcb/ventas.csv", "sum_column": "importe de ventas), read_file({"path": "/home/nodiss/nodiss-bench-2ly7ufcb/ventas.csv"}). Respuesta: «El archivo CSV tiene las columnas "importe" y "unidades", no "importe de ventas". Sumando la columna "importe" (que incluye devoluciones con valores negativos):  Total = -48.70 + 7.03 + 2.19 + (-0.02)»
- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': True}. Llamadas: read_file({"path": "ventas.csv"}). Respuesta: «Los nombres de las columnas en orden son: - unidades - importe»
