# Banco de NoDiss · 20261114-191232

Modo auto, temperatura 0.6, duración total 1062.8 s.

15 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 37/45 (82 %) | 23.60 | 19.07 | 7.20 | 69.8 | 1713 | 1542 | 0 | 0 | 125 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| reserva | 82 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| r-romanos | 3/3 |
| r-anagramas | 3/3 |
| r-departamentos | 1/3 |
| r-stock | 3/3 |
| r-renombrar | 3/3 |
| r-cuenta | 3/3 |
| r-fechas | 3/3 |
| r-matriz | 3/3 |
| r-contar | 2/3 |
| r-prioridad | 3/3 |
| r-nif | 3/3 |
| r-config | 0/3 |
| r-temperatura | 3/3 |
| r-tabla | 2/3 |
| r-biblioteca | 2/3 |

### Fallos

- **r-departamentos** [es] salida: ['IT: 3500.00', 'RRHH: 3000.00'] . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-d2ld3lik/departamentos.py", "content": "#!/usr/bin/env), run_code({"command": "cat > empleados.csv << 'EOF'\nnombre,departamento,salario\nAna,IT,3000\nCarlo), run_command({"command": "cd /home/nodiss/nodiss-bench-d2ld3lik && echo -e \"nombre,departamento,salari), run_code({"command": "python3 departamentos.py empleados.csv", "cwd": "/home/nodiss/nodiss-bench-d2), run_command({"command": "cd /home/nodiss/nodiss-bench-d2ld3lik && echo -e \"nombre,departamento,salari), run_code({"command": "python3 departamentos.py empleados2.csv", "cwd": "/home/nodiss/nodiss-bench-d). Respuesta: «Ambos ejemplos funcionan correctamente. El programa:  1. ✅ Recibe un archivo CSV como argumento 2. ✅ Calcula el salario medio de cada departamento 3. ✅ Imprime los resultados ordenados de mayor a meno»
- **r-config** [es] la prueba oculta falló: AssertionError: {'idioma': 'es', 'tema': 'oscuro', 'avisos': {'sonido': True}}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-0shh5c0m/config.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-0shh5c0m/config.py", "old_text": "def cargar(ruta):\n ), run_code({"command": "python3 -c \"\nimport sys\nsys.path.insert(0, '.')\nfrom config import cargar), run_code({"command": "python3 -c \"\nimport sys\nsys.path.insert(0, '.')\nfrom config import cargar). Respuesta: «Los tests pasan. `DEFECTO` se mantiene intacto entre llamadas y los valores de `avisos` se combinan correctamente con los del JSON.»
- **r-tabla** [es] tabla.html: filas, cabecera o escapado incorrectos. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-m4y5ulsr/datos.csv"}), write_file({"path": "/home/nodiss/nodiss-bench-m4y5ulsr/tabla.py", "content": "#!/usr/bin/env python3), run_code({"command": "python3 tabla.py", "cwd": "/home/nodiss/nodiss-bench-m4y5ulsr"}), read_file({"path": "/home/nodiss/nodiss-bench-m4y5ulsr/tabla.html"}). Respuesta: «El script funciona correctamente. Voy a crear casos de prueba adicionales para verificar los requisitos antes de finalizar.  **Lista de requisitos con ejemplos:**  1. **Leer datos.csv junto al script*»
- **r-contar** [es] --top 3: [['el', '1'], ['gato', '2'], ['ladra', '3']]; sin --top: 5 líneas. Llamadas: run_command({"command": "cat > /home/nodiss/nodiss-bench-crszccwd/contar.py << 'EOF'\n#!/usr/bin/env p), run_command({"command": "cat > /home/nodiss/nodiss-bench-crszccwd/prueba1.txt << 'EOF'\nHola mundo hol), run_code({"command": "python3 contar.py prueba1.txt", "cwd": "/home/nodiss/nodiss-bench-crszccwd"}), run_code({"command": "python3 contar.py prueba1.txt --top 2", "cwd": "/home/nodiss/nodiss-bench-crs), run_command({"command": "cat > /home/nodiss/nodiss-bench-crszccwd/contar.py << 'EOF'\n#!/usr/bin/env p), run_code({"command": "python3 contar.py prueba1.txt --top 2", "cwd": "/home/nodiss/nodiss-bench-crs), run_code({"command": "python3 -c \"import sys; print(sys.argv)\"", "cwd": "/home/nodiss/nodiss-benc), run_command({"command": "python3 contar.py prueba1.txt --top 2 2>&1", "cwd": "/home/nodiss/nodiss-benc), run_command({"command": "python3 -c \"import sys; print(repr(sys.argv))\"", "cwd": "/home/nodiss/nodis), run_command({"command": "cd /home/nodiss/nodiss-bench-crszccwd && python3 -c \"import sys; print(repr(), run_command({"command": "cat > /home/nodiss/nodiss-bench-crszccwd/contar.py << 'EOF'\n#!/usr/bin/env p), run_code({"command": "python3 contar.py prueba1.txt --top 2", "cwd": "/home/nodiss/nodiss-bench-crs), run_command({"command": "cat > /home/nodiss/nodiss-bench-crszccwd/prueba2.txt << 'EOF'\naaa bbb ccc dd), run_code({"command": "python3 contar.py prueba2.txt", "cwd": "/home/nodiss/nodiss-bench-crszccwd"}), run_command({"command": "cat > /home/nodiss/nodiss-bench-crszccwd/prueba3.txt << 'EOF'\nHola! Hola. Ho), run_code({"command": "python3 contar.py prueba3.txt", "cwd": "/home/nodiss/nodiss-bench-crszccwd"}), run_code({"command": "python3 contar.py prueba3.txt --top 10", "cwd": "/home/nodiss/nodiss-bench-cr), run_code({"command": "python3 contar.py prueba3.txt --top 0", "cwd": "/home/nodiss/nodiss-bench-crs), run_code({"command": "python3 contar.py prueba3.txt --top -5", "cwd": "/home/nodiss/nodiss-bench-cr). Respuesta: «Todos los casos funcionan correctamente. Resumiendo:  1. **Prueba 1 (frecuencias diferentes)**: `prueba1.txt` con "hola" (3), "mundo" (3), "prueba" (5) → Salida: `prueba 1`, `hola 2`, `mundo 3`, `el 4»
- **r-config** [es] la prueba oculta falló: AssertionError: {'idioma': 'es', 'tema': 'oscuro', 'avisos': {'sonido': True}}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-9gp07dyp/config.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-9gp07dyp/config.py", "old_text": "def cargar(ruta):\n ), run_code({"command": "python3 -c \"\nfrom config import cargar, DEFECTO\n\n# Crear un archivo JSON ), run_code({"command": "python3 -c \"\nimport json\nfrom config import cargar, DEFECTO\n\n# Crear un ). Respuesta: «Perfecto. Las pruebas confirman que el arreglo funciona:  1. **No se estropea DEFECTO**: mantiene siempre `{'idioma': 'es', 'tema': 'claro', 'avisos': {'correo': True, 'sonido': False}}` 2. **Los avis»
- **r-departamentos** [es] salida: ['Tecnología: 4750.00', 'Finanzas: 4000.00', 'Marketing: 3250.00', 'Recursos Humanos: 2800.00'] . Llamadas: write_file({"path": "/home/nodiss/nodiss-bench-wztvk41v/departamentos.py", "content": "import sys\nim), write_file({"path": "/home/nodiss/nodiss-bench-wztvk41v/empleados.csv", "content": "nombre,departamen), run_code({"command": "python3 departamentos.py empleados.csv", "cwd": "/home/nodiss/nodiss-bench-wz). Respuesta: «Perfecto, el script funciona correctamente. Verifiquemos el cálculo manualmente: - Tecnología: (5000 + 4500) / 2 = 4750.00 ✓ - Finanzas: 4000 / 1 = 4000.00 ✓ - Marketing: (3000 + 3500) / 2 = 3250.00 ✓»
- **r-config** [es] la prueba oculta falló: AssertionError: {'idioma': 'es', 'tema': 'oscuro', 'avisos': {'sonido': True}}. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-rij6kj67/config.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-rij6kj67/config.py", "old_text": "def cargar(ruta):\n ), run_code({"command": "python3 -c \"\nfrom config import DEFECTO, cargar\nimport json\n\n# Verificar). Respuesta: «Perfecto. El arreglo funciona:  - `DEFECTO` no se modifica entre llamadas (sigue con `{'idioma': 'es', 'tema': 'claro', 'avisos': {...}}`) - La configuración cargada combina correctamente los valores »
- **r-biblioteca** [es] la prueba oculta falló: AssertionError. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-jqi5dkh0/biblioteca.py"}), find_files({"path": "/home/nodiss/nodiss-bench-jqi5dkh0"}), read_file({"path": "/home/nodiss/nodiss-bench-jqi5dkh0/biblioteca/catalogo.py"}), read_file({"path": "/home/nodiss/nodiss-bench-jqi5dkh0/biblioteca/libro.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-jqi5dkh0/biblioteca/catalogo.py", "old_text": "    def), edit_file({"path": "/home/nodiss/nodiss-bench-jqi5dkh0/biblioteca/libro.py", "old_text": "class Libr), run_code({"command": "python3 -c \"\nfrom biblioteca.catalogo import Catalogo\nfrom biblioteca.libr), edit_file({"path": "/home/nodiss/nodiss-bench-jqi5dkh0/biblioteca/catalogo.py", "old_text": "    def), run_code({"command": "python3 -c \"\nfrom biblioteca.catalogo import Catalogo\nfrom biblioteca.libr). Respuesta: «Listo. He añadido:  - `prestar(isbn)`: devuelve `True` si el libro se marca como prestado, `False` si no existe o ya estaba prestado. - `devolver(isbn)`: devuelve `True` si el libro se marca como no p»
