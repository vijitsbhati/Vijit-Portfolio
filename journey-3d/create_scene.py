"""Run Blender with --background --python journey-3d/create_scene.py, then npm run build:journey-3d."""
from pathlib import Path
import math
import bpy

output = Path(__file__).resolve().parent
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.8
    return mat


cream = material("Warm plaster", (0.89, 0.76, 0.57))
red = material("Brick red", (0.56, 0.20, 0.16))
brick_light = material("Brick highlight", (0.7, 0.29, 0.22))
glass = material("Blue glass", (0.22, 0.43, 0.48))
dark = material("Dark frames", (0.13, 0.21, 0.24))
green = material("Grass", (0.46, 0.67, 0.43))
leaf = material("Tree canopy", (0.20, 0.46, 0.32))
trunk = material("Tree trunk", (0.42, 0.27, 0.19))
path_mat = material("Sandstone", (0.81, 0.67, 0.49))
bird_red = material("Bird red", (0.84, 0.12, 0.15))
wing_red = material("Bird wings", (0.66, 0.08, 0.11))
yellow = material("Beak and feet", (1.0, 0.59, 0.10))
white = material("Eyes", (1.0, 0.98, 0.9))
black = material("Pupils", (0.04, 0.05, 0.07))
pink = material("Flowers", (0.96, 0.45, 0.50))
book_mat = material("Notebook cover", (0.27, 0.49, 0.58))
water = material("Reflecting pool", (0.20, 0.55, 0.67))
water_light = material("Water glints", (0.68, 0.86, 0.84))
stone = material("Pool edge", (0.88, 0.77, 0.62))
leaf_light = material("Light foliage", (0.37, 0.61, 0.37))
bench_wood = material("Bench wood", (0.57, 0.32, 0.22))
beak_dark = material("Beak lower", (0.85, 0.36, 0.06))
blush = material("Blush", (0.98, 0.43, 0.38))


