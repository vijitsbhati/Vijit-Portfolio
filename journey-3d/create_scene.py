"""Run Blender with --background --python journey-3d/create_scene.py, then npm run build:journey-3d."""
from pathlib import Path
import math
import random
import sys
import bpy
from mathutils import Matrix, Vector

output = Path(__file__).resolve().parent
sys.path.insert(0, str(output))
from scene_tools import merge_static
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def material(name, color, emit=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.8
    if emit:
        shader.inputs["Emission Color"].default_value = (*color, 1)
        shader.inputs["Emission Strength"].default_value = emit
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
jersey_red = material("Jersey red", (0.62, 0.025, 0.06))
jersey_white = material("Jersey white", (0.98, 0.93, 0.90))
crest_gold = material("Crest gold", (0.95, 0.68, 0.14))
lamp_glow = material("Lamp glow", (1.0, 0.82, 0.45), emit=2.5)
saffron = material("Flag saffron", (1.0, 0.45, 0.06))
flag_green = material("Flag green", (0.05, 0.40, 0.12))
pole_metal = material("Pole metal", (0.72, 0.74, 0.76))
paper = material("Paper", (0.97, 0.95, 0.88))
bloom_yellow = material("Bloom yellow", (1.0, 0.76, 0.18))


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


def lamp_post(x, y):
    cube("Lamp post", (x, y, 0.8), (0.07, 0.07, 1.6), dark, bevel=0.01)
    cube("Lamp arm", (x, y - 0.1, 1.58), (0.06, 0.24, 0.05), dark)
    cube("Lamp lantern", (x, y - 0.2, 1.5), (0.2, 0.2, 0.2), lamp_glow, bevel=0.03)
    cube("Lamp cap", (x, y - 0.2, 1.63), (0.26, 0.26, 0.05), dark)


for x, y in [(-1.9, -3.1), (1.9, -3.1), (-1.9, 0.7), (1.9, 0.7)]:
    lamp_post(x, y)

cube("Flag pole base", (-6.3, 0.9, 0.08), (0.4, 0.4, 0.16), stone, bevel=0.03)
cube("Flag pole", (-6.3, 0.9, 1.7), (0.06, 0.06, 3.3), pole_metal)
sphere("Flag finial", (-6.3, 0.9, 3.4), (0.07, 0.07, 0.07), crest_gold)
cube("Flag saffron band", (-5.85, 0.9, 3.08), (0.82, 0.025, 0.18), saffron)
cube("Flag white band", (-5.85, 0.9, 2.9), (0.82, 0.025, 0.18), paper)
cube("Flag green band", (-5.85, 0.9, 2.72), (0.82, 0.025, 0.18), flag_green)
for x in [-4.9, 4.9]:
    cube("Flower bed", (x, 1.3, 0.1), (1.3, 0.34, 0.16), trunk, bevel=0.03)
    for i in range(6):
        sphere("Bed bloom", (x - 0.5 + i * 0.2, 1.28, 0.24), (0.075, 0.075, 0.075), pink if i % 2 else bloom_yellow)

book = group("CampusNotes", (-2.0, -1.7, 0.45))
cube("Notebook pedestal", (0, 0, -0.23), (0.48, 0.38, 0.44), cream, book, 0.03)
cube("Book cover", (0, 0, 0), (0.85, 0.6, 0.12), book_mat, book, 0.03)
cube("Book pages", (0, 0, 0.08), (0.74, 0.54, 0.05), white, book, 0.01)
for offset in [-0.22, -0.11, 0, 0.11, 0.22]:
    cube("Notebook line", (0, offset, 0.11), (0.54, 0.012, 0.008), book_mat, book)
cube("Pencil", (0.18, -0.12, 0.09), (0.05, 0.5, 0.05), bloom_yellow, book)
cube("Pencil tip", (0.18, -0.4, 0.09), (0.05, 0.08, 0.05), trunk, book)
cube("Book stack", (-0.62, 0.05, -0.24), (0.5, 0.36, 0.1), red, book, 0.015)
cube("Book stack", (-0.62, 0.05, -0.15), (0.46, 0.34, 0.08), glass, book, 0.015)
cap = group("Graduation cap", (0.62, 0.1, -0.1))
cap.parent = book
cube("Cap board", (0, 0, 0.14), (0.42, 0.42, 0.04), dark, cap, 0.01).rotation_euler[2] = math.radians(45)
cube("Cap base", (0, 0, 0.05), (0.24, 0.24, 0.12), dark, cap, 0.02)
cube("Cap tassel cord", (0.18, 0.18, 0.1), (0.015, 0.015, 0.16), crest_gold, cap)
sphere("Cap tassel", (0.18, 0.18, 0.0), (0.04, 0.04, 0.06), crest_gold, cap)
bpy.ops.object.text_add(location=(0, -0.325, 0.0), rotation=(math.pi / 2, 0, 0))
cover_text = bpy.context.object
cover_text.name = "Notebook cover text"
cover_text.data.body = "CS"
cover_text.data.size = 0.12
cover_text.data.align_x = "CENTER"
cover_text.data.extrude = 0.004
cover_text.data.materials.append(paper)
bpy.ops.object.convert(target="MESH")
cover_text.location = (0, 0, 0.065)
cover_text.rotation_euler = (0, 0, 0)
cover_text.parent = book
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

# Liverpool-style home jersey: deep red with white shards, white collar and sleeve stripes.
jersey = group("Jersey", (0, 0, 0))
jersey.parent = bird
sphere("Jersey body", (0, 0, 0.52), (0.62, 0.48, 0.60), jersey_red, jersey)
bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.16, major_segments=24, minor_segments=8, location=(0, -0.01, 0.97))
collar = bpy.context.object
collar.name = "Jersey collar"
collar.scale = (0.40, 0.31, 0.5)
collar.data.materials.append(jersey_white)
bpy.ops.object.shade_smooth()
collar.parent = jersey
rng = random.Random(11)
for _ in range(120):
    theta = rng.uniform(0, math.tau)
    z = rng.uniform(0.12, 0.9)
    u = (z - 0.52) / 0.60
    k = math.sqrt(1 - u * u)
    x = 0.62 * k * math.cos(theta)
    y = 0.48 * k * math.sin(theta)
    if y < 0 and abs(x) < 0.22 and 0.46 < z < 0.76:
        continue
    if y < 0 and 0.1 < x < 0.4 and 0.68 < z < 0.92:
        continue
    normal = Vector((x / 0.62 ** 2, y / 0.48 ** 2, (z - 0.52) / 0.60 ** 2)).normalized()
    tangent = normal.cross(Vector((0, 0, 1)))
    if tangent.length < 0.05:
        continue
    tangent = tangent.normalized()
    spin = Matrix.Rotation(rng.uniform(0, math.tau), 3, normal)
    tangent = spin @ tangent
    frame = Matrix((tangent, normal.cross(tangent), normal)).transposed()
    shard = cube("Jersey shard", Vector((x, y, z)) + normal * 0.006, (rng.uniform(0.07, 0.22), 0.02, 0.008), jersey_white, jersey)
    shard.rotation_euler = frame.to_euler()
