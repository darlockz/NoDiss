# Banco de NoDiss · 20261124-193459

Modo auto, temperatura 0.6, duración total 6.2 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 2/3 (67 %) | 2.05 | 2.45 | 4.33 | 110.9 | 1411 | 197 | 0 | 0 | 0 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| csv | 67 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| csv-importe-ultimo | 0/1 |
| csv-importe-primero | 1/1 |
| csv-solo-cabecera | 1/1 |

### Fallos

- **csv-importe-ultimo** [es] {'answer_exact': False, 'computed_output': False, 'file_dependency': False}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-6kiexnyh/importe de ventas.csv", "sum_column": "import), read_file({"path": "/home/nodiss/nodiss-bench-6kiexnyh/importe%20de%20ventas.csv"}), find_files({"path": "/home/nodiss/nodiss-bench-6kiexnyh", "name": "*.csv"}), read_file({"path": "/home/nodiss/nodiss-bench-6kiexnyh/ventas.csv"}). Respuesta: «El archivo real es `ventas.csv` y la columna se llama `importe`. El total de la columna `importe` es:  **39.10**»
