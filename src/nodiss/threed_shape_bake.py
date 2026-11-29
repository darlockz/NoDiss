"""Hornea una proyección frontal con color de relleno en las zonas ocultas."""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter1d

source, crop, output, resolution = sys.argv[sys.argv.index("--") + 1:]
resolution = int(resolution)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=source)
obj = next(item for item in bpy.context.scene.objects if item.type == "MESH")
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
obj.data.transform(Matrix.Rotation(np.pi, 4, "Z"))
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.delete_loose()
bpy.ops.object.mode_set(mode="OBJECT")

mesh = obj.data
clean = mesh.validate()
decimate = obj.modifiers.new("Simplificación para UV", "DECIMATE")
decimate.ratio = min(1, 55000 / len(mesh.polygons))
bpy.ops.object.modifier_apply(modifier=decimate.name)
mesh = obj.data
for polygon in mesh.polygons:
    polygon.use_smooth = True
uv = mesh.uv_layers.new(name="Texture")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(80), island_margin=0.006)
bpy.ops.object.mode_set(mode="OBJECT")

image = bpy.data.images.load(crop)
width, height = image.size
pixels = np.empty(width * height * 4, dtype=np.float32)
image.pixels.foreach_get(pixels)
pixels = pixels.reshape(height, width, 4)
foreground = pixels[:, :, 3] > 0.6
ys, xs = np.where(foreground)
if not len(xs):
    raise ValueError("El recorte no contiene primer plano.")
nearest = distance_transform_edt(~foreground, return_distances=False, return_indices=True)

coords = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
normals = np.empty_like(coords)
mesh.vertices.foreach_get("co", coords)
mesh.vertices.foreach_get("normal", normals)
coords = coords.reshape(-1, 3)
normals = normals.reshape(-1, 3)
lo = coords.min(axis=0)
hi = coords.max(axis=0)
normalized = (coords - lo) / np.maximum(hi - lo, 1e-5)
x = np.round(xs.min() + normalized[:, 0] * (xs.max() - xs.min())).astype(int)
y = np.round(ys.min() + normalized[:, 2] * (ys.max() - ys.min())).astype(int)
sample = pixels[nearest[0, y, x], nearest[1, y, x], :3]

# El dorso se rellena con la paleta de la referencia, sin copiar ojos ni coraza.
rgba = pixels[:, :, :3]
saturation = rgba.max(axis=2) - rgba.min(axis=2)
luma = rgba @ np.array([0.2126, 0.7152, 0.0722])
colorful = foreground & (saturation > 0.15) & (luma > 0.08)
palette = np.median(rgba[colorful] if colorful.any() else rgba[foreground], axis=0)
rows = np.tile(palette, (height, 1)).astype(np.float32)
for row in range(ys.min(), ys.max() + 1):
    colors = rgba[row, colorful[row]]
    if len(colors) > 4:
        rows[row] = np.median(colors, axis=0)
rows = gaussian_filter1d(rows, sigma=height * 0.015, axis=0)
rear = rows[y]
dark = np.clip((0.20 - normalized[:, 2]) / 0.14, 0, 1)[:, None]
rear = rear * (1 - dark) + np.minimum(rear, 0.09) * dark
weight = np.clip((normals[:, 1] + 0.14) / 0.76, 0, 1)
weight = (weight * weight * (3 - 2 * weight))[:, None]
srgb = sample * weight + rear * (1 - weight)
linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
colors = np.c_[linear, np.ones(len(coords))]
attribute = mesh.color_attributes.new(name="Proyeccion", type="FLOAT_COLOR", domain="POINT")
attribute.data.foreach_set("color", colors.astype(np.float32).ravel())

material = bpy.data.materials.new("Color de referencia")
material.use_nodes = True
mesh.materials.clear()
mesh.materials.append(material)
nodes = material.node_tree.nodes
links = material.node_tree.links
shader_out = nodes.get("Material Output")
emission = nodes.new("ShaderNodeEmission")
color = nodes.new("ShaderNodeVertexColor")
color.layer_name = attribute.name
links.new(color.outputs["Color"], emission.inputs["Color"])
links.new(emission.outputs[0], shader_out.inputs["Surface"])
texture = bpy.data.images.new("Albedo", width=resolution, height=resolution, alpha=True)
texture_node = nodes.new("ShaderNodeTexImage")
texture_node.image = texture
nodes.active = texture_node

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 1
scene.render.bake.margin = 8
bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.object.bake(type="EMIT")
baked = np.empty(resolution * resolution * 4, dtype=np.float32)
texture.pixels.foreach_get(baked)
baked = baked.reshape(resolution, resolution, 4)
filled = baked[:, :, 3] > 0.5
if not filled.any():
    raise ValueError("Blender no cubrió ningún píxel de la textura.")
nearest = distance_transform_edt(~filled, return_distances=False, return_indices=True)
baked[~filled, :3] = baked[nearest[0, ~filled], nearest[1, ~filled], :3]
baked[:, :, 3] = 1.0
texture.pixels.foreach_set(baked.ravel())
texture.update()
texture.filepath_raw = str(Path(output).with_suffix(".albedo.png"))
texture.file_format = "PNG"
texture.save()
texture.pack()
shader = nodes.get("Principled BSDF")
shader.inputs["Roughness"].default_value = 0.62
links.new(texture_node.outputs["Color"], shader.inputs["Base Color"])
links.new(shader.outputs[0], shader_out.inputs["Surface"])
nodes.remove(emission)
nodes.remove(color)
mesh.color_attributes.remove(attribute)
bpy.ops.export_scene.gltf(filepath=output, export_format="GLB", export_texcoords=True)
print(json.dumps({"vertices": len(mesh.vertices), "faces": len(mesh.polygons),
                  "texture_sizes_px": [[resolution, resolution]], "blender_mesh_validated": clean}))
