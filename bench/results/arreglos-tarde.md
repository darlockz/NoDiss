# Banco de NoDiss · 20261114-151107

Modo auto, temperatura 0.6, duración total 146.1 s.

4 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 18/20 (90 %) | 7.30 | 8.11 | 6.10 | 71.8 | 2227 | 409 | 0 | 0 | 25 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| ajustes | 100 % |
| arreglar | 87 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| bluetooth-off | 5/5 |
| py-arreglar-error | 4/5 |
| py-renombrar | 5/5 |
| py-dos-turnos | 4/5 |

### Fallos

- **py-arreglar-error** [es] salida 'Total: <built-in function sum>\nMejor mes: marzo' . Llamadas: run_command({"command": "python3 /home/nodiss/nodiss-bench-8lta5ccb/informe.py 2>&1", "cwd": "/home/no), edit_file({"path": "/home/nodiss/nodiss-bench-8lta5ccb/informe.py", "old_text": "print(\"Total:\", t), run_code({"command": "python3 informe.py", "cwd": "/home/nodiss/nodiss-bench-8lta5ccb"}). Respuesta: «Arreglado. El error era un nombre de variable incorrecto (`vetnas` en lugar de `ventas`). El script ahora se ejecuta correctamente y muestra: - Total: <built-in function sum> - Mejor mes: marzo»
- **py-dos-turnos** [es] la prueba oculta falló: AssertionError. Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-yf3vvzum/area.py", "content": "def area_rectangulo(bas), run_code({"command": "python3 -c \"from area import area_rectangulo; print(area_rectangulo(5, 3))\"), edit_file({"path": "/home/nodiss/nodiss-bench-yf3vvzum/area.py", "old_text": "def area_rectangulo(ba), run_code({"command": "python3 -c \"from area import area_circulo; print(area_circulo(2))\"", "cwd":). Respuesta: «He añadido la función `area_circulo(radio)` que devuelve `π × radio²`. Con `radio=2` el resultado es `12.56636` (aproximadamente 4π).»
