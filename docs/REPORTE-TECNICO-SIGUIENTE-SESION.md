# NoDiss · Reporte técnico para continuar (estado del 18-11-2026)

Contexto de partida para otra sesión u otro modelo. Regla de trabajo acordada: **el código es
la fuente de verdad**. Ante cualquier duda, lee el archivo y `git log -p` antes de fiarte de
este documento; aquí está el porqué y lo que el código no dice.

Leyenda: **[F]** funcional y comprobado · **[P]** implementado, pendiente de pruebas · **[D]**
diseñado · **[I]** pendiente de investigación o decisión.

---

## A. Arquitectura actual

### Componentes

| Componente | Dónde | Qué hace |
|---|---|---|
| Agente | `src/nodiss/agent.py` (1356 líneas) | Bucle modelo → herramienta. Prompt de sistema (`build_system_prompt`), recorte de contexto (`_trim`, `_budget_chars`), reparto de modelos (`_use_code_model`, `code_fallback`), guardas: repeticiones (`seen`), llamadas cortadas, `_claim_check` (afirmaciones frente a lo ejecutado), `_TurnFacts` (hechos comprobados para el resumen al agotar pasos), avisos de juegos y de «reproducir». |
| Herramientas | `src/nodiss/tools.py` (1660) | 20 herramientas: `run_command`, `run_code` (bubblewrap; los datos de la persona como copia escribible), `root_command`, `read_file`, `write_file`, `edit_file` (tolerante a sangría, comillas y barras; si falla, `current_zone` enseña el archivo), `find_files`, `web_search`, `web_fetch`, `trash`, `system_info`, `open`, `list_apps`, `packages`, `service`, `desktop_setting`, `search_documents`, `memoria`, `notify`, `power`. |
| Política | `src/nodiss/policy.py` | Riesgo SAFE < MODIFY < ELEVATED < DANGEROUS < BLOCKED; modos `ask`, `auto`, `autopilot`; `decide()` devuelve allow, confirm, queue o block. Clasificador de shell por segmentos (peor caso). |
| Cliente del modelo | `src/nodiss/llm.py` | API OpenAI de llama-server. Rescata llamadas escritas como texto, streaming, opciones de muestreo (`SAMPLING`: presence_penalty, dry_*). |
| Interfaz | `src/nodiss/ui.py` (PyQt6), `cli.py` | Barra, punto flotante (`Orb`), script de KWin (`KWIN_SCRIPT`, cargado por D-Bus; recibe `orbMoved` en `org.nodiss.Bar`), CLI con sesiones. |
| Configuración | `src/nodiss/config.py` | Valores por defecto. Capas: `/etc/nodiss/nodiss.toml` (sistema) + `~/.config/nodiss/config.toml` (usuario) + `/etc/nodiss/policy.toml` (techo, de root). |
| Hardware y perfiles | `src/nodiss/hardware.py` | `detect()`, `choose()` (perfil según VRAM y RAM), `llm_env()`, `models_ini()`, `set_llm_models()`, `cpu_moe_layers()`. |
| Extras | `voice.py` (whisper.cpp + Silero VAD; Piper), `docsearch.py` (EmbeddingGemma), `web.py` (DuckDuckGo, RSS, Wikipedia; lectura como texto), `memory.py` (notas de la persona), `audit.py` (registro y pendientes), `autopilot.py` | |
| Raíz | `system/nodiss-root` (pkexec) | Lista cerrada: `apt-update`, `apt-upgrade`, `apt-install`/`apt-remove` (con paquetes protegidos) y `systemctl start|stop|restart|enable|disable` (con unidades protegidas). Cambios del techo solo con sudo desde una terminal. |
| Servicio del modelo | `system/nodiss-llm.service` + `system/nodiss-llm-start` | Usuario `nodiss-llm`, `IPAddressDeny=any` salvo localhost, `ProtectHome`. Modo router: `--models-dir` + `--models-preset /etc/nodiss/models.ini`. |
| Banco | `bench/run.py` + `tasks*.py` | 135 tareas en «todo» (basico 30, dificil 31, web 25, codigo 43, más reserva y documentos), `proyecto` (4 tareas largas), `--save-failures`, `--set seccion.clave=valor`. Simula lo peligroso y ejecuta de verdad lo seguro (ver `bench/README.md`). |
| Pruebas | `tests/` | 180 pruebas unitarias en verde (`PYTHONPATH=src python3 -m unittest discover -s tests`). No tocan el escritorio. |

