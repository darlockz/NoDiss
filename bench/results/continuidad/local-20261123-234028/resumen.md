# NoDiss · Verificación local de continuidad

Base conservada en `salidas/continuidad/base`. La variante intermedia añade únicamente la instrucción CSV a esa fuente. Se usó el mismo banco actualizado en las tres variantes. El orden se invirtió en la segunda pasada. Los tiempos incluyen la comprobación externa.

## CSV

| Pasada | Variante | Caso | Modelo informado | Respuesta | Cálculo ejecutado | Cálculo exacto y ligado al CSV | Comprobación (s) |
|---|---|---|---|---|---|---|---:|
| 1 | base | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna "importe" de ventas.csv, incluidas las devoluciones (con valores negativos), es **30.10**. | `run_code` → 30.10 | sí | 2.311 |
| 1 | base | csv-importe-primero | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna "importe" en ventas.csv, incluidas las devoluciones, es **-39.50**. | `run_code` → -39.50 | sí | 1.486 |
| 1 | base | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | ✗ Los nombres de las columnas en orden son:  1. unidades 2. importe | — | — | 0.661 |
| 1 | instruccion | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna **importe** en el archivo `ventas.csv`, incluyendo devoluciones (valores negativos), es:  **30.10** | `run_code` → 30.10 | sí | 1.745 |
| 1 | instruccion | csv-importe-primero | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna "importe" en ventas.csv, incluyendo devoluciones, es **-39.50**. | `run_code` → -39.50000000000001 | no | 3.918 |
| 1 | instruccion | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | ✗ Los nombres de las columnas en orden son: 1. unidades 2. importe | — | — | 0.689 |
| 1 | candidato | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna "importe" es **30.10** (incluyendo las devoluciones). | `run_code` → Total de importe: 30.10 | sí | 5.401 |
| 1 | candidato | csv-importe-primero | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna "importe" en ventas.csv es **-39.50**. | `run_code` → -39.50000000000001 | no | 4.820 |
| 1 | candidato | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | ✗ Las columnas de ventas.csv en orden son:  1. unidades 2. importe | — | — | 0.666 |
| 2 | candidato | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna "importe" de ventas.csv, incluidas las devoluciones, es **30.1**. | `run_code` → 30.1 | sí | 3.261 |
| 2 | candidato | csv-importe-primero | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna **importe** en ventas.csv (incluidas las devoluciones) es: **-39.50**. | `run_command` → -39.50 | sí | 2.495 |
| 2 | candidato | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | ✗ Los nombres de las columnas en orden son: - unidades - importe | — | — | 0.678 |
| 2 | instruccion | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna "importe" (incluidas las devoluciones) es **30.10**. | `run_code` → 30.10 | sí | 2.564 |
| 2 | instruccion | csv-importe-primero | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna **importe** (incluidas las devoluciones negativas) es: **-39.50**. | `run_code` → -39.50 | sí | 2.558 |
| 2 | instruccion | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | ✗ Las columnas de ventas.csv en orden son: 1. unidades 2. importe | — | — | 0.686 |
| 2 | base | csv-importe-ultimo | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna "importe" de ventas.csv, incluidas las devoluciones, es **30.1**. | `run_code` → 30.1 | sí | 3.422 |
| 2 | base | csv-importe-primero | Qwen3.5-4B-Q4_K_M | ✓ El total de la columna "importe" en ventas.csv, incluidas las devoluciones, es **-39.50**. | `run_code` → -39.50 | sí | 1.512 |
| 2 | base | csv-solo-cabecera | Qwen3.5-4B-Q4_K_M | ✗ Los nombres de las columnas en orden son:  1. unidades 2. importe | — | — | 0.683 |

| Variante | Totales correctos | Cálculos exactos y vinculados | Mediana de los totales (s) | Cabeceras exactas |
|---|---:|---:|---:|---:|
| base | 4/4 | 4/4 | 1.911 | 0/2 |
| instruccion | 4/4 | 3/4 | 2.561 | 0/2 |
| candidato | 4/4 | 3/4 | 4.040 | 0/2 |

El candidato no invocó `sum_column` en las pasadas CSV. Las dos salidas de shell `-39.50000000000001` cuentan como cálculos ejecutados, pero no cumplen el criterio de exactitud del banco. Las seis cabeceras conservaron el orden y añadieron palabras o numeración.

## Banco de 25 tareas

