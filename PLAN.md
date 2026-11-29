# Plan de trabajo de Faro OS / NoDiss OS

## Qué es el proyecto

El README presenta NoDiss OS como Debian 13 con KDE Plasma 6 y un agente local que traduce peticiones de la barra gráfica o la CLI en acciones mediadas por herramientas y una política de permisos. El modelo predeterminado documentado es Qwen3.5-9B Q4_K_M sobre llama.cpp.

- `src/nodiss/` contiene el agente Python, la CLI, la interfaz PyQt6, el cliente del modelo y las herramientas. Los archivos principales ocupan aproximadamente 84 KiB (agente), 80 KiB (herramientas), 64 KiB (interfaz) y 20 KiB cada uno (CLI y cliente).
- `scripts/` contiene la instalación y las utilidades de llama.cpp y NVIDIA. `system/` reúne unidades systemd, configuración y lanzadores shell. `desktop/` contiene el tema KDE e `iso/` la configuración de live-build.
- `tests/` incluye un modelo simulado y `bench/` contiene bancos de tareas, verificadores y resultados. `docs/` recoge arquitectura e informes.
- Entradas locales documentadas: `nodiss "…"`, `nodiss chat` y `nodiss bar`. La unidad `nodiss-llm.service` ejecuta `nodiss-llm-start`, que lanza llama-server en `127.0.0.1:8642` por defecto. En el README y las rutas principales de arranque revisadas no se encontró una invocación a Codex.
- NoDiss guarda las sesiones CLI con nombre en `~/.local/share/nodiss/sessions/<nombre>.json` por defecto. La auditoría se guarda en `audit.jsonl` bajo el directorio de datos de NoDiss y se consulta con `nodiss log`. El directorio de datos respeta `XDG_DATA_HOME`.
- El README documenta la prueba del flujo CLI → agente → herramienta con `tests/mock_llm_server.py`. También registra 294 aciertos en 300 ejecuciones del banco de 100 tareas con Qwen3.5-9B en una RTX 5060, con las herramientas que modifican el sistema simuladas. El banco de investigación web tiene 25 tareas contra un sitio local y se ejecutó cinco veces.
- El README prioriza medir el modelo de 4B y probar un reparto entre 4B y 9B, construir y depurar la ISO, explorar el ajuste LoRA, evaluar el control de aplicaciones gráficas y añadir respuestas en streaming y voz. También deja pendientes de validación la disposición de Plasma, el atajo `Meta+Espacio` y el instalador del controlador NVIDIA.

## Reglas de seguridad

Trabajar únicamente en `/home/nodiss/Desktop/working/faro-os`. Mantener el original `/home/nodiss/faro-os` en solo lectura. Las pruebas, sus datos y sus registros se prepararán dentro de la copia. Verificar los destinos de escritura y evitar rutas que salgan de la copia mediante enlaces simbólicos.

