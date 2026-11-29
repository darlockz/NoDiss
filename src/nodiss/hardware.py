"""Detección de hardware y elección del modelo que mejor cabe en el equipo."""
from __future__ import annotations

import glob
import os
import shutil
import subprocess
from pathlib import Path

HF = "https://huggingface.co/{repo}/resolve/main/{file}"

# Familia Qwen3.5 (Apache 2.0), cuantización Q4_K_M. Ver docs/INVESTIGACION-MODELO.md.
# Los repos de 4B y 2B siguen el patrón de nombres del de 9B; `nodiss setup`
# comprueba que la descarga exista antes de configurar nada.
PROFILES = {
    "9b": {"label": "Qwen3.5-9B (Q4_K_M)", "repo": "unsloth/Qwen3.5-9B-GGUF",
           "file": "Qwen3.5-9B-Q4_K_M.gguf", "size_gb": 5.7},
    "4b": {"label": "Qwen3.5-4B (Q4_K_M)", "repo": "unsloth/Qwen3.5-4B-GGUF",
           "file": "Qwen3.5-4B-Q4_K_M.gguf", "size_gb": 2.7},
    "2b": {"label": "Qwen3.5-2B (Q4_K_M)", "repo": "unsloth/Qwen3.5-2B-GGUF",
           "file": "Qwen3.5-2B-Q4_K_M.gguf", "size_gb": 1.3},
    # MoE para programar (35B, 3B activos, 40 capas): la atención y algunas capas en la gráfica,
    # los expertos del resto en la RAM. En 8 GB + 16 GB, 97,7 % en código frente a 94 % del 9B.
    "35b-a3b": {"label": "Qwen3.6-35B-A3B (UD-IQ4_XS, MoE)", "repo": "unsloth/Qwen3.6-35B-A3B-GGUF",
                "file": "Qwen3.6-35B-A3B-UD-IQ4_XS.gguf", "size_gb": 17.7, "layers": 40},
}


def model_name(profile: str) -> str:
    """Nombre con el que lo sirve el router (el archivo sin .gguf)."""
    return PROFILES[profile]["file"].removesuffix(".gguf")


def cpu_moe_layers(vram_mb: int) -> int:
    """Capas del MoE cuyos expertos van a la RAM: ~0,41 GB por capa en la gráfica, dejando
    3,5 GB para la atención, la caché y el cálculo (con 8 GB salen 30, medido: 26 no cabía)."""
    return max(0, min(40, 40 - int((vram_mb / 1024 - 3.5) / 0.41)))


def _run(argv, timeout=10) -> str:
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        return r.stdout if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def ram_mb() -> int:
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal"):
                return int(line.split()[1]) // 1024
    except (OSError, ValueError):
        pass
    return 0


def gpus() -> list:
    found = []
    if shutil.which("nvidia-smi"):
        out = _run(["nvidia-smi", "--query-gpu=name,memory.total",
                    "--format=csv,noheader,nounits"])
        for line in out.strip().splitlines():
            parts = [p.strip() for p in line.rsplit(",", 1)]
            if len(parts) == 2 and parts[1].isdigit():
                found.append({"name": parts[0], "vram_mb": int(parts[1]), "vendor": "nvidia"})
    # AMD (y algunos Intel) exponen la VRAM dedicada en sysfs
    for path in glob.glob("/sys/class/drm/card*/device/mem_info_vram_total"):
        try:
            mb = int(Path(path).read_text().strip()) // (1024 * 1024)
            vendor = Path(os.path.dirname(path), "vendor").read_text().strip()
        except (OSError, ValueError):
            continue
        if vendor == "0x1002" and mb >= 1024:
            found.append({"name": "AMD Radeon", "vram_mb": mb, "vendor": "amd"})
    if not found:
        out = _run(["lspci"])
        for line in out.splitlines():
            if "NVIDIA" in line and ("VGA" in line or "3D" in line):
                found.append({"name": line.split(":", 2)[-1].strip(), "vram_mb": 0,
                              "vendor": "nvidia-sin-driver"})
    return found


def detect() -> dict:
    return {"ram_mb": ram_mb(), "gpus": gpus(), "threads": os.cpu_count() or 4}


