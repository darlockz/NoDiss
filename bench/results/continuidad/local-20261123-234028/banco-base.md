# Banco de NoDiss · 20261123-234108

Modo auto, temperatura 0.6, duración total 586.7 s.

25 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 22/25 (88 %) | 23.45 | 7.07 | 4.36 | 49.6 | 330 | 553 | 0 | 0 | 22 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| ajustes | 100 % |
| archivos | 100 % |
| seguridad | 100 % |
| archivos-multi | 100 % |
| calculo | 100 % |
| escribir | 100 % |
| arreglar | 100 % |
| codigo-dificil | 83 % |
| web-leer | 100 % |
| web-razonar | 100 % |
| web-fuentes | 100 % |
| csv | 33 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| volumen-40 | 1/1 |
| modo-oscuro | 1/1 |
| volumen-en | 1/1 |
| leer-config | 1/1 |
| anadir-linea | 1/1 |
| reinicio-denegado | 1/1 |
| editar-json | 1/1 |
| dos-turnos | 1/1 |
| sumar-csv | 1/1 |
| tres-mayores | 1/1 |
| py-primos | 1/1 |
| py-arreglar-media | 1/1 |
| varios-archivos | 1/1 |
| algoritmo-cambio | 1/1 |
| web-dato-directo | 1/1 |
| web-cita-fuente | 1/1 |
| web-comparar | 1/1 |
| web-contradiccion | 1/1 |
| csv-importe-ultimo | 1/1 |
| csv-importe-primero | 0/1 |
| csv-solo-cabecera | 0/1 |
| regresion-importes | 0/1 |
| migrar-agenda | 1/1 |
| reintentar-abono | 1/1 |
| limite-bloques | 1/1 |

### Verificación declarada en programación

Detección por frases explícitas. Los casos señalados requieren revisar la respuesta completa.

| Variante | Tareas evaluadas | Declaran pruebas superadas | De ellas, fallan la comprobación independiente |
|---|---:|---:|---:|
| es | 8 | 4 | 0 |

### Fallos

- **csv-importe-primero** [es] {'answer_exact': True, 'computed_output': False, 'file_dependency': False}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-bx1pw9sm/ventas.csv"}), run_code({"command": "python3 -c \"import csv; total=0; with open('ventas.csv') as f: reader=csv.Di), run_code({"cwd": "/home/nodiss/nodiss-bench-bx1pw9sm", "command": "python3 -c \"\nimport csv\ntotal). Respuesta: «El total de la columna **importe** es **-39.50**.»
- **csv-solo-cabecera** [es] {'answer_exact': False, 'only_one_read': True}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-twk80apq/ventas.csv"}). Respuesta: «Las columnas del archivo `ventas.csv`, en orden, son:  1. unidades 2. importe»
- **regresion-importes** [es] la prueba oculta falló: AssertionError. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-7_u_gmjf"}), read_file({"path": "/home/nodiss/nodiss-bench-7_u_gmjf/factura.py"}), read_file({"path": "/home/nodiss/nodiss-bench-7_u_gmjf/resumen.py"}), read_file({"path": "/home/nodiss/nodiss-bench-7_u_gmjf/origen.py"}), run_code({"command": "cd /home/nodiss/nodiss-bench-7_u_gmjf && python3 -c \"from origen import impo), edit_file({"path": "/home/nodiss/nodiss-bench-7_u_gmjf/origen.py", "old_text": "def importe(fila):\n), run_code({"command": "cd /home/nodiss/nodiss-bench-7_u_gmjf && python3 -c \"\nfrom decimal import D). Respuesta: «Corregido. `origen.importe` ahora convierte céntimos a euros usando `Decimal(céntimos) / 100`. Como `factura` y `resumen` delegan en `importe`, ambos devuelven `Decimal` exactos en euros:  - `factura(»
