"""Ejecuta el modelo de imagen con los pesos locales y guarda un PNG."""
import json
import os
from pathlib import Path
import sys
from time import monotonic

import runpy

local_connections = runpy.run_path(str(Path(__file__).with_name("threed_worker.py")))["local_connections"]


def main():
    started = monotonic()
    engine, destination = map(Path, sys.argv[1:])
    prompt = sys.stdin.read()
    sys.addaudithook(local_connections)
    sys.path.insert(0, str(engine / "lib"))
    import torch
    from diffusers import StableDiffusionPipeline

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA no está disponible para generar la imagen.")
    pipeline = StableDiffusionPipeline.from_pretrained(
        engine / "modelo", torch_dtype=torch.float16, variant="fp16", use_safetensors=True,
        local_files_only=True, requires_safety_checker=False,
    ).to("cuda")
    torch.cuda.synchronize()
    loaded = monotonic()
    description = f"{prompt}, single centered object, complete silhouette, three-quarter view, plain background"
    seed = int(os.environ.get("NODISS_IMAGE_SEED", "42"))
    with torch.inference_mode():
        image = pipeline(description, num_inference_steps=4, guidance_scale=0.0,
                         width=512, height=512, generator=torch.Generator(device="cuda").manual_seed(seed)).images[0]
    image.save(destination)
    print(json.dumps({"model": "stabilityai/sd-turbo", "size_px": list(image.size), "seed": seed,
                      "load_s": round(loaded - started, 3), "generate_s": round(monotonic() - loaded, 3),
                      "gpu_peak_mib": round(torch.cuda.max_memory_allocated() / 2**20, 1)}))


if __name__ == "__main__":
    main()
