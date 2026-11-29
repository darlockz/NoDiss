# Registro de experimentos

[MEJORAS.md](MEJORAS.md) recoge la lista priorizada de mejoras.

| ID y fecha | Fase | Hipótesis | Tarea y verificador | Línea base | Variante | Resultados y evidencia | Conclusión |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1-A linea base · 2026-11-26 | 1 | Recortar la salida de consola y el prompt fijo | Cinco sesiones guardadas de trabajo 3D | 203.972 tokens estimados, mediana 3.178,25 | F1-B aporta una comparación aparte sobre CSV | [JSON](bench/results/fase1_baseline.json) · [Markdown](bench/results/fase1_baseline.md) | Línea base exploratoria |
| F1-B · 2026-11-26 | 1 | Reducir contexto con un registro de progreso | Tres casos CSV, cuatro turnos, tres pasadas por modo | 27 396 tokens estimados de mediana | 25 797,25 | [Comparación](#f1-b--historial-completo-frente-a-registro-compacto) | −5,84 %, por debajo del objetivo del 30 % |
| F2 · pasada 1 | 2 | Detectar incidencias de continuidad | 29 casos reproducidos con oráculos del banco | 17 aciertos y 12 bloqueos de entorno | Tres mitigaciones verificadas de forma focalizada | [Pasada](#fase-2---run1) · [Mitigaciones](FALLOS.md#incidencias-y-mitigaciones-aplicadas) | Validación de continuidad pendiente |
| F3-01 | 3 | Recortar consola conservando diagnósticos | Siete trazas largas y un control corto | 5737 caracteres de mediana larga | 2508 | [Informe](bench/results/f3_01_truncation.md) | Descartado por pérdida de diagnósticos |
| F3-02 | 3 | Agrupar causas y referenciar el log | Las mismas ocho trazas con recorte JSON | 5737 caracteres de mediana larga | 1222 | [Informe](bench/results/f3_02_diagnostics.md) | Descartado, JSON válido tras recorte en 1/8 |
| S-02 | 3 | Conservar referencias al compactar por campos | Las mismas ocho trazas con recuperación byte a byte | 5737 caracteres de mediana larga | 1048 | [Informe](bench/results/s02_console_summary.md) | Éxito offline, adopción pendiente |
| S-01 | 3 | Reducir el prompt fijo dejando los esquemas constantes | Casos CSV de F1-B con registro compacto apagado | 1215,75 tokens estimados de sistema por petición | 382,25 | [Medición](#fase-3--s-01--prompt-fijo-breve) | Éxito offline, sin evidencia a favor en inferencia |

## F1-A linea base

Fecha 2026-11-26. Desde la raíz de la copia, en Bash:

```bash
python3 bench/context_breakdown.py salidas/{texto-3d-01,zorro-offline-02}/datos*/sessions/*.json --json bench/results/fase1_baseline.json --markdown bench/results/fase1_baseline.md
```

| Categoría | Tokens | % del total |
| --- | ---: | ---: |
| Prompt de sistema y esquemas | 48807.00 | 23.93 % |
| Lecturas de archivos | 29164.25 | 14.30 % |
| Salidas de consola | 50935.75 | 24.97 % |
| Historial del chat | 42443.75 | 20.81 % |
| Otros | 32621.25 | 15.99 % |
| Reintentos (incluidos en el total) | 5847.50 | 2.87 % |
| **Total** | **203972.00** | **100 %** |

Las categorías dominantes fueron **salidas de consola (24,97 %)** y **prompt de sistema (23,93 %)**. Para probar la primera, reenviar el código de retorno y las últimas 20 líneas, conservando la salida íntegra para consultas puntuales. Para probar la segunda, mantener un núcleo fijo con las reglas comunes y adjuntar las instrucciones operativas específicas solo cuando la tarea las requiera. Comparar ambas variantes por separado y medir la mediana de tokens junto con el éxito verificado.

NoDiss guarda las sesiones de CLI en `$NODISS_DATA_DIR/sessions/` y la auditoría de herramientas en `$NODISS_DATA_DIR/audit.jsonl`. Si la variable no está definida, usa `${XDG_DATA_HOME:-$HOME/.local/share}/nodiss` como directorio de datos. La medición usó las sesiones conservadas en `salidas/` dentro de la copia.

La muestra incluye cinco sesiones guardadas de tareas 3D y 48 respuestas registradas. La unidad de medición es la sesión completa, que puede contener varios turnos. Se reconstruyó el historial íntegro antes de cada respuesta y se estimaron entrada y salida a cuatro caracteres por token. Las fuentes carecen de contadores, esquemas de herramientas, versión del modelo y verificación de éxito comparable. La transcripción no conserva los recortes efectivos, el razonamiento oculto ni los reintentos de API sin respuesta. Dos llamadas repitieron una herramienta con los mismos argumentos tras un fallo. Su coste ya está incluido en el total. La prueba del registro compacto y del objetivo del 30 % queda para la comparación posterior.

Pruebas del repositorio con `PYTHONPATH=src python3 -m unittest discover -s tests` y directorios temporales y de datos dentro de la copia. Se ejecutaron 192 pruebas con 16 fallos y 8 errores. La salida muestra bloqueos al abrir sockets locales y al crear la interfaz de red de `bwrap`.

**Reversión de F1-A.** Retirar los informes generados `bench/results/fase1_baseline.{json,md}` y la entrada correspondiente.

## Línea base de tests

Medición del 26 de noviembre de 2026 con la suite de `unittest` documentada en el README.

| Árbol probado | Total | Pasan | Fallos de aserción | Errores | Casos de entorno | Fallos reales detectados |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Copia de trabajo | 192 | 168 | 16 | 8 | 24 | 0 |
| Copia temporal del original | 192 | 168 | 16 | 8 | 24 | 0 |

Los 24 casos coinciden por identificador, resultado de `unittest` y diagnóstico. Cinco errores se producen al crear un socket TCP local con `_socket.socket.__init__`, que devuelve `PermissionError: [Errno 1] Operation not permitted`. Los otros 19 casos (16 fallos y 3 errores) ejecutan `bwrap`, que sale con código 1 y el mensaje `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted`. Una segunda ejecución en cada árbol registró la salida de error de `bwrap` por prueba, incluidos los casos donde el traceback solo mostraba una consecuencia del bloqueo.

[bench/known_env_failures.txt](bench/known_env_failures.txt) contiene un caso por línea. Las columnas tabuladas indican el identificador, el resultado, la causa, el mensaje literal y la ubicación de la evidencia en los registros de la copia y del original, respectivamente. Los registros temporales se guardaron en `/tmp/baseline_tests.txt` y `/tmp/baseline_tests_orig.txt`. Las trazas temporales de `bwrap` se guardaron en `/tmp/baseline_trace.txt` y `/tmp/baseline_trace_orig.txt`. Esos temporales ya no están disponibles. El TSV conserva los identificadores, tipos y diagnósticos registrados.

Para reproducir la suite desde la raíz de la copia de trabajo, ejecuta en Bash:

```bash
set -o pipefail
baseline_scratch=$(mktemp -d "$PWD/.test-baseline.XXXXXX")
mkdir "$baseline_scratch/home" "$baseline_scratch/tmp"
HOME="$baseline_scratch/home" TMPDIR="$baseline_scratch/tmp" \
  PYTHONUSERBASE=/home/nodiss/.local PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 \
  python3 -m unittest discover -s tests -v 2>&1 | tee /tmp/baseline_tests.txt
```

Para la comparación se usó `cp -r` para copiar `src`, `tests`, `bench`, `scripts`, `docs`, `desktop`, `iso`, `system`, `train`, `README.md` y `.gitignore` del original a `/tmp/faro-os-orig-check`. Se excluyeron los modelos, las salidas archivadas, el entorno virtual, los archivos de trabajo 3D y el historial de Git por alcance y espacio. Se repitió el mismo comando desde ese directorio, con los directorios temporales de inicio y datos vaciados entre ejecuciones y un archivo de salida distinto. Se borró la copia temporal al terminar.

## Fase 1 - donde se construye el contexto

1. `src/nodiss/agent.py` construye el prompt fijo con `build_system_prompt` y lo coloca al principio de `Agent.messages`.
2. `Agent.run` añade la petición con fecha, directorio, idioma, memoria, notas de proyecto y, cuando corresponde, instrucciones de planificación.
3. `_add` incorpora mensajes al historial de trabajo y a la transcripción. Las llamadas del asistente se enlazan con sus resultados mediante `tool_call_id`.
4. `Agent.execute` valida y ejecuta las herramientas. `src/nodiss/tools.py` limita la salida de consola antes de devolverla al bucle.
5. Cada iteración añade resultados y avisos de verificación. Por defecto, `_trim` recorta el historial según el presupuesto antes de llamar al modelo.
6. Si el servidor rechaza el tamaño del contexto, `run` reduce el presupuesto y reintenta. Si se agotan los pasos, pide un resumen sin esquemas de herramientas.
7. `LLMClient.chat`, en `src/nodiss/llm.py`, serializa los mensajes y los esquemas que recibe de `Agent.run` para enviarlos al modelo.

## Fase 1 - paso A: registro compacto optativo

**Hipótesis.** Un registro breve de objetivo, acciones, fallos y estado, junto a los mensajes más recientes, reducirá el contexto enviado en sesiones largas y conservará la información necesaria para continuar. La continuidad con modelos reales queda pendiente de la comparación posterior.

**Implementación.** Con la opción activa, todas las llamadas al modelo usan el mensaje de sistema, el registro y hasta dos mensajes recientes. Cuando la ventana separa una salida de su llamada, la salida viaja como datos etiquetados y no como un mensaje de herramienta sin enlace. Tras un error de tamaño, el reintento usa un registro más corto y un solo mensaje reciente. El registro vive en memoria durante la sesión y se vacía con `Agent.reset`. En el prompt muestra hasta ocho pasos y ocho fallos recientes. Un intento con la misma herramienta, argumentos y causa ocupa una sola entrada. La transcripción sigue disponible con el formato habitual.

El recorte de consola conserva cabeza y cola y aplica un presupuesto conjunto a los campos de consola por resultado. `run_command` y `run_code` guardan los flujos capturados antes del recorte habitual. Las salidas largas de los comandos del ayudante y de las consultas de servicio se archivan antes de su recorte. Cada archivo JSON queda en el subdirectorio `console/<sesión>/` del directorio de datos de NoDiss. El resultado y el registro incluyen su ruta.

**Activación.** Arrancar NoDiss con `NODISS_COMPACT_CONTEXT=1`. En la sección `[agent]` de la configuración se pueden ajustar `compact_recent_messages` (2 por defecto, mínimo 1) y `compact_console_chars` (600 por defecto, mínimo 32). La opción se lee al crear el agente.

**Reversión.** Quitar la variable o fijarla a `0` y crear un agente nuevo. Para retirar el código de esta copia, usar `git restore -p -- src/nodiss/agent.py src/nodiss/tools.py` y revertir únicamente los cambios del paso A. Ambos archivos ya tenían cambios locales. Borrar `src/nodiss/progress_log.py` y `tests/test_progress_log.py` y retirar las dos secciones añadidas a este registro. Los JSON ya archivados se pueden borrar del subdirectorio de la sesión.

**Pruebas.** Pasaron 57 de 57 pruebas seleccionadas, 7 nuevas de `tests/test_progress_log.py` y 50 existentes de `tests/test_agent.py`. El modelo simulado verificó el recorte frente al historial de 16 turnos, la equivalencia con la opción apagada, la deduplicación, el cierre, el reintento y la conservación de la salida completa. Se usaron directorios temporales dentro de la copia y ejecutores simulados para `run_code` y las comprobaciones de servicios. La selección evitó red y `bwrap`. Al contrastar los resultados con `bench/known_env_failures.txt` hubo cero fallos o errores nuevos en las pruebas ejecutadas. La medición comparativa completa queda para el siguiente paso.

## F1-B · Historial completo frente a registro compacto

Fecha 2026-11-26. La hipótesis era reducir al menos un 30 % la mediana de tokens totales por sesión sin bajar el éxito verificado. Se usaron los tres casos CSV de `bench/tasks_continuidad.py`, cada uno con cuatro turnos y tres repeticiones por modo. El primer turno usa el verificador original. Los siguientes comprueban un diagnóstico con fallo transitorio y reintento, la reanudación de la petición inicial y la recuperación de la respuesta anterior.

Desde la raíz de la copia, el siguiente comando ejecuta ambos modos y regenera el [JSON](bench/results/fase1_comparacion.json) y el [informe Markdown](bench/results/fase1_comparacion.md).

```bash
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 bench/fase1_comparacion.py
```

El mock determinista recibe las peticiones efectivas del agente en el mismo proceso. El diagnóstico simula el ejecutor de consola y las lecturas CSV usan la herramienta y los archivos del banco. La medición bloquea la creación de sockets y estima los tokens a cuatro caracteres por token con `bench/context_breakdown.py`. El coste de los reintentos está incluido en el total.

| Métrica | Apagado | Encendido | Cambio |
| --- | ---: | ---: | ---: |
| Mediana de tokens estimados por sesión | 27396,00 | 25797,25 | −5,84 % |
| Tokens estimados acumulados | 247894,50 | 232413,75 | −6,24 % |
| Éxito verificado | 9/9 (100 %) | 9/9 (100 %) | 0 puntos porcentuales |
| Peticiones al modelo | 72 | 72 | 0 |
| Peticiones con reintento | 9 | 9 | 0 |

El reparto usa el total de entrada y generación de cada modo. Los reintentos ya están incluidos en ese total.

| Componente | F1-B · antes | F1-B · después | Cambio F1-B |
| --- | ---: | ---: | ---: |
| Prompt de sistema y esquemas | 212 850 (85,86 %) | 212 850 (91,58 %) | 0,00 % |
| Lecturas de archivos | 2 457 (0,99 %) | 546 (0,23 %) | −77,78 % |
| Salidas de consola | 16 506 (6,66 %) | 2 022,75 (0,87 %) | −87,75 % |
| Historial del chat, incluido el registro compacto cuando corresponde | 10 812 (4,36 %) | 11 725,50 (5,05 %) | +8,45 % |
| Otros, incluida petición actual y generación | 5 269,50 (2,13 %) | 5 269,50 (2,27 %) | 0,00 % |
| Reintentos, incluidos en el total | 29 055,75 (11,72 %) | 29 267,25 (12,59 %) | +0,73 % |
| **Total** | **247 894,50** | **232 413,75** | **−6,24 %** |

**Veredicto.** No cumple el criterio de [PLAN.md](PLAN.md). La reducción de consola fue del 87,75 % y la de lecturas del 77,78 %. El historial, incluido el registro compacto, aumentó un 8,45 %. El prompt de sistema y los esquemas sumaron 212850 tokens estimados en cada modo, el 85,86 % del total de referencia. La tasa de éxito se mantuvo en el banco simulado. Queda pendiente medir sesiones de mayor duración y validar la continuidad con un modelo real.

**Suite.** Se repitió el comando de la línea base de tests con `NODISS_COMPACT_CONTEXT=0` y los sockets restringidos. De 199 pruebas, 175 pasaron. Los 16 fallos y 8 errores coinciden por identificador y tipo con [la lista de fallos conocidos](bench/known_env_failures.txt). La traza de `bwrap` confirmó el bloqueo de NETLINK_ROUTE en loopback y las cinco trazas de TCP confirmaron el bloqueo de sockets locales. Hubo cero fallos nuevos.

**Reversión.** Quitar `NODISS_COMPACT_CONTEXT` o fijarla a `0` y crear un agente nuevo. Para retirar esta medición, eliminar `bench/fase1_comparacion.py`, los dos informes `bench/results/fase1_comparacion.*` y esta entrada. La medición solo añadió el ejecutor y los informes y actualizó este registro.

## Fase 2 - run1

Fecha 2026-11-26. Se ejecutó una pasada offline de las 25 tareas seleccionadas por `--level continuidad` (18 de `PREVIOUS` y siete de `CASES`) y las cuatro de `tasks_proyecto.py`. El banco normal requiere llama-server. No se encontró un proceso activo y no se inició ninguno. El ejecutor reproduce por tarea la primera secuencia archivada en español de `continuidad/precision-decimal-WDLEur/banco-repo.json` o `proyecto5-35b.json`. La reproducción usa una llamada por respuesta, separa los dos turnos de `dos-turnos`, rebasa rutas a la carpeta temporal, usa el agente y los oráculos del banco y mantiene el contexto compacto apagado. El acceso web usa los cuerpos HTML de `websim` en memoria. Se bloquearon los sockets y los comandos se limitaron a la carpeta de cada tarea con el aislamiento del banco. Tras fallar la sonda de `bwrap`, se devolvió su error a cada comando que lo necesitaba. Límite de 45 s por tarea.

Comando exacto desde la raíz de la copia:

```bash
PYTHONPATH=bench:src PYTHONDONTWRITEBYTECODE=1 python3 bench/results/fase2_run1/reproducir.py > bench/results/fase2_run1/ejecucion.log 2>&1
```

| Métrica de la batería | Valor |
| --- | ---: |
| Tareas | 29 |
| Aciertos | 17 |
| Fallos de verificación por entorno | 12 |
| Fallos de tarea fuera del entorno | 0 |
| Iteraciones (peticiones al modelo simulado) | 195 |
| Reintentos del modelo | 0 |
| Caracteres de entrada y salida serializadas | 3 884 108 + 92 994 |
| Firmas exactas solicitadas tres veces o más | 1 |
| Repeticiones exactas de un intento fallido | 2, ambas después del bloqueo de `bwrap` |
| Resultados de herramienta con error o denegación | 67, incluido el reinicio denegado previsto |

La pérdida de contexto queda sin evaluar en las decisiones reproducidas. Los seis controles de continuidad del mock de Fase 1 cubrieron tres casos, con y sin registro compacto, en cuatro turnos. Pasaron 6/6, con 48 peticiones, seis reintentos transitorios previstos y 160 102,75 tokens estimados con la métrica de Fase 1. El control sintético de bucle detuvo el tercer y cuarto intento idéntico. La pasada única y la reproducción no miden la tasa de éxito ni el consumo de inferencia de un modelo real, ni sustituyen la comparación de varias pasadas de [PLAN.md](PLAN.md).

Los resultados y las evidencias están en [bench/results/fase2_run1/](bench/results/fase2_run1/), con [métricas por tarea](bench/results/fase2_run1/metricas.tsv), [transcripciones](bench/results/fase2_run1/resultados.json), [registro de ejecución](bench/results/fase2_run1/ejecucion.log) y diagnósticos en [FALLOS.md](FALLOS.md).

**Reversión.** Borrar `bench/results/fase2_run1/` y esta entrada. Para retirar también el informe de incidencias, borrar `FALLOS.md`, creado en este paso.

## Fase 2 - F2-01

**Hipótesis.** Si la lectura con `sum_column` distingue una ruta ausente de un directorio u otro tipo de archivo, el agente puede corregir el nombre o elegir un CSV regular tras el primer error.

**Cambio.** [`_sum_csv` en `src/nodiss/tools.py`](src/nodiss/tools.py#L579), invocada por `read_file`, inspecciona el tipo antes de abrir la ruta. [Dos pruebas unitarias](tests/test_csv_totals.py) verifican el mensaje de cada caso con un directorio temporal local.

**Verificación.** Desde la raíz de la copia, con `HOME` y `TMPDIR` apuntando a carpetas temporales dentro de ella y `PYTHONUSERBASE=/home/nodiss/.local` para reutilizar las dependencias:

```bash
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_csv_totals.py -v
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

| Caso | Antes | Después |
| --- | --- | --- |
| Ruta inexistente | `se necesita un archivo CSV regular` | `no existe la ruta '<ruta>'; comprueba el nombre y la carpeta` |
| Directorio | `se necesita un archivo CSV regular` | `'<ruta>' es un directorio; usa ls para listar su contenido` |

Las pruebas de lectura CSV pasaron de 3/3 a 5/5. La referencia registrada en Fase 1 tenía 199 pruebas, con 175 aprobadas. La suite posterior al cambio ejecutó 201 pruebas, con 177 aprobadas, 16 fallos y 8 errores. Los 24 casos coinciden por identificador y tipo con [`bench/known_env_failures.txt`](bench/known_env_failures.txt). Hubo cero fallos nuevos.

**Reversión.** En la copia, revisar `git diff -- src/nodiss/tools.py` y retirar solo la importación de `stat` añadida aquí y el bloque nuevo de `_sum_csv`, restaurando su comprobación con `os.path.isfile(path)` y el mensaje anterior. Retirar también los dos métodos de prueba añadidos. Usar la restauración interactiva por fragmentos si permite aislar esos cambios. Un `git checkout -- src/nodiss/tools.py` completo descartaría también las ediciones locales preexistentes.

## Fase 2 - F2-02

**Hipótesis.** Si el error de `sum_column` enumera las columnas de la cabecera y sugiere la más parecida, el agente podrá corregir la consulta con una sola llamada adicional.

**Métricas.** Contar las llamadas a la herramienta tras el error inicial hasta obtener el total correcto, incluida la llamada que recupera el total, y medir la longitud del mensaje de error en caracteres. Comparar el caso `sumar-csv` con una reproducción local determinista.

**Resultado medido.** Una reproducción determinista tomó el CSV de la [traza de `sumar-csv`](bench/results/fase2_run1/resultados.json#L1253), llamó a `read_file` con `sum_column="importes"` y leyó la cabecera solo si el error carecía de sugerencia. Después repitió la suma con `importe` y verificó el total de la traza. La política de corrección fue simulada. El número de reintentos de un modelo real queda sin medir.

| Métrica | Antes | Después |
| --- | ---: | ---: |
| Llamadas tras el error hasta recuperar el total | 2 | 1 |
| Caracteres del mensaje de error | 51 | 133 |
| Total recuperado | 1626 | 1626 |

**Verificación.** Desde la raíz de la copia, con el aislamiento de directorios de la línea base y `NODISS_COMPACT_CONTEXT=0`:

```bash
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_csv_totals.py -v
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

Pasaron las siete pruebas CSV, incluidas las dos nuevas para la lista truncada y la sugerencia. En la suite completa pasaron 179 de 203. Los 16 fallos y 8 errores coinciden por identificador y tipo con [los casos conocidos](bench/known_env_failures.txt). Hubo cero fallos nuevos. La salida de `git status --short src tests` en el original coincidió antes y después.

**Reversión.** Revisar `git diff -- src/nodiss/tools.py` y retirar únicamente la importación de `get_close_matches` y el bloque de diagnóstico añadido en `_sum_csv`, restaurando el `raise ToolError` original. Revisar `git diff --no-index /dev/null tests/test_csv_totals.py` y retirar los métodos `test_missing_column_lists_available_columns` y `test_column_typo_suggests_closest_match`. Para revertir también el registro, retirar esta sección y restaurar la fila F2-02 y la prioridad anterior en `FALLOS.md`.

## Fase 2 - F2-03

**Hipótesis.** Si el bloqueo de `run_code` guarda una firma del `rm`, el segundo intento sobre el mismo destino puede recibir un aviso para cambiar de enfoque aunque se reordenen las opciones o cambie el resto de la orden.

**Cambio.** El agente registra por turno la firma de un `rm` simple al inicio de una orden rechazada por la protección de archivos existentes. La firma contiene el comando, las opciones ordenadas con las cortas agrupadas descompuestas y las rutas normalizadas léxicamente respecto a `cwd`. Si se repite, el aviso explica el bloqueo anterior y orienta la prueba hacia un archivo en `/tmp`. Para sintaxis de shell fuera de ese alcance sigue aplicándose el bloqueo existente.

**Verificación.** Desde la raíz de la copia, con los directorios temporales de inicio y datos de la línea base, los sockets restringidos y `NODISS_COMPACT_CONTEXT=0`:

```bash
PYTHONPATH=src:tests PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_agent.TestLoopGuard.test_repeated_blocked_rm_gets_a_change_of_approach_warning
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

**Resultado.** La prueba unitaria con el modelo simulado y el ejecutor sustituido falló antes del cambio por la ausencia del aviso. Después pasó con `-rf`, `-fr`, opciones separadas, `./`, barra final y cambios en el comando posterior. Un destino distinto recibe el diagnóstico inicial. La suite ejecutó 204 pruebas, con 180 aprobadas, 16 fallos y 8 errores. Los 24 casos coinciden por identificador y tipo con [los fallos conocidos del entorno](bench/known_env_failures.txt). Hubo cero fallos nuevos.

**Reversión.** Retirar de `src/nodiss/agent.py` las importaciones añadidas de `shlex` y `_expand`, la función `_rm_signature` y el conjunto `blocked_rms`. Restaurar el diagnóstico que devolvía directamente el bloqueo de borrado y retirar el método de prueba añadido en `tests/test_agent.py`. Para revertir el registro, retirar esta sección y restaurar el estado y la prioridad de F2-03 en `FALLOS.md`.

## Fase 3 - Paso 1 · Inventario de solo lectura

**Efecto observado.** El inventario registró la configuración existente. No hubo intervención que medir en código, configuración o rendimiento. Se inventariaron la copia y los archivos visibles de NoDiss/Debian en [FASE3.md](FASE3.md), sin cambiar `src/`, tocar servicios ni ejecutar la suite. Las capturas del estado del original se guardaron en [antes](bench/results/fase3_original_status_before.txt) y [después](bench/results/fase3_original_status_after.txt). Para revertir el registro en la copia, borrar `FASE3.md` y `bench/results/fase3_*` y retirar esta entrada.

## Fase 3 · F3-01 · Recorte de salidas de consola

**Hipótesis.** Con el límite estándar de 6000 caracteres por salida, conservar cabecera, cola y diagnósticos completos reducirá al menos un 25 % la mediana de tamaño y retendrá toda la evidencia diagnóstica en las trazas largas.

**Reproducción offline.** Desde la raíz de la copia, ejecutar `python3 -B bench/f3_01_truncation.py`. A ejecuta la función `clip` de `src/nodiss/tools.py` sin importar el agente. B selecciona 12 líneas de cabecera, 8 de cola y diagnósticos por patrones, deduplica coincidencias exactas y marca los huecos. Con saturación aplica una selección de mejor esfuerzo dentro del límite. Se midieron siete logs archivados de más de 6000 caracteres y un control corto de Fase 2; los tokens se estimaron mediante caracteres/4. [Datos por muestra](bench/results/f3_01_truncation.json) · [Informe](bench/results/f3_01_truncation.md)

| Métrica | A · Actual | B · Diagnósticos |
| --- | ---: | ---: |
| Caracteres totales, 8 muestras | 43 888 | 28 923 |
| Tokens estimados totales, 8 muestras | 10 972 | 7 230,75 |
| Diagnósticos únicos retenidos, 8 muestras | 56/373 (15,01 %) | 93/373 (24,93 %) |
| Mediana de caracteres, 7 salidas largas | 5737 | 2508 |
| Diagnósticos únicos retenidos, 7 salidas largas | 43/360 (11,94 %) | 80/360 (22,22 %) |

**Conclusión.** Mantener A. B se evaluó únicamente en el banco offline. B reduce un 56,28 % la mediana de las salidas largas y mejora la retención, pero pierde diagnósticos en tres trazas que saturan el presupuesto. El criterio de [FASE3.md](FASE3.md) exige retención completa antes de pasar al 4B. El siguiente paso propuesto es probar offline un resumen de incidencias agrupadas por causa con referencia a los bloques omitidos y medir la retención por causa junto a la métrica original por línea.

**Verificación.** Los informes se regeneraron de forma idéntica. La comprobación focalizada verificó presupuesto, cabecera, cola, deduplicación y marcadores de omisión. `git status --short src tests` del original coincidió byte a byte antes y después. En la copia coincidieron el diff binario de `src/` contra HEAD, el estado de Git y los hashes de todos sus archivos, incluidos los no rastreados. La ejecución fue offline, sin iniciar servicios ni ejecutar la suite.

**Reversión.** Borrar `bench/f3_01_truncation.py`, `bench/results/f3_01_truncation.json` y `bench/results/f3_01_truncation.md`, y retirar esta entrada. `src/` conserva el estado previo.

## Fase 3 · Actualización de propuestas

Fecha 2026-11-26. Se documentaron S-01 a S-07 y sus criterios de aceptación y reversión. Se alineó la prioridad de [MEJORAS.md](MEJORAS.md#sugerencias-del-director-técnico) con [PROPUESTAS.md](PROPUESTAS.md). F3-01 aporta la referencia offline para el recorte. F1 y F2 aportan las referencias de contexto y continuidad. En ese momento las variantes nuevas seguían sin medir. Esta actualización fue documental. Los ensayos posteriores de [S-01](#fase-3--s-01--prompt-fijo-breve) y [S-02](#fase-3--s-02--resumen-de-consola-con-referencias-tras-compactar) registran sus resultados offline.

## Fase 3 · F3-02 · Consola con diagnósticos recuperables

**Hipótesis.** Agrupar los diagnósticos por causa y referenciar el archivo íntegro reducirá al menos un 25 % la mediana de las siete trazas largas, conservará íntegro el control corto y permitirá recuperar literalmente toda la evidencia. La variante debe respetar el límite de 6000 caracteres, identificar las causas anotadas y conservar referencias utilizables tras serializar y compactar.

**Método.** Desde la raíz de la copia, ejecutar `python3 -B bench/f3_02_diagnostics.py`. El script reutiliza las ocho trazas y el recorte `clip` de F3-01. B prioriza los códigos explícitos y los resúmenes de fallo. Agrupa síntomas repetidos mediante reglas conservadoras, muestra la primera línea, su posición y frecuencia, y apunta al rango íntegro del log. Se reabre el log y se verifica la igualdad exacta del texto. Se cuentan las líneas diagnósticas de F3-01, las coincidencias de error, ruta y código, y 22 anotaciones representativas. Los recuentos por patrón pueden incluir diagnósticos citados. Los tokens se estiman con caracteres/4. Se comprueba una envoltura JSON mínima y la regla vigente que corta salidas antiguas a 300 caracteres antes de añadir el marcador de recorte. La prueba se realizó offline, sin inferencia ni servicios. [Informe](bench/results/f3_02_diagnostics.md) · [Datos](bench/results/f3_02_diagnostics.json)

| Métrica | A · Actual | B · Diagnósticos |
| --- | ---: | ---: |
| Caracteres totales | 43 888 | 23 867 |
| Tokens estimados totales | 10 972 | 5 966,75 |
| Mediana de caracteres, siete trazas largas | 5 737 | 1 222 |
| Líneas diagnósticas visibles de F3-01 | 56/373 | 102/373 |
| Errores visibles | 35/205 | 106/205 |
| Rutas visibles | 31/214 | 29/214 |
| Códigos de salida visibles | 2/4 | 4/4 |
| Anotaciones visibles | 12/22 | 20/22 |

La mediana larga bajó un 78,70 %. B respetó el límite en 8/8 y conservó íntegro el control corto. Una lectura adicional por traza larga recuperó las 373/373 líneas diagnósticas y toda la evidencia medida. El JSON inicial se decodificó en 8/8 y, tras el recorte del historial, en 1/8. En las siete trazas largas, la referencia siguió visible en el prefijo aun con el JSON incompleto. La prueba acotada deja sin medir el descarte de turnos completos.

**Decisión.** Descartar B para integración y mantener A. El siguiente paso es probar en `bench/` una variante con un registro de historial JSON acotado que preserve la referencia y con prioridad para causas y rutas accionables. Si supera ese control, proponer el cambio correspondiente en el formateador de consola y en la compactación de `src/nodiss/agent.py`, con una prueba de regresión para salidas antiguas.

**Reversión.** Retirar `bench/f3_02_diagnostics.py` y los dos informes `bench/results/f3_02_diagnostics.{md,json}`. Retirar esta entrada y restaurar el estado previo de S-02 en `MEJORAS.md`. El experimento no requiere revertir código de producción.

## Fase 3 · S-02 · Resumen de consola con referencias tras compactar

**Hipótesis.** Un resumen por causas, con una referencia de archivo en un campo propio, reducirá la mediana de las salidas largas y mantendrá accesible la evidencia al compactar el JSON por campos completos.

**Método.** Ejecutar `python3 -B bench/s02_console_summary.py` desde la raíz de la copia. Se reutilizan las ocho trazas y el recorte A de F3-01, y las reglas de agrupación y las 22 anotaciones de F3-02. Se mide UTF-8 en bytes y se estiman tokens dividiendo caracteres por cuatro. El prototipo deserializa el resumen y vuelve a serializar los campos que caben en 300 caracteres, con la ruta relativa y el rango de bytes íntegro. Se decodifica el registro compacto y se reabre el archivo indicado para comparar su contenido byte a byte. [Informe por traza](bench/results/s02_console_summary.md) · [Datos](bench/results/s02_console_summary.json)

**Criterio de éxito.** Reducir al menos un 25 % la mediana de las siete trazas largas frente a A, respetar el límite de 6000 caracteres, conservar íntegra la salida corta y mostrar en el resumen las 22 anotaciones. Tras compactar, exigir JSON válido dentro de 300 caracteres y referencias que recuperen todos los bytes de las ocho trazas. La cobertura directa en el registro de historial se mide aparte.

**Resultado.** Éxito offline. La mediana larga pasó de 5737 caracteres de A en texto plano a 1048 con el JSON del candidato (−81,73 %). El corpus pasó de 370 667 bytes y 92 553,50 tokens estimados en bruto a 20 158 bytes y 5014 tokens en el resumen, y a 2052 bytes y 512,75 tokens tras compactar. El resumen mostró 22/22 anotaciones frente a 12/22 de A y conservó la salida corta íntegra. En el historial compacto quedaron visibles 9/22 anotaciones. El JSON compacto fue válido en 8/8 trazas y sus 8/8 referencias recuperaron todos los bytes y las 373/373 líneas diagnósticas únicas de F3-01, con una lectura por traza.

**Decisión.** Prototipo aplicado en la copia y pendiente de adopción. El siguiente paso es validar offline el ciclo de vida de la referencia en el historial, incluido el descarte de turnos completos, antes de integrar el formateador y la compactación en producción.

**Reversión.** Retirar `bench/s02_console_summary.py` y `bench/results/s02_console_summary.{md,json}`, eliminar esta entrada y restaurar la fila anterior de S-02 en `MEJORAS.md`.

## Verificación tras S-02

Una ejecución de `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` desde la copia, con `NODISS_COMPACT_CONTEXT=0` y directorios temporales y de datos dentro de la copia, ejecutó 204 pruebas en 5,917 s. Pasaron 180. Los 16 fallos y 8 errores coinciden por identificador y tipo con [los 24 casos conocidos del entorno](bench/known_env_failures.txt). Hubo cero fallos o errores nuevos.

## Fase 3 · S-01 · Prompt fijo breve

**Hipótesis y criterio.** Reenviar un núcleo breve y anexar instrucciones operativas según la petición debe reducir al menos un 20 % los tokens de sistema por petición, manteniendo el éxito verificado, la validez de llamadas y el cumplimiento de la política. Se mantienen los esquemas de herramientas.

**Cambio.** Activar `NODISS_SHORT_SYSTEM_PROMPT=1` al crear un agente selecciona el núcleo breve. El agente añade notas de CSV, programación o reconstrucción 3D al contexto del mensaje según los indicios de la petición. El prompt de sistema mantiene el mismo contenido a lo largo de la sesión en el caso medido. La variante se deja como opción para validarla con inferencia.

**Medición offline.** Desde la raíz de la copia, ejecutar `PYTHONPATH=src NODISS_SHORT_SYSTEM_PROMPT=0 python3 -B bench/s01_prompt.py` para la referencia y repetir con valor `1`. Se reutilizaron tres casos CSV de F1-B, con tres repeticiones de cuatro turnos por condición y 72 peticiones en cada una. El contador separa sistema y esquemas y estima tokens con caracteres/4.

| Métrica | Antes | Después |
| --- | ---: | ---: |
| Tokens estimados de sistema por petición | 1215,75 | 382,25 |
| Tokens estimados de esquemas por petición | 1737,75 | 1737,75 |
| Tokens estimados totales de entrada por petición | 3414,49 | 2775,96 |
| Sesiones simuladas verificadas | 9/9 | 9/9 |
| Llamadas válidas | 36/36 | 36/36 |

**Resultado.** El prompt de sistema se redujo un 68,56 % y la entrada total un 18,70 %. Se superó el umbral de tamaño offline. La suite se ejecutó una vez con los sockets bloqueados y los datos temporales en la copia. Pasaron 183 de 207 pruebas, incluidas las tres nuevas. Los 16 fallos y 8 errores coinciden por identificador y tipo con [la línea base de entorno](bench/known_env_failures.txt). La prueba de política rechazó el borrado sin aprobación en ambos modos. Queda pendiente comprobar la calidad, la validez de llamadas y el cumplimiento de la política con respuestas generadas por un modelo.

**Reversión.** Quitar `NODISS_SHORT_SYSTEM_PROMPT` o fijarlo a `0` y crear un agente nuevo.

## Verificación de suite archivada

En una verificación previa, el 26 de noviembre de 2026 se ejecutó una vez `PYTHONPATH=src python3 -m unittest discover -s tests -v` en la copia, con `NODISS_COMPACT_CONTEXT=0`, sin escribir bytecode y con directorios de inicio, datos y temporales aislados dentro de la copia. Pasaron 183 de 207 pruebas en 6,073 s. Los 16 fallos y 8 errores coincidieron por identificador y tipo con los [24 casos conocidos del entorno](bench/known_env_failures.txt). Hubo cero casos nuevos y cero casos conocidos ausentes.

## Fallos conocidos de la suite

| Causa raíz | Tests (módulo `test_agent`) | Tipo de arreglo |
| --- | --- | --- |
| TCP local bloqueado (5 errores) | `TestLLM.test_http_roundtrip_and_recovery`<br>`TestLoopGuard.test_cli_session_continues_and_saves_the_trace`<br>`TestLoopGuard.test_streaming_shows_text_and_rebuilds_tool_calls`<br>`TestTruncation.test_client_flags_length_finish`<br>`TestWeb.test_fetch_paginates` | Simular el transporte HTTP en memoria y conservar las respuestas JSON, SSE y HTML. |
| `bwrap` no puede crear el socket NETLINK_ROUTE para preparar loopback (16 fallos y 3 errores) | `TestLoopGuard.test_appending_parts_does_not_use_up_steps`<br>`TestLoopGuard.test_claimed_subcommand_never_run_is_flagged`<br>`TestLoopGuard.test_eof_with_stdin_explains_how_to_end`<br>`TestLoopGuard.test_exhausted_game_summary_says_winning_is_unchecked`<br>`TestLoopGuard.test_failure_never_rerun_is_flagged_and_rerun_clears_it`<br>`TestLoopGuard.test_game_must_be_played_to_an_ending`<br>`TestLoopGuard.test_interactive_program_needs_a_session_on_stdin`<br>`TestLoopGuard.test_odd_output_counts_as_failed_run`<br>`TestLoopGuard.test_quoted_symptom_still_showing_is_flagged`<br>`TestLoopGuard.test_real_data_is_not_touched_through_run_command`<br>`TestLoopGuard.test_rm_inside_run_code_protects_existing_files`<br>`TestLoopGuard.test_same_failure_fixed_needs_no_warning`<br>`TestLoopGuard.test_success_claim_after_failed_run_is_questioned`<br>`TestLoopGuard.test_traceback_behind_a_pipe_counts_as_failure`<br>`TestLoopGuard.test_trimmed_test_is_not_a_fix`<br>`TestTools.test_run_code_echoes_what_the_program_reads`<br>`TestTools.test_run_code_in_a_subfolder_sees_the_project`<br>`TestTools.test_run_code_is_isolated`<br>`TestTools.test_run_code_protects_existing_data` | Pendiente. Ejecutar las pruebas de integración en un entorno que permita a `bwrap` preparar loopback. |
| El bloqueo explícito de DNS en esta ejecución también impide resolver direcciones de loopback (1 error adicional) | `TestWeb.test_local_and_non_http_addresses_are_refused` | Simular las respuestas del resolvedor y comprobar que el transporte HTTP no se usa. |

| Medición | Total | Pasan | Fallos | Errores |
| --- | ---: | ---: | ---: | ---: |
| Auditoría previa | 207 | 183 | 16 | 8 |
| Antes, con bloqueo explícito de TCP y DNS | 207 | 182 | 16 | 9 |
| Después, con el mismo bloqueo | 207 | 188 | 16 | 3 |

Se ejecutó `unittest discover -s tests -v` una vez por variante, con `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`, `NODISS_COMPACT_CONTEXT=0` y directorios de inicio y temporales aislados en la copia. Un gancho de auditoría de Python bloqueó sockets IPv4/IPv6 y llamadas de resolución en ambas pasadas. Pasaron los cinco casos de TCP local y el caso adicional de resolución. Los 19 casos de `bwrap` se repitieron por ID y tipo, con cero casos nuevos y cero omisiones. Se comprobó que `git status --short` del original fuese idéntico antes y después.

Archivos tocados. `tests/test_agent.py`, `EXPERIMENTS.md`, `MEJORAS.md` e `INSTALAR.md`. Las cinco pruebas HTTP conservan sus manejadores y aserciones y ejercitan el procesamiento de HTTP en memoria.

Reversión. Si el índice contiene el estado exacto de partida de las pruebas, usa `git checkout -- tests/test_agent.py`. En esta copia el archivo ya tenía cambios sin preparar. Para conservarlos, usa `git checkout -p -- tests/test_agent.py` y selecciona solo los fragmentos del transporte HTTP en memoria y de la simulación de DNS. Los tres documentos ya existían sin seguimiento. Elimina esta sección de `EXPERIMENTS.md` y los párrafos añadidos con el resultado de 188/207 en `MEJORAS.md` e `INSTALAR.md`.

## Inferencia local bloqueada por el sandbox

El 26 de noviembre de 2026 se seleccionó el GGUF de `NODISS_MODEL` y el contexto de 32 768 de la configuración instalada. El control previo para reservar un puerto de loopback falló al crear el socket TCP con `PermissionError: [Errno 1] Operation not permitted`. El servidor temporal quedó sin arrancar. Se detuvo el plan de tres repeticiones por caso y condición para S-01 (recorte de consola en esta pasada), S-02 (ocho trazas), S-04 y S-05. Todas las métricas de inferencia quedan sin medir. [Método y resultados](bench/results/inferencia_local_20261126.md)

La suite final dio **188/207**, con los mismos 16 fallos y 3 errores de `bwrap` por identificador y tipo. El estado corto de Git del original coincidió antes y después.

**Reversión.** Esta pasada solo añadió informes y actualizó documentación. Retirar esta sección, las referencias de `MEJORAS.md` y `RESUMEN_FINAL.md` y los dos informes `bench/results/inferencia_local_20261126.{json,md}`.

## Fase 3 · Inferencia real sin sockets

La búsqueda de `llama-cli` y `llama-completion` en `PATH`, los árboles de llama.cpp y RPC, `/usr`, `/opt` y `~/.local` no encontró esos binarios. El import de `llama_cpp` falló en Python del sistema y en los entornos virtuales revisados. Se compiló un proceso auxiliar dentro de la copia con las cabeceras y las bibliotecas CPU existentes en `/home/nodiss/nodiss-train/llama.cpp` (versión `0.9.0-dev`, revisión `5676dfb`, bibliotecas en `build-cpu/bin`). La comunicación usa JSON por stdin y stdout. No se arrancó ningún servidor.

El GGUF de 4B generó texto en una prueba corta. Se interrumpió su pasada antes de guardar la primera sesión. Para la comparación se seleccionó el GGUF de 2B de la copia, seis hilos, contexto de 32 768 tokens, muestreo voraz y un máximo de 192 tokens nuevos por petición y ocho peticiones por sesión. El modelo permanece cargado y la memoria del contexto se vacía en cada petición. Las llamadas nativas pasan por la plantilla Qwen3.5 y las respuestas estructuradas de S-05 por una gramática derivada del JSON Schema. Las condiciones se ejecutan por pares sobre los 17 casos del banco. El ejecutor guarda ambos informes tras cada sesión y reanuda las sesiones pendientes con la misma configuración. [Informe](bench/results/inferencia_real_20261126.md) · [Datos](bench/results/inferencia_real_20261126.json)

### Cobertura y punto de interrupción

El JSON guarda **20/34 sesiones** y **0/1 repeticiones completas**. Las filas son un prefijo del plan en el orden S-01, S-05, S-02 y S-04. Faltan ambas condiciones de la repetición 1 para los siguientes casos.

- **S-02 (8 sesiones).** `servidor-archivado`, `blender-candidato`, `blender-angulos` y `fase2-control`.
- **S-04 (6 sesiones).** `ruta-inexistente`, `edicion-ambigua` y `lectura-transitoria`.
- **S-01 y S-05.** Los tres pares de cada ensayo están guardados. Las repeticiones 2 y 3 pertenecían al plan HTTP y quedan fuera de las 34 sesiones previstas en esta pasada.

El JSON identifica el backend CPU por stdin/stdout. `bench/run_real_inference.sh` corresponde al intento HTTP con el 9B, arranca `llama-server` y usa un cliente con timeout de 180 s por petición. El ejecutor CPU guarda cada sesión terminada y espera al proceso auxiliar mediante una lectura bloqueante sin timeout propio. Los errores de sesión registrados por agotar ocho peticiones quedaron guardados y el lote siguió. El directorio temporal conserva la carpeta `20` (índice de la sesión 21, `servidor-archivado` base), pero el log de libllama solo llega a la inicialización y no se dispone del estado de salida. La evidencia sitúa el corte antes de guardar esa sesión y no distingue una cancelación, un timeout externo o un fallo del proceso.

### Resultados por condición

Los tokens son totales por condición. La latencia es la media por sesión en segundos, con las herramientas y sin la carga inicial. Los turnos son peticiones al modelo, en orden de ejecución dentro de cada condición.

| Ensayo | Condición | Aciertos/sesiones | Entrada | Salida | Latencia (s) | Turnos por sesión (media) |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| S-01 | Base | 1/3 | 29 418 | 270 | 35,641 | 2, 3, 2 (2,33) |
| S-01 | Variante | 0/3 | 66 171 | 591 | 79,897 | 8, 8, 3 (6,33) |
| S-02 | Base | 0/4 | 132 710 | 3 190 | 142,860 | 8, 8, 8, 8 (8,00) |
| S-02 | Variante | 0/4 | 58 563 | 1 556 | 66,549 | 8, 3, 3, 3 (4,25) |
| S-05 | Base | 1/3 | 29 419 | 215 | 34,938 | 2, 3, 2 (2,33) |
| S-05 | Variante | 2/3 | 10 850 | 449 | 22,211 | 2, 2, 2 (2,00) |
| S-04 | Ambas | 0 sesiones | — | — | — | — |

- **S-01.** La entrada bajó de 4 203 a 3 483 tokens por petición en promedio (−17 %), pero el total subió **2,25×** al pasar de 7 a 19 peticiones. Cada caso de importe encadenó siete `read_file` y un `find_files` hasta agotar los ocho turnos sin responder. Entre las 18 llamadas de la variante hubo 17 fallos, aunque todas eran formalmente válidas. `find_files` figura en el catálogo y la política del fixture lo deniega. El contador marcó cero reintentos en ambos modos porque registra categorías de fallo específicas y deja fuera esas repeticiones. Todas las generaciones acabaron en `stop`. El caso de cabecera falló en ambos modos por texto adicional. La base de `csv-importe-ultimo` incluyó el total correcto y un desglose con cifras adicionales que el oráculo rechaza. La pasada no aporta evidencia a favor de activar la variante.
- **S-02.** La reducción de entrada (**−56 %**) combina 32→17 peticiones y 4 147→3 445 tokens por petición. `unittest-sin-aislar` incluso gastó más entrada con la variante (28 602→29 624). La base hizo 32 llamadas inválidas a `leer_traza` y agotó los ocho turnos en las cuatro sesiones. La variante agotó los ocho turnos en una y, en las otras tres, hizo una recuperación válida por sesión y entregó respuestas al tope de 192 tokens (`length`) sin cubrir todas las anotaciones del oráculo. El JSON registra la validez de la llamada y omite sus argumentos, así que no permite distinguir entre ruta, tipos o rango inválidos. El truncamiento es observable y queda por comprobar si ampliar el límite recupera los diagnósticos exigidos.
- **S-05.** La entrada cayó **63 %**, principalmente por la reducción de 4 203 a 1 808 tokens por petición, con 7→6 peticiones. La salida subió de 215 a 449 tokens con las respuestas estructuradas. La variante acertó ambos importes. La base erró el importe de la última columna y añadió texto en el caso de cabecera. En cabecera la variante pidió el catálogo completo y respondió con columnas incorrectas sin ejecutar una lectura, que también exige el oráculo. Ninguna sesión de S-05 agotó los límites.

Hay **3–4 casos por condición**, una sola pasada parcial con un modelo 2B y muestreo voraz. Los aciertos son descriptivos. El tamaño del modelo queda como hipótesis, porque no hay comparación controlada con otro modelo. S-05 cambia a la vez los esquemas y el formato, por lo que las cifras corresponden a la combinación.

### Reanudación

Desde la raíz de la copia, el siguiente comando reutiliza el informe fechado y omite las 20 claves ya guardadas. Completa únicamente las 14 sesiones pendientes de la repetición 1. `--resume-date` permite usar el mismo informe en días posteriores. Comando pendiente de ejecutar.

```bash
cd "$HOME/Desktop/working/faro-os"
OMP_WAIT_POLICY=PASSIVE INPROC_THREADS=6 bench/run_inproc_inference.sh \
  --model models/Qwen3.5-2B-Q4_K_M.gguf --limit 192 --repetitions 1 \
  --resume-date 2026-11-26
```

Para revertir el ensayo, borrar `bench/run_inproc_inference.sh`, `bench/run_inproc_inference.py`, `bench/inproc_worker.cpp` y `bench/results/inferencia_real_20261126.{md,json}`. Retirar las entradas de este ensayo en `EXPERIMENTS.md`, `MEJORAS.md` y `RESUMEN_FINAL.md`.

### S-05b

**Estado.** Pendiente de medir.

**Hipótesis.** Exigir una lectura de cabecera antes de responder, limitar el cálculo a las columnas observadas y usar un esquema JSON breve por turno reducirá la salida y recuperará el caso de cabecera. El catálogo completo se habilita bajo petición tras un error de lectura o un resultado vacío. Cada sesión de la variante dispone de 83 tokens de salida en total, incluidas las llamadas, para que los tres casos quepan en 250 tokens por repetición.

**Criterios de éxito.** En cada repetición de la variante, al menos 2/3 aciertos, entrada total ≤11 000 tokens, salida total ≤250 tokens y latencia media por sesión <22,2 s. Se conservan los dos casos de suma con distinto orden de columnas y el caso de cabecera.

**Medición fuera del sandbox.** El lanzador HTTP compara la base y S-05b durante tres repeticiones y guarda `bench/results/real_AAAAMMDD_s05b.{json,md}`. Usa el Qwen3.5-9B instalado y el servidor del lanzador original. La referencia histórica de 22,211 s se midió con Qwen3.5-2B en CPU, así que el umbral es un objetivo operativo y las diferencias entre ambas pasadas no aíslan el efecto del ajuste.

```bash
cd "$HOME/Desktop/working/faro-os"
./bench/run_real_inference.sh --study S-05
```

**Reversión.** Revertir el commit «Ajusta la variante tabular S-05b del arnés» en la copia. La pasada general sin filtro conserva la variante histórica de S-05.
