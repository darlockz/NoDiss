# Banco de NoDiss · 20261114-152037

Modo auto, temperatura 0.6, duración total 75.4 s.

2 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 8/10 (80 %) | 7.52 | 7.71 | 6.20 | 70.7 | 1217 | 488 | 0 | 0 | 17 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| arreglar | 80 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| py-arreglar-error | 5/5 |
| py-dos-turnos | 3/5 |

### Fallos

- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-jx04a2op/area.py", "content": "def area_rectangulo(bas), run_code({"command": "python3 -c \"from area import area_rectangulo; print(area_rectangulo(5, 3))\"), edit_file({"path": "/home/nodiss/nodiss-bench-jx04a2op/area.py", "old_text": "def area_rectangulo(ba), run_code({"command": "python3 -c \"from area import area_rectangulo, area_circulo; print('Rectángul). Respuesta: «He añadido la función `area_circulo(radio)` que calcula el área del círculo usando π ≈ 3.14159. Ambas funciones funcionan correctamente: - `area_rectangulo(5, 3)` devuelve 15 - `area_circulo(2)` devue»
- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-hbb35zy9/area.py", "content": "def area_rectangulo(bas), run_code({"command": "python3 area.py", "cwd": "/home/nodiss/nodiss-bench-hbb35zy9"}), run_code({"command": "python3 -c \"from area import area_rectangulo; print(area_rectangulo(5, 3))\"), edit_file({"path": "/home/nodiss/nodiss-bench-hbb35zy9/area.py", "old_text": "def area_rectangulo(ba), run_code({"command": "python3 -c \"from area import area_circulo; print(area_circulo(2))\"", "cwd":). Respuesta: «He añadido la función `area_circulo(radio)` que calcula el área usando el valor aproximado de π (3.14159). La función funciona correctamente: `area_circulo(2)` devuelve `12.56636`.»
