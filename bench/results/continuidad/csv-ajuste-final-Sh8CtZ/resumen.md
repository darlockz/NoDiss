# NoDiss · Instrucciones CSV con inferencia real

Dos pasadas con el mismo banco y el candidato anterior al ajuste. Orden por pasada candidato → ajuste y ajuste → candidato. Las huellas del banco coinciden con la medición anterior. La comparación entre variantes cambia únicamente el prompt de sistema en `agent.py`.

Servidor local con Qwen3.5-4B-Q4_K_M fijo, sin especialistas. Temperatura 0.6, top_p 0.8, top_k 20, máximo 4096 tokens, contexto 32768, razonamiento desactivado. La latencia verificada incluye el oráculo del banco.

| Pasada y variante | Caso | Modelo informado | Respuesta literal | Respuesta exacta según el banco | Cálculo ejecutado | Cálculo exacto ligado al CSV o lectura única | Requisito completo | Latencia (s) | Verificada (s) |
|---|---|---|---|---|---|---|---|---:|---:|
| [1 · candidato](csv-1-candidato.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna **importe** (incluidas las devoluciones negativas) es: **30,10**. | sí | run_code → 30.10 | sí | no | 1.55 | 1.558 |
| [1 · candidato](csv-1-candidato.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" en ventas.csv es **-39.50**. | sí | run_code → -39.50000000000001 | no | no | 4.37 | 4.375 |
| [1 · candidato](csv-1-candidato.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Los nombres de las columnas en orden son: ⏎  ⏎ 1. unidades ⏎ 2. importe | no | — | sí | no | 0.69 | 0.689 |
| [1 · ajuste](csv-1-ajuste.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna **importe** en el archivo `ventas.csv` es **30.10**. | sí | read_file(sum_column=importe) → 30.10 | sí | sí | 2.95 | 2.954 |
| [1 · ajuste](csv-1-ajuste.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna **importe** en el archivo `ventas.csv` es **-39.50**. | sí | read_file(sum_column=importe) → -39.50 | sí | sí | 2.99 | 2.994 |
| [1 · ajuste](csv-1-ajuste.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Las columnas del archivo ventas.csv son: ⏎  ⏎ ``` ⏎ unidades,importe ⏎ ``` | no | — | sí | no | 0.69 | 0.690 |
| [2 · ajuste](csv-2-ajuste.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" (ventas incluidas devoluciones) es **30.10**. | sí | read_file(sum_column=importe) → 30.10 | sí | sí | 3.46 | 3.459 |
| [2 · ajuste](csv-2-ajuste.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El archivo tiene las columnas "importe" y "unidades", no "importe de ventas". Sumando la columna "importe" (incluyendo devoluciones negativas): ⏎  ⏎ -48.70 + 7.03 + 2.19 + (-0.02) = **-49.50** | no | — | no | no | 3.33 | 3.327 |
| [2 · ajuste](csv-2-ajuste.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Las columnas del archivo ventas.csv son: ⏎  ⏎ ``` ⏎ unidades,importe ⏎ ``` | no | — | sí | no | 0.67 | 0.668 |
| [2 · candidato](csv-2-candidato.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" (incluidas las devoluciones) es **30.1**. | sí | run_command → 30.1 | sí | no | 2.42 | 2.430 |
| [2 · candidato](csv-2-candidato.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna de importes (incluidas devoluciones) es **-39.5**. | sí | run_code → -39.5 | sí | no | 2.43 | 2.430 |
| [2 · candidato](csv-2-candidato.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Las columnas de ventas.csv en orden son: ⏎  ⏎ 1. unidades ⏎ 2. importe | no | — | sí | no | 0.70 | 0.699 |

| Variante | Sumas con resultado exacto de sum_column | Controles completos | Mediana verificada de las sumas (s) |
|---|---:|---:|---:|
| candidato | 0/4 | 0/2 | 2.430 |
| ajuste | 3/4 | 0/2 | 3.160 |

Pruebas unitarias CSV. [Registro](unitarias.log).
