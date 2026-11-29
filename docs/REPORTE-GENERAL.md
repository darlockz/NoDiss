# NoDiss · Reporte general del proyecto (18-11-2026)

Evaluación del estado actual, no crónica. Las crónicas y cada medición están en
`docs/INFORME-NODISS-2026-11-13.md` (secciones 1-13) y `docs/INFORME-2026-11-13.md`.

Leyenda de estado: **[F]** implementado y funcional (comprobado) · **[P]** implementado,
pendiente de pruebas · **[D]** diseñado, no implementado · **[I]** pendiente de investigación
o decisión.

## 1. Objetivo

Un sistema Linux con un modelo de lenguaje local, pulido para **manejar el equipo** y
**escribir código**, fusionados de la mejor manera posible. Tiene que funcionar con
fiabilidad y rapidez en hardware de consumo, con 8 GB de VRAM como referencia.

Prioridades del usuario, en orden:
1. Tasa de aciertos.
2. Código compacto.
3. Rapidez.

«Es más fácil» no vale como motivo para elegir algo.

## 2. De dónde partimos

- **Base del sistema:** Debian 13 «trixie» con KDE Plasma 6 (Wayland).
- **Motor de inferencia:** llama.cpp (`llama-server`) con CUDA, en una RTX 5060 de 8 GB, con un
  Ryzen 5 7600 y 16 GB de RAM.
- **Modelo base:** la familia **Qwen3.5** (Apache 2.0), en cuantización Q4_K_M de unsloth.
  - El 4B maneja el equipo, a ~110 tok/s.
  - El 9B programaba, a ~70 tok/s.
  - Se eligió por su llamada a herramientas fiable sin «thinking» y porque cabe en 8 GB (ver
    `docs/INVESTIGACION-MODELO.md`).
- **El nombre:** el proyecto se llamó «Faro» hasta el 13-11 y luego pasó a NoDiss.

## 3. Arquitectura elegida (resumen)

```
Meta+Espacio / punto flotante   terminal (nodiss "…")   temporizador 6 h (piloto automático)
            └──────────────── Agent (Python, solo biblioteca estándar) ────────────────┘
                 bucle: modelo → llamada a herramienta → política → herramienta → comprobaciones
                     │                                   │
   llama-server (router, 127.0.0.1:8642)     policy.py: seguro / modifica / elevado /
   usuario nodiss-llm, sin red ni /home      peligroso / bloqueado × modo (preguntar / auto / piloto)
   4B ↔ Qwen3.6-35B-A3B (9B de respaldo)                 │
                                         tu usuario  ·  pkexec → nodiss-root (lista cerrada como root)
```

- **Agente propio** en Python, solo con la biblioteca estándar: sin dependencias que se rompan.
  Tiene 20 herramientas: shell, `run_code` aislado con bubblewrap, archivos, web, paquetes,
  servicios, ajustes del escritorio, energía, documentos, memoria y notificaciones.
- **Seguridad en tres capas:**
  1. Permisos del sistema: root solo a través de `nodiss-root`, con una lista cerrada de acciones.
  2. Un techo de autonomía en `/etc/nodiss/policy.toml`, que solo root puede cambiar.
  3. Un clasificador de comandos.
  El servidor del modelo corre con otro usuario, sin red y sin ver tu carpeta personal.
- **Interfaz:**
  - La barra PyQt6 (Meta+Espacio), que se minimiza en un punto flotante.
  - La línea de órdenes `nodiss`.
  - El piloto automático, cada 6 h.
  - Dictado (whisper.cpp) y lectura en voz alta (Piper), en el procesador.
- **Comprobaciones deterministas junto al resultado de cada herramienta.** Es lo que más ha
  rendido. Por ejemplo:
  - contraste de «funciona» con lo que realmente se ejecutó;
  - aviso si un juego nunca llega a ganarse;
  - una edición fallida enseña el archivo tal como está;
  - detector de bucles.

## 4. Lo conseguido, por áreas