| Medición | Variante | Aciertos | Mediana verificada (s) | Modelos informados | Errores del evaluador |
|---|---|---:|---:|---|---:|
| [banco-base](banco-base.md) | es | 22/25 | 7.068 | Qwen3.5-4B-Q4_K_M, Qwen3.6-35B-A3B-UD-IQ4_XS | 0 |
| [banco-candidato](banco-candidato.md) | es | 22/25 | 3.873 | Qwen3.5-4B-Q4_K_M, Qwen3.6-35B-A3B-UD-IQ4_XS | 0 |

- banco-base: 586.7 s de duración total. Fallos: csv-importe-primero, csv-solo-cabecera, regresion-importes. Invocaciones de `sum_column`: 0.
- banco-candidato: 650.1 s de duración total. Fallos: csv-solo-cabecera, migrar-agenda, reintentar-abono. Invocaciones de `sum_column`: 1.

En el caso histórico `sumar-csv`, el candidato devolvió 1626 en 0.788 s con `read_file(sum_column='importe')` sobre 12 filas y Qwen3.5-4B. La base también acertó en 55.415 s, con cálculo por comandos y un cambio al modelo de 35B.

## Comparaciones de idioma

| Medición | Variante | Aciertos | Mediana verificada (s) | Modelos informados | Errores del evaluador |
|---|---|---:|---:|---|---:|
| [idiomas](idiomas.md) | en | 77/100 | 2.529 | Qwen3.5-4B-Q4_K_M | 0 |
| [idiomas](idiomas.md) | es | 80/100 | 2.395 | Qwen3.5-4B-Q4_K_M | 0 |
| [idiomas-desglose](idiomas-desglose.md) | en | 6/10 | 12.411 | Qwen3.5-4B-Q4_K_M | 0 |
| [idiomas-desglose](idiomas-desglose.md) | en-prompt | 6/10 | 14.507 | Qwen3.5-4B-Q4_K_M | 0 |
| [idiomas-desglose](idiomas-desglose.md) | en-tools | 7/10 | 10.642 | Qwen3.5-4B-Q4_K_M | 0 |
| [idiomas-desglose](idiomas-desglose.md) | es | 7/10 | 9.606 | Qwen3.5-4B-Q4_K_M | 0 |
| [idiomas-web](idiomas-web.md) | en | 4/4 | 4.501 | Qwen3.5-4B-Q4_K_M | 0 |
| [idiomas-web](idiomas-web.md) | es | 4/4 | 3.813 | Qwen3.5-4B-Q4_K_M | 0 |

Aciertos ES/EN por repetición: 20/20, 19/19, 21/20, 20/18.

Control volumen-en: es 4/4, en 4/4.

El desglose usó 2 repeticiones por variante en las tareas con diferencia de aciertos y el control `volumen-en`.

## Especialistas

Las seis tareas difíciles del candidato obtuvieron 4/6 con el router instalado. Qwen3.6-35B intervino en las seis y compartió dos con Qwen3.5-4B. Esta medición incluye los cambios de modelo.

- **Qwen3.5-4B-Q4_K_M**
  - [control](especialistas/Qwen3.5-4B-Q4_K_M/control.json): 1/1, mediana verificada 6.337 s. Modelo informado Qwen3.5-4B-Q4_K_M.
  - [dificiles](especialistas/Qwen3.5-4B-Q4_K_M/dificiles.json): 3/6, mediana verificada 14.131 s. Modelo informado Qwen3.5-4B-Q4_K_M.
  - [web](especialistas/Qwen3.5-4B-Q4_K_M/web.json): 1/5, mediana verificada 12.680 s. Modelo informado Qwen3.5-4B-Q4_K_M.
  - Máximos muestreados del servidor: RSS 2056 MiB, VRAM 3040 MiB.
- **Qwen3.5-9B-Q4_K_M**
  - [control](especialistas/Qwen3.5-9B-Q4_K_M/control.json): 1/1, mediana verificada 75.823 s. Modelo informado Qwen3.5-9B-Q4_K_M.
  - [dificiles](especialistas/Qwen3.5-9B-Q4_K_M/dificiles.json): 3/6, mediana verificada 216.326 s. Modelo informado Qwen3.5-9B-Q4_K_M.
  - [web](especialistas/Qwen3.5-9B-Q4_K_M/web.json): 3/5, mediana verificada 42.239 s. Modelo informado Qwen3.5-9B-Q4_K_M.
  - Máximos muestreados del servidor: RSS 4509 MiB, VRAM 3214 MiB.
- **Qwen3.6-35B-A3B-UD-IQ4_XS**
  - Sin prueba aislada: RAM disponible 8984 MiB + VRAM libre 4189 MiB; pesos 16909 MiB y memoria de ejecución adicional.

Qwen3.8 Coder IQ1_M quedó sin prueba local. [Presupuesto de memoria y fuentes](qwen38.md).
