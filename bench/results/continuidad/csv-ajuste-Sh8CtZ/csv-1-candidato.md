# Banco de NoDiss · 20261124-192947

Modo auto, temperatura 0.6, duración total 12.3 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 1/3 (33 %) | 4.09 | 2.87 | 5.00 | 110.7 | 3004 | 277 | 0 | 0 | 3 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| csv | 33 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| csv-importe-ultimo | 0/1 |
| csv-importe-primero | 1/1 |
| csv-solo-cabecera | 0/1 |

### Fallos

- **csv-importe-ultimo** [es] {'answer_exact': False, 'computed_output': True, 'file_dependency': False}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-5kc9rk3r/importe_de_ventas.csv"}), find_files({"path": "/home/nodiss/nodiss-bench-5kc9rk3r", "name": "*.csv"}), read_file({"path": "/home/nodiss/nodiss-bench-5kc9rk3r/ventas.csv"}), run_code({"command": "python3 -c \"import csv; total=0; with open('/home/nodiss/nodiss-bench-5kc9rk), write_file({"content": "import csv\ntotal = 0\nwith open('/home/nodiss/nodiss-bench-5kc9rk3r/ventas.c), run_code({"command": "python3 sumar.py", "cwd": "/home/nodiss/nodiss-bench-5kc9rk3r"}). Respuesta: «El total de la columna "importe" es **30.1**.  Esto incluye: - 37.85 - (-12.50) devolución - 4.09 - 0.66  **Respuesta: 30.1**»
- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': True}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-ym7cr4yq/ventas.csv"}). Respuesta: «Las columnas de ventas.csv son:  1. unidades 2. importe»