| Área | Resultado | Estado |
|---|---|---|
| Manejar el equipo (ajustes, apps, paquetes, servicios, archivos) | banco básico 90/90 y difícil 110/111 (×3) | [F] |
| Internet (buscar, leer páginas, no obedecer instrucciones escondidas) | 75/75 (×3) | [F] |
| Programar (escribir, ampliar, arreglar, depurar; Python, bash, C, HTML, SQL) | 128/129 (×3) con el 35B; 94 % con el 9B | [F] |
| Proyectos medianos (4 tareas tipo evaluación libre) | 19/20 (×5) con el 35B; 83 % con el 9B | [F] |
| Banco completo de 135 tareas | **403/405 (99,5 %)** con lo instalado | [F] |
| Seguridad (techo, nodiss-root, clasificador, datos de la persona en copia) | sin incidentes en el banco; 0 datos tocados en la ronda 3 | [F] |
| Barra con presencia, temas y punto flotante en Wayland | probado en el escritorio real (el arrastre con ratón, por partes) | [F] |
| Dictado con detector de voz, idioma elegible | el usuario confirma que mejoró | [F] |
| Búsqueda en documentos (EmbeddingGemma) | banco propio 24/24, que son tareas fáciles | [F] |
| Piloto automático desatendido, cola de pendientes | probado en el banco; poco uso real | [P] |
| ISO (live-build y Calamares con marca propia) | arranca en QEMU; `nodiss setup` se configura solo en la VM | [P] (falta hardware real) |
| `nodiss setup` adaptativo (4B + 35B o 9B según VRAM y RAM) | simulado en el PC; en la VM con perfil CPU | [P] |
| La laptop como nodo de memoria (llama.cpp RPC por cable) | funciona; más lento que el PC solo | [F], queda de reserva |
| «El código como contexto» (edición fallida muestra el archivo) | pruebas en verde; banco de comprobación en marcha | [P] |

## 5. Decisiones técnicas importantes

| Decisión | Por qué |
|---|---|
| **llama.cpp** como motor | Formato GGUF y CUDA/Vulkan/CPU con un mismo motor. Permite poner los expertos de un MoE en la RAM (`n-cpu-moe`), tiene modo router para cambiar de modelo y RPC entre equipos. No hay otro motor que cubra todo eso en 8 GB. |
| **Reparto de modelos**: uno pequeño maneja el equipo y otro programa | El 4B es rápido y suficiente para el sistema; programar pide más modelo. El router cambia según la petición. |
| **Qwen3.6-35B-A3B** (MoE) para programar en lugar del 9B (17-11) | +3,7 puntos en código, +7 en proyectos y −22 % de tokens. El precio: más lento (29 frente a 16 s por tarea de código) y ~13 s por cambio de modelo. Los expertos de 30 capas van en RAM. |
| **Sin regla de «código compacto» en las instrucciones** | Medida: el 9B recortaba lo pedido (varios-archivos 2/10 frente a 6/10). El 35B escribe más corto sin regla. |
| Sin `presence_penalty` ni DRY | Medidos: los dos restan aciertos. Las opciones quedan en la configuración, apagadas. |
| Sin LoRA del 4B (v1, v2) | No mejoran a la base de forma demostrable. Un LoRA del 35B o del 9B no cabe en 8 GB. |
| Comprobaciones **en el código** antes que instrucciones | Un aviso «antes de responder» no actúa si el turno agota los pasos; la pista junto al resultado de la herramienta sí. |
| `rm` pide confirmación, nunca se convierte en Papelera a escondidas | No se salta una decisión de la persona. |
| La laptop por RPC queda como reserva | Medido: 30 tok/s con ella frente a 44,5 con el PC solo. Solo compensa si falta RAM. |

## 6. Problemas resueltos y pendientes

**Resueltos y medidos:**
- llamadas mal formadas (0 en 405);
- ediciones con comillas o barras de más;
- datos de la persona destruidos por las pruebas, ahora sobre copia;
- juegos dados por buenos sin ganar;
- bucles de repetición;
- Bluetooth en el dictado;
- comprobaciones del banco injustas.

**Pendientes:**
- **Afirmaciones falsas de éxito** en proyectos largos: eran 4-5 por proyecto en la ronda 3.
  No se ha vuelto a medir con el 35B. [I]
- **Proyectos que no se terminan solos:** la aventura de texto no se terminaba; los turnos agotan
  los 25 pasos. Con el 35B solo se ha medido en el banco (5/5), no en la evaluación libre. [I]
- **Velocidad al programar y cambio de modelo de ~13 s.** [I]
- **Presión de RAM con el 35B:** pico de 12,9 GB y 2,5 GB de swap del resto del sistema durante
  el banco. [P]
- **ISO sin probar en hardware real.** El driver de NVIDIA no se instala solo, e ISO y PC usan
  compilaciones de llama.cpp distintas. [P]/[D]
- **Contexto de 32k:** no hay comprensión de repositorios grandes (mapa del código, git, servidor
  de lenguaje). [D]

## 7. Estado real

Un sistema **utilizable a diario en este PC**: maneja el equipo, investiga y escribe código
pequeño y mediano con aciertos altos y con seguridad. **No está terminado** respecto a la meta:
- la integración con el sistema es amplia, pero reactiva (A);
- programar proyectos grandes y largos de forma autónoma sigue sin conseguirse (B);
- la instalación universal solo está probada en este PC y en una máquina virtual (C).

La evaluación detallada está en `docs/EVALUACION-META-FINAL.md`.
