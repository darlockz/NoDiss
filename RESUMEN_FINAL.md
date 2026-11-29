# Auditoría final de Faro OS / NoDiss OS

## Resultados por fase

- **Fase 1.** La reconstrucción de cinco sesiones 3D atribuyó el 24,97 % del consumo estimado a consola, el 23,93 % al sistema, el 20,81 % al chat y el 14,30 % a lecturas. Los reintentos representaron un 2,87 % ya incluido en el total. La comparación CSV sustituyó el historial íntegro por un registro de progreso con objetivo, avances, fallos y estado, más mensajes recientes. La mediana bajó de **27 396 a 25 797,25 tokens estimados por sesión** (−5,84 % frente al objetivo del 30 %), con 9/9 sesiones verificadas y nueve peticiones con reintento en ambos modos. [Línea base](EXPERIMENTS.md#f1-a-linea-base) · [Antes y después](MEJORAS.md#contexto-antes-y-después-de-la-fase-1)
- **Fase 2.** La reproducción archivada verificó **17/29 tareas**. Loopback de `bwrap` bloqueó las otras 12, incluidos los cuatro proyectos largos. Se distinguió una ruta CSV ausente de un directorio (F2-01), se sugirió la columna correcta ante una errata (F2-02, **2→1** llamadas de recuperación en el control) y se añadió un aviso ante la repetición de un borrado ya bloqueado con una orden de forma distinta (F2-03). Los seis controles CSV pasaron y el control de bucle frenó el tercer y cuarto intento idéntico. [Causas y correcciones](FALLOS.md#incidencias-y-mitigaciones-aplicadas) · [Pasada](EXPERIMENTS.md#fase-2---run1)
- **Fase 3.** S-01 redujo el prompt fijo de **1215,75 a 382,25 tokens estimados por petición** (−68,56 %), con 9/9 sesiones y 36/36 llamadas válidas en ambos modos. S-02 redujo la mediana de consola de **5737 a 1048 caracteres** (−81,73 %), mostró 22/22 anotaciones en el resumen y recuperó 8/8 trazas tras compactar. F3-01 perdió diagnósticos y F3-02 dejó JSON válido tras el recorte en 1/8 trazas. Scripts, configuración, estructura y motor quedaron inventariados, con mediciones adicionales pendientes. [Registro y reversión](EXPERIMENTS.md#fase-3--f3-01--recorte-de-salidas-de-consola) · [Inventario](FASE3.md#hipótesis-de-mejora)

## Verificación del ensayo local

En el intento anterior, el sandbox denegó la creación del socket de loopback con `PermissionError: [Errno 1] Operation not permitted`. Ese intento terminó antes de iniciar la inferencia. S-07 quedó limitado a trazas, sin medición nueva. La suite final repitió **188/207** y los mismos 19 casos de `bwrap`. El estado corto de Git del original coincidió antes y después. [Resultados](bench/results/inferencia_local_20261126.md)

## Arnés de inferencia real

El ejecutor local `bench/run_inproc_inference.sh` compila un proceso auxiliar dentro de la copia y lo enlaza con las bibliotecas CPU de `/home/nodiss/nodiss-train/llama.cpp/build-cpu/bin`. Carga `models/Qwen3.5-2B-Q4_K_M.gguf` y se comunica por entrada y salida estándar. El contexto es de 32 768 tokens, con 6 hilos, muestreo voraz y un máximo de 192 tokens de salida por petición. Cada repetición cubre 17 casos en dos condiciones y guarda ambos informes tras cada sesión.

- S-01 usa los tres casos CSV y la definición de prompt breve de `PROPUESTAS.md`. El recorte de consola citado en el registro de inferencia anterior se cubre en la comparación de S-02.
- S-02 usa las ocho trazas archivadas. Compara el recorte vigente y un resumen con referencia en el contexto de un turno posterior. El oráculo busca los diagnósticos anotados y el JSON también registra las lecturas de recuperación.
- S-04 usa rutas ausentes, ediciones ambiguas y un fallo transitorio simulado. El aviso se incorpora al resultado desde el segundo fallo equivalente.
- S-05 compara el catálogo completo con llamadas nativas frente al catálogo reducido y un formato de respuesta JSON Schema. La variante puede pedir el catálogo completo. El efecto medido combina la reducción de esquemas con el cambio de formato.

Se guardaron **20/34 sesiones**, todas de la repetición 1. El corte se sitúa antes de guardar `servidor-archivado` base (S-02). El JSON y los restos del proceso no identifican la causa. Faltan cuatro pares de S-02 y los tres de S-04. [Casos pendientes y comando de reanudación](EXPERIMENTS.md#reanudación)

| Ensayo | Aciertos base → variante | Entrada total | Salida total | Latencia media (s) | Turnos medios |
| --- | --- | ---: | ---: | ---: | ---: |
| S-01 | 1/3 → 0/3 | 29 418 → 66 171 | 270 → 591 | 35,641 → 79,897 | 2,33 → 6,33 |
| S-02 | 0/4 → 0/4 | 132 710 → 58 563 | 3 190 → 1 556 | 142,860 → 66,549 | 8,00 → 4,25 |
| S-05 | 1/3 → 2/3 | 29 419 → 10 850 | 215 → 449 | 34,938 → 22,211 | 2,33 → 2,00 |
| S-04 | Sin medir | — | — | — | — |

S-01 queda sin evidencia a favor. Las llamadas repetidas aumentaron los turnos y el coste total de entrada a **2,25×**, con cero reintentos contabilizados. S-02 ahorró **56 %** de entrada, con llamadas inválidas, sesiones que agotaron los ocho turnos y tres respuestas de la variante truncadas a 192 tokens. S-05 ahorró **63 %** de entrada con catálogo reducido y JSON Schema. Los **3–4 casos por condición** solo permiten describir los aciertos observados. [Análisis y oráculos](EXPERIMENTS.md#resultados-por-condición)

Para revertir este ensayo, borrar `bench/run_inproc_inference.sh`, `bench/run_inproc_inference.py`, `bench/inproc_worker.cpp` y el par de informes `bench/results/inferencia_real_20261126.{md,json}`. Retirar las entradas de este ensayo en los tres documentos.

## Cinco mejoras prioritarias

| Orden | ID | Mejora | Prioridad |
| --- | --- | --- | --- |
| 1 | S-05 | Validar el ahorro con catálogo reducido y llamadas estructuradas | Alta |
| 2 | S-02 | Completar las trazas y diagnosticar llamadas inválidas y truncamientos | Alta |
| 3 | S-03 | Probar persistencia y reanudación desde archivo | Alta |
| 4 | S-04 | Medir avisos de fallo repetido en lectura y edición | Media |
| 5 | S-06 | Probar el mapa de rutas y las pruebas focalizadas | Media |

S-01 queda pospuesto hasta diagnosticar sus llamadas repetidas.

[Impacto, esfuerzo y riesgo](MEJORAS.md#sugerencias-del-director-técnico) · [Estado de instalación](INSTALAR.md)

## Cambios PROPUESTOS que requieren confirmación

S-07 / P11 afecta al motor instalado. Los comandos son propuestas para una tarea posterior, con una variante por ensayo. Desde la copia y en Bash, guardar la configuración antes de cualquier cambio autorizado.

```bash
faro_llm_backup=$(mktemp -d "$PWD/.llm-eval.XXXXXX")
sudo cp -a -- /etc/nodiss/llm.env /etc/nodiss/nodiss.toml "$faro_llm_backup/"
```

Elegir un solo bloque de ajuste tras comprobar que la configuración coincide con el inventario. L4 requiere comprobar la compatibilidad de la caché y la precedencia de los argumentos en modo router.

```bash
# L1
sudo sed -i 's/^NODISS_CTX=32768$/NODISS_CTX=16384/' /etc/nodiss/llm.env
sudo sed -i '/^\[llm\]$/,/^\[/s/^context = 32768$/context = 16384/' /etc/nodiss/nodiss.toml

# L2
sudo sed -i 's/^NODISS_EXTRA=$/NODISS_EXTRA="--threads 6"/' /etc/nodiss/llm.env

# L4
sudo sed -i 's/^NODISS_EXTRA=$/NODISS_EXTRA="--cache-type-k q4_0 --cache-type-v q4_0"/' /etc/nodiss/llm.env
```

Revertir L1 restaurando ambos archivos. Para L2 y L4 basta con restaurar `llm.env`. Reiniciar también tras restaurar.

```bash
sudo cp -a -- "$faro_llm_backup/llm.env" /etc/nodiss/llm.env
# Solo para L1
sudo cp -a -- "$faro_llm_backup/nodiss.toml" /etc/nodiss/nodiss.toml
```

Para hilos de prefill y lotes, S-07 documenta los bloques concretos de aplicación y reversión. [Comandos y condiciones](PROPUESTAS.md#s-07--perfil-medido-de-llama-server)

En los ensayos autorizados, el reinicio sería `sudo systemctl restart nodiss-llm.service`. Si la unidad estaba detenida al inicio, la reversión termina con `sudo systemctl stop nodiss-llm.service`. Las demás decisiones sobre pilotos y adopción tienen sus comandos y condiciones en el registro. [S-01 a S-07](PROPUESTAS.md#sugerencias-del-director-técnico)

## Limitaciones

- F1-B y el control offline de S-01 usaron un modelo simulado y estimaciones de caracteres/4. La Fase 2 reprodujo decisiones archivadas y aún debe medir reanudación, éxito y repetición con inferencia. S-02 comprobó compactación con el turno presente. [Pendientes](MEJORAS.md#pendientes)
- La última verificación archivada obtuvo **188/207** con TCP y DNS aislados en las pruebas. Persistieron **16 fallos y 3 errores** por NETLINK_ROUTE de loopback en `bwrap`. La verificación previa de 183/207 incluía además cinco errores de TCP local. [Resultados y causas](EXPERIMENTS.md#fallos-conocidos-de-la-suite)

## Checklist

| Punto | Estado | Evidencia |
| --- | --- | --- |
| a. Plan de tres fases, hipótesis, métricas y criterios | CUMPLIDO | [Fases y umbrales](PLAN.md#fase-1--optimizar-el-contexto) |
| b. Reparto del contexto, antes/después y registro de progreso | PARCIAL | [Desglose y comparación simulada](MEJORAS.md#contexto-antes-y-después-de-la-fase-1). Falta validación con inferencia. |
| c. Causas y soluciones de fallos en proyectos largos | PARCIAL | [Tres mitigaciones verificadas](FALLOS.md#incidencias-y-mitigaciones-aplicadas). Los cuatro proyectos largos quedaron bloqueados. |
| d. Cambios Debian/NoDiss, efecto y reversión | PARCIAL | [Ensayos locales y reversión](EXPERIMENTS.md#fase-3--f3-01--recorte-de-salidas-de-consola) · [Candidatos pendientes](FASE3.md#hipótesis-de-mejora) · [Propuestas externas](MEJORAS.md#propuesto-requiere-confirmación-del-usuario). |
| e. Registro de experimentos y resultados | CUMPLIDO | [Registro experimental](EXPERIMENTS.md#registro-de-experimentos) |
| f. Mejoras con prioridad, impacto, esfuerzo y riesgo | CUMPLIDO | [Prioridades vigentes](MEJORAS.md#sugerencias-del-director-técnico) |

### S-05b

La pasada filtrada de S-05 exige leer la cabecera antes de responder. En las sumas ofrece las columnas leídas y calcula el total sobre el archivo. El JSON contiene solo los campos de la operación o respuesta, con acceso al catálogo completo tras un error o una lectura vacía. Queda pendiente la inferencia real en tres repeticiones de los mismos tres casos. [Criterios, comando y reversión](EXPERIMENTS.md#s-05b)
