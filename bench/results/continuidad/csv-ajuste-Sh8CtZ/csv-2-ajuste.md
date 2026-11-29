# Banco de NoDiss · 20261124-193007

Modo auto, temperatura 0.6, duración total 8.4 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 2/3 (67 %) | 2.79 | 2.85 | 5.67 | 111.2 | 2148 | 258 | 0 | 0 | 0 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| csv | 67 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| csv-importe-ultimo | 1/1 |
| csv-importe-primero | 1/1 |
| csv-solo-cabecera | 0/1 |

### Fallos

- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': False}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-rpb776t/ventas.csv"}), find_files({"path": "/home/nodiss/nodiss-bench-rpb776t", "name": "ventas.csv"}), read_file({"path": "/home/nodiss/nodiss-bench-rpb776t/ventas.csv"}), read_file({"path": "/home/nodiss/nodiss-bench-rpb776t/ventas.csv"}), read_file({"path": "/home/nodiss/nodiss-bench-rpb776t/ventas.csv"}). Respuesta: «No logré acceder al archivo `ventas.csv` porque la carpeta `/home/nodiss/nodiss-bench-rpb776t/` no existe en el sistema. Por lo tanto, no es posible listar las columnas ni realizar cualquier análisis »
