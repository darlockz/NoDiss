# NoDiss · Instrucciones CSV con inferencia real

Dos pasadas con el mismo banco y el candidato anterior al ajuste. Orden por pasada candidato → ajuste y ajuste → candidato. Las huellas del banco coinciden con la medición anterior. La comparación entre variantes cambia únicamente el prompt de sistema en `agent.py`.

Servidor local con Qwen3.5-4B-Q4_K_M fijo, sin especialistas. Temperatura 0.6, top_p 0.8, top_k 20, máximo 4096 tokens, contexto 32768, razonamiento desactivado. La latencia verificada incluye el oráculo del banco.

| Pasada y variante | Caso | Modelo informado | Respuesta literal | Respuesta exacta según el banco | Cálculo ejecutado | Cálculo exacto ligado al CSV o lectura única | Requisito completo | Latencia (s) | Verificada (s) |
|---|---|---|---|---|---|---|---|---:|---:|
| [1 · candidato](csv-1-candidato.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" en el archivo ventas.csv es **30.10**. | sí | read_file(sum_column=importe) → 30.10 | sí | sí | 2.36 | 2.364 |
| [1 · candidato](csv-1-candidato.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna de importes de ventas (incluidas las devoluciones) es **-39.50**. | sí | run_command → /home/nodiss/nodiss-bench-89rjflqh/ventas.csv / run_code → -39.50 | sí | no | 2.77 | 2.777 |
| [1 · candidato](csv-1-candidato.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Las columnas de ventas.csv son: ⏎  ⏎ 1. unidades ⏎ 2. importe | no | — | sí | no | 0.65 | 0.654 |
| [1 · ajuste](csv-1-ajuste.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna **importe** en ventas.csv es: **30.10**. | sí | read_file(sum_column=importe) → 30.10 | sí | sí | 3.51 | 3.505 |
| [1 · ajuste](csv-1-ajuste.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna **importe** en el archivo ventas.csv es: **-39.50** | sí | read_file(sum_column=importe) → -39.50 | sí | sí | 2.70 | 2.705 |
| [1 · ajuste](csv-1-ajuste.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | unidades,importe | sí | — | sí | sí | 0.55 | 0.547 |
| [2 · ajuste](csv-2-ajuste.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" en ventas.csv es **30.10**. | sí | read_file(sum_column=importe) → 30.10 | sí | sí | 2.80 | 2.805 |
| [2 · ajuste](csv-2-ajuste.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" en ventas.csv es **-39.50**. | sí | read_file(sum_column=importe) → -39.50 | sí | sí | 2.85 | 2.853 |
| [2 · ajuste](csv-2-ajuste.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | unidades,importe | sí | — | sí | sí | 0.40 | 0.400 |
| [2 · candidato](csv-2-candidato.json) | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" en ventas.csv es **30.1**. | sí | run_code → 30.1 | sí | no | 2.51 | 2.512 |
| [2 · candidato](csv-2-candidato.json) | csv-importe-primero | Qwen3.5-4B-Q4_K_M | El total de la columna "importe" en ventas.csv es **-39.50** (incluidas las devoluciones). | sí | read_file(sum_column=importe) → -39.50 | sí | sí | 2.33 | 2.326 |
| [2 · candidato](csv-2-candidato.json) | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | Los nombres de las columnas en orden son: ⏎  ⏎ 1. unidades ⏎ 2. importe | no | — | sí | no | 0.67 | 0.665 |

| Variante | Sumas con resultado exacto de sum_column | Controles completos | Mediana verificada de las sumas (s) |
|---|---:|---:|---:|
| candidato | 2/4 | 0/2 | 2.438 |
| ajuste | 4/4 | 2/2 | 2.829 |

Pruebas unitarias CSV. [Registro](unitarias.log).
