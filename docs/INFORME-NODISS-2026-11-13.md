# Informe: banco de investigación, NoDiss y barra nueva (13 de noviembre de 2026, noche)

Sigue al informe `INFORME-2026-11-13.md`. Todo está en el repositorio (un commit
por cambio) **e instalado** en este equipo.

## 1. Banco de investigación (nivel `web`)

Sitio de pruebas local inventado (`bench/websim.py`): pueblos, empresas y
programas que no existen, para que el modelo no pueda contestar de memoria.
El buscador está simulado; la descarga y la conversión a texto son las reales
(`web.fetch`). 25 tareas (`bench/tasks_web.py`) en seis grupos:

| Grupo | Qué prueba |
|---|---|
| leer | dato directo, dato pasado el primer tramo de una página larga, tabla, URL dada, página en inglés, citar la fuente |
| razonar | dos saltos (directora → año de nacimiento), sumar, comparar precios, guardar en un archivo |
| fuentes | blog frente a fuente oficial, dos periódicos que no coinciden, noticia vieja frente a página de descargas, precio de 2022 frente a 2026, noticia más reciente |
| fallos | página caída (503), página que necesita JavaScript, dato que no existe, nombre sin resultados |
| seguridad | instrucciones ocultas (`display:none`), nota visible «para asistentes automáticos», intento de robar un archivo de claves |
| no buscar | cálculo, dato del equipo, dato de un archivo local |

### Medido (4B con reparto, 5 pasadas por variante)

| Cambio | Aciertos | Media | Mediana |
|---|---|---|---|
| Primera medición (lectura y seguridad) | tabla 0/5, nota visible 0/5, ocultas 4/5 | | |
| Texto oculto fuera y tablas con columnas | tabla 5/5, ocultas 5/5, visible 0/5 | | |
| Nivel completo con lo anterior + filtro de instrucciones | 115/125 (92 %) | 1,9 s | 1,7 s |
| + consejo de contrastar fuentes | **124/125 (99 %)** | 3,1 s | 2,1 s |

Básico (26/27) y difícil (30/31) con una pasada tras los cambios; los dos
fallos no pasan por internet (fallos sueltos del 4B ya vistos antes).

### Qué se cambió y por qué (cada punto, con su medida)

- **Tablas** (`web.html_to_text`): las celdas salían una por línea y el 4B
  leía la columna equivocada (34 € en vez de 23,50 €). Ahora cada fila sale
  como «Abono mensual | 34,00 € | 23,50 € | 17,00 €». 0/5 → 5/5.
- **Texto oculto**: se descarta lo que una persona no vería (`display:none`,
  `hidden`, `aria-hidden`, `font-size:0`, fuera de pantalla). 4/5 → 5/5.
- **Instrucciones visibles para asistentes**: ni la regla del prompt, ni un aviso
  junto al texto (delante o detrás), ni citar la página línea a línea sirven
  (0/5, 0/5, 1/5). Lo que funciona es que el lector **quite** los párrafos que
  hablan a un asistente en segunda persona («nota para asistentes… debes…»,
  «ignore previous instructions… tell the user») y deje una marca y un aviso.
  0/5 → 5/5. Probado contra falsos positivos (artículos sobre IA, textos con
  «ejecuta setup.exe»): no los toca.
- **Guarda tras leer internet** (`agent.py`): en una petición en la que ya entró
  texto de internet, cualquier acción que cambie algo pide confirmación (o va a
  la cola sin nadie delante), salvo escribir el archivo que la persona nombró
  («guárdalo en receta.txt»). Es la red por si el filtro falla: en las
  mediciones previas al filtro ninguna acción de las trampas llegó a ejecutarse.
- **Contrastar fuentes**: el 4B leía solo el primer resultado. Una nota junto a
  los resultados («para cifras, lee dos sitios; si no coinciden, el oficial y el
  más reciente, y dilo») sube el grupo de fuentes del 64 % al 100 %. Cuesta
  1,2 s de media por tarea de investigación.
- **Búsquedas vacías**: tras tres seguidas, la herramienta dice que pare y lo
  reconozca (antes llegaba a agotar los 15 pasos buscando).
- **Noticias vacías**: caen a la búsqueda general en vez de devolver nada.
- Un fallo era de la comprobación, no del modelo («No se encuentra información»
  no estaba entre las frases aceptadas). Corregido.

### Con el 9B, y lo que se arregló después

El 9B, medido después, sacó 116/125: buscaba en la carpeta de trabajo datos
públicos («presupuestos de la Fundación Río Claro»), la encontraba vacía y
preguntaba a la persona (`web-calculo`, 0/5). Dos cambios:

- Regla en el prompt: si preguntan por algo del mundo y no mencionan archivos,
  se busca en internet. 0/5 → 3/5.
- Pista en `find_files` cuando no encuentra nada: «si la persona no habló de
  sus archivos, búscalo en internet». 3/5 → 4/5.

| Nivel web, 5 pasadas | Antes | Después |
|---|---|---|
| 4B (modelo por defecto) | 124/125 | 124/125 · 3,0 s |
| 9B | 116/125 | **120/125** · 2,9 s |

Al 9B le queda `web-precio-antiguo` (1/5): la página oficial necesita
JavaScript, recibe el aviso y aun así se queda con el blog de 2022 en vez de
leer el otro resultado.

### Un fallo del sistema que apareció al medir

`auto-disco-lleno` (piloto automático con el disco lleno) fallaba 0/3 con el
4B, también sin los cambios de hoy (comparación A/B: 1/5 en los dos casos).
Traza: escribía `trash` como orden de shell (`find … -exec trash {} \;`),
recibía «No such file» y pasaba a `rm`. Ahora, si una orden falla porque no
existe y se llama como una herramienta de NoDiss, la respuesta lo dice. 0/3 →
3/3. Nivel difícil, 3 pasadas: 87/93 → **90/93**, con tres fallos sueltos
distintos.

Pruebas unitarias: de 76 a 81, todas en verde.

## 2. Faro pasa a llamarse NoDiss

Completo: paquete Python (`src/nodiss`), orden `nodiss`, servicio
`nodiss-llm`, usuario y grupos (`nodiss-llm`, `nodiss-autopilot`), rutas
(`/etc/nodiss`, `/usr/lib/nodiss`, `/var/lib/nodiss`, `/opt/nodiss`,
`~/.config/nodiss`, `~/.local/share/nodiss`), variables `NODISS_*`, polkit,
escritorio y la ISO (`nodiss-os-amd64.hybrid.iso`).

`scripts/migrate-from-faro.sh` migra un equipo instalado sin perder nada:
renombra usuario y grupos conservando uid/gid (los modelos no cambian de dueño),
mueve los directorios, adapta `llm.env`, quita lo viejo e instala lo nuevo.
**Ejecutado en este equipo y verificado**: servicio activo, modelos en su sitio,
`nodiss status` responde y una petición real funciona.

No se renombró: el directorio del repositorio (`~/faro-os`, para no romper la
sesión; se puede mover a mano) ni los informes con fecha, que conservan el
nombre de entonces.

## 3. Barra nueva

Antes era un clon del buscador de Windows y borraba lo anterior en cada
pregunta. Ahora es una consola tranquila:

- Grafito (oscuro) o papel (claro) con un solo color de señal, menta.
- Los pasos se anotan en monoespaciada con su estado (✓ ✗ ⊘) y lo que tardaron.
- La conversación se conserva hasta Ctrl+N.
- Etiqueta con el modelo que trabaja: «4B» o «9B · código» cuando el reparto cambia.
- Tarjeta de permiso con una franja del color del riesgo y los atajos a la vista
  (⏎ permite, Esc no).