bpy.ops.object.text_add(location=(-0.02, -0.488, 0.60), rotation=(math.pi / 2, 0, 0))
chest = bpy.context.object
chest.name = "Jersey chest text"
chest.data.body = "LFC"
chest.data.size = 0.17
chest.data.align_x = "CENTER"
chest.data.align_y = "CENTER"
chest.data.extrude = 0.005
chest.data.materials.append(jersey_white)
bpy.ops.object.convert(target="MESH")
chest.parent = jersey
crest = sphere("Jersey crest", (0.25, -0.385, 0.80), (0.075, 0.025, 0.09), crest_gold, jersey)
crest.rotation_euler[2] = math.radians(-18)
bpy.ops.object.text_add(location=(0, 0.49, 0.62), rotation=(math.pi / 2, 0, math.pi))
back = bpy.context.object
back.name = "Jersey back text"
back.data.body = "VIJIT"
back.data.size = 0.14
back.data.align_x = "CENTER"
back.data.align_y = "CENTER"
back.data.extrude = 0.005
back.data.materials.append(jersey_white)
bpy.ops.object.convert(target="MESH")
back.parent = jersey
for wing in [o for o in bpy.data.objects if o.name.startswith(("WingLeft", "WingRight"))]:
    side = -1 if wing.name.startswith("WingLeft") else 1
    sphere("Sleeve", (side * 0.15, 0, 0.1), (0.30, 0.25, 0.22), jersey_red, wing)
    sphere("Sleeve stripe", (side * 0.15, 0, 0.06), (0.31, 0.26, 0.028), jersey_white, wing)
    sphere("Sleeve stripe", (side * 0.15, 0, 0.16), (0.30, 0.25, 0.028), jersey_white, wing)

merge_static()

bpy.ops.wm.save_as_mainfile(filepath=str(output / "thapar-detailed.blend"))
bpy.ops.export_scene.gltf(filepath=str(output / "thapar-detailed.glb"), export_format="GLB", export_texcoords=False, export_meshopt_compression_enable=True)
print("Created Thapar prototype and GLB")
