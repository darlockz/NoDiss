# Estado de verificación de Faro OS / NoDiss

## Original y copia

Se comparó `/home/nodiss/faro-os` con `/home/nodiss/Desktop/working/faro-os` mediante `diff -rq`, excluyendo `.git`, `__pycache__` y `.pytest_cache`. Antes de crear este informe, la salida fue código **1** y solo incluyó entradas adicionales en la copia. No aparecieron archivos de contenido distinto en rutas compartidas ni entradas exclusivas del original.

- Directorios adicionales: `.agents`, `.aws`, `.codex`.
- Archivos adicionales: `EXPERIMENTOS.md`, `EXPERIMENTS.md`, `MEJORAS.md`, `PLAN.md`, `PRIORITIES.md`, `PROPUESTAS.md`.
- Ambos árboles apuntan a `0bd4fbfb25f64790bc4da34959bda1c8a9a3371e`. El original ya tenía cambios locales al iniciar esta auditoría. Sus entradas de `git status --short` coinciden con las de la copia salvo los seis Markdown adicionales. Esta auditoría realizó únicamente lecturas en el original. La coincidencia de contenido y el registro E0 respaldan que el trabajo documental es exclusivo de la copia. La comparación no permite atribuir cambios compartidos anteriores ni certificar el historial de escrituras.

### Estado Git de la copia antes de crear este informe

`git diff --stat` contabilizó **9 archivos, 366 inserciones y 46 eliminaciones**. Las cifras corresponden a cambios sin preparar de archivos rastreados.

| Archivo modificado | Líneas en el diff |
| --- | ---: |
| bench/lang.py | 11 |
| bench/run.py | 46 |
| bench/sandbox.py | 32 |
| bench/tasks_code.py | 2 |
| src/nodiss/agent.py | 68 |
| src/nodiss/tools.py | 94 |
| src/nodiss/ui.py | 83 |
| tests/test_agent.py | 39 |
| tests/test_bench.py | 37 |

`git status --short` también mostró estas entradas sin seguimiento:

```
.work-3d/
EXPERIMENTOS.md
EXPERIMENTS.md
MEJORAS.md
PLAN.md
PRIORITIES.md
PROPUESTAS.md
bench/efecto_observable.jsonl
bench/results/comparacion-20261123-CTw2xr/
bench/results/continuidad/
bench/tasks_continuidad.py
bench/verificacion.py
salidas/
scripts/figura_desde_captura.py
scripts/generar_stl_video.py
src/nodiss/threed.py
src/nodiss/threed_metrics.py
src/nodiss/threed_preview.py
src/nodiss/threed_worker.py
tests/test_csv_totals.py
```

## Entregables

Los cinco existen. Los bytes y las líneas se midieron con `wc`. Las cifras de estructura se contaron en el contenido.

| Entregable | Líneas | Bytes | Datos contenidos y cifras |
| --- | ---: | ---: | --- |
| [PLAN.md](PLAN.md) | 63 | 7197 | Recoge un resultado histórico de **294/300** aciertos con herramientas de modificación simuladas. La fase 1 fija **3** repeticiones mínimas por condición y **30 %** de reducción de la mediana de tokens como meta. Faltan mediciones propias de tokens o tiempos para las fases. |
| [EXPERIMENTS.md](EXPERIMENTS.md) | 4 | 199 | Plantilla de **8** columnas y **0** corridas. |
| [MEJORAS.md](MEJORAS.md) | 9 | 874 | **3** prioridades y una meta del **30 %** de reducción de la mediana de tokens. Las tres están pendientes y carecen de mediciones. |
| [PRIORITIES.md](PRIORITIES.md) | 4 | 135 | Plantilla de **6** columnas con **0** prioridades registradas. |
| [PROPUESTAS.md](PROPUESTAS.md) | 1 | 42 | Un encabezado, **0** propuestas y **0** instrucciones de reversión. |

El plan enlaza además a [EXPERIMENTOS.md](EXPERIMENTOS.md), de **5 líneas**. Su única fila, E0, registra el resultado de una comparación de archivos con código **1**. Carece de corridas de inferencia.