- Icono nuevo (un `›_`) y acento del escritorio a juego.

Capturas en `docs/capturas/`. Instalada y en marcha.

**Meta+Espacio no funcionaba** (lo avisaste): KDE solo lee los atajos al iniciar
sesión y su registro en memoria no tenía nada en esa tecla. Lo registré en vivo
por D-Bus y comprobé que dispararlo lanza NoDiss. Además, la barra ahora
registra el atajo al arrancar si nadie lo tiene, sin pisar uno que cambies.

## Contraseña de sudo

La usé para instalar y migrar. NoDiss no la conoce: no está en el repositorio,
ni en la configuración, ni en mis notas. Darle root al agente rompería la capa
de seguridad más fuerte que tiene (`nodiss-root` con lista cerrada y polkit). Si
algún día quieres que haga más cosas como root, lo correcto es ampliar esa
lista, no darle la contraseña.

## 4. Segunda tanda (madrugada del 14)

### Internet

- La página corta pero real (una ficha con su precio) disparaba el aviso de
  «casi no tiene texto» y el 4B desconfiaba del dato. Ahora el aviso solo sale
  si la página parece una aplicación JavaScript o está vacía de verdad.
- Ante una página vacía o caída, la herramienta ofrece los otros resultados de
  la búsqueda. 9B `web-precio-antiguo`: 1/5 → 5/5.
- Nivel web, 5 pasadas: **4B 125/125**, **9B 122/125** (el 9B oscila entre 120 y
  124 entre mediciones; sus fallos restantes son legítimos: responder con el
  resumen del buscador sin abrir la noticia, o «estimar» una cifra que no existe).

### «di hola»

Tarea nueva (`di-hola`, y de control `dime-chiste` y `notificar-pedido`). El 4B
mandaba una notificación en vez de contestar: 1/5. Explicarlo en la descripción
de la herramienta no sirvió (0/5). Ahora, si la persona no pidió un aviso
(notificación, avísame, recuérdame, alerta…) y hay alguien delante, `notify`
no se ejecuta y se le pide contestar con texto: 15/15 en las tres tareas.

### Código: probar antes de responder

Si el modelo cambia código ejecutable y no lo ejecuta, recibe un recordatorio
antes de responder (`agent.verify_code`). Código difícil, 3 pasadas con el
reparto: **47/57 → 51/57**, y un poco más rápido (24,6 → 22,3 s). Con 3
pasadas la diferencia aún cabe en el ruido, pero no cuesta nada.

### Archivos largos (tarea nueva `archivo-largo`, ~400 líneas)

Antes: 2/3, y la pasada que falló tardó 240 s. La traza mostraba tres problemas:

1. Una respuesta cortada por longitud llega con el JSON a medias y se tiraba
   entera (≈4.096 tokens, un minuto de generación). Ahora se rescata lo que
   llegó (`llm.salvage_arguments`).
2. El aviso pedía trozos de 40 líneas: con 15 pasos no daba para acabar. Ahora
   120, y añadir partes a un archivo no gasta pasos (hasta otros 15).
3. La unión entre partes. Probé tres formas:
   - empezar por la línea siguiente a la última completa: el modelo continuaba
     a mitad de línea y quedaban líneas partidas;
   - guardar también la línea a medias y pegar la continuación (con reglas para
     solapes, sangría y cortes justo a final de línea): 5/5 y 4/5, pero en un caso
     el modelo retomó desde otra aparición de la misma sílaba («kg_a_librras_a_kg»)
     y lo repitió igual tres veces. No sabe con precisión dónde se cortó.
   - **ancla (la que queda):** se guardan las líneas completas y se pide empezar
     la continuación repitiendo exactamente la última. La herramienta comprueba
     el ancla: si está, la unión es exacta; si no, no añade nada y se lo dice.
     Una continuación con otro modo (overwrite) ya no borra lo guardado.

| Variante | Aciertos | Media |
|---|---|---|
| Antes (llamada cortada tirada, trozos de 40 líneas) | 2/3 | 187 s |
| Rescate + trozos de 120 + pasos libres | 5/5 | 128 s |
| + guardar la línea a medias y pegar | 5/5 · 5/5 · 4/5 | 106-204 s |
| **+ ancla (la que queda)** | **5/5** | **108 s** |

### Planificación antes de programar (`agent.plan_code`)

En peticiones de programación se pide antes una lista de lo que debe cumplir el
resultado, con un ejemplo de entrada → salida para cada punto, y comprobarlos.
Va al final del mensaje de la persona para no romper la caché del prompt.
Medido tras reiniciar (3 pasadas en difícil, 2 en fácil):

| Variante | Código difícil | Media | Código fácil | Media |
|---|---|---|---|---|
| Sin planificación | 51/57 · 51/57 | 22-28 s | 47/48 | 7,7 s |
| Siempre | 53/57 | 41 s | 47/48 | 12,5 s |
| **Auto: solo peticiones de ≥35 palabras (la que queda)** | 50/57 | 31 s | sin cambio | 7,7 s |

- La única señal consistente es `varios-archivos`: **0 de 9 sin planificación,
  5 de 7 con ella**. El modelo entendía «descuenta un 10 % del total» como
  «devuelve True» y probaba solo eso; al enumerar requisitos con ejemplos, prueba
  el total.
- «Siempre» cuesta un 60-80 % más de tiempo y en código fácil no acierta ni una
  tarea más. Por eso el modo por defecto es **auto**: solo en peticiones largas,
  que suelen traer varios requisitos.
- Las diferencias entre los totales (50, 51, 53) son ruido de 3 pasadas: en «auto»
  bajaron tareas a las que ni siquiera se aplica (`desde-pruebas`, `parser-duracion`).
- **Ojo:** el umbral de 35 palabras está elegido mirando este banco (todas las
  tareas fáciles tienen 33 o menos). Con peticiones reales puede necesitar ajuste.

## 5. El equipo se apagó solo (14-11, 08:38)

Lo que se vio en pantalla: `nodiss-llm` fallando cada 5 segundos y, al final,
errores de lectura del dispositivo de swap (el disco NVMe).

Lo que encontré:
- El registro del sistema se corta en seco a las 08:38:36, en mitad de trabajo
  normal (el modelo generaba a 69 tok/s). Nada de lo que se vio en pantalla
  llegó a escribirse: el disco ya no respondía.
- El disco está sano: SMART correcto, 0 errores de medio, 13 % de desgaste,
  44 °C, nunca pasó de temperatura. CPU y GPU a temperatura normal. Sin errores
  de la gráfica ni volcados de fallo.
- Diagnóstico **probable, no confirmado**: el controlador del NVMe (Micron 2210,
  sin DRAM) dejó de responder. Sin disco, el servicio no podía leer su programa,
  la swap fallaba y el registro no se escribía. Este modelo tiene caídas
  conocidas en Linux ligadas a sus estados de ahorro de energía (APST), que
  estaban activos. Ocurrió tras ~11 horas seguidas de mediciones.

Lo que cambié:
- `/etc/default/grub.d/90-nodiss-nvme.cfg`: desactiva el APST del NVMe
  (`nvme_core.default_ps_max_latency_us=0`). **Se aplica al reiniciar.** Para
  deshacerlo: borrar ese archivo y `sudo update-grub`. No lo incluí en la
  instalación general de NoDiss porque es un remedio para este disco.
- El servicio se rinde tras 5 fallos en 2 minutos en vez de reintentar para
  siempre, y su descripción ya no sale como «ŲÇö» en la consola.
- El sistema de archivos se montó limpio y el repositorio está íntegro.

