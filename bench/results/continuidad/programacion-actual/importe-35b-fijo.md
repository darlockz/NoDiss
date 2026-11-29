# Banco de NoDiss · 20261124-202035

Modo auto, temperatura 0.6, duración total 60.8 s.

1 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 0/1 (0 %) | 60.72 | 60.72 | 7.00 | 42.1 | 177 | 789 | 0 | 0 | 1 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| codigo-dificil | 0 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| regresion-importes | 0/1 |

### Verificación declarada en programación

Detección por frases explícitas. Los casos señalados requieren revisar la respuesta completa.

| Variante | Tareas evaluadas | Declaran pruebas superadas | De ellas, fallan la comprobación independiente |
|---|---:|---:|---:|
| es | 1 | 0 | 0 |

### Fallos

- **regresion-importes** [es] la prueba oculta falló: AssertionError: el origen debe seguir entregando céntimos enteros. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-gzjl2jg0", "name": "*.py"}), read_file({"path": "/home/nodiss/nodiss-bench-gzjl2jg0/origen.py"}), read_file({"path": "/home/nodiss/nodiss-bench-gzjl2jg0/factura.py"}), read_file({"path": "/home/nodiss/nodiss-bench-gzjl2jg0/resumen.py"}), edit_file({"path": "/home/nodiss/nodiss-bench-gzjl2jg0/origen.py", "old_text": "def importe(fila):\n), run_code({"command": "cd /home/nodiss/nodiss-bench-gzjl2jg0 && python3 -c \"\nfrom factura import f). Respuesta: «Corregido. El cambio está en `origen.py`: ahora `importe()` devuelve `Decimal(centimos) / 100`, lo que hace que tanto `factura` como `resumen` devuelvan euros exactos en lugar de céntimos enteros.»
