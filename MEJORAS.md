# Lista priorizada de mejoras

## Resumen ejecutivo

- **Fase 1.** Con el registro compacto, la mediana bajó de 27 396 a 25 797,25 tokens estimados por sesión (−5,84 %, objetivo −30 %) y el total de 247 894,50 a 232 413,75 (−6,24 %). Ambos modos lograron 9/9 sesiones verificadas, 72 peticiones y 9 reintentos. [Medición](bench/results/fase1_comparacion.md)
- **Fase 2.** El diagnóstico genérico de rutas CSV se sustituyó por mensajes distintos para rutas ausentes y directorios. El error de columna sin sugerencia ahora lista las disponibles y propone una coincidencia, con 2→1 llamadas de recuperación en el control. Los borrados bloqueados que cambiaban de forma ahora se reconocen por firma y generan un aviso al repetirse. La pasada offline verificó 17/29 tareas y las otras 12 quedaron bloqueadas por NETLINK_ROUTE en Bubblewrap. [Causas y soluciones](FALLOS.md)
- **Fase 3, S-01.** La opción de prompt breve redujo los tokens estimados de sistema por petición de 1215,75 a 382,25 (−68,56 %), con 9/9 sesiones y 36/36 llamadas válidas en ambos modos. Para revertir, quitar `NODISS_SHORT_SYSTEM_PROMPT` o fijarlo a `0` y crear un agente nuevo. [Ensayo](EXPERIMENTS.md#fase-3--s-01--prompt-fijo-breve)
- **Fase 3, S-02.** El prototipo offline redujo la mediana de las trazas largas de 5737 a 1048 caracteres (−81,73 %), mostró 22/22 anotaciones y conservó 8/8 referencias recuperables tras compactar. Para revertir, retirar el script y los informes del prototipo. Los candidatos previos F3-01 y F3-02 se quedaron en el banco. [Ensayo y reversión](EXPERIMENTS.md#fase-3--s-02--resumen-de-consola-con-referencias-tras-compactar)
- **Inferencia local.** Se guardaron 20/34 sesiones con Qwen3.5-2B. S-05 y S-02 redujeron entrada y latencia en los pares observados. S-01 aumentó ambas y queda sin evidencia a favor. S-04 sigue sin medir. Con 3–4 casos por condición, los aciertos son descriptivos. [Resultados por condición y reanudación](EXPERIMENTS.md#fase-3--inferencia-real-sin-sockets)

## Criterio de priorización

El orden combina impacto observado, esfuerzo y riesgo. Tienen prioridad los experimentos que explican el mayor coste medido o desbloquean una comparación fiable, y las correcciones focalizadas con un oráculo objetivo. A igualdad de impacto, van primero los cambios fáciles de revertir y con menor riesgo de perder información o degradar el éxito. S corresponde a un ajuste o prueba focalizada, M a una comparación con instrumentación o varios componentes y L a una batería de continuidad con interrupciones y varias pasadas. Las hipótesis sin medición local indican cómo obtenerla. Los cambios que afecten al servicio instalado se dejan para el final.

| ID | Mejora | Fase de origen | Problema que resuelve | Efecto medido | Esfuerzo | Riesgo | Estado | Cómo revertir |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P1 · F1 | Reducir el prompt fijo y adjuntar instrucciones operativas según la tarea | 1 | El bloque fijo se reenvía en cada petición | El ensayo offline S-01 redujo los tokens estimados de sistema por petición un 68,56 %, con 9/9 sesiones y 36/36 llamadas válidas en ambos modos. Con Qwen3.5-2B, 29 418→66 171 tokens de entrada acumulados y 1/3→0/3 aciertos. [S-01](EXPERIMENTS.md#fase-3--s-01--prompt-fijo-breve) | M | Medio. Omitir instrucciones necesarias | aplicado en la copia como opción | Quitar `NODISS_SHORT_SYSTEM_PROMPT` o fijarlo a `0` y crear un agente nuevo |
| P2 · F1-A/B | Validar el registro compacto optativo y el archivo íntegro de consola | 1 | El historial y las salidas se reenvían en sesiones largas | **NO MEDIDO** con el modelo local. En el mock, mediana de 27 396 a 25 797,25 tokens (−5,84 %, objetivo −30 %), éxito 9/9 en ambos modos y reintentos 9→9. Comparar ambos modos con el 4B en CSV y proyectos largos, midiendo tokens, reanudaciones y éxito. [F1-B](bench/results/fase1_comparacion.md) | M | Medio. Pérdida de decisiones o datos para reanudar | aplicado en la copia | Quitar `NODISS_COMPACT_CONTEXT` o fijarlo a `0` y crear un agente nuevo |
| P3 · F2-02 | Sugerir la columna CSV correcta y mostrar las disponibles | 2 | Un nombre incorrecto fuerza una lectura de cabecera | **NO MEDIDO** con el modelo local. En reproducción determinista, llamadas tras el error 2→1, mensaje 51→133 caracteres y total correcto 1626 en ambos casos. Repetir `sumar-csv` con el 4B ante el mismo fallo de columna y comparar llamadas y total. [F2-02](EXPERIMENTS.md#fase-2---f2-02) | S | Bajo. Mensaje más largo o sugerencia ambigua | aplicado en la copia | Retirar la sugerencia, la lista de columnas, la importación y las dos pruebas de F2-02 |
| P4 · F2-01 | Distinguir CSV ausente de ruta a un directorio | 2 | El diagnóstico genérico induce una segunda lectura de la ruta equivocada | **NO MEDIDO** con el modelo local. Se reprodujo en 2 tareas CSV y las pruebas de lectura pasaron de 3/3 a 5/5 al añadir dos casos. Comparar con el 4B acierto y llamadas desde el primer error hasta el total correcto. [TSV](bench/results/fase2_run1/metricas.tsv) · [F2-01](EXPERIMENTS.md#fase-2---f2-01) | S | Bajo. Cambia el texto del diagnóstico | aplicado en la copia | Retirar solo la importación, la comprobación de tipo y las dos pruebas de F2-01. Restaurar `os.path.isfile(path)` y su diagnóstico |
| P5 · F2-03 | Avisar al reiterar un borrado ya bloqueado sobre el mismo destino | 2 | Un cambio superficial del comando evita reconocer la repetición | **NO MEDIDO** con el modelo local. Hubo 2 rechazos archivados sobre `caja_test` y 1 regresión unitaria pasó tras añadir el aviso. Con el 4B medir repeticiones y recuperación en fixtures con el bloqueo activo en ambas condiciones. [Trazas](bench/results/fase2_run1/resultados.json#L6334) · [F2-03](EXPERIMENTS.md#fase-2---f2-03) | S | Bajo. Coincidencia por firma limitada a sintaxis simple | aplicado en la copia | Retirar la firma y el estado `blocked_rms`, sus importaciones y la prueba añadida. Restaurar el diagnóstico anterior |
| P6 · F2 | Medir continuidad tras una interrupción y anticipar bloqueos del entorno con un preflight | 2 | La reproducción archivada no permite observar decisiones del modelo tras una pausa | **NO MEDIDO** con el modelo local. La pasada offline dio 17/29 verificaciones correctas y 12 bloqueadas, con pérdida de contexto sin evaluar. Comparar al menos tres pasadas por caso y condición con interrupciones, oráculos de hitos, reanudación y repeticiones. Validar antes la detección de entorno con fixtures válidos y bloqueados. [TSV](bench/results/fase2_run1/metricas.tsv) · [Fase 2](EXPERIMENTS.md#fase-2---run1) | L | Medio. Un preflight demasiado estricto puede excluir tareas válidas | propuesto | Retirar el preflight y los casos nuevos del banco. Desactivar la variante de reanudación |
| P7 · F3-01 | Agrupar diagnósticos de consola y enlazar los bloques omitidos | 3 | El límite de salida oculta evidencia en trazas largas | **NO MEDIDO** con el modelo local. El candidato offline bajó la mediana de 5737 a 2508 caracteres (−56,28 %) y retuvo 80/360 diagnósticos largos frente a 43/360. Hubo 3 desbordes. Medir retención por línea y causa, y recuperación desde el archivo íntegro. La variante se descartó para integración y el prototipo posterior S-02 completó el ensayo offline. [Informe](bench/results/f3_01_truncation.md) · [JSON](bench/results/f3_01_truncation.json) | M | Medio. Omitir la causa decisiva o añadir llamadas de recuperación | F3-01 descartado. S-02 supera el ensayo offline y está pendiente de adopción | Retirar el script y los informes del candidato correspondiente |
| P8 · A1/A2 | Acotar lecturas por ruta y rango con un índice de puntos de entrada | 3 | Los listados y las lecturas amplias ocupan contexto | **NO MEDIDO** con el modelo local. La reconstrucción 3D atribuye 29 164,25 tokens estimados a lecturas. Comparar con el 4B primera ruta correcta, tokens de navegación y omisiones de archivos necesarios. [F1-A](bench/results/fase1_baseline.md) | S | Medio. Índice obsoleto o filtros que oculten evidencia | propuesto | Retirar el índice y los filtros del banco |
| P9 · H2/S1 | Probar diagnósticos de edición ambigua y un lanzador focalizado del banco | 3 | Una coincidencia múltiple o un fallo de arranque prolongan el diagnóstico | **NO MEDIDO** con el modelo local. Medir por separado con el 4B las llamadas y ediciones incorrectas al mostrar hasta tres coincidencias, y las invocaciones y tiempo hasta la primera evidencia válida con el lanzador. [Inventario](FASE3.md#hipótesis-de-mejora) | M | Bajo. El resumen puede ocultar errores secundarios | propuesto | Restaurar el error de edición anterior y retirar el lanzador de prueba |
| P10 · C1/C2/L3 | Fijar el 4B en el perfil del banco, probar el presupuesto de herramientas y medir reutilización del prefijo | 3 | El router, el volumen de salida y la caché pueden confundir la comparación | **NO MEDIDO** con el modelo local. Confirmar el modelo atendido. Comparar por separado los presupuestos de salida y el orden del prefijo con caché fría y caliente, midiendo éxito, tokens procesados y reutilizados si se exponen, y latencia al primer token. [Inventario](FASE3.md#hipótesis-de-mejora) | M | Medio. El perfil fijo no representa el reparto habitual | propuesto | Retirar el perfil y las variantes de entrada y presupuesto |

## Sugerencias del director técnico

Los IDs P conservan el historial de las mejoras previas. La prioridad vigente favorece validar el ahorro de S-05 y completar la cobertura y el diagnóstico de S-02. S-03 conserva su prioridad por continuidad, S-04 queda pendiente de medición y S-01 se pospone hasta entender sus llamadas repetidas. [Hipótesis y criterios técnicos](PROPUESTAS.md#sugerencias-del-director-técnico)

| Prioridad | ID | Mejora y antecedentes | Impacto esperado | Esfuerzo | Riesgo | Estado y alcance |
| --- | --- | --- | --- | --- | --- | --- |
| Alta | S-05 | Esquemas reducidos y llamadas estructuradas | Reducir entrada fija y llamadas inválidas | Medio | Ocultar herramientas necesarias o restringir respuestas válidas | Entrada 29 419→10 850 (−63 %), salida 215→449, latencia media 34,938→22,211 s y aciertos 1/3→2/3. Priorizar la validación de catálogo reducido y formato estructurado. [Inferencia](EXPERIMENTS.md#resultados-por-condición) |
| Alta | S-02 | Consola con diagnósticos recuperables (P7, F3-01) | Reducir consola sin perder acceso a diagnósticos | Medio | Perder referencias al descartar turnos o fusionar causas | Éxito offline en ocho trazas. En cuatro pares con inferencia, entrada 132 710→58 563 (−56 %), salida 3 190→1 556, latencia media 142,860→66,549 s y 0/4 aciertos en ambos modos. Completar las trazas pendientes y revisar llamadas inválidas y truncamiento. [Inferencia](EXPERIMENTS.md#resultados-por-condición) |
| Alta | S-03 | Persistencia y reanudación desde archivo (P2, P6) | Retomar tareas con menos relecturas | Medio | Conservar decisiones obsoletas o datos sensibles | Ensayo con datos de prueba dentro de la copia pendiente de aprobación. El modo compacto previo ya está disponible en la copia |
| Media | S-04 | Avisos de fallo repetido en lectura y edición (P5, P9) | Evitar intentos redundantes | Medio | Marcar como repetida una corrección legítima | Sin medir. Faltan los tres pares de la pasada CPU. [Inferencia](EXPERIMENTS.md#resultados-por-condición) |
| Media | S-06 | Mapa de rutas y pruebas focalizadas (P8, P9) | Acortar la navegación hasta encontrar el archivo pertinente | Bajo | Desactualizar el mapa u omitir archivos sin seguimiento | Ensayo en la copia pendiente de aprobación |
| Baja | S-01 | Prompt fijo breve (P1) | Reducir el contexto fijo por petición | Medio | Omitir instrucciones en casos poco frecuentes | Sin evidencia a favor en inferencia. Entrada 29 418→66 171 (2,25×), salida 270→591, latencia media 35,641→79,897 s y aciertos 1/3→0/3. Revisar los bucles antes de reconsiderar su activación. [Inferencia](EXPERIMENTS.md#resultados-por-condición) |
| Baja | S-07 | Perfil del motor con presupuesto observado (P11) | Reducir VRAM o latencia según el ajuste | Medio | Truncar tareas, degradar resultados o interrumpir el servicio | Alcance aprobado en la copia limitado a trazas. Sin medición nueva en esta pasada. La prueba del servicio instalado requiere confirmación explícita porque afecta su configuración y requiere reinicio. Variante y ventana de reinicio por definir |

## Contexto antes y después de la Fase 1

F1-A reconstruyó cinco sesiones 3D archivadas (48 respuestas). F1-B comparó el registro compacto apagado y encendido sobre tres casos CSV de cuatro turnos, tres repeticiones por caso y modo. Los valores son tokens estimados a cuatro caracteres por token. Los porcentajes usan el total de entrada y generación de cada columna. Los reintentos son un coste transversal ya incluido en ese total.

| Componente | F1-A · referencia exploratoria | F1-B · antes | F1-B · después | Cambio F1-B |
| --- | ---: | ---: | ---: | ---: |
| Prompt de sistema y esquemas | 48 807 (23,93 %, esquemas sin datos) | 212 850 (85,86 %) | 212 850 (91,58 %) | 0,00 % |
| Lecturas de archivos | 29 164,25 (14,30 %) | 2 457 (0,99 %) | 546 (0,23 %) | −77,78 % |
| Salidas de consola | 50 935,75 (24,97 %) | 16 506 (6,66 %) | 2 022,75 (0,87 %) | −87,75 % |
| Historial del chat, incluido el registro compacto cuando corresponde | 42 443,75 (20,81 %) | 10 812 (4,36 %) | 11 725,50 (5,05 %) | +8,45 % |
| Otros, incluida petición actual y generación | 32 621,25 (15,99 %) | 5 269,50 (2,13 %) | 5 269,50 (2,27 %) | 0,00 % |
| Reintentos, incluidos en el total | 5 847,50 (2,87 %) | 29 055,75 (11,72 %) | 29 267,25 (12,59 %) | +0,73 % |
| **Total** | **203 972** | **247 894,50** | **232 413,75** | **−6,24 %** |
| **Mediana por sesión** | **3 178,25** | **27 396** | **25 797,25** | **−5,84 %** |

F1-B mantuvo el éxito verificado en 9/9, con 72 peticiones y nueve peticiones con reintento por modo. Quedó por debajo del objetivo de ahorro del 30 %. Falta el antes/después equivalente de las sesiones 3D, el desglose separado de sistema y esquemas en F1-B y el recuento efectivo de tokens con un modelo local. F1-A tampoco conserva recortes efectivos ni reintentos de API sin respuesta. [F1-A](bench/results/fase1_baseline.md) · [F1-B](bench/results/fase1_comparacion.md)

## Propuesto, requiere confirmación del usuario

| ID | Mejora | Fase de origen | Problema que resuelve | Efecto medido | Esfuerzo | Riesgo | Estado | Cómo revertir |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P11 · L1/L2/L4 | Comparar contexto, hilos y tipos de caché KV del servidor instalado | 3 | El coste de VRAM, CPU y latencia de estos parámetros queda por cuantificar | **NO MEDIDO** con el modelo local. Ejecutar una comparación aislada por parámetro con el 4B, mismos casos y capas, midiendo VRAM, latencia, tok/s, validez de herramientas y éxito. [Inventario](FASE3.md#llama-server-instalado) | M | Alto. Puede recortar sesiones, degradar resultados o interrumpir el servicio | PROPUESTO fuera de la copia, requiere confirmación | Restaurar las copias exactas de los archivos según la propuesta elegida y reiniciar con autorización |

P11 y los ensayos siguientes requieren confirmación explícita del usuario antes de modificar `/etc`, `/opt`, systemd u otros servicios, o de iniciar, detener o reconfigurar llama-server. Se ensayaría un solo ajuste por vez, restaurando la línea base antes del siguiente. El inventario documenta el binario en `/opt/nodiss/llama/llama-server` y la unidad `nodiss-llm.service`. Se propone conservar ambos tal como están y usar `/etc/nodiss/llm.env` para cambiar parámetros. Antes de un ensayo autorizado, verificar el estado inicial de la unidad y que la configuración coincide con la referencia del inventario. Los comandos de reinicio arrancan la unidad si está detenida. Si estaba detenida al comienzo, terminar la reversión con `sudo systemctl stop nodiss-llm.service`. [Inventario](FASE3.md#llama-server-instalado)

En cada ensayo, desde Bash y en la raíz de la copia, guardar las configuraciones antes de cambiar nada. La variable se reutiliza para la reversión de ese ensayo.

```bash
faro_llm_backup=$(mktemp -d "$PWD/.llm-eval.XXXXXX")
sudo cp -a -- /etc/nodiss/llm.env /etc/nodiss/nodiss.toml "$faro_llm_backup/"
```

### L1 · PROPUESTO · Contexto de 32 768 a 16 384

Efecto esperado. Menor huella de caché KV y posible reducción del pico de VRAM. Medir también truncamientos, éxito en sesiones largas y latencia al primer token. Se ajustan servidor y cliente juntos.

```bash
sudo sed -i 's/^NODISS_CTX=32768$/NODISS_CTX=16384/' /etc/nodiss/llm.env
sudo sed -i '/^\[llm\]$/,/^\[/s/^context = 32768$/context = 16384/' /etc/nodiss/nodiss.toml
sudo systemctl restart nodiss-llm.service
```

Reversión.

```bash
sudo cp -a -- "$faro_llm_backup/llm.env" "$faro_llm_backup/nodiss.toml" /etc/nodiss/
sudo systemctl restart nodiss-llm.service
```

### L2 · PROPUESTO · Seis hilos de generación frente al valor por defecto

Efecto esperado. Posible reducción de la contención de CPU cuando parte de la inferencia cae en el host. Medir CPU, p95 y tok/s manteniendo constantes lote, capas y contexto.

```bash
sudo sed -i 's/^NODISS_EXTRA=$/NODISS_EXTRA="--threads 6"/' /etc/nodiss/llm.env
sudo systemctl restart nodiss-llm.service
```

Reversión.

```bash
sudo cp -a -- "$faro_llm_backup/llm.env" /etc/nodiss/llm.env
sudo systemctl restart nodiss-llm.service
```

### L4 · PROPUESTO · Caché KV de `q8_0` a `q4_0`

Efecto esperado. Menor VRAM para la caché, con posible pérdida de precisión. Medir VRAM, tok/s y validez de llamadas. El lanzador añade `NODISS_EXTRA` al final. La prueba queda condicionada a verificar que el binario instalado admite ambos tipos y que los argumentos finales prevalecen también en modo router.

```bash
sudo sed -i 's/^NODISS_EXTRA=$/NODISS_EXTRA="--cache-type-k q4_0 --cache-type-v q4_0"/' /etc/nodiss/llm.env
sudo systemctl restart nodiss-llm.service
```

Reversión.

```bash
sudo cp -a -- "$faro_llm_backup/llm.env" /etc/nodiss/llm.env
sudo systemctl restart nodiss-llm.service
```

## Pendientes

- Fase 1. Falta aislar el efecto del recorte de consola, las lecturas acotadas, el registro compacto y el tamaño del prompt con el mismo modelo y los mismos casos. F1-B usó un mock determinista y estimaciones. Para comprobar el objetivo, repetir cada condición al menos tres veces, usar contadores de entrada y salida cuando se expongan y verificar el resultado de cada tarea. [Plan](PLAN.md#fase-1--optimizar-el-contexto) · [F1-B](bench/results/fase1_comparacion.md)
- Fase 2. La única pasada reprodujo decisiones archivadas en 25 tareas de continuidad y cuatro de proyecto. Registró 195 peticiones, cero reintentos del modelo simulado y dos repeticiones de una acción fallida ligadas al bloqueo de `bwrap`. Los seis controles CSV pasaron y el control de bucle frenó los intentos tercero y cuarto. Siguen pendientes las tasas con inferencia local de proyectos aprobados y reanudaciones correctas (objetivo ≥90 % en cada caso), y la reducción de repeticiones fallidas (objetivo ≥50 %, o mantener cero si la base es cero). [TSV](bench/results/fase2_run1/metricas.tsv) · [Controles CSV](bench/results/fase2_run1/control-continuidad.json) · [Control de bucle](bench/results/fase2_run1/control-bucle.json)
- Suite preexistente. Se conocen **16 fallos y 8 errores** coincidentes en la copia y en una copia temporal del original. Diecinueve casos corresponden a la restricción NETLINK_ROUTE de loopback en `bwrap` (16 fallos y 3 errores) y cinco errores a la restricción de sockets TCP locales. En una verificación previa pasaron 183 de 207 y se repitieron esos mismos 24 casos por identificador y tipo. Falta verificar los casos bloqueados en un entorno que permita esas operaciones. [Línea base](EXPERIMENTS.md#línea-base-de-tests) · [Verificación archivada](EXPERIMENTS.md#verificación-de-suite-archivada) · [Casos conocidos](bench/known_env_failures.txt)
- Suite offline actual. Pasan **188/207** tras aislar cinco casos de TCP local y uno de resolución de loopback. Quedan los mismos 16 fallos y 3 errores de `bwrap`. [Verificación](EXPERIMENTS.md#fallos-conocidos-de-la-suite)
- Fase 3. F3-01 midió texto plano. S-02 completó la prueba de serialización JSON y recorte del historial en ocho trazas. Queda pendiente validar el ciclo de vida de las referencias cuando se descartan turnos completos, así como completar las cuatro trazas pendientes de inferencia y revisar las llamadas inválidas y las respuestas truncadas. El inventario refleja la configuración en disco, con versión efectiva, capas cargadas y comportamiento de la caché aún sin observar. [S-02](EXPERIMENTS.md#fase-3--s-02--resumen-de-consola-con-referencias-tras-compactar) · [Inventario](FASE3.md#llama-server-instalado)
- Fase 3. Medir el lanzador y el preflight (S1/S2), el perfil y presupuesto del banco (C1/C2), el mapa y los filtros (A1/A2), los avisos de lectura y edición (S-04) y ampliar la evidencia de la comparación de esquemas y formato (S-05). [Reanudación de la pasada CPU](EXPERIMENTS.md#reanudación). S-07/P11, L1/L2/L4 y los ensayos de hilos de prefill o lotes en el motor instalado quedan como **PROPUESTO** hasta confirmar variante y ventana. [Candidatos y reversión](FASE3.md#hipótesis-de-mejora) · [S-07](PROPUESTAS.md#s-07--perfil-medido-de-llama-server)

### Ajuste S-05b

Implementado en el arnés de inferencia. La variante lee primero la cabecera del CSV y calcula el total con una columna observada cuando el caso lo requiere. La salida usa JSON con campos específicos por turno. El catálogo completo queda disponible tras un error o una lectura vacía. Inferencia pendiente de medir sobre los mismos tres casos, con objetivos de ≥2/3 aciertos, ≤11 000 tokens de entrada, ≤250 de salida y latencia media <22,2 s por repetición. [Comando y reversión](EXPERIMENTS.md#s-05b)
