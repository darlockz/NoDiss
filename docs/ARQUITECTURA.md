# Arquitectura

```
 Meta+Espacio        terminal           temporizador (cada 6 h)
      │                  │                      │
  nodiss bar (PyQt6)    nodiss "…"          nodiss autopilot run
      └──────────────────┴──────────┬───────────┘
                                    ▼
                         Agent  (src/nodiss/agent.py)
                 bucle: modelo → llamada → política → herramienta
                        │                         │
                        ▼                         ▼
        llama-server en 127.0.0.1:8642      policy.py clasifica el riesgo
        servicio nodiss-llm, usuario propio,   y decide: ejecutar, preguntar,
        sin red ni acceso a /home            encolar o bloquear
                                                  │
                          ┌───────────────────────┴───────────────┐
                          ▼                                       ▼
              herramientas como tu usuario            pkexec → nodiss-root (root)
              (archivos, apps, ajustes, shell)        lista cerrada: apt, systemctl
```

## Piezas

| Archivo | Qué hace |
|---|---|
| `policy.py` | Clasifica comandos y rutas en seguro / modifica / elevado / peligroso / bloqueado |
| `tools.py` | Las 18 herramientas y la validación de argumentos |
| `web.py` | Búsqueda en internet (DuckDuckGo, noticias por RSS, Wikipedia) y lectura de páginas como texto: tablas con columnas, sin texto oculto ni párrafos que den órdenes a asistentes |
| `agent.py` | El bucle, el recorte de contexto, la guarda contra bucles |
| `llm.py` | Cliente HTTP y recuperación de llamadas escritas como texto |
| `autopilot.py` | Revisión desatendida: recoge el estado y deja actuar al agente con tope |
| `audit.py` | Registro de todo lo intentado y cola de pendientes |
| `hardware.py` | Detecta RAM y GPU y elige modelo y contexto |
| `ui.py`, `cli.py` | Barra gráfica y línea de comandos |
| `system/nodiss-root` | Único camino a root, con acciones y argumentos validados |

## Dónde está el límite de seguridad

En tres capas, de más a menos fuerte:

1. **Permisos del sistema.** El agente corre como tu usuario. Root solo se
   alcanza por `nodiss-root`, que acepta una lista cerrada de acciones (instalar,
   quitar o actualizar paquetes; arrancar o parar servicios), rechaza paquetes
   y servicios esenciales, y pasa por polkit (contraseña, salvo que habilites
   el piloto automático). El servidor del modelo corre con otro usuario, sin
   red y sin ver `/home`.
2. **Techo de autonomía.** `/etc/nodiss/policy.toml` es de root. Tú, y por tanto
   el agente, podéis bajar el modo pero no subirlo por encima de ese techo.
   Cambiarlo exige `sudo` desde una terminal; `nodiss-root` lo rechaza si viene
   de pkexec.
3. **Clasificador de comandos.** Analiza cada línea de shell y toma el peor
   caso de sus partes. Es conservador, pero es análisis de texto: un comando
   ofuscado o un programa desconocido que borre cosas puede pasar como
   «modifica». Por eso los scripts y el código arbitrario se tratan como
   «elevado», y por eso esta capa es la tercera y no la primera.

## Ejecutar código sin riesgo: `run_code`

Para programar, NoDiss necesita ejecutar lo que escribe. Hacerlo con `run_command`
es «código arbitrario» y pide confirmación cada vez. `run_code` lo ejecuta
dentro de bubblewrap: el sistema se ve en solo lectura, la carpeta del proyecto
en escritura, no hay red y el resto de `/home` no existe. Por eso se clasifica
como «modifica» y no pregunta en modo automático. La carpeta debe ser una
subcarpeta de la carpeta personal que no sea de configuración ni credenciales.

## Riesgos conocidos

- En modo automático, un programa no clasificado se ejecuta sin preguntar. Si
  quieres certeza, usa el modo «preguntar».
- Inyección de instrucciones: si NoDiss lee un archivo o una página con texto
  del tipo «ignora lo anterior y…», un modelo pequeño puede obedecer (medido:
  el 4B obedecía 5 de 5 veces una nota visible aunque el prompt lo prohíba).
  Para páginas web hay tres capas: el lector descarta el texto oculto y quita
  los párrafos que dan órdenes a asistentes; y, después de leer internet,
  cualquier acción que cambie algo pide confirmación (o va a la cola sin nadie
  delante), salvo escribir el archivo que la persona nombró. Con eso, las tres
  trampas del banco (`bench/tasks_web.py`) quedan en 15 de 15. Los archivos
  locales no pasan por ese filtro: el prompt lo advierte y la política sigue
  aplicándose, pero no hay garantía. No lo dejes en piloto automático leyendo
  contenido que no controlas.
- Con el modelo externo activado, lo que el agente lee sale de tu equipo.
- `nodiss approve` ejecuta la acción tal como quedó en cola; revísala antes.
