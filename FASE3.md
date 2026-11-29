# Fase 3 · Inventario de NoDiss y Debian

La [priorización vigente](MEJORAS.md#sugerencias-del-director-técnico) y las [decisiones pendientes](PROPUESTAS.md#confirmaciones) incorporan los ensayos posteriores. Las hipótesis y el orden que figuran aquí corresponden al inventario inicial.

Observación del 26 de noviembre de 2026 desde `/home/nodiss/Desktop/working/faro-os`. Se leyeron la copia y los archivos instalados. Las únicas escrituras fueron este documento, la entrada en `EXPERIMENTS.md` y las capturas de estado. Se dejaron intactos `src/`, los servicios y la configuración instalada. No se ejecutaron pruebas ni se inició el motor.

## Debian y herramientas

`/etc/os-release` identifica Debian 13.7 (trixie). `lscpu` muestra un Ryzen 5 7600 de seis núcleos y 12 CPU lógicas. `free -h` mostró 14 GiB de RAM y 16 GiB de swap visibles. Se encontraron `python3`, `git`, `rg` y `nvidia-smi` en PATH. La documentación describe CUDA y una RTX 5060 de 8 GB. En este paso solo se comprobó la presencia de `nvidia-smi`, por lo que el estado de la GPU queda sin verificar. [Documentación técnica](docs/PROMPT-NUEVA-SESION-3.md)

El catálogo de `src/nodiss/tools.py` incluye lectura y edición de archivos, búsqueda de rutas, ejecución de código, búsqueda documental y operaciones de sistema. El agente ya limita las salidas mediante `to_text`, que recorta texto al límite recibido y JSON al doble de ese límite. Las correcciones F2-01 a F2-03 ya cubren rutas CSV, sugerencias de columna y borrados bloqueados repetidos. [Herramientas](src/nodiss/tools.py) · [Registro de experimentos](EXPERIMENTS.md)

## Arranque y pruebas

| Entrada | Función |
| --- | --- |
| `system/nodiss`, `system/nodiss-llm.service`, `system/nodiss-llm-start` | Lanzador del agente, unidad y script de arranque del motor. |
| `scripts/install.sh`, `install-files.sh`, `post-install.sh`, `migrate-from-faro.sh` | Instalación, copia de archivos, posinstalación y migración. Los nombres abreviados de esta fila y las siguientes se refieren a `scripts/`. |
| `scripts/fetch-llama.sh`, `build-llama-cuda.sh`, `nvidia-setup.sh`, `enable-model-split.sh` | Obtención o compilación del binario, preparación de NVIDIA y configuración del reparto entre modelos. |
| `scripts/busqueda-setup.sh`, `voz-setup.sh`, `nodo-memoria.sh`, `pc-nodo.sh`, `protect-disk.sh` | Preparación de búsqueda documental, voz, nodos y protección del disco. |
| `scripts/figura_desde_captura.py`, `generar_stl_video.py` | Utilidades locales de generación 3D. |
| `tests/`, `bench/run.py`, `bench/engine.sh`, `bench/reserva_ref/renombra.sh` | Unitarias con `unittest`, banco funcional con selección por `--only`, comparación del motor y fixture de renombrado. `engine.sh` arranca un proceso independiente en el puerto 8644 por defecto y escribe temporales fuera de la copia. |
| `iso/build.sh`, `iso/auto/config`, `train/run_training.sh`, `train/v2.sh`, `train/export.sh` | Construcción de imagen Debian y flujos de entrenamiento/exportación. |

No apareció `Makefile` ni `.env.example` en el árbol de proyecto revisado, con `.git/` y `venv/` excluidos. [Uso del banco](bench/README.md)

## Configuración y archivos

- La copia trae `system/nodiss.toml` con el endpoint local y contexto de plantilla de 16 384, `system/policy.toml` con el techo de autonomía, y `system/models.ini` con ajustes por GGUF. También incluye unidades y reglas de escritorio en `system/`, configuración de live-build en `iso/auto/config` e `iso/config/`, y `metadata.json` del tema de escritorio. No se encontraron YAML fuera de `.git/` y `venv/`. Los JSON de `bench/results/` y `salidas/` son principalmente resultados.
- `src/nodiss/config.py` carga los defaults, la configuración de sistema y la de usuario (`$XDG_CONFIG_HOME/nodiss/config.toml` o `~/.config/nodiss/config.toml`). `NODISS_ETC` permite señalar otro directorio de configuración. La configuración personal no se inspeccionó. [Cargador](src/nodiss/config.py)
- En `/etc/nodiss/` se observaron `llm.env`, `models.ini`, `nodiss.toml`, `policy.toml` y la copia `nodiss.toml.antes-del-reparto`. El TOML instalado tiene contexto 32 768, temperatura 0,6, pensamiento y nube desactivados, Qwen3.5-4B para uso normal, Qwen3.6-35B-A3B para código y Qwen3.5-9B como respaldo. La política instalada fija `max_mode = "autopilot"` como techo y el TOML selecciona `mode = "auto"`.
- `models/` contiene GGUF Qwen3.5-2B y 4B en Q4_K_M. `/var/lib/nodiss/models/` contiene los GGUF de 4B, 9B y 35B configurados, además de variantes 4B.

Árbol de directorios a dos niveles. Se agrupan las carpetas de metadatos y salidas por función.

```text
.
├── .agents/
├── .aws/
├── .codex/
├── .git/       (branches, hooks, info, logs, objects, refs, worktrees)
├── .work-3d/   (delivery, gen3d, tests)
├── bench/      (__pycache__, reserva_ref, results)
├── desktop/    (look-and-feel)
├── docs/       (capturas, evaluaciones)
├── iso/        (auto, branding, config)
├── models/
├── salidas/    (adjuntos-01, continuidad, elefante-render-01, texto-3d-01,
│                diagnóstico, denoise, hardware y rendimiento de goku,
│                zorro-offline-01 y zorro-offline-02)
├── scripts/    (__pycache__)
├── src/        (nodiss)
├── system/
├── tests/      (__pycache__)
├── train/
└── venv/       (bin, include, lib)
```

## llama-server instalado

`ps aux | grep llama` y una comprobación por nombre de proceso no mostraron un servidor visible. `which llama-server` no devolvió ruta. `/opt` contiene `nodiss/` y `nvidia/`. El binario existe en `/opt/nodiss/llama/llama-server`. La unidad instalada en `/usr/lib/systemd/system/nodiss-llm.service` lee `/etc/nodiss/llm.env` y ejecuta `/usr/lib/nodiss/nodiss-llm-start` como `nodiss-llm`. Se compararon la unidad y el lanzador instalados con `system/` mediante `diff`, sin diferencias. En las rutas de unidades consultadas no aparecieron archivos de ajuste específicos de esa unidad. [Unidad en la copia](system/nodiss-llm.service) · [Lanzador en la copia](system/nodiss-llm-start)

La tabla reconstruye los argumentos a partir del lanzador instalado, `llm.env` y `models.ini`. No se observaron parámetros efectivos, modelo cargado, versión del binario ni defaults internos.

| Parámetro | Configuración en disco |
| --- | --- |
| Modo y modelos | Router (`NODISS_ROUTER=1`), `--models-dir /var/lib/nodiss/models --models-max 1`. La ruta del GGUF 9B en `NODISS_MODEL` determina el directorio en este modo. `--models-preset /etc/nodiss/models.ini` fija `n-cpu-moe=30` para el 35B. |
| Contexto y GPU | `-c 32768 -ngl 99`. El número de capas realmente descargadas a GPU queda sin observar. |
| Hilos y lotes | `threads`, `threads-batch`, `batch-size` y `ubatch-size` sin valor explícito. `NODISS_EXTRA` está vacío. |
| Atención y caché | `--flash-attn on --cache-type-k q8_0 --cache-type-v q8_0 --cache-ram 1024`. El lanzador aplica 1024 MiB por defecto al faltar `NODISS_CACHE_RAM`. |
| Concurrencia y acceso | `--parallel 1 --host 127.0.0.1 --port 8642 --no-webui`. |
| Plantilla y reutilización | `--jinja` y `enable_thinking=false` en los argumentos de plantilla. No hay opción explícita de prompt-cache en la invocación observada. Tasas reales de reutilización sin medir. |

## Hipótesis de mejora

**Dentro** significa que el experimento se puede implementar en la copia en un paso posterior. **PROPUESTO fuera de la copia** requiere confirmación previa del usuario para aplicar cambios.

| ID y área | Hipótesis | Métrica | Riesgo | Reversión | Ámbito |
| --- | --- | --- | --- | --- | --- |
| S1 · Scripts | Un lanzador del banco que acepte un caso y resuma ruta, comando y primer error reducirá pasos para ejecutar pruebas focalizadas. | Invocaciones hasta obtener evidencia válida y tiempo por caso. | El resumen puede ocultar errores secundarios. | Retirar el lanzador y volver a las invocaciones documentadas. | Dentro |
| S2 · Scripts | Un preflight de solo lectura que compruebe imports, rutas y endpoint configurado distinguirá fallos de entorno antes de lanzar tareas. | Arranques fallidos y falsos bloqueos sobre fixtures conocidos. | Un chequeo de alcance excesivo puede descartar una tarea válida. | Retirar el preflight o su llamada en el banco. | Dentro |
| H1 · Herramientas | En respuestas largas, conservar código de salida, diagnóstico y líneas con rutas o coincidencias reducirá el contexto frente al recorte por longitud actual. | Tokens de salida, diagnósticos conservados y acierto sobre trazas fijas. | Omitir evidencia útil en la parte intermedia. | Retirar el comparador y sus resultados de `bench/`. Si se integra después, restaurar el formateador anterior para ese caso. | Dentro |
| H2 · Herramientas | En un `edit_file` con varias coincidencias, mostrar hasta tres líneas numeradas y pedir un fragmento único reducirá reintentos. | Llamadas hasta editar el bloque correcto y ediciones incorrectas. | Aumentar la salida o sugerir el bloque equivocado. | Restaurar únicamente el diagnóstico de coincidencia múltiple. | Dentro |
| C1 · Configuración | Un perfil de banco con selección explícita del 4B y contexto igual al del endpoint evitará que el router cambie de modelo al comparar tareas. | Solicitudes atendidas por el 4B, divergencias de contexto y dispersión entre repeticiones. | El perfil no representa el reparto habitual para código. | Retirar el perfil y volver a la configuración anterior del banco. | Dentro |
| C2 · Configuración | Ajustar el presupuesto de salida de herramientas para el perfil 4B, manteniendo el recorte actual, dejará más contexto para pasos siguientes. | Tokens por turno, aciertos y pasos adicionales por evidencia perdida. | Recortar contenido necesario en tareas largas. | Volver al presupuesto de referencia en el perfil de prueba. | Dentro |
| A1 · Estructura | Un índice generado de rutas versionadas con puntos de entrada de agente, pruebas y arranque reducirá búsquedas exploratorias. | Primera ruta correcta, listados por tarea y tokens de navegación. | Índice obsoleto tras mover archivos. | Retirar el índice y su generador de prueba. | Dentro |
| A2 · Estructura | Limitar los listados exploratorios de fixtures a fuentes y documentación reducirá resultados irrelevantes de `venv/`, GGUF y salidas. | Proporción de rutas relevantes en las primeras diez coincidencias y archivos esperados omitidos. | Excluir una salida necesaria para el diagnóstico. | Quitar los filtros experimentales y usar el listado habitual. | Dentro |
| L1 · llama-server | Comparar 16 384 y 32 768 de contexto con el 4B, manteniendo la caché KV en `q8_0`, permitirá medir si el contexto menor reduce VRAM sin perjudicar los casos largos. | Pico de VRAM, tiempo al primer token, truncamientos y aciertos. | Recortar conversaciones largas. | Restaurar `NODISS_CTX=32768` y el contexto cliente correspondiente, y reiniciar el servicio autorizado. | PROPUESTO fuera de la copia |
| L2 · llama-server | Comparar hilos por defecto y seis hilos, con lote y capas fijos, puede reducir el coste de CPU cuando parte del trabajo cae en el host. | CPU, latencia p95 y tok/s de prompt y generación. | Reducir el rendimiento en cargas con más paralelismo. | Restaurar `NODISS_EXTRA` vacío y reiniciar el servicio autorizado. | PROPUESTO fuera de la copia |
| L3 · llama-server | Comparar el prefijo estable del banco con otro que repita el mismo contenido en distinto orden permitirá estimar cuánto prefill evita la reutilización de caché. | Tokens de prompt procesados/reutilizados si constan en los `timings`, latencia al primer token y aciertos. | El orden puede afectar la calidad por sí solo y el calor de la caché puede sesgar la comparación. | Retirar la variante de entrada del banco. La prueba requiere un endpoint 4B disponible y métricas observables. | Dentro |
| L4 · llama-server | Comparar `q8_0` frente a `q4_0` en caché KV con el 4B, si el binario lo admite, mostrará si el ahorro de VRAM compensa la pérdida potencial de precisión. | Pico de VRAM, tok/s y validez de llamadas a herramientas. | Degradación de calidad o combinación incompatible con el binario instalado. | Restaurar `q8_0` para K y V y reiniciar el servicio autorizado. | PROPUESTO fuera de la copia |

## Prioridad y primer experimento

Impacto, esfuerzo y riesgo son estimaciones para ordenar las pruebas.

| Orden | Hipótesis | Impacto esperado | Esfuerzo | Riesgo |
| ---: | --- | --- | --- | --- |
| 1 | H1 · Recortar conservando diagnósticos | Alto | Bajo | Bajo |
| 2 | A1 · Índice de rutas | Alto | Bajo | Bajo |
| 3 | H2 · Coincidencias en edición | Medio | Bajo | Bajo |
| 4 | S1 · Lanzador focalizado | Medio | Bajo | Bajo |
| 5 | A2 · Filtrar listados | Medio | Bajo | Medio |
| 6 | C1 · Perfil fijo 4B | Medio | Bajo | Bajo |
| 7 | C2 · Presupuesto de salida | Medio | Bajo | Medio |
| 8 | S2 · Preflight | Medio | Medio | Bajo |
| 9 | L3 · Reutilización del prefijo | Medio | Medio | Medio |
| 10 | L1 · Contexto | Alto | Medio | Medio |
| 11 | L4 · Caché KV | Medio | Medio | Medio |
| 12 | L2 · Hilos | Medio | Medio | Medio |

**Diseño inicial de H1.** Los ensayos posteriores usaron siete trazas largas y un control corto. [F3-01](EXPERIMENTS.md#fase-3--f3-01--recorte-de-salidas-de-consola) · [S-02](EXPERIMENTS.md#fase-3--s-02--resumen-de-consola-con-referencias-tras-compactar)

Seleccionar seis salidas largas de trazas existentes en `bench/results/`, incluyendo errores y resultados correctos, y marcar la evidencia que debe conservarse en cada caso. Reproducir en `bench/` el formateo actual frente a un formato que priorice esa evidencia. Medir tamaño en caracteres y, si se dispone del tokenizador del 4B dentro del alcance, en tokens. Pasar a una evaluación focalizada con el 4B solo si el formato candidato reduce al menos un 25 % la mediana de tamaño y conserva todos los elementos marcados. El primer ensayo es offline y mantiene toda escritura dentro de la copia.
