"""Render review views from an already tracked Blender asset without changing it."""
import bpy
import json
import math
import sys
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0])
asset_id = args[1]
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.frame_set(1)
scene.render.engine = "CYCLES"
scene.cycles.samples = 96
# Some headless Blender builds are compiled without OpenImageDenoise.
scene.cycles.use_denoising = False
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100

cameras = {o.name.lower(): o for o in bpy.data.objects if o.type == "CAMERA"}
views = [("hero", "hero"), ("front", "front"), ("top", "top")]
used = set()
rendered = []
for view, token in views:
    camera = next((obj for name, obj in cameras.items() if token in name), None)
    if camera is None or camera.name in used:
        continue
    used.add(camera.name)
    scene.camera = camera
    scene.render.filepath = str(out / f"{view}.png")
    bpy.ops.render.render(write_still=True)
    rendered.append({"view": view, "camera": camera.name})

assert rendered, "No review cameras found in tracked Blender asset"
scene.camera = next(iter(cameras.values()))
bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{asset_id}_R8E.blend"))
objects = [o for o in scene.objects if o.type in {"MESH", "CURVE", "FONT"}]
report = {
    "id": asset_id,
    "source": bpy.data.filepath,
    "revision": "R8E",
    "status": "RENDERED_UNREVIEWED",
    "blenderVersion": bpy.app.version_string,
    "objectCount": len(objects),
    "reviewViews": rendered,
    "limitations": "Re-render of the tracked concept source; no assembly, manufacturing, or functional validation implied.",
}
(out / "review-render.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