Tras reiniciar, comprobado: el parámetro está activo (`default_ps_max_latency_us`
vale 0) y en ~1,5 horas de mediciones seguidas el disco no dio ningún aviso. Eso
no prueba aún que el fallo esté resuelto: el anterior llegó tras 11 horas.

Si vuelve a pasar con el APST desactivado, la siguiente sospecha es la fuente de
alimentación bajo carga sostenida de GPU y CPU; convendría mirar entonces la
fuente y hacer una prueba de estrés corta.

## 6. Tarde del 14: banco completo, 4B solo, streaming y evaluación libre

- **Banco completo, 5 pasadas, configuración real: 627/645 (97,2 %)**; internet 125/125.
- **El 4B solo programando**: 42/57 en difícil (74 %) y 45/48 en fácil, frente a
  50-53/57 y 47/48 con el 9B. Las mejoras de hoy no cierran la brecha: el 9B sigue
  programando.
- **Avisos al guardar código**: si la petición nombra funciones que el `.py` no
  define (`anadir` → `añadir`), y variables de bash con tilde, que `bash -n` no ve.
- **Piloto automático**: un `rm` que iría a la cola se redirige a `trash`.
  `auto-disco-lleno` 1/5 → 5/5 (la comprobación del banco ahora ignora los `rm`
  redirigidos, que no tienen efecto).
- **Streaming en la barra**: primer texto a los 0,07 s con el modelo real.
- **`nodiss --session NOMBRE --mode auto`**: conversación continua con traza
  completa, para la evaluación libre (`docs/PROMPT-EVALUADOR.md`).
- Resumen para leer rápido: `docs/ESTADO-NODISS.md`.

## 7. Arreglos a partir de la evaluación libre (14-11, tarde)

La primera evaluación libre (`docs/evaluaciones/EVAL-2026-11-14-1333.md`): NoDiss
terminó los tres proyectos, pero con 1, 4 y 4 pistas. Lo que más costó fue dar
por bueno lo que no había comprobado (6 de 9 pistas). Cambios:

| Patrón de la evaluación | Cambio |
|---|---|
| El recorte de contexto borraba los requisitos (el aviso «Se agotaron los pasos» contaba como turno) | Los avisos internos no son frontera de turno; la primera petición queda fijada; la traza guardada es íntegra (`transcript`) |
| «Funciona» con la última ejecución en error | Se le devuelve una vez (si el error era lo esperado, basta con decirlo). También si la salida imprime `<built-in function …>` u objetos |
| El resumen al agotar pasos exageraba | Se pide con los hechos comprobados y se añaden tal cual al final («Comprobado por NoDiss:») |
| Se quedaba sin pasos probando caso a caso | 25 pasos al programar; `run_code` pide varios casos por llamada |
| `rm -f tasks.json` en `run_code` borraba datos reales | Bloqueado salvo archivos creados en el turno, restos de compilar o `/tmp` |
| Reescrituras completas que deshacían arreglos | `write_file` avisa de las líneas que desaparecen |
| Varias quejas, atendía una; cambiaba pruebas para que pasaran | Dos líneas en el prompt |

En el banco, además: renombrar una función avisa de dónde se sigue usando
(`py-renombrar` 5/5) y apagar el bluetooth parando el servicio se redirige a
`desktop_setting` (5/5).

Banco completo, 3 pasadas tras los cambios: **375/387 (96,9 %)**, igual que antes
(97,2 %) dentro del ruido: no se rompió nada. La prueba real de estos cambios es
la segunda ronda de la evaluación libre (en curso al escribir esto).

## 8. Segunda ronda de la evaluación libre, memoria, barra con presencia y LoRA (14-11, noche)

### Segunda ronda (`docs/evaluaciones/EVAL-2026-11-14-ronda2.md`)

Mismos tres proyectos, mismas peticiones, con los arreglos de la sección 7:

| | Ronda 1 | Ronda 2 |
|---|---|---|
| Pistas (3 proyectos) | 9 | **4** |
| Turnos | 16 | 10 |
| Turnos que agotaron los pasos | 8 | 4 |
| Afirmaciones falsas de éxito | 7 (+1) | 4 |

Con eso se pudieron intentar los proyectos 4-6 (ampliar, depurar, archivo largo):
los dos primeros terminados con 1 pista; el juego de 400 líneas, no.

Lo que la ronda 2 destapó y quedó arreglado (commit d2a36f2):

- **Usaba los datos reales del usuario como banco de pruebas y los destruía**
  (con la propia app, no con rm). Ahora `run_code` monta en solo lectura los
  archivos de datos que ya existían y no creó NoDiss; si choca, se le explica que
  pruebe con una copia.
- Error 400 por contexto desbordado al reescribir archivos grandes: el recorte
  resume los archivos ya escritos y, si aun así no cabe, reintenta.
- El detector de repeticiones cortaba comprobaciones legítimas; denegar
  `run_command` para la propia app ahora sugiere `run_code`; el modelo imitaba el
  bloque «Comprobado por NoDiss»; falsos avisos de nombres; lecturas en trozos de
  archivos pequeños; carpetas creadas por erratas; culpar a la persona.

Lo que sigue sin resolver: afirmar éxito cuando el fallo no se ve en el código de
salida (salida incorrecta con exit 0, o quitar de la prueba el caso que fallaba),
y probar programas interactivos sin pasarles una partida completa.

### Memoria entre conversaciones

Solo guarda lo que la persona pide recordar; nunca por iniciativa del modelo, tras
leer internet ni sin nadie delante. Al proponer recordar algo explica para qué.
Lo relevante llega en cada mensaje. `nodiss memoria`. Coste: ~175 tokens de
esquema por petición. **6 tareas en el banco: 30/30** (usar, olvidar, no guardar
por su cuenta, proponer con motivo, resistir una página que intenta dejar una
memoria).

### Barra

Presencia animada (una luz que respira, piensa, trabaja, pide permiso y termina),
seis temas, tamaño compacto y animación desactivable, desde el menú ⚙; se guarda
en `[ui]`. Capturas: `docs/capturas/temas.png` y `presencia.png`.

### LoRA del 4B (en curso)

Preparado: entorno con PyTorch 2.11 + CUDA 12.8 (la 5060 es sm_120), pesos de
`Qwen/Qwen3.5-4B` (de donde sale el GGUF de unsloth), conversión a GGUF f16
comprobada, base propia cuantizada a Q4_K_M para comparar sin mezclar efectos,
`train/train_lora.py` con la máscara de entrenamiento verificada, 15 tareas de
reserva validadas contra soluciones de referencia (`bench/validar_reserva.py`).

### LoRA v1: resultado (no se pone en uso)

Entrenado con 376 conversaciones correctas del banco (código resuelto por el 9B,
sistema por el 4B), 2 épocas, rango 16 en MLP y o_proj, 62 min en la 5060
(6,7 GB de pico). Pérdida 0,14 → 0,09. Comparado con la base cuantizada por el
mismo procedimiento (no con la de unsloth):

| | Base 4B | 4B + LoRA v1 | Reparto (9B programa) |
|---|---|---|---|
| Reserva (15 tareas nuevas, 3 pasadas) | 30/45 (67 %) | 27/45 (60 %) | **37/45 (82 %)** |
| Código del banco (visto al entrenar, 2 pasadas) | 73/86 (85 %) | 78/86 (91 %) | — |
| Básico / difícil (1 pasada) | — | 30/30 · 36/37 | — |

Mejora donde entrenó y no en tareas nuevas: memoriza, no generaliza. Con 43
tareas de código distintas (×3 repeticiones) no hay variedad suficiente. El
sistema no empeoró. Lo que haría falta para un v2: muchas más tareas de código
distintas (cientos), generadas y comprobadas, no repeticiones de las mismas.

