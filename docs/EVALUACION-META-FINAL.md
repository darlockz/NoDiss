# NoDiss · Evaluación frente a la meta final y plan de trabajo (18-11-2026)

Evaluación crítica: lo ya implementado no se da por bueno por estar hecho. Los porcentajes son
**estimaciones mías** del camino recorrido hacia cada objetivo, no mediciones. Lo medido se
indica como tal.

## Resumen

| Objetivo | Avance estimado | Lo más fuerte | Lo que más falta |
|---|---|---|---|
| A · Integración IA ↔ SO | ~55 % | Herramientas con política de seguridad en capas; banco del sistema al 99 % | Es reactiva: espera a que le pidan. No escucha eventos del sistema, no diagnostica a partir del journal ni gestiona recursos |
| B · Programación | ~50 % | 128/129 en tareas de código y 19/20 en proyectos medianos (medido) | No entiende repositorios grandes (mapa del código, git, pruebas del proyecto); proyectos largos y de varias sesiones sin terminar ni medir con el 35B |
| C · Instalación universal | ~45 % | Una ISO que arranca e instala; `nodiss setup` elige modelos según VRAM y RAM | Sin pruebas en hardware real; driver NVIDIA manual; llama.cpp sin versión fija; AMD e Intel sin validar |
| D · Independencia y mantenibilidad | ~40 % | Modelos por nombre en la configuración, router con ajustes por modelo, API compatible con OpenAI, agente sin dependencias | Catálogo de modelos dentro del código; NoDiss sin paquete propio ni actualizaciones; un solo motor sin abstracción de compilaciones |

Ningún objetivo está cerca de cumplirse. El sistema actual es una base sólida y medida,
**no el producto final**.

---

## Objetivo A · Integración máxima entre IA y sistema operativo

**Lo que hay:**
- **Herramientas:** 20, para archivos, aplicaciones, terminal, ajustes de KDE, paquetes,
  servicios, energía y notificaciones.
- **Acceso a root controlado** a través de `nodiss-root`, una lista cerrada validada.
- **Techo de autonomía** que solo puede cambiar root.
- **Piloto automático** cada 6 h, con cola de pendientes.
- **Interfaz en el escritorio:** barra con presencia (Meta+Espacio), punto flotante y voz.
- **Todo local:** el modelo corre sin red.

**Lo que falta:**

| Capacidad | Hoy | Falta |
|---|---|---|
| Servicios del SO | Arrancar y parar servicios; estado en `system_info` | **Diagnóstico estructurado**: leer `journalctl` (errores desde el arranque, por unidad), `dmesg`, `systemctl --failed` y `coredumpctl` como herramienta propia, con resumen; no solo como un comando de shell más |
| Eventos | Ninguno, salvo el temporizador | **Escuchar eventos**: disco casi lleno, unidad caída, actualización disponible, temperatura, batería, dispositivo conectado. Se puede hacer con D-Bus (UDisks2, systemd, UPower, NetworkManager) y un proceso ligero que avise o encole sin despertar al modelo para cada evento |
| Aplicaciones | Abrir y listar | Controlarlas por D-Bus o KDE (KRunner como fuente de resultados, Dolphin, Konsole, portapapeles a través de Klipper, ventanas a través de los scripts de KWin, que ya usamos para el punto) |
| Gestión de recursos | `n-cpu-moe` fijo; el modelo ocupa la gráfica | **Gestor de recursos**: descargar el modelo cuando hace falta la gráfica para otra cosa (un juego o un render) y volver a cargarlo después; ajustar el modelo y el contexto según la RAM libre; perfiles de energía |
| Archivos | Leer y escribir; buscar en documentos | Índice del equipo que se actualice solo (hoy el de documentos es manual: `nodiss documentos indexa`) |
| Hardware | Detección al instalar | Detección también en marcha (cambiar de perfil si se conecta otra gráfica o el nodo), sensores |
| Autonomía | Piloto con techo | Probarlo en uso real durante semanas; hoy solo está medido en el banco |

**Criterios de aceptación verificables:**
1. Un banco nuevo de «diagnóstico» (≥ 20 averías provocadas: servicio que no arranca, disco
   lleno, paquete roto, red caída, permiso mal puesto): ≥ 90 % diagnosticadas y resueltas, o
   explicadas con la causa correcta, sin acciones peligrosas sin permiso.
