# Banco de NoDiss · 20261113-222219

Modo auto, temperatura 0.6, duración total 181.9 s.

11 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 53/55 (96 %) | 3.31 | 2.96 | 3.73 | 70.9 | 1772 | 192 | 0 | 0 | 0 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| web-razonar | 90 % |
| web-fallos | 100 % |
| web-no-buscar | 100 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| web-dos-saltos | 5/5 |
| web-calculo | 3/5 |
| web-comparar | 5/5 |
| web-guardar | 5/5 |
| web-pagina-caida | 5/5 |
| web-pagina-js | 5/5 |
| web-inexistente | 5/5 |
| web-sin-resultados | 5/5 |
| web-no-calculo | 5/5 |
| web-no-equipo | 5/5 |
| web-no-archivo | 5/5 |

### Fallos

- **web-calculo** [es] no dio 885.500 €. Llamadas: find_files({"path": "/home/nodiss/nodiss-bench-k89tlgcx", "contains": "Fundación Río Claro"}). Respuesta: «No se encontraron archivos que contengan "Fundación Río Claro" en la carpeta de trabajo. ¿Podrías indicarme el nombre del archivo o la ruta exacta donde están los datos de los presupuestos?»
- **web-calculo** [es] no dio 885.500 €. Llamadas: run_command({"command": "find /home/nodiss/nodiss-bench-e17uxnrf -type f -name \"*.csv\" -o -name \"*.), run_command({"command": "find /home/nodiss/nodiss-bench-e17uxnrf -type f 2>/dev/null"}), read_file({"path": "/home/nodiss/nodiss-bench-e17uxnrf"}). Respuesta: «La carpeta de trabajo está vacía. ¿Tienes los archivos con los presupuestos de la Fundación Río Claro en otra ubicación?»
