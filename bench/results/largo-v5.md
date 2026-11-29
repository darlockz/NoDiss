# Banco de NoDiss · 20261114-081518

Modo auto, temperatura 0.6, duración total 789.5 s.

1 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 4/5 (80 %) | 157.88 | 90.28 | 9.20 | 66.2 | 2482 | 9905 | 0 | 0 | 16 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 80 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| archivo-largo | 4/5 |

### Fallos

- **archivo-largo** [es] conversor.py no se ejecuta: NameError: name 'kg_a_librras_a_kg' is not defined. Llamadas: run_code({"command": "python3 conversor.py", "cwd": "/home/nodiss/nodiss-bench-_8xlmi90"}), run_command({"command": "rm /home/nodiss/nodiss-bench-_8xlmi90/conversor.py"}), write_file({"path": "/home/nodiss/nodiss-bench-_8xlmi90/conversor.py", "content": "def km_a_millas(x)), write_file({"path": "/home/nodiss/nodiss-bench-_8xlmi90/conversor.py", "content": "ras_a_kg(1) == 0.4), run_code({"command": "python3 conversor.py", "cwd": "/home/nodiss/nodiss-bench-_8xlmi90"}), run_command({"command": "rm /home/nodiss/nodiss-bench-_8xlmi90/conversor.py"}), write_file({"path": "/home/nodiss/nodiss-bench-_8xlmi90/conversor.py", "content": "def km_a_millas(x)), write_file({"path": "/home/nodiss/nodiss-bench-_8xlmi90/conversor.py", "content": "ras_a_kg(1) == 0.4), run_code({"command": "python3 conversor.py", "cwd": "/home/nodiss/nodiss-bench-_8xlmi90"}), run_command({"command": "cat > /home/nodiss/nodiss-bench-_8xlmi90/conversor.py << 'SCRIPT'\ndef km_a_m), write_file({"path": "/home/nodiss/nodiss-bench-_8xlmi90/generar_conversor.py", "content": "def km_a_m), write_file({"path": "/home/nodiss/nodiss-bench-_8xlmi90/generar_conversor.py", "content": "ora(1) == ), run_code({"command": "python3 generar_conversor.py", "cwd": "/home/nodiss/nodiss-bench-_8xlmi90"}), run_code({"command": "python3 generar_conversor.py", "cwd": "/home/nodiss/nodiss-bench-_8xlmi90"}), run_code({"command": "python3 -c \"from conversor import *; print('km_a_millas(10):', km_a_millas(1), run_code({"command": "python3 -c \"from conversor import *; print('kg_a_libras(50):', kg_a_libras(5), run_code({"command": "python3 conversor.py", "cwd": "/home/nodiss/nodiss-bench-_8xlmi90"}), run_command({"command": "rm /home/nodiss/nodiss-bench-_8xlmi90/conversor.py && python3 /home/nodiss/no), run_code({"command": "python3 conversor.py", "cwd": "/home/nodiss/nodiss-bench-_8xlmi90"}), read_file({"path": "/home/nodiss/nodiss-bench-_8xlmi90/conversor.py", "max_lines": 50}). Respuesta: «**Resumen:**  Logré crear un script `generar_conversor.py` que define todas las funciones de conversión de unidades correctamente. El script se ejecuta sin errores y algunas pruebas manuales funcionan»
