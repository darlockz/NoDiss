"""Mide la velocidad bruta del servidor del modelo: tokens/s al generar y al leer el prompt.

    python3 bench/speed.py [URL]        # por defecto http://127.0.0.1:8642

Usa una petición fija (sin herramientas) repetida varias veces, con temperatura 0,
para comparar ajustes del motor o modelos entre sí.
"""
import json
import statistics
import sys
import time
import urllib.request

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8642").rstrip("/")
PROMPT = ("Escribe en Python una clase Inventario con métodos para añadir, retirar y buscar "
          "productos, con comentarios, y después explica en español cómo usarla paso a paso.")


def once(i: int) -> dict:
    body = {"model": "nodiss", "temperature": 0, "max_tokens": 400, "cache_prompt": False,
            "chat_template_kwargs": {"enable_thinking": False},
            "messages": [{"role": "system", "content": "Eres un asistente. " + "Contexto de relleno. " * 150 + str(i)},
                         {"role": "user", "content": PROMPT}]}
    req = urllib.request.Request(URL + "/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.loads(r.read())
    t = data.get("timings", {})
    return {"gen": t.get("predicted_per_second", 0), "prompt": t.get("prompt_per_second", 0),
            "n": t.get("predicted_n", 0), "wall": time.time() - t0}


def main():
    once(0)                                            # calentamiento
    runs = [once(i) for i in range(1, 5)]
    print(f"generación {statistics.mean(r['gen'] for r in runs):.1f} tok/s · "
          f"prompt {statistics.mean(r['prompt'] for r in runs):.0f} tok/s · "
          f"{runs[0]['n']} tokens en {statistics.mean(r['wall'] for r in runs):.2f} s")


if __name__ == "__main__":
    main()
