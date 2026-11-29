# NoDiss · Programación difícil y calidad del oráculo

## Pasada de referencia

Inferencia real sobre la fuente actual del repositorio con el router local y los oráculos anteriores. Contexto 32 768, temperatura 0.6, top_p 0.8, top_k 20 y razonamiento desactivado. [Datos completos](actual.json).

| Caso | Oráculo | Modelo servido | Verificación (s) | Tokens de salida | Tokens/s | Llamadas inválidas |
|---|---|---|---:|---:|---:|---:|
| varios-archivos | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 102.187 | 1887 | 42.6 | 0 |
| algoritmo-cambio | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 36.771 | 1384 | 42.8 | 0 |
| regresion-importes | pasa | Qwen3.5-4B-Q4_K_M → Qwen3.6-35B-A3B-UD-IQ4_XS | 67.155 | 1002 | 54.3 | 0 |
| migrar-agenda | la prueba oculta falló: AssertionError | Qwen3.6-35B-A3B-UD-IQ4_XS | 58.197 | 1823 | 42.9 | 0 |
| reintentar-abono | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 44.641 | 1656 | 43.2 | 0 |
| limite-bloques | pasa | Qwen3.5-4B-Q4_K_M → Qwen3.6-35B-A3B-UD-IQ4_XS | 60.644 | 966 | 55.1 | 0 |

El oráculo anterior contó 5/6. Al reaplicar el parche de `regresion-importes` con la comprobación corregida, pasa a 4/6. El cambio generado convirtió a euros con `float` en `origen.py`, rompiendo el contrato de céntimos enteros. El oráculo ahora comprueba ese contrato y la exactitud con valores grandes. Rechazó el parche observado y aceptó un control que convierte a `Decimal` solo en los consumidores. [Reproducción](comprobar-oraculo.py) · [Registro](oraculo.log).

En `migrar-agenda` el agente devolvió la lista antigua tal cual. Su propia prueba esperaba esa lista, mientras que el oráculo exige registros con nombre. La prueba de `reintentar-abono` sí pasó, incluidas llamadas en procesos nuevos y un reintento tras un abono con otra clave.

## Planificación con el banco reforzado

Las dos ejecuciones tienen la misma fuente, oráculos, modelos y muestreo. Los comandos se ejecutan en bubblewrap y las rutas de lectura y edición se acotan al proyecto de prueba. El orden fue primero automático y luego explícito, con una observación por tarea y modo.

La petición de `migrar-agenda` se reconoce como programación y tiene 34 palabras, una menos que el umbral automático. La de `regresion-importes` no activa la planificación en ninguno de los dos modos, porque se clasifica como programación solo después de una llamada. Sus diferencias entre pasadas miden variación de la ejecución.

### `auto`

[Datos completos](plan-auto.json).

| Caso | Oráculo | Modelo servido | Verificación (s) | Tokens de salida | Tokens/s | Llamadas inválidas |
|---|---|---|---:|---:|---:|---:|
| regresion-importes | la prueba oculta falló: AssertionError: el origen debe seguir entregando céntimos enteros | Qwen3.5-4B-Q4_K_M → Qwen3.6-35B-A3B-UD-IQ4_XS | 60.447 | 968 | 52.6 | 0 |
| migrar-agenda | la prueba oculta falló: AssertionError | Qwen3.6-35B-A3B-UD-IQ4_XS | 42.608 | 1448 | 42.9 | 0 |

### `always`

[Datos completos](plan-always.json).

| Caso | Oráculo | Modelo servido | Verificación (s) | Tokens de salida | Tokens/s | Llamadas inválidas |
|---|---|---|---:|---:|---:|---:|
| regresion-importes | la prueba oculta falló: AssertionError: el origen debe seguir entregando céntimos enteros | Qwen3.5-4B-Q4_K_M → Qwen3.6-35B-A3B-UD-IQ4_XS | 69.508 | 1334 | 54.7 | 0 |
| migrar-agenda | la prueba oculta falló: TypeError: list indices must be integers or slices, not str | Qwen3.6-35B-A3B-UD-IQ4_XS | 54.426 | 1970 | 42.9 | 0 |

## Instrucción experimental sobre contratos

Probada sobre una copia temporal. Pide conservar contratos existentes y comprobar la salida esperada de cada formato con aserciones. [Parche](contratos.patch) · [Datos completos](contratos.json).

| Caso | Oráculo | Modelo servido | Verificación (s) | Tokens de salida | Tokens/s | Llamadas inválidas |
|---|---|---|---:|---:|---:|---:|
| regresion-importes | la prueba oculta falló: AssertionError: el origen debe seguir entregando céntimos enteros | Qwen3.5-4B-Q4_K_M → Qwen3.6-35B-A3B-UD-IQ4_XS | 73.823 | 1324 | 51.0 | 0 |
| migrar-agenda | la prueba oculta falló: TypeError: list indices must be integers or slices, not str | Qwen3.6-35B-A3B-UD-IQ4_XS | 54.608 | 1929 | 43.1 | 0 |
| reintentar-abono | pasa | Qwen3.6-35B-A3B-UD-IQ4_XS | 37.552 | 1381 | 43.0 | 0 |
| limite-bloques | pasa | Qwen3.5-4B-Q4_K_M → Qwen3.6-35B-A3B-UD-IQ4_XS | 56.470 | 691 | 52.9 | 0 |

El candidato repitió los dos fallos objetivo. Los dos casos de reserva pasaron. En los tres controles CSV, las sumas correctas se ejecutaron con `sum_column=importe` y la cabecera requirió una lectura. El candidato queda como experimento. [Datos CSV](contratos-csv.json).

## 35B desde la primera llamada

Mismo oráculo de importes y mismo muestreo, fijando el especialista como único modelo. [Datos completos](importe-35b-fijo.json).

| Caso | Oráculo | Modelo servido | Verificación (s) | Tokens de salida | Tokens/s | Llamadas inválidas |
|---|---|---|---:|---:|---:|---:|
| regresion-importes | la prueba oculta falló: AssertionError: el origen debe seguir entregando céntimos enteros | Qwen3.6-35B-A3B-UD-IQ4_XS | 60.800 | 789 | 42.1 | 0 |

## Verificación

La suite del repositorio pasó 188 pruebas. Se conserva la configuración de KDE y del router.
