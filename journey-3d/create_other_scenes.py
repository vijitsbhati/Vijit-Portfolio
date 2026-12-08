"""Generate the four remaining 3D journey scenes using the Thapar bird."""
from pathlib import Path
import math
import bpy
from mathutils import Vector

output = Path(__file__).resolve().parent


def material(name, color):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.8
    return mat


def cube(name, location, size, mat, parent=None, bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    obj.parent = parent
    return obj


def sphere(name, location, size, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    obj.parent = parent
    return obj


def cone(name, location, radius1, radius2, depth, mat, vertices=24, parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius1, radius2=radius2, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


def beam(name, start, end, radius, mat, parent=None):
    start, end = Vector(start), Vector(end)
    vector = end - start
    obj = cone(name, (start + end) / 2, radius, radius, vector.length, mat, 8, parent)
    obj.rotation_euler = vector.to_track_quat("Z", "Y").to_euler()
    return obj


def group(name, location):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    return obj


def label(text, location, size, mat):
    bpy.ops.object.text_add(location=location, rotation=(math.pi / 2, 0, 0))
    obj = bpy.context.object
    obj.name = text + " sign"
    obj.data.body = text
    obj.data.size = size
    obj.data.extrude = 0.002
    obj.data.materials.append(mat)
    bpy.ops.object.convert(target="MESH")


def tree(x, y, canopy, wood):
    cube("Tree trunk", (x, y, 0.55), (0.25, 0.25, 1.1), wood)
    for dx, dz, scale in [(0, 1.45, .72), (-.45, 1.28, .5), (.45, 1.28, .5)]:
        sphere("Tree canopy", (x + dx, y, dz), (scale, scale * .8, scale * .75), canopy)


def bench(x, y, p):
    cube("Bench seat", (x, y, .36), (1.1, .4, .1), p["wood"])
    cube("Bench back", (x, y + .17, .65), (1.1, .09, .55), p["wood"])
    for dx in [-.4, .4]:
        cube("Bench leg", (x + dx, y, .18), (.1, .3, .36), p["dark"])


def lamp(x, y, p):
    cone("Lamp post", (x, y, .8), .055, .055, 1.6, p["dark"], 12)
    cube("Lamp lantern", (x, y, 1.7), (.25, .25, .3), p["yellow"], bevel=.03)
    cube("Lamp cap", (x, y, 1.88), (.32, .32, .07), p["dark"])


def flowers(name, location, petal, green, yellow):
    obj = group(name, location)
    for x, y in [(-.3, 0), (0, .2), (.3, -.05)]:
        cube("Flower stem", (x, y, .26), (.045, .045, .52), green, obj)
        for i in range(5):
            angle = i * math.tau / 5
            sphere("Petal", (x + math.cos(angle) * .12, y + math.sin(angle) * .12, .55), (.11, .11, .065), petal, obj)
        sphere("Flower centre", (x, y, .59), (.085, .085, .07), yellow, obj)
    return obj


def display(name, location, top, base, accent):
    obj = group(name, location)
    cube("Display pedestal", (0, 0, .25), (.65, .6, .5), base, obj, .04)
    cube("Display top", (0, 0, .54), (.88, .75, .1), accent, obj, .03)
    cube("Display object", (0, 0, .68), (.62, .5, .2), top, obj, .04)
    return obj


def reset_scene():
    bpy.ops.wm.open_mainfile(filepath=str(output / "thapar-detailed.blend"))
    bpy.context.preferences.filepaths.save_version = 0
    bird = bpy.data.objects["LiverBird"]
    keep = {bird, *bird.children_recursive}
    for obj in list(bpy.data.objects):
        if obj not in keep:
            bpy.data.objects.remove(obj, do_unlink=True)


def palette():
    return {
        "cream": material("Cream", (.89, .78, .62)),
        "white": material("Warm white", (.97, .94, .84)),
        "brick": material("Red brick", (.58, .24, .20)),
        "red": material("Tower red", (.83, .25, .20)),
        "glass": material("Blue glass", (.25, .46, .52)),
        "dark": material("Dark ink", (.16, .21, .24)),
        "ground": material("Grass", (.48, .67, .42)),
        "paving": material("Paving", (.82, .72, .58)),
        "green": material("Foliage", (.25, .48, .33)),
        "wood": material("Wood", (.44, .29, .21)),
        "pink": material("Sakura pink", (.96, .55, .66)),
        "yellow": material("Gold", (.95, .65, .24)),
        "water": material("Water", (.28, .55, .65)),
        "blue": material("Book blue", (.24, .44, .58)),
        "purple": material("Evening skyline", (.32, .36, .46))
    }


def base(p, color=None):
    cube("Island", (0, 0, -.3), (14, 11, .6), color or p["ground"], bevel=.1)
    cube("Walkway", (0, -2.0, .015), (5, 6.3, .06), p["paving"], bevel=.03)
    for y in [-4.3, -3.2, -2.1, -1.0]:
        cube("Paving joint", (0, y, .05), (4.9, .025, .01), p["cream"])


def tokyo(p):
    base(p, p["paving"])
    cube("Street", (0, -2.0, .06), (6.2, 6.2, .06), p["dark"])
    for y in [-4.2, -2.8, -1.4, 0]:
        cube("Street marking", (0, y, .1), (.12, .65, .02), p["white"])
    for x, h in [(-5.3, 2.8), (-3.7, 3.5), (3.5, 3.1), (5.2, 2.4)]:
        cube("Tokyo building", (x, 3.2, h / 2), (1.3, 1.7, h), p["cream"], bevel=.04)
        for z in [.6, 1.15, 1.7, 2.25]:
            if z < h - .2:
                cube("Tokyo window", (x, 2.32, z), (.8, .03, .28), p["glass"])
    for sx in [-1, 1]:
        for sy in [-1, 1]:
            beam("Tower leg", (sx * 1.05, 2.1 + sy * .7, .2), (sx * .13, 2.1 + sy * .10, 5.5), .09, p["red"])
    for z, width in [(1.0, 1.7), (2.1, 1.3), (3.2, .95), (4.2, .6), (5.2, .32)]:
        cube("Tower floor", (0, 2.1, z), (width, width * .7, .14), p["white"], bevel=.01)
    beam("Tower antenna", (0, 2.1, 5.5), (0, 2.1, 6.1), .04, p["red"])
    for z in [.5, 1.5, 2.5, 3.5]:
        width = 1.05 - z * .16
        beam("Tower lattice", (-width, 1.35, z), (width * .75, 1.55, z + .9), .035, p["red"])
        beam("Tower lattice", (width, 1.35, z), (-width * .75, 1.55, z + .9), .035, p["red"])
    tree(-5.3, -.8, p["pink"], p["wood"])
    sakura = group("Sakura", (3.4, -1.1, 0))
    cube("Sakura trunk", (0, 0, .55), (.25, .25, 1.1), p["wood"], sakura)
    for dx, z, s in [(0, 1.4, .75), (-.45, 1.25, .5), (.45, 1.25, .5)]:
        sphere("Sakura blossoms", (dx, 0, z), (s, s * .8, s * .7), p["pink"], sakura)
    desk = display("WorkDesk", (-2.4, -1.5, 0), p["dark"], p["cream"], p["wood"])
    cube("Laptop screen", (0, .12, .96), (.6, .07, .48), p["glass"], desk)
    cube("Laptop keyboard", (0, -.13, .8), (.54, .23, .025), p["white"], desk)
    design = display("TokyoDesign", (.5, -.8, 0), p["pink"], p["cream"], p["white"])
    cube("Notebook page", (0, 0, .8), (.52, .4, .03), p["white"], design)
    cube("Notebook pencil", (.12, 0, .83), (.035, .35, .035), p["yellow"], design)
    for x, y in [(-3.4, -3.4), (3.4, -3.5)]:
        lamp(x, y, p)
    bench(5.3, -3.5, p)
    for x in [-5.4, -4.7, 4.7, 5.4]:
        sphere("Street shrub", (x, .4, .25), (.35, .3, .25), p["green"])


def maryland(p):
    base(p)
    cube("Campus building", (0, 3, 1.45), (9.5, 1.8, 2.9), p["brick"], bevel=.04)
    cube("Campus roof", (0, 3, 3.0), (10.1, 2.1, .2), p["cream"])
    for x in [-4, -3, -2, 2, 3, 4]:
        cube("Campus window", (x, 2.07, 1.55), (.55, .06, 1.0), p["glass"])
        cube("Window mullion", (x, 2.02, 1.55), (.04, .03, 1.0), p["cream"])
        cube("Window crossbar", (x, 2.01, 1.55), (.56, .03, .04), p["cream"])
        cube("Window sill", (x, 2.0, 1.02), (.7, .12, .07), p["white"])
    cube("Portico", (0, 1.9, 2.25), (3.8, 1.3, .25), p["white"])
    roof = cone("Portico roof", (0, 1.9, 2.65), 2.1, 0, .7, p["cream"], 4)
    roof.rotation_euler[2] = math.pi / 4
    for x in [-1.4, -.7, .7, 1.4]:
        cone("Column", (x, 1.4, 1.1), .12, .12, 2.15, p["white"])
    cube("Campus entrance", (0, 2.05, .75), (1.1, .08, 1.5), p["glass"])
    for x in [-5.4, 5.4]:
        tree(x, .2, p["green"], p["wood"])
    for x, angle in [(-1.65, 0), (-.8, -.68), (.1, .68), (.95, 0)]:
        stripe = cube("Red flowerbed", (x, -3.6, .11), (.42, 1.2, .12), p["red"], bevel=.02)
        stripe.rotation_euler[2] = angle
    books = display("HCIStudy", (-2.2, -1.5, 0), p["blue"], p["cream"], p["white"])
    cube("Stacked book", (.03, 0, .83), (.5, .35, .1), p["red"], books)
    flowers("UMDFlowers", (2.9, -1.2, 0), p["red"], p["green"], p["yellow"])
    for x, y in [(-4.3, -2.7), (4.3, -2.7)]:
        bench(x, y, p)
    for x in [-3.5, 3.5]:
        lamp(x, -.1, p)
    for x in [-4.6, -3.8, 3.8, 4.6]:
        sphere("Campus shrub", (x, 1.0, .25), (.4, .3, .25), p["green"])


def lincoln(p):
    base(p)
    cube("Capitol base", (0, 2.8, 1.0), (10, 2, 2), p["cream"], bevel=.04)
    cube("Capitol terrace", (0, 2.8, 2.05), (10.4, 2.2, .18), p["white"])
    cube("Capitol tower", (0, 2.8, 3.3), (1.8, 1.7, 6.6), p["cream"], bevel=.04)
    for x in [-.65, -.33, 0, .33, .65]:
        cube("Tower vertical detail", (x, 1.93, 3.5), (.08, .05, 4.7), p["brick"])
    cone("Capitol dome", (0, 2.8, 6.95), 1.05, .35, .7, p["yellow"], 16)
    cone("Capitol pinnacle", (0, 2.8, 7.5), .12, .06, .5, p["dark"], 12)
    for x in [-4, -3, -2, 2, 3, 4]:
        cube("Capitol window", (x, 1.76, 1.05), (.42, .06, .9), p["glass"])
        cube("Window lintel", (x, 1.7, 1.55), (.57, .12, .09), p["white"])
        cube("Window sill", (x, 1.7, .58), (.57, .12, .09), p["white"])
    cube("Capitol entrance", (0, 1.7, .7), (1.2, .08, 1.4), p["glass"])
    for x in [-5.4, 5.4]:
        tree(x, -.1, p["green"], p["wood"])
    parcel = display("Marketplace", (-2.2, -1.5, 0), p["cream"], p["white"], p["wood"])
    cube("Parcel ribbon", (0, 0, .79), (.07, .48, .02), p["red"], parcel)
    cube("Parcel label", (.14, -.1, .8), (.18, .16, .025), p["white"], parcel)
    flowers("Sunflower", (2.9, -1.2, 0), p["yellow"], p["green"], p["dark"])
    for x, y in [(-4.3, -2.7), (4.3, -2.7)]:
        bench(x, y, p)
    for x in [-3.5, 3.5]:
        lamp(x, -.1, p)
    for x in [-4.6, -3.8, 3.8, 4.6]:
        sphere("Capitol shrub", (x, 1.0, .25), (.4, .3, .25), p["green"])


def vancouver(p):
    base(p, p["paving"])
    mountain = material("Mountain blue", (.43, .56, .60))
    for x, height, radius in [(-5.1, 3.5, 2.0), (-1.9, 4.6, 2.5), (1.4, 3.7, 2.0)]:
        peak = cone("Coastal mountain", (x, 5.15, height / 2), radius, 0, height, mountain, 4)
        peak.rotation_euler[2] = math.pi / 4
        peak.scale.y = .48
        cap = cone("Snow cap", (x, 5.15, height - .35), radius * .15, 0, .7, p["white"], 4)
        cap.rotation_euler[2] = math.pi / 4
        cap.scale.y = .48
    cube("Waterfront", (0, 3.75, .05), (13.7, 3.3, .1), p["water"])
    for x, h, width in [(-5.8, 2.1, 1), (-4.6, 3.2, 1), (-3.4, 2.6, 1.1), (-2.1, 3.9, .9), (-.9, 3.0, .8), (.2, 3.6, .9), (1.4, 2.5, .8), (2.6, 3.2, .9)]:
        cube("Skyline building", (x, 4.6, h / 2), (width, 1.0, h), p["purple"])
        for z in [.55, 1.05, 1.55, 2.05, 2.55, 3.05]:
            if z < h - .2:
                cube("Skyline window", (x, 4.08, z), (width * .6, .025, .18), p["yellow"])
    cube("Science World base", (4.6, 3.7, .35), (2.2, 1.7, .7), p["cream"])
    sphere("Science World dome", (4.6, 3.7, 1.45), (1.0, 1.0, 1.0), p["glass"])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.015, location=(4.6, 3.7, 1.45))
    wire = bpy.context.object
    wire.name = "Science World triangular frame"
    wire.data.materials.append(p["white"])
    wire.modifiers.new("Dome frame", "WIREFRAME").thickness = .018
    for z, radius in [(1.0, .89), (1.45, 1.0), (1.9, .89)]:
        bpy.ops.mesh.primitive_torus_add(major_segments=16, minor_segments=6, location=(4.6, 3.7, z), major_radius=radius, minor_radius=.025)
        bpy.context.object.name = "Dome ring"
        bpy.context.object.data.materials.append(p["white"])
    for x in [-5.2, 5.2]:
        tree(x, -.5, p["green"], p["wood"])
    for x in [-4.2, 4.2]:
        lamp(x, -3.6, p)
    for x in [-2.4, 2.4]:
        bench(x, -4.25, p)
    for x in [-5.4, -3.8, -2.2, -.6, 1, 2.6]:
        cube("Water glint", (x, 2.65, .115), (.65, .035, .01), p["white"])
    display("CCILearning", (-3.1, -1.3, 0), p["blue"], p["cream"], p["white"])
    display("EYInnovation", (0, -1.1, 0), p["yellow"], p["cream"], p["dark"])
    display("EAGaming", (3.1, -1.3, 0), p["red"], p["cream"], p["white"])
    label("CCI", (-3.42, -1.72, .52), .18, p["dark"])
    label("EY", (-.19, -1.52, .52), .18, p["white"])
    label("EA", (2.91, -1.72, .52), .18, p["dark"])


for name, build in [("tokyo", tokyo), ("maryland", maryland), ("lincoln", lincoln), ("vancouver", vancouver)]:
    reset_scene()
    build(palette())
    bpy.ops.wm.save_as_mainfile(filepath=str(output / f"{name}.blend"))
    bpy.ops.export_scene.gltf(filepath=str(output / f"{name}.glb"), export_format="GLB")
    print(f"Created {name} scene")
