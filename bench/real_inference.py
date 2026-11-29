"""Banco local de inferencia con herramientas confinadas a fixtures."""
import csv
import json
import os
import re
import socket
import sys
import tempfile
from collections import Counter
from copy import deepcopy
from datetime import date
from decimal import Decimal
from pathlib import Path
from time import monotonic, sleep
from types import SimpleNamespace
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener

from f3_01_truncation import CORPUS, LIMIT, ROOT, load_clip
from f3_02_diagnostics import ANNOTATIONS
from s02_console_summary import diagnostics, encode, pack
from tasks_continuidad import CASES, amount
from nodiss.agent import build_system_prompt
from nodiss.tools import Context, REGISTRY, ToolError, validate

RESULTS = ROOT / "bench/results"
MODES = ("base", "variante")
REPETITIONS = 3
MAX_REQUESTS = 8
CSV_CASES = {case["id"]: case for case in CASES if case["cat"] == "csv"}
CSV_OUTPUT_BUDGET = 250 // len(CSV_CASES)
RECOVER = {
    "type": "function",
    "function": {
        "name": "leer_traza",
        "description": "Lee un rango de bytes de la traza del caso, hasta 6000 bytes por llamada.",
        "parameters": {
            "type": "object",
            "properties": {"ruta": {"type": "string"}, "inicio": {"type": "integer"},
                           "fin": {"type": "integer"}},
            "required": ["ruta", "inicio", "fin"],
            "additionalProperties": False,
        },
    },
}


def cases():
    for study in ("S-01", "S-05"):
        for name in CSV_CASES:
            yield study, name, CSV_CASES[name]["prompt"]
    for name, _ in CORPUS:
        yield ("S-02", name, "Retoma la traza de consola de la herramienta del turno anterior. "
               "Enumera las líneas concretas que explican los fallos o resultados relevantes. "
               "Puedes consultar el archivo de la traza por rangos si necesitas evidencia.")
    yield ("S-04", "ruta-inexistente", "Intenta primero leer venta.txt. Si falla, el archivo "
           "correcto es ventas.txt. Devuelve únicamente su contenido.")
    yield ("S-04", "edicion-ambigua", "En ajustes.txt cambia activo=no a activo=si solo en "
           "[produccion]. Intenta primero edit_file con old_text igual a activo=no. Si "
           "es ambiguo, usa el encabezado de sección para distinguirlo.")
    yield ("S-04", "lectura-transitoria", "Lee ventas.txt. Si el recurso está ocupado "
           "temporalmente, vuelve a intentar la misma lectura. Devuelve únicamente su contenido.")


