# NoDiss · CSV y programación · 23 de noviembre de 2026

## Qué se ejecutó

El acceso KDE org.nodiss.bar.desktop lanza nodiss bar. /usr/bin/nodiss antepone /usr/lib/nodiss a PYTHONPATH. El paquete se resuelve en /usr/lib/nodiss/nodiss. El árbol activo de desarrollo es /home/nodiss/faro-os en 0bd4fbfb25f64790bc4da34959bda1c8a9a3371e con modificaciones locales. El README adjunto describe la instalación anterior de Faro. La copia de trabajo conserva las modificaciones locales de los archivos editados. El parche está calculado contra sus contenidos actuales.

El comando solicitado ejecutó 184 pruebas y dio 133 errores con el directorio personal de solo lectura. Repetido con un directorio personal escribible fuera de /tmp, la base pasó 160/184 y el candidato 163/187. Se conservan las mismas 24 pruebas fallidas (16 fallos, 8 errores), con restricciones de sockets y bubblewrap entre sus causas. Los tres tests nuevos pasaron. Los logs íntegros acompañan el informe.

## Totales

En las seis trazas originales, las tres ejecuciones que calcularon devolvieron 1626 en 40,20–45,12 s. De las tres que solo leyeron acertó una, en 1,21 s. Las que fallaron tardaron 1,36 y 1,41 s. Las versiones coinciden con las huellas de los JSON históricos. Estas cifras describen aquella tanda.

El candidato añade una instrucción breve y un argumento opcional sum_column a read_file. Se aplica el permiso de lectura de la ruta. El cálculo procesa el archivo completo por nombre de columna, admite cantidades negativas con punto decimal, conserva exactitud decimal y comunica errores en campos inválidos, encabezados ambiguos y filas irregulares. La petición de lectura normal conserva su semántica. La cabecera debe ocupar una línea. Admite delimitadores coma, punto y coma y tabulador. No interpreta moneda, separadores de miles ni coma decimal.

| Operación de herramienta sobre datos nuevos | Salida | Mediana local, 100 llamadas |
|---|---|---:|
| Columna importe al final | 30.10 | 0,022 ms |
| Columna importe al principio | -39.50 | 0,022 ms |
| Lectura ordinaria | Cabecera unidades,importe y filas | 0,021 ms |

Son tiempos en proceso de la herramienta, sin inferencia. El banco puntúa por separado la respuesta, el resultado calculado y el vínculo con el archivo. Para una orden de shell comprueba el stdout y repite la orden en una copia aislada con un importe cambiado. Esta comprobación conservadora puede requerir revisión manual para pipelines repartidos en varias llamadas. Para sum_column coteja ejecución, ruta, columna, filas y valor. El control de lectura mide ejecución innecesaria y respuesta por separado.

## Banco

La selección continuidad combina los 18 IDs de la comparativa con 7 nuevos. Incluye dos totales, lectura de cabecera, regresión entre módulos, migración de datos antiguos, reintento tras reiniciar proceso y entrada límite. Los dos últimos quedan en reserva y se excluyen de las trazas de entrenamiento. Se ejecutaron los cuatro oráculos contra el código defectuoso y contra soluciones de referencia del evaluador: rechazaron las cuatro bases y aceptaron las cuatro soluciones. Este control local usó exclusivamente código conocido, dado que bubblewrap no puede inicializar su red en esta sesión. Los ensayos con código generado conservan el aislamiento del banco.

Los registros incluyen modelo pedido y modelo informado en cada respuesta, duración hasta la comprobación, tokens, tiempo de generación, motivo de terminación, llamadas ejecutadas con sus resultados y error del evaluador. Si el servidor devuelve un alias se debe contrastar con los pesos cargados en el motor. Las métricas del modelo y de tiempo verificado solo existen tras una ejecución real. Usar --save-failures para conversaciones de desarrollo. Para investigar parches fallidos, NODISS_BENCH_KEEP=1 conserva el directorio de trabajo.

## Inferencia y presupuesto

Los intentos de las tres tareas CSV en la base y el candidato se detuvieron en health antes de la primera petición. La configuración efectiva es Qwen3.5-4B-Q4_K_M, Qwen3.6-35B-A3B-UD-IQ4_XS para código y Qwen3.5-9B-Q4_K_M de respaldo. El servicio 127.0.0.1:8642 es inaccesible desde esta sesión y no se puede abrir un socket INET local. Se desconoce el modelo servido actualmente. La GPU figura como RTX 5060 en procfs, con 8 GB según la documentación local. Sin dispositivo NVIDIA expuesto, nvidia-smi falla. RAM visible 14,7 GiB, disponible en torno a 9 GiB y disco libre 243 GiB. El motor instalado informa 0.9.0-dev, build 1, commit 5676dfb.

El candidato ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF, IQ1_M, consta de dos piezas obligatorias de 29,6 y 28,8 GB. La ficha indica que 29,6 GB deben residir en memoria con la ruta descrita para llama.cpp. El disco tiene margen. La memoria física de esta máquina queda por debajo de esa cifra incluso sumando RAM y VRAM nominales. Strata merece una prueba independiente por su gestión de memoria. La compatibilidad de las llamadas a herramientas con NoDiss y el motor instalado está pendiente. Se conserva Qwen3.6 sin atribuirle una victoria experimental.

Fuente: https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF
Motor alternativo: https://github.com/Niko1221/Strata

## Continuación en la sesión local

Guardar estos resultados en bench/results/continuidad/ y usar un prefijo nuevo por ejecución. Primero ejecutar el nuevo banco contra la fuente base conservada usando NODISS_BENCH_SRC, luego con la instrucción sola y luego con la columna opcional. Alternar AB/BA, con idénticos modelo, contexto, muestreo y límite de pasos. El candidato intermedio se obtiene aplicando únicamente el cambio de agent.py sobre la fuente base. Comprobar cada respuesta del servidor y comparar por tarea el porcentaje de aciertos, uso de herramienta y latencia. No ajustar con las dos reservas.

Para comparar idiomas, bench/run.py --variants es,en --reps 4 ya alterna el orden. Mantener las mismas peticiones, incluido el control histórico volumen-en. Desactivar el enrutamiento automático y fijar un solo modelo para esta comparación. Si la diferencia se repite, utilizar es,en-prompt,en-tools,en. En web-pagina-larga, los archivos históricos web-v4-4b y web-v4-9b registran 4/5 y 5/5 respectivamente. Es un caso candidato para repetir, no una diferencia establecida.

Para los especialistas, iniciar un candidato a la vez en un endpoint aislado, comprobar modelo y pesos, exigir lectura, edición, ejecución y prueba externa de un cambio antes de medir la selección difícil. Registrar RSS del proceso servidor y VRAM durante la tarea, tiempo hasta parche comprobado y respuesta que termina por límite sin parche. Si interviene Strata, registrar motor y versión como otra variable. No hay comparativa de idiomas ni de especialistas medida en esta sesión.