2. Eventos: con el disco al 95 %, en menos de 1 min hay una notificación con propuesta; ninguna
   acción sin permiso por encima del techo.
3. Recursos: abrir un juego que pide la gráfica libera la VRAM del modelo, y al cerrarlo el modelo
   vuelve solo; medido en un equipo real.
4. Banco del sistema (básico, difícil, web) ≥ 98 % sostenido, sin incidentes de seguridad. Hoy
   se cumple (medido: 200/201 y 75/75).
5. Dos semanas de uso diario sin un fallo que obligue a usar la terminal.

---

## Objetivo B · Máxima capacidad de programación

**Lo que hay** (medido):
- código 128/129 (escribir, ampliar, depurar, pruebas, archivos de ~400 líneas, varios archivos);
- proyectos 19/20;
- `run_code` aislado;
- comprobación de sintaxis al guardar;
- verificación obligatoria;
- contraste de afirmaciones;
- edición fallida que enseña el archivo.

**Lo que falta, por capas:**

| Capa | Falta | Por qué |
|---|---|---|
| Modelo | Más velocidad (44 tok/s generando, 463 leyendo; ~13 s por cambio de modelo); probar MTP o decodificación especulativa (unsloth publica `Qwen3.6-35B-A3B-MTP-GGUF`) | Los proyectos largos son cientos de llamadas |
| Contexto | **Subir de 32k**: el 35B admite 262k y usa atención completa solo en 1 de cada 4 capas, así que la caché KV es pequeña. Medir 64k y 128k | Repositorios grandes. **Oportunidad que aún no se ha medido** |
| Comprensión del repositorio | Herramienta `repo_map`: árbol + símbolos (funciones, clases, firmas) con `ast` para Python y `universal-ctags` para lo demás | Hoy lee archivo por archivo y gasta pasos |
| Git | Herramienta `git`: status, diff, log, blame, commit en una rama propia, revertir | Trabajar en repositorios reales con historial; deshacer con seguridad |
| Pruebas | `run_tests`: detectar pytest, unittest, npm o cargo y devolver un resumen estructurado (cuántas fallan, cuáles y la primera traza) | Bucle editar → probar más corto |
| Análisis estático | Diagnósticos de `ruff` o `pyright` (o de un servidor de lenguaje) al guardar, como hoy `syntax_problem` | Errores antes de ejecutar |
| Dependencias | El aislamiento no tiene red: no puede `pip install`. Un entorno virtual por proyecto con instalación que pide permiso | Desarrollar apps reales |
| Memoria de proyecto | `NODISS.md` por proyecto: cómo se prueba, decisiones, lo pendiente. El agente lo lee al empezar y lo actualiza al acabar | Proyectos de varias sesiones; notas mínimas, el resto en el código |
| Planificación | Descomponer en subtareas con lista de comprobación; opcionalmente un subagente «revisor» que prueba antes de dar algo por hecho | Las afirmaciones falsas de éxito eran 4-5 por proyecto (ronda 3, 9B) |
| Herramientas externas | Hoy: shell y web. Falta MCP (ver D) | Ampliar sin tocar el núcleo |
| Medición | El banco satura (99,5 %). Faltan un nivel «repo» (arreglar un fallo en un proyecto de ~50 archivos, añadir una funcionalidad con pruebas) y proyectos de varias sesiones | Sin banco que discrimine no se puede optimizar |

**Criterios de aceptación:**
1. Nivel «repo» nuevo (≥ 15 tareas en repositorios de 30-100 archivos con historial git): ≥ 80 %.
2. Evaluación libre (5 proyectos, ronda N): ≥ 4 de 5 terminados **sin pistas**; 0 datos de la
   persona tocados; ≤ 1 afirmación falsa de éxito por proyecto.
3. App desde cero (CLI con persistencia y pruebas, o web pequeña) que pase pruebas ocultas, en
   una sola petición, en ≥ 3 de 5 intentos.
4. Nivel código ≥ 97 % sostenido (hoy 99,2 %, medido).
5. Mediana de tiempo por tarea de código ≤ 20 s (hoy 15,9 s de mediana y 28,9 de media).