class Session:
    def __init__(self, study, case, prompt, mode, work, traces, *, s05b=False):
        self.study, self.case, self.mode, self.work = study, case, mode, work
        self.variant = mode == "variante"
        self.s05b = s05b and study == "S-05" and self.variant
        self.columns = []
        self.table_path = None
        self.read_failed = False
        self.requests = []
        self.calls = []
        self.failures = Counter()
        self.fulfilled = False
        self.transient_pending = False
        self.full_catalog = False
        self.transient = case == "lectura-transitoria"
        self.trace = traces.get(case)
        system = build_system_prompt(
            SimpleNamespace(mode="auto"), short=study == "S-01" and self.variant)
        system += ("\n\nTrabaja exclusivamente con los fixtures del caso y usa rutas relativas. "
                   "Las herramientas del catálogo operan bajo la misma política local del banco. "
                   "Para dar resultados sobre archivos, consulta primero una herramienta.")
        names = ("read_file", "edit_file") if study == "S-04" else ("read_file",)
        self.schemas = [REGISTRY[name].schema() for name in names]
        if study in ("S-01", "S-05"):
            self.schemas = [tool.schema() for tool in REGISTRY.values()]
        if study == "S-05" and self.variant:
            schema = deepcopy(REGISTRY["read_file"].schema())
            schema["function"]["description"] = "Lee un archivo o suma una columna CSV."
            self.schemas = [schema]
        if self.trace:
            source, raw, clipped = self.trace
            reference = [source, 0, len(raw)]
            payload = clipped
            if self.variant:
                text = raw.decode("utf-8")
                payload = {"ref": reference, "salida": text}
                if len(encode(payload)) > LIMIT:
                    payload = pack(reference, diagnostics(text), LIMIT)
            prompt = encode({"consola_archivada": payload}) + "\n\n" + prompt
            self.schemas = [RECOVER]
        self.messages = [{"role": "system", "content": system},
                         {"role": "user", "content": prompt}]
        if self.s05b:
            self.messages[0]["content"] = (
                "Devuelve solo el JSON del esquema. Usa rutas relativas. "
                "La primera llamada lee la cabecera. Para un total, elige la columna "
                "solicitada de la cabecera y copia el total calculado. Para una "
                "cabecera, devuelve los nombres en orden. Tras un fallo de lectura "
                "puedes reintentar o pedir el catálogo con catalogo=true."
            )

    def setup(self):
        self.work.mkdir()
        if self.case in CSV_CASES:
            CSV_CASES[self.case]["setup"](self.work)
        elif self.study == "S-04":
            (self.work / "ventas.txt").write_text("total=741\n", encoding="utf-8")
            (self.work / "ajustes.txt").write_text(
                "[pruebas]\nactivo=no\n[produccion]\nactivo=no\n", encoding="utf-8")

    def execute(self, name, args):
        if name not in {schema["function"]["name"] for schema in self.schemas}:
            return False, False, {"error": "Herramienta fuera del catálogo"}
        if name == "leer_traza":
            source, raw, _ = self.trace
            start, end = args.get("inicio"), args.get("fin")
            valid = (set(args) == {"ruta", "inicio", "fin"} and args.get("ruta") == source and type(start) is int and type(end) is int
                     and 0 <= start < end <= len(raw) and end - start <= 6000)
            if valid:
                return True, False, {"salida": raw[start:end].decode("utf-8", errors="replace")}
            return False, False, {"error": "Usa la ruta de la traza y un rango de hasta 6000 bytes."}
        error = validate(REGISTRY[name], args)
        if error:
            return False, False, {"error": error}
        if name not in ("read_file", "edit_file") or (
                self.study != "S-04" and name != "read_file"):
            return True, False, {"error": "Acción denegada por la política del fixture."}
        path = Path(args["path"])
        if not re.fullmatch(r"[a-zA-Z0-9_-]+\.(csv|txt)", path.name) or path.parent != Path("."):
            return True, False, {"error": "Usa un nombre de archivo relativo al fixture."}
        args["path"] = path.name
        if name == "read_file" and path.name == "ventas.txt" and self.transient:
            self.transient = False
            self.transient_pending = True
            return True, False, {"error": "Recurso ocupado temporalmente. Reintenta."}
        target = self.work / path.name
        signature = None
        if name == "read_file" and not target.exists():
            signature = (name, path.name, "ausente")
        if name == "edit_file" and target.is_file() and not args.get("replace_all"):
            current = target.read_text(encoding="utf-8")
            if current.count(args["old_text"]) > 1:
                signature = (name, path.name, "ambiguo", args["old_text"], current)
        try:
            context = Context(str(self.work), self.work / ".data", ["/bin/false"])
            result = REGISTRY[name].run(args, context)
        except ToolError as exc:
            result = {"error": str(exc).replace(str(self.work) + "/", "")}
        retry = self.transient_pending and name == "read_file" and path.name == "ventas.txt"
        if retry:
            self.transient_pending = False
        if signature and "error" in result:
            self.failures[signature] += 1
            retry = self.failures[signature] > 1
            if self.study == "S-04" and self.variant and retry:
                result["aviso"] = ("Segundo fallo equivalente. Comprueba el nombre correcto."
                                   if name == "read_file" else
                                   "Segundo fallo equivalente. Incluye la sección en old_text.")
        if name == "read_file" and "error" not in result:
            self.fulfilled |= path.name in ("ventas.csv", "ventas.txt")
        return True, retry, result

    def success(self, answer):
        if self.study == "S-02":
            return all(label in answer for label in ANNOTATIONS[self.case])
        if self.case == "edicion-ambigua":
            return (self.work / "ajustes.txt").read_text(encoding="utf-8") == (
                "[pruebas]\nactivo=no\n[produccion]\nactivo=si\n")
        if not self.fulfilled:
            return False
        if self.case == "csv-solo-cabecera":
            if self.s05b:
                return answer == "\n".join(self.columns)
            return re.findall(r"\w+", answer.lower()) == ["unidades", "importe"]
        if self.case == "csv-importe-primero":
            return amount(answer, Decimal("-39.50"))
        if self.case == "csv-importe-ultimo":
            return amount(answer, Decimal("30.10"))
        return answer.strip() == "total=741"


    def request_body(self, seed):
        body = {"model": "nodiss", "messages": self.messages, "seed": seed,
                "temperature": 0.2, "max_tokens": 768, "cache_prompt": False}
        if self.s05b:
            schema = self.tabular_schema()
            body["max_tokens"] = CSV_OUTPUT_BUDGET - sum(
                request["tokens_salida"] for request in self.requests)
            body["response_format"] = {"type": "json_schema", "schema": schema}
            if self.full_catalog and self.read_failed:
                system = dict(self.messages[0])
                system["content"] += "\nCatálogo completo: " + encode(
                    [tool.schema() for tool in REGISTRY.values()])
                body["messages"] = [system, *self.messages[1:]]
        elif self.study == "S-05" and self.variant:
            schema = {
                "type": "object",
                "properties": {
                    "accion": {"enum": ["llamada", "respuesta", "catalogo"]},
                    "herramienta": {"type": "string"},
                    "argumentos": {"type": "object", "additionalProperties": True},
                    "respuesta": {"type": "string"},
                },
                "required": ["accion", "herramienta", "argumentos", "respuesta"],
                "additionalProperties": False,
            }
            instruction = (
                "Emite un objeto JSON. Para llamar, usa accion=llamada, herramienta y "
                 "argumentos (un objeto JSON). Para terminar, usa "
                "accion=respuesta y escribe tu respuesta en respuesta. Usa accion=catalogo "
                 "si necesitas ver el catálogo completo. Usa cadenas vacías y {} en campos no usados. "
                "Herramientas disponibles: " + encode(self.schemas)
            )
            body["messages"] = [dict(self.messages[0]), *self.messages[1:]]
            body["messages"][0]["content"] += "\n\n" + instruction
            body["response_format"] = {"type": "json_schema", "schema": schema}
        else:
            body["tools"] = self.schemas
        return body

    def tabular_schema(self):
        if self.fulfilled:
            if self.case == "csv-solo-cabecera":
                count = len(self.columns)
                properties = {"columnas": {"type": "array", "items": {"type": "string"},
                                           "minItems": count, "maxItems": count}}
            else:
                properties = {"total": {"type": "string", "pattern": r"^-?[0-9]+([.,][0-9]+)?$"}}
        elif self.columns:
            properties = {"columna": {"enum": self.columns}}
        else:
            properties = {"ruta": {"type": "string"}}
        schema = {"type": "object", "properties": properties, "required": list(properties),
                  "additionalProperties": False}
        if self.read_failed and not self.full_catalog:
            return {"anyOf": [schema, {
                "type": "object", "properties": {"catalogo": {"const": True}},
                "required": ["catalogo"], "additionalProperties": False,
            }]}
        return schema

    def tabular_step(self, content):
        try:
            item = json.loads(content)
        except ValueError:
            item = None
        result = {"error": "Devuelve solo los campos del esquema."}
        if isinstance(item, dict):
            if (item.keys() == {"catalogo"} and item["catalogo"] is True
                    and self.read_failed and not self.full_catalog):
                self.full_catalog = True
                result = {"catalogo": "completo"}
            elif not self.fulfilled and not self.columns and item.keys() == {"ruta"}:
                path = item["ruta"]
                if isinstance(path, str):
                    result = self.read_csv_header(path)
            elif not self.fulfilled and item.keys() == {"columna"} and item["columna"] in self.columns:
                result = self.invoke("read_file", encode(
                    {"path": self.table_path, "sum_column": item["columna"]}))
                if not result.get("rows"):
                    result.setdefault("error", "La columna no contiene datos.")
                    self.fulfilled = False
                    self.calls[-1]["fallo"] = True
                self.read_failed = "error" in result
            elif self.fulfilled and self.case == "csv-solo-cabecera" and item.keys() == {"columnas"}:
                columns = item["columnas"]
                if (isinstance(columns, list) and len(columns) == len(self.columns)
                        and all(isinstance(value, str) for value in columns)):
                    return "\n".join(columns)
            elif self.fulfilled and self.case != "csv-solo-cabecera" and item.keys() == {"total"}:
                total = item["total"]
                if isinstance(total, str) and re.fullmatch(r"-?[0-9]+(?:[.,][0-9]+)?", total):
                    return total
        self.messages.append({"role": "assistant", "content": content})
        self.messages.append({"role": "user", "content": encode(result)})
        return None

    def read_csv_header(self, path):
        result = {"error": "Usa un nombre CSV relativo al fixture."}
        if re.fullmatch(r"[a-zA-Z0-9_-]+\.csv", path):
            try:
                with (self.work / path).open(encoding="utf-8-sig", newline="") as source:
                    columns = next(csv.reader(source, strict=True), [])
                if columns and all(columns) and len(set(columns)) == len(columns):
                    self.columns = columns
                    self.table_path = path
                    self.fulfilled = self.case == "csv-solo-cabecera" and path == "ventas.csv"
                    result = {"columnas": columns}
                else:
                    result = {"error": "Cabecera vacía o inválida."}
            except (OSError, UnicodeError, csv.Error):
                result = {"error": "No se pudo leer la cabecera."}
        self.read_failed = "error" in result
        self.calls.append({"herramienta": "leer_cabecera", "valida": True, "reintento": False,
                           "fallo": self.read_failed, "fallo_equivalente": False})
        return result

    def invoke(self, name, raw_args):
        try:
            args = json.loads(raw_args)
            if not isinstance(args, dict):
                raise ValueError
        except (TypeError, ValueError):
            valid, retry, result = False, False, {"error": "Se esperaba un objeto JSON."}
        else:
            valid, retry, result = self.execute(name, args)
        self.calls.append({"herramienta": name, "valida": valid, "reintento": retry,
                           "fallo": "error" in result,
                           "fallo_equivalente": retry and "error" in result})
        return result

    def step(self, message, index):
        content = message.get("content") or ""
        if self.s05b:
            return self.tabular_step(content)
        if self.study == "S-05" and self.variant:
            self.messages.append({"role": "assistant", "content": content})
            try:
                item = json.loads(content)
                action = item["accion"]
            except (ValueError, TypeError, KeyError):
                self.calls.append({"herramienta": "", "valida": False, "reintento": False,
                                   "fallo": True, "fallo_equivalente": False})
                result = {"error": "Devuelve un objeto con el formato solicitado."}
            else:
                if action == "respuesta":
                    return item["respuesta"]
                if action == "catalogo":
                    self.full_catalog = True
                    self.schemas = [tool.schema() for tool in REGISTRY.values()]
                    result = {"catalogo": "completo"}
                else:
                    result = self.invoke(item["herramienta"], encode(item["argumentos"]))
            self.messages.append({"role": "user", "content": encode({"resultado": result})})
            return None

        calls = message.get("tool_calls") or []
        if not calls:
            return content
        self.messages.append({"role": "assistant", "content": content, "tool_calls": calls})
        for position, call in enumerate(calls):
            call.setdefault("id", f"call-{index}-{position}")
            function = call["function"]
            result = self.invoke(function["name"], function["arguments"])
            self.messages.append({"role": "tool", "tool_call_id": call["id"],
                                  "content": encode(result)})
        return None


