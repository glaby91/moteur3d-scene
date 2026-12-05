#!/usr/bin/env python3
"""Render clean Eevee review images from the R3 HYDRA scene file."""
import bpy
import os
import sys
from pathlib import Path


def main():
    args = sys.argv[sys.argv.index('--') + 1:]
    if len(args) < 2:
        raise SystemExit('Usage: render_scene_r3.py -- BLEND_PATH OUTPUT_DIR [VIEW ...]')
    blend = Path(args[0]).resolve()
    out = Path(args[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    views = args[2:] or ['hero', 'section', 'controls', 'rotor', 'filter', 'energy', 'process']
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    scene = bpy.context.scene
    # Cycles CPU avoids headless EGL failures and gives deterministic review renders.
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = max(1, int(os.environ.get('HYDRA_SAMPLES', '64')))
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .025
    # Use OIDN where the installed Blender build provides it; local stripped
    # builds expose no denoiser enum and stay on the deterministic raw path.
    scene.cycles.use_denoising = False
    denoiser_property = scene.cycles.bl_rna.properties.get('denoiser')
    denoisers = ({item.identifier for item in denoiser_property.enum_items}
                 if denoiser_property is not None else set())
    if 'OPENIMAGEDENOISE' in denoisers:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
        scene.cycles.use_denoising = True
    print('R3_DENOISING', scene.cycles.use_denoising,
          scene.cycles.denoiser if scene.cycles.use_denoising else 'unavailable', flush=True)
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = max(
        1, min(100, int(os.environ.get('HYDRA_RESOLUTION_PERCENTAGE', '100'))))
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    for name in views:
        camera = bpy.data.objects.get('Review Camera | '+name)
        if camera is None:
            raise RuntimeError('Missing review camera: '+name)
        hidden = []
        if name in {'hero', 'section'}:
            # Keep the complete building in the saved scene, while opening
            # stacked levels for the two architectural review cameras.
            for obj in bpy.data.objects:
                is_slab = obj.name.startswith('Floor ') and (
                    ' wing' in obj.name or obj.name.endswith(' full'))
                if is_slab or obj.name.startswith('R3 floor seam '):
                    obj.hide_render = True
                    hidden.append(obj)
        if name == 'section':
            for obj in bpy.data.objects:
                if obj.name.startswith('Front cutaway pier') or obj.name == 'East retaining wall':
                    obj.hide_render = True
                    hidden.append(obj)
            for coll in bpy.data.collections:
                if coll.name.startswith('ASSET | ') and abs(float(coll.get('floor_z', 999))-1.5) < .001:
                    for obj in coll.objects:
                        obj.hide_render = True
                        hidden.append(obj)
        if name == 'hero':
            # The hero is an intentional two-face cutaway so the interior reads clearly.
            east_wall = bpy.data.objects.get('East retaining wall')
            if east_wall is not None:
                east_wall.hide_render = True
                hidden.append(east_wall)
        if name == 'controls':
            # Present the control bay as an interior cutaway, past the front pier and side wall.
            for object_name in ('Front cutaway pier 0 -6.0', 'Control bay east wall'):
                obj = bpy.data.objects.get(object_name)
                if obj is not None:
                    obj.hide_render = True
                    hidden.append(obj)
        if name == 'energy':
            # Open the energy room from the south and lift the camera above the core.
            for name_to_hide in ('Floor -21 south wing', 'East retaining wall'):
                obj = bpy.data.objects.get(name_to_hide)
                if obj is not None:
                    obj.hide_render = True
                    hidden.append(obj)
            for obj in bpy.data.objects:
                if obj.name.startswith('Front cutaway pier'):
                    obj.hide_render = True
                    hidden.append(obj)
        if name == 'process':
            # Remove the near partition so the whole thermal train is visible.
            for name_to_hide in ('Process bay south wall east', 'Process bay south wall west',
                                 'Process bay east wall'):
                obj = bpy.data.objects.get(name_to_hide)
                if obj is not None:
                    obj.hide_render = True
                    hidden.append(obj)
        if name in {'rotor', 'filter'}:
            # Open a camera-only glass bay so each machine is plainly visible.
            wall_prefix = 'R3 '+name+' cell south wall | '
            for obj in bpy.data.objects:
                if obj.name.startswith(wall_prefix):
                    obj.hide_render = True
                    hidden.append(obj)
            # Camera-only opening above each machine; full floor slabs remain
            # untouched in the native project.
            overhead_tiles = ('Floor -6 north wing',
                              'Floor -6 west wing' if name == 'rotor' else
                              'Floor -6 east wing')
            for object_name in overhead_tiles:
                obj = bpy.data.objects.get(object_name)
                if obj is not None:
                    obj.hide_render = True
                    hidden.append(obj)
            if name == 'filter':
                for obj in bpy.data.objects:
                    if obj.name.startswith('R3 filter rig ') and 'glass' in obj.name:
                        obj.hide_render = True
                        hidden.append(obj)
            for obj in bpy.data.objects:
                if obj.name.startswith('Front cutaway pier'):
                    obj.hide_render = True
                    hidden.append(obj)
        scene.camera = camera
        scene.render.filepath = str(out/(name+'.png'))
        print('R3_RENDER_START', name, flush=True)
        bpy.ops.render.render(write_still=True)
        print('R3_RENDER_DONE', name, flush=True)
        for obj in hidden:
            obj.hide_render = False
    scene.camera = bpy.data.objects['Review Camera | hero']
    scene.render.filepath = '//'


if __name__ == '__main__':
    main()
