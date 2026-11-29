# Banco de NoDiss · 20261124-210010

Modo auto, temperatura 0.6, duración total 36.1 s.

2 tareas × 1 repeticiones por variante

| Variante | Aciertos | s/tarea (media) | s/tarea (mediana) | Llamadas al modelo/tarea | Generación tok/s | Prompt tok/s | Tokens generados/tarea | Llamadas inválidas | Recuperadas de texto |
|---|---|---|---|---|---|---|---|---|---|
| es | 0/2 (0 %) | 18.03 | 18.03 | 6.00 | 106.5 | 3671 | 364 | 0 | 0 | 0 |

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

- **web-anuncio-debian-12** [es] {'fecha_exacta': True, 'buscó': True, 'leyó_fuente_que_contiene_fecha': False, 'citó_la_fuente_leída': False, 'solo_herramientas_web': True}. Llamadas: web_search({"query": "Debian 12 official release announcement", "kind": "news", "max_results": 5}), web_fetch({"url": "https://publicity-team.pages.debian.net/bits/2023/06/bookworm-released.html"}), web_search({"query": "Debian 12 bookworm release date official announcement", "kind": "news", "max_re), web_fetch({"url": "https://www.debian.org/releases/bookworm/"}), web_search({"query": "Debian 12 bookworm press release announcement June 2023", "kind": "news", "max_), web_fetch({"url": "https://www.debian.org/News/2023/20230610.html"}). Respuesta: «El comunicado oficial de lanzamiento de Debian 12 "bookworm" indica la fecha **10 de junio de 2023**.  **URL directa del comunicado:**   https://www.debian.org/News/2023/20230610.html  El texto confir»
- **web-anuncio-debian-13** [es] {'fecha_exacta': True, 'buscó': True, 'leyó_fuente_que_contiene_fecha': False, 'citó_la_fuente_leída': False, 'solo_herramientas_web': True}. Llamadas: web_search({"query": "Debian 13 Trixie official release announcement", "kind": "news", "max_results":), web_search({"query": "Debian 13 Trixie official release announcement debian.org", "kind": "web", "max), web_fetch({"url": "https://www.debian.org/releases/trixie/"}), web_fetch({"url": "https://www.debian.org/News/2026/20261121"}). Respuesta: «El comunicado oficial de lanzamiento de Debian 13 "Trixie" indica que la versión inicial se publicó el **9 de agosto de 2025**.  **URL directa del comunicado oficial:** https://www.debian.org/News/202»
