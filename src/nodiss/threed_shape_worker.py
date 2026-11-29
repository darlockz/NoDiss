"""Reconstruye una geometría con pesos locales y sin sockets de red."""
import hashlib
import json
from pathlib import Path
import resource
import socket
import sys
import time

source, output, dependencies, root = map(Path, sys.argv[1:])
model = root / "hunyuan-pesos/hunyuan3d-dit-v2-mini-turbo"
weights = model / "model.fp16.safetensors"
if not weights.is_file():
    raise SystemExit(f"Faltan los pesos locales: {weights}")


def block_network(event, args):
    if event in {"socket.connect", "socket.sendto"} and args[0].family in {socket.AF_INET, socket.AF_INET6}:
        raise RuntimeError("La reconstrucción de diagnóstico se ejecuta sin conexiones de red.")


sys.addaudithook(block_network)
sys.path[:0] = [str(root / "hunyuan"), str(root / "hunyuan-lib"), str(dependencies)]

started = time.monotonic()
import numpy as np
from PIL import Image
import torch
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline

if not torch.cuda.is_available():
    raise SystemExit("CUDA no está disponible.")
torch.manual_seed(42)
original_dtype = torch.get_default_dtype()
try:
    torch.set_default_dtype(torch.float16)
    pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_single_file(
        str(weights), str(model / "config.yaml"), device="cuda", dtype=torch.float16, use_safetensors=True
    )
finally:
    torch.set_default_dtype(original_dtype)
pipeline.vae.enable_flashvdm_decoder(enabled=True, adaptive_kv_selection=True, mc_algo="mc")
torch.cuda.synchronize()
loaded = time.monotonic()
with Image.open(source) as image:
    mesh = pipeline(
        image=image.convert("RGBA"), num_inference_steps=8, guidance_scale=5.0,
        octree_resolution=256, num_chunks=4096,
        generator=torch.Generator(device="cuda").manual_seed(42),
    )[0]
torch.cuda.synchronize()
if mesh is None or not len(mesh.faces) or not np.isfinite(mesh.vertices).all():
    raise SystemExit("El motor produjo una malla inválida.")
import trimesh

faces_before_cleanup = len(mesh.faces)
mesh.update_faces(mesh.nondegenerate_faces() & mesh.unique_faces())
mesh.remove_unreferenced_vertices()
parts = mesh.split(only_watertight=False)
if not parts:
    raise SystemExit("No quedaron componentes tras limpiar la malla.")
largest_faces = max(len(part.faces) for part in parts)
mesh = trimesh.util.concatenate([part for part in parts
                                 if len(part.faces) >= max(1, largest_faces * 0.00005)])
mesh.export(output)
stats = {
    "source": str(source), "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "glb": str(output), "seed": 42, "steps": 8, "octree_resolution": 256,
    "surface_decoder": "FlashVDM + marching cubes",
    "vertices": len(mesh.vertices), "faces": len(mesh.faces),
    "raw_faces": faces_before_cleanup, "watertight": bool(mesh.is_watertight),
    "extents": mesh.extents.tolist(),
    "load_seconds": round(loaded - started, 3), "total_seconds": round(time.monotonic() - started, 3),
    "torch_peak_allocated_mib": round(torch.cuda.max_memory_allocated() / 2**20, 1),
    "torch_peak_reserved_mib": round(torch.cuda.max_memory_reserved() / 2**20, 1),
    "peak_process_ram_mib": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
}
output.with_suffix(".metrics.json").write_text(json.dumps(stats, indent=2))
print(json.dumps(stats, indent=2))
