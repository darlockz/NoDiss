# Validación adicional de las instrucciones CSV

Tres pasadas con tres casos distintos por pasada. Se conservó la versión ajustada y el muestreo anterior (temperatura 0.6, top_p 0.8, top_k 20, máximo 4096 tokens, contexto 32768 y razonamiento desactivado). Las huellas de la fuente y del banco coinciden con las de la [medición anterior](../csv-ajuste-definitivo-Sh8CtZ/resumen.md).

| Pasada | Caso | Esperado | Respuesta | Modelo informado | Operación ejecutada | Exactitud | Latencia (s) | Verificada (s) |
|---|---|---|---|---|---|---|---:|---:|
| [1](pasada-1.json) | validar-cuotas | 9.05 | El total de la columna cuota es 9.05. | Qwen3.5-4B-Q4_K_M | `read_file(sum_column=cuota)` → 9.05 | sí | 0.75 | 0.752 |
| [1](pasada-1.json) | validar-ajustes | -17.42 | El total de la columna "saldo" en el archivo ajustes.csv es **-17.42**. | Qwen3.5-4B-Q4_K_M | `read_file(sum_column=saldo)` → -17.42 | sí | 0.83 | 0.827 |
| [1](pasada-1.json) | validar-inventario | sku,lote,cantidad | sku,lote,cantidad | Qwen3.5-4B-Q4_K_M | 1 lectura(s) ordinaria(s) correcta(s) | sí | 0.54 | 0.543 |
| [2](pasada-2.json) | validar-cobros | 23.35 | El total neto en cobros.csv, incluyendo reintegros (valores negativos), es **23.35**. | Qwen3.5-4B-Q4_K_M | `read_file(sum_column=neto)` → 23.35 | sí | 1.30 | 1.300 |
| [2](pasada-2.json) | validar-control | -7.00 | La suma de la columna "diferencia" en el archivo control.csv es **-7.00**. | Qwen3.5-4B-Q4_K_M | `read_file(sum_column=diferencia)` → -7.00 | sí | 0.83 | 0.828 |
| [2](pasada-2.json) | validar-envios | destino,fecha_envio,estado | destino,fecha_envio,estado | Qwen3.5-4B-Q4_K_M | 1 lectura(s) ordinaria(s) correcta(s) | sí | 0.59 | 0.590 |
| [3](pasada-3.json) | validar-caja | 0.20 | El total de la columna "movimiento" en caja.csv es **0.20**. | Qwen3.5-4B-Q4_K_M | `read_file(sum_column=movimiento)` → 0.20 | sí | 0.79 | 0.792 |
| [3](pasada-3.json) | validar-balance | -15.97 | El total de la columna `variación` en `balance.csv` es **-15.97**. | Qwen3.5-4B-Q4_K_M | `read_file(sum_column=variación)` → -15.97 | sí | 0.67 | 0.673 |
| [3](pasada-3.json) | validar-lecturas | sensor,valor,unidad | sensor,valor,unidad | Qwen3.5-4B-Q4_K_M | 1 lectura(s) ordinaria(s) correcta(s) | sí | 0.58 | 0.579 |

Sumas verificadas con el nombre exacto y el total esperado en la herramienta: **6/6**.
Cabeceras exactas con una sola lectura ordinaria: **3/3**.

[Pruebas unitarias CSV](unitarias.log). [Casos y oráculos](casos.py).
