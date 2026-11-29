# Propuestas y decisiones pendientes

| Prioridad | ID | Título | Estado | Impacto esperado | Esfuerzo |
| --- | --- | --- | --- | --- | --- |
| Alta | S-01 | Prompt fijo breve | Opción medida offline en la copia. Validación propuesta | Menos tokens por petición | Medio |
| Alta | S-02 | Consola con diagnósticos recuperables | Prototipo medido offline en la copia. Adopción propuesta | Menos contexto sin perder evidencia | Medio |
| Alta | S-03 | Registro de reanudación en archivo | PROPUESTA - requiere confirmación del usuario | Menos relectura al retomar una tarea | Medio |
| Media | S-04 | Detectar fallos repetidos en lectura y edición | PROPUESTA - requiere confirmación del usuario | Menos llamadas redundantes | Medio |
| Media | S-05 | Esquemas reducidos y llamadas estructuradas | PROPUESTA - requiere confirmación del usuario | Menos tokens y llamadas inválidas | Medio |
| Media | S-06 | Índice y utilidades focalizadas | PROPUESTA - requiere confirmación del usuario | Menos exploración y salida de pruebas | Bajo |
| Baja | S-07 | Perfil medido de llama-server | PROPUESTA - requiere confirmación del usuario | Menos VRAM o latencia, según el ajuste | Medio |

**Alcance.** Todo cambio fuera de la copia, incluidos `/etc`, `/opt`, systemd y el servicio de llama-server, requiere confirmación explícita en una tarea posterior. El original permanece en solo lectura. Esta actualización registra las propuestas. El [inventario y las hipótesis iniciales](FASE3.md) documentan el punto de partida.

## Sugerencias del director técnico

Los impactos previstos son estimaciones. S-01 y S-02 ya tienen resultados offline en la copia. Sus decisiones pendientes se indican abajo. Para comparaciones con inferencia se propone fijar modelo 4B, fixtures, oráculos y presupuesto, con al menos tres pasadas por caso y condición. Los umbrales son criterios propuestos. [Plan de evaluación](PLAN.md)

Para S-02 a S-05, los comandos de aplicación y reversión usan parches incrementales que se prepararán tras aprobar el ID. Cada parche se guardará en la raíz de la copia con el nombre indicado y tendrá como base el estado local de ese momento, incluidas las ediciones preexistentes. Los archivos de parche todavía están pendientes. Si la comprobación falla, revisar los fragmentos antes de proceder. Ejecutar desde la raíz de la copia.

### S-01 · Prompt fijo breve

**Prioridad Alta. Esfuerzo medio. Estado: opción medida offline en la copia, validación pendiente.**

Reducir el prompt a un núcleo con reglas comunes, política y contrato de herramientas. Mantener su orden y serialización estables y anexar las instrucciones específicas de la tarea después del prefijo. Mantener los esquemas fijos durante este ensayo para aislar el cambio de S-05.

