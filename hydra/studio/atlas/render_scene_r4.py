#!/usr/bin/env python3
"""Render Blender review images for the two-level HYDRA R4 scene."""
import bpy
import os
import sys
from pathlib import Path
from mathutils import Vector


def main():
    args=sys.argv[sys.argv.index('--')+1:]
    if len(args)<2: raise SystemExit('Usage: render_scene_r4.py -- BLEND_PATH OUTPUT_DIR [VIEW ...]')
    blend,out=Path(args[0]).resolve(),Path(args[1]).resolve(); out.mkdir(parents=True,exist_ok=True)
    views=args[2:] or ['hero','exterior','interior','cables']
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.render.engine='CYCLES'; scene.cycles.device='CPU'
    scene.cycles.samples=max(1,int(os.environ.get('HYDRA_SAMPLES','48')))
    scene.cycles.use_adaptive_sampling=True; scene.cycles.adaptive_threshold=.03
    # This local Blender build lacks OpenImageDenoise; disabling it avoids a
    # render-time failure. Final review renders use enough samples for clean output.
    scene.cycles.use_denoising=False
    scene.render.resolution_x=1920; scene.render.resolution_y=1080
    scene.render.resolution_percentage=max(1,min(100,int(os.environ.get('HYDRA_RESOLUTION_PERCENTAGE','100'))))
    scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='AgX'
    hide_prefixes=(
        'R4 facade central glass bay ','R4 facade central pier ','R4 facade central front',
        'R4 wing window ','R4 wing window sill ','R4 wing facade pier ',
        'R4 central front header','R4 central HYDRA tower front header',
        'R4 front wing base band','R4 front wing upper band',
        'R4 entrance portal','R4 entrance glazed door leaf ','R4 entrance bronze mullion ',
        'R4 entrance transom','R4 HYDRA mosaic backing','R4 mosaic vertical bronze frame ',
        'R4 mosaic horizontal bronze frame ','R4 photon mosaic ','R4 mural photon ',
        'R4 mural ray ','R4 HYDRA facade name','R4 facade subline','R4 tower crown beam',
        'R4 roofline blade ','R4 central hall roof slab','R4 west wing roof slab','R4 east wing roof slab')
    optional_hide={
        'hero':(),
        'exterior':(),
        'interior':('R4 west wing solid end wall','R4 east wing solid end wall','R4 rear nave wall'),
        'cables':('R4 east wing solid end wall','R4 west wing solid end wall','R4 rear nave wall'),
    }
    for name in views:
        camera=bpy.data.objects.get('Review Camera | '+name)
        if camera is None: raise RuntimeError(f'Missing review camera: {name}')
        if name in {'interior','cables'}:
            if name=='interior':
                camera.location=(80,-110,85)
                camera.data.ortho_scale=122
                target=Vector((0,0,6.5))
            else:
                camera.location=(58,-18,14.2)
                camera.data.ortho_scale=46
                target=Vector((32,5,9.3))
            camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        hidden=[]
        if name in {'interior','cables'}:
            for obj in bpy.data.objects:
                if obj.name.startswith(hide_prefixes) or obj.name in optional_hide[name]:
                    obj.hide_render=True; hidden.append(obj)
        if name=='cables':
            for coll in bpy.data.collections:
                if coll.name.startswith('ASSET | ') and abs(float(coll.get('floor_z',999))-1.5)<.001:
                    for obj in list(coll.all_objects):
                        if obj is not None and not obj.hide_render: obj.hide_render=True; hidden.append(obj)
            for obj in bpy.data.objects:
                if obj.name.startswith(('R4 photon','R4 AET','R4 process','R4 rotor','R4 filter',
                                        'R4 machine status','R4 monumental entrance step','R4 HYDRA monument')):
                    if not obj.hide_render: obj.hide_render=True; hidden.append(obj)
                if obj.name in {'R4 machine level datum floor','R4 machine hall foundation plinth'}:
                    obj.hide_render=True; hidden.append(obj)
        scene.camera=camera
        scene.render.filepath=str(out/(name+'.png'))
        print('R4_RENDER_START',name,flush=True)
        bpy.ops.render.render(write_still=True)
        print('R4_RENDER_DONE',name,flush=True)
        for obj in hidden: obj.hide_render=False
    scene.camera=bpy.data.objects['Review Camera | hero']
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))


if __name__=='__main__': main()