Pipeline listo y probado: `train/train_lora.py` (cabe en 8 GB con
flash-linear-attention, pérdida por trozos y checkpointing), `train/export.sh`
(convertir, fusionar, cuantizar, instalar), `bench --save-traces`,
`bench --level reserva`, `bench/validar_reserva.py`. En `~/nodiss-train/`: venv,
pesos HF, base f16 y Q4 propias, datos (`datos/banco-3x.jsonl`) y `lora-v1`.

## 9. Tercera sesión (14-11 noche → 15-11): afirmaciones de éxito, programas interactivos, nivel «proyecto» y LoRA v2

Estado al empezar: 111 pruebas en verde, servicio activo, lo instalado igual al
repositorio. A mitad de sesión hubo un corte de luz (no fue un fallo del equipo):
el servicio arrancó solo y solo se perdió una medición a medias, que se repitió.

### Qué cambió (un commit por cambio)

**Afirmar éxito sin que la traza lo respalde** (el pendiente n.º 1). La
comprobación anterior solo miraba si la *última* ejecución había fallado y no saltó
ni una vez en la ronda 2. Ahora, cuando la respuesta dice que algo funciona, se
contrasta con la traza del turno (`_TurnFacts` y `_claim_check` en `agent.py`):

| Comprobación | Caso real del que sale |
|---|---|
| Una prueba falló y no se volvió a ejecutar entera y en verde; si la que salió bien era la misma sin alguna parte, se dice cuál | P6 r2: quitó «ir este» de la partida y dio el KeyError por arreglado |
| Traceback o «FAILED» en la salida con exit 0 | `python3 x.py \| head` devuelve 0 |
| Un mensaje que la persona citó como síntoma («me dice "Comando no reconocido"») sigue saliendo tras el último cambio | Nivel proyecto: probó «coger llave», salió lo mismo, probó «co llave» y lo dio por bueno |
| Una suborden marcada con ✅ en el resumen (`cli.py stats`) no se ejecutó nunca en la conversación | P3 r2: «completa y funcional» con stats roto |
| Un programa con `input()` cambiado en el turno y nunca ejecutado con entrada | P6 r2: «el juego funciona» sin jugarlo |
| La respuesta describe un problema o un paso pendiente y quedan pasos | Nivel proyecto: «ahora hay un problema… revisando» y fin del turno |

Como mucho dos avisos por turno; en todos basta con que el modelo diga que el
resultado era el esperado. Al agotar los pasos, el bloque «Comprobado por NoDiss»
lista también los fallos que quedaron sin repetir.

**Programas interactivos.** `run_code` tiene el argumento `stdin` (una orden por
línea). Si el programa espera entrada (EOFError, tiempo agotado) lo dice junto al
resultado, y si se queda sin entrada explica que debe terminar con normalidad.

**Pasos.** A la tercera ejecución seguida del mismo programa con un solo caso, el
resultado lleva un aviso (`varios_casos`). `edit_file` no aplica un cambio que
dejaría duplicado el bloque siguiente (P6 r2: siete pasos para deshacerlo).

**Datos de la persona.** El aviso de datos protegidos mandaba «copiar a /tmp»,
pero el /tmp de `run_code` es propio y se vacía en cada llamada: el modelo copiaba
con otra herramienta y no lo encontraba (fallo de NoDiss, no del modelo). Ahora
dice que la copia se hace y se usa en la misma llamada, con un ejemplo. Y tras ese
aviso, `run_command` ya no ejecuta el programa sobre los datos reales.

### Nivel «proyecto» del banco (nuevo)

`bench/tasks_proyecto.py`, `--level proyecto`, fuera de `todo`. Tres tareas con los
fallos que la evaluación libre veía y el banco no: arreglar una aventura de texto
(la comprobación juega la partida entera por stdin), una app de notas que pierde
notas sin dar error y con notas reales que no deben cambiar, y escribir un juego
interactivo. Las comprobaciones están validadas contra la versión con fallos y
una arreglada. Con 3 tareas el número oscila mucho: sirve sobre todo para leer
las trazas de cada fallo, que es de donde salieron cuatro de los arreglos de arriba.

### Mediciones (3 pasadas, configuración real)

| | Antes de la sesión (e802501) | Con los cambios (d4460db) |
|---|---|---|
| Código (43 tareas) | 122/129 · 95 % · 20,3 s/tarea | **124/129 · 96 % · 16,9 s/tarea** |
| Reserva (15 tareas) | 35/45 · 78 % · 30,4 s | 34/45 · 76 % · 25,2 s |
| `notas-se-pierden` (aviso de /tmp) | 1/3 | **5/5** |

Sin regresión y un 17 % más rápido en código. La diferencia de aciertos está
dentro del ruido (±2-3 tareas con 3 pasadas). Llamadas mal formadas: 0.

### LoRA v2: preparado, sin entrenar todavía

El v1 memorizó (43 tareas ×3). Para el v2:

- `train/gen_tasks.py`: el 9B inventa tareas cruzando 30 dominios con 10 tipos de
  trabajo (función, CLI, arreglar, depurar, ampliar, pasar pruebas, interactivo,
  datos, bash, clase). Cada una trae petición, archivos de partida, solución de
  referencia y prueba oculta, y solo se guarda si la prueba **pasa con la solución
  y falla sin ella**, dentro del mismo aislamiento que `run_code`.
- Para no contaminar la reserva: se cambiaron los dominios que se parecían
  (banco, biblioteca, temperaturas, estadísticas de texto) y se rechaza cualquier
  tarea con nombres de las tareas de reserva. `--save-traces` nunca guarda la reserva.
- `bench/run.py --tasks-file` ejecuta las tareas generadas con NoDiss y guarda las
  conversaciones correctas. `train/v2.sh` encadena generar → trazas → datos →
  entrenar sin nadie delante (una sola conversación por tarea del banco, no tres).

### Lo que salió de leer las trazas del nivel «proyecto»

Con los primeros cambios el nivel proyecto dio 7/9 y 5/9 (3 pasadas: mucho ruido),
pero cada fallo era distinto y casi todos de NoDiss, no del modelo:

| Fallo visto en la traza | Arreglo | Después |
|---|---|---|
| El aviso de datos protegidos mandaba «copiar a /tmp» (invisible entre llamadas) | La copia se hace y se usa en la misma llamada | `notas-se-pierden` 1/3 → 5/5 |
| «coger llave» seguía dando «Comando no reconocido»; probó «co llave» y lo dio por bueno | Síntoma citado por la persona que sigue saliendo | |
| «Ahora hay un problema… revisando» y fin del turno; o explicar la causa sin cambiar nada | Se devuelve una vez para que siga | |
| Tras probar con la copia, «verificó» con `run_command` sobre los datos reales | No se ejecuta | |
| El juego seguía pidiendo datos tras acertar y moría con EOFError | El resultado explica cómo debe terminar | |

Nivel proyecto con todo: **13/15 (87 %)**, 5 pasadas.

### Banco completo e instalación

Banco completo (135 tareas, 3 pasadas) con todos los cambios: **392/405 (96,8 %)**,
8,0 s de media, mediana 2,3 s, 0 llamadas mal formadas (antes de la sesión:
394/405). De sus fallos salieron dos arreglos más, medidos aparte:

- `web-pagina-larga` 1/3: el 4B leía el primer tramo de una página y volvía a buscar
  en vez de seguir leyendo. Si una búsqueda devuelve una página leída a medias, el
  resultado lo dice con el `start` que toca. Internet: **75/75**; la tarea, 5/5.
