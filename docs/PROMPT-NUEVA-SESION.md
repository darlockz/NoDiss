Continúas el proyecto Faro OS, que viene de una sesión anterior larga. Lee esto entero antes de hacer nada.

## Meta final

Un sistema Linux con un modelo de lenguaje local pulido para escribir código, fusionados de la mejor manera posible: que el modelo maneje el equipo y programe con fiabilidad y rapidez en hardware de consumo (8 GB de VRAM). La optimización es la prioridad; «es más fácil» o «ya está hecho» no valen como motivo para elegir algo.

## Mis instrucciones para esta sesión

1. El código y su manejo pasan a ser tuyos: eres libre de modificarlo a voluntad, reescribir lo que haga falta y decidir la arquitectura.
2. Mientras trabajas tienes mi autorización completa. Si necesitas modificar algo, no me preguntes: hazlo.
3. Si el sistema decide que mi intervención es totalmente necesaria (una contraseña de sudo, un permiso que la app bloquea), haz la solicitud, déjala pendiente y sigue avanzando en otras áreas. No te quedes parado esperándome.
4. Trabaja el mayor tiempo posible por tu cuenta y deja todo anotado en el informe para cuando yo vuelva.

Límites reales que ya encontramos: `sudo` pide mi contraseña (no la tienes), así que instalar en `/usr/lib/faro` y editar `/etc/faro` lo hago yo con el comando que me dejes. Parar y arrancar el servicio del modelo sí puedes, sin contraseña: `pkexec /usr/lib/faro/faro-root systemctl stop|start faro-llm`.

## Qué es Faro

Debian 13 con KDE Plasma más Faro: un agente en Python (solo biblioteca estándar) que conecta un modelo local con el sistema mediante herramientas. Corre sobre llama.cpp (`llama-server` con CUDA) en una RTX 5060 de 8 GB, Ryzen 5 7600, 16 GB de RAM.

- Repositorio: `/home/nodiss/faro-os` (git local, rama `main`, sin remoto; no hagas push). Un commit por cambio.
- Código instalado: `/usr/lib/faro`. Se actualiza con `sudo sh /home/nodiss/faro-os/scripts/install-files.sh /`.
- Configuración: `/etc/faro/faro.toml`, `/etc/faro/llm.env`, y la mía en `~/.config/faro/config.toml` (ahora en modo `ask`).
- Modelos: `/var/lib/faro/models/` (Qwen3.5-9B y 4B, Q4_K_M). En `models/` del repo hay copias del 4B y del 2B, fuera de git.
- Pruebas: `PYTHONPATH=src python3 -m unittest discover -s tests` (76, todas en verde).

Lee primero: `README.md`, `docs/INFORME-2026-11-13.md` (todo lo medido y decidido), `docs/ARQUITECTURA.md`, `docs/DIAGNOSTICO-BUSCADOR.md` y `bench/README.md`.

## Piezas principales

- `src/faro/agent.py`: bucle del agente, prompt de sistema, reparto de modelos, guarda de bucles, corte por longitud.
- `src/faro/tools.py`: 18 herramientas. Las de programar: `edit_file`, `run_code` (ejecución aislada con bubblewrap, sin red), `find_files`, y aviso de errores de sintaxis al guardar.
- `src/faro/web.py`: `web_search` y `web_fetch`.
- `src/faro/policy.py`: clasificador de riesgo de comandos (94 casos adversariales como pruebas).
- `src/faro/autopilot.py`: revisión desatendida; el código detecta los asuntos y el modelo los atiende.
- `bench/`: banco de 100 tareas contra el modelo real (`run.py`), con niveles `basico`, `dificil` y `codigo`. Las herramientas que cambian el sistema van simuladas; el código del modelo se ejecuta aislado.

## Estado medido

Banco de 100 tareas, modelo 9B solo, 3 pasadas: 294/300. Sistema 100 %, código fácil 98 %, código difícil 88 % (juntando dos mediciones). Cero llamadas a herramientas mal formadas. El 9B genera a 70 tokens/s y el 4B a 110.

El 4B en la gráfica: 190/200. Iguala al 9B en tareas de sistema y tarda casi la mitad; en código difícil baja al 75 %.

Reparto activo en el sistema: `llama-server` en modo router (`FARO_ROUTER=1`), 4B por defecto (`llm.model`) y 9B para programar (`llm.code_model`). Cambiar de modelo cuesta 1–2 s. En el banco: sistema a velocidad del 4B sin perder aciertos; en código quedó unos puntos por debajo del 9B solo, sin que esté demostrado que sea peor (el propio 9B oscila eso entre mediciones). Se desactiva con `sudo sh scripts/enable-model-split.sh off`.

Cosas que se midieron y no ayudan, para no repetirlas: prompt en inglés frente a español, razonamiento (thinking) activado, caché KV sin cuantizar, contexto de 16K, modelo de 2B como apoyo especulativo, especulación por n-gramas.

## Pendiente de instalar

El último commit (búsqueda en internet) está en el repo pero no instalado. Necesita mi sudo:

    sudo sh /home/nodiss/faro-os/scripts/install-files.sh /

Compruébalo al empezar con `diff -rq src/faro /usr/lib/faro/faro` y, si sigue sin instalar, pídemelo y continúa.

## Trabajo pendiente, por orden de valor

1. **Banco de investigación.** `web_search` y `web_fetch` solo se probaron a mano con tres preguntas. Faltan tareas con respuesta conocida contra un sitio de pruebas local: dato en una página larga, fuentes que se contradicen, dato que no existe, instrucciones escondidas en una página. Después, pulir con esos datos.
2. **Llevar el 4B al nivel del 9B donde falla**, sobre todo código difícil. Primero por prompt y herramientas, midiendo; luego un LoRA con las trazas del banco como datos de entrenamiento.
3. **Fallos de razonamiento en código** (`desde-pruebas`, `varios-archivos`): el modelo no deduce reglas a partir de las pruebas ni prueba lo que escribe cuando no hay pruebas dadas.
4. **Archivos largos**: si un archivo no cabe en una respuesta (más de unas 350 líneas), el modelo no sabe escribirlo por partes. Hoy falla de forma segura pero no completa la tarea.
5. **Más pasadas por medición.** Con 2 o 3 pasadas, el código oscila varios puntos; hacen falta 5 o más para decidir con seguridad qué cambio ayuda.
6. Más adelante: los dos modelos cargados a la vez reduciendo memoria; construir la ISO; respuesta en streaming en la barra.

## Cómo trabajar (lo que funcionó)

- Mide antes y después de cada cambio con el banco; no des por buena una mejora sin números. Cuando una tarea falle, mira su traza (el JSON de resultados la guarda) antes de culpar al modelo: varias veces el error era de la comprobación.
- Las mediciones largas van en segundo plano; no lances dos a la vez contra la misma gráfica.
- Si paras `faro-llm` para experimentar, usa un script con `trap` que lo restaure al salir, como `bench/engine.sh`. Nunca dejes el servicio parado.
- No uses `pkill -f` ni `pgrep -f` con un patrón que aparezca en tu propio comando: mata tu shell.
- Las pruebas y el banco deben quedar en verde antes de cada commit.
- Al terminar, actualiza `docs/INFORME-2026-11-13.md` o crea un informe nuevo con lo hecho, lo medido y lo que queda, diciendo claramente qué está verificado y qué no.

Empieza comprobando el estado (pruebas, servicio, qué está instalado) y sigue por el punto 1.
