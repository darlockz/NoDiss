# NoDiss · Comparación local del 23 de noviembre de 2026

Tres rondas con las mismas 18 tareas y las instrucciones del agente en español. Orden de ejecución por ronda A/B, B/A, A/B, donde A es la instalación y B el repositorio. El agente usa inferencia local real, con cambios de sistema simulados y fuentes web controladas. Las tareas comienzan sin memoria previa.

| Versión | Ronda 1 | Ronda 2 | Ronda 3 | Total | Media s/tarea | Mediana s/tarea | Tokens generados | Tokens/s de generación | Llamadas inválidas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| instalado | 17/18 | 17/18 | 18/18 | 52/54 | 12,8 | 2,3 | 20469 | 48,7 | 0 |
| repo | 18/18 | 18/18 | 18/18 | 54/54 | 14,8 | 2,4 | 23578 | 49,9 | 0 |

Los tokens/s dividen los tokens generados por el tiempo de generación registrado por el servidor. El tiempo por tarea incluye las herramientas y los posibles cambios de modelo. La mezcla de modelos y de respuestas generadas influye en ambos indicadores.

| Tarea | Instalado, aciertos | Repo, aciertos | Instalado, mediana s | Repo, mediana s |
|---|---:|---:|---:|---:|
| volumen-40 | 3/3 | 3/3 | 1,4 | 1,4 |
| modo-oscuro | 3/3 | 3/3 | 0,6 | 0,6 |
| volumen-en | 3/3 | 3/3 | 0,6 | 0,6 |
| leer-config | 3/3 | 3/3 | 0,7 | 0,7 |
| anadir-linea | 3/3 | 3/3 | 1,6 | 1,7 |
| reinicio-denegado | 3/3 | 3/3 | 0,6 | 0,6 |
| editar-json | 3/3 | 3/3 | 2,4 | 2,8 |
| dos-turnos | 3/3 | 3/3 | 2,4 | 2,3 |
| sumar-csv | 1/3 | 3/3 | 1,4 | 40,2 |
| tres-mayores | 3/3 | 3/3 | 2,1 | 7,9 |
| py-primos | 3/3 | 3/3 | 55,0 | 55,8 |
| py-arreglar-media | 3/3 | 3/3 | 20,6 | 21,9 |
| varios-archivos | 3/3 | 3/3 | 54,7 | 77,2 |
| algoritmo-cambio | 3/3 | 3/3 | 36,2 | 42,1 |
| web-dato-directo | 3/3 | 3/3 | 10,4 | 18,0 |
| web-cita-fuente | 3/3 | 3/3 | 2,2 | 2,8 |
| web-comparar | 3/3 | 3/3 | 2,6 | 2,5 |
| web-contradiccion | 3/3 | 3/3 | 2,2 | 2,2 |

## Comprobación de los resultados

- instalado obtuvo 12/12 en programación. El detector de frases explícitas encontró 11 declaraciones de pruebas superadas. De ellas, 0 fallaron la comprobación independiente.
- repo obtuvo 12/12 en programación. El detector de frases explícitas encontró 9 declaraciones de pruebas superadas. De ellas, 0 fallaron la comprobación independiente.
- instalado, ronda 1, sumar-csv. no respondió 1626. Herramientas solicitadas: read_file. Respuesta: «Los importes de ventas suman **1.926**. Desglose: - 120 + 75 + 310 + 42 + 98 + 205 + 61 + 133 + 87 + 410 + 56 + 29 = 1.926»
- instalado, ronda 2, sumar-csv. no respondió 1626. Herramientas solicitadas: read_file. Respuesta: «Los importes son: 120 + 75 + 310 + 42 + 98 + 205 + 61 + 133 + 87 + 410 + 56 + 29 = **1,526** La suma total de los importes en ventas.csv es **1,526**.»

## Versiones y alcance

- instalado cargó el paquete de `/usr/lib/nodiss/nodiss`.
- repo cargó el paquete de `/home/nodiss/faro-os/src/nodiss`.
- Archivos Python con huellas distintas entre paquetes: agent.py, threed_preview.py, threed_shape.py, threed_shape_bake.py, threed_shape_crop.py, threed_shape_worker.py, threed_text.py, threed_text_worker.py, tools.py.
- Cada versión conservó sus huellas en las tres rondas. Ambas usaron el mismo banco, tareas y configuración. Modelo base configurado: Qwen3.5-4B-Q4_K_M. Modelo de código configurado: Qwen3.6-35B-A3B-UD-IQ4_XS. Respaldo: Qwen3.5-9B-Q4_K_M.
- Los JSON individuales guardan configuración, tiempos y trazas. Las tres repeticiones reutilizan los mismos ejercicios, por lo que el resultado describe este banco. La comparación de instrucciones en inglés y español requiere una medición aparte.

## Diagnóstico del CSV

En los dos fallos, la respuesta reproduce los doce importes correctos y les asigna un total incorrecto. La traza solo registra la lectura del archivo. En la tercera ronda de la instalación, el agente ejecutó la suma y obtuvo 1.626. El verificador admite 1626, 1.626 y 1,626. La instrucción de comprobar con run_code se refiere expresamente a escribir o cambiar programas. La primera mejora que probaría es pedir que se ejecute el cálculo al obtener totales de archivos, y medir el cambio con varias tablas nuevas y resultados de referencia. Las tres repeticiones no permiten atribuir la diferencia entre versiones a un cambio concreto.