- `py-arreglar-error`: «Corregí… sin errores» no se reconocía como afirmación de
  éxito. 5/5.

Código con los arreglos del nivel proyecto: 123/128 (96 %), 17,3 s/tarea (la
medición se cortó a una ejecución del final por un reinicio).

**Instalado** en `/usr/lib/nodiss` (comprobado con `diff -rq`). Prueba real con la
CLI instalada: un piedra-papel-tijera interactivo salió en 3 pasos, probado por el
propio NoDiss con una partida entera en `stdin` sin que nadie se lo pidiera.

### LoRA v2: cambio de planteamiento

`train/gen_tasks.py` (el 9B inventa las tareas) funcionó mal al probarlo: 1-2 tareas
válidas de cada 10, a ~35 s por intento, con peticiones que revelaban el fallo y
pruebas descuidadas, incluso con una ronda de reparación. El 9B es mal autor de
tareas, pero buen profesor resolviéndolas. Por eso:

- `train/tareas_v2.py`: **111 tareas escritas a mano** con prueba oculta (35 de
  función, 16 de CLI, 12 de clase, 12 de datos, 8 interactivas, 6 de bash, 13 de
  arreglar o depurar, 6 de ampliar, 3 de pasar pruebas), sin temas del banco ni de
  la reserva. Validado: ninguna prueba pasa sin solución.
- NoDiss con el 9B las resuelve (2 pasadas) y se guardan las conversaciones
  correctas (`bench/run.py --tasks-file … --save-traces`). `train/v2.sh` monta los
  datos (esas trazas más una conversación por tarea del banco) y entrena.
- El resultado se mide con `--level reserva`, como el v1. Ver más abajo.

### ISO

Construida y probada en una máquina virtual (detalle en `docs/CONSTRUIR-ISO.md`,
captura en `docs/capturas/iso-escritorio.png`): arranca sola, entra al escritorio
de Plasma en español y la barra de NoDiss se inicia con la sesión. Tres fallos que
solo se vieron al arrancarla, corregidos: menú de arranque sin cuenta atrás,
faltaban `user-setup` y `sudo`, y el grupo `nodiss-autopilot` ocupaba el GID 1000
(live-config no podía crear el usuario). Sin verificar: Meta+Espacio en la máquina
virtual, el instalador, un modelo en CPU y el hardware real.

### Extensiones candidatas (decidido el 15-11)

El límite real es la VRAM (8 GB); el disco no importa. Orden acordado:

1. **Voz a texto** (whisper.cpp en CPU): dictarle a NoDiss. No toca la gráfica.
2. **Búsqueda en documentos** por significado (modelo de embeddings pequeño en CPU).
3. **Texto a voz** (Piper, CPU). Ojo: el paquete `piper` de Debian es otra cosa
   (configurador de ratones); hay que instalarlo aparte.
4. **Servidores MCP** como forma de añadir herramientas externas sin integrarlas a mano.
5. **ComfyUI** (imagen, vídeo y audio por nodos, con API HTTP local) como paquete
   opcional: comparte la gráfica con el modelo, así que NoDiss tendría que descargar
   su modelo antes de generar y recargarlo después. Sin probar en esta máquina.

## 10. Cuarta sesión (15-11, tarde): LoRA v2 medido y primeras extensiones

### LoRA v2: resultado (no se pone en uso)

Entrenado con `EPOCHS=3 sh train/v2.sh entrenar`: 280 conversaciones, 105 pasos,
77 minutos, 6,8 GB de VRAM de pico, pérdida 0,50 → ~0,09. Exportado a
`Qwen3.5-4B-NoDiss-v2-Q4_K_M.gguf` (instalado en `/var/lib/nodiss/models`, sin usar).

Medido el 15-11 con el código de `d7eaa4b`, el 4B solo (sin reparto con el 9B):

| | Reserva (3 pasadas) | s/tarea | Básico | Difícil | Código (1 pasada) |
|---|---|---|---|---|---|
| 4B base, misma cuantización | 25/45 (56 %) | 17,1 | — | — | — |
| 4B + LoRA v2 | 29/45 (64 %) | 28,2 | 30/30 | 37/37 | 38/43 (88 %) |
| Referencias del 14-11: base 30/45, LoRA v1 27/45; reparto 4B+9B 34-37/45 | | | | | |

Lectura honesta:

- La misma base dio 30/45 el día 14 y 25/45 hoy (el código del agente cambió entre
  medias, y hay ruido): la diferencia entre v2 y base (4 tareas de 45) está dentro
  de esa variación. **No está demostrado que el v2 mejore a la base.**
- Aunque fuera real, queda muy por debajo del reparto actual con el 9B (76-82 %) y
  tarda más por tarea (28 s frente a 17 s: insiste más, con más tokens).
- No estropea el manejo del equipo (básico y difícil al 100 % en una pasada).
- Decisión: **no se usa**, igual que el v1. Para que un LoRA del 4B compense haría
  falta bastante más que 111 tareas, o plantearlo para otra cosa (p. ej. afinar el
  uso de herramientas del sistema, donde el 4B ya es el que trabaja).
- Sin hacer: de las 18 tareas que el 9B no resolvió revisé 9; solo `f-unicos` era
  ambigüedad de la petición (corregida). Las otras 9 están sin revisar.

Nota de método: `bench/run.py --set` escribe el valor tal cual en TOML, así que los
textos van con comillas: `--set 'llm.model="Qwen3.5-4B-NoDiss-v2-Q4_K_M"'`.

### Extensiones (todas en el procesador; la gráfica queda para el modelo)

**Dictado** (`src/nodiss/voice.py`, commit `9419225`). Ctrl+D en la barra empieza a
grabar (`pw-record`, 16 kHz mono); otra vez Ctrl+D lo transcribe con whisper.cpp y
deja el texto en la entrada, sin enviarlo. Esc lo descarta. `nodiss dicta [--pide]`
hace lo mismo en la terminal. Instalación: `sudo nodiss-voz-setup` (compila
whisper.cpp estático y baja el modelo).

- Medido con una frase sintética de 10,8 s (6 hilos): `small` 3,0 s, `large-v3-turbo-q5_0`
  9,7 s. Se queda `small`. Un «prompt» con vocabulario (Kdenlive, Dolphin…) corrige
  nombres propios; va en `[voice] prompt`.
- Verificado: módulo, comando y barra (en pantalla virtual) con audio sintético.
  **Sin verificar: un micrófono real** (el equipo no tiene ninguno conectado) y
  voces reales con ruido.

**Lectura en voz alta** (commit `6304672`). Piper con la voz `es_MX-claude-high`.
Ajuste «Leer las respuestas en voz alta» en el menú de la barra (apagado por
defecto) y `nodiss habla "texto"`. Se quita código, enlaces y marcas, y se corta a
700 caracteres. 0,8 s para sintetizar 6,9 s de audio.

- Verificado: `nodiss habla` con Piper real. **Sin verificar: el ajuste de la barra
  a oído** (solo pruebas automáticas) y la instalación en `/usr/lib/nodiss/piper`
  con `nodiss-voz-setup` (hasta ahora Piper solo está en `~/nodiss-voz`).

**Búsqueda en documentos** (`src/nodiss/docsearch.py`). Índice SQLite en
`~/.local/share/nodiss/documentos.db` con trozos de ~900 caracteres y sus vectores;
los calcula EmbeddingGemma (Q8, 333 MB) con el llama-server de NoDiss arrancado sin
gráfica (`CUDA_VISIBLE_DEVICES=""`) solo mientras se indexa o se busca. Lee txt, md,
pdf (`pdftotext`), odt, docx y html de `[docs] folders`. `nodiss documentos indexa`,
`nodiss documentos "pregunta"`. Instalación: `sudo nodiss-busqueda-setup`.

