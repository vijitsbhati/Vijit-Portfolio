"""Build the journey globe in Blender and export globe.glb.

Run after create_scene.py (it borrows the jersey bird) and create_globe_data.py (land dots):
  Blender --background --factory-startup --python journey-3d/create_globe.py
Then: npm run build:journey-3d

Objects the page looks for by name:
  Globe_Body, Land_Dots, Graticule, Pin_0..4 (each with PinCore_n and PinRing_n), LiverBird, WingLeft, WingRight.
Coordinates: Blender Z is north, so a point at latitude phi and longitude lambda is
  (cos(phi) sin(lambda), -cos(phi) cos(lambda), sin(phi)),
which the glTF exporter turns into (x, y, z) = (cos(phi) sin(lambda), sin(phi), cos(phi) cos(lambda)).
"""
from pathlib import Path
import json
import math
import bmesh
import bpy
from mathutils import Vector

output = Path(__file__).resolve().parent

# Patiala (Thapar), Tokyo, Maryland, Lincoln, Vancouver
STOPS = [(30.36, 76.36), (35.68, 139.69), (38.99, -76.94), (40.81, -96.7), (49.28, -123.12)]
BODY_RADIUS = 0.992
DOT_RADIUS = 0.0052
DOT_HEIGHT = 0.003


def to_vec(lat, lon, radius=1.0):
    phi, lam = math.radians(lat), math.radians(lon)
    return Vector((math.cos(phi) * math.sin(lam), -math.cos(phi) * math.cos(lam), math.sin(phi))) * radius


def material(name, color, emit=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.7
    if emit:
        shader.inputs["Emission Color"].default_value = (*color, 1)
        shader.inputs["Emission Strength"].default_value = emit
    return mat


def link_mesh(name, bm, mat, parent=None):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


def keep_bird_only():
    bpy.ops.wm.open_mainfile(filepath=str(output / "thapar-detailed.blend"))
    bpy.context.preferences.filepaths.save_version = 0
    bird = bpy.data.objects["LiverBird"]
    keep = {bird, *bird.children_recursive}
    for obj in list(bpy.data.objects):
        if obj not in keep:
            bpy.data.objects.remove(obj, do_unlink=True)
    bird.location = (0, 0, 0)
    return bird


def join_jersey_shards():
    """About a hundred shard cubes become one mesh, so the bird stays cheap to draw."""
    shards = [o for o in bpy.data.objects if o.name.startswith("Jersey shard")]
    if len(shards) < 2:
        return
    bpy.ops.object.select_all(action="DESELECT")
    for obj in shards:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = shards[0]
    bpy.ops.object.join()
    bpy.context.view_layer.objects.active.name = "Jersey pattern"


def build_body():
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=BODY_RADIUS, location=(0, 0, 0))
    body = bpy.context.object
    body.name = "Globe_Body"
    bpy.ops.object.shade_smooth()
    body.data.materials.append(material("Globe body", (0.09, 0.09, 0.12)))
    return body


def build_land():
    """Every land dot is a small six-sided dome that sits on the surface and points outward."""
    dots = json.loads((output / "land-dots.json").read_text())
    bm = bmesh.new()
    for i in range(0, len(dots), 2):
        normal = to_vec(dots[i], dots[i + 1]).normalized()
        reference = Vector((0, 0, 1)) if abs(normal.z) < 0.99 else Vector((1, 0, 0))
        u = reference.cross(normal).normalized()
        v = normal.cross(u)
        ring = [bm.verts.new(normal + (u * math.cos(a) + v * math.sin(a)) * DOT_RADIUS) for a in (k * math.tau / 6 for k in range(6))]
        apex = bm.verts.new(normal * (1 + DOT_HEIGHT))
        for k in range(6):
            face = bm.faces.new((apex, ring[k], ring[(k + 1) % 6]))
            face.smooth = True  # shared vertices keep the file small; the page does not light the dots
            face.normal_update()
            if face.normal.dot(normal) < 0:
                face.normal_flip()
    return link_mesh("Land_Dots", bm, material("Land dots", (0.72, 0.73, 0.8), emit=0.4))


def add_tube(bm, points, radius, sides=4):
    rings = []
    for i, point in enumerate(points):
        tangent = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        normal = point.normalized()
        side = tangent.cross(normal).normalized()
        rings.append([bm.verts.new(point + (normal * math.cos(a) + side * math.sin(a)) * radius) for a in (k * math.tau / sides for k in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            face = bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
            face.smooth = True


def build_graticule():
    bm = bmesh.new()
    steps = 96
    for lat in range(-60, 61, 30):
        add_tube(bm, [to_vec(lat, -180 + 360 * i / steps, 0.996) for i in range(steps + 1)], 0.0022)
    for lon in range(-180, 180, 30):
        add_tube(bm, [to_vec(-85 + 170 * i / steps, lon, 0.996) for i in range(steps + 1)], 0.0022)
    return link_mesh("Graticule", bm, material("Graticule", (1, 1, 1)))


def build_pins():
    for index, (lat, lon) in enumerate(STOPS):
        normal = to_vec(lat, lon).normalized()
        pin = bpy.data.objects.new(f"Pin_{index}", None)
        bpy.context.collection.objects.link(pin)
        pin.location = normal * 1.003
        pin.rotation_mode = "QUATERNION"
        pin.rotation_quaternion = normal.to_track_quat("Z", "Y")

        core = bmesh.new()
        bmesh.ops.create_circle(core, cap_ends=True, cap_tris=True, segments=24, radius=0.02)
        link_mesh(f"PinCore_{index}", core, material(f"Pin core {index}", (1, 0.37, 0.62), emit=1.0), pin)

        ring = bmesh.new()
        inner, outer, segments = 0.032, 0.04, 40
        verts = [(ring.verts.new((math.cos(a) * inner, math.sin(a) * inner, 0)), ring.verts.new((math.cos(a) * outer, math.sin(a) * outer, 0)))
                 for a in (k * math.tau / segments for k in range(segments))]
        for k in range(segments):
            (i0, o0), (i1, o1) = verts[k], verts[(k + 1) % segments]
            ring.faces.new((i0, o0, o1, i1))
        link_mesh(f"PinRing_{index}", ring, material(f"Pin ring {index}", (1, 0.37, 0.62), emit=1.0), pin)


bird = keep_bird_only()
join_jersey_shards()
build_body()
build_land()
build_graticule()
build_pins()

bpy.ops.wm.save_as_mainfile(filepath=str(output / "globe.blend"))
bpy.ops.export_scene.gltf(filepath=str(output / "globe.glb"), export_format="GLB", export_texcoords=False, export_meshopt_compression_enable=True)
print("Created globe scene")
