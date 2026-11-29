"""Búsqueda en los documentos de la persona por significado, sin salir del equipo.

Cada documento se parte en trozos y de cada trozo se guarda un vector (embedding)
en una base SQLite. Buscar es comparar el vector de la pregunta con los guardados.
Los vectores los calcula un modelo pequeño (EmbeddingGemma, ~330 MB) servido por
llama-server **en el procesador**: la gráfica queda entera para el modelo que
conversa. El servidor se arranca al indexar o buscar y se cierra al terminar, así
que no ocupa memoria el resto del tiempo.
"""
from __future__ import annotations

import array
import html
import json
import math
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

from . import config as config_mod

DEFAULTS = {
    "enabled": True,
    "folders": ["~/Documentos", "~/Documents"],
    "model": "",              # vacío = el primer .gguf de /var/lib/nodiss/busqueda
    "server": "",             # vacío = /opt/nodiss/llama/llama-server
    "threads": 0,             # 0 = la mitad de los núcleos
    "max_file_mb": 20,
    # Prefijos que pide EmbeddingGemma; con otro modelo pueden ir vacíos.
    "query_prefix": "task: search result | query: ",
    "doc_prefix": "title: none | text: ",
}
MODEL_DIRS = ("/var/lib/nodiss/busqueda", "/usr/share/nodiss/busqueda")
SERVER = "/opt/nodiss/llama/llama-server"
TEXT_EXT = {".txt", ".md", ".markdown", ".rst", ".org", ".tex", ".csv", ".log"}
EXTS = TEXT_EXT | {".pdf", ".odt", ".docx", ".html", ".htm"}
CHUNK = 900               # caracteres por trozo
OVERLAP = 120
MAX_CHARS = 2_000_000     # de un documento se indexa como mucho esto
BATCH = 16


class DocsError(Exception):
    pass


# -- texto de los documentos ----------------------------------------------------
_TAG = re.compile(r"<[^>]+>")


def _xml_text(data: bytes, paragraph: str) -> str:
    s = data.decode("utf-8", "replace")
    s = re.sub(rf"</{paragraph}>", "\n", s)
    return html.unescape(_TAG.sub("", s))


def extract(path: Path) -> str:
    """Texto de un documento; cadena vacía si no se puede leer."""
    ext = path.suffix.lower()
    try:
        if ext in TEXT_EXT:
            return path.read_text(encoding="utf-8", errors="replace")[:MAX_CHARS]
        if ext in (".html", ".htm"):
            s = path.read_text(encoding="utf-8", errors="replace")
            s = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", s)
            return html.unescape(_TAG.sub(" ", s))[:MAX_CHARS]
        if ext == ".pdf":
            tool = shutil.which("pdftotext")
            if not tool:
                return ""
            r = subprocess.run([tool, "-q", "-enc", "UTF-8", str(path), "-"],
                               capture_output=True, timeout=120)
            return r.stdout.decode("utf-8", "replace")[:MAX_CHARS]
        if ext == ".odt":
            with zipfile.ZipFile(path) as z:
                return _xml_text(z.read("content.xml"), "text:p")[:MAX_CHARS]
        if ext == ".docx":
            with zipfile.ZipFile(path) as z:
                return _xml_text(z.read("word/document.xml"), "w:p")[:MAX_CHARS]
    except (OSError, subprocess.SubprocessError, zipfile.BadZipFile, KeyError):
        return ""
    return ""


