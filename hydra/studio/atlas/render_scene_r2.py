#!/usr/bin/env python3
"""Render selected review cameras from a saved HYDRA R2 Blender scene."""
import bpy
import sys
from pathlib import Path


def main():
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args)<2: raise SystemExit('Usage: render_scene_r2.py -- BLEND_PATH OUTPUT_DIR [VIEW ...]')
    blend=Path(args[0]).resolve(); out=Path(args[1]).resolve(); out.mkdir(parents=True,exist_ok=True)
    views=args[2:] or ['hero','top','section','foyer','controls','energy','process']
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    scene=bpy.context.scene
    scene.render.engine='CYCLES'; scene.cycles.samples=48; scene.cycles.use_denoising=False
    scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'; scene.view_settings.view_transform='AgX'
    for name in views:
        cam=bpy.data.objects.get('Review Camera | '+name)
        if cam is None: raise RuntimeError('Missing review camera: '+name)
        hidden=[]
        if name=='section':
            for obj in bpy.data.objects:
                if obj.name.startswith('Floor 1.5 '): obj.hide_render=True; hidden.append(obj)
            for coll in bpy.data.collections:
                if coll.name.startswith('ASSET | ') and abs(float(coll.get('floor_z',999))-1.5)<.001:
                    for obj in coll.objects: obj.hide_render=True; hidden.append(obj)
        scene.camera=cam; scene.render.filepath=str(out/(name+'.png'))
        print('RENDER_START',name,flush=True)
        bpy.ops.render.render(write_still=True)
        print('RENDER_DONE',name,flush=True)
        for obj in hidden: obj.hide_render=False


if __name__=='__main__': main()
