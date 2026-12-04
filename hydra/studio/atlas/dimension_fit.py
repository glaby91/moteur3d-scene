"""Bring a reviewed visual prototype back to its catalog envelope."""
from mathutils import Matrix, Vector
import math


def fit_scene_to_nominal(record, ports, bpy, tolerance_mm=0.5, max_scale_deviation=0.01):
    """Apply only small envelope corrections; report larger mismatches honestly.

    This is a visual-prototype correction, not a mating or CAD tolerance check.
    Corrections that would change any axis by over 1% are deferred for design
    review rather than distorting the model. Port coordinates follow an applied
    transform.
    """
    scene = bpy.context.scene

    def bounds():
        bpy.context.view_layer.update()
        depsgraph = bpy.context.evaluated_depsgraph_get()
        points = []
        for obj in scene.objects:
            if obj.type not in ("MESH", "CURVE", "FONT") or obj.get("visual_only"):
                continue
            evaluated = obj.evaluated_get(depsgraph)
            mesh = evaluated.to_mesh()
            try:
                points.extend(evaluated.matrix_world @ vertex.co for vertex in mesh.vertices)
            finally:
                evaluated.to_mesh_clear()
        if not points or any(not math.isfinite(float(c)) for p in points for c in p):
            raise ValueError("Prototype has empty or non-finite evaluated bounds")
        low = Vector(tuple(min(p[i] for p in points) for i in range(3)))
        high = Vector(tuple(max(p[i] for p in points) for i in range(3)))
        return low, high

    low, high = bounds()
    measured = high - low
    before_mm = [round(x * 1000.0, 4) for x in measured]
    dimensions_mm = record["dimensionsMm"]
    nominal = Vector((dimensions_mm["x"], dimensions_mm["y"], dimensions_mm["z"])) / 1000.0
    error_mm = Vector(tuple((measured[i] - nominal[i]) * 1000.0 for i in range(3)))
    scale = Vector((1.0, 1.0, 1.0))
    requested_scale = Vector((1.0, 1.0, 1.0))
    corrected = any(abs(error_mm[i]) > tolerance_mm for i in range(3))
    correction_deferred = False

    if corrected:
        if any(measured[i] <= 1e-9 for i in range(3)):
            raise ValueError("Cannot correct a zero-width nominal axis")
        requested_scale = Vector(tuple(nominal[i] / measured[i] for i in range(3)))
        if any(abs(requested_scale[i] - 1.0) > max_scale_deviation for i in range(3)):
            correction_deferred = True
        else:
            scale = requested_scale.copy()
            center = (low + high) * 0.5
            transform = Matrix.Translation(center) @ Matrix.Diagonal((scale.x, scale.y, scale.z, 1.0)) @ Matrix.Translation(-center)
            root = bpy.data.objects.new("Catalog envelope correction", None)
            scene.collection.objects.link(root)
            # Keep the full affine map on a parent Empty. Baking a non-uniform
            # transform into rotated objects can introduce shear that Blender
            # drops when it decomposes matrix_world back into loc/rot/scale.
            root.matrix_world = Matrix.Identity(4)
            for obj in list(scene.objects):
                if obj.type in ("MESH", "CURVE", "FONT") and not obj.get("visual_only"):
                    world = obj.matrix_world.copy()
                    obj.parent = root
                    obj.matrix_parent_inverse = Matrix.Identity(4)
                    obj.matrix_world = world
            root.matrix_world = transform
            for port in ports:
                position_key = "position" if "position" in port else "positionM" if "positionM" in port else None
                if position_key is None:
                    continue
                position = Vector(port[position_key])
                port[position_key] = list(center + (position - center) * scale)
                if "direction" in port:
                    direction = Vector(port["direction"])
                    mapped = Vector((direction.x * scale.x, direction.y * scale.y, direction.z * scale.z))
                    port["direction"] = list(mapped.normalized()) if mapped.length > 1e-12 else list(direction)
            low, high = bounds()
            measured = high - low

    final_mm = Vector(tuple(measured[i] * 1000.0 for i in range(3)))
    final_error_mm = Vector(tuple(final_mm[i] - dimensions_mm[axis] for i, axis in enumerate(("x", "y", "z"))))
    within_tolerance = all(abs(final_error_mm[i]) <= tolerance_mm for i in range(3))
    if corrected and not correction_deferred and not within_tolerance:
        raise ValueError(f"Nominal envelope correction failed: {list(final_error_mm)} mm")

    return {
        "nominalDimensionsMm": [dimensions_mm["x"], dimensions_mm["y"], dimensions_mm["z"]],
        "beforeCorrectionMm": before_mm,
        "appliedScale": [round(x, 8) for x in scale],
        "requestedScale": [round(x, 8) for x in requested_scale],
        "corrected": corrected,
        "correctionDeferred": correction_deferred,
        "withinTolerance": within_tolerance,
        "requiresDesignReview": not within_tolerance,
        "toleranceMm": tolerance_mm,
        "maxAutomaticScaleDeviation": max_scale_deviation,
        "finalErrorMm": [round(x, 5) for x in final_error_mm],
        "scope": "Visual envelope only; corrections over 1% are deferred. Interfaces and mating remain unvalidated.",
    }