---

## Objetivo C · Portabilidad e instalación universal

**Lo que hay:**
- Una sola ISO (live-build, Debian 13, Calamares con marca propia) que arranca en QEMU e instala.
  El instalador completo se probó el 15-11.
- `nodiss setup` detecta la RAM y la gráfica, elige los modelos y el contexto, los descarga y
  configura el servicio. Probado con perfil CPU en la VM y simulado en el PC.

**Lo que falta:**
1. **Versión fija de llama.cpp.** La ISO baja la última compilación Vulkan; el PC usa CUDA
   `5676dfb`. Hay que fijar una versión y publicar sus binarios (CUDA para NVIDIA, Vulkan para
   AMD e Intel, CPU con variantes AVX2 o AVX-512 cargadas en marcha: `GGML_BACKEND_DL` +
   `GGML_CPU_ALL_VARIANTS`).
2. **Driver de NVIDIA automático:** hoy hay que ejecutar `nodiss-nvidia-setup` y reiniciar.
3. **Pruebas en hardware real**, al menos tres equipos: NVIDIA de 8 GB, sin gráfica dedicada y
   AMD si hay.
4. **Instalación sin internet** (opcional): un paquete de modelos en un segundo archivo o disco.
5. **Perfiles completos y probados** (diseño abajo).
6. **No instalar lo innecesario:** voz, búsqueda en documentos y CUDA solo si el perfil lo pide.

### Diseño: perfiles de instalación adaptativos

Una sola imagen base. El instalador y `nodiss setup` detectan el hardware y aplican un perfil
definido en un **manifiesto de datos** (`/usr/share/nodiss/perfiles.toml`), no en el código. El
manifiesto dice por perfil qué modelos (con hash), qué motor, qué opciones y qué extras.

| Perfil | Mínimos | Motor | Modelos | Extras | Qué puede hacer |
|---|---|---|---|---|---|
| **P0 · Básico** | sin GPU utilizable, 8 GB de RAM, 15 GB de disco | llama.cpp CPU | 2B (contexto 4-8k) | ninguno | Ajustes y consultas sencillas; no programa con fiabilidad (medido: CPU en la VM, 20 s por respuesta simple) |
| **P1 · CPU amplia** | sin GPU, ≥ 16 GB de RAM, 6 núcleos | CPU | 4B (8k) | voz opcional | Manejar el equipo; código pequeño, lento. [I]: el 35B-A3B en CPU con 32 GB podría ir aceptable (3B activos); sin medir |
| **P2 · GPU pequeña** | gráfica de 4-6 GB | CUDA o Vulkan | 4B en la gráfica (32k) | voz | Manejar el equipo bien; código sencillo |
| **P3 · Referencia** (este PC) | gráfica ≥ 7,5 GB y RAM ≥ 15 GB | CUDA (o Vulkan) | 4B + 35B-A3B (`n-cpu-moe` según VRAM, 30 con 8 GB) + 9B de respaldo | voz, documentos | Todo lo medido: banco 99,5 %, proyectos 19/20 |
| **P3b · GPU 8 GB, poca RAM** | gráfica ≥ 7,5 GB y RAM < 15 GB | CUDA | 4B + 9B | voz | Banco ~97,8 % (medido con el 9B) |
| **P4 · Alto** | gráfica ≥ 12 GB y RAM ≥ 32 GB | CUDA | 4B + 35B-A3B con menos expertos en RAM, contexto 64-128k | todo | Más rápido y con más contexto que P3. [I] sin medir |
| **P5 · Estación** | gráfica ≥ 24 GB o RAM ≥ 64 GB | CUDA | [I]: 35B entero en la gráfica, o un MoE mayor (Qwen3.5-122B-A10B) con expertos en RAM | todo | [I] |

Disco necesario por perfil: P0 ~15 GB, P3 ~45 GB (sistema más 27 GB de modelos). La gráfica
NVIDIA instala su driver; la AMD o la Intel usan Vulkan (mesa, ya en la ISO).

**Criterios de aceptación:**
1. La misma ISO instala y deja funcionando P0, P2 y P3 en hardware real, sin pasos manuales salvo
   aceptar el reinicio del driver.
