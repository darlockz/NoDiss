"""Cliente mínimo para servidores compatibles con la API de OpenAI.

Pensado para llama-server (llama.cpp) en local, pero sirve igual para
cualquier otro extremo compatible. Solo usa la biblioteca estándar.

Incluye un intérprete de respaldo: los modelos pequeños a veces escriben la
llamada a herramienta como texto en vez de usar el campo tool_calls. En lugar
de fallar, la recuperamos del contenido.
"""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass, field


class LLMError(Exception):
    pass


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict
    parse_error: str = ""


@dataclass
class Reply:
    content: str = ""
    tool_calls: list = field(default_factory=list)
    recovered: bool = False       # las llamadas se sacaron del texto
    usage: dict = field(default_factory=dict)
    timings: dict = field(default_factory=dict)   # de llama-server: velocidad, caché
    truncated: bool = False       # la respuesta se cortó por el límite de tokens


_THINK = re.compile(r"<think>.*?</think>", re.S)
_THINK_OPEN = re.compile(r"^.*?</think>", re.S)
_JSON_CALL = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)
_XML_CALL = re.compile(r"<function=([\w.-]+)>(.*?)</function>", re.S)
_XML_PARAM = re.compile(r"<parameter=([\w.-]+)>\n?(.*?)\n?</parameter>", re.S)
_FENCED = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.S)


def salvage_arguments(raw: str) -> dict:
    """Lee un objeto JSON cortado a medias: claves completas y, si el último valor es
    un texto sin cerrar, lo que llegó de él. Solo para respuestas cortadas por longitud."""
    out: dict = {}
    pos = 0
    key_re = re.compile(r'\s*[{,]?\s*"((?:[^"\\]|\\.)*)"\s*:\s*')
    while True:
        m = key_re.match(raw, pos)
        if not m:
            break
        key, pos = m.group(1), m.end()
        if raw[pos:pos + 1] == '"':
            end, i = None, pos + 1
            while i < len(raw):
                if raw[i] == "\\":
                    i += 2
                    continue
                if raw[i] == '"':
                    end = i
                    break
                i += 1
            body = raw[pos + 1:end if end is not None else len(raw)]
            if end is None:                     # texto sin cerrar: quitar un escape a medias
                body = re.sub(r"\\(u[0-9a-fA-F]{0,3})?$", "", body)
            try:
                out[key] = json.loads(f'"{body}"')
            except ValueError:
                break
            if end is None:
                break
            pos = end + 1
        else:
            v = re.match(r"-?\d+(?:\.\d+)?|true|false|null", raw[pos:])
            if not v:
                break
            out[key] = json.loads(v.group())
            pos += v.end()
    return out


def _streamable(content: str) -> bool:
    """¿Se puede enseñar ya este texto? No si empieza como una llamada escrita en
    texto (se recupera al final) o como un bloque de razonamiento sin cerrar."""
    head = content.lstrip()[:12]
    if len(head) < 3 and len(content) < 12:
        return False                              # aún no se sabe cómo empieza
    if head.startswith(("<tool_call", "<function", "{", "```", "[")):
        return False
    if head.startswith("<think") and "</think>" not in content:
        return False
    return "<tool_call" not in content


def strip_thinking(text: str) -> str:
    text = _THINK.sub("", text or "")
    if "</think>" in text:                    # bloque sin etiqueta de apertura
        text = _THINK_OPEN.sub("", text)
    return text.strip()


def _coerce(value: str):
    v = value.strip()
    try:
        return json.loads(v)
    except (ValueError, TypeError):
        return value


def recover_tool_calls(text: str, known: set) -> tuple[list, str]:
    """Busca llamadas escritas como texto. Devuelve (llamadas, texto_restante)."""
    calls, rest = [], text
    for m in _JSON_CALL.finditer(text):
        try:
            obj = json.loads(m.group(1))
        except ValueError:
            continue
        name = obj.get("name") or obj.get("function")
        args = obj.get("arguments", obj.get("parameters", {}))
        if isinstance(args, str):
            args = _coerce(args)
        if name in known and isinstance(args, dict):
            calls.append(ToolCall(f"call_{uuid.uuid4().hex[:10]}", name, args))
            rest = rest.replace(m.group(0), "")
    for m in _XML_CALL.finditer(text):
        name = m.group(1)
        if name in known:
            args = {k: _coerce(v) for k, v in _XML_PARAM.findall(m.group(2))}
            calls.append(ToolCall(f"call_{uuid.uuid4().hex[:10]}", name, args))
            rest = rest.replace(m.group(0), "")
    if not calls:
        # {"name": "herramienta", "arguments": {...}} suelto o en bloque de código
        for cand in _FENCED.findall(text) + [text.strip()]:
            try:
                obj = json.loads(cand)
            except ValueError:
                continue
            if isinstance(obj, dict) and obj.get("name") in known \
                    and isinstance(obj.get("arguments"), dict):
                calls.append(ToolCall(f"call_{uuid.uuid4().hex[:10]}",
                                      obj["name"], obj["arguments"]))
                rest = ""
                break
    rest = re.sub(r"</?tool_call>", "", rest).strip()
    return calls, rest


