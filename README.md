# NoDiss OS

Esta edición reúne la rama de trabajo y el generador 3D instalado. Los pesos y motores opcionales se preparan en cada equipo. Para generar desde texto, configura `NODISS_IMAGE_ENGINE` con el directorio que contiene `modelo/` y, si utilizas Hunyuan, `NODISS_HUNYUAN_LAB` con su entorno. SF3D utiliza `~/.local/share/nodiss/sf3d/`. Las cifras históricas de los informes corresponden a las versiones que se midieron.

Linux con una IA local integrada que maneja el equipo por ti.

NoDiss OS es Debian 13 con KDE Plasma 6, dispuesto como Windows (barra inferior,
menú de inicio, bandeja), más **NoDiss**: un agente que corre un modelo de
lenguaje en tu propia máquina y lo conecta al sistema. Pulsas `Meta+Espacio`,
escribes «sube el volumen al 40», «instala VLC» o «¿por qué va lento el
equipo?», y NoDiss lo hace con herramientas reales del sistema. El modelo corre
en tu equipo; lo único que sale son las búsquedas en internet que le pidas
(se apagan con `[web] enabled = false`) y, si lo activas, el modelo externo.

## Estado: qué está probado y qué no

| Parte | Estado |
|---|---|
| Agente, política de seguridad, herramientas, CLI | 81 pruebas automáticas pasan (`tests/`) |
| Barra gráfica (PyQt6) | Rediseñada (consola con registro de pasos); instalada y en marcha en el equipo de desarrollo; capturas en `docs/capturas/` |
| Investigación en internet | Banco de 25 tareas contra un sitio local (`bench/tasks_web.py`), 5 pasadas: ver `docs/INFORME-NODISS-2026-11-13.md` |
| Flujo completo CLI → agente → herramienta | Probado contra un modelo **simulado** (`tests/mock_llm_server.py`) |
| Modelo real (Qwen3.5-9B) en GPU | Medido en una RTX 5060 con el banco de 100 tareas de `bench/` (3 pasadas): 294/300. 100 % en tareas de sistema (1,6 s las básicas, 3,9 s las de varios pasos), 100 % en código fácil y 89 % en código difícil, a ~70 tokens/s. Las herramientas que cambian el sistema van simuladas; ver `bench/README.md` y `docs/INFORME-2026-11-13.md` |
| Generación de la ISO | **Sin probar**: aquí no había acceso a los repos de Debian |
| Disposición de Plasma y atajo `Meta+Espacio` | **Sin probar** en un Plasma real |
| Script del driver NVIDIA | **Sin probar**; depende del repositorio de NVIDIA |

Lo primero que hay que hacer en una máquina real es el paso «Probar» de abajo.
Espera ajustes: los modelos de 9B fallan llamadas a herramientas de vez en
cuando, y la primera construcción de una ISO casi nunca sale a la primera.

## Probar (lo más rápido)

En una máquina virtual o un disco aparte con **Debian 13 KDE** recién instalado:

```sh
sudo sh scripts/install.sh      # instala NoDiss y descarga llama.cpp
sudo nodiss-nvidia-setup          # solo NVIDIA; reinicia después
sudo nodiss setup                 # detecta el hardware y baja el modelo (~5.7 GB en una RTX 5060)
nodiss status
nodiss "¿cuánto espacio queda en disco?"
```

Sin GPU ni modelo, para ver el agente y la barra funcionando con el modelo simulado:

