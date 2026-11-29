"""Generación local de GLB mediante un proceso SF3D independiente."""
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from urllib.parse import urlsplit
import uuid

from . import config, policy
from .threed_metrics import ResourceMeter
from .llm import LLMClient, LLMError

DEFAULT_OUTPUT = "~/Desktop/Skills/Generador 3D/salidas"
RESOLUTIONS = [512, 1024, 2048]


@contextmanager
def reserve_gpu(runtime, status):
    """Serializa las generaciones y devuelve al router los modelos que retiró."""
    with (runtime / ".generation.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        client = LLMClient.from_config(config.load())
        api_url = client.base_url
        address = urlsplit(api_url)
        if address.hostname not in {"127.0.0.1", "::1", "localhost"}:
            yield
            return
        try:
            models = client._request("/models", timeout=3).get("data", [])
        except LLMError:
            models = []
        loaded = [
            model["id"] for model in models
            if model.get("status", {}).get("value") in {"loaded", "loading"}
        ]
        router_url = api_url.removesuffix("/v1")
        restore = []
        try:
            for model in loaded:
                restore.append(model)
                client.base_url = router_url
                if not client._request("/models/unload", {"model": model}, timeout=30).get("success"):
                    raise ValueError(f"No se pudo liberar la VRAM de {model}.")
            if restore:
                client.base_url = api_url
                deadline = time.monotonic() + 30
                while True:
                    current = client._request("/models", timeout=3).get("data", [])
                    unloaded = {item["id"] for item in current
                                if item.get("status", {}).get("value") == "unloaded"}
                    if unloaded.issuperset(restore):
                        break
                    if time.monotonic() >= deadline:
                        raise ValueError("El servidor local no liberó la VRAM a tiempo.")
                    time.sleep(0.25)
            yield
        except LLMError as error:
            raise ValueError(f"No se pudo preparar la GPU: {error}") from error
        finally:
            client.base_url = router_url
            failed = []
            for model in restore:
                try:
                    if not client._request("/models/load", {"model": model}, timeout=60).get("success"):
                        failed.append(model)
                except LLMError:
                    failed.append(model)
            if failed:
                status["warning"] = "No se pudo recargar: " + ", ".join(failed)


def paths(args, ctx):
    def resolve(value):
        return (Path(ctx.cwd) / Path(value).expanduser()).resolve()
    return resolve(args["image_path"]), resolve(args.get("output_dir") or DEFAULT_OUTPUT)


def risk(args, ctx):
    image, output = paths(args, ctx)
    if not output.is_relative_to(Path.home().resolve()):
        return policy.Risk.BLOCKED, "la salida 3D debe estar en tu carpeta personal"
    return max(policy.read_path_risk(str(image)), policy.write_path_risk(str(output / "modelo.glb")))


def preview(model, directory, input_image=None):
    from PIL import Image, ImageDraw, ImageFont

    script = Path(__file__).with_name("threed_preview.py")
    threads = min(8, max(1, len(os.sched_getaffinity(0)) - 2))
    subprocess.run(["blender", "-b", "--factory-startup", "--disable-autoexec", "-t", str(threads),
                    "--python-exit-code", "1", "--python", str(script), "--", str(model),
                    str(directory)], check=True, stdout=subprocess.DEVNULL, timeout=120)
    width_px = 1680 if input_image else 1260
    sheet = Image.new("RGB", (width_px, 485), "#25272b")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("DejaVuSans.ttf", 20)
    tiles = [(label, directory / (label.lower() + ".png")) for label in ("Frontal", "Lateral", "Trasera")]
    if input_image:
        tiles.insert(0, ("Entrada SF3D", input_image))
    for index, (label, path) in enumerate(tiles):
        with Image.open(path) as image:
            tile = image.convert("RGBA")
            tile.thumbnail((420, 420), Image.Resampling.LANCZOS)
            sheet.paste(tile, (420 * index + (420 - tile.width) // 2, (420 - tile.height) // 2), tile)
        draw.text((420 * index + 210, 428), label, font=font, fill="white", anchor="mt")
    width, depth, height = json.loads((directory / "dimensions.json").read_text())
    draw.text((width_px // 2, 459), f"Ancho {width:.3f}   ·   Alto {height:.3f}   ·   Profundidad {depth:.3f}   (unidades del modelo)",
              font=font, fill="white", anchor="mt")
    sheet.save(directory / "preview.png")
    target = model.with_suffix(".png")
    os.link(directory / "preview.png", target)
    return str(target)


def generate(args, ctx):
    image, output = paths(args, ctx)
    if risk(args, ctx)[0] > policy.Risk.MODIFY:
        raise ValueError("Elige una imagen y una carpeta personal sin datos sensibles.")
    if not image.is_file() or image.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise ValueError("Se necesita un archivo PNG, JPEG o WebP existente.")
    resolution = args.get("texture_resolution", 1024)
    if resolution not in RESOLUTIONS:
        raise ValueError("Selecciona una textura de 512, 1024 o 2048 píxeles.")
    runtime = Path.home() / ".local/share/nodiss/sf3d"
    python = runtime / "venv/bin/python"
    if not python.is_file() or not (runtime / "source/run.py").is_file():
        raise ValueError("SF3D pendiente de preparación. Ejecuta preparar-motor.sh del paquete preparado-3d.")
    output.mkdir(parents=True, exist_ok=True)
    status = {}
    started = time.monotonic()
    with tempfile.TemporaryDirectory(dir=output, prefix=".sf3d-") as work:
        source = Path(work) / ("source" + image.suffix.lower())
        shutil.copyfile(image, source)
        with source.open("rb") as stream:
            source_hash = hashlib.file_digest(stream, "sha256").hexdigest()
        env = dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                   HF_HUB_DISABLE_TELEMETRY="1", PYTHONNOUSERSITE="1")
        with reserve_gpu(runtime, status), ResourceMeter() as inference:
            try:
                p = subprocess.run([str(python), "-I", str(Path(__file__).with_name("threed_worker.py")),
                                    str(source), work, str(resolution)], cwd=runtime / "source",
                                   env=env, capture_output=True, text=True, errors="replace", timeout=300)
            except subprocess.TimeoutExpired as exc:
                raise ValueError("SF3D superó los 300 segundos. Comprueba la memoria GPU disponible.") from exc
            if p.returncode:
                raise ValueError("SF3D: " + (p.stderr.strip().splitlines() or ["falló la generación"])[-1][:1000])
        stats = json.loads((Path(work) / "resultado.json").read_text())
        target = output / f"{image.stem[:40]}-{uuid.uuid4().hex}.glb"
        os.link(Path(work) / "0/mesh.glb", target)
        crop = target.with_suffix(".input.png")
        try:
            os.link(Path(work) / "0/input.png", crop)
            stats["input_path"] = str(crop)
        except OSError as error:
            stats["input_warning"] = f"GLB guardado. Falló la copia del recorte: {error}"
            crop = None
        try:
            with ResourceMeter() as render:
                stats["preview_path"] = preview(target, Path(work), crop)
        except (OSError, ImportError, subprocess.SubprocessError) as error:
            stats["preview_warning"] = f"GLB guardado. Falló la vista previa: {error}"
        metrics = {"source": str(image), "source_sha256": source_hash, "glb_path": str(target),
                   "texture_resolution": resolution, "total_elapsed_s": round(time.monotonic() - started, 3),
                   "sf3d": inference.result, "preview": render.result, **stats, **status}
        report = target.with_suffix(".metrics.json")
        report_tmp = Path(work) / "metrics.json"
        try:
            report_tmp.write_text(json.dumps(metrics, ensure_ascii=False, indent=2))
            os.link(report_tmp, report)
            stats["metrics_path"] = str(report)
        except OSError as error:
            stats["metrics_warning"] = f"GLB guardado. Falló el informe: {error}"
    return {"glb_path": str(target), **stats, **status}


if __name__ == "__main__":
    import argparse
    from types import SimpleNamespace
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image_path")
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT)
    parser.add_argument("--texture-resolution", type=int, choices=RESOLUTIONS, default=1024)
    try:
        result = generate(vars(parser.parse_args()), SimpleNamespace(cwd=os.getcwd()))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
