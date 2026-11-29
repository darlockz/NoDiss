# Banco de NoDiss · 20261114-104001

Modo auto, temperatura 0.6, duración total 368.5 s.

24 tareas × 2 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 47/48 (98 %) | 7.66 | 6.96 | 5.21 | 70.4 | 1610 | 493 | 0 | 0 | 61 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| escribir | 100 % |
| arreglar | 94 % |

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
| py-validar-email | 2/2 |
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
| py-dos-turnos | 1/2 |
| py-ejecutar | 2/2 |

### Fallos

- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-vkdowtqc/area.py", "content": "def area_rectangulo(bas), run_code({"command": "python3 -c \"from area import area_rectangulo; print(area_rectangulo(5, 10))\), edit_file({"path": "/home/nodiss/nodiss-bench-vkdowtqc/area.py", "old_text": "def area_rectangulo(ba), run_code({"command": "python3 -c \"from area import area_circulo; print(area_circulo(5))\"", "cwd":). Respuesta: «He añadido la función `area_circulo(radio)` que devuelve π × radio² (usando 3.14159 como aproximación). Con radio=5 devuelve 78.53975.»