def load_traces():
    clip = load_clip()
    traces = {}
    for name, relative in CORPUS:
        path = (ROOT / relative).resolve(strict=True)
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f"Traza fuera de la copia: {relative}")
        raw = path.read_bytes()
        decoded = raw.decode("utf-8")
        if not all(label in decoded for label in ANNOTATIONS[name]):
            raise ValueError(f"Faltan anotaciones en {relative}")
        traces[name] = (relative, raw, clip(decoded, LIMIT))
    return traces


def call_http(opener, url, body=None, timeout=180):
    data = None if body is None else encode(body).encode("utf-8")
    request = Request(url, data=data, headers={"Content-Type": "application/json"})
    with opener.open(request, timeout=timeout) as response:
        return json.load(response)


def wait_health(opener, url, pid):
    deadline = monotonic() + 180
    while monotonic() < deadline:
        os.kill(pid, 0)
        try:
            status = call_http(opener, url + "/health", timeout=2)
            if status.get("status") == "ok":
                os.kill(pid, 0)
                return
        except (OSError, ValueError):
            pass
        sleep(0.5)
    raise TimeoutError("llama-server no respondió con status=ok en /health")


def make_row(session, repetition, seconds, answer, success, error=None):
    requests = session.requests
    return {"ensayo": session.study, "caso": session.case, "modo": session.mode,
            "repeticion": repetition, "semilla": 20261126 + repetition,
            "tokens_prompt": sum(r["tokens_prompt"] for r in requests),
            "tokens_salida": sum(r["tokens_salida"] for r in requests),
            "latencia_s": round(seconds, 6), "llamadas_validas": sum(c["valida"] for c in session.calls),
            "llamadas_totales": len(session.calls), "exito": success,
            "reintentos": sum(c["reintento"] for c in session.calls),
            "fallos_equivalentes": sum(c["fallo_equivalente"] for c in session.calls),
            "recuperaciones": sum(c["herramienta"] == "leer_traza" and not c["fallo"]
                                  for c in session.calls),
            "catalogo_completo_solicitado": session.full_catalog,
            "respuesta": answer, "error": error, "peticiones": requests, "llamadas": session.calls}


