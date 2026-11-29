# Fase 1-A · Línea base

Muestra de 5 tareas o sesiones. Mediana de 3178.25 tokens.

Se reconstruye el prefijo completo antes de cada respuesta guardada y se suma su generación. Se estiman 4 caracteres por token cuando falta usage. Si hay usage de entrada, se reparte proporcionalmente a los caracteres. En Otros se cuenta la petición actual, la generación y los bloques sin categoría específica. Los reintentos son peticiones y generaciones con una llamada de herramienta de igual nombre y argumentos tras un fallo registrado en el mismo turno. Su coste ya está incluido en las categorías principales.

La reconstrucción puede diferir del contexto enviado por recortes, mensajes omitidos o respuestas transformadas. Los esquemas se cuentan solo si la fuente los conserva. La estimación excluye el formato del modelo y la generación oculta. Una transcripción no permite identificar reintentos de API sin respuesta registrada.

## Reparto agregado

| Categoría | Tokens | % del total |
| --- | ---: | ---: |
| Prompt de sistema y esquemas | 48807.00 | 23.93 % |
| Lecturas de archivos | 29164.25 | 14.30 % |
| Salidas de consola | 50935.75 | 24.97 % |
| Historial del chat | 42443.75 | 20.81 % |
| Otros | 32621.25 | 15.99 % |
| Reintentos (incluidos en el total) | 5847.50 | 2.87 % |
| **Total** | **203972.00** | **100 %** |

## texto-3d-1795364412374535259

`salidas/texto-3d-01/datos-prueba/sessions/texto-3d-1795364412374535259.json` (registro 1). 2 respuestas guardadas y 0 llamadas de herramienta repetidas tras un fallo.

| Categoría | Tokens | % del total |
| --- | ---: | ---: |
| Prompt de sistema y esquemas | 2032.00 | 63.93 % |
| Lecturas de archivos | 0.00 | 0.00 % |
| Salidas de consola | 0.00 | 0.00 % |
| Historial del chat | 82.00 | 2.58 % |
| Otros | 1064.25 | 33.49 % |
| Reintentos (incluidos en el total) | 0.00 | 0.00 % |
| **Total** | **3178.25** | **100 %** |

## texto-3d-prueba

`salidas/texto-3d-01/datos-prueba/sessions/texto-3d-prueba.json` (registro 1). 2 respuestas guardadas y 0 llamadas de herramienta repetidas tras un fallo.

| Categoría | Tokens | % del total |
| --- | ---: | ---: |
| Prompt de sistema y esquemas | 2019.50 | 64.50 % |
| Lecturas de archivos | 0.00 | 0.00 % |
| Salidas de consola | 0.00 | 0.00 % |
| Historial del chat | 78.25 | 2.50 % |
| Otros | 1033.50 | 33.01 % |
| Reintentos (incluidos en el total) | 0.00 | 0.00 % |
| **Total** | **3131.25** | **100 %** |

## zorro-offline-1795366028787741152

`salidas/zorro-offline-02/datos-agente/sessions/zorro-offline-1795366028787741152.json` (registro 1). 26 respuestas guardadas y 1 llamadas de herramienta repetidas tras un fallo.

| Categoría | Tokens | % del total |
| --- | ---: | ---: |
| Prompt de sistema y esquemas | 26416.00 | 18.32 % |
| Lecturas de archivos | 28935.50 | 20.07 % |
| Salidas de consola | 41781.00 | 28.97 % |
| Historial del chat | 29258.25 | 20.29 % |
| Otros | 17809.00 | 12.35 % |
| Reintentos (incluidos en el total) | 3735.50 | 2.59 % |
| **Total** | **144199.75** | **100 %** |

## zorro-offline-1795366161723858392

`salidas/zorro-offline-02/datos-agente/sessions/zorro-offline-1795366161723858392.json` (registro 1). 16 respuestas guardadas y 1 llamadas de herramienta repetidas tras un fallo.

| Categoría | Tokens | % del total |
| --- | ---: | ---: |
| Prompt de sistema y esquemas | 16256.00 | 32.31 % |
| Lecturas de archivos | 228.75 | 0.45 % |
| Salidas de consola | 9154.75 | 18.20 % |
| Historial del chat | 12949.00 | 25.74 % |
| Otros | 11719.75 | 23.30 % |
| Reintentos (incluidos en el total) | 2112.00 | 4.20 % |
| **Total** | **50308.25** | **100 %** |

## barra-3d-1795391655415470215

`salidas/zorro-offline-02/datos-barra-prueba/sessions/barra-3d-1795391655415470215.json` (registro 1). 2 respuestas guardadas y 0 llamadas de herramienta repetidas tras un fallo.

| Categoría | Tokens | % del total |
| --- | ---: | ---: |
| Prompt de sistema y esquemas | 2083.50 | 66.05 % |
| Lecturas de archivos | 0.00 | 0.00 % |
| Salidas de consola | 0.00 | 0.00 % |
| Historial del chat | 76.25 | 2.42 % |
| Otros | 994.75 | 31.53 % |
| Reintentos (incluidos en el total) | 0.00 | 0.00 % |
| **Total** | **3154.50** | **100 %** |
