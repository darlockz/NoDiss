"""Ejecutado por el Python del entorno SF3D."""
import json
from pathlib import Path
import resource
import socket
import sys
from time import perf_counter


def local_connections(event, args):
    if event in {"socket.connect", "socket.sendto"} and args[0].family in {socket.AF_INET, socket.AF_INET6}:
        raise RuntimeError("SF3D necesita un recurso local. Repite preparar-motor.sh.")


def inspect_mesh(path):
    import numpy as np
    import trimesh
    scene = trimesh.load(str(path), file_type="glb", force="scene", process=False)
    vertices = faces = 0
    textures = []
    for mesh in scene.geometry.values():
        if not isinstance(mesh, trimesh.Trimesh) or not len(mesh.faces) or not len(mesh.vertices):
            raise ValueError("La malla está vacía.")
        if not np.isfinite(mesh.vertices).all() or mesh.faces.min() < 0 or mesh.faces.max() >= len(mesh.vertices):
            raise ValueError("La geometría del GLB es inválida.")
        texture = getattr(getattr(mesh.visual, "material", None), "baseColorTexture", None)
        uv = getattr(mesh.visual, "uv", None)
        if texture is None or uv is None or len(uv) != len(mesh.vertices):
            raise ValueError("Falta la textura o las coordenadas UV.")
        if not np.isfinite(uv).all():
            raise ValueError("Las UV contienen valores no finitos.")
        texture.load()
        textures.append(list(texture.size))
        vertices += len(mesh.vertices)
        faces += len(mesh.faces)
    if not faces:
        raise ValueError("El GLB carece de triángulos.")
    return {"vertices": vertices, "faces": faces, "texture_sizes_px": textures}


def prepare_input(image):
    import rembg
    from sf3d.utils import remove_background, resize_foreground

    low, high = image.getchannel("A").getextrema()
    if not high:
        raise ValueError("La imagen es totalmente transparente.")
    if low == 255:
        image = remove_background(image, rembg.new_session())
    return resize_foreground(image, 0.85)


def main():
    started = perf_counter()
    from PIL import Image
    image, output, resolution = sys.argv[1:]
    with Image.open(image, formats=["PNG", "JPEG", "WEBP"]) as ref:
        if ref.width * ref.height > 32_000_000:
            raise ValueError("Reduce la imagen a 32 megapíxeles o menos.")
        ref.verify()
    sys.addaudithook(local_connections)
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA no está disponible en el entorno SF3D.")
    repo = Path.cwd()
    sys.path.insert(0, str(repo))
    from sf3d.system import SF3D
    initialized = perf_counter()
    with Image.open(image) as ref:
        prepared = prepare_input(ref.convert("RGBA"))
    directory = Path(output) / "0"
    directory.mkdir()
    prepared.save(directory / "input.png")
    preprocessed = perf_counter()
    model = SF3D.from_pretrained("stabilityai/stable-fast-3d", config_name="config.yaml",
                                 weight_name="model.safetensors").to("cuda").eval()
    torch.cuda.synchronize()
    loaded = perf_counter()
    with torch.no_grad(), torch.autocast(device_type="cuda", dtype=torch.bfloat16):
        mesh, _ = model.run_image([prepared], bake_resolution=int(resolution))
    torch.cuda.synchronize()
    inferred = perf_counter()
    mesh.export(directory / "mesh.glb", include_normals=True)
    stats = inspect_mesh(Path(output) / "0/mesh.glb")
    stats["sf3d_timings_s"] = {
        "initialization": round(initialized - started, 3),
        "preprocessing": round(preprocessed - initialized, 3),
        "model_load": round(loaded - preprocessed, 3),
        "inference_and_baking": round(inferred - loaded, 3),
        "export_and_validation": round(perf_counter() - inferred, 3),
    }
    usage = resource.getrusage(resource.RUSAGE_SELF)
    stats.update(sf3d_peak_rss_mib=round(usage.ru_maxrss / 1024, 1),
                 sf3d_cpu_seconds=round(usage.ru_utime + usage.ru_stime, 2),
                 torch_peak_allocated_mib=round(torch.cuda.max_memory_allocated() / 1048576, 1),
                 torch_peak_reserved_mib=round(torch.cuda.max_memory_reserved() / 1048576, 1))
    (Path(output) / "resultado.json").write_text(json.dumps(stats))


if __name__ == "__main__":
    main()