```sh
python3 tests/mock_llm_server.py 8642 &
PYTHONPATH=src python3 -m nodiss "pon el volumen a 30"
PYTHONPATH=src python3 -m nodiss bar         # necesita python3-pyqt6
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Generar la ISO

```sh
sudo sh iso/build.sh            # en Debian 13; desde Windows, ver docs/CONSTRUIR-ISO.md
```

Sale `iso/nodiss-os-amd64.hybrid.iso`: arranca en vivo y trae el instalador
Calamares. El modelo no va dentro de la imagen; `sudo nodiss setup` lo descarga
en el primer arranque según el hardware.

## Uso

| | |
|---|---|
| `Meta+Espacio` | Abre la barra |
| `nodiss "…"` | Una petición desde la terminal |
| `nodiss chat` | Conversación en la terminal |
| `nodiss mode ask\|auto\|autopilot` | Cambia el nivel de autonomía |
| `nodiss autopilot on\|off\|run` | Revisión periódica del equipo sin nadie delante |
| `nodiss pending` / `approve ID` / `reject ID` | Acciones que esperan tu permiso |
| `nodiss log` | Todo lo que NoDiss hizo o intentó |
| `nodiss classify "comando"` | Muestra cómo clasifica la política un comando |
| `nodiss --cloud "…"` | Usa el modelo externo (si lo activaste) |

### Buscar en internet

«Últimas noticias de Costa Rica», «¿cuál es la última versión de Python?»: NoDiss
busca con `web_search` (web general o noticias) y lee la página con `web_fetch`
antes de responder, citando la fuente. No necesita claves ni cuentas. Lo que se
busca sale de tu equipo hacia el buscador; para impedirlo, pon
`[web] enabled = false` en `~/.config/nodiss/config.toml`.

### Programar con NoDiss

Lánzalo desde la carpeta del proyecto (`cd mi-proyecto && nodiss chat`): esa
carpeta pasa a ser su carpeta de trabajo. Para programar tiene tres
herramientas propias:

- `edit_file` cambia un fragmento de un archivo sin reescribirlo entero.
- `run_code` ejecuta el programa o sus pruebas **aislado** (sin internet y sin
  acceso al resto del equipo), así que no pide confirmación cada vez.
- Al guardar `.py`, `.json`, `.toml` o `.sh`, NoDiss recibe los errores de sintaxis.

Antes de cada cambio guarda una copia del archivo en
`~/.local/share/nodiss/backups/`.

### Niveles de autonomía

| Modo | Hace sin preguntar | Pregunta |
|---|---|---|
| **Preguntar** (`ask`) | Solo consultas | Todo lo que cambie algo |
| **Automático** (`auto`, por defecto) | Cambios en tu carpeta y tu escritorio | Root, scripts, acciones peligrosas |
| **Piloto automático** (`autopilot`) | También root (instalar, servicios) | Solo acciones peligrosas |

En todos los modos: borrar de forma definitiva, apagar, desinstalar, tocar
discos o credenciales y enviar datos fuera **siempre** piden confirmación, y
`rm -rf /`, borrar tu carpeta personal o modificar la propia política de NoDiss
están **bloqueados** aunque digas que sí.

El piloto automático viene desactivado. Para habilitarlo:

```sh
sudo /usr/lib/nodiss/nodiss-root enable-autopilot $USER   # y vuelve a iniciar sesión
nodiss mode autopilot
nodiss autopilot on            # opcional: revisión cada 6 horas
```

## Modelo

Por defecto **Qwen3.5-9B Q4_K_M** sobre **llama.cpp**; en equipos con menos
memoria, `nodiss setup` baja a Qwen3.5-4B o 2B. El porqué, las alternativas
descartadas y las fuentes están en
[docs/INVESTIGACION-MODELO.md](docs/INVESTIGACION-MODELO.md).

Dos ajustes que valen la pena en tu PC (Ryzen 5 7600 + RTX 5060 8 GB):

- **Conecta el monitor a la placa base** (gráfica integrada del Ryzen). El
  escritorio deja de gastar VRAM de la RTX y puedes subir el contexto de 16K a
  32K: `NODISS_CTX=32768` en `/etc/nodiss/llm.env` y `context = 32768` en
  `/etc/nodiss/nodiss.toml`.
- **Compila llama.cpp con CUDA** (`scripts/build-llama-cuda.sh`). El binario que
  se descarga por defecto usa Vulkan, que funciona en cualquier GPU pero rinde
  algo menos en NVIDIA.

## Estructura

```
src/nodiss/      agente (policy, tools, agent, llm, autopilot, cli, ui)
system/        servicios systemd, polkit, nodiss-root, lanzadores, configuración
desktop/       tema de Plasma con la disposición tipo Windows
scripts/       instalación sobre un sistema existente, llama.cpp, driver NVIDIA
iso/           configuración de live-build
tests/         pruebas y modelo simulado
bench/         banco de 100 tareas contra el modelo real (ver bench/README.md)
docs/          investigación del modelo, arquitectura, cómo construir la ISO
```

## Lo que falta (por orden de valor)

1. Medir el modelo de 4B en la GPU con el banco completo y probar un reparto:
   4B para manejar el equipo, 9B para programar (ver `docs/INFORME-2026-11-13.md`).
2. Construir la ISO y corregir lo que falle.
3. Afinar el modelo (LoRA) con el banco y el registro de auditoría como datos
   de entrenamiento.
4. Control de aplicaciones gráficas (ver la pantalla y hacer clic). Un modelo
   de 9B no es fiable para eso hoy; por eso NoDiss actúa por herramientas y
   comandos, no moviendo el ratón.
5. Respuesta en streaming en la barra y voz.

Licencia del código de NoDiss: MIT. Debian, KDE, llama.cpp y Qwen conservan las suyas.
