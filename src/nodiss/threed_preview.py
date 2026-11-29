"""Renderiza tres vistas ortográficas con Blender en segundo plano."""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def render(source, directory):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    scene = bpy.context.scene
    corners = [obj.matrix_world @ Vector(point) for obj in scene.objects
               if obj.type == "MESH" for point in obj.bound_box]
    low = Vector([min(p[i] for p in corners) for i in range(3)])
    high = Vector([max(p[i] for p in corners) for i in range(3)])
    center = (low + high) / 2
    size = high - low
    span = max(size)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 384
    scene.cycles.use_denoising = False
    scene.world = bpy.data.worlds.new("Estudio")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.7, 0.7, 0.7, 1)
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 420
    scene.render.resolution_percentage = 100
    bpy.ops.object.camera_add()
    camera = scene.camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = span * 1.12
    camera.data.clip_start = span * 0.01
    camera.data.clip_end = span * 10
    for name, direction in [("frontal", (0, 1, 0)), ("lateral", (1, 0, 0)), ("trasera", (0, -1, 0))]:
        camera.location = center + Vector(direction) * span * 3
        camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(directory / (name + ".png"))
        bpy.ops.render.render(write_still=True)
    (directory / "dimensions.json").write_text(json.dumps(list(size)))


if __name__ == "__main__":
    render(*map(Path, sys.argv[sys.argv.index("--") + 1:]))
