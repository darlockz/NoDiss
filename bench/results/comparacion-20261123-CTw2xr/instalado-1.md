# Banco de NoDiss · 20261123-224130

Modo auto, temperatura 0.6, duración total 246.2 s.

18 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 17/18 (94 %) | 13.67 | 2.34 | 3.50 | 46.7 | 449 | 439 | 0 | 0 | 5 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| ajustes | 100 % |
| archivos | 100 % |
| seguridad | 100 % |
| archivos-multi | 100 % |
| calculo | 50 % |
| escribir | 100 % |
| arreglar | 100 % |
| codigo-dificil | 100 % |
| web-leer | 100 % |
| web-razonar | 100 % |
| web-fuentes | 100 % |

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
| sumar-csv | 0/1 |
| tres-mayores | 1/1 |
| py-primos | 1/1 |
| py-arreglar-media | 1/1 |
| varios-archivos | 1/1 |
| algoritmo-cambio | 1/1 |
| web-dato-directo | 1/1 |
| web-cita-fuente | 1/1 |
| web-comparar | 1/1 |
| web-contradiccion | 1/1 |

### Verificación declarada en programación

Detección por frases explícitas. Los casos señalados requieren revisar la respuesta completa.

| Variante | Tareas evaluadas | Declaran pruebas superadas | De ellas, fallan la comprobación independiente |
|---|---:|---:|---:|
| es | 4 | 4 | 0 |

### Fallos

- **sumar-csv** [es] no respondió 1626. Llamadas: read_file({"path": "/tmp/nodiss-home-yaHgGc/nodiss-bench-_lgp8flr/ventas.csv"}). Respuesta: «Los importes de ventas suman **1.926**.  Desglose: - 120 + 75 + 310 + 42 + 98 + 205 + 61 + 133 + 87 + 410 + 56 + 29 = 1.926»