## Pruebas

El [README](README.md) documenta `PYTHONPATH=src python3 -m unittest discover -s tests`. Se ejecutó ese comando con Bubblewrap, el árbol en solo lectura, HOME y `/tmp` en memoria, y `PYTHONDONTWRITEBYTECODE=1`. Se mantuvo la ruta habitual de HOME para que las reglas de riesgo distinguieran la carpeta personal de `/tmp`.

```
Ran 192 tests in 4.529s

FAILED (failures=16, errors=8)
```

Código de salida **1**. **168 pasaron, 16 fallaron y 8 terminaron con error**. Cinco errores fueron `PermissionError: [Errno 1] Operation not permitted` al crear sockets HTTP locales. Los tres restantes fueron dos `KeyError: 'entrada'` y un `KeyError: 'datos_protegidos'`. Las 16 aserciones fallidas son de pruebas de ejecución de código y seguimiento de resultados. Se observó repetidamente `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted` en las ejecuciones internas. También hubo avisos `ResourceWarning` por archivos abiertos. La suite completa queda pendiente en un entorno que permita los sockets locales y el aislamiento que requieren esas pruebas.

<details>
<summary>Casos con error o fallo</summary>

```
ERROR: test_http_roundtrip_and_recovery (test_agent.TestLLM.test_http_roundtrip_and_recovery)
ERROR: test_cli_session_continues_and_saves_the_trace (test_agent.TestLoopGuard.test_cli_session_continues_and_saves_the_trace)
ERROR: test_eof_with_stdin_explains_how_to_end (test_agent.TestLoopGuard.test_eof_with_stdin_explains_how_to_end)
ERROR: test_interactive_program_needs_a_session_on_stdin (test_agent.TestLoopGuard.test_interactive_program_needs_a_session_on_stdin)
ERROR: test_real_data_is_not_touched_through_run_command (test_agent.TestLoopGuard.test_real_data_is_not_touched_through_run_command)
ERROR: test_streaming_shows_text_and_rebuilds_tool_calls (test_agent.TestLoopGuard.test_streaming_shows_text_and_rebuilds_tool_calls)
ERROR: test_client_flags_length_finish (test_agent.TestTruncation.test_client_flags_length_finish)
ERROR: test_fetch_paginates (test_agent.TestWeb.test_fetch_paginates)
FAIL: test_appending_parts_does_not_use_up_steps (test_agent.TestLoopGuard.test_appending_parts_does_not_use_up_steps)
FAIL: test_claimed_subcommand_never_run_is_flagged (test_agent.TestLoopGuard.test_claimed_subcommand_never_run_is_flagged)
FAIL: test_exhausted_game_summary_says_winning_is_unchecked (test_agent.TestLoopGuard.test_exhausted_game_summary_says_winning_is_unchecked)
FAIL: test_failure_never_rerun_is_flagged_and_rerun_clears_it (test_agent.TestLoopGuard.test_failure_never_rerun_is_flagged_and_rerun_clears_it)
FAIL: test_game_must_be_played_to_an_ending (test_agent.TestLoopGuard.test_game_must_be_played_to_an_ending)
FAIL: test_odd_output_counts_as_failed_run (test_agent.TestLoopGuard.test_odd_output_counts_as_failed_run)
FAIL: test_quoted_symptom_still_showing_is_flagged (test_agent.TestLoopGuard.test_quoted_symptom_still_showing_is_flagged)
FAIL: test_rm_inside_run_code_protects_existing_files (test_agent.TestLoopGuard.test_rm_inside_run_code_protects_existing_files)
FAIL: test_same_failure_fixed_needs_no_warning (test_agent.TestLoopGuard.test_same_failure_fixed_needs_no_warning)
FAIL: test_success_claim_after_failed_run_is_questioned (test_agent.TestLoopGuard.test_success_claim_after_failed_run_is_questioned)
FAIL: test_traceback_behind_a_pipe_counts_as_failure (test_agent.TestLoopGuard.test_traceback_behind_a_pipe_counts_as_failure)
FAIL: test_trimmed_test_is_not_a_fix (test_agent.TestLoopGuard.test_trimmed_test_is_not_a_fix)
FAIL: test_run_code_echoes_what_the_program_reads (test_agent.TestTools.test_run_code_echoes_what_the_program_reads)
FAIL: test_run_code_in_a_subfolder_sees_the_project (test_agent.TestTools.test_run_code_in_a_subfolder_sees_the_project)
FAIL: test_run_code_is_isolated (test_agent.TestTools.test_run_code_is_isolated)
FAIL: test_run_code_protects_existing_data (test_agent.TestTools.test_run_code_protects_existing_data)
```