**Hipótesis y evidencia.** El bloque fijo se reenvía en cada petición. El sistema y los esquemas juntos representaron el 85,86 % de los tokens estimados antes del cambio en F1-B. S-01 aisló el prompt en la simulación, de 1215,75 a 382,25 tokens por petición, con esquemas fijos. Falta validación con inferencia. [S-01](EXPERIMENTS.md#fase-3--s-01--prompt-fijo-breve)

**Métrica y éxito.** Al menos 20 % menos tokens de sistema por petición y mismo éxito verificado, validez de llamadas y cumplimiento de la política. **Riesgo.** Omitir instrucciones necesarias para tareas poco frecuentes.

**Aplicar** `export NODISS_SHORT_SYSTEM_PROMPT=1` antes de crear un agente en la copia.  
**Revertir** `unset NODISS_SHORT_SYSTEM_PROMPT` y crear un agente nuevo.

### S-02 · Consola con diagnósticos recuperables

**Prioridad Alta. Esfuerzo medio. Estado: prototipo medido offline en la copia, adopción pendiente.**

Conservar código de salida, primera línea accionable de cada causa, ruta y línea cuando existan, frecuencia y referencias al archivo íntegro por rangos. Contabilizar los marcadores en el límite de 6000 caracteres y verificar el paso por JSON y por el historial compacto. Mantener el recorte A como referencia.

**Hipótesis y evidencia.** Agrupar por causa liberará espacio sin perder acceso a las líneas originales. B redujo la mediana un 56,28 % y retuvo 80/360 diagnósticos largos frente a 43/360 con A. Tres trazas saturaron B. S-02 midió el formato agrupado, con 22/22 anotaciones visibles en el resumen y 8/8 referencias recuperables al compactar. Falta validar el descarte de turnos completos y la integración. [F3-01](bench/results/f3_01_truncation.md) · [S-02](bench/results/s02_console_summary.md)

**Métrica y éxito.** Con las mismas ocho trazas, reducir ≥25 % la mediana en las siete largas frente a A, respetar el límite, conservar íntegro el control corto e identificar todas las causas anotadas. Para cumplir la retención completa, comprobar que cada línea diagnóstica original aparece literal o se recupera de forma exacta mediante su referencia. Informar por separado la retención literal y las llamadas adicionales de recuperación. **Riesgo.** Fusionar causas distintas o perder la referencia al recortar el JSON.

**Reproducir el prototipo offline** `python3 -B bench/s02_console_summary.py` desde la copia. **Aplicar la integración pendiente**, una vez preparado el parche, con `git apply --check S-02.patch && git apply S-02.patch`.  
**Revertir** `git apply -R --check S-02.patch && git apply -R S-02.patch`. La [reversión del prototipo offline](EXPERIMENTS.md#fase-3--s-02--resumen-de-consola-con-referencias-tras-compactar) figura en su registro.

### S-03 · Registro de reanudación en archivo

**Prioridad Alta. Esfuerzo medio. Estado PROPUESTA - requiere confirmación del usuario.**

Extender el registro compacto optativo de F1 con un archivo JSON UTF-8 por sesión en el directorio de datos de prueba dentro de la copia. Formato fijo versionado con `objetivo`, `hecho`, `fallos`, `descartes` y `siguiente`. Cada descarte incluye motivo y referencia si existe. Usar un máximo de 4096 bytes serializados por sesión, escritura atómica y referencias a evidencias extensas. Conservar el objetivo, el paso siguiente y las decisiones vigentes al compactar. Comparar historial, registro actual y reanudación desde el archivo tras cerrar el agente.

**Hipótesis y evidencia.** El archivo evitará reconstruir decisiones desde el chat. F1-B mantuvo 9/9 éxitos en el mock y redujo la mediana total un 5,84 %, por debajo del objetivo global del 30 %. La reanudación desde archivo con el 4B está **sin medir**. [F1-B](bench/results/fase1_comparacion.md)

**Métrica y éxito.** ≥90 % de reanudaciones correctas, misma tasa de éxito final que la referencia y ≥25 % menos tokens de entrada en el primer turno tras retomar frente al historial completo. Verificar que se respetan los 4096 bytes y se conservan decisiones necesarias. **Riesgo.** Reanudar con una decisión obsoleta o conservar información sensible. Guardar referencias y diagnósticos breves, con permisos de lectura del usuario.

**Aplicar** `git apply --check S-03.patch && git apply S-03.patch`  
**Revertir** `git apply -R --check S-03.patch && git apply -R S-03.patch`. Para excluir el modo compacto preexistente en una nueva ejecución, usar `export NODISS_COMPACT_CONTEXT=0` antes de crear el agente.

### S-04 · Detectar fallos repetidos en lectura y edición

**Prioridad Media. Esfuerzo medio. Estado PROPUESTA - requiere confirmación del usuario.**

Ampliar el enfoque de F2-03 a lecturas de rutas inexistentes y ediciones con coincidencias múltiples. Tras un segundo fallo equivalente en el mismo turno, avisar para cambiar de enfoque. Usar operación, ruta normalizada, causa y selector relevante. Invalidar el aviso cuando cambien la ruta, la selección o el estado del archivo. Excluir fallos transitorios de la deduplicación.

**Hipótesis y evidencia.** Un aviso específico puede evitar nuevas repeticiones. F2-03 cubrió el borrado denegado y F2-01/F2-02 muestran recuperación tras errores CSV. En la reproducción archivada las dos repeticiones exactas fallidas se asociaron al entorno. La extensión está **sin medir**. [Fallos de continuidad](FALLOS.md) · [Registro experimental](EXPERIMENTS.md#fase-2---f2-03)

**Métrica y éxito.** En fixtures con fallos permanentes y transitorios, ≥50 % menos repeticiones fallidas donde existan en la base, mantener cero donde la base tenga cero y ningún bloqueo de correcciones legítimas. **Riesgo.** Tratar como equivalente un intento que corrige sus argumentos o responde a un cambio de estado.

**Aplicar** `git apply --check S-04.patch && git apply S-04.patch`  
**Revertir** `git apply -R --check S-04.patch && git apply -R S-04.patch`

### S-05 · Esquemas reducidos y llamadas estructuradas

**Prioridad Media. Esfuerzo medio. Estado PROPUESTA - requiere confirmación del usuario.**

Medir primero los tokens de esquemas por separado. Comparar el catálogo actual con descripciones más breves y un subconjunto por tipo de tarea, con acceso al catálogo completo cuando el subconjunto sea insuficiente. Ensayar por separado, en un perfil de banco, una gramática o JSON Schema compatible con el modo de llamadas del servidor. Verificar localmente los argumentos y mantener la política existente en ambas condiciones.

**Hipótesis y evidencia.** Menos esquemas reducen la entrada fija. La estructura puede reducir reparaciones de llamadas mal formadas. F1-B agrupa esquemas y sistema. S-01 midió 1737,75 tokens estimados de esquemas por petición en su ensayo CSV. Queda pendiente medir el efecto del catálogo reducido y la frecuencia de llamadas inválidas con inferencia. [S-01](EXPERIMENTS.md#fase-3--s-01--prompt-fijo-breve)

**Métrica y éxito.** ≥20 % menos tokens de esquemas con el subconjunto, mismo éxito y cero herramientas necesarias inaccesibles. Para la estructura, pedir ≥50 % menos llamadas inválidas si la base tiene errores y mantener cero si ya tiene cero, sin degradar el éxito. **Riesgo.** Ocultar una herramienta necesaria o impedir respuestas de texto cuando corresponden.

**Aplicar** `git apply --check S-05.patch && git apply S-05.patch`  
**Revertir** `git apply -R --check S-05.patch && git apply -R S-05.patch`

### S-06 · Índice y utilidades focalizadas

**Prioridad Media. Esfuerzo bajo. Estado PROPUESTA - requiere confirmación del usuario.**

Pilotar un único mapa de entrada con rutas estables y la convención «ruta, rango y propósito» para orientar lecturas. Generar listados desde Git por directorio y reutilizar las invocaciones focalizadas del banco. En un ensayo posterior, si queda coste de consola atribuible a esas pruebas, reutilizar S-02 para resumirlas con referencia al log íntegro. El mapa piloto cubre el resumen de proyecto y el índice de fuentes.

**Hipótesis y evidencia.** El mapa reduce la exploración inicial. F1-A estimó 29 164,25 tokens de lecturas en sesiones 3D. El impacto del mapa y del resumen en el 4B está **sin medir**. [F1-A](bench/results/fase1_baseline.md)

**Métrica y éxito.** ≥20 % menos tokens de navegación hasta la primera edición con igual éxito y ningún archivo necesario omitido. **Riesgo.** Un mapa manual puede quedar obsoleto y el listado de Git omite archivos nuevos aún sin seguimiento.

**Aplicar el piloto**

```bash
(
  set -e -C
  {
    printf '# Mapa de NoDiss\n\nAgente y herramientas en src/nodiss. Banco en bench. Arranque y configuración en system.\n\n'
    printf '## Fuentes versionadas de primer nivel\n\n'
    git ls-files -- src/nodiss system | awk -F/ 'NF <= 3 { print "- `" $0 "`" }'
    printf '\nAntes de leer un archivo, indicar ruta, rango y propósito. Consultar bench/README.md para elegir un único caso de prueba.\n'
  } > MAPA-S06.md
)
```

**Revertir** `rm -- MAPA-S06.md`. Revisar su contenido antes si recibió cambios posteriores.

### S-07 · Perfil medido de llama-server

**Prioridad Baja. Esfuerzo medio. Estado PROPUESTA - requiere confirmación del usuario.**

Dimensionar `--ctx-size` a partir del máximo observado de prompt serializado más reserva de generación en los casos largos, dejando margen. Probar 16 384 solo si cubre ese presupuesto. Comparar hilos de generación y de prefill por separado y después lotes lógico y físico. Separar caché fría y caliente con el mismo prefijo. En la referencia en disco ya constan flash-attn activada, KV `q8_0` y `--parallel 1`. Usar un slot como control. Evaluar el tipo KV y flash-attn en ensayos separados cuando el binario y el modelo admitan la combinación. Confirmar la interfaz de caché en la versión instalada antes de usar un flag como `--cache-prompt`. Si se expone como `cache_prompt` por petición, ensayar allí.

**Hipótesis y evidencia.** El contexto y la KV pueden reducir VRAM. Los hilos, lotes y el prefijo pueden ahorrar tiempo de prefill. El presupuesto efectivo, la reutilización y los efectos están **sin medir**. [Configuración observada en disco](FASE3.md#llama-server-instalado)

**Métrica y éxito.** Comparar pico de VRAM y RAM, latencia p95 al primer token, tok/s de prefill y generación, tokens procesados/reutilizados, truncamientos, validez de llamadas y éxito. Conservar un ajuste solo si mejora ≥10 % la métrica primaria fijada para ese ensayo (VRAM para contexto/KV, p95 o tok/s para rendimiento) sin regresión de éxito o validez, sin nuevos truncamientos y sin degradar >5 % las demás métricas de rendimiento. **Riesgo.** Agotar VRAM, truncar tareas largas, perder precisión o aumentar latencia.

**Aplicar y revertir, previa autorización independiente.** Usar los comandos de copia de seguridad, ajuste y restauración de [L1, L2 y L4 en MEJORAS.md](MEJORAS.md#propuesto-requiere-confirmación-del-usuario) para las variantes documentadas, previa verificación del presupuesto y de la configuración efectiva. Para hilos de prefill o lotes, en la misma línea base con `NODISS_EXTRA=` vacío, elegir una sola variante por ensayo y ejecutar el siguiente bloque tras la copia de seguridad indicada allí y tras confirmar compatibilidad con el binario y el modo router.

```bash
# Elegir una variante por ensayo.
faro_llm_extra='--threads-batch 6'
# faro_llm_extra='--batch-size 512'
# faro_llm_extra='--ubatch-size 128'
sudo grep -qx 'NODISS_EXTRA=' /etc/nodiss/llm.env &&
  sudo sed -i "s/^NODISS_EXTRA=$/NODISS_EXTRA=\"${faro_llm_extra}\"/" /etc/nodiss/llm.env &&
  sudo systemctl restart nodiss-llm.service
```

**Revertir esos ensayos**

```bash
sudo cp -a -- "$faro_llm_backup/llm.env" /etc/nodiss/llm.env &&
  sudo systemctl restart nodiss-llm.service
# Si la unidad estaba detenida al inicio del ensayo autorizado:
# sudo systemctl stop nodiss-llm.service
```

Para el ensayo de reutilización, si la API instalada admite el campo, preparar dos cuerpos a partir del mismo archivo de referencia `s07-request.json` en la copia, con el mismo prefijo y el cambio acotado a ese campo. Estos comandos preparan y retiran los cuerpos. El envío requiere un endpoint de ensayo previamente autorizado.

```bash
(set -C; python3 -B -c 'import json,sys; print(json.dumps(dict(json.load(sys.stdin), cache_prompt=False)))' < s07-request.json > s07-cold.json)
(set -C; python3 -B -c 'import json,sys; print(json.dumps(dict(json.load(sys.stdin), cache_prompt=True)))' < s07-request.json > s07-warm.json)
# Revertir la preparación tras comprobar los dos archivos.
rm -- s07-cold.json s07-warm.json
```

El cambio de flash-attn por separado se aplaza hasta verificar que la KV de referencia funciona en ambas condiciones. Cambiar simultáneamente la KV impediría atribuir el resultado. Probar otro valor de `--parallel` queda descartado para el piloto monousuario.

### Opciones descartadas para el primer ciclo

- **Otro registro en memoria o recorte general más agresivo.** F1 ya tiene proyección compacta optativa y F3-01 demostró que recortar más puede perder evidencia. S-03 prueba persistencia y S-02 prueba recuperación.
- **Normalizar todas las herramientas o bloquear ante toda repetición.** F2 documentó recuperación legítima y fallos transitorios. S-04 acota los avisos a causas observables.
- **Introducir un lanzador general de tests, filtros globales o mover archivos.** El banco ya permite seleccionar casos. La evidencia de F1-A justifica medir navegación con un mapa antes de imponer cambios de estructura o esconder rutas. S-06 deja el resumen de pruebas condicionado al coste medido.
- **Forzar caché, una gramática global o todos los parámetros del motor a la vez.** La compatibilidad y el ahorro están sin medir. S-05 y S-07 aíslan cada ajuste para poder atribuir sus efectos.

## Confirmaciones

1. Decidir si validar S-01 con inferencia, si probar el ciclo de vida de las referencias de S-02 antes de adoptar el prototipo y qué pilotos S-03 a S-06 se aprueban en la copia.
2. ¿Apruebas S-07 solo para preparar y medir el presupuesto con trazas o autorizas también una prueba posterior del servicio instalado? Si autorizas la prueba del servicio, ¿qué variante y en qué ventana se puede reiniciar?
