"""Prepara el primer plano mediante el mismo recorte que usa SF3D."""
import runpy
import sys
from pathlib import Path

source, target, module, sf3d = map(Path, sys.argv[1:])
worker = runpy.run_path(str(module))
sys.addaudithook(worker["local_connections"])
sys.path.insert(0, str(sf3d))
from PIL import Image

with Image.open(source) as image:
    worker["prepare_input"](image.convert("RGBA")).save(target)
