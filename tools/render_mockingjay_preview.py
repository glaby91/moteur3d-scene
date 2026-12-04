"""Render a Blender maquette from the authored mockingjay scene geometry.

This is a design preview, not a WARP-engine capture. It renders the exact
master-derived relief, scene placements, curtain-wall grid, inlays and cables.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def parse_args():
    import sys
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    return parser.parse_args(argv)


def principled(name, color, metallic=0.0, roughness=0.5, transmission=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    return mat


def emissive(name, color, strength):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    mat.node_tree.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def mesh_object(name, doc, material, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(doc["vertices"], [], doc["faces"])
    mesh.update()
    if doc.get("uv") and len(doc["uv"]) == len(mesh.vertices):
        layer = mesh.uv_layers.new(name="UVMap")
        for loop in mesh.loops:
            layer.data[loop.index].uv = doc["uv"][loop.vertex_index]
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    for face in mesh.polygons:
        face.use_smooth = smooth
    return obj


def box(name, pos, size, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    return obj


def add_box_instances(root, material_map):
    instances = load(root / "instances/v442-corrections.json")["instances"]
    selected = 0
    for item in instances:
        x, y, z = item.get("position", [0, 0, 0])
        if abs(x) > 10.1 or not 4.7 <= y <= 19.2 or not -4.5 <= z <= -3.5:
            continue
        if item.get("geometry") != "unit_box":
            continue
        material = item.get("material")
        if material not in material_map:
            continue
        # Show the existing exterior curtain-wall glass and its full steel grid.
        if material == "prp_window_glass" or material == "v8_mullion_dark_steel":
            box(item["id"], item["position"], item["size"], material_map[material])
            selected += 1
    if selected < 90:
        raise ValueError(f"Only {selected} curtain-wall pieces were selected for the maquette")


def add_room_backdrop():
    wall = principled("Neutral interior behind the clear curtain wall", (0.055, 0.085, 0.11), 0.18, 0.55)
    box("Interior gallery behind glass", [0, 11.5, -5.15], [25.0, 18.5, 0.25], wall)
    floor = principled("Interior floor", (0.12, 0.14, 0.15), 0.12, 0.65)
    box("Interior upper floor edge", [0, 8.9, -4.85], [24.0, 0.16, 1.3], floor)
    box("Interior upper floor edge 2", [0, 13.1, -4.85], [24.0, 0.16, 1.3], floor)


def setup_camera(scene):
    data = bpy.data.cameras.new("Mockingjay design preview camera")
    camera = bpy.data.objects.new("Mockingjay design preview camera", data)
    bpy.context.collection.objects.link(camera)
    camera.location = (4.5, 11.8, 24.5)
    target = Vector((0, 11.8, -3.85))
    forward = (target - camera.location).normalized()
    up_ref = Vector((0, 1, 0))
    right = forward.cross(up_ref).normalized()
    up = right.cross(forward).normalized()
    camera.rotation_euler = Matrix((right, up, -forward)).transposed().to_euler()
    data.type = "ORTHO"
    data.ortho_scale = 27.5
    data.lens = 48
    scene.camera = camera


def add_light(name, typ, location, energy, color, size=1.0, target=None):
    data = bpy.data.lights.new(name, type=typ)
    data.energy = energy
    data.color = color
    if typ == "AREA":
        data.shape = "DISK"
        data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    if target is not None:
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj


def render_one(scene, output, night=False):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if night:
        scene.world.color = (0.006, 0.012, 0.028)
        bg.inputs["Color"].default_value = (0.006, 0.012, 0.028, 1)
        bg.inputs["Strength"].default_value = 0.22
        add_light("Night warm architectural wash", "AREA", (-4.0, 17.0, 9.0), 950, (1.0, 0.67, 0.38), 8,
                  target=(0, 12, -3.1))
        add_light("Night cool glass fill", "AREA", (9.0, 10.0, 5.0), 600, (0.26, 0.48, 0.82), 10,
                  target=(0, 12, -3.8))
        scene.use_nodes = True
        nodes = scene.node_tree.nodes
        nodes.clear()
        render = nodes.new("CompositorNodeRLayers")
        glare = nodes.new("CompositorNodeGlare")
        glare.glare_type = "FOG_GLOW"
        glare.threshold = 1.2
        glare.quality = "HIGH"
        glare.size = 7
        comp = nodes.new("CompositorNodeComposite")
        scene.node_tree.links.new(render.outputs["Image"], glare.inputs["Image"])
        scene.node_tree.links.new(glare.outputs["Image"], comp.inputs["Image"])
    else:
        bg.inputs["Color"].default_value = (0.46, 0.59, 0.72, 1)
        bg.inputs["Strength"].default_value = 0.4
        add_light("Day sun", "SUN", (0, 12, 0), 2.4, (1.0, 0.89, 0.74), 1,
                  target=(-8, 18, -4))
        add_light("Day facade fill", "AREA", (-10, 19, 16), 1800, (0.82, 0.9, 1.0), 12,
                  target=(0, 11.5, -3.1))
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)


def main():
    args = parse_args()
    scene_path = args.scene.resolve()
    root = scene_path.parent
    scene_revision = load(scene_path).get("revision", "V17")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        pass
    scene = bpy.context.scene

    bronze = principled("Master satin bronze", (0.46, 0.30, 0.105), 0.84, 0.3)
    texture_file = root / "textures/v17.645-mockingjay-basecolor.jpg"
    if texture_file.is_file():
        image = bpy.data.images.load(str(texture_file), check_existing=True)
        texture = bronze.node_tree.nodes.new("ShaderNodeTexImage")
        texture.image = image
        bronze.node_tree.links.new(texture.outputs["Color"], bronze.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    steel = principled("Dark architectural steel", (0.07, 0.095, 0.115), 0.84, 0.29)
    glass = principled("Clear blue-grey facade glass", (0.32, 0.55, 0.70), 0.18, 0.12, 0.58)
    concrete = principled("Existing facade concrete edges", (0.20, 0.22, 0.23), 0.16, 0.48)
    material_map = {"prp_window_glass": glass, "v8_mullion_dark_steel": steel}

    geometry = load(root / "geometry/v17_645-mockingjay.json")["meshes"]
    objects_by_id = {m["id"]: m for m in geometry}
    bird = mesh_object(f"Geai moqueur maître — {scene_revision}", objects_by_id["v645_mockingjay_relief"], bronze, smooth=True)
    materials = load(root / "materials/v17_645-mockingjay.json").get("materials", [])
    material_by_id = {m["id"]: m for m in materials}
    led_meshes = [m for m in geometry if m["id"].startswith(("v647_mockingjay_led", "v648_mockingjay_led"))]
    for led in led_meshes:
        instance_material = next((i["material"] for i in load(root / "instances/v17_645-mockingjay.json")["instances"]
                                  if i.get("geometry") == led["id"]), None)
        record = material_by_id.get(instance_material, {})
        emission = record.get("emission", {})
        led_color = tuple(emission.get("color", [1.0, 0.88, 0.67]))
        led_strength = float(emission.get("intensity", 5.0))
        led_material = emissive(f"LED {led['id']}", led_color, led_strength)
        mesh_object(f"Inlays from master-relief paths — {led['id']}", led, led_material, smooth=True)
    mesh_object("Suspente acier gauche", objects_by_id["v647_mockingjay_suspension_left"], steel)
    mesh_object("Suspente acier droite", objects_by_id["v647_mockingjay_suspension_right"], steel)
    add_box_instances(root, material_map)
    add_room_backdrop()

    instances = load(root / "instances/v17_645-mockingjay.json")["instances"]
    for item in instances:
        if item.get("id", "").startswith("v647_mockingjay_transom_bracket"):
            box(item["id"], item["position"], item["size"], steel)
        elif item.get("id", "").startswith("v647_mockingjay_ring_clamp"):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1, location=item["position"])
            obj = bpy.context.object
            obj.name = item["id"]
            obj.scale = [s / 2 for s in item["size"]]
            obj.data.materials.append(bronze)
            for poly in obj.data.polygons:
                poly.use_smooth = True

    frame = principled("Dark navy presentation background", (0.018, 0.028, 0.046), 0.08, 0.6)
    box("Presentation plinth", [0, 4.4, -5.25], [22.0, 0.35, 3.0], concrete)
    add_light("Front softbox", "AREA", (2.0, 15.0, 12.0), 1250, (1.0, 0.79, 0.53), 10,
              target=(0, 12, -3.0))
    add_light("Background rim", "AREA", (-11, 13, -1.5), 500, (0.23, 0.49, 0.78), 9,
              target=(0, 12, -4.0))
    setup_camera(scene)
    scene.render.image_settings.color_mode = "RGBA"
    render_one(scene, args.out_dir / f"{scene_revision}-maquette-jour.png", night=False)
    # Drop daytime lights before adding the night lighting to keep the two
    # images independent and the night contrast controlled.
    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)
    render_one(scene, args.out_dir / f"{scene_revision}-simulation-nuit.png", night=True)
    print("Rendered maquette from", scene_path)
    print("Bird triangles:", len(bird.data.polygons), "LED lens meshes:",
          [(m["id"], len(m["faces"])) for m in led_meshes])


if __name__ == "__main__":
    main()
