#!/usr/bin/env python3
"""Recompose HYDRA as a two-level energy palace and retain all source assets."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector


MACHINE_FLOOR = 1.5
CABLE_FLOOR = 8.5
EXPECTED_ASSETS = 45

# The old five elevations were a staging layout. R4 lays the 45 assets out on
# a single broad machine floor and a separate upper cable/service gallery.
PLACEMENTS = {
    'ARC-WALL-001': (0.0, 22.75, 'machine'),
    'ARC-FLOOR-001': (-4.2, -30.4, 'machine'),
    'ARC-DOOR-001': (0.0, -23.8, 'machine'),
    'ARC-STAIR-001': (-39.0, 13.0, 'machine'),
    'ARC-ARCH-001': (0.0, -23.45, 'machine'),
    'CLG-PUMP-001': (-29.0, -12.0, 'machine'),
    'CLG-VALVE-001': (-20.0, -12.0, 'machine'),
    'CLG-TANK-001': (-33.0, -12.0, 'machine'),
    'CLG-HX-001': (-24.5, -12.0, 'machine'),
    'CLG-TEE-001': (-30.0, -7.0, 'machine'),
    'CLG-RED-001': (-27.0, -7.0, 'machine'),
    'CLG-SUPPORT-001': (-24.0, -7.0, 'machine'),
    'PWR-CAB-001': (36.0, -14.0, 'cable'),
    'PWR-TRAY-001': (34.0, 15.0, 'cable'),
    'PWR-ISO-001': (40.0, -14.0, 'cable'),
    'CTL-CONSOLE-001': (0.0, -18.0, 'machine'),
    'CTL-JBOX-001': (39.0, 18.5, 'cable'),
    'BIO-PLANTER-001': (39.0, -33.0, 'machine'),
    'BIO-FILTER-001': (34.0, 1.0, 'machine'),
    'FUR-TABLE-001': (5.0, -20.0, 'machine'),
    'FUR-CHAIR-001': (5.0, -18.6, 'machine'),
    'VENT-GRILLE-001': (42.0, 15.0, 'cable'),
    'VENT-DUCT-001': (34.0, 15.0, 'cable'),
    'SEC-SAS-001': (-42.0, -14.0, 'machine'),
    'DEC-MOSAIC-001': (0.0, -25.22, 'machine'),
    'AET-CORE-001': (0.0, 0.0, 'machine'),
    'AET-CONV-001': (4.8, 0.0, 'machine'),
    'BIO-PLANT-001': (-40.0, -33.0, 'machine'),
    'ARC-LIFT-001': (-41.0, 0.0, 'machine'),
    'ARC-RAIL-001': (8.0, 0.0, 'machine'),
    'CLG-001': (-34.0, -7.0, 'machine'),
    'PIPE-ELBOW-001': (-21.0, -7.0, 'machine'),
    'ARC-COLUMN-001': (39.0, -3.0, 'machine'),
    'FUR-BENCH-001': (31.0, -34.0, 'machine'),
    'CTL-BUTTON-001': (0.45, -18.0, 'machine'),
    'CTL-GAUGE-001': (-0.45, -18.0, 'machine'),
    'MEC-ROTOR-001': (-32.0, 9.0, 'machine'),
    'PC-01': (-18.0, 0.0, 'machine'),
    'PC-02': (-9.0, -18.0, 'machine'),
    'PC-03': (11.0, -18.0, 'machine'),
    'PC-04': (23.0, 0.0, 'machine'),
    'PC-05': (11.0, 18.0, 'machine'),
    'PC-06': (-9.0, 18.0, 'machine'),
    'CSE-LUMINA-C01': (-16.0, -38.0, 'machine'),
    'CSE-LUMINA-P01': (16.0, -38.0, 'machine'),
}

UPPER_CABLE_ASSETS = {
    name for name, (_, _, level) in PLACEMENTS.items() if level == 'cable'
}


def link_to(obj, collection):
    for existing in list(obj.users_collection):
        existing.objects.unlink(obj)
    collection.objects.link(obj)


def stage(message):
    print('R4_STAGE', message, flush=True)


def material(name, color, metallic=0.0, roughness=0.45, emission=None, strength=0.0,
             transmission=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1.0)
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = roughness
    if emission:
        key = 'Emission Color' if 'Emission Color' in shader.inputs else 'Emission'
        shader.inputs[key].default_value = (*emission, 1.0)
        shader.inputs['Emission Strength'].default_value = strength
    if 'Transmission Weight' in shader.inputs:
        shader.inputs['Transmission Weight'].default_value = transmission
    return mat


def box(name, location, dimensions, mat, collection, bevel=0.0):
    hx,hy,hz=(float(v)*.5 for v in dimensions)
    verts=((-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),
           (-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz))
    faces=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    mesh=bpy.data.meshes.new(name+' | mesh')
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(mat)
    obj=bpy.data.objects.new(name,mesh)
    obj.location=location
    if bevel:
        mod = obj.modifiers.new('R4 eased cast edges', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new('R4 weighted normals', 'WEIGHTED_NORMAL')
    link_to(obj, collection)
    return obj


def curve(name, points, mat, radius, collection, resolution=3):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.resolution_u = 1
    data.bevel_depth = radius
    data.bevel_resolution = resolution
    data.use_fill_caps = True
    spline = data.splines.new('POLY')
    spline.points.add(len(points)-1)
    for point, co in zip(spline.points, points):
        point.co = (*co, 1.0)
    data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    return obj


def cylinder(name, location, radius, depth, mat, collection, rotation=(0, 0, 0), vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    link_to(obj, collection)
    return obj


def torus(name, location, major, minor, mat, collection, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=10,
                                     major_radius=major, minor_radius=minor,
                                     location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    link_to(obj, collection)
    return obj


def sphere(name, location, scale, mat, collection):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    link_to(obj, collection)
    return obj


def label(name, body, location, size, mat, collection, facing='front'):
    data = bpy.data.curves.new(name, 'FONT')
    data.body = body
    data.size = size
    data.extrude = 0.002
    data.bevel_depth = 0.0007
    data.align_x = 'CENTER'
    obj = bpy.data.objects.new(name, data)
    obj.location = location
    if facing == 'front':
        obj.rotation_euler = (math.pi/2, 0, 0)
    elif facing == 'top':
        obj.rotation_euler = (0, 0, 0)
    data.materials.append(mat)
    collection.objects.link(obj)
    return obj


def group(name, parent):
    coll = bpy.data.collections.new(name)
    parent.children.link(coll)
    return coll


def add_star(name, center, outer, inner, depth, front_mat, side_mat, collection):
    x0, y0, z0 = center
    verts = []
    for y in (y0-depth/2, y0+depth/2):
        for i in range(10):
            angle = math.pi/2 + i*math.pi/5
            r = outer if i % 2 == 0 else inner
            verts.append((x0+math.cos(angle)*r, y, z0+math.sin(angle)*r))
    faces = []
    faces.append(tuple(range(9, -1, -1)))
    faces.append(tuple(range(10, 20)))
    for i in range(10):
        j = (i+1) % 10
        faces.append((i, j, j+10, i+10))
    mesh = bpy.data.meshes.new(name+' | mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(front_mat)
    mesh.materials.append(side_mat)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    for poly in mesh.polygons:
        poly.material_index = 0 if poly.index < 2 else 1
    bevel = obj.modifiers.new('R4 bronze star edge', 'BEVEL')
    bevel.width = .05
    bevel.segments = 2
    obj.modifiers.new('R4 star normals', 'WEIGHTED_NORMAL')
    return obj


def clear_r3_non_assets(scene):
    asset_cols = [c for c in bpy.data.collections if c.name.startswith('ASSET | ')]
    if len(asset_cols) != EXPECTED_ASSETS:
        raise RuntimeError(f'Expected {EXPECTED_ASSETS} asset collections, found {len(asset_cols)}')
    asset_objects = set()
    for coll in asset_cols:
        asset_objects.update(coll.all_objects)
    for obj in list(bpy.data.objects):
        if obj not in asset_objects:
            bpy.data.objects.remove(obj, do_unlink=True)
    # Rebuild a clean hierarchy. Keep each reviewed asset collection intact.
    for child in list(scene.collection.children):
        scene.collection.children.unlink(child)
    scene_root = bpy.data.collections.new('HYDRA | R4 Energy Palace')
    scene.collection.children.link(scene_root)
    catalog = group('HYDRA | 45 retained source assets', scene_root)
    for coll in asset_cols:
        catalog.children.link(coll)
    for coll in list(bpy.data.collections):
        if coll not in asset_cols and coll not in {scene_root, catalog}:
            try:
                bpy.data.collections.remove(coll, do_unlink=True)
            except RuntimeError:
                pass
    return scene_root, catalog, asset_cols


def reposition_assets(manifest, asset_cols):
    by_id = {c.name.removeprefix('ASSET | '): c for c in asset_cols}
    records = {r['id']: r for r in manifest['assets']}
    if set(by_id) != set(PLACEMENTS) or set(records) != set(PLACEMENTS):
        missing = sorted(set(PLACEMENTS) ^ set(by_id))
        raise RuntimeError(f'R4 placement map must contain all 45 assets; differences={missing}')
    for asset_id, (new_x, new_y, level) in PLACEMENTS.items():
        coll = by_id[asset_id]
        record = records[asset_id]
        old_x, old_y = map(float, record['targetCenterXY'])
        old_floor = float(coll.get('floor_z', record['floorZ']))
        new_floor = CABLE_FLOOR if level == 'cable' else MACHINE_FLOOR
        delta = Vector((new_x-old_x, new_y-old_y, new_floor-old_floor))
        members = set(coll.all_objects)
        roots = [obj for obj in members if obj.parent not in members]
        for obj in roots:
            matrix = obj.matrix_world.copy()
            matrix.translation += delta
            obj.matrix_world = matrix
        coll['floor_z'] = new_floor
        coll['target_x_m'] = float(new_x)
        coll['target_y_m'] = float(new_y)
        coll['r4_level'] = 'upper_cable_gallery' if level == 'cable' else 'machine_hall'
        coll['z_offset_m'] = float(coll.get('z_offset_m', 0.0))
    bpy.context.view_layer.update()


def build_architecture(scene_root, materials):
    scene=bpy.context.scene
    concrete, concrete_light, stone, bronze, red, glass, dark, ivory, cyan, gold, green, steel = materials
    shell = group('R4 | Monumental HYDRA shell', scene_root)
    structure = group('R4 | Internal concrete frame', scene_root)
    machine = group('R4 | Machine hall floor and process detail', scene_root)
    gallery = group('R4 | Upper cable gallery and distribution', scene_root)
    plaza = group('R4 | HYDRA entrance plaza and energy monument', scene_root)
    rig = group('R4 | Review lights and cameras', scene_root)

    # The long low wings and raised central block recover the silhouette of
    # the original Palace of Culture reference while functioning as HYDRA.
    # A continuous site plane stops the palace reading as a floating model.
    box('R4 site ground | dark granite apron', (0, -22, -.30), (180, 190, .45), stone, plaza, .18)
    box('R4 machine hall foundation plinth', (0, 0, .72), (92, 48, 1.56), stone, structure, .26)
    box('R4 machine level datum floor', (0, 0, MACHINE_FLOOR-.11), (88, 44, .20), concrete_light, structure, .12)
    # The upper deck is one continuous ring plus a central service bridge.
    deck_z = CABLE_FLOOR-.30
    box('R4 cable gallery deck | south run', (0, -18.2, deck_z), (82, 6.8, .60), stone, gallery, .12)
    box('R4 cable gallery deck | north run', (0, 18.2, deck_z), (82, 6.8, .60), stone, gallery, .12)
    box('R4 cable gallery deck | west run', (-37.6, 0, deck_z), (6.8, 30, .60), stone, gallery, .12)
    box('R4 cable gallery deck | east run', (37.6, 0, deck_z), (6.8, 30, .60), stone, gallery, .12)
    box('R4 cable gallery deck | central crossing bridge', (0, 0, deck_z), (4.2, 30, .60), stone, gallery, .12)
    # Upper gallery labels are visible in section views and keep the function explicit.
    label('R4 cable-gallery title', 'HYDRA  /  CABLE GALLERY', (0, 17.5, CABLE_FLOOR+.18), .72, ivory, gallery, 'top')
    label('R4 machine-hall title', 'HYDRA  /  PHOTON CONVERSION HALL', (0, -20.5, MACHINE_FLOOR+.04), .60, gold, machine, 'top')

    # Tall central nave: double-height machine volume, monumental front tower,
    # and lower side wings. The only walkable elevations are 1.5 m and 8.5 m.
    box('R4 central hall roof slab', (0, 0, 18.05), (58, 48, .85), concrete, shell, .18)
    box('R4 west wing roof slab', (-35.3, 0, 12.2), (25.4, 48, .72), concrete, shell, .15)
    box('R4 east wing roof slab', (35.3, 0, 12.2), (25.4, 48, .72), concrete, shell, .15)
    box('R4 west wing solid end wall', (-47.35, 0, 6.8), (.9, 48, 11.8), concrete, shell, .16)
    box('R4 east wing solid end wall', (47.35, 0, 6.8), (.9, 48, 11.8), concrete, shell, .16)
    box('R4 rear nave wall', (0, 23.65, 9.7), (94, .9, 16.4), concrete, shell, .16)
    box('R4 central HYDRA tower front header', (0, -24.05, 16.5), (24.5, 1.25, 11.8), concrete, shell, .16)
    box('R4 front wing base band', (0, -24.05, 2.45), (94, 1.0, 1.9), stone, shell, .12)
    box('R4 front wing upper band', (0, -24.05, 10.65), (94, 1.0, .75), bronze, shell, .10)
    # Curtain glazing, divided by deep concrete piers into broad civic bays.
    for i, x in enumerate(range(-21, 22, 3), 1):
        box(f'R4 facade central glass bay {i:02d}', (x, -24.02, 6.55), (2.76, .12, 7.25), glass, shell, .025)
        if x not in (-3, 0, 3):
            box(f'R4 facade central pier {i:02d}', (x-1.5, -24.34, 6.4), (.48, .72, 8.25), concrete_light, shell, .08)
    for side in (-1, 1):
        for row, (z, h) in enumerate(((4.25, 3.25), (8.35, 2.7)), 1):
            for bay, local_x in enumerate((16.5, 21.3, 26.1, 31.0, 35.9, 40.7), 1):
                x = side*local_x
                if abs(x) > 46:
                    continue
                box(f'R4 wing window {side} {row} {bay}', (x, -24.02, z), (3.15, .12, h), glass, shell, .025)
                box(f'R4 wing window sill {side} {row} {bay}', (x, -24.43, z-h/2), (3.45, .55, .22), stone, shell, .035)
        for x in range(26, 46, 5):
            xx = side*x
            box(f'R4 wing facade pier {side} {x}', (xx, -24.35, 6.1), (.58, .72, 8.6), concrete_light, shell, .08)
    # Tall central entrance portal: broad recessed glass doors and bronze ribs.
    box('R4 entrance portal shadow recess', (0, -24.52, 4.0), (12.2, .18, 5.2), dark, shell, .08)
    for x in (-5.1, -2.55, 0, 2.55, 5.1):
        box(f'R4 entrance glazed door leaf {x:g}', (x, -24.68, 3.95), (2.25, .08, 4.55), glass, shell, .035)
        box(f'R4 entrance bronze mullion {x:g}', (x, -24.78, 4.0), (.07, .10, 4.75), bronze, shell, .022)
    box('R4 entrance transom', (0, -24.78, 6.35), (11.8, .12, .28), gold, shell, .04)
    # Tower relief and large energy mosaic, facing the forecourt.
    box('R4 HYDRA mosaic backing', (0, -24.88, 13.55), (20.5, .42, 6.4), dark, shell, .10)
    for x in (-10.5, 10.5):
        box(f'R4 mosaic vertical bronze frame {x:+}', (x, -25.18, 13.55), (.22, .18, 6.8), bronze, shell, .05)
    for z in (10.25, 16.85):
        box(f'R4 mosaic horizontal bronze frame {z:g}', (0, -25.18, z), (21.2, .18, .22), bronze, shell, .05)
    mosaic_colors = (red, gold, ivory, cyan)
    cols, rows = 28, 8
    mosaic_verts, mosaic_faces, mosaic_indices = [], [], []
    for row in range(rows):
        z = 10.65 + row*.70
        for col in range(cols):
            x = -9.8 + col*.725
            # A controlled radial composition reads as a photon/sunburst, not a random grid.
            dx, dz = x/9.8, (z-13.45)/2.8
            r = math.hypot(dx, dz)
            angle = math.atan2(dz, dx)
            if r < .24:
                idx = 2 if (row+col)%2 else 1
            elif abs(math.sin(angle*8)) < .16 and r > .34:
                idx = 1 if col%2 else 2
            elif r < .42:
                idx = 0 if col%2 else 1
            else:
                idx = (row+col)%4
            hx, hy, hz = .33, .04, .31
            base = len(mosaic_verts)
            mosaic_verts.extend(((x-hx,-25.145-hy,z-hz),(x+hx,-25.145-hy,z-hz),
                                 (x+hx,-25.145-hy,z+hz),(x-hx,-25.145-hy,z+hz),
                                 (x-hx,-25.145+hy,z-hz),(x+hx,-25.145+hy,z-hz),
                                 (x+hx,-25.145+hy,z+hz),(x-hx,-25.145+hy,z+hz)))
            faces=((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))
            mosaic_faces.extend(tuple(base+v for v in face) for face in faces)
            mosaic_indices.extend([idx]*6)
    mosaic_mesh=bpy.data.meshes.new('R4 photon mosaic | joined tesserae')
    mosaic_mesh.from_pydata(mosaic_verts,[],mosaic_faces)
    for mat in mosaic_colors: mosaic_mesh.materials.append(mat)
    mosaic_obj=bpy.data.objects.new('R4 photon mosaic | 224 joined tesserae',mosaic_mesh)
    shell.objects.link(mosaic_obj)
    for poly,idx in zip(mosaic_mesh.polygons,mosaic_indices): poly.material_index=idx
    torus('R4 mural photon halo', (0, -25.28, 13.55), 1.05, .09, gold, shell, (math.pi/2, 0, 0))
    cylinder('R4 mural photon core', (0, -25.28, 13.55), .48, .10, ivory, shell, (math.pi/2, 0, 0), 48)
    for i in range(12):
        a = i*math.tau/12
        x1, z1 = 1.35*math.cos(a), 13.55+1.35*math.sin(a)
        x2, z2 = 2.35*math.cos(a), 13.55+2.35*math.sin(a)
        curve(f'R4 mural ray {i+1:02d}', ((x1,-25.29,z1),(x2,-25.29,z2)), gold, .045, shell, 2)
    box('R4 HYDRA rooftop sign panel',(0,-24.88,20.05),(14.6,.38,2.25),dark,shell,.08)
    box('R4 HYDRA sign upper rule',(0,-25.12,21.14),(13.7,.08,.07),gold,shell,.025)
    box('R4 HYDRA sign lower rule',(0,-25.12,18.96),(13.7,.08,.07),gold,shell,.025)
    label('R4 HYDRA facade name', 'HYDRA', (0, -25.15, 19.55), 1.85, ivory, shell)
    label('R4 facade subline', 'PHOTON CONVERSION  •  PROCESS  •  CONTROL', (0, -25.29, 9.55), .38, gold, shell)
    for side in (-1,1):
        x=side*15.3
        box(f'R4 red civic banner {side}',(x,-25.03,13.55),(3.25,.16,5.25),red,shell,.07)
        torus(f'R4 banner atom ring A {side}',(x,-25.15,13.55),.86,.075,gold,shell,(math.pi/2,0,0))
        torus(f'R4 banner atom ring B {side}',(x,-25.17,13.55),.86,.045,ivory,shell,(math.pi/2,math.pi/3,0))
        cylinder(f'R4 banner atom nucleus {side}',(x,-25.18,13.55),.18,.08,gold,shell,(math.pi/2,0,0),24)
        curve(f'R4 banner lower bar {side}',((x-1.0,-25.18,11.2),(x+1.0,-25.18,11.2)),gold,.035,shell,2)
    # Deep vertical fins distinguish the central HYDRA block from its lower wings.
    for x in (-12.3,-8.2,8.2,12.3):
        box(f'R4 tower front fin {x:+}',(x,-25.28,14.2),(.42,.55,7.2),concrete_light,shell,.07)
    stage('facade, entrance and photon mosaic built')

    # Roofline fins and stone parapets give the central block a civic silhouette.
    for x in (-27,-21,-15,15,21,27):
        box(f'R4 roofline blade {x:+}', (x, -22.0, 18.95), (.55, 1.0, 1.05), bronze, shell, .08)
    box('R4 HYDRA tower crown beam', (0, -24.1, 22.25), (25.5, 1.2, .46), stone, shell, .12)

    # Small architectural reliefs and bronze reveals break up the bare concrete
    # while keeping the original monumental, horizontal palace silhouette.
    for side in (-1, 1):
        x = side * 46.5
        box(f'R4 end-wing bronze corner reveal {side}', (x, -24.62, 6.4), (.28, .12, 8.6), bronze, shell, .04)
        for z in (3.4, 9.2):
            box(f'R4 wing façade shadow course {side} {z}', (side*35.2, -24.60, z), (22.0, .10, .12), gold, shell, .025)
    for x in (-11.6, -6.0, 6.0, 11.6):
        box(f'R4 central tower inset channel {x:+}', (x, -24.77, 19.2), (.075, .05, 2.45), gold, shell, .02)

    # Inner piers and ring beams make the machine room read as an inhabited nave.
    for x in (-41, -33, -25, 25, 33, 41):
        for y in (-20, 0, 20):
            height = 16.5 if abs(x) < 30 else 10.6
            box(f'R4 interior concrete pier {x:+} {y:+}', (x, y, MACHINE_FLOOR+height/2),
                (1.1, 1.1, height), concrete_light, structure, .12)
    for y in (-21.5, 21.5):
        box(f'R4 nave ring beam {y:+}', (0, y, 16.45), (82, 1.3, .72), concrete, structure, .12)
    # Upper gallery edge protection and warm wayfinding strips.
    for side in (-1, 1):
        x = side*34.2
        for y in range(-13, 14, 3):
            box(f'R4 gallery inner rail post {side} {y}', (x, y, CABLE_FLOOR+.60), (.11,.11,1.10), bronze, gallery, .025)
        curve(f'R4 gallery inner handrail {side}', ((x,-15,CABLE_FLOOR+1.15),(x,15,CABLE_FLOOR+1.15)), gold, .045, gallery, 2)
        for y in (-21.2, 21.2):
            curve(f'R4 gallery edge rail {side} {y:+}', ((side*40.8,y,CABLE_FLOOR+1.05),(side*34.4,y,CABLE_FLOOR+1.05)), gold, .045, gallery, 2)
    for y in (-15.2, 15.2):
        curve(f'R4 gallery south-north handrail {y:+}', ((-34.2,y,CABLE_FLOOR+1.10),(34.2,y,CABLE_FLOOR+1.10)), bronze, .04, gallery, 2)
    stage('two-level hall frame and upper gallery built')

    # Broad two-flight stair at the east side links the only two usable levels.
    stair_x = 41.0
    for flight, (y0, y1, z0, z1, x0) in enumerate(((-13.0,-2.0,MACHINE_FLOOR,CABLE_FLOOR-3.5,39.6),
                                                   (-2.0,9.0,CABLE_FLOOR-3.5,CABLE_FLOOR,42.2)), 1):
        count = 14
        step_run = (y1-y0)/count
        rise = (z1-z0)/count
        for i in range(count):
            y = y0+(i+.5)*step_run
            z = z0+(i+.5)*rise
            box(f'R4 stair flight {flight} tread {i+1:02d}', (x0,y,z), (2.3,step_run+.02,.12), stone, gallery, .035)
        for side in (-1,1):
            xx=x0+side*1.25
            curve(f'R4 stair flight {flight} rail {side}', ((xx,y0,z0+.95),(xx,y1,z1+.95)), bronze,.055,gallery,3)
            for i in range(0,count+1,2):
                yy=y0+i*step_run; zz=z0+i*rise+.48
                curve(f'R4 stair flight {flight} baluster {side} {i}', ((xx,yy,zz),(xx,yy,zz+.45)), concrete_light,.025,gallery,2)
    box('R4 stair mid landing', (40.9,-2.0,CABLE_FLOOR-3.5), (5.2,2.4,.32), stone, gallery,.08)

    # Dedicated electrical room upstairs: cabinet row, patch racks, cable trays,
    # conduit bundles and labeled branches all occupy the same cable gallery.
    for i, y in enumerate((-10.0,-6.0,-2.0,2.0,6.0), 1):
        x=37.0
        box(f'R4 high-voltage cabinet {i:02d}', (x,y,CABLE_FLOOR+1.45), (1.65,1.0,2.9), dark, gallery,.10)
        box(f'R4 high-voltage cabinet door {i:02d}', (x,y-.54,CABLE_FLOOR+1.45), (1.42,.06,2.62), bronze if i==1 else concrete_light,gallery,.035)
        box(f'R4 cabinet status display {i:02d}', (x,y-.59,CABLE_FLOOR+2.25), (.72,.04,.32), cyan,gallery,.025)
        for j in range(7):
            box(f'R4 cabinet vent {i:02d}-{j+1:02d}', (x,y-.60,CABLE_FLOOR+.68+j*.20), (.85,.03,.045), stone,gallery,.012)
    label('R4 electrical bank title','POWER DISTRIBUTION  /  P-01',(37.0,-11.0,CABLE_FLOOR+3.18),.27,ivory,gallery)
    # Four ladder trays at ceiling level, separated by function and colour.
    tray_z = 12.35
    tray_routes = [(-19.0, -34.0, 34.0, bronze), (-16.2, -34.0, 34.0, steel),
                   (16.2, -34.0, 34.0, steel), (19.0, -34.0, 34.0, bronze)]
    for idx, (y, x0, x1, mat) in enumerate(tray_routes, 1):
        box(f'R4 ladder tray floor {idx}', ((x0+x1)/2,y,tray_z), (x1-x0,.58,.12), dark,gallery,.035)
        for side in (-1,1):
            box(f'R4 ladder tray rail {idx} {side}', ((x0+x1)/2,y+side*.29,tray_z+.17), (x1-x0,.06,.33), mat,gallery,.025)
        for x in range(-32,33,4):
            box(f'R4 tray crossbar {idx} {x:+}', (x,y,tray_z+.02), (.10,.68,.07), gold,gallery,.025)
        for j, cable_mat in enumerate((steel,cyan,bronze,green,ivory), 1):
            yy = y-.19+j*.075
            curve(f'R4 visible cable bundle {idx}-{j}', ((x0,yy,tray_z+.16),(x1,yy,tray_z+.16)), cable_mat,.025,gallery,2)
    # East-west crossovers turn parallel trays into one legible distribution network.
    for idx, x in enumerate((-31.0,-15.0,0.0,15.0,31.0), 1):
        for j, mat in enumerate((steel,cyan,bronze), 1):
            y0, y1 = (-19.0,19.0)
            curve(f'R4 transverse cable branch {idx}-{j}', ((x+(j-2)*.08,y0,tray_z+.20),
                                                             (x+(j-2)*.08,y1,tray_z+.20)),
                  mat,.022,gallery,2)
    # Hangers descend from cable trays to the electrical cabinets and machine feeders.
    for i, x in enumerate(range(-32,33,8), 1):
        for y in (-19.0, 19.0):
            box(f'R4 cable tray hanger {i} {y:+}', (x,y,10.45), (.12,.12,3.8), bronze,gallery,.025)
    # Three contained risers stay against the outer wall; no loose wires descend
    # through the machine hall.
    for i,x in enumerate((-39.0,0.0,39.0),1):
        for j,mat in enumerate((steel,cyan,bronze),1):
            curve(f'R4 enclosed gallery riser {i}-{j}',((x+(j-2)*.08,20.2,12.25),
                                                         (x+(j-2)*.08,20.2,9.0)),mat,.035,gallery,2)
    for i, x in enumerate((-34,-22,0,22,34), 1):
        box(f'R4 electrical gallery location marker {i}', (x,0,CABLE_FLOOR+.018), (2.4,.045,.02), gold,gallery,.01)
    stage('upper cable room, trays and drops built')

    # Process line in the machine hall links tank, pump, exchanger and valve.
    process_mat = steel
    curve('R4 thermal-process main header', ((-35,-9.6,4.5),(-18,-9.6,4.5)),process_mat,.12,machine,3)
    curve('R4 thermal-process cyan tracer', ((-35,-9.6,4.64),(-18,-9.6,4.64)),cyan,.026,machine,2)
    for i, x in enumerate((-33,-29,-24.5,-20),1):
        curve(f'R4 process riser {i}', ((x,-12.0,2.1),(x,-9.6,4.5)),steel,.075,machine,3)
        torus(f'R4 process flange {i}', (x,-9.6,4.5), .18,.035,gold,machine,(math.pi/2,0,0))
    curve('R4 process return manifold',((-33,-6.0,2.6),(-20,-6.0,2.6)),steel,.07,machine,3)
    for i, x in enumerate((-33,-29,-24.5,-20),1):
        curve(f'R4 process return branch {i}',((x,-6.0,2.6),(x,-7.0,2.6)),steel,.045,machine,2)
    # Test cells keep the rotor and filter visually distinct without making extra floors.
    for center_x, name, width, depth in ((-32.0,'rotor',8.8,8.2),(34.0,'filter',6.6,6.6)):
        y=9.0; floor=MACHINE_FLOOR; top=7.65
        for sx in (-1,1):
            for sy in (-1,1):
                x=center_x+sx*width/2; yy=y+sy*depth/2
                box(f'R4 {name} cell frame {sx} {sy}', (x,yy,(floor+top)/2),(.14,.14,top-floor),bronze,machine,.03)
        for sy in (-1,1):
            box(f'R4 {name} cell glass {sy}',(center_x,y+sy*depth/2,(floor+top)/2),(width-.14,.035,top-floor-.25),glass,machine,.015)
        for sx in (-1,1):
            box(f'R4 {name} cell glass side {sx}',(center_x+sx*width/2,y,(floor+top)/2),(.035,depth-.14,top-floor-.25),glass,machine,.015)
        box(f'R4 {name} cell crown',(center_x,y,top),(width+.25,depth+.25,.16),stone,machine,.05)
        for sx in (-1,1):
            for sy in (-1,1):
                box(f'R4 {name} cell footing {sx} {sy}',(center_x+sx*width/2,y+sy*depth/2,floor+.14),(.42,.42,.28),gold,machine,.045)
    # Rotor drive gantry and process filter manifold.
    for x in (-35.2,-28.8):
        for y in (5.8,12.2):
            box(f'R4 rotor drive gantry post {x} {y}',(x,y,5.0),(.16,.16,6.9),steel,machine,.035)
    for y in (5.8,12.2):
        box(f'R4 rotor drive gantry crossbeam {y}',(-32.0,y,8.2),(6.7,.18,.18),gold,machine,.035)
    curve('R4 rotor upper drive shaft',((-32,9,2.8),(-32,9,7.1)),steel,.11,machine,3)
    torus('R4 rotor drive coupling',(-32,9,7.0),.55,.09,gold,machine)
    curve('R4 filter sample line',((34,9,2.4),(34,9,5.2),(38,9,5.2)),steel,.065,machine,3)
    curve('R4 filter flow tracer',((34.08,9,2.4),(34.08,9,5.2),(38,9,5.2)),cyan,.018,machine,2)

    # Large central conversion well: markings connect the core and six catalog PC modules.
    torus('R4 photon conversion outer race',(0,0,1.62),17.0,.07,gold,machine)
    torus('R4 photon conversion inner race',(0,0,1.64),7.2,.045,cyan,machine)
    # The retained AET core is now framed as a monumental HYDRA machine.
    cylinder('R4 AET containment plinth',(0,0,1.92),5.2,.62,dark,machine,vertices=96)
    torus('R4 AET lower containment ring',(0,0,2.38),4.7,.22,gold,machine)
    torus('R4 AET first field ring',(0,0,4.3),4.7,.13,steel,machine)
    torus('R4 AET photon window ring',(0,0,7.2),5.2,.16,cyan,machine)
    torus('R4 AET upper field ring',(0,0,10.5),4.7,.14,gold,machine)
    torus('R4 AET crown ring',(0,0,12.1),3.7,.18,steel,machine)
    for i in range(12):
        angle=math.tau*i/12
        x,y=4.7*math.cos(angle),4.7*math.sin(angle)
        curve(f'R4 AET containment rib {i+1:02d}',((x,y,2.35),(x,y,12.1)),gold if i%3==0 else steel,.105,machine,3)
        angle2=angle+math.tau/24
        x2,y2=4.7*math.cos(angle2),4.7*math.sin(angle2)
        curve(f'R4 AET diagonal brace {i+1:02d}',((x2,y2,4.3),(x,y,7.2)),steel,.055,machine,2)
    for i,(x,y) in enumerate(((-18,0),(-9,-18),(11,-18),(23,0),(11,18),(-9,18)),1):
        dx,dy=x,y; d=math.hypot(dx,dy); ux,uy=dx/d,dy/d
        curve(f'R4 photon radial connection {i}',((ux*7.2,uy*7.2,1.68),(x-ux*5.2,y-uy*5.2,1.68)),cyan,.025,machine,2)
        curve(f'R4 photon transfer conduit {i}',((ux*6.4,uy*6.4,1.85),(x-ux*4.8,y-uy*4.8,1.85)),steel,.14,machine,3)
        curve(f'R4 photon conduit tracer {i}',((ux*6.4,uy*6.4,2.01),(x-ux*4.8,y-uy*4.8,2.01)),cyan,.025,machine,2)
        cylinder(f'R4 photon module pedestal {i}',(x,y,1.86),3.1,.42,dark,machine,vertices=48)
        torus(f'R4 photon module base ring {i}',(x,y,2.12),2.75,.10,gold,machine)
        torus(f'R4 photon module crown ring {i}',(x,y,5.05),2.65,.085,steel,machine)
        for k in range(4):
            a=math.tau*k/4+math.pi/4
            px,py=x+2.55*math.cos(a),y+2.55*math.sin(a)
            curve(f'R4 photon module cage upright {i}-{k+1}',((px,py,2.12),(px,py,5.05)),steel,.075,machine,2)
        for k,mat in enumerate((cyan,gold),1):
            torus(f'R4 photon module light collar {i}-{k}',(x,y,2.7+k*.82),2.58,.025,mat,machine)
        label(f'R4 photon module id {i}',f'PC-{i:02d}  /  PHOTON ARRAY',(x,y-2.95,5.28),.19,ivory,machine)
        cylinder(f'R4 photon station locator {i}',(x,y,1.70),.38,.05,gold,machine,vertices=32)
    for i in range(12):
        angle=math.tau*i/12
        x,y=19.5*math.cos(angle),19.5*math.sin(angle)
        cylinder(f'R4 hall floor bolt {i+1:02d}',(x,y,1.61),.10,.035,bronze,machine,vertices=16)
    # Control station and wall graphic stay on the machine floor.
    box('R4 control wall display fascia',(0,21.9,5.6),(15.5,.32,5.8),dark,structure,.12)
    for i,x in enumerate((-4.8,0,4.8),1):
        box(f'R4 control wall display {i}',(x,21.68,6.0),(4.1,.12,3.8),glass,structure,.09)
        for j in range(5):
            box(f'R4 control signal bar {i}-{j+1}',(x-1.4+j*.7,21.59,4.8+(j%3)*.35),(.22,.04,.55+(j%2)*.35),cyan if j%3 else gold,structure,.025)
    label('R4 control wall title','FLUX CONTROL  /  MACHINE LEVEL',(0,21.60,9.35),.52,ivory,structure)
    # Plaza and stairs: exterior art references are retained as the identity of HYDRA.
    box('R4 entrance forecourt slab',(0,-37.4,.70),(78,25,.34),stone,plaza,.15)
    for x in range(-35,36,5):
        curve(f'R4 forecourt stone joint X {x}',((x,-49,0.885),(x,-25,0.885)),concrete_light,.018,plaza,1)
    for y in range(-47,-26,4):
        curve(f'R4 forecourt stone joint Y {y}',((-39,y,.89),(39,y,.89)),concrete_light,.018,plaza,1)
    # A formal approach axis, bollard lights and planted courts give the entry
    # scale and a clear foreground in the exterior render.
    box('R4 approach axis | inset basalt',(0,-72.0,-.045),(18.0,47.0,.08),dark,plaza,.10)
    for side in (-1,1):
        for y in (-91,-82,-73,-64,-55):
            x=side*12.2
            cylinder(f'R4 approach lantern plinth {side} {y}',(x,y,.08),.52,.20,bronze,plaza,vertices=24)
            box(f'R4 approach lantern stem {side} {y}',(x,y,2.4),(.22,.22,4.45),bronze,plaza,.045)
            box(f'R4 approach lantern glow {side} {y}',(x,y,4.68),(.44,.44,.32),ivory,plaza,.08)
            box(f'R4 approach lantern cap {side} {y}',(x,y,4.94),(.62,.62,.12),gold,plaza,.04)
        for y in (-88,-67):
            x=side*31.0
            box(f'R4 garden curb {side} {y}',(x,y,.28),(9.0,13.0,.55),stone,plaza,.16)
            box(f'R4 garden soil {side} {y}',(x,y,.58),(8.3,12.3,.12),green,plaza,.08)
            for j in range(3):
                tx=x+(j-1)*2.6
                ty=y+(-3.8 if j%2==0 else 3.8)
                box(f'R4 garden tree trunk {side} {y} {j}',(tx,ty,3.0),(.38,.38,4.8),bronze,plaza,.08)
                sphere(f'R4 garden tree crown lower {side} {y} {j}',(tx,ty,5.1),(1.6,1.55,1.3),green,plaza)
                sphere(f'R4 garden tree crown upper {side} {y} {j}',(tx,ty,6.35),(1.2,1.15,1.1),green,plaza)
    for side in (-1,1):
        for y in (-89,-78,-67,-56):
            curve(f'R4 approach brass inlay {side} {y}',((side*8.6,y,.02),(side*8.6,y+6.0,.02)),gold,.045,plaza,2)
    # Seven broad ceremonial steps rise 1.5 m to the entrance level.
    for i in range(8):
        riser=(i+1)*MACHINE_FLOOR/8
        y=-31.5+i*1.02
        box(f'R4 monumental entrance step {i+1:02d}',(0,y,riser-.06),(42,1.12,.18),concrete_light,plaza,.045)
    for x in (-22.0,22.0):
        box(f'R4 stair cheek {x:+}',(x,-27.5,1.45),(1.0,9.8,2.8),stone,plaza,.14)
    # Plaza atom monument and paired photon sculptures provide one clear civic landmark.
    cylinder('R4 HYDRA monument plinth',(0,-45.0,1.45),4.3,1.4,stone,plaza,vertices=64)
    cylinder('R4 monument bronze foot',(0,-45.0,2.25),3.1,.30,bronze,plaza,vertices=64)
    for i, rot in enumerate(((0,0,0),(math.pi/2,0,0),(0,math.pi/2,0)),1):
        torus(f'R4 monument orbital ring {i}',(0,-45.0,5.25),3.35,.14,gold,plaza,rot)
    cylinder('R4 monument nucleus',(0,-45.0,5.25),.62,.92,cyan,plaza,vertices=48)
    add_star('R4 monument star',(0,-45.0,7.8),1.55,.65,.52,gold,bronze,plaza)
    label('R4 monument title','HYDRA',(0,-49.3,1.45),.78,ivory,plaza)
    # Landscape uses the retained asset planters, plants and benches as part of the plaza composition.
    for x in (-34,34):
        box(f'R4 plaza flowerbed curb {x:+}',(x,-34,1.02),(8.2,2.0,.45),stone,plaza,.18)
        box(f'R4 plaza flowerbed soil {x:+}',(x,-34.0,1.27),(7.7,1.52,.12),green,plaza,.08)
        for j in range(8):
            xx=x-3.1+(j%4)*2.0; yy=-34.5+(j//4)*.85
            cylinder(f'R4 plaza bloom stem {x} {j}',(xx,yy,1.65),.05,.75,green,plaza,vertices=8)
            cylinder(f'R4 plaza bloom {x} {j}',(xx,yy,2.05),.16,.10,red if j%2 else gold,plaza,vertices=12)
    # Interior luminaires stay restrained: warm stone light, with cyan only at machines/cables.
    for i,(x,y,z) in enumerate(((-36,-12,10.4),(-18,-12,16.0),(0,-12,16.0),(18,-12,16.0),(36,-12,10.4),
                                 (-36,12,10.4),(-18,12,16.0),(0,12,16.0),(18,12,16.0),(36,12,10.4)),1):
        box(f'R4 suspended nave luminaire housing {i:02d}',(x,y,z),(4.0,.95,.18),dark,structure,.08)
        box(f'R4 suspended nave diffuser {i:02d}',(x,y,z-.12),(3.55,.58,.035),ivory,structure,.07)
    for i, (x,y) in enumerate(((-27,0),(27,0),(-14,14),(14,14),(-14,-14),(14,-14)),1):
        box(f'R4 machine status beacon {i}',(x,y,5.2),(.10,.10,6.8),steel,machine,.025)
        cylinder(f'R4 machine status beacon cap {i}',(x,y,8.55),.20,.12,cyan,machine,vertices=24)

    # Lighting is tuned for legibility in both the monumental exterior and the cutaway.
    bpy.ops.object.light_add(type='SUN', location=(45,-65,90))
    sun=bpy.context.object; sun.name='R4 daylight | western afternoon'; sun.data.energy=1.25; sun.data.angle=math.radians(18)
    sun.rotation_euler=(Vector((0,0,4))-sun.location).to_track_quat('-Z','Y').to_euler(); link_to(sun,rig)
    area_specs=[((0,-32,23),(0,0,6),5200,28),((-26,-6,15),(-20,0,3),2600,18),
                ((26,-6,15),(20,0,3),2600,18),((0,14,16),(0,0,2),4200,22),
                ((-37,0,11),(-30,8,2),800,7),((37,0,11),(34,8,2),800,7),
                ((0,-42,15),(0,-25,8),800,15),((-18,-18,8),(-15,-10,2),420,6),
                ((18,-18,8),(16,-10,2),420,6),((0,0,16),(0,0,2),900,11)]
    for i,(loc,target,power,size) in enumerate(area_specs,1):
        bpy.ops.object.light_add(type='AREA', location=loc)
        light=bpy.context.object; light.name=f'R4 architectural area {i:02d}'
        light.data.energy=power; light.data.shape='DISK'; light.data.size=size
        light.rotation_euler=(Vector(target)-light.location).to_track_quat('-Z','Y').to_euler()
        link_to(light,rig)

    # Review cameras are intentionally varied: full exterior, cutaway and cable-room study.
    camera_defs={
        'hero': ((108,-185,42),(0,-17,8.5),'PERSP',50),
        'exterior': ((0,-178,27),(0,-11,8.2),'PERSP',55),
        'interior': ((80,-110,85),(0,0,6.5),'ORTHO',122),
        'cables': ((58,-18,14.2),(32,5,9.3),'ORTHO',46),
    }
    for name,(location,target,kind,scale) in camera_defs.items():
        data=bpy.data.cameras.new(f'R4 Review Camera | {name}')
        cam=bpy.data.objects.new(f'Review Camera | {name}',data)
        rig.objects.link(cam)
        cam.location=location; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.type=kind
        if kind=='ORTHO': cam.data.ortho_scale=scale
        else: cam.data.lens=scale
    scene.camera=bpy.data.objects['Review Camera | hero']
    return {'root':scene_root,'shell':shell,'structure':structure,'machine':machine,
            'gallery':gallery,'plaza':plaza,'rig':rig}


def world_bounds(coll):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    pts=[]
    for obj in coll.all_objects:
        if obj.type not in {'MESH','CURVE','SURFACE','FONT','META'}:
            continue
        evaluated=obj.evaluated_get(deps)
        if evaluated.type=='MESH':
            pts.extend(evaluated.matrix_world @ Vector(corner) for corner in evaluated.bound_box)
        else:
            mesh=evaluated.to_mesh()
            pts.extend(evaluated.matrix_world @ v.co for v in mesh.vertices)
            evaluated.to_mesh_clear()
    if not pts: return None
    return [min(p[i] for p in pts) for i in range(3)]+[max(p[i] for p in pts) for i in range(3)]


def save_reports(out, manifest, maps, scene):
    records={r['id']:r for r in manifest['assets']}
    updated=[]
    for asset_id,(x,y,level) in PLACEMENTS.items():
        coll=bpy.data.collections['ASSET | '+asset_id]
        record=dict(records[asset_id])
        old_bounds=record.get('boundsM')
        old_xy=record.get('targetCenterXY',[x,y])
        old_floor=float(records[asset_id].get('floorZ',MACHINE_FLOOR))
        floor=CABLE_FLOOR if level=='cable' else MACHINE_FLOOR
        delta=(x-float(old_xy[0]),y-float(old_xy[1]),floor-old_floor)
        bounds=([float(old_bounds[i])+delta[i] for i in range(3)]+
                [float(old_bounds[i+3])+delta[i] for i in range(3)]) if old_bounds else None
        record.update({'floorZ':CABLE_FLOOR if level=='cable' else MACHINE_FLOOR,
                       'targetCenterXY':[x,y], 'r4Level':'upper_cable_gallery' if level=='cable' else 'machine_hall',
                       'boundsM':[round(v,5) for v in bounds] if bounds else None})
        updated.append(record)
    manifest.update({'scene':'R4 two-level HYDRA energy palace','status':'REVIEW_DRAFT',
                     'floorElevationsM':[MACHINE_FLOOR,CABLE_FLOOR],
                     'assetCount':len(updated),'assets':updated,
                     'limitations':['Concept art and asset placement only; not structural or installation design.',
                                    'Photometry, process routing and equipment clearances need engineering review.']})
    (out/'placement_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
    summary={'scene':'HYDRA ALPHA R4 | two-level energy palace',
             'identity':'Monumental CSE photon conversion hall inside a Palace of Energy envelope',
             'levels':[{'z_m':MACHINE_FLOOR,'role':'machine hall','assets':sorted(a for a,(_,_,l) in PLACEMENTS.items() if l=='machine')},
                       {'z_m':CABLE_FLOOR,'role':'cable gallery','assets':sorted(UPPER_CABLE_ASSETS)}],
             'asset_count':len(updated),'review_cameras':['hero','exterior','interior','cables'],
             'key_features':['two usable floor elevations only','central AET core and photon conversion array',
                             'MEC rotor and filter/process bays on machine level',
                             'all electrical and ventilation distribution assets on the upper cable gallery',
                             'monumental HYDRA facade, photon mosaic, entrance stair and atom monument',
                             'preserved source asset dimensions and mesh data'],
             'envelope_m':[96,74,22.5],
             'limitations':'Artistic concept; structural, electrical, process, clearance and photometric values are not certified.'}
    (out/'r4_design_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
    target=out/'HYDRA-ALPHA-R4-scene-review.blend'
    scene.render.filepath='//'
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    return target,summary


def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if len(args)!=2: raise SystemExit('Usage: upgrade_scene_r4.py -- SOURCE_R3_BLEND OUTPUT_DIR')
    source,out=Path(args[0]).resolve(),Path(args[1]).resolve(); out.mkdir(parents=True,exist_ok=True)
    manifest_path=source.parent/'placement_manifest.json'
    if not manifest_path.exists(): raise FileNotFoundError(manifest_path)
    manifest=json.loads(manifest_path.read_text())
    stage('opening R3 source and recovering assets')
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene=bpy.context.scene
    scene_root,catalog,asset_cols=clear_r3_non_assets(scene)
    stage('reflowing all 45 assets onto two levels')
    reposition_assets(manifest,asset_cols)
    stage('building monumental HYDRA shell, machine nave and upper cable gallery')
    mats=[material('R4 | weathered pale concrete',(.34,.33,.29),.08,.88),
          material('R4 | limestone architectural bands',(.52,.47,.37),.04,.76),
          material('R4 | basalt floor stone',(.15,.16,.16),.18,.54),
          material('R4 | aged bronze',(.34,.20,.085),.72,.29),
          material('R4 | oxidized red enamel',(.38,.075,.038),.24,.39),
          material('R4 | smoked teal glazing',(.028,.12,.15),.12,.20,transmission=.28),
          material('R4 | deep graphite',(.012,.024,.030),.28,.30),
          material('R4 | warm ivory',(.55,.48,.34),.08,.34,(.37,.25,.10),.12),
          material('R4 | process cyan',(.005,.12,.19),.25,.24,(.01,.22,.33),.48),
          material('R4 | amber lettering',(.62,.33,.09),.55,.31,(.62,.27,.055),.35),
          material('R4 | planted green',(.075,.18,.11),.02,.90),
          material('R4 | structural satin steel',(.16,.22,.24),.82,.28)]
    maps=build_architecture(scene_root,mats)
    stage('setting review cameras, light and render settings')
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=48
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.035
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1920; scene.render.resolution_y=1080; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=False
    scene.view_settings.view_transform='AgX'
    try: scene.view_settings.look='AgX - Medium High Contrast'
    except TypeError: pass
    if scene.world is None: scene.world=bpy.data.worlds.new('HYDRA R4 | late-afternoon sky')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.24,.31,.38,1)
    bg.inputs['Strength'].default_value=.34
    scene.camera=bpy.data.objects['Review Camera | hero']
    target,summary=save_reports(out,manifest,maps,scene)
    stage('saved R4 scene and updated placement manifest')
    print(json.dumps({'blend':str(target),'summary':summary},ensure_ascii=False))


if __name__=='__main__': main()