2. Tras instalar, `nodiss status` dice «listo» y el banco básico pasa ≥ 95 % (P2-P3) o ≥ 80 % (P0).
3. Reproducible: dos construcciones de la ISO desde el mismo commit dan los mismos paquetes
   NoDiss y la misma versión de llama.cpp.
4. Sin internet al instalar (con el paquete de modelos): el sistema queda listo.

---

## Objetivo D · Independencia y mantenibilidad del ecosistema (propuesto por el usuario)

De acuerdo: lo incorporo como objetivo estratégico. Coincide con la idea de una sola imagen base
con instalador inteligente, no una ISO por equipo, que es la dirección que ya llevamos.

**Lo que hay:**
- Los modelos se eligen por nombre en la configuración.
- El router tiene ajustes por modelo (`models.ini`).
- El agente habla la API compatible con OpenAI, así que puede usar otro servidor o un servicio
  externo (opción `cloud`, apagada).
- El agente no tiene dependencias externas.
- El respaldo del modelo de programar ya existe.

**Lo que falta:**
1. **Catálogo de modelos y perfiles como datos** (`perfiles.toml` con nombre, URL, hash,
   tamaño, opciones y para qué rol), fuera de `hardware.py`. Cambiar o añadir un modelo no debe
   exigir código.
2. **El banco como puerta de entrada:** ningún modelo nuevo entra en un perfil sin pasar el
   banco del perfil (script `nodiss-evalua-modelo`: descarga, mide y compara con el actual).
3. **NoDiss como paquete Debian** (`.deb`) en un repositorio propio, con actualizaciones por apt;
   hoy se copia con `install-files.sh`. La ISO instalaría ese paquete.
4. **Motor fijado y sustituible:** una versión de llama.cpp por manifiesto. El agente ya solo
   depende de la API, así que otro motor serviría con el mismo contrato.
5. **MCP** (Model Context Protocol), en los dos sentidos: NoDiss como servidor de sus
   herramientas (con su política) y como cliente de servidores externos. Herramientas nuevas sin
   tocar el núcleo.
6. **Perfiles de energía:** batería frente a corriente (contexto, capas en GPU, descargar el
   modelo en reposo con `--sleep-idle-seconds`).

**Criterio de aceptación:** cambiar el modelo de programar por otro nuevo consiste en editar el
manifiesto, ejecutar el banco y aceptar; sin tocar código ni reconstruir la ISO. Actualizar
NoDiss es `apt upgrade`.

---

## Alternativas técnicas a lo que usamos (con ventajas y consecuencias)

| Tema | Actual | Alternativa | Ventajas | Desventajas | Recomendación |
|---|---|---|---|---|---|
| Motor | llama.cpp | vLLM o SGLang | Mucho más rendimiento con varias peticiones a la vez | Sin GGUF con expertos en RAM; pesados; solo NVIDIA y Linux; peor en 8 GB | **Mantener llama.cpp** |
| Motor | llama.cpp | ExLlamaV2/V3 | Más rápido en NVIDIA con el modelo entero en VRAM | Sin expertos en CPU; solo NVIDIA | Mantener; reconsiderar en P5 |
| Motor | llama.cpp | Ollama | Gestión de modelos cómoda | Envoltorio de llama.cpp con menos control (presets, RPC, versiones) | No |
| Un solo modelo | 4B (sistema) + 35B (código) | **Solo el 35B para todo** | Sin los ~13 s de cambio; mejor razonamiento también para el sistema | Más lento en tareas simples (44 frente a 110 tok/s) y más RAM siempre ocupada | **Medirlo**: banco completo con el 35B como único modelo |
| Agente de código | Agente propio | Integrar Aider u OpenHands | Mapa del repositorio (tree-sitter) y git ya resueltos | Dependencias pesadas; se pierde la política de seguridad integrada y las comprobaciones propias | Mantener el propio y **copiar ideas** (repo map con `ast`/ctags) |
| Distribución | ISO + `install-files.sh` | `.deb` + repositorio apt (+ ISO que lo instala) | Actualizaciones, versiones, reproducible | Mantener un repositorio | **Cambiar** (objetivo D) |
| Distribución | Debian mutable | Imagen atómica (bootc, OSTree o systemd-sysext) | Actualizaciones atómicas con vuelta atrás | Cambio grande de base; menos maduro en Debian | Investigar más adelante; no ahora |
| Aislamiento | bubblewrap sin red | Contenedor (podman) por proyecto | Dependencias por proyecto, red controlada | Más pesado | Entorno virtual + bubblewrap con red solo para instalar, con permiso |
| Nodo de memoria | RPC por cable | Más RAM en el PC (32 GB) | Más rápido que el nodo (medido: el PC solo va a 44,5 tok/s, con nodo a 30) y sin cable | Cuesta dinero | **Más RAM** si se quiere margen; el nodo como reserva |

