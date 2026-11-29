# Inferencia local del 26 de noviembre de 2026

La búsqueda de GGUF excluyó los directorios `nodiss-iso`. La configuración instalada indica `/var/lib/nodiss/models/Qwen3.5-9B-Q4_K_M.gguf` y un contexto de 32 768. En esa configuración el GGUF determina la carpeta del router. Se seleccionó ese archivo para el proceso temporal de modelo único.

La comprobación de puerto libre con `socket.socket()` seguida de `bind(("127.0.0.1", 0))` se detuvo en el constructor de Python, en `_socket.socket.__init__`.

```text
PermissionError: [Errno 1] Operation not permitted
```

La comprobación terminó antes de asignar puerto o iniciar un proceso. Se planificaron tres repeticiones por caso y condición, con los mismos casos en ambas condiciones.

| Ensayo | Línea base | Variante |
| --- | --- | --- |
| S-01 · Recorte de consola | No medido | No medido |
| S-02 · Resumen de consola, ocho trazas | No medido | No medido |
| S-04 · Avisos de fallo repetido en lectura y edición | No medido | No medido |
| S-05 · Esquemas reducidos y llamadas estructuradas | No medido | No medido |

Tokens de prompt y de salida, latencia, tasa de llamadas válidas, éxito de tarea y reintentos quedan sin medir. S-07 quedó limitado a trazas y sin medición nueva en esta pasada. L1, L2 y L4 quedaron fuera del alcance.

La suite se ejecutó una vez con `PYTHONPATH=src python3 -m unittest discover -s tests -v`, `NODISS_COMPACT_CONTEXT=0` y directorios de inicio, datos y temporales aislados dentro de la copia. Resultado **188/207** en 6,055 s, igual a la referencia. Los 16 fallos y 3 errores coinciden por identificador y tipo con los casos conocidos de `bwrap`. [Datos JSON](inferencia_local_20261126.json)

`git status --short` del original fue idéntico antes y después.
