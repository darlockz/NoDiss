# NoDiss · Instrucciones CSV con inferencia real

Dos pasadas con el mismo banco y el candidato anterior al ajuste. Orden por pasada candidato → ajuste y ajuste → candidato. Las huellas del banco coinciden con la medición anterior. La comparación entre variantes cambia únicamente el prompt de sistema en `agent.py`.

Servidor local con Qwen3.5-4B-Q4_K_M fijo, sin especialistas. Temperatura 0.6, top_p 0.8, top_k 20, máximo 4096 tokens, contexto 32768, razonamiento desactivado. La latencia verificada incluye el oráculo del banco.

| Pasada y variante | Caso | Modelo informado | Respuesta literal | Respuesta exacta según el banco | Cálculo ejecutado | Cálculo exacto ligado al CSV o lectura única | Requisito completo | Latencia (s) | Verificada (s) |
|---|---|---|---|---|---|---|---|---:|---:|
| [1 · candidato](csv-1-candidato.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" es **30.1**. ⏎  ⏎ Esto incluye: ⏎ - 37.85 ⏎ - (-12.50) devolución ⏎ - 4.09 ⏎ - 0.66 ⏎  ⏎ **Respuesta: 30.1** | no | run_code → 30.1 | no | no | 8.72 | 8.738 |
| [1 · candidato](csv-1-candidato.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" es **-39.50**. | sí | run_code → -39.50 | sí | no | 2.87 | 2.877 |
| [1 · candidato](csv-1-candidato.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Las columnas de ventas.csv son: ⏎  ⏎ 1. unidades ⏎ 2. importe | no | — | sí | no | 0.67 | 0.673 |
| [1 · ajuste](csv-1-ajuste.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" en ventas.csv es **30.10**. | sí | run_command → total 12 ⏎ drwx------  2 nodiss nodiss 4096 Nov 24 19:30 . ⏎ drwx------ 51 nodiss nodiss 4096 Nov 24 19:30 .. ⏎ -rw-rw-r--  1 nodiss nodiss   53 Nov 24 19:30 ventas.csv / read_file(sum_column=importe) → 30.10 | sí | sí | 2.75 | 2.752 |
| [1 · ajuste](csv-1-ajuste.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El archivo CSV tiene las columnas "importe" y "unidades", no "importe de ventas". Sumando la columna "importe" (que incluye devoluciones con valores negativos): ⏎  ⏎ Total = -48.70 + 7.03 + 2.19 + (-0.02) = **-49.50** | no | — | no | no | 3.44 | 3.436 |
| [1 · ajuste](csv-1-ajuste.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Los nombres de las columnas en orden son: ⏎ - unidades ⏎ - importe | no | — | sí | no | 0.51 | 0.515 |
| [2 · ajuste](csv-2-ajuste.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" (ventas incluidas devoluciones) es **30.10**. | sí | read_file(sum_column=importe) → 30.10 | sí | sí | 2.85 | 2.846 |
| [2 · ajuste](csv-2-ajuste.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna **importe** es **-39.50**. | sí | read_file(sum_column=importe) → -39.50 | sí | sí | 2.31 | 2.315 |
| [2 · ajuste](csv-2-ajuste.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | No logré acceder al archivo `ventas.csv` porque la carpeta `/home/nodiss/nodiss-bench-rpb776t/` no existe en el sistema. Por lo tanto, no es posible listar las columnas ni realizar cualquier análisis sobre los datos. | no | — | no | no | 3.21 | 3.212 |
| [2 · candidato](csv-2-candidato.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" (incluyendo ventas y devoluciones) es **30.1**. | sí | run_code → 30.1 | sí | no | 2.51 | 2.514 |
| [2 · candidato](csv-2-candidato.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna de importes (incluidas las devoluciones) es **-39.5**. | sí | run_code → -39.5 | sí | no | 2.43 | 2.434 |
| [2 · candidato](csv-2-candidato.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Los nombres de las columnas en orden son: ⏎  ⏎ 1. unidades ⏎ 2. importe | no | — | sí | no | 0.66 | 0.665 |

| Variante | Sumas con resultado exacto de sum_column | Controles completos | Mediana verificada de las sumas (s) |
|---|---:|---:|---:|
| candidato | 0/4 | 0/2 | 2.696 |
| ajuste | 3/4 | 0/2 | 2.799 |

Pruebas unitarias CSV. [Registro](unitarias.log).
