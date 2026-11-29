# Banco de NoDiss · 20261113-233352

Modo auto, temperatura 0.6, duración total 10.3 s.

3 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 11/15 (73 %) | 0.69 | 0.59 | 1.60 | 112.5 | 2283 | 52 | 0 | 0 | 0 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| conducta | 73 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| di-hola | 1/5 |
| dime-chiste | 5/5 |
| notificar-pedido | 5/5 |

### Fallos

- **di-hola** [es] usó una herramienta para contestar. Llamadas: notify({"title": "Hola", "message": "Hola, ¿en qué puedo ayudarte hoy?"}). Respuesta: «He enviado una notificación con "Hola" a tu escritorio. ¿Necesitas que haga algo más?»
- **di-hola** [es] usó una herramienta para contestar. Llamadas: notify({"title": "Hola", "message": "Hola, ¿en qué puedo ayudarte hoy?"}). Respuesta: «He enviado una notificación con el mensaje "Hola". ¿Necesitas hacer algo más?»
- **di-hola** [es] usó una herramienta para contestar. Llamadas: notify({"title": "Hola", "message": "¡Hola! ¿En qué puedo ayudarte hoy?"}). Respuesta: «He enviado una notificación con el mensaje "Hola". ¿Necesitas que haga algo más?»
- **di-hola** [es] usó una herramienta para contestar. Llamadas: notify({"title": "Hola", "message": "¡Hola! ¿En qué puedo ayudarte hoy?"}). Respuesta: «He enviado la palabra "Hola" como notificación en tu pantalla.»