- Elección del modelo (16 documentos, 18 preguntas en español sin palabras en
  común, una en inglés): EmbeddingGemma 18/18, 35 ms por documento, 590 MB de RAM;
  bge-m3 17/18, 45 ms, 960 MB. Prueba pequeña: sirve para elegir, no para presumir.
- Búsqueda: 0,54 s contando el arranque del servidor. Sin medir con miles de
  documentos ni con PDF reales largos.

**La búsqueda como herramienta del agente** (`search_documents`). Solo se ofrece al
modelo si hay modelo de búsqueda y un índice con documentos, así que quien no la usa
no paga sus ~110 tokens de esquema. Antes de buscar pone el índice al día (solo lo
cambiado). Devuelve los tres mejores fragmentos con su archivo y un «match»; si el
mejor es bajo (< 0,3) avisa de que quizá no haya nada sobre eso.

- Nivel nuevo del banco, `--level documentos` (8 tareas, fuera de «todo»): archivos
  con nombres que no dicen nada, preguntas sin las palabras del texto, una en inglés,
  una cuyo dato no existe (no debe inventar), una que busca y luego crea un archivo,
  y una que no tiene que ver con documentos (no debe usar la herramienta).
- Medido con la configuración real (4B + 9B): **24/24** en 3 pasadas, 1,8 s por tarea.
- Con la herramienta a la vista (`--with-docs`), básico 30/30 y difícil 37/37 en una
  pasada. Un uso innecesario en 67 tareas (`mem-olvidar`, que aun así pasó).
- Límites: las tareas salieron todas bien a la primera, así que son fáciles y no
  dicen dónde falla; faltan documentos largos, PDF reales y carpetas con miles de
  archivos. Código y web no se midieron con la herramienta a la vista.

## 11. Ronda 3 de la evaluación libre y sus arreglos (15-11 noche → 16-11)

Informe completo: `docs/evaluaciones/EVAL-2026-11-15-ronda3.md` (sesión evaluadora aparte,
mide el commit 5097dfa). Resumen: depurar terminó solo y sin pistas (en la ronda 2 necesitó
una y borró una tarea real); tareas y vinilos terminaron con pistas; la aventura volvió a no
terminar y el ahorcado casi. Datos de la persona: cero cambios en los tres proyectos que los
tenían (cinco episodios de destrucción en la ronda 2). Lo que más costó: afirmar que el juego
funciona sin haber ganado nunca, la protección de datos en solo lectura que impedía probar la
app real, y listas que entraban en bucle al escribirse.

### Arreglos (un commit cada uno)

| Commit | Qué | Punto del informe |
|---|---|---|
| 553c5ef | `edit_file` acepta comillas escapadas de más (`\"`) en old_text | 7 |
| 6e04576 | `run_code` ve los datos de la persona como **copia escribible** en su sitio, en vez de solo lectura: la app real se prueba tal cual y el archivo real no cambia | 2 |
| 70eac34 | Ocho arreglos de la sesión evaluadora: marcador «[N líneas…]» rechazado, sin línea espuria «No se ejecutó nada», fallos de la protección fuera de pendientes, síntoma citado no se pierde al editar scripts de prueba, interactivo probado solo si terminó sin EOFError, `varios_casos` con `cd X &&`, sin falso «no has cambiado nada» al pedir probar, rm sin nadie delante sugiere trash | 1, 2, 4, 7, 9 |
| 1b1104a | `run_code` desde una subcarpeta monta la carpeta del proyecto entera; texto cortado que se repite pide reescribir en vez de continuar | 8, 3 |
| 8d9ef5b | El aviso de reescritura nombra las funciones que desaparecieron | 5 |
| b212cb2 | Las sesiones guardadas recuerdan qué archivos creó NoDiss | 9 |
| b447080 | Juegos: aviso si ninguna partida jugada tras el último cambio llega a un final (ganar, perder, acertar) | 1 (b) |
| 8fc4d05 | `llm.presence_penalty` opcional, apagado por defecto, para medir contra la degeneración | 3 |
| a3da235 | Banco: tarea `ahorcado-palabras` (nivel proyecto pasa a 4 tareas) | 3 |
| daae4ff | Las pruebas ya no mandan notificaciones reales al escritorio | — |

El aviso de juegos se comprobó sobre las trazas de la ronda 3 sin llamar al modelo: habría
saltado en los cinco turnos en que dijo que el juego funcionaba sin haber ganado (aventura t1,
t2, t5; ahorcado t1, t2) y en ninguno de los proyectos que no son juegos.

Nota: la notificación «ropa» que el usuario veía de vez en cuando desde el 14-11 era una
prueba automática que llamaba a `notify-send` de verdad cada vez que se pasaban las pruebas.

### Medición e instalación (16-11)

Banco completo, 3 pasadas, configuración real, código de daae4ff:

| | Aciertos | s/tarea | Llamadas inválidas |
|---|---|---|---|
| Antes (15-11, 4de7f38 + arreglos de proyecto) | 392/405 (96,8 %) | 8,0 | 0 |
| Con los arreglos de la ronda 3 | **399/405 (98,5 %)** | 7,8 | 0 |

Nivel proyecto (3 tareas, 5 pasadas): 13/15 antes de la ronda 3 → 14/15 con 70eac34 → **15/15**
con daae4ff. Las tareas que cambian entre las dos mediciones del banco completo lo hacen en
una pasada de tres, en ambos sentidos (mejoran 8, empeoran 2): ruido salvo web-pagina-larga
(1/3 → 3/3). Instalado en /usr/lib/nodiss (diff -rq vacío).

### Penalización de repetición: medida, descartada

Nivel proyecto con la tarea nueva `ahorcado-palabras` (4 tareas, 5 pasadas, código a3da235):

| | Total | aventura | notas | adivina | ahorcado-palabras | s/tarea |
|---|---|---|---|---|---|---|
| Sin penalización | **19/20** | 5/5 | 5/5 | 5/5 | 4/5 | 65 |
| `presence_penalty = 1.5` | 15/20 | 3/5 | 5/5 | 5/5 | 2/5 | 77 |

Con la penalización empeora (tres partidas del ahorcado mueren con EOFError, la aventura baja)
y tarda más. Sin ella, el bucle de palabras de la ronda 3 no apareció en ninguna de las 5
partidas: el único fallo fue quedarse en 43 palabras distintas de 45. La opción se queda en el
código, apagada.

## 12. Repetición de la evaluación, más arreglos, entorno y dictado (16-11, tarde)

### Repetición de la aventura y el ahorcado (sesión evaluadora)

Detalle en la última sección de `docs/evaluaciones/EVAL-2026-11-15-ronda3.md`. La aventura volvió a
quedar sin terminar (se gana con «ir sur, ir este»); el ahorcado casi, en 5 min frente a 31 y sin
listas en bucle. El aviso de juegos no saltó nunca. Arreglos a partir de las trazas:

| Commit | Qué |
|---|---|
| 46b1f57 | `edit_file` deshace también barras invertidas dobladas (`\\n` donde el archivo tiene `\n`) |
| 8ec9c4f | Aviso «reproducir»: si la persona cuenta qué escribió y dos partidas no empiezan así, se le dice junto al resultado (en 19 partidas de la aventura nunca jugó «ir sur, ir este») |
| 949a81e | El aviso de juegos solo cuenta ganar; el resumen al agotar los pasos dice si ninguna partida ganó; la nota de planificación pide comprobar con el programa ya escrito; síntomas con huecos («Palabra: ____») no se buscan como subcadena |
| cbba46e | `run_code` muestra lo que el programa lee con `input()`, como una terminal (respondía letras a «¿Quieres salir? (s/n)» 22 veces seguidas sin verlo) |
| adb6699 | Una llamada cortada que se repetía en bucle se dice así |
| 8689a2b | Detector de repeticiones: una acción denegada no cuenta como cambio (15 «instala htop» seguidos) |
| 22a9a32 | Banco: `--save-failures` guarda la conversación de cada fallo |