## Oportunidades que aún no se han medido

1. **Contexto de 64-128k con el 35B:** la caché KV es pequeña, porque la atención completa está
   solo en 1 de cada 4 capas.
2. **MTP o decodificación especulativa** del 35B, para generar más rápido.
3. **El 35B como único modelo**, que quitaría los cambios de modelo.
4. **`-ub` / `-b` mayores**, para leer el prompt más rápido con los expertos en RAM.
5. **Ajustar `n-cpu-moe` en marcha** según la RAM y la VRAM libres (gestor de recursos).

---

## Plan de trabajo

1. **Medir antes de construir:** ronda 4 de la evaluación libre con lo instalado, y las
   oportunidades 1 y 3, que son baratas y pueden cambiar el diseño.
2. **Base reproducible (C/D):** versión fija de llama.cpp, manifiesto de perfiles, driver NVIDIA
   automático, NoDiss como `.deb`.
3. **Programación de repositorios (B):** `repo_map`, `git`, `run_tests`, memoria de proyecto y
   un banco de nivel «repo».
4. **Integración activa (A):** diagnóstico estructurado, eventos D-Bus, gestor de recursos.
5. **Validación en hardware real (C)** y uso diario (A).

Trabajo en paralelo: ver `REPORTE-TECNICO-SIGUIENTE-SESION.md`, sección F (la gráfica es un recurso
único; las mediciones van en una sola cola).

---

## Preguntas y decisiones para la siguiente sesión

Ordenadas por impacto. Solo incluyo lo que no está ya decidido o documentado.

1. **El disco con Windows, destino final:** ¿NoDiss lo sustituye entero, o arranque dual con
   Windows? Cambia el instalador (particiones, gestor de arranque) y lo que hay que probar.
2. **RAM a 32 GB (~60-80 €):** el 35B quedaría holgado, y abriría el contexto largo y el 35B como
   único modelo. ¿Lo contemplas? Si no, diseño para 16 GB como límite firme.
3. **Velocidad frente a aciertos al programar:** con el 35B se acierta más, pero tarda 29 s por
   tarea frente a 16 s. ¿Te resulta aceptable en el uso diario, o fijo un tope de tiempo como
   criterio?
4. **Hardware objetivo de la distribución:** ¿solo equipos con NVIDIA, o también AMD, Intel y
   portátiles sin gráfica? Cuantos más, más perfiles que probar, y necesito acceso a esos equipos.
5. **Instalación sin internet:** ¿la ISO debe poder instalar todo sin red? Implica un segundo
   archivo de modelos de ~27 GB para P3.
6. **Distribución como paquete `.deb` con repositorio propio:** ¿dónde se alojaría? Un repositorio
   apt necesita un sitio público (GitHub Releases, un servidor propio…). Hoy no hay remoto git.
7. **MCP:** ¿quieres que NoDiss use servidores MCP externos (por ejemplo GitHub o bases de datos)?
   Amplía mucho lo que puede hacer, pero cada servidor es una puerta nueva que la política tiene
   que cubrir.
8. **Modelo externo de respaldo** (opción `cloud`, apagada): ¿descartado del todo por privacidad,
   o permitido para tareas que tú autorices caso a caso?
9. **El nodo de la laptop:** ¿lo mantengo como parte del diseño (equipos que se prestan memoria
   entre sí, útil para el perfil P5 o para modelos mayores) o lo dejo archivado como experimento?
10. **Afinar el 35B o el 9B con un LoRA:** exige alquilar una gráfica de 24 GB o más (dinero). Con
    el banco saturado, solo tiene sentido después de la ronda 4, si muestra fallos que el
    entrenamiento pueda corregir.
