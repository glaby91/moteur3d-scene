#!/usr/bin/env python3
"""Add the first architectural art-direction pass to the HYDRA scene study."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector


LEVELS = [1.5, -6.0, -13.5, -21.0, -31.5]
EXPECTED_ASSETS = 45


def args():
    values = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if len(values) != 2:
        raise SystemExit('Usage: upgrade_scene_r3.py -- SOURCE_BLEND OUTPUT_DIR')
    return Path(values[0]).resolve(), Path(values[1]).resolve()


def make_material(name, color, metallic=0.0, roughness=0.4, emission=None, strength=0.0):
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1.0)
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = roughness
    if emission:
        key = 'Emission Color' if 'Emission Color' in shader.inputs else 'Emission'
        shader.inputs[key].default_value = (*emission, 1.0)
        shader.inputs['Emission Strength'].default_value = strength
    return material


def link_to(obj, collection):
    for existing in list(obj.users_collection):
        existing.objects.unlink(obj)
    collection.objects.link(obj)


def box(name, location, dimensions, material, collection, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel:
        mod = obj.modifiers.new('R3 machined radius', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new('R3 weighted corner normals', 'WEIGHTED_NORMAL')
    link_to(obj, collection)
    return obj


def line(name, points, material, radius, collection):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.resolution_u = 2
    data.bevel_depth = radius
    data.bevel_resolution = 3
    data.use_fill_caps = True
    spline = data.splines.new('POLY')
    spline.points.add(len(points) - 1)
    for point, coordinate in zip(spline.points, points):
        point.co = (*coordinate, 1.0)
    data.materials.append(material)
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    return obj


def text_label(name, body, location, size, material, collection, wall=False, rotation=0.0):
    data = bpy.data.curves.new(name, 'FONT')
    data.body = body
    data.size = size
    data.extrude = 0.001
    data.bevel_depth = 0.0005
    data.align_x = 'CENTER'
    obj = bpy.data.objects.new(name, data)
    obj.location = location
    obj.rotation_euler = (math.pi / 2, 0, rotation) if wall else (0, 0, rotation)
    data.materials.append(material)
    collection.objects.link(obj)
    return obj


def ring(name, location, major, minor, material, collection):
    bpy.ops.mesh.primitive_torus_add(major_segments=96, minor_segments=12,
                                    location=location, major_radius=major,
                                    minor_radius=minor)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    link_to(obj, collection)
    return obj


def add_shaft_guardrails(collection, bronze, steel):
    for floor in LEVELS[:-1]:
        # Existing glass panels become finished balustrades with a continuous cap.
        y_segments = [(-6.5, 6.5)]
        x_segments = [(-6.5, 6.5)]
        if floor == 1.5:
            x_segments = [(-6.5, -1.15), (1.15, 6.5)]
        for side in (-1, 1):
            for idx, (a, b) in enumerate(y_segments):
                box(f'R3 well cap X {floor:g} {side} {idx}',
                    (side * 6.5, (a + b) / 2, floor + 1.23),
                    (.17, b - a, .09), bronze, collection, .035)
                for y in [a + 1.0 + k * 2.5 for k in range(max(0, int((b-a-1.0)/2.5)) + 1)]:
                    box(f'R3 well post X {floor:g} {side} {idx} {y:.2f}',
                        (side * 6.5, y, floor + .60), (.10, .10, 1.18), steel, collection, .025)
            for idx, (a, b) in enumerate(x_segments):
                box(f'R3 well cap Y {floor:g} {side} {idx}',
                    ((a + b) / 2, side * 6.5, floor + 1.23),
                    (b - a, .17, .09), bronze, collection, .035)
                for x in [a + 1.0 + k * 2.5 for k in range(max(0, int((b-a-1.0)/2.5)) + 1)]:
                    box(f'R3 well post Y {floor:g} {side} {idx} {x:.2f}',
                        (x, side * 6.5, floor + .60), (.10, .10, 1.18), steel, collection, .025)


def add_floor_inlays(collection, seam, cyan, bronze):
    for floor in LEVELS:
        spans = [(-16.8, -6.62), (6.62, 16.8)] if floor > -31.5 else [(-16.8, 16.8)]
        for x in (-18, -12, -6, 6, 12, 18):
            for a, b in spans:
                line(f'R3 floor seam X {floor:g} {x}',
                     ((x, a, floor + .008), (x, b, floor + .008)), seam, .010, collection)
        x_spans = [(-23.0, -6.62), (6.62, 23.0)] if floor > -31.5 else [(-23.0, 23.0)]
        for y in (-12, -6, 6, 12):
            for a, b in x_spans:
                line(f'R3 floor seam Y {floor:g} {y}',
                     ((a, y, floor + .009), (b, y, floor + .009)), seam, .010, collection)
        # A low-intensity wayfinding line distinguishes the public and service routes.
        if floor == 1.5:
            route = [(-20, -7.8, floor + .02), (-14, -7.8, floor + .02),
                     (-14, -1.2, floor + .02), (-6.9, -1.2, floor + .02)]
            line('R3 arrival route | amber', route, bronze, .022, collection)
            text_label('R3 arrival floor mark', 'HYDRA  /  ARRIVALS', (-14.0, -9.0, floor + .035), .42, bronze, collection)
        elif floor == -6.0:
            line('R3 control route | cyan',
                 ((-8.5, -15.0, floor + .02), (-2.0, -15.0, floor + .02),
                  (-2.0, -8.7, floor + .02), (2.0, -8.7, floor + .02)), cyan, .022, collection)
            text_label('R3 control floor mark', 'CONTROL  /  FLUX', (6.8, -15.0, floor + .035), .32, cyan, collection)
        elif floor == -21.0:
            text_label('R3 process floor mark', 'THERMAL PROCESS  /  P-04', (-14.0, -6.5, floor + .035), .32, bronze, collection)
        elif floor == -31.5:
            text_label('R3 energy floor mark', 'PHOTON CONVERSION ARRAY', (0.0, -15.5, floor + .035), .36, cyan, collection)


def add_control_wall(collection, graphite, screen, cyan, amber, white):
    # A suspended fascia makes the central portal and the two display banks read as one room.
    box('R3 control portal title fascia', (0, -8.18, -1.63), (2.34, .18, .66), graphite, collection, .055)
    for index, x in enumerate((-5.1, 5.1)):
        box(f'R3 control display frame {index+1}', (x, -8.18, -2.55), (4.75, .16, 2.30), graphite, collection, .08)
        box(f'R3 control display glass {index+1}', (x, -8.285, -2.55), (4.46, .035, 2.00), screen, collection, .045)
        # Large, restrained data graphics stay readable at the review camera distance.
        for n, (bar_x, height, mat) in enumerate(((-1.48, .55, cyan), (-.94, .92, cyan),
                                                  (-.40, .72, amber), (.14, 1.08, cyan),
                                                  (.68, .84, cyan), (1.22, 1.28, white))):
            box(f'R3 display {index+1} trend bar {n+1}',
                (x + bar_x, -8.33, -3.12 + height/2), (.20, .018, height), mat, collection, .025)
        line(f'R3 display {index+1} trend baseline',
             ((x-1.72, -8.34, -3.20), (x+1.72, -8.34, -3.20)), cyan, .012, collection)
    text_label('R3 control room title', 'HYDRA  /  FLUX CONTROL', (0, -8.29, -1.57), .22, white, collection, wall=True)
    text_label('R3 control room subtitle', 'POWER  •  FLOW  •  OPTICS', (0, -8.30, -4.15), .17, cyan, collection, wall=True)


def add_control_rack_bay(collection, steel, graphite, screen, cyan, bronze, ivory):
    # Three matching instrument racks give the control room a readable working scale.
    for index, y in enumerate((-14.4, -12.1, -9.8), 1):
        z = -4.72
        box(f'R3 instrument rack {index} | cabinet', (7.0, y, z), (1.12, .72, 2.56), steel, collection, .07)
        front = y - .39
        box(f'R3 instrument rack {index} | front', (7.0, front, z), (.91, .035, 2.27), graphite, collection, .035)
        box(f'R3 instrument rack {index} | status display', (7.0, front-.025, -3.95), (.68, .025, .24), screen, collection, .02)
        for n in range(7):
            zz = -4.35 - n*.20
            box(f'R3 instrument rack {index} | vent {n+1}', (7.0, front-.03, zz), (.62, .018, .035), steel, collection, .01)
        for n, mat in enumerate((cyan, bronze, ivory)):
            box(f'R3 instrument rack {index} | status lamp {n+1}',
                (6.70+n*.25, front-.05, -3.89), (.055, .025, .045), mat, collection, .012)
        text_label(f'R3 instrument rack {index} | tag', f'R-{index:02d}',
                   (7.0, front-.055, -5.68), .14, ivory, collection, wall=True)
    line('R3 control rack overhead bus',
         ((7.0, -15.1, -.92), (7.0, -9.1, -.92)), bronze, .045, collection)
    for index, y in enumerate((-14.0, -11.7, -9.4), 1):
        line(f'R3 rack drop {index}', ((7.0, y, -.92), (7.0, y, -2.95)), steel, .035, collection)


def add_process_network(collection, steel, bronze, cyan):
    # A visible overhead header ties the four process machines into one coherent train.
    z_header = -15.20
    line('R3 process header | titanium',
         ((-20.15, -3.0, z_header), (-7.15, -3.0, z_header)), steel, .105, collection)
    line('R3 process header | flow tracer',
         ((-20.15, -3.0, z_header + .12), (-7.15, -3.0, z_header + .12)), cyan, .018, collection)
    units = [(-19.5, -3.0, -18.60), (-15.5, -3.0, -19.75),
             (-11.5, -3.0, -19.20), (-7.5, -3.0, -20.20)]
    for i, (x, y, top) in enumerate(units):
        line(f'R3 process riser {i+1}',
             ((x, y, top + .04), (x, y, z_header)), steel, .070, collection)
        ring(f'R3 process flange {i+1}', (x, y, z_header), .19, .035, bronze, collection)
        for k in (-1, 1):
            box(f'R3 process riser clamp {i+1} {k}',
                (x + k*.15, y, (top+z_header)/2), (.06, .16, .055), bronze, collection, .015)
    # Brackets connect the header to a light service bridge, without covering the machines.
    for i, x in enumerate((-18.0, -13.0, -8.5)):
        line(f'R3 process hanger {i+1}', ((x, -3.0, -14.1), (x, -3.0, z_header + .11)), steel, .035, collection)
        box(f'R3 process hanger crossbar {i+1}', (x, -3.0, z_header + .14), (.50, .28, .05), bronze, collection, .015)
    # A second demonstration run connects the catalogue fittings displayed behind the train.
    line('R3 fitting demonstration pipe',
         ((-19.35, 5.0, -18.68), (-7.00, 5.0, -18.68)), steel, .070, collection)
    line('R3 fitting demonstration flow',
         ((-19.35, 5.0, -18.59), (-7.00, 5.0, -18.59)), cyan, .014, collection)


def add_machine_zones(collection, steel, bronze, cyan):
    # Rotor service ring: a floor inlay and a code-compliant low safety rail.
    ring('R3 rotor service halo', (-12, 8, -13.465), 2.48, .045, bronze, collection)
    ring('R3 rotor inner tracer', (-12, 8, -13.46), 2.22, .018, cyan, collection)
    sides = 8
    points = []
    for i in range(sides + 1):
        angle = 2 * math.pi * i / sides + math.pi / 8
        points.append((-12 + 3.05 * math.cos(angle), 8 + 3.05 * math.sin(angle), -12.28))
    line('R3 rotor safety rail | top', points, steel, .055, collection)
    for i in range(sides):
        angle = 2 * math.pi * i / sides + math.pi / 8
        x, y = -12 + 3.05 * math.cos(angle), 8 + 3.05 * math.sin(angle)
        line(f'R3 rotor rail post {i+1}', ((x, y, -13.46), (x, y, -12.28)), bronze, .045, collection)
    ring('R3 filter service halo', (12, 8, -13.46), .95, .025, cyan, collection)
    # The energy chamber receives a second, quiet datum ring and six numbered floor markers.
    ring('R3 energy outer datum', (0, 0, -31.462), 8.15, .035, bronze, collection)
    ring('R3 energy inner tracer', (0, 0, -31.455), 7.72, .020, cyan, collection)
    photon = [(-14, 0), (-6, -11), (8, -9), (12, 0), (6, 11), (-8, 12)]
    for i, (x, y) in enumerate(photon, 1):
        dist = math.hypot(x, y)
        ux, uy = x / dist, y / dist
        p0 = (ux * 5.5, uy * 5.5, -31.455)
        p1 = (ux * 7.72, uy * 7.72, -31.455)
        line(f'R3 energy radial index {i}', (p0, p1), cyan, .022, collection)
        text_label(f'R3 photon floor number {i}', f'P-{i:02d}',
                   (ux * 9.0, uy * 9.0, -31.445), .28, bronze, collection,
                   rotation=math.atan2(uy, ux))


def add_laboratory_enclosures(collection, steel, bronze, cyan, ivory, glass):
    floor, top = -13.5, -7.0
    height, centre_z = top-floor, (top+floor)/2

    def run(name, axis, fixed, start, end):
        length = end-start
        segment_count = max(1, math.ceil(length/2.5))
        bounds = [start + length*i/segment_count for i in range(segment_count+1)]
        if axis == 'X':
            base_dims, base_loc = (length, .13, .14), ((start+end)/2, fixed, floor+.07)
            top_loc = ((start+end)/2, fixed, top-.07)
            def pane(mid, span, name_suffix):
                box(f'{name} | glass {name_suffix}', (mid, fixed, centre_z),
                    (span-.10, .055, height-.28), glass, collection, .018)
            def mullion(pos, name_suffix):
                box(f'{name} | mullion {name_suffix}', (pos, fixed, centre_z),
                    (.075, .14, height-.12), steel, collection, .022)
            box(f'{name} | base track', base_loc, base_dims, steel, collection, .035)
            box(f'{name} | head track', top_loc, base_dims, bronze, collection, .035)
            for i, (a, b) in enumerate(zip(bounds[:-1], bounds[1:]), 1):
                pane((a+b)/2, b-a, i)
            for i, pos in enumerate(bounds, 1):
                mullion(pos, i)
        else:
            base_dims, base_loc = (.13, length, .14), (fixed, (start+end)/2, floor+.07)
            top_loc = (fixed, (start+end)/2, top-.07)
            def pane(mid, span, name_suffix):
                box(f'{name} | glass {name_suffix}', (fixed, mid, centre_z),
                    (.055, span-.10, height-.28), glass, collection, .018)
            def mullion(pos, name_suffix):
                box(f'{name} | mullion {name_suffix}', (fixed, pos, centre_z),
                    (.14, .075, height-.12), steel, collection, .022)
            box(f'{name} | base track', base_loc, base_dims, steel, collection, .035)
            box(f'{name} | head track', top_loc, base_dims, bronze, collection, .035)
            for i, (a, b) in enumerate(zip(bounds[:-1], bounds[1:]), 1):
                pane((a+b)/2, b-a, i)
            for i, pos in enumerate(bounds, 1):
                mullion(pos, i)

    # West optical rotor cell; the inner edge stays outside the lightwell boundary.
    run('R3 rotor cell south wall', 'X', 2.5, -20.0, -7.5)
    run('R3 rotor cell west wall', 'Y', -20.0, 2.5, 13.5)
    run('R3 rotor cell east wall', 'Y', -7.5, 2.5, 13.5)
    run('R3 rotor cell north west wall', 'X', 13.5, -20.0, -13.2)
    run('R3 rotor cell north east wall', 'X', 13.5, -10.8, -7.5)
    # East filter cell and its matching door to the shared north service walk.
    run('R3 filter cell south wall', 'X', 2.5, 7.5, 20.5)
    run('R3 filter cell west wall', 'Y', 7.5, 2.5, 13.5)
    run('R3 filter cell east wall', 'Y', 20.5, 2.5, 13.5)
    run('R3 filter cell north west wall', 'X', 13.5, 7.5, 10.8)
    run('R3 filter cell north east wall', 'X', 13.5, 13.2, 20.5)
    for label, x in (('rotor', -12.0), ('filter', 12.0)):
        box(f'R3 {label} cell door header', (x, 13.5, top-.12), (2.4, .18, .24), bronze, collection, .04)
        line(f'R3 {label} cell door status',
             ((x-1.0, 13.36, top-.34), (x+1.0, 13.36, top-.34)), cyan, .025, collection)
    # The north wing remains a clear shared route between the two cells.
    line('R3 north laboratory service walk',
         ((-21.5, 15.1, floor+.025), (21.5, 15.1, floor+.025)), cyan, .025, collection)
    line('R3 north laboratory service walk | bronze edge',
         ((-21.5, 15.48, floor+.018), (21.5, 15.48, floor+.018)), bronze, .014, collection)
    text_label('R3 rotor cell floor label', 'ROTOR TEST CELL  /  A', (-14.0, 14.15, floor+.035), .24, ivory, collection)
    text_label('R3 filter cell floor label', 'FILTER TEST CELL  /  B', (14.0, 14.15, floor+.035), .24, ivory, collection)


def add_lab_machine_frames(collection, steel, graphite, screen, bronze, cyan, ivory, glass):
    floor = -13.5
    # The rotor is a compact 1.1 m assembly. This guarded drive gantry gives it
    # a believable test-rig scale without changing the catalog asset placement.
    cx, cy = -12.0, 8.0
    for ix, x in enumerate((-15.2, -8.8), 1):
        for iy, y in enumerate((4.8, 11.2), 1):
            box(f'R3 rotor gantry post {ix}-{iy}', (x, y, -10.45),
                (.16, .16, 5.8), steel, collection, .035)
    for y in (4.8, 11.2):
        box(f'R3 rotor gantry crossbeam X {y:g}', (cx, y, -7.55),
            (6.55, .18, .18), bronze, collection, .035)
    for x in (-15.2, -8.8):
        box(f'R3 rotor gantry crossbeam Y {x:g}', (x, cy, -7.55),
            (.18, 6.55, .18), bronze, collection, .035)
    box('R3 rotor drive motor housing', (cx, cy, -8.55),
        (2.25, 1.85, .82), graphite, collection, .11)
    box('R3 rotor motor service panel', (cx, 7.045, -8.55),
        (1.25, .035, .42), screen, collection, .025)
    for i, material in enumerate((cyan, bronze, ivory), 1):
        box(f'R3 rotor motor status lamp {i}', (cx-.40+(i-1)*.40, 7.015, -8.52),
            (.08, .025, .07), material, collection, .02)
    line('R3 rotor overhead drive shaft', ((cx, cy, -12.30), (cx, cy, -8.98)),
         steel, .105, collection)
    ring('R3 rotor upper coupling', (cx, cy, -9.02), .38, .07, bronze, collection)
    ring('R3 rotor lower coupling', (cx, cy, -12.23), .48, .07, bronze, collection)
    ring('R3 rotor gantry crown ring', (cx, cy, -8.98), 1.35, .055, cyan, collection)
    text_label('R3 rotor gantry ID', 'ROTOR DRIVE  /  A-01', (-12.0, 4.62, -7.95),
               .22, ivory, collection, wall=True)

    # A clear flow-test cabinet frames the compact filter asset and connects it
    # to a visible sample line and a readable service panel.
    fx, fy = 12.0, 8.0
    chamber_bottom, chamber_top = floor+.08, -11.05
    chamber_cz = (chamber_bottom+chamber_top)/2
    chamber_h = chamber_top-chamber_bottom
    for ix, x in enumerate((10.9, 13.1), 1):
        for iy, y in enumerate((6.9, 9.1), 1):
            box(f'R3 filter rig upright {ix}-{iy}', (x, y, chamber_cz),
                (.10, .10, chamber_h), steel, collection, .025)
    for side, y in (('south', 6.92), ('north', 9.08)):
        box(f'R3 filter rig {side} glass', (fx, y, chamber_cz),
            (2.05, .035, chamber_h-.12), glass, collection, .012)
        box(f'R3 filter rig {side} crossbar', (fx, y, chamber_bottom+.07),
            (2.24, .12, .12), bronze, collection, .025)
    for side, x in (('west', 10.92), ('east', 13.08)):
        box(f'R3 filter rig {side} glass', (x, fy, chamber_cz),
            (.035, 2.05, chamber_h-.12), glass, collection, .012)
        box(f'R3 filter rig {side} crossbar', (x, fy, chamber_bottom+.07),
            (.12, 2.24, .12), bronze, collection, .025)
    box('R3 filter rig crown', (fx, fy, chamber_top-.04),
        (2.24, 2.24, .12), steel, collection, .035)
    line('R3 filter sample riser | steel',
         ((12.35, 8.0, -12.65), (12.35, 8.0, -10.75)), steel, .075, collection)
    line('R3 filter sample riser | flow tracer',
         ((12.44, 8.0, -12.65), (12.44, 8.0, -10.75)), cyan, .018, collection)
    line('R3 filter sample manifold',
         ((12.35, 8.0, -10.75), (16.9, 8.0, -10.75)), steel, .07, collection)
    line('R3 filter manifold flow tracer',
         ((12.35, 8.0, -10.65), (16.9, 8.0, -10.65)), cyan, .018, collection)
    box('R3 filter service panel', (14.15, 7.25, -12.0),
        (.10, .80, 1.22), graphite, collection, .045)
    box('R3 filter service display', (14.09, 7.25, -11.82),
        (.025, .56, .30), screen, collection, .025)
    for i, material in enumerate((cyan, bronze, ivory), 1):
        box(f'R3 filter service indicator {i}', (14.065, 7.02+(i-1)*.22, -12.22),
            (.025, .06, .06), material, collection, .014)
    text_label('R3 filter rig ID', 'FILTER FLOW  /  B-01', (12.0, 6.68, -11.12),
               .16, ivory, collection, wall=True)


def add_visible_light_fixtures(collection, ivory, steel):
    for floor in LEVELS[1:]:
        above = [value for value in LEVELS if value > floor]
        upper = min(above) if above else floor + 10.5
        ceiling = floor + min(5.5, (upper - floor) - .75)
        for i, (x, y) in enumerate(((-20, -12), (20, -12), (-20, 12), (20, 12), (0, -16), (0, 16))):
            box(f'R3 visible ceiling luminaire {floor:g} {i+1}',
                (x, y, ceiling - .12), (2.55, .82, .10), steel, collection, .08)
            box(f'R3 luminaire diffuser {floor:g} {i+1}',
                (x, y, ceiling - .18), (2.30, .58, .025), ivory, collection, .055)


def add_wayfinding_signs(collection, graphite, bronze, cyan, ivory):
    panels = [
        ('R3 sign | control', (5.0, 16.58, -4.2), '01  /  FLUX CONTROL', 'MONITORING  •  POWER'),
        ('R3 sign | optics', (13.5, 16.42, -11.9), '02  /  OPTICAL LAB', 'ROTOR  •  FILTER'),
        ('R3 sign | process', (-14.0, -8.20, -15.3), '03  /  THERMAL PROCESS', 'PUMP  •  EXCHANGE  •  VALVE'),
    ]
    for name, (x, y, z), title, subtitle in panels:
        box(name+' | plaque', (x, y, z), (6.8, .14, 1.35), graphite, collection, .09)
        box(name+' | top line', (x, y-.09, z+.51), (6.35, .025, .025), cyan, collection, .01)
        text_label(name+' | title', title, (x, y-.10, z+.08), .29, ivory, collection, wall=True)
        text_label(name+' | subtitle', subtitle, (x, y-.10, z-.32), .16, bronze, collection, wall=True)


def add_compositor(scene):
    # Blender 5 made compositor trees independent node-group datablocks and
    # replaced Composite with Group Output. Keep the 4.x path for local builds.
    scene.render.use_compositing = True
    if hasattr(scene, 'compositing_node_group'):
        tree = bpy.data.node_groups.new('HYDRA R3 | Compositor', 'CompositorNodeTree')
        scene.compositing_node_group = tree
        tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        nodes = tree.nodes
        links = tree.links
        render = nodes.new('CompositorNodeRLayers')
        glow = nodes.new('CompositorNodeGlare')
        output = nodes.new('NodeGroupOutput')
        output.is_active_output = True
        # 5.x exposes Glare options as sockets; tolerate optional sockets across
        # corrective releases while preserving the node's valid default mode.
        for socket_name, value in (('Type', 'FOG_GLOW'), ('Threshold', 1.35),
                                   ('Size', 7.0), ('Mix', -0.90)):
            socket = glow.inputs.get(socket_name)
            if socket is not None:
                try:
                    socket.default_value = value
                except (AttributeError, TypeError, ValueError):
                    pass
        links.new(render.outputs['Image'], glow.inputs['Image'])
        links.new(glow.outputs['Image'], output.inputs['Image'])
    else:
        scene.use_nodes = True
        tree = scene.node_tree
        nodes = tree.nodes
        nodes.clear()
        render = nodes.new('CompositorNodeRLayers')
        glow = nodes.new('CompositorNodeGlare')
        glow.glare_type = 'FOG_GLOW'
        if hasattr(glow, 'threshold'):
            glow.threshold = 1.35
        if hasattr(glow, 'size'):
            glow.size = 7
        if hasattr(glow, 'mix'):
            glow.mix = -0.90
        output = nodes.new('CompositorNodeComposite')
        tree.links.new(render.outputs['Image'], glow.inputs['Image'])
        tree.links.new(glow.outputs['Image'], output.inputs['Image'])


def main():
    source, out = args()
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene = bpy.context.scene
    old = bpy.data.collections.get('HYDRA | R3 architectural finish')
    if old:
        for obj in list(old.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old)
    root = bpy.data.collections.new('HYDRA | R3 architectural finish')
    scene.collection.children.link(root)

    steel = make_material('HYDRA R3 | satin titanium', (.17, .23, .27), .78, .24)
    graphite = make_material('HYDRA R3 | display graphite', (.018, .035, .047), .35, .20)
    screen = make_material('HYDRA R3 | display glass', (.006, .025, .035), .18, .16)
    seam = make_material('HYDRA R3 | inset floor seam', (.11, .13, .14), .48, .38)
    bronze = make_material('HYDRA R3 | warm alloy', (.42, .24, .085), .72, .24)
    cyan = make_material('HYDRA R3 | cyan wayfinding', (.01, .27, .38), .20, .22, (.01, .48, .72), 2.0)
    ivory = make_material('HYDRA R3 | diffuser and lettering', (.63, .72, .72), .12, .29, (.38, .56, .62), .70)
    lab_glass = make_material('HYDRA R3 | optical lab glazing', (.05, .16, .18), .04, .07, (.004, .028, .035), .04)
    lab_shader = lab_glass.node_tree.nodes.get('Principled BSDF')
    if 'Transmission Weight' in lab_shader.inputs:
        lab_shader.inputs['Transmission Weight'].default_value = .68
    if 'IOR' in lab_shader.inputs:
        lab_shader.inputs['IOR'].default_value = 1.46

    add_shaft_guardrails(root, bronze, steel)
    add_floor_inlays(root, seam, cyan, bronze)
    add_control_wall(root, graphite, screen, cyan, bronze, ivory)
    add_control_rack_bay(root, steel, graphite, screen, cyan, bronze, ivory)
    add_process_network(root, steel, bronze, cyan)
    add_machine_zones(root, steel, bronze, cyan)
    add_laboratory_enclosures(root, steel, bronze, cyan, ivory, lab_glass)
    add_lab_machine_frames(root, steel, graphite, screen, bronze, cyan, ivory, lab_glass)
    add_visible_light_fixtures(root, ivory, steel)
    add_wayfinding_signs(root, graphite, bronze, cyan, ivory)

    # Refine the saved review rig to use the open cutaway face and give each zone a clear frame.
    cameras = {
        'hero': ((66, -94, 29), (0, 0, -14), 86),
        'top': ((0, -1, 112), (0, 0, -14), 66),
        'section': ((44, -98, 2), (0, 0, -14), 80),
        'foyer': ((21, -48, 14), (0, -1, 0.5), 46),
        'controls': ((0, -34, -2.5), (0, -10.5, -2.8), 22),
        'energy': ((0, -44, -24), (0, 0, -31.0), 30),
        'process': ((-14, -30, -20.0), (-14, -2, -20.0), 20),
        'rotor': ((-15.5, -3.0, -9.5), (-12, 8, -10.5), 14),
        'filter': ((12.0, -0.5, -10.2), (12, 8, -12.9), 7),
    }
    for name, (location, target, scale) in cameras.items():
        camera = bpy.data.objects.get('Review Camera | '+name)
        if camera is None:
            bpy.ops.object.camera_add(location=location)
            camera = bpy.context.object
            camera.name = 'Review Camera | '+name
            link_to(camera, root)
        camera.location = location
        camera.rotation_euler = (Vector(target)-camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera.data.type = 'ORTHO'
        camera.data.ortho_scale = scale

    scene.camera = bpy.data.objects['Review Camera | hero']
    engine_ids = set(scene.render.bl_rna.properties['engine'].enum_items.keys())
    if 'BLENDER_EEVEE_NEXT' in engine_ids:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    elif 'BLENDER_EEVEE' in engine_ids:
        scene.render.engine = 'BLENDER_EEVEE'
    else:
        scene.render.engine = 'CYCLES'
    eevee = getattr(scene, 'eevee', None)
    if eevee is not None and hasattr(eevee, 'taa_render_samples'):
        eevee.taa_render_samples = 96
    if eevee is not None and hasattr(eevee, 'use_raytracing'):
        eevee.use_raytracing = True
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = False
    scene.render.filepath = '//'
    scene.view_settings.view_transform = 'AgX'
    if scene.world and scene.world.use_nodes:
        background = scene.world.node_tree.nodes.get('Background')
        if background:
            background.inputs['Strength'].default_value = .24
    add_compositor(scene)

    result = {
        'scene': 'HYDRA ALPHA R3 | architectural art-direction pass',
        'sourceBlend': str(source),
        'assetCount': sum(c.name.startswith('ASSET | ') for c in bpy.data.collections),
        'reviewCameras': sorted(cameras),
        'lightCount': sum(obj.type == 'LIGHT' for obj in bpy.data.objects),
        'detailObjectCount': len(root.objects),
        'renderEngine': scene.render.engine,
        'resolution': [scene.render.resolution_x, scene.render.resolution_y],
        'features': ['finished shaft balustrades', 'floor inlays and wayfinding',
                     'control-room display wall', 'connected thermal-process pipework',
                     'three instrument cabinets and overhead bus',
                     'paired rotor and filter glass cells with a north service walk',
                     'rotor service halo and guardrail', 'rotor drive gantry and filter flow-test rig',
                     'photon-array datum rings',
                     'visible ceiling luminaires', 'dedicated rotor and filter review cameras',
                     'subtle compositor glow'],
        'limitations': 'Architectural concept pass only; dimensions, engineering, photometry and fabrication remain unvalidated.'
    }
    (out/'r3_design_summary.json').write_text(json.dumps(result, indent=2, ensure_ascii=False))
    target = out/'HYDRA-ALPHA-R3-scene-review.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
