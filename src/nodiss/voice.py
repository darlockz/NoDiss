"""Voz: dictado con whisper.cpp y lectura de respuestas con Piper, en el procesador.

No usa la gráfica (está ocupada por el modelo) ni sale del equipo. Hace falta el
programa `whisper-cli` y un modelo ggml; `find()` dice qué falta. La grabación va
con PipeWire (`pw-record`) o, si no está, con ALSA (`arecord`), a 16 kHz mono, que
es lo que espera whisper.
"""
from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import tempfile
from pathlib import Path

DEFAULTS = {
    "enabled": True,
    "bin": "",            # vacío = se busca whisper-cli en los sitios habituales
    "model": "",          # vacío = el primer ggml-*.bin de la carpeta de modelos
    "language": "es",     # código de idioma, o "auto"
    "threads": 0,         # 0 = la mitad de los núcleos (el resto queda para el equipo)
    "max_seconds": 120,   # tope de una grabación
    # Vocabulario que whisper tiende a oír mal; se le da como contexto.
    "speak": False,       # leer las respuestas en voz alta (Piper)
    "tts_bin": "",        # vacío = /usr/lib/nodiss/piper/bin/piper
    "tts_voice": "",      # vacío = el primer *.onnx de la carpeta de modelos
    "vad_model": "",      # vacío = ggml-silero*.bin de la carpeta de modelos (detector de voz)
    "keep_last": True,    # guarda la última grabación (para revisar qué se oyó)
    "prompt": "Órdenes para el ordenador: carpeta, descargas, archivo, Kdenlive, Firefox, Dolphin, Konsole, NoDiss.",
}
BIN_DIRS = ("/usr/lib/nodiss/whisper", "/usr/local/bin", "/usr/bin")
MODEL_DIRS = ("/var/lib/nodiss/voz", "/usr/share/nodiss/voz")
# Lo que whisper escribe cuando no oye a nadie; no es algo que dijera la persona.
_NOISE = ("[blank_audio]", "[música]", "[music]", "(música)", "[silencio]", "[ruido]", "[ sin audio ]")
# Frases que whisper se inventa con silencio o ruido (vienen de subtítulos de vídeos):
# medido el 16-11 con silencio y ruido de fondo. Solo se quitan si son todo el texto.
_PHANTOM = re.compile(r"^\W*(¡?suscr[ií]bete!?|gracias por ver(lo| el v[ií]deo)?\.?|gracias\.?|"
                      r"subt[ií]tulos (realizados|por).*|amara\.org.*|thanks for watching!?|thank you\.?|"
                      r"you|\.+)\W*$", re.I)


class VoiceError(Exception):
    pass


def find(cfg: dict | None = None) -> dict:
    """Qué hay disponible: {"bin", "model", "recorder", "missing": [...]}."""
    cfg = {**DEFAULTS, **(cfg or {})}
    extra = [d for d in (os.environ.get("NODISS_VOZ_DIR"),) if d]
    binary = cfg["bin"] or shutil.which("whisper-cli") or ""
    if not binary:
        for d in (*extra, *BIN_DIRS):
            p = Path(d, "whisper-cli")
            if p.is_file() and os.access(p, os.X_OK):
                binary = str(p)
                break
    model = cfg["model"]
    if not model:
        for d in (*extra, *MODEL_DIRS):
            found = [f for f in sorted(Path(d).glob("ggml-*.bin")) if "silero" not in f.name] \
                if Path(d).is_dir() else []
            if found:
                # Si hay varios, el que mejor oye: turbo > medium > small > base.
                rank = lambda f: next((i for i, k in enumerate(("turbo", "medium", "small", "base"))
                                       if k in f.name), 9)
                model = str(min(found, key=rank))
                break
    vad = cfg.get("vad_model") or ""
    if not vad:
        for d in (*extra, *MODEL_DIRS):
            found = sorted(Path(d).glob("ggml-silero*.bin")) if Path(d).is_dir() else []
            if found:
                vad = str(found[-1])
                break
    recorder = shutil.which("pw-record") or shutil.which("arecord") or ""
    missing = []
    if not binary or not Path(binary).is_file():
        missing.append("el programa whisper-cli")
    if not model or not Path(model).is_file():
        missing.append("un modelo de voz (ggml-*.bin en /var/lib/nodiss/voz)")
    if not recorder:
        missing.append("pw-record o arecord para grabar")
    return {"bin": binary, "model": model, "vad": vad, "recorder": recorder, "missing": missing}


