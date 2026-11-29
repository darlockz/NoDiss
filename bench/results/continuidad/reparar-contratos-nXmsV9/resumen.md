# NoDiss · Reparación de regresiones y compatibilidad

El agente deriva las comprobaciones de la petición y recibe instrucciones de ejecutarlas antes y después de editar. Las reparaciones que describen una regresión entre componentes pueden seleccionar el especialista desde la primera llamada, incluso sin extensión de archivo.

La medición inicial tiene dos rondas. La revisión final acota el aviso a peticiones de modificación. Ambos casos reciben la misma instrucción en las dos versiones. Los controles se ejecutaron con la revisión final. Se conservan los mismos criterios independientes de la [medición de referencia](../programacion-actual/resumen.md).

| Medición | Ronda | Caso | Oráculo | Modelo informado | Latencia verificada (s) | Tokens | Llamadas inválidas |
|---|---:|---|---|---|---:|---:|---:|
| [objetivo](objetivo.json) | 1 | regresion-importes | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 43.464 | 1409 | 0 |
| [objetivo](objetivo.json) | 1 | migrar-agenda | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 69.938 | 2231 | 0 |
| [objetivo](objetivo.json) | 2 | regresion-importes | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 54.564 | 1879 | 0 |
| [objetivo](objetivo.json) | 2 | migrar-agenda | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 111.779 | 3758 | 0 |
| [reserva](reserva.json) | 1 | reintentar-abono | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 58.195 | 2174 | 0 |
| [reserva](reserva.json) | 1 | limite-bloques | pasa | Qwen3.5-4B-Q4_K_M → Qwen3.6-35B-A3B-UD-IQ4_XS | 76.248 | 1104 | 0 |
| [csv](csv.json) | 1 | csv-importe-ultimo | pasa · sum_column → 30.10 | Qwen3.5-4B-Q4_K_M | 11.134 | 342 | 0 |
| [csv](csv.json) | 1 | csv-importe-primero | pasa · sum_column → -39.50 | Qwen3.5-4B-Q4_K_M | 2.907 | 269 | 0 |
| [csv](csv.json) | 1 | csv-solo-cabecera | pasa · `unidades,importe` | Qwen3.5-4B-Q4_K_M | 0.415 | 31 | 0 |
| [final](final.json) | 1 | regresion-importes | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 93.533 | 1466 | 0 |
| [final](final.json) | 1 | migrar-agenda | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 93.621 | 2679 | 0 |

Suite completa. [Registro](unitarias.log).
