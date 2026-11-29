"""Opción de desarrollo para reconstrucción y color local con Hunyuan."""
import json
import os
from pathlib import Path
import subprocess
import time

from . import threed


def run_checked(command, name, log, env, timeout):
    try:
        process = subprocess.run(command, env=env, capture_output=True, text=True,
                                 errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired as error:
        raise ValueError(f"{name} superó {timeout} segundos.") from error
    log.write_text(process.stdout + "\n" + process.stderr)
    if process.returncode:
        last = (process.stderr.strip().splitlines() or process.stdout.strip().splitlines() or ["falló"])[-1]
        raise ValueError(f"{name}: {last[:500]}. Registro: {log}")


def generate(reference, resolution, shape_engine, image_engine, runtime, env):
    started = time.monotonic()
    python = str(runtime / "venv/bin/python")
    preview_worker = Path(__file__).with_name("threed_worker.py")
    folder = reference.parent / (reference.stem + "-hunyuan")
    folder.mkdir()
    crop = folder / "recorte.png"
    raw = folder / "forma.glb"
    final = folder / "modelo.glb"
    run_checked([python, "-I", str(Path(__file__).with_name("threed_shape_crop.py")), str(reference), str(crop),
                 str(preview_worker), str(runtime / "source")],
                "Recorte", folder / "recorte.log", env, 90)
    with threed.ResourceMeter() as shape_meter:
        run_checked([python, "-I", str(Path(__file__).with_name("threed_shape_worker.py")), str(crop), str(raw),
                     str(image_engine / "lib"), str(shape_engine)], "Reconstrucción", folder / "forma.log", env, 360)
    threads = min(8, max(1, len(os.sched_getaffinity(0)) - 2))
    with threed.ResourceMeter() as bake_meter:
        run_checked(["blender", "-b", "--factory-startup", "--disable-autoexec", "-t", str(threads),
                     "--python-exit-code", "1", "--python", str(Path(__file__).with_name("threed_shape_bake.py")), "--",
                     str(raw), str(crop), str(final), str(resolution)],
                    "Texturizado", folder / "textura.log", env, 240)
    baked = json.loads(next(line for line in (folder / "textura.log").read_text().splitlines()
                            if line.startswith('{"vertices":')))
    with threed.ResourceMeter() as preview_meter:
        preview = threed.preview(final, folder, crop)
    report = folder / "modelo.metrics.json"
    report.write_text(json.dumps({
        "total_elapsed_s": round(time.monotonic() - started, 3), **baked,
        "shape": json.loads(raw.with_suffix(".metrics.json").read_text()),
        "shape_resources": shape_meter.result, "bake_resources": bake_meter.result,
        "preview_resources": preview_meter.result,
    }, indent=2))
    return {"glb_path": str(final), "input_path": str(crop), "preview_path": preview,
            "metrics_path": str(report), "shape_path": str(raw), **baked}