# Muestreo opcional de llama-server contra la degeneración repetitiva; sin valor, no se envía.
# DRY penaliza continuar una secuencia que ya apareció (más cuanto más larga).
SAMPLING = ("presence_penalty", "dry_multiplier", "dry_base", "dry_allowed_length",
            "dry_penalty_last_n", "dry_sequence_breakers")


def sampling_options(llm: dict) -> dict:
    return {k: llm[k] for k in SAMPLING if llm.get(k)}


class LLMClient:
    def __init__(self, base_url: str, model: str = "nodiss", api_key: str = "",
                 temperature: float = 0.6, top_p: float = 0.8, top_k: int = 20,
                 max_tokens: int = 2048, timeout: int = 300,
                 enable_thinking: bool = False, local: bool = True, sampling: dict | None = None):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.temperature = temperature
        self.top_p = top_p
        self.top_k = top_k
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.enable_thinking = enable_thinking
        self.local = local
        self.sampling = dict(sampling or {})

    @classmethod
    def from_config(cls, cfg, cloud: bool = False) -> "LLMClient":
        import os
        llm = dict(cfg.section("llm"))
        if cloud:
            c = cfg.section("cloud")
            if not c.get("enabled"):
                raise LLMError("El modelo externo está desactivado en la configuración ([cloud] enabled).")
            key = os.environ.get(c.get("api_key_env", "NODISS_CLOUD_API_KEY"), "")
            if not key:
                raise LLMError(f"Falta la clave en la variable {c.get('api_key_env')}.")
            return cls(c["base_url"], c["model"], key, llm["temperature"], llm["top_p"],
                       0, llm["max_tokens"], llm["timeout"], False, local=False)
        return cls(llm["base_url"], llm["model"], llm.get("api_key", ""),
                   llm["temperature"], llm["top_p"], llm["top_k"], llm["max_tokens"],
                   llm["timeout"], llm["enable_thinking"], local=True, sampling=sampling_options(llm))

    # -- HTTP ---------------------------------------------------------------
    def _request(self, path: str, payload: dict | None = None, timeout: int | None = None):
        url = self.base_url + path
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=data, headers=headers,
                                     method="POST" if data else "GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.timeout) as r:
                return json.loads(r.read().decode("utf-8", "replace") or "{}")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:500]
            if e.code == 503:
                raise LLMError("El modelo todavía se está cargando. Intenta de nuevo en unos segundos.")
            raise LLMError(f"El servidor del modelo respondió {e.code}: {body}")
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            reason = getattr(e, "reason", e)
            if self.local:
                raise LLMError(
                    f"No pude conectar con el modelo local en {self.base_url} ({reason}). "
                    "Revisa: systemctl status nodiss-llm")
            raise LLMError(f"No pude conectar con {self.base_url}: {reason}")
        except ValueError as e:
            raise LLMError(f"Respuesta ilegible del servidor del modelo: {e}")

    def health(self) -> bool:
        root = self.base_url[:-3] if self.base_url.endswith("/v1") else self.base_url
        try:
            saved, self.base_url = self.base_url, root
            try:
                self._request("/health", timeout=3)
            finally:
                self.base_url = saved
            return True
        except LLMError:
            try:
                self._request("/models", timeout=3)
                return True
            except LLMError:
                return False

    # -- streaming ----------------------------------------------------------
    def _stream(self, payload: dict, on_delta) -> dict:
        """Pide la respuesta por SSE, va pasando el texto a on_delta y devuelve la
        misma forma que la respuesta sin streaming (choices[0].message, usage, timings)."""
        url = self.base_url + "/chat/completions"
        headers = {"Content-Type": "application/json", "Accept": "text/event-stream"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
        content, calls, finish, usage, timings = "", {}, None, {}, {}
        shown = 0                  # caracteres de content ya pasados a on_delta
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                for raw in r:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line.startswith("data:"):
                        continue
                    body = line[5:].strip()
                    if body == "[DONE]":
                        break
                    try:
                        chunk = json.loads(body)
                    except ValueError:
                        continue
                    usage = chunk.get("usage") or usage
                    timings = chunk.get("timings") or timings
                    for ch in chunk.get("choices") or []:
                        finish = ch.get("finish_reason") or finish
                        d = ch.get("delta") or {}
                        if d.get("content"):
                            content += d["content"]
                        for tc in d.get("tool_calls") or []:
                            slot = calls.setdefault(tc.get("index", 0), {"id": "", "name": "", "arguments": ""})
                            slot["id"] = tc.get("id") or slot["id"]
                            fn = tc.get("function") or {}
                            slot["name"] += fn.get("name") or ""
                            slot["arguments"] += fn.get("arguments") or ""
                    if on_delta and not calls and len(content) > shown and _streamable(content):
                        try:
                            on_delta(content[shown:])
                        except Exception:
                            pass
                        shown = len(content)
        except urllib.error.HTTPError as e:
            if e.code == 503:
                raise LLMError("El modelo todavía se está cargando. Intenta de nuevo en unos segundos.")
            raise LLMError(f"El servidor del modelo respondió {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            raise LLMError(f"No pude conectar con el modelo en {self.base_url} ({getattr(e, 'reason', e)}). "
                           "Revisa: systemctl status nodiss-llm")
        msg = {"role": "assistant", "content": content or None}
        if calls:
            msg["tool_calls"] = [{"id": c["id"] or f"call_{uuid.uuid4().hex[:10]}", "type": "function",
                                  "function": {"name": c["name"], "arguments": c["arguments"]}}
                                 for _, c in sorted(calls.items())]
        return {"choices": [{"message": msg, "finish_reason": finish}], "usage": usage, "timings": timings}

    # -- chat ---------------------------------------------------------------
    def chat(self, messages: list, tools: list | None = None, on_delta=None) -> Reply:
        """on_delta(texto): si se da, la respuesta llega por streaming y el texto
        visible se va pasando a medida que se genera (la barra lo muestra en vivo)."""
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "top_p": self.top_p,
            "max_tokens": self.max_tokens,
            "stream": False,
        }
        payload.update(self.sampling)
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
            payload["parallel_tool_calls"] = False
        if self.local:
            # Extensiones de llama-server; otros servidores podrían rechazarlas.
            payload["top_k"] = self.top_k
            payload["cache_prompt"] = True
            payload["chat_template_kwargs"] = {"enable_thinking": self.enable_thinking}
        if on_delta is not None:
            payload["stream"] = True
            data = self._stream(payload, on_delta)
        else:
            data = self._request("/chat/completions", payload)
        try:
            msg = data["choices"][0]["message"]
        except (KeyError, IndexError, TypeError):
            raise LLMError(f"Respuesta inesperada del modelo: {str(data)[:300]}")

        reply = Reply(usage=data.get("usage") or {}, timings=data.get("timings") or {})
        # Al cortarse por longitud, llama-server cierra el JSON de la llamada a medias:
        # parece válida, pero sus argumentos (p. ej. el contenido de un archivo) están
        # incompletos. Quien la reciba no debe ejecutarla.
        reply.truncated = data["choices"][0].get("finish_reason") == "length"
        reply.content = strip_thinking(msg.get("content") or "")
        for tc in msg.get("tool_calls") or []:
            fn = tc.get("function") or {}
            raw = fn.get("arguments", {})
            err = ""
            if isinstance(raw, str):
                try:
                    args = json.loads(raw) if raw.strip() else {}
                except ValueError as e:
                    args, err = {}, f"argumentos JSON inválidos: {e}"
                    if reply.truncated:
                        # Cortada por longitud: se rescata lo que llegó (p. ej. las primeras
                        # 300 líneas de un archivo) en vez de tirar un minuto de generación.
                        args = salvage_arguments(raw)
                        err = "" if args else err
            else:
                args = raw or {}
            if not isinstance(args, dict):
                args, err = {}, "los argumentos deben ser un objeto JSON"
            reply.tool_calls.append(ToolCall(
                tc.get("id") or f"call_{uuid.uuid4().hex[:10]}",
                fn.get("name", ""), args, err))
        if not reply.tool_calls and tools and reply.content:
            known = {t["function"]["name"] for t in tools}
            calls, rest = recover_tool_calls(reply.content, known)
            if calls:
                reply.tool_calls, reply.content, reply.recovered = calls[:1], rest, True
        return reply
