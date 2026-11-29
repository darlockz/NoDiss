"""Compone una imagen local desde texto y la reconstruye con SF3D."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
from types import SimpleNamespace
import uuid

from . import policy, threed, threed_shape


def risk(args, ctx):
    _, output = threed.paths({**args, "image_path": "."}, ctx)
    return threed.risk({**args, "image_path": str(output / "referencia-generada.png")}, ctx)


def tool_risk(args, ctx):
    if "image_path" in args:
        return threed.risk(args, ctx)
    return risk(args, ctx)


def describe(args):
    if "image_path" in args:
        return f"Generar GLB de {args['image_path']}"
    return "Generar imagen de referencia y GLB desde texto"


def run(args, ctx):
    has_image = "image_path" in args
    if has_image == ("prompt" in args):
        raise ValueError("Indica una imagen con image_path o una descripción con prompt.")
    return threed.generate(args, ctx) if has_image else generate(args, ctx)


def create_reference(python, image_engine, reference, prompt, env):
    with tempfile.TemporaryDirectory(dir=reference.parent, prefix=".texto-3d-") as folder:
        temporary = Path(folder) / "referencia.png"
        command = [str(python), "-I", str(Path(__file__).with_name("threed_text_worker.py")),
                   str(image_engine.resolve()), str(temporary)]
        try:
            process = subprocess.run(command, input=prompt, text=True, errors="replace",
                                     capture_output=True, env=env, timeout=180)
        except subprocess.TimeoutExpired as error:
            raise ValueError("La generación de la imagen superó los 180 segundos.") from error
        if process.returncode:
            message = (process.stderr.strip().splitlines() or ["falló el motor de imágenes"])[-1]
            raise ValueError(f"Imagen de referencia: {message[:500]}")
        stats = json.loads(process.stdout)
        os.link(temporary, reference)
    return stats


def generate(args, ctx):
    prompt = args["prompt"].strip()
    if not prompt or len(prompt) > 500 or "\x00" in prompt:
        raise ValueError("Escribe una descripción del objeto de entre 1 y 500 caracteres.")
    resolution = args.get("texture_resolution", 1024)
    if resolution not in threed.RESOLUTIONS:
        raise ValueError("Selecciona una textura de 512, 1024 o 2048 píxeles.")
    if risk(args, ctx)[0] > policy.Risk.MODIFY:
        raise ValueError("Elige una carpeta personal sin datos sensibles.")
    _, output = threed.paths({**args, "image_path": "."}, ctx)
    runtime = Path.home() / ".local/share/nodiss/sf3d"
    python = runtime / "venv/bin/python"
    assets = Path(__file__).with_name("threed_assets.json")
    engines = json.loads(assets.read_text()) if assets.is_file() else {}
    image_engine = Path(os.environ.get("NODISS_IMAGE_ENGINE", engines.get("image")
                                        or Path.home() / ".local/share/nodiss/text-to-image"))
    image_model = image_engine / "modelo"
    required = ("model_index.json", "unet/diffusion_pytorch_model.fp16.safetensors",
                "vae/diffusion_pytorch_model.fp16.safetensors", "text_encoder/model.fp16.safetensors")
    if not python.is_file() or not all((image_model / name).is_file() for name in required):
        raise ValueError("El motor local de imágenes está pendiente de preparación.")
    output.mkdir(parents=True, exist_ok=True)
    reference = output / f"texto-{uuid.uuid4().hex}.png"
    env = dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
               HF_HUB_DISABLE_TELEMETRY="1", PYTHONNOUSERSITE="1")
    started = time.monotonic()
    status = {}
    lab = os.environ.get("NODISS_HUNYUAN_LAB", engines.get("shape"))
    try:
        with threed.reserve_gpu(runtime, status):
            with threed.ResourceMeter() as image_meter:
                image_stats = create_reference(python, image_engine, reference, prompt, env)
            if lab:
                result = threed_shape.generate(reference, resolution, Path(lab).resolve(),
                                               image_engine.resolve(), runtime, env)
        if not lab:
            result = threed.generate({"image_path": str(reference), "output_dir": str(output),
                                      "texture_resolution": resolution}, ctx)
    except (ValueError, OSError) as error:
        if reference.exists():
            raise ValueError(f"Imagen guardada en {reference}. Falló la reconstrucción local: {error}") from error
        raise
    report = reference.with_suffix(".text3d.json")
    total = round(time.monotonic() - started, 3)
    result["reference_image_path"] = str(reference)
    metrics = {"prompt": prompt, "reference_image_path": str(reference),
               "glb_path": result["glb_path"], "total_elapsed_s": total,
               "image_model": image_stats, "image_resources": image_meter.result,
               "reconstruction_metrics_path": result.get("metrics_path")}
    try:
        with report.open("x", encoding="utf-8") as stream:
            json.dump(metrics, stream, indent=2, ensure_ascii=False)
    except OSError as error:
        result["text3d_metrics_warning"] = f"GLB guardado. Falló el informe de texto: {error}"
    else:
        result["text3d_metrics_path"] = str(report)
    if status.get("warning"):
        result["image_warning"] = status["warning"]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt")
    parser.add_argument("--output-dir", default=threed.DEFAULT_OUTPUT)
    parser.add_argument("--texture-resolution", type=int, choices=threed.RESOLUTIONS, default=1024)
    try:
        print(json.dumps(generate(vars(parser.parse_args()), SimpleNamespace(cwd=os.getcwd())),
                         indent=2, ensure_ascii=False))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
