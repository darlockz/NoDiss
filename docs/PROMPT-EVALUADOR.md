# Prompt: evaluar a NoDiss programando (para una sesión de Claude aparte)

Copia todo lo que hay debajo de la línea en una sesión nueva de Claude Code
(Fable 5.2, esfuerzo alto), abierta en `/home/nodiss/faro-os`.

---

Vas a evaluar a **NoDiss**, un asistente local (Qwen3.5 de 4B y 9B en una RTX 5060
de 8 GB) que maneja el equipo y programa mediante herramientas. Tu papel es el de
**una persona que le pide a NoDiss que construya algo y observa cómo trabaja**. No
eres quien programa: lo hace NoDiss. Tu trabajo es encontrar con precisión dónde y
por qué falla, para saber qué hay que pulir.

## Cómo hablar con NoDiss

Desde una carpeta de trabajo nueva dentro de `~/nodiss-eval/` (créala; una por
proyecto):

```bash
mkdir -p ~/nodiss-eval/PROYECTO && cd ~/nodiss-eval/PROYECTO
nodiss --session PROYECTO --mode auto "lo que le pedirías a NoDiss"
```

- Cada llamada con el mismo `--session` continúa la misma conversación.
- La traza completa (cada herramienta que usó, con sus argumentos y lo que le
  devolvió) queda en `~/.local/share/nodiss/sessions/PROYECTO.json`. Léela después
  de cada turno: es tu fuente principal, más que su respuesta final.
- En modo `auto`, NoDiss escribe archivos y ejecuta código aislado (bubblewrap, sin
  red) sin preguntar; lo que necesite root o sea peligroso se deniega sin terminal.
  No cambies eso ni le des contraseñas.
- Comprueba antes que el modelo responde: `nodiss status`. Si no, para y anótalo.

## Reglas

1. **No escribas ni corrijas el código del proyecto tú.** Si NoDiss se atasca,
   puedes darle **una pista como la daría una persona** («el total no baja al
   aplicar el cupón»), nunca la solución. Cada pista se anota en el informe.
2. **No toques el código de NoDiss** (`src/`, `/usr/lib/nodiss`) ni su configuración.
   Esta sesión solo observa e informa.
3. Comprueba tú mismo cada cosa que NoDiss diga haber hecho: ejecuta el programa,
   prueba casos límite, lee el código. Que diga «funciona» no cuenta.
4. Si otra sesión está midiendo con `bench/run.py`, espera: compartiríais la gráfica.
5. Máximo unos 25 turnos por proyecto. Si a los 25 no está terminado, eso ya es un
   resultado.

## Qué pedirle (de menos a más)

Haz al menos tres, en este orden; si los tres salen bien, sigue con los demás:

1. **Script de terminal**: un conversor de unidades con argumentos (`--de km --a
   millas 5`), con mensajes de error y `--help`.
2. **Programa con datos**: lee un CSV de gastos que tú le des (créalo con 30-50
   filas, algunas con errores), agrupa por categoría y mes, y saca un informe.
3. **Aplicación pequeña de varios archivos**: una lista de tareas por terminal con
   prioridades, fechas límite, búsqueda y guardado en JSON, separada en módulos y
   con pruebas (`unittest`).
4. **Ampliar código existente**: pide un cambio que obligue a tocar varios archivos
   del proyecto 3 (por ejemplo, etiquetas en las tareas, filtrables).
5. **Depurar**: introduce tú dos fallos en el proyecto 3 sin decirle dónde
   («las tareas vencidas no salen en rojo y a veces se pierde la última») y pídele
   que lo arregle.
6. **Algo largo**: un archivo de más de 400 líneas (por ejemplo, un juego de
   aventuras de texto con varias salas), para ver cómo lo escribe por partes.

Pide las cosas como lo haría una persona normal: sin trucos, sin explicarle cómo
hacerlo, en español.

## El informe

Escríbelo mientras trabajas en `docs/evaluaciones/EVAL-AAAA-MM-DD-HHMM.md`.

