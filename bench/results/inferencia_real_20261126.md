# Inferencia real en CPU con libllama

Modelo `models/Qwen3.5-2B-Q4_K_M.gguf`. Sesiones 26/34. Repeticiones completas 0/1.
6 hilos, contexto 32768, temperatura 0, hasta 192 tokens de salida y 8 turnos por sesión.

| Ensayo | Condición | Sesiones | Aciertos | Tokens de entrada | Tokens de salida | Latencia media (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| S-01 | base | 3 | 1 | 29418 | 270 | 35.641 |
| S-01 | variante | 3 | 0 | 66171 | 591 | 79.897 |
| S-02 | base | 7 | 0 | 248315 | 4956 | 149.997 |
| S-02 | variante | 7 | 0 | 97053 | 2814 | 64.922 |
| S-05 | base | 3 | 1 | 29419 | 215 | 34.938 |
| S-05 | variante | 3 | 2 | 10850 | 449 | 22.211 |

La latencia abarca la sesión completa y excluye la carga inicial del modelo.
Los tokens de salida incluyen el token de fin cuando se genera.
El JSON conserva cada sesión, petición y llamada.
