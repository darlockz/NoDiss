# Banco de NoDiss · 20261124-193036

Modo auto, temperatura 0.6, duración total 6.6 s.

3 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 2/3 (67 %) | 2.21 | 2.95 | 4.67 | 110.9 | 1693 | 208 | 0 | 0 | 0 |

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

- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': True}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-9b8je3mg/ventas.csv"}). Respuesta: «Las columnas del archivo ventas.csv son:  ``` unidades,importe ```»
