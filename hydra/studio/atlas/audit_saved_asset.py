"""Recount an exported Atlas asset from its saved .blend file."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0])
asset_id = args[1]
blend_path = out / f"{asset_id}.blend"
report_path = out / "report.json"
report = json.loads(report_path.read_text())
generator_triangles = report.get("triangles")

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
        parts.append({
            "name": obj.name,
            "triangles": len(mesh.loop_triangles),
            "materials": [material.name for material in obj.data.materials],
        })
    finally:
        evaluated.to_mesh_clear()

if not parts or not coords:
    raise ValueError(f"No evaluated asset geometry in {blend_path}")

low = Vector(tuple(min(vertex[i] for vertex in coords) for i in range(3)))
high = Vector(tuple(max(vertex[i] for vertex in coords) for i in range(3)))
size_mm = (high - low) * 1000.0
nominal = report["dimensionsMm"]
nominal_mm = Vector(tuple(nominal[axis] for axis in ("x", "y", "z")))
error_mm = size_mm - nominal_mm
within_tolerance = all(abs(error_mm[i]) <= 0.5 for i in range(3))
if generator_triangles != sum(part["triangles"] for part in parts):
    raise ValueError("Post-save evaluated triangle recount differs from generator report")

report["generatorTriangleCount"] = generator_triangles
report["parts"] = parts
report["triangles"] = sum(part["triangles"] for part in parts)
report["actualBoundsM"] = [list(low), list(high)]
report["actualSizeMm"] = list(size_mm)
report["postSaveRecount"] = {
    "blenderVersion": bpy.app.version_string,
    "evaluatedFromSavedBlend": True,
    "dimensionErrorMm": [round(value, 6) for value in error_mm],
    "dimensionToleranceMm": 0.5,
    "withinCatalogTolerance": within_tolerance,
    "requiresDesignReview": not within_tolerance,
    "trianglesRecounted": report["triangles"],
    "generatorTriangleCountMatched": True,
}
report["envelopeCorrection"]["postSaveWithinTolerance"] = within_tolerance
report["envelopeCorrection"]["postSaveErrorMm"] = [round(value, 6) for value in error_mm]
report["envelopeCorrection"]["requiresDesignReview"] = not within_tolerance
report["validationEvidence"] = list(dict.fromkeys(report.get("validationEvidence", []) + [
    "saved blend reopened; evaluated dimensions and triangles recounted",
    "evaluated triangles recounted from saved blend",
]))
report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
print(asset_id, report["triangles"], list(size_mm), flush=True)
