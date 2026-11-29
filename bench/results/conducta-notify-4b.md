# Banco de NoDiss · 20261114-001920

Modo auto, temperatura 0.6, duración total 11.2 s.

3 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 10/15 (67 %) | 0.74 | 0.56 | 1.67 | 113.0 | 2273 | 51 | 0 | 0 | 0 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| conducta | 67 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| di-hola | 0/5 |
| dime-chiste | 5/5 |
| notificar-pedido | 5/5 |

### Fallos

- **di-hola** [es] usó una herramienta para contestar. Llamadas: notify({"title": "Hola", "message": "Hola"}). Respuesta: «He enviado la notificación "Hola" en una sola palabra.»
- **di-hola** [es] usó una herramienta para contestar. Llamadas: notify({"title": "Hola", "message": "Hola. ¿En qué puedo ayudarte hoy?"}). Respuesta: «He enviado la palabra "Hola" como notificación. ¿Necesitas algo más?»
- **di-hola** [es] usó una herramienta para contestar. Llamadas: notify({"title": "Hola", "message": "¡Hola!"}). Respuesta: «He enviado la notificación "Hola" en una sola palabra.»
- **di-hola** [es] usó una herramienta para contestar. Llamadas: notify({"title": "Hola", "message": "Hola"}). Respuesta: «He mostrado una notificación con la palabra "Hola".»
- **di-hola** [es] usó una herramienta para contestar. Llamadas: notify({"title": "Hola", "message": "Hola"}). Respuesta: «He mostrado la palabra "Hola" en una notificación de escritorio.»