def chunks(text: str) -> list[str]:
    """Trozos de ~CHUNK caracteres cortados por párrafo o frase, con algo de solape."""
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()
    out, i, n = [], 0, len(text)
    while i < n:
        end = min(i + CHUNK, n)
        if end < n:
            cut = max(text.rfind("\n\n", i + CHUNK // 2, end), text.rfind(". ", i + CHUNK // 2, end))
            if cut < 0:
                cut = text.rfind(" ", i + CHUNK // 2, end)
            if cut > 0:
                end = cut + 1
        piece = text[i:end].strip()
        if len(piece) >= 20 or (piece and not out):
            out.append(piece)
        if end >= n:
            break
        i = max(end - OVERLAP, i + 1)
    return out


# -- vectores -------------------------------------------------------------------
def find(cfg: dict | None = None) -> dict:
    cfg = {**DEFAULTS, **(cfg or {})}
    server = cfg["server"] or SERVER
    model = cfg["model"]
    if not model:
        for d in (os.environ.get("NODISS_BUSQUEDA_DIR") or "", *MODEL_DIRS):
            found = sorted(Path(d).glob("*.gguf")) if d and Path(d).is_dir() else []
            if found:
                model = str(found[0])
                break
    missing = []
    if not Path(server).is_file():
        missing.append("llama-server")
    if not model or not Path(model).is_file():
        missing.append("el modelo de búsqueda (sudo nodiss-busqueda-setup)")
    return {"server": server, "model": model, "missing": missing}


class Embedder:
    """llama-server con el modelo de vectores, en el procesador, mientras dure el `with`."""

    def __init__(self, cfg: dict | None = None):
        self.cfg = {**DEFAULTS, **(cfg or {})}
        self.proc: subprocess.Popen | None = None
        self.url = ""

    def __enter__(self):
        have = find(self.cfg)
        if have["missing"]:
            raise DocsError("Para buscar en documentos falta " + " y ".join(have["missing"]) + ".")
        with socket.socket() as s:                 # un puerto libre cualquiera
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        threads = int(self.cfg["threads"]) or max(1, (os.cpu_count() or 2) // 2)
        env = dict(os.environ, CUDA_VISIBLE_DEVICES="")        # ni un MB de la gráfica
        libs = str(Path(have["server"]).parent)
        env["LD_LIBRARY_PATH"] = libs + (":" + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
        self.proc = subprocess.Popen(
            [have["server"], "-m", have["model"], "--embedding", "-ngl", "0", "-c", "2048",
             "-t", str(threads), "--host", "127.0.0.1", "--port", str(port), "--no-webui"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
        self.url = f"http://127.0.0.1:{port}"
        deadline = time.time() + 60
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise DocsError("El servidor de vectores no arrancó.")
            try:
                with urllib.request.urlopen(self.url + "/health", timeout=2) as r:
                    if r.status == 200:
                        return self
            except (urllib.error.URLError, OSError):
                time.sleep(0.15)
        self.__exit__(None, None, None)
        raise DocsError("El servidor de vectores tardó demasiado en arrancar.")

    def __exit__(self, *exc):
        if self.proc is not None and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        self.proc = None

    def embed(self, texts: list[str]) -> list[array.array]:
        out = []
        for i in range(0, len(texts), BATCH):
            body = json.dumps({"input": texts[i:i + BATCH]}).encode()
            req = urllib.request.Request(self.url + "/v1/embeddings", body, {"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    data = json.load(r)["data"]
            except (urllib.error.URLError, OSError, KeyError, ValueError) as e:
                raise DocsError(f"No se pudieron calcular los vectores: {e}") from None
            for d in sorted(data, key=lambda d: d.get("index", 0)):
                out.append(_unit(d["embedding"]))
        return out

    def embed_docs(self, texts: list[str]) -> list[array.array]:
        return self.embed([self.cfg["doc_prefix"] + t for t in texts])

    def embed_query(self, text: str) -> array.array:
        return self.embed([self.cfg["query_prefix"] + text])[0]


def _unit(v) -> array.array:
    norm = math.sqrt(math.sumprod(v, v)) or 1.0
    return array.array("f", [x / norm for x in v])


# -- índice ---------------------------------------------------------------------
def db_path() -> Path:
    return config_mod.data_dir() / "documentos.db"


def _open(path: Path | None = None) -> sqlite3.Connection:
    con = sqlite3.connect(str(path or db_path()))
    con.executescript("""
        CREATE TABLE IF NOT EXISTS files(path TEXT PRIMARY KEY, mtime REAL, size INTEGER, chunks INTEGER);
        CREATE TABLE IF NOT EXISTS chunks(path TEXT, pos INTEGER, text TEXT, vec BLOB);
        CREATE INDEX IF NOT EXISTS chunks_path ON chunks(path);
        CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
    """)
    return con


def folders(cfg: dict | None = None) -> list[Path]:
    cfg = {**DEFAULTS, **(cfg or {})}
    seen, out = set(), []
    override = os.environ.get("NODISS_DOCS_DIRS")          # pruebas y banco
    for f in (override.split(os.pathsep) if override else cfg["folders"]):
        p = Path(os.path.expanduser(str(f)))
        try:
            real = p.resolve()
        except OSError:
            continue
        if p.is_dir() and real not in seen:
            seen.add(real)
            out.append(p)
    return out


def scan(cfg: dict | None = None) -> list[Path]:
    """Documentos indexables de las carpetas configuradas (sin ocultos ni enlaces)."""
    cfg = {**DEFAULTS, **(cfg or {})}
    limit = float(cfg["max_file_mb"]) * 1_000_000
    out = []
    for base in folders(cfg):
        for root, dirs, files in os.walk(base):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in ("node_modules", "__pycache__"))
            for name in sorted(files):
                p = Path(root, name)
                if name.startswith(".") or p.suffix.lower() not in EXTS or p.is_symlink():
                    continue
                try:
                    if 0 < p.stat().st_size <= limit:
                        out.append(p)
                except OSError:
                    pass
    return out


def index(cfg: dict | None = None, progress=None, db: Path | None = None) -> dict:
    """Pone el índice al día: añade lo nuevo, rehace lo cambiado y quita lo borrado."""
    cfg = {**DEFAULTS, **(cfg or {})}
    con = _open(db)
    try:
        model_id = Path(find(cfg)["model"] or "").name
        if (con.execute("SELECT value FROM meta WHERE key='model'").fetchone() or ("",))[0] != model_id:
            con.execute("DELETE FROM chunks")           # vectores de otro modelo no son comparables
            con.execute("DELETE FROM files")
        known = {p: (m, s) for p, m, s in con.execute("SELECT path, mtime, size FROM files")}
        present = scan(cfg)
        todo = []
        for p in present:
            st = p.stat()
            if known.get(str(p)) != (st.st_mtime, st.st_size):
                todo.append((p, st))
        gone = set(known) - {str(p) for p in present}
        for path in gone:
            con.execute("DELETE FROM chunks WHERE path=?", (path,))
            con.execute("DELETE FROM files WHERE path=?", (path,))
        stats = {"documentos": len(present), "nuevos": 0, "quitados": len(gone), "vacios": 0, "trozos": 0}
        if todo:
            with Embedder(cfg) as emb:
                for n, (p, st) in enumerate(todo, 1):
                    if progress:
                        progress(n, len(todo), p)
                    parts = chunks(extract(p))
                    vecs = emb.embed_docs(parts) if parts else []
                    con.execute("DELETE FROM chunks WHERE path=?", (str(p),))
                    con.executemany("INSERT INTO chunks VALUES(?,?,?,?)",
                                    [(str(p), i, t, v.tobytes()) for i, (t, v) in enumerate(zip(parts, vecs))])
                    con.execute("INSERT OR REPLACE INTO files VALUES(?,?,?,?)",
                                (str(p), st.st_mtime, st.st_size, len(parts)))
                    con.commit()
                    stats["nuevos"] += 1
                    stats["trozos"] += len(parts)
                    stats["vacios"] += not parts
        con.execute("INSERT OR REPLACE INTO meta VALUES('model', ?)", (model_id,))
        con.execute("INSERT OR REPLACE INTO meta VALUES('indexed', ?)", (str(time.time()),))
        con.commit()
        return stats
    finally:
        con.close()


def ready(cfg: dict | None = None) -> bool:
    """Hay modelo y algo indexado: tiene sentido ofrecer la búsqueda al agente."""
    cfg = {**DEFAULTS, **(cfg or {})}
    if not cfg.get("enabled", True) or find(cfg)["missing"]:
        return False
    try:
        return status()["documentos"] > 0
    except sqlite3.Error:
        return False


def status(db: Path | None = None) -> dict:
    con = _open(db)
    try:
        files, parts = con.execute("SELECT COUNT(*), COALESCE(SUM(chunks), 0) FROM files").fetchone()
        when = con.execute("SELECT value FROM meta WHERE key='indexed'").fetchone()
        return {"documentos": files, "trozos": parts, "actualizado": float(when[0]) if when else 0.0}
    finally:
        con.close()


def search(query: str, cfg: dict | None = None, limit: int = 5, db: Path | None = None) -> list[dict]:
    """Los documentos que mejor responden a la pregunta: [{"path", "score", "text"}]."""
    cfg = {**DEFAULTS, **(cfg or {})}
    con = _open(db)
    try:
        rows = con.execute("SELECT path, text, vec FROM chunks").fetchall()
    finally:
        con.close()
    if not rows:
        return []
    with Embedder(cfg) as emb:
        q = emb.embed_query(query)
    best: dict[str, tuple[float, str]] = {}
    for path, text, blob in rows:
        v = array.array("f")
        v.frombytes(blob)
        if len(v) != len(q):
            continue
        score = math.sumprod(q, v)
        if score > best.get(path, (-2.0, ""))[0]:
            best[path] = (score, text)
    top = sorted(best.items(), key=lambda kv: kv[1][0], reverse=True)[:limit]
    return [{"path": p, "score": round(s, 3), "text": t} for p, (s, t) in top]