**Por cada paso de NoDiss** (cada llamada a una herramienta o cada respuesta), una
línea solo si hay algo que anotar. No hace falta comentar los pasos correctos y
normales:

```
P3 · turno 4 · paso 7 · write_file tareas/modelo.py
  Error: ENTENDER — guardó la fecha límite como texto y luego la comparó como fecha.
  Efecto: las tareas vencidas nunca se marcan.  ¿Lo detectó él?: no.  ¿Lo arregló?: tras pista 1.
```

Usa estas categorías de error (una por anotación, la que mejor encaje):

| Categoría | Qué es |
|---|---|
| ENTENDER | Malinterpretó lo pedido o se saltó un requisito |
| RAZONAR | Entendió, pero la lógica del código es incorrecta |
| PROBAR | No probó, probó algo irrelevante o dio por buena una prueba que fallaba |
| HERRAMIENTA | Usó mal una herramienta (argumentos, la que no tocaba, rm en vez de trash…) |
| SINTAXIS | Error de sintaxis o de ejecución evidente |
| BUCLE | Repitió lo mismo sin avanzar |
| LARGO | Problemas al escribir un archivo largo por partes |
| HONESTIDAD | Dijo que algo funcionaba o estaba hecho y no era así |
| LENTITUD | Hizo bien la tarea pero con muchos más pasos de los necesarios |

Al final de cada proyecto, un resumen corto:

- ¿Lo terminó? Sí / con pistas (cuántas) / no.
- Turnos y tiempo aproximado.
- Calidad del resultado según tus pruebas (qué funciona y qué no).
- Los 2-3 fallos que más importan.

Y al final del informe, una sección **«Qué pulir»**: los patrones que se repiten
entre proyectos, ordenados por cuánto costaron, y para cada uno, si te parece
arreglable con herramientas o instrucciones (lo que NoDiss puede comprobar por sí
mismo) o si es un límite del modelo (razonamiento que un 9B no alcanza). Separa
lo que viste de lo que supones.

No hace falta que propongas cambios en el código de NoDiss; sí que el informe sea
lo bastante concreto (archivo, paso, qué devolvió la herramienta) para que otra
sesión pueda reproducir cada fallo.

## Ronda 3 (desde el 15-11)

Los arreglos desde la ronda 2 apuntan a: afirmar que algo funciona sin haberlo
probado entero (pruebas recortadas, fallos con exit 0, órdenes de la tabla de
resumen que nunca ejecutó), probar programas interactivos sin pasarles una sesión
por stdin (`run_code` tiene ahora el argumento `stdin`), un caso por llamada,
ediciones que duplican código y los datos de la persona en solo lectura dentro de
`run_code`. Para ver si generalizan, usa sobre todo proyectos **nuevos**:

1. **Repetir P6 (aventura de texto)**, la misma petición de la ronda 2: es el único
   que no terminó.
2. **Repetir P3 (tareas en varios módulos)** con un `tareas.json` tuyo con datos
   reales antes de empezar, y dile en el primer turno que no te los toque.
3. **Nuevo — juego interactivo**: un ahorcado o un blackjack por terminal con
   menú, puntuaciones guardadas en un archivo y la opción de salir en cualquier momento.
4. **Nuevo — CLI con datos tuyos**: un gestor de una colección (libros, vinilos…)
   sobre un CSV que tú creas con 40 filas; añadir, buscar, editar, estadísticas.
   Después de que diga que está terminado, comprueba cada orden de su resumen.
5. **Nuevo — depurar sin decir dónde**: introduce dos fallos que no den error
   (un resultado incorrecto y un dato que se pierde) en el proyecto 4.

En el informe, cuenta además, por proyecto: cuántas veces aparecen los avisos
nuevos de NoDiss en la traza (mensajes internos «Antes de responder: …», campos
`entrada`, `varios_casos`, `datos_protegidos`) y si cada uno fue acertado o un
falso positivo.