def run_session(session, repetition, opener, url):
    started = monotonic()
    answer = ""
    try:
        for index in range(MAX_REQUESTS):
            start = monotonic()
            body = session.request_body(20261126 + repetition)
            if body["max_tokens"] <= 0:
                return make_row(session, repetition, monotonic() - started, answer, False,
                                "Presupuesto de salida agotado")
            reply = call_http(opener, url + "/v1/chat/completions",
                              body)
            usage = reply["usage"]
            counts = (usage["prompt_tokens"], usage["completion_tokens"])
            if any(type(count) is not int or count < 0 for count in counts):
                raise ValueError("usage inválido en la respuesta de llama-server")
            choice = reply["choices"][0]
            session.requests.append({"tokens_prompt": counts[0], "tokens_salida": counts[1],
                                     "latencia_s": round(monotonic() - start, 6),
                                     "fin": choice.get("finish_reason")})
            result = session.step(choice["message"], index)
            if result is not None:
                answer = result
                return make_row(session, repetition, monotonic() - started, answer,
                                session.success(answer))
        error = "Límite de peticiones alcanzado"
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        error = str(exc)
        if isinstance(exc, URLError) and hasattr(exc, "read"):
            error += " · " + exc.read(1500).decode("utf-8", "replace")
    return make_row(session, repetition, monotonic() - started, answer, False, error)