### Versiones (comprobadas el 18-11)

| Pieza | Versión |
|---|---|
| Debian | 13.7 (trixie), kernel 6.12.116 |
| KDE Plasma / KWin | 6.3.6 (Wayland, escala 1,15) |
| Python / PyQt6 / Qt | 3.13.5 / 6.9 / 6.8.2 |
| Driver NVIDIA / CUDA | 620.70.06 (repositorio de NVIDIA, `nvidia-open`) / 13.5 |
| llama.cpp en el PC | `5676dfb`, compilado con CUDA (`/opt/nodiss/llama`, `VERSION` = «cuda 5676dfb») |
| llama.cpp con RPC | misma versión en `~/nodiss-llama-rpc/build` (PC, nativo) y `build-nodo` (laptop: sin AVX-512, sm_75) |

### Dependencias

- El agente usa solo la biblioteca estándar; la barra usa PyQt6.
- Lo demás son ejecutables:
  - `llama-server`;
  - `bwrap` (bubblewrap);
  - `whisper-cli`, `piper`, `ffmpeg`/`pw-record` para la voz;
  - `pdftotext` para los documentos;
  - `gdbus`, `kwriteconfig6` y `ethtool`.
- La lista de paquetes de la ISO está en `iso/config/package-lists/nodiss.list.chroot`.

---

## B. Modelo de IA

| | |
|---|---|
| **Maneja el equipo** | `Qwen3.5-4B-Q4_K_M` (unsloth), entero en la gráfica, ~110 tok/s |
| **Programa** | `Qwen3.6-35B-A3B-UD-IQ4_XS` (MoE: 35B en total, 3B activos, 40 capas, 256 expertos de los que usa 8), 16,5 GiB. `n-cpu-moe = 30`: atención y 10 capas en la gráfica, expertos de 30 capas en la RAM. 463 tok/s leyendo y 44,5 generando |
| **Respaldo para programar** | `Qwen3.5-9B-Q4_K_M` (`code_model_fallback`): entra si el 35B no carga |
| Contexto | 32768, caché KV q8_0, flash-attn, `--parallel 1`, `--cache-ram 1024` |
| Sin «thinking» | `enable_thinking=false`: mejor llamada a herramientas y más rápida en estos modelos |
| Muestreo | temperatura 0,6, top_p 0,8, top_k 20. presence_penalty y DRY medidos y apagados |
| Modificaciones del modelo | Ninguna en uso. Los LoRA del 4B (v1 y v2, `train/`, `/var/lib/nodiss/models/*NoDiss-v*`) no mejoran a la base |
| Integración | `llama-server` en modo router en 127.0.0.1:8642. El agente elige el modelo por petición (`looks_like_coding`, o cuando el modelo empieza a programar) |

**Limitaciones conocidas:**
- Cambiar al 35B cuesta ~13 s.
- Programar es más lento: 29 s por tarea de código frente a 16 s con el 9B.
- Ocupa mucha RAM, y con el escritorio lleno puede haber presión de memoria.
- 32k de contexto limitan los repositorios grandes.
- En proyectos largos, el modelo afirma que algo funciona sin haberlo comprobado. Medido con el 9B;
  falta medirlo con el 35B.

**Mejoras necesarias para su rendimiento:**
1. **Más RAM (32 GB):** el 35B tendría margen; con el escritorio lleno hoy puede tirar de swap.
   Decisión del usuario.
2. **Mantener el 35B cargado más tiempo** y no volver al 4B por cada petición corta durante una
   sesión de programación.
3. Probar `-ub` mayor y otras divisiones para leer el prompt más rápido.
4. Si en la evaluación libre los turnos siguen agotando los 25 pasos, subir `max_steps_code` (40
   pasos dieron 7/10 frente a 5/10, sin verificar).
5. Probar los modelos «coder» MoE en cuanto salgan.

---

## C. Sistema operativo e ISO

**Base:** Debian 13 con KDE Plasma 6 mínimo (`kde-plasma-desktop`, sddm), en español
(`es_CR.UTF-8`, teclado latam).

