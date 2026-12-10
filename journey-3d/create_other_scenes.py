"""Generate the Tokyo, Maryland, Lincoln and Vancouver scenes around the Thapar bird.

Run after create_scene.py:
  Blender --background --factory-startup --python journey-3d/create_other_scenes.py
Then: npm run build:journey-3d
"""
from pathlib import Path
import math
import random
import sys
import bmesh
import bpy
from mathutils import Vector

output = Path(__file__).resolve().parent
sys.path.insert(0, str(output))
from scene_tools import merge_static


# ---------------------------------------------------------------- helpers
def material(name, color, emit=0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.8
    if emit:
        shader.inputs["Emission Color"].default_value = (*color, 1)
        shader.inputs["Emission Strength"].default_value = emit
    return mat


def cube(name, location, size, mat, parent=None, bevel=0):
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
    small = max(size) < 0.2
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10 if small else 16, ring_count=6 if small else 8, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    obj.parent = parent
    return obj


def cone(name, location, radius1, radius2, depth, mat, vertices=16, parent=None, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius1, radius2=radius2, depth=depth, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


def cyl(name, location, radius, depth, mat, vertices=12, parent=None, rotation=(0, 0, 0)):
    return cone(name, location, radius, radius, depth, mat, vertices, parent, rotation)


def beam(name, start, end, radius, mat, parent=None):
    start, end = Vector(start), Vector(end)
    vector = end - start
    obj = cone(name, (start + end) / 2, radius, radius, vector.length, mat, 6, parent)
    obj.rotation_euler = vector.to_track_quat("Z", "Y").to_euler()
    return obj


def prism(name, points, depth, location, mat, parent=None):
    """Extrude a polygon drawn in the XZ plane along Y."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    front = [bm.verts.new((x, -depth / 2, z)) for x, z in points]
    back = [bm.verts.new((x, depth / 2, z)) for x, z in points]
    bm.faces.new(front[::-1])
    bm.faces.new(back)
    for i in range(len(points)):
        j = (i + 1) % len(points)
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


def group(name, location, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.parent = parent
    return obj


def label(text, location, size, mat, parent=None, rotation=(math.pi / 2, 0, 0)):
    bpy.ops.object.text_add(location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = text + " sign"
    obj.data.body = text
    obj.data.size = size
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"
    obj.data.extrude = 0.003
    obj.data.materials.append(mat)
    bpy.ops.object.convert(target="MESH")
    obj.parent = parent
    return obj


def tree(x, y, canopy, wood, scale=1.0):
    cube("Tree trunk", (x, y, 0.55 * scale), (0.25 * scale, 0.25 * scale, 1.1 * scale), wood)
    for dx, dz, s in [(0, 1.45, .72), (-.45, 1.28, .5), (.45, 1.28, .5), (0, 1.2, .55)]:
        sphere("Tree canopy", (x + dx * scale, y, dz * scale), (s * scale, s * .8 * scale, s * .75 * scale), canopy)


def conifer(x, y, p, scale=1.0):
    cube("Conifer trunk", (x, y, 0.2 * scale), (0.2 * scale, 0.2 * scale, 0.4 * scale), p["wood"])
    for i, (radius, z) in enumerate([(.62, .55), (.5, 1.0), (.36, 1.4), (.22, 1.75)]):
        cone("Conifer tier", (x, y, z * scale), radius * scale, 0.04, 0.55 * scale, p["pine"], 12)


def bench(x, y, p, facing=1):
    cube("Bench seat", (x, y, .36), (1.1, .4, .1), p["wood"])
    cube("Bench back", (x, y + .17 * facing, .65), (1.1, .09, .55), p["wood"])
    for dx in [-.4, .4]:
        cube("Bench leg", (x + dx, y, .18), (.1, .3, .36), p["dark"])


def lamp(x, y, p):
    cyl("Lamp post", (x, y, .8), .05, 1.6, p["dark"])
    cube("Lamp lantern", (x, y, 1.7), (.25, .25, .3), p["lit"], bevel=.03)
    cube("Lamp cap", (x, y, 1.88), (.32, .32, .07), p["dark"])


def windows(p, rng, y, xs, zs, w, h, lit=.5):
    for z in zs:
        for x in xs:
            cube("Window", (x, y, z), (w, .03, h), p["lit"] if rng.random() < lit else p["glass"])


def flower_bed(name, location, colors, p, tall=False):
    obj = group(name, location)
    cube("Flower bed soil", (0, 0, .09), (1.5, .75, .18), p["soil"], obj, .03)
    rng = random.Random(5)
    for i in range(8):
        x, y = -.55 + (i % 4) * .37, -.18 + (i // 4) * .34 + rng.uniform(-.04, .04)
        height = rng.uniform(.5, .75) if tall else rng.uniform(.3, .45)
        cube("Flower stem", (x, y, .18 + height / 2), (.05, .05, height), p["green"], obj)
        petal = colors[i % len(colors)]
        top = .18 + height
        for k in range(8 if tall else 5):
            angle = k * math.tau / (8 if tall else 5)
            r = .15 if tall else .11
            sphere("Petal", (x + math.cos(angle) * r, y - .03, top + math.sin(angle) * r), (.085, .035, .06), petal, obj)
        sphere("Flower centre", (x, y - .045, top), (.09, .04, .09), p["centre"], obj)
        cube("Leaf", (x + .07, y, .18 + height * .45), (.14, .02, .06), p["green"], obj)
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
    m = material
    return {
        "cream": m("Cream", (.89, .78, .62)),
        "white": m("Warm white", (.97, .94, .84)),
        "brick": m("Red brick", (.58, .24, .20)),
        "red": m("Tower red", (.83, .25, .20)),
        "glass": m("Blue glass", (.25, .46, .52)),
        "dark": m("Dark ink", (.16, .21, .24)),
        "ground": m("Grass", (.48, .67, .42)),
        "paving": m("Paving", (.82, .72, .58)),
        "green": m("Foliage", (.25, .48, .33)),
        "pine": m("Pine", (.13, .36, .27)),
        "wood": m("Wood", (.44, .29, .21)),
        "pink": m("Sakura pink", (.96, .55, .66)),
        "pink_lt": m("Sakura light", (1.0, .76, .82)),
        "yellow": m("Gold", (.95, .65, .24)),
        "water": m("Water", (.28, .55, .65)),
        "blue": m("Book blue", (.24, .44, .58)),
        "purple": m("Evening skyline", (.32, .36, .46)),
        "soil": m("Soil", (.34, .22, .15)),
        "centre": m("Flower centre", (.35, .2, .08)),
        "orange": m("Tower orange", (.95, .32, .05)),
        "lit": m("Window light", (1.0, .78, .38), 2.2),
        "screen": m("Screen glow", (.35, .65, 1.0), 1.4),
        "asphalt": m("Asphalt", (.22, .24, .27)),
        "bronze": m("Bronze", (.48, .34, .16)),
        "granite": m("Granite", (.6, .6, .62)),
        "cardboard": m("Cardboard", (.72, .52, .32)),
        "torii": m("Torii red", (.78, .12, .08)),
        "sail": m("Canada sail", (.97, .97, .95)),
        "maroon": m("UMD red", (.72, .06, .1)),
        "umd_gold": m("UMD gold", (1.0, .76, .1)),
        "black": m("Black", (.04, .05, .07)),
        "neon_red": m("Neon red", (1.0, .15, .2), 3),
        "neon_green": m("Neon green", (.25, 1.0, .55), 2.4),
        "neon_blue": m("Neon blue", (.25, .6, 1.0), 2.4),
        "code_pink": m("Code pink", (1.0, .4, .7), 2),
        "code_green": m("Code green", (.4, 1.0, .6), 2),
        "code_yellow": m("Code yellow", (1.0, .85, .3), 2),
        "code_white": m("Code white", (1.0, 1.0, 1.0), 1.5),
        "ey_yellow": m("EY yellow", (1.0, .90, .0)),
        "bulb": m("Bulb glow", (1.0, .85, .35), 3),
        "teal": m("Teal", (.1, .58, .58)),
        "red_bright": m("Red bright", (.9, .12, .14)),
        "grey": m("Grey", (.5, .53, .56)),
        "beacon": m("Beacon", (1.0, .1, .1), 3),
        "pitch": m("Pitch green", (.18, .52, .2)),
        "court": m("Court grey", (.52, .55, .58)),
        "concrete": m("Concrete", (.82, .82, .8)),
        "glass_teal": m("Campus glass", (.2, .45, .5)),
        "green_roof": m("Green roof", (.4, .6, .3)),
        "autumn_orange": m("Autumn orange", (.9, .38, .1)),
        "autumn_gold": m("Autumn gold", (.95, .66, .15)),
    }


def base(p, color=None):
    cube("Island", (0, 0, -.3), (14, 11, .6), color or p["ground"], bevel=.1)


def plinth(p, x=0, y=-2.0, length=6.3, width=5.0):
    cube("Walkway", (x, y, .015), (width, length, .06), p["paving"], bevel=.03)
    for yy in [y - 2.2, y - 1.1, y, y + 1.1, y + 2.2]:
        cube("Paving joint", (x, yy, .05), (width - .1, .025, .01), p["cream"])


# ------------------------------------------------------------------ Tokyo
def vending_machine(x, y, body, p):
    cube("Vending body", (x, y, .6), (.5, .42, 1.2), body, bevel=.03)
    cube("Vending panel", (x, y - .22, .78), (.38, .02, .6), p["lit"])
    rng = random.Random(int(x * 10))
    for row in range(3):
        for col in range(3):
            cube("Vending drink", (x - .11 + col * .11, y - .235, .95 - row * .15), (.07, .02, .1),
                 [p["neon_red"], p["neon_blue"], p["neon_green"]][rng.randint(0, 2)])
    cube("Vending slot", (x, y - .22, .3), (.3, .02, .12), p["dark"])


def tokyo(p):
    rng = random.Random(21)
    base(p, p["paving"])
    cube("Road", (0, -4.35, .03), (14, 1.3, .06), p["asphalt"])
    cube("Kerb", (0, -3.66, .06), (14, .1, .1), p["cream"])
    for x in range(-6, 7, 2):
        cube("Lane dash", (x + .3, -4.35, .07), (.8, .07, .01), p["white"])
    for i in range(8):
        cube("Crosswalk bar", (-.35 + i * .3 - 1.05, -4.35, .07), (.17, 1.1, .01), p["white"])

    # Buildings with lit windows and shop signs
    for x, h, w in [(-5.3, 2.8, 1.4), (-3.7, 3.5, 1.4), (3.5, 3.1, 1.4), (5.2, 2.4, 1.3)]:
        cube("Tokyo building", (x, 3.4, h / 2), (w, 1.7, h), p["cream"], bevel=.04)
        cube("Roof edge", (x, 3.4, h + .05), (w + .1, 1.8, .1), p["grey"])
        cube("Roof unit", (x - .25, 3.4, h + .22), (.4, .4, .25), p["grey"])
        cyl("Roof antenna", (x + .35, 3.35, h + .5), .015, .9, p["dark"], 6)
        windows(p, rng, 2.53, [x - w * .25, x + w * .25], [z for z in (.9, 1.5, 2.1, 2.7, 3.3) if z < h - .25], .42, .3)
    for x, text, mat in [(-3.7, "RAMEN", p["neon_red"]), (3.5, "CAFE", p["neon_blue"])]:
        cube("Sign backing", (x, 2.5, .62), (1.1, .06, .34), p["dark"])
        label(text, (x, 2.46, .62), .24, mat)

    # Tokyo Tower: orange and white bands, two decks, antenna
    cx, cy = 0, 2.1
    levels = [(0, 1.35), (1.2, 1.0), (2.4, .7), (3.6, .42), (4.8, .22), (6.0, .1)]

    def corner(sx, sy, lvl):
        z, w = levels[lvl]
        return (cx + sx * w, cy + sy * w * .78, z)

    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(len(levels) - 1):
                beam("Tower leg", corner(sx, sy, i), corner(sx, sy, i + 1), .07 - i * .008, p["orange"] if i % 2 == 0 else p["white"])
    for i in range(1, len(levels)):
        for a, b in [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]:
            beam("Tower ring", corner(*a, i), corner(*b, i), .03, p["white"])
    for i in range(len(levels) - 1):
        for a, b in [((-1, -1), (1, -1)), ((-1, 1), (1, 1))]:
            beam("Tower brace", corner(*a, i), corner(*b, i + 1), .025, p["orange"])
            beam("Tower brace", corner(*b, i), corner(*a, i + 1), .025, p["orange"])
        for a, b in [((-1, -1), (-1, 1)), ((1, -1), (1, 1))]:
            beam("Tower brace", corner(*a, i), corner(*b, i + 1), .025, p["white"])
            beam("Tower brace", corner(*b, i), corner(*a, i + 1), .025, p["white"])
    for z, width, depth in [(1.85, 2.1, 1.65), (4.15, 1.1, .85)]:
        cube("Deck floor", (cx, cy, z - .13), (width, depth, .1), p["orange"], bevel=.02)
        cube("Deck windows", (cx, cy, z), (width + .04, depth + .04, .18), p["lit"])
        cube("Deck roof", (cx, cy, z + .13), (width + .1, depth + .1, .1), p["orange"], bevel=.02)
    for i, z in enumerate([6.0, 6.4, 6.8]):
        cyl("Antenna", (cx, cy, z + .2), .06 - i * .015, .4, p["orange"] if i % 2 == 0 else p["white"], 8)
    sphere("Tower beacon", (cx, cy, 7.3), (.07, .07, .07), p["beacon"])

    # Shrine corner: torii gate and stone lanterns
    gx, gy = 5.0, .5
    for dx in (-.75, .75):
        cyl("Torii pillar", (gx + dx, gy, .85), .1, 1.7, p["torii"], 12)
        cube("Pillar base", (gx + dx, gy, .08), (.28, .28, .16), p["dark"])
    cube("Torii lower beam", (gx, gy, 1.35), (1.85, .1, .12), p["torii"])
    cube("Torii top beam", (gx, gy, 1.72), (2.5, .2, .15), p["torii"], bevel=.02)
    cube("Torii cap", (gx, gy, 1.84), (2.6, .26, .06), p["dark"])
    cube("Torii plaque", (gx, gy - .06, 1.54), (.26, .04, .3), p["dark"])
    for x in (3.7, 6.3):
        cube("Lantern base", (x, .1, .07), (.38, .38, .14), p["granite"])
        cyl("Lantern post", (x, .1, .35), .07, .45, p["granite"], 8)
        cube("Lantern lamp", (x, .1, .66), (.3, .3, .24), p["granite"])
        cube("Lantern light", (x, .1 - .155, .66), (.14, .02, .14), p["lit"])
        cone("Lantern roof", (x, .1, .88), .27, .04, .2, p["granite"], 4, rotation=(0, 0, math.pi / 4))

    # Convenience store and vending machines
    cx0, cy0 = -5.4, .6
    cube("Shop body", (cx0, cy0, .75), (1.9, 1.4, 1.5), p["white"], bevel=.03)
    cube("Shop glass", (cx0, cy0 - .72, .6), (1.5, .04, .78), p["lit"])
    cube("Shop door frame", (cx0 + .55, cy0 - .74, .55), (.04, .03, .9), p["dark"])
    for i, mat in enumerate([p["teal"], p["white"]] * 4):
        cube("Shop awning", (cx0 - .8 + i * .23, cy0 - .85, 1.12), (.23, .4, .06), mat)
    cube("Shop sign", (cx0, cy0 - .74, 1.38), (1.5, .04, .22), p["dark"])
    label("MART 24H", (cx0, cy0 - .78, 1.38), .15, p["neon_green"])
    cube("Shop roof", (cx0, cy0, 1.55), (2.0, 1.5, .1), p["grey"])
    vending_machine(-3.9, .1, p["red_bright"], p)
    vending_machine(-3.35, .1, p["blue"], p)

    # Subway entrance
    sx, sy = -5.8, -2.5
    cube("Subway stairs", (sx, sy, .06), (1.4, .8, .12), p["dark"])
    for i in range(4):
        cube("Subway step", (sx, sy + .25 - i * .17, .12 + i * .01), (1.2, .1, .02), p["grey"])
    for dx in (-.68, .68):
        cube("Subway railing", (sx + dx, sy, .35), (.04, .8, .06), p["grey"])
        cube("Railing post", (sx + dx, sy - .38, .2), (.05, .05, .4), p["grey"])
    cyl("Subway sign pole", (sx + .95, sy + .2, .65), .03, 1.3, p["dark"], 8)
    cube("Subway sign", (sx + .95, sy + .17, 1.38), (.7, .05, .26), p["neon_blue"])
    label("METRO", (sx + .95, sy + .13, 1.38), .13, p["white"])

    # Street life: taxi, lamps, bench
    tx, ty = 3.4, -4.45
    cube("Taxi body", (tx, ty, .27), (1.3, .6, .3), p["yellow"], bevel=.05)
    cube("Taxi cabin", (tx - .05, ty, .55), (.7, .52, .26), p["yellow"], bevel=.05)
    cube("Taxi window", (tx - .05, ty - .27, .56), (.6, .02, .16), p["glass"])
    cube("Taxi light", (tx - .05, ty, .73), (.22, .14, .08), p["lit"])
    cube("Taxi headlight", (tx + .66, ty - .18, .3), (.03, .1, .08), p["lit"])
    cube("Taxi headlight", (tx + .66, ty + .18, .3), (.03, .1, .08), p["lit"])
    for dx in (-.4, .4):
        for dy in (-.3, .3):
            cyl("Taxi wheel", (tx + dx, ty + dy, .13), .13, .1, p["black"], 12, rotation=(math.pi / 2, 0, 0))
    for x in (-4.4, 0, 4.4):
        lamp(x, -3.4, p)
    bench(5.9, -2.8, p, facing=-1)

    # Sakura (story object) with branches, blossoms and fallen petals
    sak = group("Sakura", (3.4, -1.1, 0))
    cyl("Sakura base", (0, 0, .05), .55, .1, p["granite"], 16, sak)
    cyl("Sakura trunk", (0, 0, .55), .14, 1.1, p["wood"], 8, sak)
    for ex, ey, ez in [(-.7, .1, 1.35), (.7, -.05, 1.4), (0, .4, 1.55), (.05, -.45, 1.3)]:
        beam("Sakura branch", (0, 0, 1.0), (ex, ey, ez), .06, p["wood"], sak)
    blossoms = [(0, 0, 1.75, .75), (-.7, .1, 1.5, .55), (.7, -.05, 1.55, .55), (0, .4, 1.55, .5), (.05, -.45, 1.45, .45), (-.35, -.2, 1.95, .45), (.4, .2, 1.95, .42)]
    for i, (bx, by, bz, s) in enumerate(blossoms):
        sphere("Sakura blossoms", (bx, by, bz), (s, s * .8, s * .7), p["pink"] if i % 2 == 0 else p["pink_lt"], sak)
    for _ in range(26):
        angle, dist = rng.uniform(0, math.tau), rng.uniform(.5, 1.2)
        sphere("Fallen petal", (math.cos(angle) * dist, math.sin(angle) * dist, .06), (.05, .035, .012), p["pink_lt"], sak)
    tree(-6.0, -1.8, p["pink"], p["wood"], .9)

    # Work desk (story object): monitor with code, keyboard, mug, lamp, chair
    desk = group("WorkDesk", (-2.4, -1.5, 0))
    cube("Desk top", (0, 0, .72), (1.5, .8, .08), p["wood"], desk, .02)
    for dx in (-.65, .65):
        for dy in (-.32, .32):
            cube("Desk leg", (dx, dy, .36), (.07, .07, .72), p["dark"], desk)
    cube("Monitor stand", (0, .22, .85), (.08, .08, .2), p["dark"], desk)
    cube("Monitor base", (0, .2, .77), (.34, .2, .03), p["dark"], desk)
    cube("Monitor frame", (0, .25, 1.18), (.95, .05, .58), p["dark"], desk, .02)
    cube("Monitor screen", (0, .22, 1.18), (.87, .02, .5), p["screen"], desk)
    code_rng = random.Random(3)
    for i in range(9):
        indent = (i % 3) * .08
        width = code_rng.uniform(.18, .5)
        mat = [p["code_pink"], p["code_green"], p["code_yellow"], p["code_white"]][code_rng.randint(0, 3)]
        cube("Code line", (-.38 + indent + width / 2, .205, 1.36 - i * .055), (width, .01, .028), mat, desk)
    cube("Keyboard", (0, -.2, .78), (.62, .22, .03), p["white"], desk, .01)
    for i in range(3):
        cube("Key row", (0, -.2 - .06 + i * .06, .797), (.56, .012, .006), p["grey"], desk)
    sphere("Mouse", (.5, -.18, .79), (.06, .09, .03), p["white"], desk)
    cyl("Mug", (-.6, -.1, .82), .07, .1, p["white"], 12, desk)
    cube("Mug handle", (-.52, -.1, .82), (.03, .02, .06), p["white"], desk)
    cyl("Desk lamp base", (.62, .24, .77), .07, .03, p["dark"], 10, desk)
    beam("Desk lamp arm", (.62, .24, .78), (.5, .18, 1.1), .015, p["dark"], desk)
    cone("Desk lamp shade", (.47, .17, 1.08), .1, .04, .1, p["code_yellow"], 10, desk)
    cyl("Plant pot", (-.62, .25, .81), .07, .1, p["teal"], 10, desk)
    for ox, oz in ((-.04, .1), (.04, .08), (0, .16)):
        sphere("Plant leaf", (-.62 + ox, .25, .9 + oz), (.07, .05, .08), p["green"], desk)
    for i, mat in enumerate([p["code_pink"], p["code_yellow"]]):
        cube("Sticky note", (.52, .215, 1.34 - i * .12), (.1, .01, .1), mat, desk)
    cube("Chair seat", (0, .95, .5), (.55, .55, .08), p["dark"], desk, .03)
    cube("Chair back", (0, 1.2, .82), (.55, .07, .5), p["dark"], desk, .03)
    cyl("Chair post", (0, .95, .25), .04, .5, p["grey"], 8, desk)
    for ang in range(0, 360, 72):
        a = math.radians(ang)
        beam("Chair leg", (0, .95, .06), (math.cos(a) * .28, .95 + math.sin(a) * .28, .04), .02, p["grey"], desk)

    # Design notebook (story object): sketchbook, swatches, pencil cup
    design = group("TokyoDesign", (0.5, -0.8, 0))
    cube("Table top", (0, 0, .6), (1.15, .8, .06), p["white"], design, .02)
    for dx in (-.5, .5):
        for dy in (-.32, .32):
            cube("Table leg", (dx, dy, .3), (.06, .06, .6), p["dark"], design)
    book = cube("Sketchbook", (-.1, 0, .66), (.65, .45, .04), p["pink"], design, .01)
    cube("Sketch page", (-.1, 0, .69), (.6, .4, .02), p["white"], design)
    for i, (w, ang) in enumerate([(.34, 0), (.2, 25), (.28, -12)]):
        line = cube("Sketch stroke", (-.15 + i * .02, -.1 + i * .1, .705), (w, .02, .008), p["pink"], design)
        line.rotation_euler[2] = math.radians(ang)
    cube("Wireframe box", (.05, .05, .705), (.18, .12, .008), p["blue"], design)
    cube("Wireframe box", (-.28, .1, .705), (.12, .12, .008), p["blue"], design)
    for i, mat in enumerate([p["pink"], p["yellow"], p["teal"], p["blue"], p["red_bright"]]):
        card = cube("Colour swatch", (.38, -.18, .67 + i * .006), (.22, .06, .008), mat, design)
        card.rotation_euler[2] = math.radians(-35 + i * 18)
    cyl("Pencil cup", (.45, .22, .72), .06, .14, p["teal"], 10, design)
    for ox, mat in [(-.02, p["yellow"]), (.02, p["red_bright"]), (0, p["blue"])]:
        beam("Pencil", (.45 + ox, .22, .7), (.45 + ox * 3, .22, .95), .012, mat, design)
    cube("Ruler", (-.1, -.28, .665), (.7, .06, .008), p["code_yellow"], design)


# --------------------------------------------------------------- Maryland
def maryland(p):
    rng = random.Random(8)
    base(p)
    plinth(p)
    cube("Campus building", (0, 3, 1.45), (9.5, 1.8, 2.9), p["brick"], bevel=.04)
    cube("Campus roof", (0, 3, 3.0), (10.1, 2.1, .2), p["cream"])
    cube("Cornice", (0, 2.07, 2.88), (9.6, .2, .1), p["white"])
    cube("Base course", (0, 2.07, .1), (9.6, .16, .2), p["granite"])
    for x in [-4, -3, -2, 2, 3, 4]:
        for z, h in [(.95, .85), (2.0, .65)]:
            cube("Campus window", (x, 2.07, z), (.55, .06, h), p["glass"])
            cube("Window mullion", (x, 2.02, z), (.04, .03, h), p["cream"])
            cube("Window crossbar", (x, 2.01, z), (.56, .03, .04), p["cream"])
            cube("Window sill", (x, 2.0, z - h / 2 - .02), (.7, .12, .06), p["white"])
            cube("Window shutter", (x - .42, 2.04, z), (.14, .04, h), p["dark"])
            cube("Window shutter", (x + .42, 2.04, z), (.14, .04, h), p["dark"])
    cube("Portico", (0, 1.7, 2.25), (3.8, 1.4, .25), p["white"])
    prism("Pediment", [(-1.95, 0), (1.95, 0), (0, .8)], 1.4, (0, 1.7, 2.38), p["white"])
    prism("Pediment panel", [(-1.5, 0), (1.5, 0), (0, .58)], .08, (0, .98, 2.4), p["cream"])
    cube("Pediment crest", (0, .93, 2.55), (.4, .04, .22), p["maroon"])
    for x in [-1.4, -.7, .7, 1.4]:
        cyl("Column", (x, 1.15, 1.1), .12, 2.15, p["white"], 12)
        cube("Column base", (x, 1.15, .05), (.34, .34, .1), p["white"])
        cube("Column capital", (x, 1.15, 2.2), (.34, .34, .1), p["white"])
    cube("Campus entrance", (0, 2.05, .75), (1.1, .08, 1.5), p["glass"])
    cube("Door frame", (0, 2.02, .78), (1.25, .04, 1.62), p["white"])
    for i in range(4):
        height = .1 + i * .08
        cube("Portico step", (0, .55 + i * .15, height / 2), (2.9 - .12 * (3 - i), .3, height), p["granite"])
    # Cupola on the roof
    cube("Cupola base", (0, 3.0, 3.2), (1.2, 1.2, .25), p["white"], bevel=.02)
    cyl("Cupola drum", (0, 3.0, 3.8), .52, .95, p["white"], 8)
    for a in range(0, 360, 90):
        r = math.radians(a)
        cube("Cupola window", (math.sin(r) * .5, 3.0 - math.cos(r) * .5, 3.8), (.22, .03, .45) if a % 180 == 0 else (.03, .22, .45), p["glass"])
    cube("Cupola cornice", (0, 3.0, 4.3), (1.3, 1.3, .08), p["white"])
    sphere("Cupola dome", (0, 3.0, 4.35), (.62, .62, .55), p["umd_gold"])
    cyl("Cupola finial", (0, 3.0, 5.0), .03, .45, p["dark"], 6)
    sphere("Weather vane ball", (0, 3.0, 5.22), (.06, .06, .06), p["umd_gold"])
    for x in (-3.4, 3.4):
        cube("Chimney", (x, 3.1, 3.4), (.45, .45, .7), p["brick"])
        cube("Chimney cap", (x, 3.1, 3.78), (.55, .55, .07), p["granite"])
    for x in [-5.4, 5.4]:
        tree(x, .2, p["green"], p["wood"])
    # M-shaped flower bed
    for x, angle in [(-1.65, 0), (-.8, -.68), (.1, .68), (.95, 0)]:
        stripe = cube("Red flowerbed", (x, -3.6, .11), (.42, 1.2, .12), p["maroon"], bevel=.02)
        stripe.rotation_euler[2] = angle
    cube("Bed edging", (-.35, -3.0, .06), (3.3, .08, .06), p["granite"])
    # Testudo, bronze terrapin on a granite plinth
    tx, ty = -4.8, -.7
    cube("Testudo plinth", (tx, ty, .3), (1.05, .8, .6), p["granite"], bevel=.03)
    sphere("Testudo shell", (tx, ty, .78), (.4, .5, .22), p["bronze"])
    for r, z in [(.28, .98), (.34, .92)]:
        sphere("Shell scute", (tx, ty, z), (r * .4, r * .6, .05), p["dark"])
    sphere("Testudo head", (tx, ty - .52, .74), (.12, .15, .1), p["bronze"])
    for dx, dy in [(-.3, -.28), (.3, -.28), (-.3, .28), (.3, .28)]:
        sphere("Testudo leg", (tx + dx, ty + dy, .6), (.12, .14, .08), p["bronze"])
    sphere("Testudo tail", (tx, ty + .55, .7), (.05, .1, .04), p["bronze"])
    cube("Testudo plaque", (tx, ty - .41, .3), (.5, .02, .16), p["umd_gold"])
    # Lamps with school banners and benches
    for x in (-3.5, 3.5):
        lamp(x, -.1, p)
        cube("Banner", (x + .24, -.1, 1.1), (.3, .03, .75), p["maroon"])
        cube("Banner stripe", (x + .24, -.12, 1.1), (.3, .01, .12), p["umd_gold"])
    for x, y in [(-4.3, -2.7), (4.3, -2.7)]:
        bench(x, y, p)
    for x in [-4.6, -3.8, 3.8, 4.6]:
        sphere("Campus shrub", (x, 1.0, .25), (.4, .3, .25), p["green"])
    # Wall sign
    cube("Sign wall", (5.0, -.6, .35), (1.8, .25, .7), p["brick"], bevel=.02)
    cube("Sign cap", (5.0, -.6, .74), (1.9, .32, .08), p["granite"])
    label("MARYLAND", (5.0, -.74, .38), .16, p["umd_gold"])

    # HCI study table (story object): laptop with wireframes, tablet, whiteboard, books
    study = group("HCIStudy", (-2.2, -1.5, 0))
    cube("Study table", (0, 0, .62), (1.5, .85, .08), p["wood"], study, .02)
    for dx in (-.65, .65):
        for dy in (-.33, .33):
            cube("Study table leg", (dx, dy, .31), (.07, .07, .62), p["dark"], study)
    cube("Laptop base", (-.1, -.05, .67), (.55, .38, .03), p["grey"], study, .01)
    screen = cube("Laptop screen", (-.1, .12, .86), (.55, .03, .36), p["dark"], study)
    screen.rotation_euler[0] = math.radians(-12)
    face = cube("Laptop display", (-.1, .098, .86), (.5, .01, .31), p["screen"], study)
    face.rotation_euler[0] = math.radians(-12)
    for name, loc, size in [("UI header", (-.1, .088, 1.0), (.46, .012, .05)), ("UI nav", (-.27, .088, .84), (.12, .012, .2)), ("UI card", (-.07, .088, .87), (.16, .012, .12)), ("UI card", (.1, .088, .87), (.12, .012, .12)), ("UI button", (-.05, .088, .75), (.14, .012, .04))]:
        piece = cube(name, loc, size, p["code_white"], study)
        piece.rotation_euler[0] = math.radians(-12)
    cube("Tablet", (.5, -.15, .67), (.32, .24, .02), p["dark"], study, .01)
    cube("Tablet display", (.5, -.15, .682), (.28, .2, .006), p["screen"], study)
    cube("Tablet UI", (.5, -.12, .688), (.12, .08, .006), p["code_pink"], study)
    for i, mat in enumerate([p["maroon"], p["blue"], p["umd_gold"]]):
        cube("HCI book", (-.62, .2, .68 + i * .07), (.38 - i * .03, .28, .06), mat, study, .01)
    cyl("Coffee", (.55, .2, .71), .06, .1, p["white"], 10, study)
    for dx in (-.55, .55):
        cube("Whiteboard leg", (dx, .62, .5), (.05, .05, 1.0), p["grey"], study)
    cube("Whiteboard", (0, .62, 1.15), (1.35, .04, .8), p["white"], study, .02)
    cube("Whiteboard tray", (0, .6, .76), (1.35, .1, .03), p["grey"], study)
    note_colors = [p["code_yellow"], p["code_pink"], p["neon_green"], p["code_yellow"], p["neon_blue"], p["code_pink"]]
    for i, mat in enumerate(note_colors):
        cube("Sticky note", (-.42 + (i % 3) * .3, .59, 1.3 - (i // 3) * .3), (.2, .01, .2), mat, study)
    for i in range(2):
        cube("Board arrow", (.42, .595, 1.32 - i * .3), (.26, .01, .02), p["dark"], study)
    cube("Backpack", (.95, -.5, .25), (.34, .22, .5), p["blue"], study, .05)
    cube("Backpack pocket", (.95, -.62, .17), (.28, .06, .24), p["maroon"], study, .02)
    flower_bed("UMDFlowers", (2.9, -1.2, 0), [p["maroon"], p["umd_gold"]], p)


# ---------------------------------------------------------------- Lincoln
def lincoln(p):
    rng = random.Random(14)
    base(p)
    plinth(p)
    cube("Capitol base", (0, 2.8, .8), (9.4, 2.0, 1.6), p["cream"], bevel=.04)
    cube("Capitol terrace", (0, 2.8, 1.65), (9.8, 2.2, .14), p["white"])
    for x in (-4.3, 4.3):
        cube("Capitol pavilion", (x, 2.8, 1.1), (1.5, 2.2, 2.2), p["cream"], bevel=.04)
        cube("Pavilion roof", (x, 2.8, 2.25), (1.7, 2.4, .1), p["yellow"])
        for dx in (-.4, 0, .4):
            cube("Pavilion window", (x + dx, 1.66, 1.1), (.22, .05, .8), p["glass"])
    cube("Frieze band", (0, 1.77, 1.4), (9.4, .06, .2), p["yellow"])
    for x in [-3.3, -2.5, -1.7, 1.7, 2.5, 3.3]:
        cube("Capitol window", (x, 1.76, .72), (.42, .06, .72), p["glass"])
        cube("Window lintel", (x, 1.7, 1.14), (.57, .12, .07), p["white"])
        cube("Window sill", (x, 1.7, .33), (.57, .12, .07), p["white"])
    cube("Entrance arch", (0, 1.72, .7), (1.5, .1, 1.4), p["glass"])
    cube("Entrance frame", (0, 1.68, .75), (1.75, .08, 1.55), p["white"], bevel=.02)
    for i in range(4):
        height = .3 - i * .075
        cube("Capitol step", (0, 1.55 - i * .22, height / 2), (2.6 - .15 * i, .42, height), p["white"])
    # Tower: setbacks, fins, octagonal crown, gold dome and the Sower
    cube("Tower stage", (0, 2.8, 2.4), (2.5, 2.3, 1.5), p["cream"], bevel=.04)
    cube("Tower stage", (0, 2.8, 3.95), (1.95, 1.85, 1.7), p["cream"], bevel=.04)
    cube("Tower ledge", (0, 2.8, 3.1), (2.7, 2.5, .1), p["white"])
    for x in (-.7, -.35, 0, .35, .7):
        cube("Tower fin", (x, 1.86, 4.0), (.09, .06, 1.5), p["yellow"])
    cube("Tower window", (0, 1.62, 2.6), (.8, .04, .9), p["glass"])
    cube("Tower ledge", (0, 2.8, 4.85), (2.15, 2.05, .1), p["white"])
    cyl("Tower crown", (0, 2.8, 5.4), .85, 1.0, p["cream"], 8)
    for a in range(0, 360, 45):
        r = math.radians(a)
        cube("Crown window", (math.sin(r) * .83, 2.8 - math.cos(r) * .83, 5.45), (.2, .04, .5), p["glass"]).rotation_euler[2] = r
    cyl("Crown cornice", (0, 2.8, 5.95), .95, .08, p["white"], 8)
    sphere("Capitol dome", (0, 2.8, 5.95), (.82, .82, .7), p["yellow"])
    cyl("Dome lantern", (0, 2.8, 6.6), .22, .42, p["yellow"], 8)
    cone("Dome cap", (0, 2.8, 6.95), .24, .03, .3, p["yellow"], 8)
    cone("Sower body", (0, 2.8, 7.2), .1, .04, .35, p["bronze"], 8)
    sphere("Sower head", (0, 2.8, 7.42), (.06, .06, .06), p["bronze"])
    beam("Sower arm", (0, 2.8, 7.3), (.22, 2.72, 7.4), .02, p["bronze"])
    for x in [-5.4, 5.4]:
        tree(x, -.1, p["green"], p["wood"])
    # Plaza lamps, benches, hedges
    for x in (-3.5, 3.5):
        lamp(x, -.1, p)
    for x, y in [(-4.3, -2.7), (4.3, -2.7)]:
        bench(x, y, p)
    for x in [-4.6, -3.8, 3.8, 4.6]:
        sphere("Capitol shrub", (x, 1.0, .25), (.4, .3, .25), p["green"])
    # Fountain at the plaza edge
    cyl("Fountain basin", (0, -4.7, .12), .8, .24, p["granite"], 20)
    cyl("Fountain water", (0, -4.7, .24), .68, .04, p["water"], 20)
    cyl("Fountain column", (0, -4.7, .5), .09, .5, p["granite"], 10)
    cyl("Fountain bowl", (0, -4.7, .8), .28, .08, p["granite"], 14)
    sphere("Fountain spray", (0, -4.7, .98), (.1, .1, .18), p["white"])

    # Marketplace (story object): pallet of boxes, handcart, scanner, product page
    market = group("Marketplace", (-2.2, -1.5, 0))
    cube("Pallet", (0, 0, .08), (1.2, .9, .1), p["wood"], market)
    for dx in (-.5, 0, .5):
        cube("Pallet runner", (dx, 0, .02), (.12, .9, .06), p["wood"], market)
    for i, (x, y, z, sx, sy, sz) in enumerate([(-.25, 0, .3, .5, .5, .32), (.28, 0, .3, .5, .5, .32), (-.25, 0, .6, .46, .46, .28), (.28, .02, .58, .4, .4, .24), (0, 0, .85, .42, .42, .24)]):
        cube("Shipping box", (x, y, z), (sx, sy, sz), p["cardboard"], market, .015)
        cube("Box tape", (x, y - sy / 2 - .003, z), (.06, .006, sz), p["white"], market)
        cube("Box label", (x + .1, y - sy / 2 - .005, z - .03), (.14, .006, .1), p["code_white"], market)
    cube("Fragile sticker", (-.25, -.255, .62), (.12, .006, .06), p["red_bright"], market)
    cube("Hand truck frame", (.85, -.1, .5), (.05, .05, 1.0), p["grey"], market)
    cube("Hand truck plate", (.85, -.22, .07), (.4, .3, .03), p["grey"], market)
    for dx in (-.2, .2):
        cyl("Hand truck wheel", (.85 + dx, -.05, .1), .1, .05, p["black"], 10, market, rotation=(0, math.pi / 2, 0))
    cube("Hand truck handle", (.85, -.1, 1.02), (.4, .05, .04), p["grey"], market)
    cube("Scanner handle", (-.78, -.1, .1), (.08, .1, .2), p["dark"], market, .02)
    cube("Scanner head", (-.78, -.17, .24), (.14, .22, .1), p["dark"], market, .02)
    cube("Scanner beam", (-.78, -.5, .24), (.01, .5, .02), p["neon_red"], market)
    cube("Listing tablet", (-.78, .35, .06), (.5, .36, .03), p["dark"], market, .01)
    cube("Listing display", (-.78, .35, .08), (.46, .32, .006), p["screen"], market)
    for i, mat in enumerate([p["code_pink"], p["code_yellow"], p["neon_green"], p["code_pink"], p["neon_blue"], p["code_yellow"]]):
        cube("Product tile", (-.93 + (i % 3) * .15, .4 - (i // 3) * .13 + .06, .088), (.11, .1, .006), mat, market)
    flower_bed("Sunflower", (2.9, -1.2, 0), [p["yellow"], p["code_yellow"]], p, tall=True)

    # Delivery van and cornfield
    vx, vy = 4.7, -3.9
    cube("Van body", (vx, vy, .5), (1.6, .75, .7), p["white"], bevel=.05)
    cube("Van cab", (vx + .95, vy, .42), (.5, .73, .5), p["white"], bevel=.05)
    cube("Van windscreen", (vx + 1.14, vy, .52), (.04, .6, .25), p["glass"])
    cube("Van stripe", (vx, vy - .38, .45), (1.6, .01, .1), p["teal"])
    for dx in (-.5, .95):
        for dy in (-.38, .38):
            cyl("Van wheel", (vx + dx, vy + dy, .17), .17, .12, p["black"], 12, rotation=(math.pi / 2, 0, 0))
    for gx in range(3):
        for gy in range(3):
            cx, cy = 5.2 + gx * .38, -.4 + gy * .38
            cone("Corn stalk", (cx, cy, .6), .07, .015, 1.2, p["green"], 6)
            cube("Corn leaf", (cx + .08, cy, .5), (.22, .03, .02), p["green"])
            sphere("Corn cob", (cx, cy - .05, .72), (.04, .04, .12), p["code_yellow"])


# -------------------------------------------------------------- Vancouver
def vancouver(p):
    rng = random.Random(33)
    base(p, p["paving"])
    # Mountains, harbour, skyline and Science World stay exactly as first designed.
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

    # Seawall along the front edge of the harbour
    cube("Seawall", (0, 1.95, .12), (13.7, .22, .3), p["granite"])
    for x in [i * .9 - 6.3 for i in range(15)]:
        cube("Railing post", (x, 1.95, .38), (.04, .04, .3), p["dark"])
    cube("Railing", (0, 1.95, .5), (13.6, .03, .03), p["dark"])
    for x in [-5.4, -3.8, -2.2, -.6, 1]:
        cube("Water glint", (x, 2.6 + rng.uniform(-.3, .3), .108), (.65, .035, .01), p["white"])

    # EA Vancouver campus on the right side, running front to back, with the pitch on its outer edge.
    wing_x = 4.9
    face_x = wing_x + .5
    cube("Campus main wing", (wing_x, -1.55, .8), (1.0, 3.5, 1.6), p["concrete"], bevel=.03)
    for z in (.45, .95):
        cube("Glass band", (face_x + .005, -1.55, z), (.03, 3.4, .22), p["glass_teal"])
    for y in [-3.0 + i * .5 for i in range(7)]:
        for z in (.45, .95):
            cube("Campus window", (face_x + .025, y, z), (.02, .3, .13), p["lit"] if rng.random() < .35 else p["glass"])
    cube("Campus green roof", (wing_x, -1.55, 1.63), (1.0, 3.5, .07), p["green_roof"])
    for gy in (-2.6, -1.8, -.9, -.1):
        sphere("Roof shrub", (wing_x - .15, gy, 1.72), (.14, .14, .11), p["green"])
    cyl("Campus rotunda", (wing_x, 1.0, .6), .7, 1.2, p["concrete"], 28)
    cyl("Rotunda glass band", (wing_x, 1.0, .45), .73, .2, p["glass_teal"], 28)
    cyl("Rotunda glass band", (wing_x, 1.0, .85), .73, .2, p["glass_teal"], 28)
    cyl("Rotunda green roof", (wing_x, 1.0, 1.24), .68, .06, p["green_roof"], 28)
    cyl("Rotunda upper drum", (wing_x + .1, 1.0, 1.55), .4, .6, p["concrete"], 24)
    cyl("Upper drum band", (wing_x + .1, 1.0, 1.55), .42, .16, p["glass_teal"], 24)
    cube("Glass tower", (wing_x, -3.95, 1.1), (.7, .7, 2.2), p["glass_teal"], bevel=.02)
    for z in [.4 + i * .4 for i in range(5)]:
        cube("Tower window", (wing_x + .36, -3.95, z), (.02, .4, .16), p["lit"] if rng.random() < .5 else p["glass"])
    cube("Tower cap", (wing_x, -3.95, 2.25), (.78, .78, .08), p["concrete"])
    # EA logo on the wall facing the pitch
    logo_x, logo_y, logo_z = face_x + .02, -1.55, 1.36
    cyl("EA logo backing", (logo_x, logo_y, logo_z), .22, .03, p["dark"], 32, rotation=(0, math.pi / 2, 0))
    bpy.ops.mesh.primitive_torus_add(major_radius=.2, minor_radius=.02, major_segments=32, minor_segments=8, location=(logo_x + .02, logo_y, logo_z), rotation=(0, math.pi / 2, 0))
    ring = bpy.context.object
    ring.name = "EA logo ring"
    ring.data.materials.append(p["white"])
    label("EA", (logo_x + .035, logo_y, logo_z), .2, p["white"], rotation=(math.pi / 2, 0, math.pi / 2))
    cube("Campus sign", (face_x + .03, -1.55, .2), (.05, 1.5, .24), p["dark"])
    label("EA VANCOUVER", (face_x + .06, -1.55, .2), .11, p["white"], rotation=(math.pi / 2, 0, math.pi / 2))
    # Pitch with markings along the right edge
    px0, py0, plen, pwid = 6.25, -1.55, 3.5, 1.2
    cube("Pitch", (px0, py0, .05), (pwid, plen, .06), p["pitch"], bevel=.01)
    for dx in (-1, 1):
        cube("Pitch line", (px0 + dx * (pwid / 2 - .04), py0, .09), (.04, plen - .08, .01), p["white"])
    for dy in (-1, 1):
        cube("Pitch line", (px0, py0 + dy * (plen / 2 - .04), .09), (pwid - .08, .04, .01), p["white"])
        cube("Penalty box", (px0, py0 + dy * (plen / 2 - .5), .09), (.8, .04, .01), p["white"])
        for dx in (-.4, .4):
            cube("Penalty box", (px0 + dx, py0 + dy * (plen / 2 - .27), .09), (.04, .46, .01), p["white"])
    cube("Halfway line", (px0, py0, .09), (pwid - .08, .04, .01), p["white"])
    bpy.ops.mesh.primitive_torus_add(major_radius=.3, minor_radius=.02, major_segments=24, minor_segments=4, location=(px0, py0, .09))
    ring = bpy.context.object
    ring.name = "Centre circle"
    ring.data.materials.append(p["white"])
    label("EA SPORTS", (px0, py0, .1), .16, p["white"], rotation=(0, 0, math.pi / 2))
    cube("Court", (px0, -4.35, .05), (pwid, .95, .06), p["court"])
    cube("Court line", (px0, -4.35, .09), (.03, .85, .01), p["white"])
    for dx in (-.5, .5):
        cyl("Hoop post", (px0 + dx, -4.35, .55), .025, 1.0, p["dark"], 6)
        cube("Backboard", (px0 + dx, -4.35, 1.0), (.02, .3, .2), p["white"])
    for x, y, leaf in [(3.6, .6, "autumn_orange"), (3.7, -4.6, "autumn_gold"), (6.5, 1.0, "autumn_gold")]:
        tree(x, y, p[leaf], p["wood"], .75)
    # Canada Place sails on a pier
    cube("Pier", (-4.3, 2.75, .14), (3.4, 1.3, .24), p["cream"], bevel=.03)
    for i, height in enumerate([1.0, 1.35, 1.6, 1.35, 1.0]):
        prism("Canada Place sail", [(-.42, 0), (.42, 0), (0, height)], 1.0, (-5.4 + i * .54, 2.75, .26), p["sail"])
    cube("Pier glow", (-4.3, 2.12, .2), (3.2, .04, .12), p["lit"])
    # Seaplane on the water
    px, py = 1.2, 2.7
    cyl("Seaplane fuselage", (px, py, .5), .12, 1.2, p["white"], 12, rotation=(0, math.pi / 2, 0))
    sphere("Seaplane nose", (px - .62, py, .5), (.13, .12, .12), p["white"])
    cube("Seaplane stripe", (px, py - .115, .5), (1.2, .01, .06), p["red_bright"])
    cube("Seaplane wing", (px - .1, py, .7), (.4, 1.7, .04), p["white"], bevel=.01)
    prism("Seaplane tail", [(0, 0), (.3, 0), (.05, .35)], .03, (px + .5, py, .56), p["red_bright"])
    for dy in (-.45, .45):
        cyl("Seaplane float", (px - .05, py + dy, .16), .06, 1.0, p["white"], 8, rotation=(0, math.pi / 2, 0))
        cube("Float strut", (px - .05, py + dy, .33), (.04, .04, .3), p["grey"])
    cube("Seaplane propeller", (px - .75, py, .5), (.03, .04, .6), p["dark"])
    # Inukshuk on the seawall
    ix, iy = -.1, 1.45
    cube("Inukshuk stone", (ix - .15, iy, .18), (.2, .22, .36), p["granite"], bevel=.03)
    cube("Inukshuk stone", (ix + .15, iy, .18), (.2, .22, .36), p["granite"], bevel=.03)
    cube("Inukshuk stone", (ix, iy, .5), (.4, .24, .24), p["granite"], bevel=.03)
    cube("Inukshuk arms", (ix, iy, .72), (.95, .2, .14), p["granite"], bevel=.03)
    cube("Inukshuk stone", (ix, iy, .95), (.2, .2, .3), p["granite"], bevel=.03)
    cube("Inukshuk head", (ix, iy, 1.15), (.18, .18, .15), p["granite"], bevel=.03)
    # Trees, lamps, benches
    conifer(-5.5, -.6, p, 1.0)
    conifer(-5.9, -2.0, p, .8)
    for x in (-4.4, 4.4):
        lamp(x, -3.6, p)
    for x in (-2.4, 2.4):
        bench(x, -4.4, p)

    # CCI Learning (story object): course laptop, books, mortarboard
    cci = group("CCILearning", (-3.1, -1.3, 0))
    cube("CCI table", (0, 0, .5), (1.2, .75, .08), p["white"], cci, .02)
    for dx in (-.5, .5):
        for dy in (-.28, .28):
            cube("CCI table leg", (dx, dy, .25), (.07, .07, .5), p["dark"], cci)
    cube("Course laptop base", (-.1, -.05, .55), (.55, .38, .03), p["grey"], cci, .01)
    lap = cube("Course laptop screen", (-.1, .12, .74), (.55, .03, .36), p["dark"], cci)
    lap.rotation_euler[0] = math.radians(-12)
    face = cube("Course display", (-.1, .098, .74), (.5, .01, .31), p["screen"], cci)
    face.rotation_euler[0] = math.radians(-12)
    for name, loc, size, mat in [("Video panel", (-.1, .088, .79), (.34, .012, .17), p["dark"]), ("Progress bar", (-.1, .088, .64), (.4, .012, .025), p["code_white"]), ("Progress fill", (-.2, .087, .64), (.2, .012, .025), p["code_pink"])]:
        piece = cube(name, loc, size, mat, cci)
        piece.rotation_euler[0] = math.radians(-12)
    prism("Play icon", [(-.05, -.06), (-.05, .06), (.07, 0)], .012, (-.1, .085, .79), p["code_white"], cci).rotation_euler[0] = math.radians(-12)
    for i, mat in enumerate([p["blue"], p["red_bright"], p["yellow"]]):
        cube("Course book", (.45, .1, .56 + i * .07), (.4 - i * .03, .28, .06), mat, cci, .01)
    cube("Cap board", (-.45, -.18, .64), (.34, .34, .03), p["dark"], cci).rotation_euler[2] = math.radians(45)
    cube("Cap base", (-.45, -.18, .57), (.2, .2, .1), p["dark"], cci, .02)
    beam("Cap tassel", (-.45, -.18, .64), (-.25, -.18, .56), .012, p["yellow"], cci)
    cube("CCI plaque", (0, -.4, .35), (.55, .04, .22), p["dark"], cci)
    label("CCI", (0, -.425, .35), .14, p["white"], cci)

    # EY innovation (story object): bulb, growth bars, chip
    ey = group("EYInnovation", (0, -1.1, 0))
    cube("EY table", (0, 0, .5), (1.2, .75, .08), p["white"], ey, .02)
    for dx in (-.5, .5):
        for dy in (-.28, .28):
            cube("EY table leg", (dx, dy, .25), (.07, .07, .5), p["dark"], ey)
    for i, height in enumerate([.12, .2, .3, .42, .56]):
        cube("Growth bar", (-.4 + i * .17, .12, .54 + height / 2), (.13, .13, height), p["ey_yellow"] if i >= 2 else p["grey"], ey, .01)
    sphere("Idea bulb", (.38, -.05, .93), (.18, .18, .21), p["bulb"], ey)
    cyl("Bulb neck", (.38, -.05, .74), .07, .1, p["grey"], 10, ey)
    cyl("Bulb base", (.38, -.05, .66), .05, .06, p["dark"], 10, ey)
    for ang in range(0, 360, 60):
        a = math.radians(ang)
        beam("Idea ray", (.38 + math.cos(a) * .27, -.05, .93 + math.sin(a) * .3), (.38 + math.cos(a) * .36, -.05, .93 + math.sin(a) * .4), .012, p["ey_yellow"], ey)
    cube("AI chip", (-.35, -.2, .56), (.24, .24, .03), p["dark"], ey, .01)
    cube("AI chip core", (-.35, -.2, .58), (.12, .12, .01), p["code_green"], ey)
    for k in range(4):
        for side in (-1, 1):
            cube("Chip pin", (-.35 + side * .14, -.2 - .09 + k * .06, .56), (.04, .02, .01), p["yellow"], ey)
    cube("EY plaque", (0, -.4, .35), (.5, .04, .22), p["dark"], ey)
    label("EY", (0, -.425, .35), .14, p["ey_yellow"], ey)

    # Electronic Arts (story object): monitor showing a game analytics dashboard, keyboard and mouse
    ea = group("EAGaming", (3.1, -1.3, 0))
    cube("EA desk top", (0, 0, .72), (1.5, .8, .08), p["white"], ea, .02)
    for dx in (-.65, .65):
        for dy in (-.32, .32):
            cube("EA desk leg", (dx, dy, .36), (.07, .07, .72), p["dark"], ea)
    cube("Monitor stand", (0, .22, .85), (.08, .08, .2), p["dark"], ea)
    cube("Monitor base", (0, .2, .77), (.38, .22, .03), p["dark"], ea)
    cube("Monitor frame", (0, .25, 1.22), (1.1, .05, .66), p["dark"], ea, .02)
    cube("Monitor screen", (0, .22, 1.22), (1.02, .02, .58), p["screen"], ea)
    for i, height in enumerate([.12, .2, .16, .3, .25, .38]):
        cube("Dashboard bar", (-.4 + i * .1, .205, 1.02 + height / 2), (.07, .01, height), p["code_white"] if i % 2 else p["code_pink"], ea)
    line_z = [.0, .08, .02, .15, .12, .22]
    for i in range(5):
        beam("Dashboard line", (.08 + i * .09, .205, 1.16 + line_z[i]), (.08 + (i + 1) * .09, .205, 1.16 + line_z[i + 1]), .009, p["code_yellow"], ea)
    cube("Dashboard header", (-.1, .205, 1.45), (.7, .01, .05), p["code_white"], ea)
    cube("Dashboard tile", (.32, .205, 1.0), (.2, .01, .18), p["code_green"], ea)
    cube("Keyboard", (0, -.2, .78), (.66, .22, .03), p["dark"], ea, .01)
    for i in range(3):
        cube("Key row", (0, -.26 + i * .06, .797), (.6, .012, .006), p["grey"], ea)
    cube("Space bar", (0, -.28, .8), (.28, .02, .008), p["grey"], ea)
    sphere("Mouse", (.5, -.18, .79), (.06, .09, .03), p["white"], ea)
    cube("Mouse pad", (.5, -.18, .762), (.28, .28, .008), p["red_bright"], ea)
    cyl("Mug", (-.6, -.1, .82), .07, .1, p["white"], 12, ea)
    cube("Mug handle", (-.52, -.1, .82), (.03, .02, .06), p["white"], ea)
    cube("EA plaque", (0, -.4, .35), (.5, .04, .22), p["dark"], ea)
    label("EA", (0, -.425, .35), .14, p["white"], ea)


SCENES = [("tokyo", tokyo), ("maryland", maryland), ("lincoln", lincoln), ("vancouver", vancouver)]
only = [arg for arg in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else []
for name, build in SCENES:
    if only and name not in only:
        continue
    reset_scene()
    build(palette())
    merge_static()
    bpy.ops.wm.save_as_mainfile(filepath=str(output / f"{name}.blend"))
    bpy.ops.export_scene.gltf(filepath=str(output / f"{name}.glb"), export_format="GLB", export_texcoords=False, export_meshopt_compression_enable=True)
    print(f"Created {name} scene")
