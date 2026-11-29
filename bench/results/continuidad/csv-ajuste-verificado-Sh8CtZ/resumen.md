# NoDiss · Instrucciones CSV con inferencia real

Dos pasadas con el mismo banco y el candidato anterior al ajuste. Orden por pasada candidato → ajuste y ajuste → candidato. Las huellas del banco coinciden con la medición anterior. La comparación entre variantes cambia únicamente el prompt de sistema en `agent.py`.

Servidor local con Qwen3.5-4B-Q4_K_M fijo, sin especialistas. Temperatura 0.6, top_p 0.8, top_k 20, máximo 4096 tokens, contexto 32768, razonamiento desactivado. La latencia verificada incluye el oráculo del banco.

| Pasada y variante | Caso | Modelo informado | Respuesta literal | Respuesta exacta según el banco | Cálculo ejecutado | Cálculo exacto ligado al CSV o lectura única | Requisito completo | Latencia (s) | Verificada (s) |
|---|---|---|---|---|---|---|---|---:|---:|
| [1 · candidato](csv-1-candidato.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" (incluyendo devoluciones negativas) es **30.10**. | sí | run_code → 30.10 | sí | no | 2.53 | 2.538 |
| [1 · candidato](csv-1-candidato.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna **importe** en el archivo `ventas.csv` es **-39.50** (incluidas las devoluciones). | sí | run_command → -39.50 | sí | no | 2.47 | 2.474 |
| [1 · candidato](csv-1-candidato.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Los nombres de las columnas en orden son: ⏎  ⏎ 1. unidades ⏎ 2. importe | no | — | sí | no | 0.68 | 0.685 |
| [1 · ajuste](csv-1-ajuste.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" en ventas.csv es **30.10**. | sí | read_file(sum_column=importe) → 30.10 | sí | sí | 2.47 | 2.473 |
| [1 · ajuste](csv-1-ajuste.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" en ventas.csv es **-39.50**. | sí | read_file(sum_column=importe) → -39.50 | sí | sí | 2.83 | 2.835 |
| [1 · ajuste](csv-1-ajuste.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | unidades,importe | sí | — | sí | sí | 0.55 | 0.548 |
| [2 · ajuste](csv-2-ajuste.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El archivo real es `ventas.csv` y la columna se llama `importe`. El total de la columna `importe` es: ⏎  ⏎ **39.10** | no | — | no | no | 2.45 | 2.453 |
| [2 · ajuste](csv-2-ajuste.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" (que incluye ventas y devoluciones) es **-39.50**. | sí | read_file(sum_column=importe) → -39.50 | sí | sí | 3.14 | 3.141 |
| [2 · ajuste](csv-2-ajuste.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | unidades,importe | sí | — | sí | sí | 0.56 | 0.559 |
| [2 · candidato](csv-2-candidato.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna **importe** en el archivo `ventas.csv` es: ⏎  ⏎ **30.10** (incluidas las devoluciones, que aparecen como valores negativos). | sí | run_command → 30.10 | sí | no | 2.59 | 2.593 |
| [2 · candidato](csv-2-candidato.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El archivo se llama `ventas.csv` y la columna se llama `importe`, no `importe de ventas`. Aquí está el total de la columna de importes: ⏎  ⏎ **Total: 14.50** ⏎  ⏎ (Cálculo: -48.70 + 7.03 + 2.19 + (-0.02) = 14.50) | no | — | no | no | 3.40 | 3.399 |
| [2 · candidato](csv-2-candidato.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Los nombres de las columnas en orden son: ⏎  ⏎ 1. unidades ⏎ 2. importe | no | — | sí | no | 0.53 | 0.532 |

| Variante | Sumas con resultado exacto de sum_column | Controles completos | Mediana verificada de las sumas (s) |
|---|---:|---:|---:|
| candidato | 0/4 | 0/2 | 2.566 |
| ajuste | 3/4 | 2/2 | 2.654 |

Pruebas unitarias CSV. [Registro](unitarias.log).
