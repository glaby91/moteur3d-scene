"""Reopen a generated Blender asset and verify its saved geometry report."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0])
asset_id = args[1]
asset_dir = out / asset_id
blend_path = asset_dir / f"{asset_id}.blend"
report_path = asset_dir / "report.json"
report = json.loads(report_path.read_text())
generator_triangles = report["triangles"]

bpy.ops.wm.open_mainfile(filepath=str(blend_path))
bpy.context.view_layer.update()
depsgraph = bpy.context.evaluated_depsgraph_get()
parts = []
coords = []
for obj in bpy.context.scene.objects:
    if obj.type not in ("MESH", "CURVE", "FONT") or obj.hide_render or obj.get("visual_only"):
        continue
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        mesh.calc_loop_triangles()
        vertices = [evaluated.matrix_world @ vertex.co for vertex in mesh.vertices]
        if not vertices or any(not math.isfinite(float(axis)) for vertex in vertices for axis in vertex):
            raise ValueError(f"Invalid evaluated mesh: {obj.name}")
        coords.extend(vertices)
        parts.append({"name": obj.name, "triangles": len(mesh.loop_triangles)})
    finally:
        evaluated.to_mesh_clear()

if not parts or not coords:
    raise ValueError(f"No evaluated geometry in {blend_path}")
triangles = sum(part["triangles"] for part in parts)
if triangles != generator_triangles:
    raise ValueError(f"Saved mesh triangle count {triangles} differs from report {generator_triangles}")

low = Vector(tuple(min(vertex[i] for vertex in coords) for i in range(3)))
high = Vector(tuple(max(vertex[i] for vertex in coords) for i in range(3)))
saved_bounds = [list(low), list(high)]
reported_bounds = report["actualBoundsM"]
bounds_error = [max(abs(saved_bounds[k][i] - reported_bounds[k][i]) for k in (0, 1)) * 1000.0 for i in range(3)]
if any(value > 0.5 for value in bounds_error):
    raise ValueError(f"Saved geometry bounds differ from report by over 0.5 mm: {bounds_error}")

report["postSaveAudit"] = {
    "blenderVersion": bpy.app.version_string,
    "reopenedSavedBlend": True,
    "trianglesRecounted": triangles,
    "generatorTriangleCountMatched": True,
    "boundsErrorMm": [round(value, 6) for value in bounds_error],
}
report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
print(asset_id, triangles, [round(value * 1000.0, 3) for value in (high - low)], flush=True)