</details>

## Fases

| Fase | Hecho y verificado | A medias | Falta |
| --- | --- | --- | --- |
| 1. Contexto | Método, métricas y umbral definidos. El [banco histórico](bench/results/comparacion-20261123-CTw2xr/informe.md) registró **20 469** y **23 578** tokens generados para instalación y repositorio, con tres rondas por versión. | Hay telemetría previa, pero esas rondas compararon paquetes y registraron tokens generados. El registro de la fase sigue vacío. | Comparar historial completo y registro compacto con al menos tres pasadas por condición. Medir tokens de entrada y salida por bloque, reintentos, tiempo y éxito. Validar la reducción mediana del 30 %. |
| 2. Proyectos largos y fallos | Hay banco, verificadores y trazas de casos multifichero y reintentos. El [informe de programación](bench/results/continuidad/programacion-actual/resumen.md) documenta la corrección de un oráculo que cambia el resultado histórico de **5/6 a 4/6**. | En ese mismo informe, las dos tareas comparadas con planificación `auto` y `always` fallaron en ambos modos con una observación por tarea y modo. Hay evidencia histórica de fallos concretos, sin comprobación nueva de inferencia en esta auditoría. | Completar la matriz de fallos, aislar mitigaciones y medir reanudación tras interrupción y recuperación de errores de herramienta. Repetir la batería y comprobar los umbrales de 90 % y 50 %. |
| 3. Debian / NoDiss | `system/` coincide entre original y copia. El historial contiene una [validación CSV](bench/results/continuidad/csv-validacion-bnk8k2/resumen.md) con **6/6** sumas y **3/3** cabeceras verificadas. | Hay cambios compartidos en agente, herramientas e interfaz y evidencia histórica de NoDiss. La auditoría no verificó un ajuste aislado de Debian, systemd o llama-server. | Registrar cada candidato externo con destino, medición antes y después y procedimiento de reversión en `PROPUESTAS.md`. Repetir las pruebas de los candidatos dentro de la copia. |

### Alcance de la comprobación del sistema

Durante esta verificación no se aplicaron cambios a `/etc`, `/opt`, servicios ni al original. La inspección de solo lectura encontró una instalación preexistente en `/etc/nodiss` y `/opt/nodiss` y un enlace `nodiss-llm.service` en `/etc/systemd/system/multi-user.target.wants/`. Las consultas al bus de systemd de sistema y usuario devolvieron `Operation not permitted`. Sin una línea base de esos directorios o un historial de despliegue, no se puede certificar retroactivamente que nunca recibieron cambios. El informe histórico de comparación menciona ejecuciones desde `/usr/lib/nodiss/nodiss` y el original, lo que acredita uso de esas rutas y no establece cuándo o cómo fueron modificadas. `PROPUESTAS.md` sigue vacío de propuestas y reversiones.

## Huecos priorizados

1. Obtener una pasada completa de la suite con sockets locales y Bubblewrap operativos.
2. Medir el coste de contexto en condiciones comparables y registrar los resultados de la fase 1.
3. Completar la batería de reanudación y recuperación con oráculos reforzados y repeticiones.
4. Documentar cambios externos candidatos con su reversión y recopilar una línea base si se necesita certificar el estado histórico del sistema.