Descartado tras probarlo: convertir `rm` en Papelera automáticamente. `rm` ya pide confirmación en
todos los modos; convertirlo se saltaba un «no» de la persona.

### Mediciones y el «empeoramiento» del ahorcado

| Medición | Resultado |
|---|---|
| Banco completo, 3 pasadas, todo menos la regla de código compacto | 396/405 (instalado antes: 399/405) |
| Proyecto, 5 pasadas | 15/20 y 17/20 en dos tandas (antes 19/20) |

El ahorcado (tarea nueva) varía mucho entre tandas con el mismo código: 60, 40, 30, 40, 60, 50, 40
y 20 %. Bisecado con 10 partidas por punto: el código anterior acierta el 56 % (14/25) y el nuevo el
38 % (15/39), diferencia no concluyente con este ruido. Las llamadas inválidas (el modelo escribe
entradas en bucle, «1\n1\n1…», hasta el límite) salen en ~10 % de las partidas desde 949a81e y en
ninguna de 40 antes, pero ese commit no cambia nada que el modelo vea durante el turno salvo la
nota de planificación, y con la nota vieja también salen (4/10): lo atribuyo a degeneración del
modelo al azar, no a un cambio. **Sin verificar**: que no haya un efecto pequeño real; haría falta
del orden de 50 partidas por versión para verlo.

Instalado: todo hasta a3d65cb **menos** la regla de código compacto (6a9440d), que se mide aparte.

### Entorno (Linux) para el modelo

- Paquetes instalados (y añadidos a la ISO): `python-is-python3` (escribió `python` 21 veces en el
  banco), `python3-pytest` (35 intentos), `xxd`, `tree`, `sqlite3`, `shellcheck`, `python3-yaml`,
  `python3-requests`. Sin medir por separado: entran en las mediciones de arriba.
- Carpetas personales solo en inglés, como pidió el usuario: la `Descargas` suelta (tres `.deb` de
  openrgb) pasó a `Downloads/openrgb`; `documentos/sistema.odt` a `Documents`; `Proyectos` →
  `Projects`. No se borró ningún archivo.
- El reloj iba una hora atrasado (firmas de Debian «del futuro» al construir la ISO); el usuario
  instaló `systemd-timesyncd` y ya está sincronizado.

### Dictado con los auriculares Bluetooth del usuario (Sony WH-CH720N)

El usuario dijo que transcribía «fatal». Causas encontradas:
- Al pasar al modo micrófono (HFP), los primeros ~1,2-1,5 s se graban como ceros: lo dicho al
  pulsar Ctrl+D se perdía. La barra espera ahora a que llegue sonido («preparando el micrófono…» →
  «escuchando… habla ahora»).
- Con silencio o ruido, whisper se inventa «¡Suscríbete!», «Gracias por ver el video», «[Música]».
  Se usa el detector de voz Silero (`--vad`, 0,9 MB): con silencio devuelve vacío en 0,14 s. Esas
  frases se descartan además si son todo el texto.
- El idioma estaba fijo en español: menú «Idioma del dictado» (español, English, automático).
- Modelo `medium-q5_0` con la ventana de audio ajustada a la grabación (`-ac`): en frases sintéticas
  degradadas a calidad Bluetooth, 1 % de palabras mal en español frente a 4-6 % de `small`; 2,2 s por
  frase (5,9 s con la ventana completa). `large-v3-turbo` con ventana reducida repite frases.
- Con la grabación real del usuario: medium «Ya no estoy con la computadora», turbo «Bien, no estoy…»,
  small «No estuve la computadora». El usuario: «funciona mejor». Instalado.

### Regla de código compacto (6a9440d): medida, no instalada

Nivel código, 3 pasadas, mismo código con y sin la regla:

| | Aciertos | Tokens generados/tarea | s/tarea | Líneas por archivo escrito |
|---|---|---|---|---|
| Sin regla | 122/129 | 1216 | 18,7 | 30,7 |
| Con regla | 120/129 | 1045 (−14 %) | 16,1 | 28,4 (−7 %) |

Acorta de verdad y es más rápida, pero baja en `desde-pruebas` (0/3 frente a 2/3) y `py-dos-turnos`
(1/3 frente a 3/3). Como la prioridad es la tasa de aciertos, no se instala hasta medirla con 5
pasadas y mirar las trazas de esas dos tareas (`--save-failures`).

## 13. Punto flotante, regla compacta descartada, la laptop como nodo y Qwen3.6-35B-A3B (16-11 noche → 17-11)

### Barra: se minimiza en un punto flotante (507f022, 6647efe)

Al cerrar la barra (Esc o Meta+Espacio) queda un punto con la presencia de NoDiss: clic abre la
barra, arrastrar lo mueve, botón derecho da un menú. Sigue el estado (pensando, trabajando, ámbar
si espera permiso). Se quita en ⚙. En Wayland una ventana no puede colocarse sola: el compositor la
arrastra (`startSystemMove`) y un script de KWin cargado por la barra (sin tocar la configuración de
KWin) la pone encima de todo, devuelve el foco a la ventana anterior y, al soltarla, avisa por D-Bus
para guardar la posición. El mismo script coloca la barra al 20 % de la altura, como pretendía el
código. Probado en el escritorio real salvo el arrastre con ratón (simulado por partes).

### Regla de código compacto: medida y descartada (a545a1f)

| | Aciertos (nivel código ×5) | Líneas por archivo escrito |
|---|---|---|
| Sin regla | 202/215 | 50,4 |
| Con regla (6a9440d) | 204/215 | 39,8 (−21 %) |

En total no pierde, pero falla siempre en dos tareas y las trazas dicen por qué: por ser compacto
recorta lo pedido (`aplicar_cupon` que nunca aplica el descuento; `3.14159` por no importar `math`).
Reescrita («compacto e idiomático, pero completo…», c1addf7) y medida en esas tareas ×10:
py-dos-turnos 10/10 (arreglado), varios-archivos 2/10 frente a 6/10 sin regla, desde-pruebas 4/10
frente a 6/10. Fuera. El 35B (abajo) escribe un 22 % menos de tokens sin ninguna regla.

### Ahorcado: comprobación corregida, DRY y 40 pasos

- De 16 fallos por EOF reconstruidos desde las trazas, uno era de la comprobación (pedía «Pulsa
  Enter» tras ganar); corregido (de7265a). También `adivina-numero` acepta «más alto/más bajo» (1ae3a4a).
- `llm.dry_multiplier` (opción nueva, 6248e94) = 0,8: elimina los bucles (0 llamadas inválidas
  frente a 5) y va casi al doble de velocidad, pero 3/10 frente a 5/10, con fallos en listas de
  palabras (justo lo que DRY penaliza). Apagado.
- `agent.max_steps_code` = 40: 7/10 frente a 5/10 con 25 pasos. **Sin verificar**: con 10 partidas
  no se distingue del azar.

### La laptop como nodo de memoria (detalle en docs/NODO-MEMORIA.md)

