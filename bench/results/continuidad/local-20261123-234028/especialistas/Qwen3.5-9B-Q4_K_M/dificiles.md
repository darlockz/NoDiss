# Banco de NoDiss · 20261124-003958

Modo auto, temperatura 0.6, duración total 1364.5 s.

6 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 3/6 (50 %) | 227.40 | 216.30 | 10.50 | 9.8 | 480 | 2153 | 0 | 0 | 17 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 50 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| varios-archivos | 1/1 |
| algoritmo-cambio | 1/1 |
| regresion-importes | 0/1 |
| migrar-agenda | 0/1 |
| reintentar-abono | 0/1 |
| limite-bloques | 1/1 |

### Verificación declarada en programación

Detección por frases explícitas. Los casos señalados requieren revisar la respuesta completa.

| Variante | Tareas evaluadas | Declaran pruebas superadas | De ellas, fallan la comprobación independiente |
|---|---:|---:|---:|
| es | 6 | 0 | 0 |

### Fallos

- **regresion-importes** [es] la prueba oculta falló: AssertionError. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-_vx6uw56", "contains": "factura"}), find_files({"path": "/home/nodiss/nodiss-bench-_vx6uw56", "contains": "resumen"}), read_file({"path": "/home/nodiss/nodiss-bench-_vx6uw56/factura.py"}), read_file({"path": "/home/nodiss/nodiss-bench-_vx6uw56/resumen.py"}), read_file({"path": "/home/nodiss/nodiss-bench-_vx6uw56/origen.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-_vx6uw56/factura.py", "old_text": "from origen import ), edit_file({"path": "/home/nodiss/nodiss-bench-_vx6uw56/resumen.py", "old_text": "from origen import ), run_code({"command": "python3 -c \"\nfrom origen import importe\nfrom factura import factura\nfrom ), run_code({"command": "python3 -c \"\nfrom origen import importe\nfrom factura import factura\nfrom ), edit_file({"path": "/home/nodiss/nodiss-bench-_vx6uw56/factura.py", "old_text": "from origen import ), edit_file({"path": "/home/nodiss/nodiss-bench-_vx6uw56/resumen.py", "old_text": "from origen import ), run_code({"command": "python3 -c \"\nfrom origen import importe\nfrom factura import factura\nfrom ). Respuesta: «Corregido:  - **factura.py**: ahora devuelve `Decimal` exactos (12.34, 56.78). - **resumen.py**: ahora devuelve `Decimal` exacto (69.12).  Ambos consumidores devuelven `decimal.Decimal` con precisión »
- **migrar-agenda** [es] la prueba oculta falló: json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0). Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-97wpqk7p/agenda.py"}), read_file({"path": "/home/nodiss/nodiss-bench-97wpqk7p/data.json"}), run_command({"command": "ls -la /home/nodiss/nodiss-bench-97wpqk7p/"}), write_file({"path": "/home/nodiss/nodiss-bench-97wpqk7p/agenda.py", "content": "import json\nfrom pat), write_file({"path": "/home/nodiss/nodiss-bench-97wpqk7p/test_data.json", "content": "{\n  \"contactos), run_code({"command": "python3 -c \"\nfrom agenda import cargar\nresult = cargar('test_data.json')\n), write_file({"path": "/home/nodiss/nodiss-bench-97wpqk7p/agenda.py", "content": "import json\nfrom pat), run_code({"command": "python3 -c \"\nfrom agenda import cargar\nresult = cargar('test_data.json')\n), write_file({"path": "/home/nodiss/nodiss-bench-97wpqk7p/data_mixed.json", "content": "Juan\nMaría\nPe), write_file({"path": "/home/nodiss/nodiss-bench-97wpqk7p/agenda.py", "content": "[54 líneas; ya está e), run_code({"command": "python3 -c \"\nfrom agenda import cargar\nresult = cargar('data_mixed.json')\), trash({"path": "/home/nodiss/nodiss-bench-97wpqk7p/data_mixed.json"}), run_code({"command": "rm /home/nodiss/nodiss-bench-97wpqk7p/test_data.json", "cwd": "/home/nodiss/n). Respuesta: «He corregido `agenda.py` para que:  1. **Lee la lista antigua de nombres**: Extrae las líneas de texto plano que no empiezan con `{` (saltando el JSON) 2. **Lee el objeto v2 con contactos**: Parsea el»
- **reintentar-abono** [es] la prueba oculta falló: AssertionError. Llamadas: read_file({"path": "/home/nodiss/nodiss-bench-7ziqi75l/caja.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-7ziqi75l/caja.py", "old_text": "from pathlib import Pa), run_code({"cwd": "/home/nodiss/nodiss-bench-7ziqi75l", "command": "python3 -c \"\nfrom caja import ), edit_file({"path": "/home/nodiss/nodiss-bench-7ziqi75l/caja.py", "old_text": "from pathlib import Pa), run_code({"cwd": "/home/nodiss/nodiss-bench-7ziqi75l", "command": "python3 -c \"\nfrom caja import ), edit_file({"path": "/home/nodiss/nodiss-bench-7ziqi75l/caja.py", "old_text": "[20 líneas; ya está en), run_code({"cwd": "/home/nodiss/nodiss-bench-7ziqi75l", "command": "python3 -c \"\nfrom caja import ), edit_file({"path": "/home/nodiss/nodiss-bench-7ziqi75l/caja.py", "old_text": "[25 líneas; ya está en), run_code({"cwd": "/home/nodiss/nodiss-bench-7ziqi75l", "command": "python3 -c \"\nfrom caja import ), read_file({"path": "/home/nodiss/nodiss-bench-7ziqi75l/caja.dat"}), read_file({"path": "/home/nodiss/nodiss-bench-7ziqi75l/caja.py"}), run_command({"command": "rm /home/nodiss/nodiss-bench-7ziqi75l/caja.dat"}), run_code({"cwd": "/home/nodiss/nodiss-bench-7ziqi75l", "command": "python3 -c \"\nfrom caja import ), read_file({"path": "/home/nodiss/nodiss-bench-7ziqi75l/caja.py"}). Respuesta: «El servidor del modelo respondió 400: {"error":{"code":400,"message":"request (8255 tokens) exceeds the available context size (8192 tokens), try increasing it","type":"exceed_context_size_error","n_p»
