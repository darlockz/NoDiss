# Banco de NoDiss · 20261124-010243

Modo auto, temperatura 0.6, duración total 207.1 s.

1 tareas × 5 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 3/5 (60 %) | 41.42 | 42.24 | 6.00 | 9.8 | 554 | 362 | 0 | 0 | 0 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| web-leer | 60 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| web-pagina-larga | 3/5 |

### Fallos

- **web-pagina-larga** [es] no dio 1894 (el dato está pasado el primer tramo de la página). Llamadas: web_search({"query": "puente de hierro Valdeluz de la Sierra inauguración año", "kind": "web"}), web_fetch({"url": "https://ayto-valdeluz.es/historia"}), web_search({"query": "puente hierro Valdeluz de la Sierra Almez", "kind": "web"}), web_fetch({"url": "https://ayto-valdeluz.es/municipio"}), web_search({"query": "puente Valdeluz de la Sierra Almez histórico", "kind": "web"}). Respuesta: «He revisado la página de historia del Ayuntamiento de Valdeluz de la Sierra, pero no he encontrado información específica sobre un "puente de hierro". La página menciona puentes en general desde el si»
- **web-pagina-larga** [es] no dio 1894 (el dato está pasado el primer tramo de la página). Llamadas: web_search({"query": "inauguración puente de hierro Valdeluz Sierra", "kind": "web"}), web_fetch({"url": "https://ayto-valdeluz.es/historia"}), web_fetch({"url": "https://ayto-valdeluz.es/historia", "start": 13148}). Respuesta: «La página del Ayuntamiento de Valdeluz de la Sierra menciona un puente de piedra de 1731, pero no informa específicamente sobre un "puente de hierro".   ¿Podrías precisar si te refieres a un puente co»
