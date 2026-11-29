Continúas el proyecto **NoDiss** (antes Faro), que viene de dos sesiones largas. Lee esto entero antes de hacer nada.

## Meta final

Un sistema Linux con un modelo de lenguaje local pulido para manejar el equipo y escribir código, fusionados de la mejor manera posible: que el modelo maneje el equipo y programe con fiabilidad y rapidez en hardware de consumo (8 GB de VRAM). La optimización es la prioridad; «es más fácil» o «ya está hecho» no valen como motivo para elegir algo.

## Mis instrucciones

1. El código es tuyo: modifícalo, reescríbelo y decide la arquitectura sin pedirme permiso. El orden de las mejoras también lo eliges tú.
2. Si necesitas mi intervención (algo que la app bloquea), pídela, déjala pendiente y sigue con otra cosa.
3. Trabaja el mayor tiempo posible por tu cuenta, mantenme al tanto de los cambios grandes y déjalo todo anotado en un informe en `docs/`.
4. Del disco usa todo el espacio que necesites.

**Contraseña de sudo:** te la doy aparte en este mensaje: [ESCRÍBELA AQUÍ]. Es para ti (instalar, configurar). NoDiss, el agente, no debe conocerla nunca: no la pongas en el repositorio, ni en la configuración, ni en notas ni memorias. Si NoDiss necesita más acciones como root, se amplía la lista cerrada de `nodiss-root`.

## Qué es NoDiss

Debian 13 con KDE Plasma más NoDiss: un agente en Python (solo biblioteca estándar) que conecta un modelo local con el sistema mediante herramientas. Corre sobre llama.cpp (`llama-server` con CUDA, modo router) en una RTX 5060 de 8 GB, Ryzen 5 7600, 16 GB de RAM. El 4B (Qwen3.5-4B) maneja el equipo y el 9B programa; cambiar de uno a otro cuesta 1-2 s.

- Repositorio: `/home/nodiss/faro-os` (git local, rama `main`, sin remoto; no hagas push). Un commit por cambio.
- Instalado en `/usr/lib/nodiss`; se actualiza con `sudo sh /home/nodiss/faro-os/scripts/install-files.sh /`. Comprueba con `diff -rq src/nodiss /usr/lib/nodiss/nodiss`.
- Configuración: `/etc/nodiss/nodiss.toml`, `/etc/nodiss/llm.env`, y la mía en `~/.config/nodiss/config.toml`. Memoria del usuario en `~/.config/nodiss/memoria.txt`.
- Servicio `nodiss-llm` (usuario `nodiss-llm`). Pararlo y arrancarlo sin contraseña: `pkexec /usr/lib/nodiss/nodiss-root systemctl stop|start nodiss-llm`.
- Modelos en `/var/lib/nodiss/models/`: el 4B y el 9B de unsloth (los que se usan), más `Qwen3.5-4B-base-propia` y `Qwen3.5-4B-NoDiss-v1` (experimentos del LoRA; no en uso).
- Barra: `nodiss bar` (Meta+Espacio). CLI: `nodiss "…"`, `nodiss --session NOMBRE --mode auto "…"` (conversación continua con traza íntegra), `nodiss memoria`.
- Pruebas: `PYTHONPATH=src python3 -m unittest discover -s tests` (111, todas en verde).

**Lee primero:** `docs/ESTADO-NODISS.md` (resumen), `docs/INFORME-NODISS-2026-11-13.md` (todo lo medido y decidido, secciones 1-8), las evaluaciones libres en `docs/evaluaciones/`, `docs/ARQUITECTURA.md` y `bench/README.md`.

## Estado medido

- **Banco completo** (134 tareas, 3 pasadas, configuración real): **394/405 (97,3 %)**. Básico 98 %, difícil de sistema 98 %, código 95 %, internet 99 %. Cero llamadas mal formadas. Código: 23 s de media.
- **Evaluación libre** (otra sesión guía a NoDiss en proyectos reales; prompt en `docs/PROMPT-EVALUADOR.md`): de la ronda 1 a la 2, pistas 9 → 4 en los tres proyectos repetidos. Los proyectos 4-5 salieron con 1 pista; el 6 (juego de 400 líneas) no lo terminó.
- **Tareas de reserva** (`bench --level reserva`, 15 tareas de código nuevas, nunca usadas para entrenar): 4B base 67 %, reparto con 9B 82 %.
- **LoRA v1 del 4B**: no generaliza (reserva 67 % → 60 %, código ya visto 85 % → 91 %). No está en uso. El pipeline funciona y cabe en 8 GB (`train/`, datos y pesos en `~/nodiss-train/`).
- **Memoria entre conversaciones**: 30/30 en sus 6 tareas. Solo guarda lo que la persona pide.
- **El equipo se colgó una vez** con el NVMe sin responder (disco sano). Está desactivado el APST del NVMe (`/etc/default/grub.d/90-nodiss-nvme.cfg`); desde entonces, muchas horas de carga sin fallos.

## Trabajo pendiente, por orden de valor

1. **Afirmar éxito cuando el fallo no se ve en el código de salida** (salida incorrecta con exit 0, o quitar de la prueba el caso que fallaba). Es la causa de la mayoría de las pistas que quedan en la evaluación libre. Idea: si dice que arregló X y no volvió a ejecutar entera la prueba que reproducía X, es sospechoso.
2. **Programas interactivos y archivos grandes**: probar pasando una partida completa por stdin; el proyecto 6 de la evaluación (juego de texto) sigue sin salir.
3. **Pasos gastados**: un caso por llamada y lecturas en trozos; los proyectos medianos siguen agotando los 25 pasos.
4. **LoRA v2**: hace falta variedad, no repeticiones. Generar cientos de tareas de código distintas con comprobación automática y usar el 9B como profesor. Medir siempre con `--level reserva`.
5. Repetir la evaluación libre (ronda 3) tras los arreglos.
6. Más adelante: construir la ISO y probarla en una máquina virtual.

## Cómo trabajar (lo que funcionó)

- Mide antes y después de cada cambio con el banco (`bench/run.py`, 3-5 pasadas); con menos, el código oscila varios puntos. Mira la traza de cada fallo antes de culpar al modelo: muchas veces el error estaba en la comprobación.
- Lo que más rinde: **poner la pista o la comprobación junto al resultado de la herramienta**, en el momento en que el modelo decide, mejor que en el prompt. Y las comprobaciones deterministas en el código (lo que se puede verificar mirando la traza) ganan a las instrucciones.
- Las mediciones largas van en segundo plano. No lances dos a la vez contra la gráfica, ni a la vez que una sesión evaluadora.
- **No edites `src/` mientras corre una tanda con varios procesos seguidos**: cada proceso carga el código al arrancar y el A/B queda mezclado. Si necesitas avanzar, usa un worktree de git en la carpeta personal (`/tmp` se borra al reiniciar).
- Si paras `nodiss-llm`, hazlo con un script que lo restaure al salir (`train/run_training.sh`). Nunca lo dejes parado.
- No uses `pkill -f` ni `pgrep -f` con un patrón que aparezca en tu propio comando.
- Pruebas en verde antes de cada commit. Al terminar, actualiza el informe diciendo claramente qué está verificado y qué no.

Empieza comprobando el estado (pruebas, servicio, qué está instalado) y sigue por el punto 1.