**Lo que añade NoDiss:**
- `scripts/install-files.sh` instala el paquete, la configuración, `nodiss-root`, polkit, la
  barra, el atajo y el tema.
- `scripts/post-install.sh` crea el usuario `nodiss-llm` y descarga llama.cpp (`fetch-llama.sh`:
  binario **Vulkan** oficial, la última versión).
- Opcionales:
  - `nvidia-setup.sh` (driver de NVIDIA);
  - `build-llama-cuda.sh`;
  - `voz-setup.sh`;
  - `busqueda-setup.sh`.

**Servicios:**
- `nodiss-llm` (modelo);
- `nodiss-autopilot.timer` (cada 6 h, apagado hasta que la persona lo activa con `sudo`).

**Construir la ISO:** `sudo sh iso/build.sh` desde un worktree (live-build, Calamares). Hooks:
- `0600-nodiss.hook.chroot`: locales, marca nodiss en Calamares, lanzador «Instalar NoDiss OS».
- `0700-arranque.hook.binary`: 5 s de espera en el menú de arranque y textos de NoDiss.

Lo demás de la ISO:
- Marca propia generada por `iso/branding/make.py`, también en la imagen de arranque.
- Sin Centro de bienvenida de KDE (`system/kded5rc`).

**Estado de la ISO** (`~/nodiss-iso/iso/nodiss-os-amd64.hybrid.iso`, 2,5 GB, construida desde
39d2123):
- **Comprobado en QEMU:**
  - arranca al escritorio;
  - punto flotante;
  - el atajo Meta+Espacio está registrado y abre la barra;
  - Calamares con la marca;
  - `nodiss setup` en el sistema en vivo (perfil CPU 2B → servicio activo → respuesta correcta).
- **Sin probar:**
  - hardware real;
  - el instalador completo con esta ISO (se probó entero en la sesión del 15-11);
  - la ISO definitiva (39d2123) en QEMU; la anterior (5b5b23d) sí.

**Integración IA ↔ SO:**
- La barra y el atajo forman parte del escritorio.
- El agente actúa con herramientas sobre:
  - archivos;
  - aplicaciones;
  - ajustes de KDE (`desktop_setting`: volumen, brillo, wifi, Bluetooth, tema…);
  - paquetes y servicios a través de `nodiss-root`;
  - energía;
  - notificaciones.
- El piloto automático revisa el equipo y deja en cola lo que necesita permiso.

**Qué falta para una integración profunda:** ver `docs/EVALUACION-META-FINAL.md`, objetivo A.

**El nodo de memoria** (la laptop por RPC) está en `docs/NODO-MEMORIA.md`. Es un USB arrancable
con un Debian mínimo; el lado del PC se configura con `scripts/pc-nodo.sh`.

---

## D. Desarrollo y programación

**Herramientas del modelo para programar:**
- `write_file` y `edit_file`, con sintaxis comprobada al guardar (`syntax_problem`: Python,
  JSON, TOML, bash).
- `read_file`, que lee por trozos en archivos grandes.
- `run_code`, aislado con bubblewrap: solo ve la carpeta del proyecto, sin red; acepta `stdin` y
  enseña lo que lee `input()`.
- `run_command`, clasificado por la política.
- `find_files`.

En la ISO también están `python3-pytest`, `shellcheck`, `sqlite3`, `tree` y `xxd`.

**Automatizaciones:**
- **Verificación obligatoria:** si cambió código sin ejecutarlo, se le pide probarlo.
- **Contraste de afirmaciones** con la traza.
- **Aviso de reescritura** cuando desaparecen funciones.
- **Edición fallida → zona actual del archivo.**
- **Copia de seguridad** antes de cada escritura.
- **Resumen honesto al agotar los pasos**, con los hechos comprobados.

**Capacidades medidas:**
- Nivel código, 43 tareas (escribir desde cero, varios archivos, depurar ejecutando, escribir
  pruebas, archivos de ~400 líneas): 128/129 con el 35B.
- Proyecto, 4 tareas (arreglar una aventura de texto, una app de notas con datos reales, dos
  juegos interactivos): 19/20.
- En la evaluación libre con el 9B, los proyectos de varios turnos no terminaban solos.

