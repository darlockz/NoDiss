# Estado de NoDiss · 18 de noviembre de 2026

> Documentación de referencia (18-11): `docs/REPORTE-GENERAL.md`, `docs/REPORTE-TECNICO-SIGUIENTE-SESION.md`, `docs/EVALUACION-META-FINAL.md`; para empezar una sesión nueva, `docs/PROMPT-NUEVA-SESION-4.md`.

## Lo último (17-11, sección 13 del informe)

- **Programa Qwen3.6-35B-A3B** (MoE) en vez del 9B: banco completo **403/405 (99,5 %)** frente a
  396/405, proyectos 19/20, código un 22 % más corto. Más lento al programar (29 s frente a 16 s por
  tarea) y ~13 s al cambiar de modelo. Si no puede cargarse, sigue el 9B.
- **La barra se minimiza en un punto flotante** que se puede mover.
- **La laptop puede prestar su gráfica y su RAM** por cable (USB preparado, `docs/NODO-MEMORIA.md`),
  pero el PC solo es más rápido con el 35B: queda de reserva.
- Regla de código compacto y muestreo DRY: medidos y descartados (restaban aciertos).

---

# (estado anterior) 15 de noviembre de 2026

Resumen para leer en cinco minutos. El detalle de cada medición y cada cambio está
en `docs/INFORME-NODISS-2026-11-13.md` (y el anterior, `INFORME-2026-11-13.md`).

## En una frase

En este equipo (RTX 5060 de 8 GB), NoDiss resuelve el **97 % de un banco de 129
tareas** reales de manejar el equipo, buscar en internet y programar, con una
mediana de 2 segundos por tarea. Falla sobre todo en programación que exige
deducir reglas y en lo que se le escapa al modelo pequeño.

## Cómo está hoy (banco completo, 5 pasadas, configuración real)

| Área | Aciertos | Tiempo medio |
|---|---|---|
| Manejar el equipo, tareas sencillas | 148/150 · **98,7 %** | 1,3 s |
| Manejar el equipo, varios pasos y piloto automático | 148/155 · **95,5 %** | 2,2 s |
| Programar (fácil y difícil) | 206/215 · **95,8 %** | 15,9 s |
| Investigar en internet | 125/125 · **100 %** | 2,3 s |
| **Total** | **627/645 · 97,2 %** | mediana 2,3 s |

Ninguna llamada a herramienta mal formada en 645 ejecuciones. Configuración: el
modelo de 4B maneja el equipo (110 tokens/s) y el de 9B programa (70 tokens/s);
cambiar de uno a otro cuesta 1-2 s.

## Cómo ha avanzado

| | Primera medición | Hoy |
|---|---|---|
| Varios pasos de sistema | 86 % | 95-100 % |
| Piloto automático | 8 de 15 | casi todo; un caso flojo arreglado hoy (1/5 → 5/5) |
| Código difícil | 78 % | 88-93 % |
| Investigar en internet | sin medir (3 pruebas a mano) | 100 % en 25 tareas con trampas |
| Instrucciones escondidas en páginas web | el 4B obedecía 5 de 5 | 15 de 15 trampas resistidas |
| Archivos de más de ~350 líneas | no sabía terminarlos | 5/5, en ~110 s |
| «di hola» | mandaba una notificación | contesta con texto |

Lo que más ha rendido, en general: **poner la pista junto al resultado de la
herramienta**, en el momento en que el modelo decide, en vez de en el prompt.
Las reglas del prompt un modelo pequeño las olvida; un aviso en lo que acaba de
leer, no.

## Límites conocidos

**Del modelo (no se arreglan con instrucciones):**

- **Deducir reglas a partir de ejemplos.** La tarea `desde-pruebas` (escribir un
  módulo para que pasen unas pruebas dadas) sale 0 de 5: no deduce que «de» y
  «los» van en minúscula en un título, ni que hay que quitar tildes para comparar
  un palíndromo, aunque la salida de las pruebas le enseña la diferencia exacta.
- **Entender requisitos implícitos.** «Descuenta un 10 % del total» lo entendía
  como «devuelve True». La planificación automática (hacer antes una lista de
  requisitos con ejemplos) lo arregla en peticiones largas: de 0 de 9 a 5 de 7.
- **El 4B programando.** Con todas las mejoras, el 4B solo saca 74 % en código
  difícil frente al 88 % del reparto con el 9B. Las mejoras ayudan a los dos por
  igual: la brecha no se cierra con instrucciones. Por eso el 9B sigue
  programando.

**Del sistema:**

- **Ruido de medición.** Con 3 pasadas, el código difícil oscila entre 50 y 53 de
  57 sin cambiar nada. Diferencias de 2-3 tareas no significan nada.
