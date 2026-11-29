"""Configuración de NoDiss.

Orden de carga (cada capa pisa a la anterior):
  1. valores por defecto de este archivo
  2. /etc/nodiss/nodiss.toml           (del sistema, lo pone la distro)
  3. ~/.config/nodiss/config.toml    (del usuario)

/etc/nodiss/policy.toml es aparte y solo lo puede escribir root: fija el modo
máximo de autonomía. El usuario (y por tanto el agente, que corre como el
usuario) puede bajar el modo, pero no subirlo por encima de ese techo.
"""
from __future__ import annotations

import copy
import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .policy import MODES, Risk, min_mode

DEFAULTS: dict = {
    "mode": "auto",
    "llm": {
        "base_url": "http://127.0.0.1:8642/v1",
        "model": "nodiss",
        # Opcional: otro modelo (más capaz y más lento) para programar. Necesita un
        # servidor que sirva los dos por nombre, como llama-server en modo router.
        # Vacío = se usa siempre "model".
        "code_model": "",
        # Si code_model no se puede cargar (p. ej. un MoE grande con la RAM llena), este.
        "code_model_fallback": "",
        "api_key": "",
        "temperature": 0.6,
        "top_p": 0.8,
        "top_k": 20,
        "max_tokens": 4096,      # un archivo de código de ~350 líneas cabe en una llamada
        "context": 16384,
        "timeout": 300,
        "enable_thinking": False,
        "presence_penalty": 0.0,  # >0 penaliza repetir tokens (0 = como siempre)
        "dry_multiplier": 0.0,    # >0 activa DRY de llama-server (también dry_base, dry_allowed_length…)
    },
    # Opcional: delegar en un servicio externo compatible con la API de OpenAI
    # (DeepSeek, OpenRouter, etc.). Apagado por defecto: si se activa, lo que
    # el agente lee (archivos, salidas de comandos) sale de tu equipo.
    "cloud": {
        "enabled": False,
        "base_url": "https://api.deepseek.com/v1",
        "model": "deepseek-chat",
        "api_key_env": "NODISS_CLOUD_API_KEY",
    },
    # Búsqueda y lectura en internet. Lo que se busca o visita sale del equipo.
    "web": {"enabled": True},
    "memory": {"enabled": True},
    # Dictado con whisper.cpp en el procesador (voice.py explica cada clave).
    "voice": {"enabled": True, "bin": "", "model": "", "language": "es", "threads": 0,
              "max_seconds": 120, "speak": False, "tts_bin": "", "tts_voice": "",
              "vad_model": "", "keep_last": True,
              "prompt": "Órdenes para el ordenador: carpeta, descargas, archivo, Kdenlive, Firefox, Dolphin, Konsole, NoDiss."},
    "ui": {"theme": "sistema", "density": "normal", "animate": True},   # memoria entre conversaciones (~/.config/nodiss/memoria.txt)
    # Búsqueda en documentos por significado (docsearch.py explica cada clave).
    "docs": {"enabled": True, "folders": ["~/Documentos", "~/Documents"], "model": "", "server": "",
             "threads": 0, "max_file_mb": 20,
             "query_prefix": "task: search result | query: ", "doc_prefix": "title: none | text: "},
    "agent": {
        "max_steps": 15,
        "max_steps_code": 25,    # al programar (probar y corregir necesita más pasos)
        "command_timeout": 120,
        "max_output_chars": 6000,
        "verify_code": True,     # recordar ejecutar el código cambiado antes de responder
        "plan_code": "auto",     # planificar antes de programar: auto (peticiones largas) | true | false
    },
    "autopilot": {
        "enabled": False,
        "max_risk": "modify",          # safe | modify | elevated
        "instructions": (
            "Revisa el estado del equipo. Si hay servicios de usuario caídos, "
            "intenta reiniciarlos una vez y comprueba si quedaron activos; si "
            "vuelven a fallar, no insistas: repórtalo con lo que diga su registro. Si el disco supera el 90 %, limpia cachés y "
            "temporales. No instales ni desinstales nada. Si algo necesita mi "
            "decisión, déjalo anotado y avísame con una notificación breve."
        ),
    },
}


