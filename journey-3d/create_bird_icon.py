"""Render the jersey bird to journey-3d/bird-jersey.png for the small icon beside the map intro.

Run: Blender --background --factory-startup --python journey-3d/create_bird_icon.py
"""
from pathlib import Path
import math
import bpy
from mathutils import Vector

output = Path(__file__).resolve().parent

bpy.ops.wm.open_mainfile(filepath=str(output / "thapar-detailed.blend"))
bird = bpy.data.objects["LiverBird"]
keep = {bird, *bird.children_recursive}
for obj in list(bpy.data.objects):
    if obj not in keep:
        bpy.data.objects.remove(obj, do_unlink=True)
bird.location = (0, 0, 0)
bird.rotation_euler = (0, 0, math.radians(-28))

scene = bpy.context.scene
scene.render.resolution_x = 240
scene.render.resolution_y = 240
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = str(output / "bird-jersey.png")
scene.view_settings.view_transform = "Standard"

camera_data = bpy.data.cameras.new("Camera")
camera_data.type = "ORTHO"
camera_data.ortho_scale = 2.35
camera = bpy.data.objects.new("Camera", camera_data)
bpy.context.collection.objects.link(camera)
camera.location = (0.9, -6.0, 2.0)
camera.rotation_euler = (Vector((0, 0, 0.88)) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = camera

world = bpy.data.worlds.new("World")
world.use_nodes = True
background = world.node_tree.nodes["Background"]
background.inputs["Color"].default_value = (0.8, 0.82, 0.9, 1)
background.inputs["Strength"].default_value = 0.45
scene.world = world

for name, location, energy in [("Key", (-3, -5, 6), 2.3), ("Fill", (4, -3, 2), 0.8)]:
    light_data = bpy.data.lights.new(name, "SUN")
    light_data.energy = energy
    light = bpy.data.objects.new(name, light_data)
    bpy.context.collection.objects.link(light)
    light.rotation_euler = (Vector((0, 0, 0)) - Vector(location)).to_track_quat("-Z", "Y").to_euler()

for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"):
    try:
        scene.render.engine = engine
        if engine == "BLENDER_WORKBENCH":
            scene.display.shading.light = "STUDIO"
            scene.display.shading.color_type = "MATERIAL"
        bpy.ops.render.render(write_still=True)
        print(f"Rendered bird icon with {engine}")
        break
    except Exception as error:  # an engine may be unavailable in background mode
        print(f"{engine} failed: {error}")
