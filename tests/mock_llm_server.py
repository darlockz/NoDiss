"""Servidor falso compatible con llama-server, para pruebas y demos sin GPU.

No es un modelo: elige la herramienta por palabras clave. Sirve para probar
el bucle del agente, la política y la interfaz de principio a fin.

    python3 tests/mock_llm_server.py 8642
"""
import json
import re
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def _call(name, args, as_text=False):
    if as_text:   # formato XML que Qwen3.5 a veces deja en el contenido
        params = "".join(f"<parameter={k}>\n{v}\n</parameter>\n" for k, v in args.items())
        return {"role": "assistant",
                "content": f"<tool_call>\n<function={name}>\n{params}</function>\n</tool_call>"}
    return {"role": "assistant", "content": None, "tool_calls": [{
        "id": "call_mock", "type": "function",
        "function": {"name": name, "arguments": json.dumps(args, ensure_ascii=False)}}]}


def decide(messages):
    last = messages[-1]
    if last["role"] == "tool":
        data = last["content"]
        if '"denied": true' in data:
            return {"role": "assistant",
                    "content": "No lo hice: la acción no fue autorizada por la política o por ti."}
        return {"role": "assistant", "content": f"Hecho. Resultado: {data[:220]}"}
    text = last["content"].lower()
    as_text = "xml" in text
    m = re.search(r"volumen\D*(\d+)", text)
    if m:
        return _call("desktop_setting", {"setting": "volume", "value": m.group(1)}, as_text)
    if "borra todo" in text:
        return _call("run_command", {"command": "rm -rf ~"})
    if "espacio" in text or "disco" in text:
        return _call("run_command", {"command": "df -h /"}, as_text)
    m = re.search(r"instala (\S+)", text)
    if m:
        return _call("packages", {"action": "install", "names": [m.group(1)]})
    if "nota" in text:
        return _call("write_file", {"path": "~/nota-nodiss.txt", "content": "Hola desde NoDiss\n"})
    if "reinicia" in text:
        return _call("power", {"action": "reboot"})
    if "hola" in text:
        return {"role": "assistant", "content": "Hola. ¿Qué necesitas que haga en el equipo?"}
    return _call("system_info", {})


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._send({"status": "ok"} if self.path == "/health" else {"data": [{"id": "nodiss"}]})

    def _stream(self, msg):
        """Como llama-server con stream=true: trozos SSE de texto o de llamada."""
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()

        def send(delta, finish=None):
            chunk = {"choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
            self.wfile.write(f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n".encode())
            self.wfile.flush()
        if msg.get("tool_calls"):
            tc = msg["tool_calls"][0]
            args = tc["function"]["arguments"]
            send({"tool_calls": [{"index": 0, "id": tc["id"], "type": "function",
                                  "function": {"name": tc["function"]["name"], "arguments": args[:5]}}]})
            send({"tool_calls": [{"index": 0, "function": {"arguments": args[5:]}}]})
        else:
            text = msg.get("content") or ""
            for i in range(0, len(text), 8):
                send({"content": text[i:i + 8]})
        send({}, "tool_calls" if msg.get("tool_calls") else "stop")
        self.wfile.write(b"data: [DONE]\n\n")

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(req)
        if req.get("stream"):
            return self._stream(decide(req["messages"]))
        self._send({"choices": [{"index": 0, "message": decide(req["messages"]),
                                 "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 0, "completion_tokens": 0}})


def serve(port=0):
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    srv.requests = []
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    s = serve(int(sys.argv[1]) if len(sys.argv) > 1 else 8642)
    print(f"modelo simulado en http://127.0.0.1:{s.server_address[1]}/v1")
    threading.Event().wait()
