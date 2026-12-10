"""Helpers shared by the Blender scene scripts."""
import bpy


def merge_static():
    """Join top-level meshes that share a material so each scene needs few draw calls.

    Objects with a parent (the bird and the interactive story groups) keep their hierarchy.
    """
    view = bpy.context.view_layer
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.parent is None]
    if not meshes:
        return
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    view.objects.active = meshes[0]
    bpy.ops.object.convert(target="MESH")

    by_material = {}
    for obj in meshes:
        key = obj.material_slots[0].material.name if obj.material_slots else "None"
        by_material.setdefault(key, []).append(obj)
    for key, items in by_material.items():
        bpy.ops.object.select_all(action="DESELECT")
        for obj in items:
            obj.select_set(True)
        view.objects.active = items[0]
        if len(items) > 1:
            bpy.ops.object.join()
        view.objects.active.name = f"Static {key}"
