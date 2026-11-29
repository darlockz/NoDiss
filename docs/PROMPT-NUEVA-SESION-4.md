Continúas el proyecto NoDiss. Lee esto entero antes de hacer nada.

Meta: un Linux (Debian 13 + KDE Plasma 6) con un modelo de lenguaje local que maneje el equipo y
programe con fiabilidad y rapidez en hardware de consumo, integrados al máximo (objetivo A),
programando con la mayor capacidad posible (B), instalable en cualquier equipo con perfiles
adaptativos desde una sola imagen (C) y modular y mantenible (D). Prioridad: tasa de aciertos,
luego código compacto, luego rapidez. «Es más fácil» o «ya está hecho» no son motivo para elegir
algo.

Lee, en este orden:
1. docs/REPORTE-GENERAL.md: qué es, qué está hecho y probado, qué no.
2. docs/REPORTE-TECNICO-SIGUIENTE-SESION.md: arquitectura, versiones, archivos, cómo trabajar y
   las próximas tareas priorizadas (sección F, con el reparto en paralelo).
3. docs/EVALUACION-META-FINAL.md: evaluación frente a A, B, C y D, perfiles, criterios de
   aceptación y las preguntas abiertas para el usuario.
4. La historia medida está en docs/INFORME-NODISS-2026-11-13.md (sección 13 es lo último); solo
   si necesitas el detalle de una medición.

Reglas que no cambian:
- El código es la fuente de verdad: lee el archivo y su `git log -p` antes de fiarte de los docs.
- Mide antes y después de cada cambio con el banco (bench/README.md). Lee las trazas de los
  fallos antes de culpar al modelo. Una sola cosa contra la gráfica a la vez.
- Un commit por cambio, pruebas en verde, sin push (no hay remoto). Instala con
  `sudo sh scripts/install-files.sh /`.
- La contraseña de sudo es solo para ti (te la da el usuario aparte). NoDiss, el agente, nunca la
  conoce: no va al repositorio, ni a la configuración, ni a las notas.
- Nunca `pkill -f` ni `pgrep -f` con un patrón que esté en tu propio comando. Si paras
  `nodiss-llm`, que un script lo restaure al salir.
- No toques el disco con Windows del usuario: es el destino final del proyecto.
- El usuario habla español; sus carpetas personales van en inglés.

Empieza comprobando el estado (pruebas, servicio, lo instalado, resultados de
`bench/results/codigo3-zona` y `proyecto5-zona`), plantea al usuario las preguntas de la
evaluación que sigan abiertas y sigue por la sección F del reporte técnico.