def clean(text: str) -> str:
    """Texto dictado en una línea, sin las marcas que whisper pone al silencio."""
    out = " ".join(text.split())
    low = out.lower()
    for mark in _NOISE:
        i = low.find(mark)
        while i >= 0:
            out = out[:i] + out[i + len(mark):]
            low = out.lower()
            i = low.find(mark)
    out = " ".join(out.split())
    return "" if _PHANTOM.match(out) else out


def transcribe(wav: str, cfg: dict | None = None, timeout: int = 180) -> str:
    cfg = {**DEFAULTS, **(cfg or {})}
    have = find(cfg)
    lacking = [m for m in have["missing"] if "grabar" not in m]
    if lacking:
        raise VoiceError("Para dictar falta " + " y ".join(lacking) + ".")
    threads = int(cfg["threads"]) or max(1, (os.cpu_count() or 2) // 2)
    cmd = [have["bin"], "-m", have["model"], "-f", wav, "-l", str(cfg["language"]),
           "-t", str(threads), "-nt", "-np"]
    if cfg["prompt"]:
        cmd += ["--prompt", str(cfg["prompt"])]
    ctx = _audio_ctx(wav)
    if ctx:
        # whisper procesa siempre 30 s; para un dictado corto basta una ventana a su medida.
        # Medido el 16-11 con el modelo medium: 5,9 → 2,2 s por frase, mismo texto.
        cmd += ["-ac", str(ctx)]
    if have["vad"]:
        # Sin esto, el silencio del principio (los auriculares Bluetooth tardan ~1,5 s en
        # abrir el micrófono) y las pausas salían como «¡Suscríbete!» o «Gracias por ver
        # el video». Con el detector, esos tramos no llegan a whisper.
        cmd += ["--vad", "-vm", have["vad"]]
    if cfg.get("keep_last", True):
        try:
            from . import config as config_mod
            shutil.copyfile(wav, config_mod.data_dir() / "ultimo-dictado.wav")
        except OSError:
            pass
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise VoiceError("La transcripción tardó demasiado.") from None
    if r.returncode != 0:
        raise VoiceError("whisper falló: " + (r.stderr.strip().splitlines() or ["sin detalle"])[-1][:200])
    return clean(r.stdout)


def _audio_ctx(wav: str) -> int:
    """Ventana de audio de whisper (1500 = 30 s) para la duración de la grabación, con margen.
    0 = la entera (grabaciones de más de ~26 s o que no se pueden leer)."""
    import wave
    try:
        with wave.open(wav) as w:
            secs = w.getnframes() / float(w.getframerate() or 16000)
    except (OSError, EOFError, wave.Error):
        return 0
    ctx = max(512, int(secs * 50) + 192)
    return 0 if ctx >= 1500 else ctx


class Recorder:
    """Graba hasta que se llama a stop(); devuelve la ruta del WAV."""

    def __init__(self, cfg: dict | None = None):
        self.cfg = {**DEFAULTS, **(cfg or {})}
        self.proc: subprocess.Popen | None = None
        self.path = ""

    def start(self) -> None:
        rec = find(self.cfg)["recorder"]
        if not rec:
            raise VoiceError("No hay con qué grabar (pw-record o arecord).")
        fd, self.path = tempfile.mkstemp(prefix="nodiss-voz-", suffix=".wav")
        os.close(fd)
        if rec.endswith("pw-record"):
            cmd = [rec, "--rate", "16000", "--channels", "1", "--format", "s16", self.path]
        else:
            cmd = [rec, "-q", "-f", "S16_LE", "-r", "16000", "-c", "1",
                   "-d", str(int(self.cfg["max_seconds"])), self.path]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    @property
    def active(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def ready(self) -> bool:
        """¿Ya llega sonido de verdad? Los auriculares Bluetooth tardan ~1,5 s en pasar al
        modo micrófono y hasta entonces se graban ceros: lo dicho ahí se pierde."""
        try:
            with open(self.path, "rb") as f:
                f.seek(44)
                data = f.read()
        except OSError:
            return False
        return any(data[i:i + 2] != b"\0\0" for i in range(0, len(data) - 1, 2))

    def wait_ready(self, timeout: float = 4.0) -> bool:
        import time
        end = time.time() + timeout
        while time.time() < end:
            if not self.active:
                return False
            if self.ready():
                return True
            time.sleep(0.05)
        return False

    def stop(self) -> str:
        if self.proc is None:
            raise VoiceError("No se estaba grabando.")
        if self.proc.poll() is None:
            self.proc.send_signal(signal.SIGINT)      # cierra bien la cabecera del WAV
            try:
                self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        self.proc = None
        if not Path(self.path).is_file() or Path(self.path).stat().st_size < 1000:
            self.discard()
            raise VoiceError("No se grabó nada: comprueba el micrófono.")
        return self.path

    def discard(self) -> None:
        if self.proc is not None and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait()
        self.proc = None
        if self.path:
            Path(self.path).unlink(missing_ok=True)
            self.path = ""


def dictate_once(cfg: dict | None = None, wait=input) -> str:
    """Graba hasta que `wait()` vuelve (por defecto, Intro) y devuelve el texto."""
    rec = Recorder(cfg)
    rec.start()
    try:
        if not rec.wait_ready():
            import sys
            print("El micrófono no da sonido todavía; habla igualmente.", file=sys.stderr)
        else:
            import sys
            print("Escuchando… pulsa Intro cuando termines.", file=sys.stderr)
        wait()
        wav = rec.stop()
    except BaseException:
        rec.discard()
        raise
    try:
        return transcribe(wav, cfg)
    finally:
        rec.discard()


# -- lectura en voz alta ----------------------------------------------------------
# Ojo: en Debian /usr/bin/piper es otro programa (configura ratones); por eso no se
# busca en el PATH, solo en la instalación propia.
PIPER = "/usr/lib/nodiss/piper/bin/piper"
MAX_SPOKEN = 700          # caracteres; una respuesta más larga se lee hasta ahí


def find_tts(cfg: dict | None = None) -> dict:
    cfg = {**DEFAULTS, **(cfg or {})}
    binary = cfg["tts_bin"] or PIPER
    model = cfg["tts_voice"]
    if not model:
        for d in (os.environ.get("NODISS_VOZ_DIR") or "", *MODEL_DIRS):
            found = sorted(Path(d).glob("*.onnx")) if d and Path(d).is_dir() else []
            if found:
                model = str(found[0])
                break
    player = shutil.which("pw-play") or shutil.which("aplay") or ""
    missing = []
    if not Path(binary).is_file():
        missing.append("Piper")
    if not model or not Path(model).is_file():
        missing.append("una voz (*.onnx en /var/lib/nodiss/voz)")
    if not player:
        missing.append("pw-play o aplay para reproducir")
    return {"bin": binary, "model": model, "player": player, "missing": missing}


def speakable(text: str) -> str:
    """Lo que tiene sentido oír de una respuesta: sin código, direcciones ni marcas."""
    t = re.sub(r"```.*?```", " (código) ", text, flags=re.S)
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"https?://\S+", " (enlace) ", t)
    t = re.sub(r"(?m)^\s*(#+|[-*•]|\d+[.)])\s+", "", t)
    t = re.sub(r"\*+|(?<!\w)_+|_+(?!\w)", "", t)
    t = re.sub(r"[#|>]+", " ", t)
    t = " ".join(t.split())
    if not re.sub(r"\((código|enlace)\)", "", t).strip():
        return ""                                  # solo había código o enlaces: nada que leer
    if len(t) > MAX_SPOKEN:
        cut = t.rfind(". ", 0, MAX_SPOKEN)
        t = t[:cut + 1] if cut > MAX_SPOKEN // 2 else t[:MAX_SPOKEN]
    return t


class Speaker:
    """Lee un texto en voz alta; stop() lo calla."""

    def __init__(self, cfg: dict | None = None):
        self.cfg = {**DEFAULTS, **(cfg or {})}
        self.proc: subprocess.Popen | None = None
        self.wav = ""

    def say(self, text: str, wait: bool = False) -> None:
        self.stop()
        text = speakable(text)
        if not text:
            return
        have = find_tts(self.cfg)
        if have["missing"]:
            raise VoiceError("Para leer en voz alta falta " + " y ".join(have["missing"]) + ".")
        fd, self.wav = tempfile.mkstemp(prefix="nodiss-habla-", suffix=".wav")
        os.close(fd)
        try:
            r = subprocess.run([have["bin"], "-m", have["model"], "-f", self.wav],
                               input=text, capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            self.stop()
            raise VoiceError("Piper tardó demasiado.") from None
        if r.returncode != 0 or Path(self.wav).stat().st_size < 100:
            self.stop()
            raise VoiceError("Piper falló: " + (r.stderr.strip().splitlines() or ["sin detalle"])[-1][:200])
        cmd = [have["player"], self.wav] if have["player"].endswith("pw-play") else [have["player"], "-q", self.wav]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if wait:
            self.proc.wait()
            self.stop()

    @property
    def speaking(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def stop(self) -> None:
        if self.proc is not None and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self.proc = None
        if self.wav:
            Path(self.wav).unlink(missing_ok=True)
            self.wav = ""
