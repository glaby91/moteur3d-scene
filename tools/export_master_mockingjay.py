"""Create the compact V17.647 scene mesh from the UHD master GLB.

Run with Blender 4.x:
  blender -b --python export_master_mockingjay.py -- --master MASTER.glb \
      --meshbin OUT.meshbin.z --features OUT-features.json --report OUT-report.json

The source master is 2.2M triangles. A seam-aware collapse reduction keeps the
engraved feathers while making the scene practical for the V17 runtime.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import zlib
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


PATCH_REVISION = "V17.647"
DECIMATE_RATIO = 0.03
RELIEF_SCALE = [12.5, 12.5, 3.0]
RELIEF_POSITION = [0.0, 11.8, -3.14]

# These paths follow the etched flight feathers and tail feathers in the master
# relief preview (1250 x 1060 px). The BVH drops any point that misses the bird.
WING_PATHS = [
    [(795, 290), (1200, 172)],
    [(805, 310), (1212, 238)],
    [(810, 328), (1198, 306)],
    [(800, 345), (1155, 374)],
    [(782, 365), (1100, 430)],
]
TAIL_PATHS = [
    [(610, 682), (420, 934)],
    [(621, 690), (500, 960)],
    [(630, 690), (690, 968)],
    [(639, 680), (835, 924)],
]
MOUNT_PIXELS = [(520, 50), (730, 50)]


def require(ok: bool, message: str):
    if not ok:
        raise ValueError(message)


def parse_args():
    import sys
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--master", required=True, type=Path)
    parser.add_argument("--meshbin", required=True, type=Path)
    parser.add_argument("--features", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--dense-features", action="store_true",
                        help="Trace a denser second-pass LED map while leaving the V17.647 map unchanged by default")
    return parser.parse_args(argv)


def read_master(path: Path):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(path))
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name != "Cube"]
    require(len(objects) >= 1, "The master GLB has no bird mesh")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = "V17.647 master mockingjay"
    bpy.context.view_layer.update()
    return obj


def reduce_mesh(obj):
    source_faces = len(obj.data.polygons)
    require(source_faces >= 1_000_000, f"Unexpected master mesh size: {source_faces}")
    modifier = obj.modifiers.new("V17.647 seam-aware detail reduction", "DECIMATE")
    modifier.decimate_type = "COLLAPSE"
    modifier.ratio = DECIMATE_RATIO
    modifier.use_collapse_triangulate = True
    modifier.delimit = {"SEAM", "MATERIAL"}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph)
    require(mesh is not None, "Blender could not evaluate the reduced master")
    require(len(mesh.polygons) >= 60_000, "The reduced master lost too much sculpt detail")
    require(len(mesh.polygons) <= 79_000, "The reduced master exceeds the native imported-mesh face budget")
    require(mesh.uv_layers.active is not None, "The master UV map was lost during reduction")
    return evaluated, mesh, source_faces


def source_to_warp(v, max_depth):
    # Master axes are width=X, front/back=Y, height=Z. The sculpted front points
    # toward -Y, so reverse depth to place that face at WARP's camera-facing +Z.
    return (float(v.x), float(v.z), float(max_depth - v.y))


def pack_mesh(obj, mesh, max_depth, destination: Path):
    uv_layer = mesh.uv_layers.active.data
    world = obj.matrix_world
    vertices = []
    uvs = []
    faces = []
    lut = {}
    for polygon in mesh.polygons:
        loops = list(polygon.loop_indices)
        if len(loops) < 3:
            continue
        # Decimate is configured to triangulate, but fan-triangulate defensively.
        for tri in range(1, len(loops) - 1):
            tri_loops = [loops[0], loops[tri], loops[tri + 1]]
            face = []
            for li in tri_loops:
                vi = mesh.loops[li].vertex_index
                uv = uv_layer[li].uv
                # The collapse modifier can return a few ulps outside the
                # master's [0,1] UV tile after interpolating at its boundary.
                u, v = float(uv.x), float(uv.y)
                require(-1e-4 <= u <= 1.0001 and -1e-4 <= v <= 1.0001,
                        f"Master UV escaped its source tile: {(u, v)}")
                u, v = min(1.0, max(0.0, u)), min(1.0, max(0.0, v))
                key = (vi, round(u, 7), round(v, 7))
                out_i = lut.get(key)
                if out_i is None:
                    p = world @ mesh.vertices[vi].co
                    vertices.append(source_to_warp(p, max_depth))
                    uvs.append((u, v))
                    out_i = len(vertices) - 1
                    lut[key] = out_i
                face.append(out_i)
            # X/Z/-Y preserves outward winding from the master's -Y front.
            faces.append(tuple(face))

    require(vertices and faces, "Reduced mesh produced no triangles")
    require(len(vertices) < 2**32, "Reduced mesh exceeds the 32-bit index limit")
    require(all(math.isfinite(c) for p in vertices for c in p), "Non-finite master vertex")
    require(all(0 <= u <= 1 and 0 <= v <= 1 for u, v in uvs), "Master UV outside 0..1")
    positive = 0
    area_ok = 0
    degenerate = 0
    clean_faces = []
    for a_i, b_i, c_i in faces:
        a, b, c = vertices[a_i], vertices[b_i], vertices[c_i]
        ux, uy, uz = (b[j] - a[j] for j in range(3))
        vx, vy, vz = (c[j] - a[j] for j in range(3))
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        if nx * nx + ny * ny + nz * nz <= 1e-14:
            degenerate += 1
            continue
        area_ok += 1
        positive += nz > 1e-8
        clean_faces.append((a_i, b_i, c_i))
    require(degenerate <= max(100, int(len(faces) * 0.001)), "Reduced master contains too many degenerate triangles")
    faces = clean_faces
    require(area_ok == len(faces) and positive > int(len(faces) * 0.25),
            f"Master front winding does not face the exterior ({positive}/{len(faces)} +Z faces)")

    raw = bytearray(struct.pack("<8sIIIII", b"CSEJAY2\0", 2, len(vertices), len(faces) * 3, 0, 0))
    for p in vertices:
        raw.extend(struct.pack("<3f", *p))
    for uv in uvs:
        raw.extend(struct.pack("<2f", *uv))
    for face in faces:
        raw.extend(struct.pack("<3I", *face))
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(zlib.compress(raw, 9))
    return vertices, uvs, faces, positive, degenerate, len(raw)


def pixel_to_source(px, py):
    # The master preview spans approximately 1250 px across a 1 m source.
    return (px - 625.0) / 1250.0, (527.0 - py) / 1320.0


def build_feature_points(mesh, obj, max_depth, features_path: Path, dense=False):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bvh = BVHTree.FromBMesh(bm)
    points = []

    def try_pixel(px, py, tag):
        x, z = pixel_to_source(px, py)
        location, normal, face_index, distance = bvh.ray_cast(Vector((x, -0.12, z)), Vector((0, 1, 0)), 0.25)
        if location is None:
            return
        # Convert the hit to WARP's local X/Y/Z. The final patch adds a small
        # camera-side offset so the lens is seated into the bronze relief.
        local = source_to_warp(obj.matrix_world @ location, max_depth)
        points.append({"local": [round(x, 7) for x in local], "feature": tag})

    wing_samples = ((0.12, 0.20, 0.28, 0.36, 0.44, 0.52, 0.60, 0.68, 0.76, 0.84, 0.92)
                    if dense else (0.32, 0.50, 0.68, 0.86))
    tail_samples = ((0.12, 0.22, 0.32, 0.42, 0.52, 0.62, 0.72, 0.82, 0.92)
                    if dense else (0.34, 0.56, 0.78))
    for side in (-1, 1):
        for a, b in WING_PATHS:
            if side < 0:
                a, b = (1250 - a[0], a[1]), (1250 - b[0], b[1])
            for t in wing_samples:
                try_pixel(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, "wing-feather")
        for a, b in TAIL_PATHS:
            if side < 0:
                a, b = (1250 - a[0], a[1]), (1250 - b[0], b[1])
            for t in tail_samples:
                try_pixel(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, "tail-feather")

    # Two narrow suspension hooks meet the raised upper ring from the transom.
    mounts = []
    for px, py in MOUNT_PIXELS:
        x, z = pixel_to_source(px, py)
        location, normal, face_index, distance = bvh.ray_cast(Vector((x, -0.12, z)), Vector((0, 1, 0)), 0.25)
        require(location is not None, f"Suspension hook does not meet the master ring at {(px, py)}")
        mounts.append({"local": [round(c, 7) for c in source_to_warp(obj.matrix_world @ location, max_depth)],
                       "anchor": [round(math.copysign(1.05, x), 5), 16.95, -3.88]})

    # Unique near-coincident rays can occur where mirrored feathers overlap.
    dedup = {}
    for item in points:
        k = tuple(round(v, 5) for v in item["local"])
        dedup.setdefault(k, item)
    points = list(dedup.values())
    if dense:
        require(110 <= len(points) <= 190, f"Expected 110–190 sparkling inlays on the bird, got {len(points)}")
    else:
        require(48 <= len(points) <= 70, f"Expected 48–70 inset LEDs on the bird, got {len(points)}")
    bm.free()
    features_path.parent.mkdir(parents=True, exist_ok=True)
    features_path.write_text(json.dumps({"format": "csejay-features-v1", "leds": points, "suspension": mounts},
                                        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(points), mounts


def main():
    args = parse_args()
    source_bytes = args.master.read_bytes()
    source_sha = hashlib.sha256(source_bytes).hexdigest()
    obj = read_master(args.master)
    original = obj.data
    original_bounds = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    min_depth = min(p.y for p in original_bounds)
    max_depth = max(p.y for p in original_bounds)
    evaluated, mesh, source_faces = reduce_mesh(obj)
    verts, uvs, faces, outward, degenerate, raw_bytes = pack_mesh(obj, mesh, max_depth, args.meshbin)
    led_count, mounts = build_feature_points(mesh, obj, max_depth, args.features,
                                             dense=args.dense_features)
    report = {
        "revision": PATCH_REVISION,
        "featureRevision": "V17.648" if args.dense_features else PATCH_REVISION,
        "source": args.master.name,
        "sourceSha256": source_sha,
        "sourceVertices": len(original.vertices),
        "sourceTriangles": source_faces,
        "reductionRatio": DECIMATE_RATIO,
        "verticesWithUVSeams": len(verts),
        "triangles": len(faces),
        "discardedDegenerateTriangles": degenerate,
        "outwardPositiveZTriangles": outward,
        "uvPerVertex": len(uvs) == len(verts),
        "masterBoundsMeters": [
            [min(p.x for p in original_bounds), max(p.x for p in original_bounds)],
            [min(p.z for p in original_bounds), max(p.z for p in original_bounds)],
            [min_depth, max_depth],
        ],
        "featureLedCount": led_count,
        "featureDensity": "sparkle-dense" if args.dense_features else "master-baseline",
        "suspensionPoints": mounts,
        "rawMeshBytes": raw_bytes,
        "compressedMeshBytes": args.meshbin.stat().st_size,
        "method": "Blender seam-aware collapse reduction from the UHD master; no resculpt or generated substitute.",
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    evaluated.to_mesh_clear()


if __name__ == "__main__":
    main()