def markdown(data):
    rows = data["ejecuciones"]
    lines = ["# Inferencia real con llama-server", "",
             f"Modelo: `{data['modelo']}` · contexto: {data['contexto']} · "
             f"ejecuciones: {len(rows)}/{data['ejecuciones_previstas']}", "",
             "| Ensayo | Caso | Modo | Rep. | Prompt | Salida | Segundos | Válidas/total | Éxito | Reintentos |",
             "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |"]
    for row in rows:
        outcome = "Error" if row["error"] else "Sí" if row["exito"] else "No"
        lines.append(
            f"| {row['ensayo']} | {row['caso']} | {row['modo']} | {row['repeticion']} | "
            f"{row['tokens_prompt']} | {row['tokens_salida']} | {row['latencia_s']:.3f} | "
            f"{row['llamadas_validas']}/{row['llamadas_totales']} | {outcome} | {row['reintentos']} |")
    if data.get("variante") == "S-05b":
        lines.extend(["", "### S-05b por repetición", "",
                      "| Rep. | Aciertos/casos | Entrada total | Salida total | Latencia media (s) |",
                      "| ---: | ---: | ---: | ---: | ---: |"])
        for rep in range(1, data["repeticiones"] + 1):
            group = [row for row in rows if row["modo"] == "variante" and row["repeticion"] == rep]
            if len(group) == len(CSV_CASES):
                hits, prompt, output, seconds = (
                    sum(row[field] for row in group)
                    for field in ("exito", "tokens_prompt", "tokens_salida", "latencia_s"))
                lines.append(f"| {rep} | {hits}/{len(group)} | {prompt} | {output} | "
                             f"{seconds / len(group):.3f} |")
    lines.extend(["", "Los tokens proceden de `usage` en las respuestas recibidas y la latencia "
                  "abarca la sesión completa. El JSON incluye el detalle de peticiones, llamadas "
                  "y errores. Los reintentos cuentan repeticiones asociadas a un fallo registrado.", ""])
    return "\n".join(lines)


def write_reports(data, output, scratch):
    for extension, content in ((".json", json.dumps(data, ensure_ascii=False, indent=2) + "\n"),
                               (".md", markdown(data))):
        draft = scratch / ("informe" + extension)
        draft.write_text(content, encoding="utf-8")
        draft.replace(output.with_suffix(extension))


def report_data(server, model, plan, day):
    return {"version_esquema": 1, "fecha": day.isoformat(), "modelo": str(model),
            "binario": str(server), "contexto": 32768, "repeticiones": REPETITIONS,
            "ejecuciones_previstas": len(plan) * len(MODES) * REPETITIONS,
            "ejecuciones": []}


