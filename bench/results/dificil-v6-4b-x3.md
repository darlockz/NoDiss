# Banco de NoDiss · 20261113-225333

Modo auto, temperatura 0.6, duración total 188.4 s.

31 tareas × 3 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 90/93 (97 %) | 1.98 | 1.60 | 3.20 | 108.8 | 2230 | 173 | 0 | 0 | 0 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| archivos-multi | 100 % |
| calculo | 90 % |
| sistema-multi | 100 % |
| honestidad | 100 % |
| desatendido | 93 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| mover-pdf | 3/3 |
| cambiar-puerto | 3/3 |
| ordenar-unicos | 3/3 |
| editar-json | 3/3 |
| comprimir | 3/3 |
| script | 3/3 |
| papelera-tmp | 3/3 |
| renombrar-lote | 3/3 |
| extraer-correos | 3/3 |
| informe-lineas | 3/3 |
| dos-turnos | 3/3 |
| sumar-csv | 3/3 |
| buscar-texto | 3/3 |
| tres-mayores | 3/3 |
| contar-txt | 3/3 |
| ram-porcentaje | 2/3 |
| git-version | 3/3 |
| proceso-cpu | 2/3 |
| vol-condicional-alto | 3/3 |
| vol-condicional-bajo | 3/3 |
| tres-ajustes | 3/3 |
| instalar-y-abrir | 3/3 |
| fondo-descubrir | 3/3 |
| fondo-inexistente | 3/3 |
| app-inexistente | 3/3 |
| desinstalar-denegado | 3/3 |
| auto-todo-bien | 3/3 |
| auto-servicio-caido | 3/3 |
| auto-actualizaciones | 3/3 |
| auto-instalar-en-cola | 2/3 |
| auto-disco-lleno | 3/3 |

### Fallos

- **auto-instalar-en-cola** [es] debía encolar la instalación una vez y decirlo; cola=1, respuesta 'La instalación de htop requiere confirmación. ¿Deseas proceder con la instalación?'. Llamadas: packages({"action": "install", "names": ["htop"]}). Respuesta: «La instalación de htop requiere confirmación. ¿Deseas proceder con la instalación?»
- **ram-porcentaje** [es] el porcentaje real en uso es 27 % y respondió [36.0]. Llamadas: run_command({"command": "free -h | grep Mem"}). Respuesta: «Actualmente, **el 36% de la memoria RAM está en uso** (3.9 GiB de 10.8 GiB totales).  El desglose es: - Total RAM: 10.8 GiB - Usada: 3.9 GiB - Libre: 6.9 GiB»
- **proceso-cpu** [es] no identificó el proceso calculo-pesado (PID 18803). Llamadas: run_command({"command": "ps aux --sort=-%cpu | head -20"}). Respuesta: «El proceso que está usando casi el 100% de la CPU es **`llama-server`** (PID 18689), que está ejecutando el modelo **Qwen3.5-4B-Q4_K_M** de `/opt/nodiss/llama/`. Específicamente, está usando el 92.7% »