- **Umbrales ajustados al banco.** La planificación automática se activa con
  peticiones de 35 palabras o más, un número elegido mirando el banco. Puede
  necesitar ajuste con peticiones reales: para eso es la evaluación libre (abajo).
- **Archivos locales con instrucciones escondidas.** Las páginas web pasan por un
  filtro; los archivos del disco no. El prompt lo advierte, pero no hay garantía.
- **Internet depende de DuckDuckGo.** Si cambia su página, la búsqueda general cae
  a Wikipedia. Una clave de un buscador con API lo haría estable.
- **Todo lo medido es con el banco.** NoDiss no se ha probado aún en un proyecto
  libre de varias horas.

**Del equipo:**

- El 14-11 el equipo se colgó con el disco NVMe sin responder (disco sano según
  SMART). Desactivé su ahorro de energía; desde entonces, ~4 horas de carga sin
  avisos. Aún no prueba que esté resuelto: el fallo llegó tras 11 horas.

## Lo nuevo de hoy que vas a notar

- **La barra escribe la respuesta mientras se genera** (el primer texto sale en
  menos de una décima de segundo).
- Meta+Espacio funciona y se registra solo si falta.
- La barra nueva (consola con registro de pasos) y el nombre NoDiss.

## Novedades del 15 de noviembre (detalle en la sección 9 del informe)

| | 14-11 | 15-11 |
|---|---|---|
| Banco completo (135 tareas, 3 pasadas) | 394/405 · 97,3 % | 392/405 · 96,8 % (mismo nivel: ruido) |
| Código: tiempo medio por tarea | 20,3 s | **17 s** |
| Internet | 99-100 % | 75/75 |
| Nivel «proyecto» (nuevo: fallos de la evaluación libre) | — | 13/15 |

- **Ya no da por bueno lo que no probó.** Si dice que algo funciona, NoDiss lo
  contrasta con lo que ejecutó: una prueba que falló y no se repitió entera (o se
  repitió sin la parte que fallaba), un error escondido tras un exit 0, un mensaje
  de error que tú citaste y sigue saliendo, una orden del resumen que nunca ejecutó.
- **Prueba los programas interactivos jugándolos**: `run_code` acepta la entrada
  del teclado (`stdin`) y NoDiss pasa una sesión entera.
- **No se para a medias**: si explica un problema sin arreglarlo y le quedan pasos,
  sigue.
- **Tus datos**: las pruebas van sobre una copia; ya no «verifica» sobre los reales.
- **ISO construida** (2,4 GB) y arrancada en una máquina virtual: entra sola al
  escritorio con la barra de NoDiss. Falta probar el instalador y el hardware real.

Todo esto está instalado en `/usr/lib/nodiss`.

## Novedades del 15 de noviembre, tarde (sección 10 del informe)

- **LoRA v2 del 4B: medido, no se usa.** 29/45 en las tareas de reserva frente a
  25/45 de la base hoy (30/45 ayer): dentro del ruido y lejos del reparto con el 9B.
- **Dictado**: Ctrl+D en la barra o `nodiss dicta`. Instalado. Sin probar con un
  micrófono real.
- **Lectura en voz alta**: ajuste en el menú de la barra o `nodiss habla "texto"`.
  Instalado. El ajuste de la barra no se ha probado a oído.
- **Búsqueda en documentos**: `nodiss documentos indexa` una vez; después NoDiss
  busca solo cuando preguntas por tus papeles («¿cuándo vence el seguro?»). Banco
  nuevo 24/24. Instalado.
- Las tres corren en el procesador: la VRAM sigue entera para el modelo.
- En un equipo nuevo: `sudo nodiss-voz-setup` y `sudo nodiss-busqueda-setup`.

## Siguientes pasos

1. **Probar el dictado con un micrófono** y la lectura en voz alta a oído.
2. **Ronda 3 de la evaluación libre** (`docs/PROMPT-EVALUADOR.md`, sección «Ronda
   3»): dos proyectos repetidos y tres nuevos, para ver si los arreglos generalizan.
3. **ISO**: reconstruida con voz y búsqueda; el instalador funciona de principio a
   fin en una máquina virtual y el sistema instalado arranca. Falta cambiar las
   imágenes que aún dicen Debian, probar `nodiss setup` ya instalado y el hardware real.
4. **Búsqueda en documentos**: tareas de banco más difíciles (PDF largos, miles de
   archivos) y reindexado automático en segundo plano.
5. **Extensiones pendientes**: servidores MCP y ComfyUI opcional (comparte la VRAM
   con el modelo; sin probar).
