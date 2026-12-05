#!/usr/bin/env python3
"""Reopen a HYDRA R2 Blender scene and verify its saved placements and review rig."""
import bpy
import json
import sys
from pathlib import Path
from mathutils import Vector


def bounds(objects):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    lo=[float('inf')]*3; hi=[float('-inf')]*3; found=False
    for obj in objects:
        if obj.type not in {'MESH','CURVE','SURFACE','FONT','META'}: continue
        ev=obj.evaluated_get(deps)
        if ev.type=='MESH': points=(ev.matrix_world @ Vector(c) for c in ev.bound_box)
        else:
            mesh=ev.to_mesh(); points=(ev.matrix_world @ v.co for v in mesh.vertices)
        for point in points:
            found=True
            for i,value in enumerate(point):
                lo[i]=min(lo[i],value); hi[i]=max(hi[i],value)
        if ev.type!='MESH': ev.to_mesh_clear()
    if not found: return None
    return (*lo,*hi)


def main():
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args)!=2: raise SystemExit('Usage: verify_scene_r2.py -- BLEND_PATH OUTPUT_DIR')
    blend=Path(args[0]).resolve(); out=Path(args[1]).resolve()
    manifest=json.loads((out/'placement_manifest.json').read_text())
    audit=json.loads((out/'100_pass_audit.json').read_text())
    expected=sorted(a['id'] for a in manifest['assets'])
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    errors=[]; verified=[]
    for aid in expected:
        coll=bpy.data.collections.get('ASSET | '+aid)
        if coll is None:
            errors.append(f'missing collection: {aid}'); continue
        objects=list(coll.objects)
        b=bounds(objects)
        if b is None:
            errors.append(f'no evaluated mesh bounds: {aid}'); continue
        floor=float(coll.get('floor_z',0)); offset=float(coll.get('z_offset_m',0))
        error=b[2]-(floor+offset)
        if abs(error)>.02: errors.append(f'{aid} bottom offset {error:.4f} m')
        verified.append({'id':aid,'bottomErrorM':round(error,6),'meshObjects':sum(o.type=='MESH' for o in objects)})
    camera_names=sorted(o.name for o in bpy.data.objects if o.type=='CAMERA')
    required_cameras={f'Review Camera | {n}' for n in ('hero','top','section','foyer','controls','energy','process')}
    missing_cameras=sorted(required_cameras-set(camera_names))
    if missing_cameras: errors.append('missing review cameras: '+', '.join(missing_cameras))
    if bpy.context.scene.camera is None or bpy.context.scene.camera.name!='Review Camera | hero':
        errors.append('active camera is not the hero review camera')
    lights=sum(o.type=='LIGHT' for o in bpy.data.objects)
    if lights<10: errors.append(f'only {lights} lights in saved scene')
    if len(expected)!=45 or len(verified)!=45: errors.append(f'expected 45 assets; verified {len(verified)}')
    if len(audit.get('checks',[]))!=100 or audit.get('passed')!=100 or audit.get('failed')!=0:
        errors.append('100-pass audit is incomplete or has failures')
    result={'title':'HYDRA R2 saved Blender scene reopen verification','decision':'PASS' if not errors else 'REWORK_REQUIRED',
            'blendPath':str(blend),'assetCount':len(verified),'assets':verified,
            'cameraCount':len(camera_names),'activeCamera':bpy.context.scene.camera.name if bpy.context.scene.camera else None,
            'lightCount':lights,'layoutAuditChecks':len(audit.get('checks',[])),
            'layoutAuditPassed':audit.get('passed'),'layoutAuditFailed':audit.get('failed'),'errors':errors}
    (out/'saved_blend_reopen_audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
    summary_path=out/'scene_summary.json'
    summary=json.loads(summary_path.read_text()) if summary_path.exists() else {}
    summary.update({'savedBlendReopened':not errors,'reopenVerifierDecision':result['decision'],
                    'reopenVerifiedAssetCount':len(verified),'reopenCameraCount':len(camera_names),
                    'reopenLightCount':lights})
    summary_path.write_text(json.dumps(summary,indent=2,ensure_ascii=False))
    print(json.dumps(result,ensure_ascii=False))
    if errors: raise SystemExit(1)


if __name__=='__main__': main()
