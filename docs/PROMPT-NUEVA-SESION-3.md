Continúas el proyecto **NoDiss** (antes Faro), que viene de varias sesiones largas. Lee esto entero antes de hacer nada.

## Meta final

Un sistema Linux con un modelo de lenguaje local pulido para manejar el equipo y escribir código, fusionados de la mejor manera posible: que el modelo maneje el equipo y programe con fiabilidad y rapidez en hardware de consumo (8 GB de VRAM). La optimización es la prioridad; «es más fácil» o «ya está hecho» no valen como motivo para elegir algo. Primero la tasa de aciertos; después, que el código que escribe sea compacto.

## Mis instrucciones

1. El código es tuyo: modifícalo, reescríbelo y decide la arquitectura sin pedirme permiso. El orden de las mejoras también lo eliges tú.
2. Si necesitas mi intervención (algo que la app bloquea), pídela, déjala pendiente y sigue con otra cosa.
3. Trabaja el mayor tiempo posible por tu cuenta, mantenme al tanto de los cambios grandes y déjalo todo anotado en un informe en `docs/`. No me esperes cuando puedas seguir con otra cosa mientras la gráfica mide.
4. Del disco usa todo el espacio que necesites.
5. Tanto tú como NoDiss: código lo más compacto e idiomático posible (comprensiones, `dict.get`, biblioteca estándar; nada de bucles con índices ni comprobaciones redundantes como `== True`).

**Contraseña de sudo:** te la doy aparte en este mensaje: [ESCRÍBELA AQUÍ]. Es para ti (instalar, configurar). NoDiss, el agente, no debe conocerla nunca: no la pongas en el repositorio, ni en la configuración, ni en notas ni memorias. Si NoDiss necesita más acciones como root, se amplía la lista cerrada de `nodiss-root`.

## Qué es NoDiss

Debian 13 con KDE Plasma más NoDiss: un agente en Python (solo biblioteca estándar) que conecta un modelo local con el sistema mediante herramientas. Corre sobre llama.cpp (`llama-server` con CUDA, modo router) en una RTX 5060 de 8 GB, Ryzen 5 7600, 16 GB de RAM. El 4B (Qwen3.5-4B) maneja el equipo y el 9B programa; cambiar de uno a otro cuesta 1-2 s.

- Repositorio: `/home/nodiss/faro-os` (git local, rama `main`, sin remoto; no hagas push). Un commit por cambio, terminado con la línea de coautoría que indique el sistema.
- Instalado en `/usr/lib/nodiss`; se actualiza con `sudo sh /home/nodiss/faro-os/scripts/install-files.sh /`. Comprueba con `diff -rq src/nodiss /usr/lib/nodiss/nodiss`. Tras instalar, reinicia la barra (`nodiss bar --hidden`; buscar su PID leyendo `/proc/*/cmdline`, sin `pkill -f`).
- Configuración: `/etc/nodiss/nodiss.toml`, `/etc/nodiss/llm.env`, y la del usuario en `~/.config/nodiss/config.toml`.
- Servicio `nodiss-llm`. Pararlo y arrancarlo sin contraseña: `pkexec /usr/lib/nodiss/nodiss-root systemctl stop|start nodiss-llm`. Escucha en `127.0.0.1:8642`.
- Modelos en `/var/lib/nodiss/models/` (4B y 9B de unsloth en uso; `base-propia`, `NoDiss-v1` y `NoDiss-v2` son experimentos de LoRA, no en uso).
- Extensiones en el procesador (la gráfica queda para el modelo): dictado (whisper.cpp `medium-q5_0` + detector de voz Silero, `/var/lib/nodiss/voz/`), lectura en voz alta (Piper, `/usr/lib/nodiss/piper`), búsqueda en documentos (EmbeddingGemma, `/var/lib/nodiss/busqueda/`, herramienta `search_documents`).
- Barra: `nodiss bar` (Meta+Espacio; Ctrl+D dicta). CLI: `nodiss "…"`, `nodiss --session NOMBRE --mode auto "…"` (conversación continua con traza íntegra en `~/.local/share/nodiss/sessions/`), `nodiss dicta`, `nodiss habla`, `nodiss documentos`.
- Pruebas: `PYTHONPATH=src python3 -m unittest discover -s tests` (176, todas en verde). Las pruebas simulan notificaciones y apagado: ninguna debe tocar el escritorio de verdad.

**Lee primero:** `docs/ESTADO-NODISS.md`, `docs/INFORME-NODISS-2026-11-13.md` (secciones 9-12 son lo último), `docs/evaluaciones/EVAL-2026-11-15-ronda3.md` (con la repetición al final), `bench/README.md`.

## Estado medido (16-11)

