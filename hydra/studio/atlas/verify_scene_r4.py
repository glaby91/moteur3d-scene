#!/usr/bin/env python3
"""Reopen R4 and run 100 deterministic placement and scene-structure checks."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector


MACHINE_FLOOR=1.5
CABLE_FLOOR=8.5
EXPECTED_ASSETS=45


def collection_bounds(coll):
    bpy.context.view_layer.update()
    points=[]
    for obj in coll.all_objects:
        if obj.type not in {'MESH','CURVE','SURFACE','FONT','META'}:
            continue
        for corner in obj.bound_box:
            points.append(obj.matrix_world @ Vector(corner))
    if not points: return None
    return [min(p[i] for p in points) for i in range(3)]+[max(p[i] for p in points) for i in range(3)]


def main():
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args)!=2: raise SystemExit('Usage: verify_scene_r4.py -- BLEND_PATH OUTPUT_DIR')
    blend,out=Path(args[0]).resolve(),Path(args[1]).resolve()
    manifest=json.loads((out/'placement_manifest.json').read_text())
    summary=json.loads((out/'r4_design_summary.json').read_text())
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    checks=[]
    def add(name,passed,detail):
        checks.append({'index':len(checks)+1,'name':name,'passed':bool(passed),'detail':detail})

    assets={c.name.removeprefix('ASSET | '):c for c in bpy.data.collections if c.name.startswith('ASSET | ')}
    records={r['id']:r for r in manifest['assets']}
    asset_ids=sorted(set(records)|set(assets))
    for asset_id in asset_ids[:EXPECTED_ASSETS]:
        coll=assets.get(asset_id)
        add(f'asset {asset_id} retained',coll is not None,
            'collection present' if coll else 'missing collection')
    for asset_id in asset_ids[:EXPECTED_ASSETS]:
        coll=assets.get(asset_id); record=records.get(asset_id)
        passed=False; detail='missing collection or manifest record'
        if coll and record:
            bounds=collection_bounds(coll)
            level=record.get('r4Level')
            floor=float(record.get('floorZ',0))
            expected_level='upper_cable_gallery' if floor==CABLE_FLOOR else 'machine_hall'
            center=((bounds[0]+bounds[3])/2,(bounds[1]+bounds[4])/2) if bounds else (math.inf,math.inf)
            xy=record.get('targetCenterXY',[math.nan,math.nan])
            role=record.get('role')
            bottom_ok=(role!='floor' or (bounds is not None and abs(bounds[2]-floor)<=.025))
            passed=(abs(float(coll.get('floor_z',999))-floor)<.001 and
                    coll.get('r4_level')==level==expected_level and
                    math.hypot(center[0]-float(xy[0]),center[1]-float(xy[1]))<=.025 and bottom_ok)
            detail={'floor_m':floor,'level':level,'xy_error_m':round(math.hypot(center[0]-float(xy[0]),center[1]-float(xy[1])),5),
                    'floor_contact':bottom_ok,'bounds_m':[round(v,4) for v in bounds] if bounds else None}
        add(f'asset {asset_id} placement and floor',passed,detail)

    # Ten whole-scene assertions complete exactly 100 checks.
    elevations=manifest.get('floorElevationsM',[])
    add('exactly two named usable elevations',elevations==[MACHINE_FLOOR,CABLE_FLOOR],str(elevations))
    machine_floor=bpy.data.objects.get('R4 machine level datum floor')
    add('machine hall floor at +1.5 m',machine_floor is not None and abs(machine_floor.location.z-(MACHINE_FLOOR-.11))<.01,
        f'z_center={machine_floor.location.z if machine_floor else None}')
    cable_decks=[o for o in bpy.data.objects if o.name.startswith('R4 cable gallery deck |')]
    add('five connected cable gallery deck sections',len(cable_decks)==5 and all(abs(o.location.z-(CABLE_FLOOR-.30))<.01 for o in cable_decks),
        f'count={len(cable_decks)}; top_z={[round(o.location.z+o.dimensions.z/2,3) for o in cable_decks]}')
    upper=[a for a in manifest['assets'] if a.get('r4Level')=='upper_cable_gallery']
    add('all six electrical and ventilation assets upstairs',len(upper)==6 and
        all(float(a['floorZ'])==CABLE_FLOOR for a in upper),f'count={len(upper)}; ids={[a["id"] for a in upper]}')
    machine=[a for a in manifest['assets'] if a.get('r4Level')=='machine_hall']
    add('all other 39 assets on machine level',len(machine)==39 and
        all(float(a['floorZ'])==MACHINE_FLOOR for a in machine),f'count={len(machine)}')
    legacy=[o.name for o in bpy.data.objects if o.name.startswith('Floor -') or o.name.startswith('R3 ')]
    add('no stacked R3 floor slabs or architectural overlays remain',not legacy,
        f'remaining={legacy[:10]}')
    add('AET core machine frame and six photon pods are present',
        all(f'R4 AET {n}' in bpy.data.objects for n in ('containment plinth','lower containment ring','crown ring')) and
        sum(o.name.startswith('R4 photon module pedestal ') for o in bpy.data.objects)==6,
        'central containment and six framed conversion pods')
    trays=sum(o.name.startswith('R4 ladder tray floor ') for o in bpy.data.objects)
    add('overhead cable trays and gallery risers are present',trays==4 and
        sum(o.name.startswith('R4 enclosed gallery riser ') for o in bpy.data.objects)==9,
        f'tray_runs={trays}; wall_risers=9')
    cameras=[o for o in bpy.data.objects if o.type=='CAMERA']
    lights=[o for o in bpy.data.objects if o.type=='LIGHT']
    add('four review cameras and eleven scene lights',len(cameras)==4 and len(lights)==11,
        f'cameras={len(cameras)}; lights={len(lights)}')
    add('main scene opens on the HYDRA hero camera',bpy.context.scene.camera is not None and
        bpy.context.scene.camera.name=='Review Camera | hero',
        bpy.context.scene.camera.name if bpy.context.scene.camera else 'missing')

    failed=[c for c in checks if not c['passed']]
    result={'title':'HYDRA R4 reopened two-level placement audit',
            'decision':'PASS' if not failed and len(checks)==100 else 'REWORK_REQUIRED',
            'blendPath':str(blend),'checkCount':len(checks),'passed':len(checks)-len(failed),
            'failed':len(failed),'assetCount':len(assets),'levels_m':[MACHINE_FLOOR,CABLE_FLOOR],
            'checks':checks,'failedChecks':failed,
            'scope':summary['limitations']}
    (out/'r4_design_audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
    print(json.dumps(result,ensure_ascii=False))
    if failed or len(checks)!=100: raise SystemExit(1)


if __name__=='__main__': main()