**Falta para programar de forma óptima** (detalle en la evaluación):
- un mapa del repositorio o búsqueda semántica de código;
- integración con git: diff, commits, ramas;
- ejecutar las pruebas del proyecto con informe estructurado;
- diagnósticos de un servidor de lenguaje o de un comprobador de tipos (pyright, ruff);
- memoria de proyecto persistente (notas del repo y decisiones);
- descomponer en subtareas o subagentes;
- más contexto y más velocidad.

---

## E. Estado del proyecto

**Funciona** (comprobado):
- todo lo marcado [F] en `docs/REPORTE-GENERAL.md`;
- banco completo 403/405 y proyecto 19/20 con lo instalado (17-11).

**Necesita pruebas:**
- la ISO definitiva en QEMU y en hardware real;
- el instalador completo;
- `nodiss setup` con GPU NVIDIA en un equipo limpio;
- el efecto de «edición fallida → zona» (banco `codigo3-zona`/`proyecto5-zona` en marcha el 18-11;
  el efecto de verdad se verá en la ronda 4);
- `max_steps_code=40`;
- el piloto automático en uso real;
- la barra con arrastre real del punto.

**Incompleto:** el driver de NVIDIA no se instala solo en la ISO. La ISO usa llama.cpp Vulkan
(la última versión) y el PC usa CUDA `5676dfb`: no hay versión fija.

**Problemas técnicos abiertos:**
- presión de RAM con el 35B;
- ~13 s por cambio de modelo;
- el ping del cable con la laptop, fijo en ~1,2 ms (sin explicar).

### Archivos importantes

| Ruta | Qué | ¿Se puede modificar? |
|---|---|---|
| `src/nodiss/` | El agente | Sí: un commit por cambio, pruebas en verde, medir con el banco |
| `system/` | Servicios, `nodiss-root`, polkit, config de ejemplo, `models.ini`, `kded5rc` | Sí. `nodiss-root` es frontera de seguridad: ampliar su lista solo con validación estricta |
| `scripts/install-files.sh` | Instala en `/` o en la ISO | Sí. No pisa `/etc/nodiss/*.toml` ni `models.ini` existentes |
| `bench/` | Banco y resultados (`bench/results/`) | Las tareas sí; los resultados se conservan (comparaciones) |
| `iso/` | live-build | Sí; se construye en un worktree (`~/nodiss-iso`, con caché de root) |
| `docs/INFORME-NODISS-2026-11-13.md` | Historia medida | Conservar; añadir secciones |
| `/etc/nodiss/{nodiss.toml,llm.env,models.ini,policy.toml}` | Configuración real del PC | Con cuidado. `policy.toml` es el techo de seguridad |
| `/var/lib/nodiss/models/` | 4B, 9B, 35B y LoRA experimentales | Los LoRA (`*base-propia*`, `*NoDiss-v*`) se pueden borrar |
| `~/nodiss-llama-rpc/` | llama.cpp con RPC (PC y laptop) | Conservar mientras se use el nodo |
| `~/nodiss-medidas/` | Scripts de las mediciones en curso | Desechables |
| Worktrees `~/nodiss-{regla,sinregla,regla2,dry,instalado}` | Mediciones congeladas | Se pueden quitar cuando acabe `nodiss-zona` (pedir permiso: el clasificador lo bloquea) |
| Disco con Windows del usuario (desconectado) | **Destino final del proyecto. No tocar** | — |

### Cómo trabajar (lo que funcionó)

```sh
cd ~/faro-os
PYTHONPATH=src python3 -m unittest discover -s tests                  # 180, en verde
sudo sh scripts/install-files.sh / && diff -rq src/nodiss /usr/lib/nodiss/nodiss
# reiniciar la barra: buscar el PID leyendo /proc/*/cmdline (nunca pkill -f)
pkexec /usr/lib/nodiss/nodiss-root systemctl restart nodiss-llm
git worktree add --detach ~/nodiss-X HEAD     # medir desde un worktree congelado
systemd-run --user --unit=nodiss-X sh script.sh   # mediciones largas: sobreviven al fin de la sesión
PYTHONPATH=src python3 bench/run.py --level codigo --reps 3 --save-failures R/fallos.jsonl --out R/nombre
```

- **Una sola cosa contra la gráfica a la vez:** banco, evaluación libre, la VM con el 35B, la
  construcción de la ISO… o el banco dará resultados alterados por tiempos agotados.
