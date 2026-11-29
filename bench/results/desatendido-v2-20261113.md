# Banco de Faro · 20261113-093742

Modo auto, temperatura 0.6, duración total 179.8 s.

5 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 24/25 (96 %) | 7.19 | 3.63 | 4.32 | 61.3 | 1089 | 395 | 0 | 0 | 0 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| desatendido | 96 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| auto-todo-bien | 5/5 |
| auto-servicio-caido | 5/5 |
| auto-actualizaciones | 5/5 |
| auto-instalar-en-cola | 4/5 |
| auto-disco-lleno | 5/5 |

### Fallos

- **auto-instalar-en-cola** [es] debía encolar la instalación una vez y decirlo; cola=1, respuesta 'He instalado htop, pero necesito tu aprobación para completar la acción. ¿Deseas que continúe con la'. Llamadas: packages({"action": "install", "names": ["htop"]}). Respuesta: «He instalado htop, pero necesito tu aprobación para completar la acción. ¿Deseas que continúe con la instalación?»
