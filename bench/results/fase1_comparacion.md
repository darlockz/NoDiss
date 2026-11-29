# Fase 1 · Comparación de contexto

Tres casos CSV × tres repeticiones por modo, cuatro turnos por sesión. La primera respuesta se evalúa con el verificador original. Luego se comprueba un diagnóstico con un fallo transitorio simulado, se retoma la petición inicial y se repite la última respuesta. El mock decide a partir de los mensajes recibidos y los resultados de herramienta, con reglas deterministas. Se miden las peticiones efectivas al mock y sus respuestas con el contador de context_breakdown.py (caracteres/4, incluidos esquemas; sin usage, serialización del protocolo ni razonamiento oculto). El registro compacto cuenta como historial, salvo la petición activa incrustada. Otros incluye la petición activa y la generación. El coste de reintentos es transversal al total. La tasa de éxito corresponde a estas sesiones simuladas y el tiempo mide el bucle local.

| Componente | Antes | Después | Delta % |
| --- | ---: | ---: | ---: |
| Prompt de sistema y esquemas | 212850.00 | 212850.00 | +0.00 % |
| Lecturas de archivos | 2457.00 | 546.00 | -77.78 % |
| Salidas de consola | 16506.00 | 2022.75 | -87.75 % |
| Historial del chat | 10812.00 | 11725.50 | +8.45 % |
| Otros | 5269.50 | 5269.50 | +0.00 % |
| Reintentos (incluidos en el total) | 29055.75 | 29267.25 | +0.73 % |
| Total | 247894.50 | 232413.75 | -6.24 % |
| Mediana por sesión | 27396.00 | 25797.25 | -5.84 % |
| Entrada | 246561.00 | 231080.25 | -6.28 % |
| Generación | 1333.50 | 1333.50 | +0.00 % |
| Peticiones al modelo | 72.00 | 72.00 | +0.00 % |
| Peticiones con reintento | 9.00 | 9.00 | +0.00 % |
| Tasa de éxito | 100.00% | 100.00% | +0.00 % |
| Tiempo mediano | 0.0062 s | 0.0055 s | -11.04 % |

**No cumple el criterio de PLAN.md.** Reducción de la mediana del 5.84 %. Éxito de 9/9 antes y 9/9 después.

| Caso | Mediana antes | Mediana después | Éxitos antes | Éxitos después |
| --- | ---: | ---: | ---: | ---: |
| csv-importe-ultimo | 27391.25 | 25795.00 | 3/3 | 3/3 |
| csv-importe-primero | 27396.00 | 25797.25 | 3/3 | 3/3 |
| csv-solo-cabecera | 27844.25 | 25879.00 | 3/3 | 3/3 |
