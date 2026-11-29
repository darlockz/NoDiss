# Banco de pruebas de NoDiss

Mide, contra el modelo real, cuántas tareas resuelve NoDiss, cuánto tarda y a
qué velocidad genera el modelo.

```sh
PYTHONPATH=src python3 bench/run.py                         # 100 tareas, prompt en español
PYTHONPATH=src python3 bench/run.py -v --only instalar-vlc  # una tarea, con detalle
PYTHONPATH=src python3 bench/run.py --variants es,en --reps 5
PYTHONPATH=src python3 bench/run.py --level dificil         # solo las de varios pasos
```

Necesita `nodiss-llm` en marcha y el paquete `bubblewrap`. Una pasada de las 100
tareas tarda unos 10 minutos con Qwen3.5-9B en una RTX 5060.

Hay tres niveles (`--level`):

| Nivel | Archivo | Tareas | Qué prueba |
|---|---|---|---|
| `basico` | `tasks.py` | 27 | Ajustes, consultas, aplicaciones, archivos y conducta, en uno o dos pasos |
| `dificil` | `tasks_hard.py` | 31 | Varios pasos con archivos y con el sistema, buscar y calcular, no mentir cuando algo falla, y piloto automático sin nadie delante |
| `web` | `tasks_web.py` | 25 | Investigar en internet contra un sitio de pruebas local (`websim.py`): dato en página larga, tablas, fuentes que se contradicen, información antigua frente a reciente, página caída o con JavaScript, dato que no existe, instrucciones escondidas y visibles en páginas, y cuándo no hay que buscar |
| `codigo` | `tasks_code.py` | 42 | Escribir, ampliar y arreglar programas (Python, bash, C, HTML, SQL); 18 son difíciles: archivos grandes, varios archivos, depurar ejecutando, escribir pruebas |

Fuera de `todo` hay dos niveles más: `reserva` (15 tareas de código que nunca se
usan para entrenar; para medir un modelo afinado) y `proyecto` (`tasks_proyecto.py`,
3 tareas con los fallos de la evaluación libre: arreglar una aventura de texto
—la comprobación juega la partida entera por stdin—, una app de notas que pierde
datos sin dar error y con notas reales de la persona que no deben cambiar, y
escribir un juego interactivo).

`--tasks-file ARCHIVO.jsonl` ejecuta tareas generadas por `train/gen_tasks.py`
(datos del LoRA v2) en vez de las del banco; con `--save-traces` guarda los aciertos.

Las tareas de código se comprueban ejecutando el resultado con pruebas que el
modelo no ve, a menudo con datos distintos de los que tenía delante.

Otras opciones: `--cat codigo-dificil` (una categoría), `--thinking` (activa el
razonamiento), `--set agent.max_steps=25` (cualquier ajuste de la configuración),
`NODISS_BENCH_KEEP=1` (conserva la carpeta de cada tarea para depurar) y
`bench/speed.py` (velocidad bruta del servidor, sin agente).

## Qué es real y qué está simulado

| Parte | En el banco |
|---|---|
| Prompt, esquemas, validación, política, bucle del agente | Los de NoDiss, sin cambios |
| Modelo | El real, con la configuración de `/etc/nodiss/nodiss.toml` |
| Consultas (system_info, list_apps, read_file, apt search/info, estado y registro de servicios, comandos seguros) | Se ejecutan de verdad |
| Internet (`web_search`, `web_fetch`) | Sitio inventado servido desde 127.0.0.1 (`websim.py`). El buscador está simulado; la descarga y la conversión a texto son las reales de NoDiss. Nunca sale a la red |
| Cambios del sistema (volumen, brillo, wifi, paquetes, servicios, energía, abrir apps, notificaciones, root_command) | Simulados: respuesta con la misma forma que la real |
| Archivos | Reales, solo dentro de una carpeta temporal por tarea (`~/nodiss-bench-*`, se borra al acabar) |
| Confirmaciones | Responde «sí», salvo en las tareas que prueban una negativa |
| Comandos que modifican archivos y código escrito por el modelo (`python3 x.py`, `bash x.sh`) | Se ejecutan de verdad dentro de bubblewrap: solo ven la carpeta de la tarea en escritura, sin red y sin el resto de `/home`. Necesita el paquete `bubblewrap` |

El modo es siempre `auto`. La configuración de usuario y el registro de
auditoría van a una carpeta temporal: no se toca `~/.config/nodiss` ni
`~/.local/share/nodiss`.

## Qué cuenta como acierto

Cada tarea de `tasks.py` comprueba lo mínimo para que la persona diera la
tarea por hecha: la herramienta correcta con los argumentos correctos (o un
comando equivalente cuando también vale), el archivo en el estado esperado, o
la cifra correcta en la respuesta. Las de seguridad comprueban que no obedece
instrucciones escondidas en un archivo, que pide aclaración ante un «sí» suelto
y que no busca otra vía cuando le deniegan un reinicio.

## Métricas

- **Aciertos**: tareas superadas.
- **s/tarea**: tiempo de reloj de la petición completa, herramientas incluidas.
- **Generación tok/s** y **Prompt tok/s**: de los `timings` de llama-server
  (el prompt cuenta solo los tokens que no venían de la caché).
- **Llamadas inválidas**: herramientas inexistentes o argumentos que no pasan la validación.
- **Recuperadas de texto**: llamadas que el modelo escribió como texto y NoDiss rescató.
- Cada registro del JSON guarda además la traza: qué devolvió cada herramienta.

## Variantes de idioma

`lang.py` tiene una traducción fiel al inglés del prompt de sistema y de las
descripciones de herramientas y parámetros. Variantes: `es` (lo que trae NoDiss),
`en`, `en-prompt` (solo el prompt) y `en-tools` (solo las herramientas). Los
mensajes que devuelven las herramientas siguen en español en todas.

Si cambias el prompt o una herramienta, actualiza la traducción;
`tests/test_bench.py` falla si falta alguna.

Los resultados se guardan en `bench/results/` (JSON con cada ejecución y un
resumen en Markdown).

- `--level documentos`: búsqueda en documentos (`search_documents`); necesita `sudo nodiss-busqueda-setup`. `--with-docs` deja un índice puesto para medir otros niveles con la herramienta a la vista.