Registrar cualquier cambio a `/etc`, `/opt`, systemd, otros servicios, llama-server del sistema u otra ruta externa únicamente en [las propuestas externas de MEJORAS.md](MEJORAS.md#propuesto-requiere-confirmación-del-usuario). Cualquier aplicación fuera de la copia requiere confirmación explícita del usuario en una tarea posterior.

## Fase 1 · Optimizar el contexto

**Hipótesis.** Reenviar el historial y las salidas completas, leer archivos amplios y repetir intentos consume contexto que puede ahorrarse con registros breves e instrucciones específicas.

**Medición.** Elegir una tarea compleja de referencia con verificador objetivo y usar trazas reales de corridas comparables. Mantener fijos el modelo, los datos iniciales, el presupuesto y el verificador. Repetir al menos tres veces cada condición. Por petición al modelo, anotar tokens de entrada y salida si la API los informa. Estimar el reparto con caracteres/4 cuando falte el conteo por bloque y etiquetar la estimación. Separar prompt de sistema y esquemas de herramientas, petición actual, lecturas de archivos, salidas de consola, historial del chat y demás mensajes. Contar lo reenviado en cada petición. Etiquetar las peticiones y respuestas de reintentos para informar su coste transversal sin sumarlo otra vez al total. Registrar la generación del modelo y cualquier bloque sin datos de medición.

**Intervenciones.** Comparar el historial completo con un registro compacto de tres campos («Hecho», «Intentado y falló», «Siguiente»). Probar por separado y luego en conjunto la reanudación a partir de ese registro, el recorte de salidas conservando el código de retorno y las líneas clave, y las lecturas acotadas por ruta y rango con un objetivo verificable.

**Métricas y éxito.** Registrar tokens totales por tarea (entrada + salida), tokens y porcentaje por categoría, número de iteraciones (peticiones al modelo por tarea), número y coste de reintentos, tasa de éxito verificada y tiempo transcurrido. Buscar una reducción de al menos 30 % en la mediana de tokens totales respecto a la línea base, con la misma tasa de éxito o superior.

## Fase 2 · Proyectos largos o complejos

**Hipótesis.** Un registro breve de decisiones, comprobaciones y fallos permite retomar proyectos después de una pausa y reduce las repeticiones.

**Batería.** Usar casos de `bench/tasks_proyecto.py` y `bench/tasks_continuidad.py` con estados iniciales reproducibles y criterios fijados de antemano. Incluir una corrección multifichero con pruebas, una implementación en varios hitos, una reanudación desde el registro tras una interrupción y una recuperación de un error simulado de herramienta. Comparar la línea base y la variante en al menos tres pasadas por caso y condición.

**Plantilla de fallos.**

| ID | Síntoma | Causa raíz | Categoría | Solución aplicada | Verificación |
| --- | --- | --- | --- | --- | --- |

Categorías: pérdida de contexto, bucle, repetición de intento fallido y error de herramienta. Marcar las causas aún no verificadas como hipótesis.

**Métricas y éxito.** Reproducir cada fallo en la línea base, verificar su mitigación con el mismo caso y volver a ejecutar la batería para detectar regresiones. Medir proyectos aprobados, hitos superados, reanudaciones correctas, fallos por categoría, reintentos, tokens y tiempo. Los objetivos iniciales son al menos 90 % de proyectos aprobados y 90 % de reanudaciones correctas, con al menos 50 % menos repeticiones de intentos fallidos frente a la línea base. Si la línea base tiene cero repeticiones, mantener ese valor.

## Fase 3 · Modificar Debian / NoDiss

**Hipótesis.** Los cambios respaldados por las fases 1 y 2 pueden reducir el coste o los fallos sin degradar las comprobaciones funcionales.

**Candidatos.** Evaluar scripts de arranque y pruebas, herramientas de lectura y ejecución, configuración de contexto y registro, estructura de archivos y parámetros de llama-server como tamaño de contexto, hilos o muestreo. Probar cada candidato de forma aislada dentro de la copia. Documentar en [las propuestas externas de MEJORAS.md](MEJORAS.md#propuesto-requiere-confirmación-del-usuario) cualquier efecto que requiera cambios en `/etc`, `/opt`, servicios o el servidor del sistema.

**Plantilla por cambio.**

| Cambio | Hipótesis | Efecto medido antes/después | Cómo revertir |
| --- | --- | --- | --- |

**Métricas y éxito.** Fijar antes de cada prueba la métrica y su umbral. Para recortes de consola, medir la mediana de caracteres y la retención de diagnósticos en las mismas trazas. F3-01 exige una reducción de al menos 25 % y retención completa. Para ajustes de inferencia, medir VRAM, latencia, tokens por segundo y validez de las llamadas. Conservar únicamente los cambios que alcancen su umbral y mantengan la tasa de éxito de referencia.

## Resultados registrados

- Fase 1. F1-B redujo un 5,84 % la mediana de tokens estimados y mantuvo el éxito en 9/9 sesiones simuladas por modo. El objetivo de reducción era del 30 %. [Comparación](EXPERIMENTS.md#f1-b--historial-completo-frente-a-registro-compacto)
- Fase 2. La pasada offline verificó 17 de 29 tareas y el entorno bloqueó las otras 12. Se aplicaron tres correcciones focalizadas. Queda pendiente medir los objetivos de continuidad con inferencia y repetir las verificaciones bloqueadas. [Incidencias y correcciones](FALLOS.md)
- Fase 3. S-01 superó el umbral offline de reducción del prompt y S-02 superó el ensayo offline de consola con referencias recuperables. F3-01 y F3-02 se descartaron para integración. Quedan pendientes la validación con inferencia de S-01, la decisión de adopción de S-02 y las mediciones de scripts, estructura y motor. [Prioridades y decisiones pendientes](MEJORAS.md#sugerencias-del-director-técnico)

## Entregables

- [PLAN.md](PLAN.md) — plan y criterios de evaluación.
- [EXPERIMENTS.md](EXPERIMENTS.md) — registro de experimentos y resultados.
- [FALLOS.md](FALLOS.md) — incidencias, causas y verificaciones de la Fase 2.
- [MEJORAS.md](MEJORAS.md) — lista priorizada de mejoras, con evidencia, reversión y propuestas externas.
- [INSTALAR.md](INSTALAR.md) — estado de instalación y evidencia pendiente por cambio.
- [RESUMEN_FINAL.md](RESUMEN_FINAL.md) — resultados y checklist de la auditoría documental.
