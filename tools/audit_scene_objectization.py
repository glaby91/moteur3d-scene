#!/usr/bin/env python3
"""Read-only inventory of legacy WARP scene objects and exact triangle duplicates.

Usage:
  python tools/audit_scene_objectization.py PATH/TO/SCENE_ROOT
  python tools/audit_scene_objectization.py PATH/TO/SCENE_ROOT --json audit.json

SCENE_ROOT is the extracted package root containing benchmark-civic/scene.json.
No scene files are modified. Exact duplicate means identical world-space triangle
vertices after 1e-5 m quantization; ordinary touching/intersection is not counted.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path


def load(path: Path):
    with path.open("r", encoding="utf-8-sig") as stream:
        return json.load(stream)


def world_vertex(vertex, instance):
    size = instance.get("size", [1.0, 1.0, 1.0])
    position = instance.get("position", [0.0, 0.0, 0.0])
    angle = math.radians(instance.get("rotationY", 0.0))
    x, y, z = (vertex[i] * size[i] for i in range(3))
    c, s = math.cos(angle), math.sin(angle)
    return (position[0] + x*c + z*s,
            position[1] + y,
            position[2] - x*s + z*c)


def qpoint(point):
    return tuple(round(value, 5) for value in point)


def triangle_key(points):
    return tuple(sorted(qpoint(point) for point in points))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene_root", type=Path)
    parser.add_argument("--json", type=Path, help="write the inventory report here")
    args = parser.parse_args()
    root = args.scene_root
    scene_path = root / "benchmark-civic" / "scene.json"
    if not scene_path.is_file():
        raise SystemExit(f"scene not found: {scene_path}")
    scene = load(scene_path)

    meshes = {}
    instances = []
    geometry_docs = []
    instance_docs = []
    seen_docs = set()
    for sector in scene.get("sectors", []):
        for relative in sector.get("geometry", []):
            path = (root / "benchmark-civic" / relative).resolve()
            if path in seen_docs:
                continue
            seen_docs.add(path)
            doc = load(path)
            geometry_docs.append(str(path.relative_to(root.resolve())))
            for mesh in doc.get("meshes", []):
                mesh_id = mesh.get("id")
                if mesh_id:
                    meshes[mesh_id] = mesh
        for relative in sector.get("instances", []):
            path = (root / "benchmark-civic" / relative).resolve()
            if path in seen_docs:
                continue
            seen_docs.add(path)
            doc = load(path)
            instance_docs.append(str(path.relative_to(root.resolve())))
            instances.extend(doc.get("instances", []))

    instance_ids = Counter(item.get("id", "<missing>") for item in instances)
    mesh_use = Counter(item.get("geometry", "<missing>") for item in instances)
    by_parent = Counter(item.get("parent", "<no-parent>") for item in instances)
    triangles = defaultdict(list)
    mesh_triangle_counts = {}
    unsupported = Counter()
    for item in instances:
        mesh_id = item.get("geometry")
        mesh = meshes.get(mesh_id)
        if mesh is None:
            unsupported["unresolved geometry reference"] += 1
            continue
        vertices = mesh.get("vertices")
        faces = mesh.get("faces")
        if not isinstance(vertices, list) or not isinstance(faces, list):
            unsupported[mesh.get("type", "procedural/unknown")] += 1
            continue
        mesh_triangle_counts[mesh_id] = len(faces)
        for face_index, face in enumerate(faces):
            if len(face) != 3 or any(not isinstance(i, int) or i < 0 or i >= len(vertices) for i in face):
                unsupported["invalid/non-triangle face"] += 1
                continue
            points = [world_vertex(vertices[i], item) for i in face]
            triangles[triangle_key(points)].append({
                "instance": item.get("id", "<missing>"),
                "geometry": mesh_id,
                "face": face_index,
            })

    duplicates = [entries for entries in triangles.values() if len(entries) > 1]
    repeated_meshes = [
        {"geometry": mesh_id, "instanceCount": count, "triangleCountPerMesh": mesh_triangle_counts.get(mesh_id)}
        for mesh_id, count in mesh_use.items() if count > 1
    ]
    report = {
        "sceneRevision": scene.get("revision"),
        "sceneName": scene.get("name"),
        "sectorCount": len(scene.get("sectors", [])),
        "geometryDocumentCount": len(geometry_docs),
        "instanceDocumentCount": len(instance_docs),
        "meshDefinitionCount": len(meshes),
        "sceneInstanceCount": len(instances),
        "uniqueInstanceIdCount": len(instance_ids),
        "duplicateInstanceIds": {key: count for key, count in instance_ids.items() if count > 1},
        "reusedGeometryDefinitions": repeated_meshes,
        "parentInstanceCounts": dict(by_parent),
        "triangleMeshInstanceCount": sum(1 for item in instances if item.get("geometry") in meshes),
        "trianglesCompared": sum(len(mesh.get("faces", [])) for mesh in meshes.values()),
        "exactDuplicateTriangleCount": len(duplicates),
        "exactDuplicateTriangleExamples": duplicates[:100],
        "unsupportedGeometryCounts": dict(unsupported),
        "limits": [
            "Exact duplicates are tested in world coordinates after 1e-5 m quantization.",
            "Intersecting or coplanar-but-differently-triangulated surfaces are not counted as exact duplicates.",
            "Procedural primitives and nested transforms need backend-specific expansion before triangle parity is complete.",
            "This is an inventory only; it does not rewrite, merge, or delete scene data."
        ]
    }
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
