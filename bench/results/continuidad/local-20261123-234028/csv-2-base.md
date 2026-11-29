# Banco de NoDiss · 20261123-234103

Modo auto, temperatura 0.6, duración total 5.6 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 2/3 (67 %) | 1.87 | 1.51 | 3.33 | 110.7 | 1938 | 177 | 0 | 0 | 3 |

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

- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': True}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-2acj7acp/ventas.csv"}). Respuesta: «Los nombres de las columnas en orden son:  1. unidades 2. importe»