def cube(name, location, scale, mat, parent=None, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    obj.parent = parent
    return obj


def sphere(name, location, scale, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    obj.parent = parent
    return obj


def group(name, location):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    return obj


cube("Island", (0, 0, -0.3), (14, 11, 0.6), green, bevel=0.12)
cube("Campus path", (0, -2.0, 0.015), (5.0, 6.4, 0.06), path_mat, bevel=0.05)
for y in [-4.3, -3.4, -2.5, -1.6, -0.7]:
    cube("Paving joint", (0, y, 0.048), (4.96, 0.028, 0.012), stone)
for x in [-1.25, 1.25]:
    cube("Paving joint", (x, -2, 0.048), (0.028, 6.2, 0.012), stone)
cube("Main block", (0, 2.8, 1.65), (6.0, 2.0, 3.3), red, bevel=0.04)
cube("Left wing", (-4.2, 2.8, 1.05), (3.4, 1.8, 2.1), cream, bevel=0.04)
cube("Right wing", (4.2, 2.8, 1.05), (3.4, 1.8, 2.1), cream, bevel=0.04)
cube("Front canopy", (0, 1.62, 1.4), (11.8, 0.48, 0.28), brick_light, bevel=0.04)
cube("Central entrance", (0, 1.76, 0.72), (1.7, 0.12, 1.45), glass)
cube("Tall tower", (1.95, 2.8, 2.45), (1.15, 2.1, 4.9), cream, bevel=0.04)
cube("Tower window", (1.95, 1.72, 2.75), (0.68, 0.08, 3.45), glass)
cube("Central window", (-0.65, 1.76, 2.2), (1.6, 0.1, 1.65), glass)
for x in [-5.3, -4.4, -3.5, 3.5, 4.4, 5.3]:
    cube("Wing window", (x, 1.86, 1.1), (0.55, 0.08, 0.9), glass)
for x in [-1.4, -0.65, 0.1]:
    cube("Window mullion", (x, 1.68, 2.2), (0.045, 0.06, 1.65), cream)
cube("Window crossbar", (-0.65, 1.67, 2.2), (1.6, 0.06, 0.045), cream)
for z in [1.85, 2.5, 2.85]:
    cube("Window crossbar", (-0.65, 1.67, z), (1.6, 0.06, 0.035), cream)
for z in [1.45, 1.85, 2.25, 2.65, 3.05, 3.45, 3.85]:
    cube("Tower window division", (1.95, 1.67, z), (0.68, 0.055, 0.035), cream)
for x in [-5.3, -4.4, -3.5, 3.5, 4.4, 5.3]:
    cube("Wing window mullion", (x, 1.79, 1.1), (0.035, 0.04, 0.9), cream)
    cube("Wing window crossbar", (x, 1.78, 1.1), (0.55, 0.04, 0.035), cream)
for z in [1.64 + i * 0.17 for i in range(10)]:
    for x, width in [(-2.2, 1.55), (0.6, 0.7)]:
        cube("Brick course", (x, 1.787, z), (width, 0.024, 0.016), brick_light)
for x in [-5.5, -3.7, 3.7, 5.5]:
    cube("Canopy column", (x, 1.63, 0.58), (0.18, 0.25, 1.16), cream, bevel=0.02)
cube("Canopy fascia", (0, 1.365, 1.44), (11.4, 0.06, 0.22), red, bevel=0.01)
bpy.ops.object.text_add(location=(-2.55, 1.325, 1.38), rotation=(math.pi / 2, 0, 0))
sign = bpy.context.object
sign.name = "University sign"
sign.data.body = "THAPAR UNIVERSITY"
sign.data.size = 0.21
sign.data.extrude = 0.002
sign.data.materials.append(white)
bpy.ops.object.convert(target="MESH")
for x in [-3.1, 3.1]:
    cube("Entrance screen frame", (x, 1.78, 0.68), (1.45, 0.08, 0.84), cream)
    for offset in [-0.48, -0.16, 0.16, 0.48]:
        for angle in [-1, 1]:
            lattice = cube("Entrance lattice", (x + offset, 1.72, 0.68), (0.035, 0.035, 1.02), red)
            lattice.rotation_euler[1] = angle * math.radians(35)
cube("Front step", (0, 1.18, 0.08), (2.7, 0.75, 0.16), stone, bevel=0.025)
cube("Pool surround", (0, -5.0, 0.035), (10.4, 0.7, 0.12), stone, bevel=0.05)
cube("Pool water", (0, -5.0, 0.1), (10.0, 0.48, 0.04), water, bevel=0.03)
for x in [-3.7, -1.1, 1.6, 3.8]:
    cube("Water glint", (x, -5.0, 0.125), (0.8, 0.025, 0.01), water_light)

for x, y in [(-5.5, 0.4), (5.4, 0.6), (-5.8, -3.4), (5.7, -3.2)]:
    cube("Tree trunk", (x, y, 0.5), (0.28, 0.28, 1.0), trunk, bevel=0.05)
    sphere("Tree crown", (x, y, 1.35), (0.85, 0.65, 0.62), leaf)
    sphere("Tree crown", (x - 0.45, y, 1.2), (0.55, 0.55, 0.48), leaf)
    sphere("Tree crown", (x + 0.45, y, 1.2), (0.55, 0.55, 0.48), leaf)
    sphere("Tree highlight", (x - 0.18, y - 0.15, 1.58), (0.45, 0.37, 0.33), leaf_light)

for x, y in [(-4.3, -0.7), (4.25, -0.6)]:
    cube("Bench seat", (x, y, 0.5), (1.2, 0.4, 0.09), bench_wood, bevel=0.025)
    cube("Bench back", (x, y + 0.17, 0.78), (1.2, 0.08, 0.48), bench_wood, bevel=0.025)
    for offset in [-0.43, 0.43]:
        cube("Bench leg", (x + offset, y, 0.25), (0.09, 0.25, 0.5), dark)
for x in [-5.2, -4.7, -4.2, 4.2, 4.7, 5.2]:
    sphere("Hedge", (x, 1.05, 0.25), (0.35, 0.35, 0.3), leaf_light)

book = group("CampusNotes", (-2.0, -1.7, 0.45))
cube("Notebook pedestal", (0, 0, -0.23), (0.48, 0.38, 0.44), cream, book, 0.03)
cube("Book cover", (0, 0, 0), (0.85, 0.6, 0.12), book_mat, book, 0.03)
cube("Book pages", (0, 0, 0.08), (0.74, 0.54, 0.05), white, book, 0.01)
for offset in [-0.22, -0.11, 0, 0.11, 0.22]:
    cube("Notebook line", (0, offset, 0.11), (0.54, 0.012, 0.008), book_mat, book)
flowers = group("GardenFlowers", (2.8, -1.2, 0))
for x, y in [(-0.4, 0), (0, 0.25), (0.4, -0.1)]:
    cube("Flower stem", (x, y, 0.27), (0.055, 0.055, 0.54), leaf, flowers)
    for angle in range(5):
        a = angle * math.tau / 5
        sphere("Petal", (x + math.cos(a) * 0.13, y + math.sin(a) * 0.13, 0.56), (0.12, 0.12, 0.07), pink, flowers)
    sphere("Flower centre", (x, y, 0.6), (0.1, 0.1, 0.09), yellow, flowers)

bird = group("LiverBird", (-3.4, -4.0, 0))
sphere("Body", (0, 0, 0.62), (0.55, 0.39, 0.65), bird_red, bird)
sphere("Head", (0, -0.1, 1.18), (0.47, 0.4, 0.45), bird_red, bird)
sphere("Chest", (0, -0.34, 0.62), (0.37, 0.1, 0.40), brick_light, bird)
for x in [-0.22, 0, 0.22]:
    tail = sphere("Tail feather", (x, 0.4, 0.43), (0.12, 0.26, 0.12), wing_red, bird)
    tail.rotation_euler[2] = x * 1.5
for side in [-1, 1]:
    wing = group("WingLeft" if side < 0 else "WingRight", (side * 0.43, 0, 0.9))
    wing.parent = bird
    sphere("Wing", (side * 0.15, 0, 0), (0.27, 0.22, 0.38), wing_red, wing)
    for offset in range(3):
        feather = sphere("Wing feather", (side * (0.25 + 0.10 * offset), -0.02, -0.15 + offset * 0.07), (0.18, 0.13, 0.10), bird_red, wing)
        feather.rotation_euler[1] = side * 0.25
    sphere("Eye white", (side * 0.2, -0.45, 1.24), (0.19, 0.1, 0.22), white, bird)
    sphere("Pupil", (side * 0.2, -0.54, 1.24), (0.09, 0.06, 0.13), black, bird)
    sphere("Eye shine", (side * 0.17, -0.59, 1.3), (0.035, 0.025, 0.04), white, bird)
    sphere("Cheek", (side * 0.35, -0.42, 0.99), (0.10, 0.035, 0.055), blush, bird)
    sphere("Foot", (side * 0.23, -0.12, 0.09), (0.19, 0.28, 0.10), yellow, bird)
    for toe in [-1, 0, 1]:
        sphere("Toe", (side * 0.23 + toe * 0.09, -0.32, 0.07), (0.065, 0.14, 0.065), yellow, bird)
sphere("Beak", (0, -0.54, 1.0), (0.25, 0.21, 0.15), yellow, bird)
sphere("Lower beak", (0, -0.52, 0.94), (0.18, 0.17, 0.06), beak_dark, bird)
for x, height in [(-0.16, 1.58), (0, 1.68), (0.16, 1.58)]:
    feather = sphere("Crest", (x, 0, height), (0.1, 0.11, 0.23), wing_red, bird)
    feather.rotation_euler[1] = -x

bpy.ops.wm.save_as_mainfile(filepath=str(output / "thapar-detailed.blend"))
bpy.ops.export_scene.gltf(filepath=str(output / "thapar-detailed.glb"), export_format="GLB")
print("Created Thapar prototype and GLB")