def etc_dir() -> Path:
    return Path(os.environ.get("NODISS_ETC", "/etc/nodiss"))


def config_dir() -> Path:
    base = os.environ.get("NODISS_CONFIG_DIR")
    if base:
        return Path(base)
    return Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "nodiss"


def data_dir() -> Path:
    base = os.environ.get("NODISS_DATA_DIR")
    if base:
        p = Path(base)
    else:
        p = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "nodiss"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _merge(base: dict, extra: dict) -> dict:
    for k, v in extra.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            base[k] = v
    return base


def _read(path: Path) -> dict:
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except FileNotFoundError:
        return {}
    except (tomllib.TOMLDecodeError, OSError) as e:
        raise SystemExit(f"nodiss: no pude leer {path}: {e}")


@dataclass
class Config:
    raw: dict = field(default_factory=lambda: copy.deepcopy(DEFAULTS))
    max_mode: str = "auto"
    root_shell: bool = False      # solo se activa en /etc/nodiss/policy.toml (root)
    root_cmd: list = field(default_factory=lambda: ["pkexec", "/usr/lib/nodiss/nodiss-root"])

    @property
    def mode(self) -> str:
        m = self.raw.get("mode", "auto")
        if m not in MODES:
            m = "ask"
        return min_mode(m, self.max_mode)

    def section(self, name: str) -> dict:
        return self.raw.get(name, {})

    @property
    def unattended_ceiling(self) -> Risk:
        name = str(self.section("autopilot").get("max_risk", "modify")).upper()
        risk = Risk.__members__.get(name, Risk.MODIFY)
        return min(risk, Risk.ELEVATED)


def load() -> Config:
    raw = copy.deepcopy(DEFAULTS)
    _merge(raw, _read(etc_dir() / "nodiss.toml"))
    _merge(raw, _read(config_dir() / "config.toml"))
    policy = _read(etc_dir() / "policy.toml")
    max_mode = policy.get("max_mode", "auto")
    if max_mode not in MODES:
        max_mode = "ask"
    cfg = Config(raw=raw, max_mode=max_mode,
                 root_shell=policy.get("allow_root_shell") is True)
    if os.environ.get("NODISS_ROOT_CMD"):
        cfg.root_cmd = os.environ["NODISS_ROOT_CMD"].split()
    return cfg


def set_user_value(section: str, key: str, value) -> None:
    """Guarda un ajuste de la persona en su config.toml (sección [section]).
    Lo usa la interfaz (tema, tamaño…); el agente no puede llamarlo."""
    path = config_dir() / "config.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = path.read_text().splitlines() if path.exists() else []
    val = (("true" if value else "false") if isinstance(value, bool) else
           str(value) if isinstance(value, (int, float)) else '"' + str(value).replace('"', "") + '"')
    out, cur, done, has_section = [], None, False, False
    for line in lines:
        st = line.strip()
        if st.startswith("[") and st.endswith("]"):
            if cur == section and not done:
                out.append(f"{key} = {val}")
                done = True
            cur = st[1:-1].strip()
            has_section = has_section or cur == section
        elif cur == section and st.split("=")[0].strip() == key:
            if not done:
                out.append(f"{key} = {val}")
                done = True
            continue
        out.append(line)
    if not done:
        if cur == section:
            out.append(f"{key} = {val}")
        else:
            out += ["", f"[{section}]", f"{key} = {val}"]
    path.write_text("\n".join(out) + "\n")


def set_user_mode(mode: str) -> None:
    """Guarda el modo elegido por la persona (lo llama la interfaz, no el agente)."""
    if mode not in MODES:
        raise ValueError(mode)
    path = config_dir() / "config.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = path.read_text().splitlines() if path.exists() else []
    out, done = [], False
    in_table = False
    for line in lines:
        s = line.strip()
        if s.startswith("["):
            in_table = True
        if not in_table and s.split("=")[0].strip() == "mode":
            out.append(f'mode = "{mode}"')
            done = True
        else:
            out.append(line)
    if not done:
        out.insert(0, f'mode = "{mode}"')
    path.write_text("\n".join(out) + "\n")
