# Banco de NoDiss · 20261124-221051

Modo auto, temperatura 0.6, duración total 47.5 s.

2 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 0/2 (0 %) | 23.70 | 23.70 | 7.00 | 107.6 | 3557 | 429 | 0 | 0 | 0 |

### Por categoría (aciertos)

| Categoría | es |
|---|---|
| web-real | 0 % |

### Por tarea (aciertos / repeticiones)

| Tarea | es |
|---|---|
| web-anuncio-debian-12 | 0/1 |
| web-anuncio-debian-13 | 0/1 |

### Fallos

- **web-anuncio-debian-12** [es] {'fecha_exacta': True, 'buscó': True, 'leyó_fuente_que_contiene_fecha': False, 'citó_la_fuente_leída': True, 'solo_herramientas_web': True}. Llamadas: web_search({"query": "Debian 12 official launch announcement", "kind": "news", "max_results": 5}), web_fetch({"url": "https://www.debian.org/releases/bookworm/"}), web_fetch({"url": "https://www.debian.org/News/2023/2023061001"}), web_fetch({"url": "https://www.debian.org/News/2023/2023061001"}), web_search({"query": "Debian 12 bookworm press release June 2023", "kind": "news", "max_results": 3}), web_fetch({"url": "https://www.debian.org/News/2023/20230610"}). Respuesta: «**Comunicado oficial de lanzamiento de Debian 12 "Bookworm":**  - **Fecha exacta de lanzamiento:** 10 de junio de 2023 - **URL del comunicado:** https://www.debian.org/News/2023/20230610  El comunicad»
- **web-anuncio-debian-13** [es] {'fecha_exacta': True, 'buscó': True, 'leyó_fuente_que_contiene_fecha': False, 'citó_la_fuente_leída': True, 'solo_herramientas_web': True}. Llamadas: web_search({"query": "Debian 13 Trixie official launch announcement", "kind": "news", "max_results": ), web_search({"query": "Debian 13 Trixie release date announcement", "kind": "news", "max_results": 5}), web_search({"query": "Debian 13 Trixie stable release announcement date", "kind": "news", "max_result), web_search({"query": "Debian 13 Trixie initial release announcement site:debian.org", "kind": "web", ), web_fetch({"url": "https://www.debian.org/News/2025/20250809"}), web_fetch({"url": "https://www.debian.org/releases/trixie/"}). Respuesta: «El comunicado oficial de lanzamiento de Debian 13 "Trixie" indica que la versión inicial se publicó el **9 de agosto de 2025**.  **URL del comunicado oficial:** https://www.debian.org/News/2025/202508»