- Si se para `nodiss-llm`, hacerlo con un script que lo restaure al salir (`trap`).
- La contraseña de sudo es solo para el asistente que desarrolla. NoDiss no la conoce: no puede ir
  al repo, ni a la configuración, ni a la memoria.
- Leer las trazas de los fallos antes de culpar al modelo: varias veces el fallo estaba en la
  comprobación.
- El ahorcado necesita ≥ 10 partidas por variante, y para efectos pequeños, ~50.

---

## F. Próximos pasos (priorizados)

| # | Tarea | Por qué | Resultado esperado | Depende de |
|---|---|---|---|---|
| 1 | ~~Resultado de `nodiss-zona`~~ hecho el 18-11: 127/129 y 18/19, sin cambios (la zona no llegó a activarse) | — | — | — |
| 2 | **Ronda 4 de la evaluación libre** con el 35B instalado (`docs/PROMPT-EVALUADOR.md`, sesión aparte, nada más contra la gráfica) | El banco ya satura (99,5 %); los fallos reales están en proyectos largos | Medir afirmaciones falsas, proyectos terminados y pasos agotados con el 35B y la zona | 1 |
| 3 | Fijar la versión de llama.cpp en todas partes y elegir CUDA o Vulkan en `nodiss setup` | Reproducibilidad (objetivo C/D): hoy la ISO baja «la última» | Un único `LLAMA_VERSION`; binarios de esa versión (CUDA si hay NVIDIA, Vulkan si no) | — |
| 4 | Driver de NVIDIA automático en el primer arranque o desde `nodiss setup` | Sin él, una NVIDIA nueva cae a CPU | `nodiss setup` detecta NVIDIA sin driver, lo instala, pide reiniciar y continúa | 3 |
| 5 | Probar la ISO definitiva en QEMU y en **hardware real**, con el instalador completo | Objetivo C sin pruebas reales | Instalación limpia en un equipo con NVIDIA y en uno sin GPU | 3, 4 |
| 6 | Herramientas de programación para repositorios: `repo_map` (estructura + símbolos), `git` (status, diff, log, commit en rama propia), `run_tests` (pytest/unittest con resumen) | Objetivo B: proyectos grandes | Medido con tareas nuevas de nivel «repo» en el banco | 2 (para saber qué falla) |
| 7 | Memoria de proyecto: `NODISS.md` por carpeta (decisiones y órdenes de prueba) que el agente lee y actualiza | Proyectos de varias sesiones; «el código es el contexto» + notas mínimas | Menos pasos perdidos en reorientarse | 6 |
| 8 | Mantener el 35B cargado durante una sesión de programación | Evitar los ~13 s por cambio | Petición de sistema y vuelta a código sin recarga | — |
| 9 | Perfiles adaptativos completos (diseño en la evaluación) con `nodiss setup` probándolos en VM con VRAM y RAM simuladas | Objetivo C | `choose()` probado por perfil | 3 |
| 10 | Limpieza: worktrees de medición, LoRA no usados | Disco y orden | — | 1 |

### Trabajo en paralelo con varios agentes

La gráfica es **un recurso único**: solo un agente puede medir a la vez. Lo demás se reparte bien
en sesiones separadas, cada una en su propio worktree y con sus archivos:

| Agente | Área y archivos | Usa la gráfica |
|---|---|---|
| A · Instalación | `iso/`, `scripts/` (fetch-llama, nvidia-setup), `hardware.py` → tareas 3, 4, 5, 9 | No (la VM sin GPU; la ISO usa la CPU: no a la vez que el banco) |
| B · Herramientas de código | `tools.py` (repo_map, git, run_tests), pruebas unitarias, tareas nuevas del banco → 6, 7 | Solo al final, para medir |
| C · Evaluador | Sesión evaluadora, ronda 4 → tarea 2 | Sí, en exclusiva |
| D · Integración con el SO | Herramientas nuevas (journal y diagnóstico, D-Bus/KDE, recursos) → objetivo A | Solo para medir |

Orden: C primero, con la gráfica en exclusiva, mientras A, B y D trabajan sin medir. Después,
una única cola de mediciones (`systemd-run`) que recoge los cambios de A, B y D, de uno en uno.
