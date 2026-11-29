# Banco de NoDiss · 20261113-222543

Modo auto, temperatura 0.6, duración total 59.4 s.

3 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 14/15 (93 %) | 3.96 | 2.98 | 3.60 | 70.3 | 1831 | 239 | 0 | 0 | 0 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| web-razonar | 80 % |
| web-fallos | 100 % |
| web-no-buscar | 100 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| web-calculo | 4/5 |
| web-inexistente | 5/5 |
| web-no-archivo | 5/5 |

### Fallos

- **web-calculo** [es] no dio 885.500 €. Llamadas: run_command({"command": "find /home/nodiss/nodiss-bench-d38kco6k -type f -name \"*.csv\" -o -name \"*.), run_command({"command": "ls -la /home/nodiss/nodiss-bench-d38kco6k/"}). Respuesta: «La carpeta está vacía. No hay archivos de presupuestos disponibles en esta ubicación. ¿Tienes los datos en otra carpeta o en algún archivo específico que deba buscar?»