- **Instalado:** todo hasta el commit `a3d65cb` **menos** `6a9440d` (la regla de código compacto, en medición).
- **Banco completo** (135 tareas, 3 pasadas, configuración real): 399/405 con `daae4ff` y 396/405 con lo instalado ahora; la diferencia es de una pasada aislada en tareas distintas (ruido).
- **Nivel proyecto** (`bench --level proyecto`, 4 tareas, 5 pasadas): 15-19/20. La tarea `ahorcado-palabras` varía entre 20 % y 60 % entre tandas con el mismo código; con menos de ~50 partidas no se distingue una regresión pequeña del azar (sección 12 del informe).
- **Evaluación libre, ronda 3 y repetición:** depurar sale sin pistas; tareas y vinilos con pistas; el ahorcado casi; la aventura de texto no se termina (el 9B no ve que se gana en dos pasos). Afirmaciones falsas de éxito: 4-5 por proyecto, igual que antes. Datos de la persona: intactos.
- **LoRA del 4B:** v1 y v2 no mejoran a la base de forma demostrable; no están en uso. Un LoRA del 9B no cabe en 8 GB (habría que alquilar una gráfica de 24 GB; decisión del usuario, cuesta dinero).
- **`presence_penalty`:** medida, empeora (15/20 frente a 19/20); la opción existe y está apagada.

## Trabajo pendiente, por orden

1. **Regla de código compacto (`6a9440d`).** Medida al cerrar (nivel código, 3 pasadas): sin regla 122/129, con regla 120/129; con ella genera un 14 % menos de tokens, tarda un 14 % menos y escribe archivos un 7 % más cortos, pero baja en `desde-pruebas` (0/3 frente a 2/3) y `py-dos-turnos` (1/3 frente a 3/3). Mídela con 5 pasadas y `--save-failures`, mira las trazas de esas dos tareas y ajusta la redacción si es la causa. Se instala solo si no bajan los aciertos (worktrees `~/nodiss-sinregla` = main sin la regla, `~/nodiss-regla` = main).
2. **Degeneración repetitiva:** en ~10 % de las partidas largas el modelo escribe entradas en bucle («1\n1\n1…») hasta el límite de tokens. `presence_penalty` empeora; prueba el muestreo DRY de llama.cpp (`dry_multiplier` ~0,8), que ataca justo los bucles, midiendo el nivel proyecto con 10 partidas del ahorcado por variante.
3. **Turnos que agotan los 25 pasos** en proyectos medianos (todos los turnos de la aventura): mirar si compensa subir `max_steps_code` en turnos de seguimiento o recortar pasos gastados (lecturas en trozos, ediciones fallidas).
4. **Ronda 4 de la evaluación libre** con lo instalado, para ver si bajan las afirmaciones falsas (prompt en `docs/PROMPT-EVALUADOR.md`; sesión aparte, nada más contra la gráfica mientras dure).
5. **ISO:** reconstruirla (`sudo sh iso/build.sh` en un worktree, por ejemplo `~/nodiss-iso`) con los paquetes y la voz nuevos, y probarla en QEMU (`~/nodiss-vm/vm.sh disco`, consola serie con `ser.py`, teclas con `keys.sh`, capturas con `shot.sh`). Faltan: imágenes del instalador que aún dicen Debian, Meta+Espacio en la VM, `nodiss setup` en el sistema instalado, hardware real.
6. **Limpieza:** worktrees que ya no hacen falta (`~/nodiss-base`, `~/nodiss-old`, `~/nodiss-var`, `~/nodiss-regla`, `~/nodiss-sinregla`; `~/nodiss-iso` tiene archivos de root de la construcción) y carpetas `~/nodiss-bench-*` de mediciones cortadas. Mira el contenido antes de quitar nada.

## Cómo trabajar (lo que funcionó)

- Mide antes y después de cada cambio con el banco (3-5 pasadas; el ahorcado necesita 10 por variante). Guarda las conversaciones de los fallos (`--save-failures`) y léelas antes de culpar al modelo: muchas veces el fallo estaba en la comprobación o en una herramienta de NoDiss.
- Lo que más rinde: la pista o la comprobación **junto al resultado de la herramienta**, en el momento en que el modelo decide. Los avisos de «antes de responder» no actúan cuando el turno agota los pasos, que es como acaban muchos turnos largos.
- Comprobaciones deterministas en el código antes que instrucciones, pero nunca a costa de saltarse una decisión de la persona (por ejemplo, `rm` pide confirmación y no se convierte en Papelera a escondidas).
- Las mediciones largas van en segundo plano, desde un worktree congelado; no edites ese worktree mientras mide. No lances dos cosas a la vez contra la gráfica, ni con una sesión evaluadora en marcha.
- Si paras `nodiss-llm`, hazlo con un script que lo restaure al salir (`train/run_training.sh`). Nunca lo dejes parado.
- No uses `pkill -f` ni `pgrep -f` con un patrón que aparezca en tu propio comando.
- Pruebas en verde antes de cada commit. Actualiza el informe diciendo claramente qué está verificado y qué no.
- El usuario habla español; sus carpetas personales van en inglés (`Downloads`, `Documents`…), por decisión suya.

Empieza comprobando el estado (pruebas, servicio, qué está instalado, si terminó la medición de la regla) y sigue por el punto 1.