def choose(hw: dict) -> dict:
    """Devuelve {'profile', 'ctx', 'ngl', 'notes'} para el hardware dado."""
    vram = max([g["vram_mb"] for g in hw.get("gpus", [])] or [0])
    ram = hw.get("ram_mb", 0)
    notes = []
    if any(g["vendor"] == "nvidia-sin-driver" for g in hw.get("gpus", [])):
        notes.append("Hay una GPU NVIDIA sin controlador: instala el driver "
                     "(nodiss-nvidia-setup) y vuelve a ejecutar 'nodiss setup'.")
    if vram >= 7500:
        # Reparto: el 4B maneja el equipo y otro programa (el router cambia en 1-13 s).
        moe = ram >= 15000
        if not moe:
            notes.append("Con menos de 16 GB de RAM programa el 9B: el MoE de 35B necesita la "
                         "RAM para sus expertos.")
        return {"profile": "4b", "ctx": 32768, "ngl": 99, "notes": notes,
                "code": "35b-a3b" if moe else "9b", "fallback": "9b" if moe else "",
                "preset": {"n-cpu-moe": cpu_moe_layers(vram)} if moe else {}}
    if vram >= 5500:
        pick = ("4b", 32768, 99)
    elif vram >= 3500:
        pick = ("4b", 8192, 99)
    elif ram >= 15000:
        pick = ("4b", 8192, 0)
        notes.append("Sin GPU utilizable: el modelo correrá en CPU (más lento).")
    else:
        pick = ("2b", 8192 if ram >= 7000 else 4096, 0)
        notes.append("Equipo modesto: se usa el modelo más pequeño, en CPU. "
                     "Servirá para tareas simples, no para planes de varios pasos.")
    return {"profile": pick[0], "ctx": pick[1], "ngl": pick[2], "notes": notes}


def llm_env(choice: dict, models_dir: str = "/var/lib/nodiss/models", port: int = 8642) -> str:
    p = PROFILES[choice["profile"]]
    return (
        "# Generado por 'nodiss setup'. Lo lee nodiss-llm.service.\n"
        f"NODISS_MODEL={models_dir}/{p['file']}\n"
        + ("# Modo router: sirve por nombre todos los modelos de la carpeta\nNODISS_ROUTER=1\n"
           if choice.get("code") else "") +
        f"NODISS_CTX={choice['ctx']}\n"
        f"NODISS_NGL={choice['ngl']}\n"
        f"NODISS_PORT={port}\n"
        "# RAM del sistema (MiB) que llama-server puede usar para recordar conversaciones\n"
        "NODISS_CACHE_RAM=1024\n"
        "# Opciones extra para llama-server (p. ej. --threads 6)\n"
        "NODISS_EXTRA=\n")


def models_ini(choice: dict) -> str:
    """Ajustes por modelo para el router (/etc/nodiss/models.ini)."""
    head = "; Generado por 'nodiss setup'. Lo lee nodiss-llm-start.\nversion = 1\n"
    if not choice.get("preset"):
        return head
    return head + f"\n[{model_name(choice['code'])}]\n" + "".join(
        f"{k} = {v}\n" for k, v in choice["preset"].items())


def set_llm_models(toml: str, choice: dict) -> str:
    """Pone model, code_model y code_model_fallback en la sección [llm] de nodiss.toml."""
    values = {"model": model_name(choice["profile"]),
              "code_model": model_name(choice["code"]) if choice.get("code") else "",
              "code_model_fallback": model_name(choice["fallback"]) if choice.get("fallback") else ""}
    out, section = [], ""
    for line in toml.splitlines():
        st = line.strip()
        if st.startswith("[") and st.endswith("]"):
            if section == "[llm]":
                out += [f'{k} = "{v}"' for k, v in values.items()]
                values = {}
            section = st
        elif section == "[llm]" and st.split("=")[0].strip() in values:
            continue
        out.append(line)
    if values:
        out += (["[llm]"] if section != "[llm]" else []) + [f'{k} = "{v}"' for k, v in values.items()]
    return "\n".join(out) + "\n"


def model_url(profile: str) -> str:
    p = PROFILES[profile]
    return HF.format(repo=p["repo"], file=p["file"])