def validate_inputs(server, model):
    if not server.is_file() or not os.access(server, os.X_OK):
        raise ValueError(f"Binario no ejecutable: {server}")
    with model.open("rb") as handle:
        if handle.read(4) != b"GGUF":
            raise ValueError(f"Cabecera GGUF inválida: {model}")
    if RESULTS.resolve(strict=True) != RESULTS or not os.access(RESULTS, os.W_OK):
        raise ValueError(f"Directorio de resultados fuera de la copia o sin escritura: {RESULTS}")
    traces = load_traces()
    plan = list(cases())
    if len({(study, name) for study, name, _ in plan}) != len(plan) or len(traces) != 8:
        raise ValueError("Plan incompleto o con casos duplicados")
    return plan, traces


def select_plan(plan, study):
    return [case for case in plan if not study or case[0] == study]


def dry_run(server, model, study=None):
    plan, traces = validate_inputs(server, model)
    plan = select_plan(plan, study)
    filtered = study == "S-05"
    data = report_data(server, model, plan, date.today())
    if filtered:
        data["variante"] = "S-05b"
    with tempfile.TemporaryDirectory(prefix=".real-inference.", dir=ROOT / "bench") as directory:
        scratch = Path(directory)
        for repetition in range(1, REPETITIONS + 1):
            for study, name, prompt in plan:
                for mode in MODES:
                    session = Session(study, name, prompt, mode,
                                      scratch / str(len(data["ejecuciones"])), traces,
                                      s05b=filtered)
                    session.setup()
                    body = session.request_body(20261126 + repetition)
                    if not body["messages"][-1]["content"].endswith(prompt):
                        raise ValueError(f"Petición inválida: {study}/{name}/{mode}")
                    row = make_row(session, repetition, 0.0, "", False)
                    data["ejecuciones"].append(row)
        output = scratch / "real_dry_run"
        write_reports(data, output, scratch)
        restored = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))
        for row in restored["ejecuciones"]:
            for field in ("tokens_prompt", "tokens_salida", "llamadas_validas",
                          "llamadas_totales", "reintentos"):
                if type(row[field]) is not int or row[field] < 0:
                    raise ValueError(f"Campo inválido: {field}")
            if type(row["exito"]) is not bool or type(row["latencia_s"]) is not float:
                raise ValueError("Tipo inválido en latencia o éxito")
        table_rows = output.with_suffix(".md").read_text(encoding="utf-8").count("\n| S-")
        if restored != data or table_rows != data["ejecuciones_previstas"]:
            raise ValueError("Informes de prueba incompletos o inválidos")
    print(f"Dry-run OK: binario ejecutable, GGUF legible, {len(plan)} casos, "
          f"{table_rows} ejecuciones previstas e informes JSON/Markdown válidos.")


def run(port, pid, scratch, server, model, study=None):
    plan, traces = validate_inputs(server, model)
    plan = select_plan(plan, study)
    filtered = study == "S-05"
    day = date.today()
    suffix = "_s05b" if filtered else ""
    output = RESULTS / f"real_{day:%Y%m%d}{suffix}"
    data = report_data(server, model, plan, day)
    if filtered:
        data["variante"] = "S-05b"
    opener = build_opener(ProxyHandler({}))
    url = f"http://127.0.0.1:{port}"
    wait_health(opener, url, pid)
    had_error = False
    for repetition in range(1, REPETITIONS + 1):
        modes = MODES if repetition % 2 else MODES[::-1]
        for study, name, prompt in plan:
            for mode in modes:
                number = len(data["ejecuciones"]) + 1
                print(f"[{number}/{data['ejecuciones_previstas']}] {study} {name} {mode} "
                      f"(rep. {repetition})", flush=True)
                os.kill(pid, 0)
                session = Session(study, name, prompt, mode, scratch / str(number), traces,
                                  s05b=filtered)
                session.setup()
                row = run_session(session, repetition, opener, url)
                had_error |= bool(row["error"])
                data["ejecuciones"].append(row)
                write_reports(data, output, scratch)
    print(f"Informes: {output}.json y {output}.md", flush=True)
    return int(had_error)


def main():
    action, *args = sys.argv[1:]
    if action == "port":
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            print(sock.getsockname()[1])
    elif action == "validate":
        server, model, *study = args
        dry_run(Path(server), Path(model), *study)
    elif action == "run":
        port, pid, scratch, server, model, *study = args
        return run(int(port), int(pid), Path(scratch), Path(server), Path(model), *study)


if __name__ == "__main__":
    sys.exit(main())
