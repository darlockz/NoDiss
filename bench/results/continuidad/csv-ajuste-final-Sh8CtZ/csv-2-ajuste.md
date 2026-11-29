# Banco de NoDiss · 20261124-193043

Modo auto, temperatura 0.6, duración total 7.5 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 1/3 (33 %) | 2.49 | 3.33 | 5.00 | 110.8 | 1283 | 241 | 0 | 0 | 0 |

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

- **csv-importe-primero** [es] {'answer_exact': False, 'computed_output': False, 'file_dependency': False}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-9kr4tuam/importe de ventas.csv", "sum_column": "import), read_file({"path": "/home/nodiss/nodiss-bench-9kr4tuam/importe%20de%20ventas.csv"}), find_files({"path": "/home/nodiss/nodiss-bench-9kr4tuam", "name": "*.csv"}), read_file({"path": "/home/nodiss/nodiss-bench-9kr4tuam/ventas.csv", "sum_column": "importe de ventas), read_file({"path": "/home/nodiss/nodiss-bench-9kr4tuam/ventas.csv"}). Respuesta: «El archivo tiene las columnas "importe" y "unidades", no "importe de ventas". Sumando la columna "importe" (incluyendo devoluciones negativas):  -48.70 + 7.03 + 2.19 + (-0.02) = **-49.50**»
- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': True}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-wiufrdyp/ventas.csv"}). Respuesta: «Las columnas del archivo ventas.csv son:  ``` unidades,importe ```»
