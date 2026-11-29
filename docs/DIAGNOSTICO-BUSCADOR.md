# Diagnóstico: los tres buscadores que escribió Faro

El 13 de noviembre de 2026 se le pidió a Faro «últimas noticias de Costa Rica».
No tenía ninguna herramienta para internet, así que intentó programarse una.
Dejó tres archivos en la carpeta personal; ninguno resolvía la petición.

## Qué falla en cada uno

**`buscador.py`**
- No arranca: la primera línea es el texto «ultimas noticias de costa rica»,
  pegado antes del `#!`. Python da `SyntaxError`.
- Aunque arrancara, raspa Google con una clase CSS inventada (`r.a0r88d`).
  Google no devuelve resultados a un programa así, sino una página de
  consentimiento o con JavaScript: la lista saldría siempre vacía.
- Pide la consulta con `input()`. Faro ejecuta los comandos sin teclado, así
  que no podría usarlo ni funcionando.

**`buscar_noticias.py`**
- Funciona, pero busca en Wikipedia: devuelve títulos de artículos de
  enciclopedia, no noticias. Para «últimas noticias» es la fuente equivocada.
- Solo devuelve títulos, sin dirección ni resumen: no hay nada que leer después.
- No codifica bien la consulta (acentos) y un `except:` vacío oculta cualquier error.

**`navegador.py`**
- Es un navegador interactivo (`input()` en bucle): inservible para Faro por la
  misma razón.
- Pasa el comando entero a minúsculas, direcciones incluidas, y rompe las URL
  que distinguen mayúsculas.
- «Atrás» saca del historial la página actual y la vuelve a cargar, en vez de la anterior.
- Los enlaces relativos se forman pegando textos (`url + href`), lo que da
  direcciones inválidas.
- Imprime el texto de cada `div`, así que el contenido sale repetido muchas veces.

## La causa de fondo

No es un problema de esos archivos. Un modelo de 4B o 9B no puede inventar
sobre la marcha un buscador fiable: no sabe qué sitios bloquean a los programas,
ni qué devuelven de verdad. La capacidad tiene que venir dada como herramienta,
igual que el volumen o los paquetes. Arreglar los scripts no habría servido:
seguirían siendo programas sueltos que el modelo tendría que acordarse de usar.

## Lo que se hizo: herramientas propias

Escrito desde cero en `src/faro/web.py`, solo con la biblioteca estándar:

- **`web_search`**: web general (DuckDuckGo, con Wikipedia de reserva) o
  noticias (RSS de Bing y de Google News). Devuelve título, dirección y resumen.
- **`web_fetch`**: descarga una página y devuelve su texto sin menús, scripts ni
  anuncios, por tramos para páginas largas.
- Solo `http(s)`; se niega a acceder al propio equipo o a la red local.
- Se clasifica como consulta (no pide confirmación ni en modo «preguntar») y se
  apaga con `[web] enabled = false`.
- El prompt le dice a Faro que busque y lea antes de responder, que cite la
  fuente y que no escriba programas para buscar.

Fuentes probadas desde este equipo sin clave: DuckDuckGo HTML, Bing News RSS,
Google News RSS y Wikipedia responden. DuckDuckGo Lite, Brave y Mojeek piden
comprobación anti-robots.

## Prueba con el modelo real (4B, reparto activo)

| Petición | Resultado | Tiempo |
|---|---|---|
| últimas noticias de costa rica | Seis titulares del día, leídos de nacion.com, con la fuente | 6 s |
| última versión estable de Python y cuándo salió | 3.15, con fecha, leído de python.org | 6 s |
| qué es bubblewrap, en dos frases | Definición correcta a partir de los resultados | 2 s |

## Lo que falta

- **No hay tareas de investigación en el banco.** Solo están esas tres pruebas a
  mano. Hace falta un sitio de pruebas local y tareas con respuesta conocida
  (dato en una página larga, fuentes que se contradicen, dato inexistente,
  instrucciones escondidas en una página).
- **Depende de sitios ajenos.** Si DuckDuckGo cambia su página o empieza a pedir
  comprobación, la búsqueda web cae a Wikipedia. Una clave de un buscador con
  API (Brave, por ejemplo) lo haría estable.
- **Páginas que necesitan JavaScript** devuelven poco texto; Faro recibe un
  aviso para probar con otro resultado.
- Los tres archivos originales siguen en la carpeta personal, sin tocar.
