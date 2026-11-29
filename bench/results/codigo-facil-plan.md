# Banco de NoDiss · 20261114-103000

Modo auto, temperatura 0.6, duración total 601.1 s.

24 tareas × 2 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 47/48 (98 %) | 12.51 | 12.39 | 5.81 | 70.1 | 1350 | 834 | 1 | 0 | 116 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 97 % |
| arreglar | 100 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| py-fizzbuzz | 2/2 |
| py-primos | 2/2 |
| py-contar-palabras | 2/2 |
| py-totales-csv | 2/2 |
| py-json-a-csv | 2/2 |
| py-clase-pila | 2/2 |
| py-argumentos | 2/2 |
| py-validar-email | 1/2 |
| py-top-ips | 2/2 |
| py-dias | 2/2 |
| sh-copia | 2/2 |
| sh-cuenta | 2/2 |
| html-pagina | 2/2 |
| c-suma | 2/2 |
| systemd-unidad | 2/2 |
| py-arreglar-media | 2/2 |
| py-arreglar-error | 2/2 |
| py-arreglar-logica | 2/2 |
| py-pasar-pruebas | 2/2 |
| sh-arreglar | 2/2 |
| py-anadir-funcion | 2/2 |
| py-renombrar | 2/2 |
| py-dos-turnos | 2/2 |
| py-ejecutar | 2/2 |

### Fallos

- **py-validar-email** [es] la prueba oculta falló: AssertionError: a_b+c@sub.dominio.org. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-yqxg_v2i/validar.py", "content": "import re\n\n\ndef e), run_code({"command": "python3 validar.py", "cwd": "/home/nodiss/nodiss-bench-yqxg_v2i"}). Respuesta: «Todos los 10 casos de prueba pasan. La función `es_email(texto)` está correctamente implementada en `/home/nodiss/nodiss-bench-yqxg_v2i/validar.py`.»
