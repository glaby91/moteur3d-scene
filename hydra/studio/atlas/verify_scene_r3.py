#!/usr/bin/env python3
"""Reopen R3 and verify inherited placements plus the added architectural pass."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector


def collection_bounds(collection):
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    low = [float('inf')] * 3
    high = [float('-inf')] * 3
    seen = False
    for obj in collection.objects:
        if obj.type not in {'MESH', 'CURVE', 'SURFACE', 'FONT', 'META'}:
            continue
        evaluated = obj.evaluated_get(deps)
        if evaluated.type == 'MESH':
            points = (evaluated.matrix_world @ Vector(corner) for corner in evaluated.bound_box)
        else:
            mesh = evaluated.to_mesh()
            points = (evaluated.matrix_world @ vertex.co for vertex in mesh.vertices)
        for point in points:
            seen = True
            for axis, value in enumerate(point):
                low[axis] = min(low[axis], value)
                high[axis] = max(high[axis], value)
        if evaluated.type != 'MESH':
            evaluated.to_mesh_clear()
    return (*low, *high) if seen else None


def main():
    args = sys.argv[sys.argv.index('--') + 1:]
    if len(args) != 2:
        raise SystemExit('Usage: verify_scene_r3.py -- BLEND_PATH OUTPUT_DIR')
    blend, out = Path(args[0]).resolve(), Path(args[1]).resolve()
    manifest = json.loads((out/'placement_manifest.json').read_text())
    layout = json.loads((out/'100_pass_audit.json').read_text())
    summary = json.loads((out/'r3_design_summary.json').read_text())
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    scene = bpy.context.scene
    checks = []

    def add(name, passed, detail):
        checks.append({'check': name, 'passed': bool(passed), 'detail': detail})

    assets = [c for c in bpy.data.collections if c.name.startswith('ASSET | ')]
    add('45 source asset collections', len(assets) == 45, f'count={len(assets)}')
    floor_errors = []
    for record in manifest['assets']:
        coll = bpy.data.collections.get('ASSET | '+record['id'])
        bounds = collection_bounds(coll) if coll else None
        if bounds is None:
            floor_errors.append((record['id'], 'missing bounds'))
            continue
        expected = float(coll.get('floor_z', 0)) + float(coll.get('z_offset_m', 0))
        error = bounds[2] - expected
        if abs(error) > .02:
            floor_errors.append((record['id'], round(error, 4)))
    add('all source assets retain floor placement', not floor_errors,
        f'checked={len(manifest["assets"])}; errors={floor_errors}')
    add('inherited 100 placement checks', len(layout.get('checks', [])) == 100 and
        layout.get('passed') == 100 and layout.get('failed') == 0,
        f'{layout.get("passed")}/100 passed; failed={layout.get("failed")}')

    cameras = [obj for obj in bpy.data.objects if obj.type == 'CAMERA']
    lights = [obj for obj in bpy.data.objects if obj.type == 'LIGHT']
    add('nine saved review cameras', len(cameras) == 9,
        f'count={len(cameras)}; active={scene.camera.name if scene.camera else None}')
    add('active hero camera', scene.camera is not None and scene.camera.name == 'Review Camera | hero',
        scene.camera.name if scene.camera else 'missing')
    add('35 saved architectural lights', len(lights) == 35, f'count={len(lights)}')

    names = set(bpy.data.objects.keys())
    features = {
        'finished lightwell caps': sum(n.startswith('R3 well cap ') for n in names) >= 16,
        'control-room display banks': sum(n.startswith('R3 control display frame ') for n in names) == 2,
        'control portal fascia': 'R3 control portal title fascia' in names,
        'three instrument rack cabinets': sum(n.startswith('R3 instrument rack ') and
            n.endswith('| cabinet') for n in names) == 3,
        'thermal header and four risers': 'R3 process header | titanium' in names and
            sum(n.startswith('R3 process riser ') and
                n.removeprefix('R3 process riser ').isdigit() for n in names) == 4,
        'visible ceiling luminaires': sum(n.startswith('R3 visible ceiling luminaire ') for n in names) == 24,
        'rotor service halo and guardrail': 'R3 rotor service halo' in names and
            'R3 rotor safety rail | top' in names,
        'rotor drive gantry and shaft': sum(n.startswith('R3 rotor gantry post ') for n in names) == 4 and
            'R3 rotor overhead drive shaft' in names and 'R3 rotor drive motor housing' in names,
        'filter flow-test enclosure': sum(n.startswith('R3 filter rig upright ') for n in names) == 4 and
            'R3 filter rig south glass' in names and 'R3 filter sample manifold' in names,
        'rotor laboratory glass cell': sum(n.startswith('R3 rotor cell ') and '| glass ' in n
            for n in names) >= 8,
        'filter laboratory glass cell': sum(n.startswith('R3 filter cell ') and '| glass ' in n
            for n in names) >= 8,
        'two north-walk cell doors': sum(n.endswith('cell door header') for n in names) == 2 and
            'R3 north laboratory service walk' in names,
        'energy-array datum and markers': 'R3 energy outer datum' in names and
            sum(n.startswith('R3 photon floor number ') for n in names) == 6,
        'room wayfinding plaques': sum(n.endswith('| plaque') and n.startswith('R3 sign | ') for n in names) == 3,
        'compositor glow enabled': (getattr(scene, 'compositing_node_group', None) or
            getattr(scene, 'node_tree', None)) is not None and any(
            n.bl_idname == 'CompositorNodeGlare' for n in
            (getattr(scene, 'compositing_node_group', None) or scene.node_tree).nodes),
        'cutaway wall preserved in saved file': 'East retaining wall' in names and
            not bpy.data.objects['East retaining wall'].hide_render,
        'paired rotor and filter review cameras saved':
            'Review Camera | rotor' in names and 'Review Camera | filter' in names,
        'laboratory glass remains intact in saved scene': all(
            bpy.data.objects.get(n) is not None and not bpy.data.objects[n].hide_render
            for n in ('R3 rotor cell south wall | glass 3', 'R3 rotor cell south wall | glass 4',
                      'R3 filter cell south wall | glass 3', 'R3 filter cell south wall | glass 4')),
    }
    for label, passed in features.items():
        add(label, passed, 'present' if passed else 'missing or incorrect')

    display_frames = [bpy.data.objects.get(f'R3 control display frame {i}') for i in (1, 2)]
    display_frames = [obj for obj in display_frames if obj is not None]
    gaps = [abs((obj.location.y + obj.dimensions.y/2) - (-8.09)) for obj in display_frames]
    add('display banks mounted on camera-facing wall surface', len(gaps) == 2 and max(gaps, default=1) <= .025,
        f'north-face-to-room-wall gaps={[round(gap, 3) for gap in gaps]}m')
    rotor_inner = bpy.data.objects.get('R3 rotor cell east wall | glass 1')
    filter_inner = bpy.data.objects.get('R3 filter cell west wall | glass 1')
    service_walk = bpy.data.objects.get('R3 north laboratory service walk')
    keeps_well_open = rotor_inner is not None and filter_inner is not None and service_walk is not None and \
        rotor_inner.location.x < -6.5 and filter_inner.location.x > 6.5 and \
        service_walk.data.splines[0].points[0].co.y > 6.5
    add('laboratory enclosures preserve the central lightwell', keeps_well_open,
        f'rotor wall x={rotor_inner.location.x if rotor_inner else None}; '
        f'filter wall x={filter_inner.location.x if filter_inner else None}; '
        f'north walk y={service_walk.data.splines[0].points[0].co.y if service_walk else None}')

    rotor = next((r for r in manifest['assets'] if r['id'] == 'MEC-ROTOR-001'), None)
    if rotor:
        b = rotor['boundsM']
        farthest = max(math.hypot(x-(-12), y-8) for x in (b[0], b[3]) for y in (b[1], b[4]))
        rail_gap = 3.05 - farthest
    else:
        rail_gap = -1
    add('rotor safety rail clearance', rail_gap >= .30,
        f'rail-to-rotor AABB radial gap={rail_gap:.3f}m')

    failed = [check for check in checks if not check['passed']]
    result = {
        'title': 'HYDRA R3 reopen and architectural pass audit',
        'decision': 'PASS' if not failed else 'REWORK_REQUIRED',
        'blendPath': str(blend),
        'sourceAssetCount': len(assets),
        'inheritedPlacementChecks': len(layout.get('checks', [])),
        'inheritedPlacementChecksPassed': layout.get('passed'),
        'r3IntegrityChecks': len(checks),
        'r3IntegrityChecksPassed': len(checks) - len(failed),
        'r3IntegrityChecksFailed': len(failed),
        'checks': checks,
        'failedChecks': failed,
        'scope': summary['limitations'],
    }
    (out/'r3_design_audit.json').write_text(json.dumps(result, indent=2, ensure_ascii=False))
    print(json.dumps(result, ensure_ascii=False))
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