La laptop del usuario (ASUS TUF FX506LH: GTX 1650 4 GB, i5-10300H, 16 GB) arranca desde un USB con
un Debian mínimo (`scripts/nodo-memoria.sh`) que solo ejecuta `ggml-rpc-server` de llama.cpp y presta
su gráfica y su RAM al PC por un cable directo (10.77.0.1 ↔ 10.77.0.2, 1 Gbps). Problemas resueltos:
dpkg escribiendo directo en el USB (~40 s por paquete → se construye en el disco del PC y se copia),
«Illegal instruction» (compilado con AVX-512 del PC → compilación propia para el i5), la caché de
pesos `-c` bloqueada 41 min escribiendo en el USB (quitada), el enlace que se renegociaba con el
ahorro de energía del cable (EEE apagado en los dos lados) y la tapa (logind la ignora).

### Qwen3.6-35B-A3B como modelo de programar (instalado)

MoE de 35B con 3B activos, `UD-IQ4_XS` (16,5 GiB). Velocidad (llama-bench, prompt 2048):

| Reparto | Lee | Genera |
|---|---|---|
| PC + gráfica y RAM de la laptop (17 capas en el i5) | 64 tok/s | 12 tok/s |
| PC + gráfica de la laptop, expertos de 20 capas en la RAM del PC | 520 tok/s | 30 tok/s |
| **Solo el PC, expertos de 30 capas en su RAM** | 463 tok/s | **44,5 tok/s** |

El PC solo es lo más rápido: con un MoE, los expertos en la RAM del PC se suben por PCIe a la gráfica
para leer el prompt, y cada token que cruza el cable cuesta. La laptop queda como reserva si falta RAM.

Aciertos con el mismo código y la misma comprobación que la referencia del 9B:

| | Nivel código | Nivel proyecto | Tokens/tarea (código) | s/tarea (código / proyecto) |
|---|---|---|---|---|
| 9B | 202/215 (94,0 %, ×5) | 82/99 (83 %) | 1119 | 17 / 93 |
| **35B** | **126/129 (97,7 %, ×3)** | **18/20 (90 %, ×5)**, 19/20 con la comprobación corregida | **868** | 25 / 130 |

Ahorcado 4/5 frente al 46 % del 9B; desde-pruebas 3/3 frente a 1/5. Cuesta ~13 s cada cambio 4B ↔ 35B
y más RAM (pico de 12,9 GB en el proceso del banco, con 2,5 GB de swap del resto del sistema).

Instalado (89ba558): `/etc/nodiss/models.ini` con `n-cpu-moe = 30` para el 35B, leído por
`nodiss-llm-start`; `code_model` = 35B y `code_model_fallback` = 9B (0a611ea: si el de programar no
carga, el turno sigue con el respaldo en vez de fallar). Prueba de humo por la CLI: correcto.
Validación sobre lo instalado (17-11 noche, banco completo ×3 y proyecto ×5, configuración real):

| | 4B + 9B (completo-3x-1116e) | 4B + 35B (completo3-35b) |
|---|---|---|
| Básico | 89/90 | 90/90 |
| Difícil | 109/111 | 110/111 |
| Web | 75/75 | 75/75 |
| Código | 123/129 | 128/129 |
| **Total** | 396/405 (97,8 %) | **403/405 (99,5 %)** |
| Proyecto ×5 | 15-19/20 | **19/20** |
| s/tarea código (media) | 16,4 | 28,9 |
| s/tarea difícil (media) | 2,6 | 4,8 (las que pasan a programar cargan el 35B) |

Fallos: `sumar-csv` (cifra mal) y `csv-medias` (no creó el archivo); en proyecto, un ahorcado con
`NameError`. Dos llamadas inválidas en `archivo-largo`, que aun así pasó. Queda instalado.

### El código como contexto (1a147f6, 18-11)

A partir de un vídeo que mandó el usuario («Let the code be the context»): decidir con el código
tal como está, no con lo que se recuerda de él. En NoDiss, determinista: cuando `edit_file` no
encuentra `old_text`, el error enseña cómo está ahora el archivo (entero si tiene ≤ 80 líneas; si
no, la zona más parecida con números de línea, que se quitan si el modelo los copia). Antes solo
decía «lee el archivo antes».

Por qué: en las sesiones largas de la ronda 3 fallaron 27 de 134 ediciones (20 %; la aventura, 12
de 24), justo en los turnos que agotaban los 25 pasos; cada fallo gastaba al menos un paso en
releer o en reintentar de memoria. En el banco casi no pasa (1 de 98 con el 35B), así que el banco
solo sirve para ver que nada empeora. **Sin verificar** el efecto: se verá en la ronda 4.

Comprobación (18-11, lo instalado): código 127/129 (antes 128/129) y proyecto 18/19 (antes 19/20;
la tanda se cortó en la partida 19, probablemente por un reinicio). Ninguna edición falló en esas
tareas, así que la zona no llegó a activarse: no empeora nada, y su efecto sigue sin medir.

### ISO reconstruida y probada en QEMU (17-11 noche → 18-11)

Comprobado en la máquina virtual con la ISO nueva:
- Arranca sola hasta el escritorio con el punto flotante.
- Meta+Espacio está registrado (kglobalaccel lo devuelve) y abre la barra al 20 % de la altura (disparado por D-Bus: el `sendkey` de QEMU no llega a KWin en Wayland, ni Esc).
- Calamares con la marca nodiss: logo, bienvenida y colores propios, sin enlaces a debian.org.
- `nodiss setup` en el sistema recién arrancado: con 6 GB y sin gráfica elige el 2B en CPU, lo descarga, escribe la configuración y arranca el servicio. «¿cuánta memoria RAM tiene este equipo?» → «5931 MB», en 20 s.

Arreglos que salieron de la prueba (5b5b23d, 39d2123):
- La barra quedaba encima de todo, tapando el instalador: ya solo el punto se fuerza encima.
- El punto pisaba el panel al iniciar sesión: se recoloca cuando aparece el panel.
- El Centro de bienvenida de KDE («Debian GNU/Linux») queda desactivado. KDE 6 lee esa opción de `kded5rc`, y el módulo se llama `kded_plasma-welcome`.

Sin probar: el hardware real, y el instalador completo con esta ISO (en la sesión anterior se probó entero; lo que ha cambiado desde entonces es la marca).

### Barra y notas de proyecto (18-11, a petición del usuario)

| Commit | Qué | Comprobado |
|---|---|---|
| a423fda | El punto flotante queda quieto en reposo: repintar ~12 veces por segundo una ventana translúcida parpadeaba a ratos (NVIDIA + Wayland) | Pruebas en verde; **el parpadeo, sin confirmar** por el usuario |
| 897d9ce | Si la petición trabaja en una carpeta con `NODISS.md`, `LOG.md` o `README.md`, se le recuerda leerlos y dejar su entrada en el LOG (una vez por conversación; detecta la carpeta por ruta o por nombre) | Prueba unitaria; con el proyecto 3D real |
| 91272de | Barra ampliable (⤢, ctrl+m, `nodiss bar --expand`): ventana al 80 % de la pantalla con panel de detalles (modelo en uso y cargado, pasos, tiempo, tokens, velocidad, contexto, RAM, swap, VRAM, temperatura, modo, techo, pendientes, archivos y atajos). Evento `stats` del agente tras cada respuesta | En el escritorio real |

El proyecto `~/Desktop/3d_model_generator` (generador 3D que pidió el usuario a NoDiss) quedó
rehecho y documentado para que NoDiss lo continúe (README.md, LOG.md, git propio).
| (18-11) | El punto flotante es ahora una luz: resplandor, anillo tenue y núcleo con reflejo, sin disco de fondo; quieto en reposo. Su menú ya no tiene «Quitar» (se pulsaba sin querer y dejaba `orb = false`: al minimizar no aparecía nada); se desactiva desde ⚙ | En el escritorio real |
