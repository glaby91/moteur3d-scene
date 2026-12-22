#!/usr/bin/env python3
"""Inventory a legacy V17 scene and measure exact triangle duplication.

Usage:
  python tools/audit_scene_objectization.py PATH/TO/SCENE_ROOT
  python tools/audit_scene_objectization.py PATH/TO/SCENE_ROOT --json audit.json

The audit is read-only. Exact duplicate means identical world-space triangle
vertices after 1e-5 m quantization. It separates duplicates inside one source
instance from overlaps between distinct instances and counts the expanded
triangle workload independently from unique mesh definitions.
"""
from __future__ import annotations

import argparse
import heapq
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
    x, y, z = (float(vertex[i]) * float(size[i]) for i in range(3))
    c, s = math.cos(angle), math.sin(angle)
    return (position[0] + x * c + z * s,
            position[1] + y,
            position[2] - x * s + z * c)


def qpoint(point):
    return tuple(round(value, 5) for value in point)


def triangle_key(points):
    return tuple(sorted(qpoint(point) for point in points))


def triangle_metrics(points):
    def distance(a, b):
        return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))
    edges = [distance(points[0], points[1]), distance(points[1], points[2]),
             distance(points[2], points[0])]
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    cross = (a[1] * b[2] - a[2] * b[1],
             a[2] * b[0] - a[0] * b[2],
             a[0] * b[1] - a[1] * b[0])
    area = 0.5 * math.sqrt(sum(v * v for v in cross))
    return max(edges), area


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene_root", type=Path)
    parser.add_argument("--json", type=Path, help="write the inventory report here")
    args = parser.parse_args()
    root = args.scene_root
    civic = root / "benchmark-civic"
    scene_path = civic / "scene.json"
    if not scene_path.is_file():
        raise SystemExit(f"scene not found: {scene_path}")
    scene = load(scene_path)

    meshes = {}
    instances = []
    geometry_docs = []
    instance_docs = []
    lighting_docs = []
    camera_docs = []
    seen_docs = set()
    for sector in scene.get("sectors", []):
        for relative in sector.get("geometry", []):
            path = (civic / relative).resolve()
            if path in seen_docs:
                continue
            seen_docs.add(path)
            doc = load(path)
            geometry_docs.append(str(path.relative_to(root.resolve())))
            for mesh in doc.get("meshes", []) + doc.get("primitives", []):
                mesh_id = mesh.get("id")
                if mesh_id:
                    meshes[mesh_id] = mesh
        for relative in sector.get("instances", []):
            path = (civic / relative).resolve()
            if path in seen_docs:
                continue
            seen_docs.add(path)
            instance_docs.append(str(path.relative_to(root.resolve())))
            instances.extend(load(path).get("instances", []))
        for relative in sector.get("lighting", []):
            path = (civic / relative).resolve()
            if path not in seen_docs:
                seen_docs.add(path)
                lighting_docs.append(str(path.relative_to(root.resolve())))
        for relative in sector.get("cameras", []):
            path = (civic / relative).resolve()
            if path not in seen_docs:
                seen_docs.add(path)
                camera_docs.append(str(path.relative_to(root.resolve())))

    instance_ids = Counter(item.get("id", "<missing>") for item in instances)
    mesh_use = Counter(item.get("geometry", "<missing>") for item in instances)
    by_parent = Counter(item.get("parent") or "<no-parent>" for item in instances)
    triangles = {}
    mesh_triangle_counts = {}
    unsupported = Counter()
    largest_triangles = []
    edge_threshold_counts = Counter()
    large_sources = Counter()
    expanded_triangle_count = 0
    unique_definition_triangle_count = sum(len(mesh.get("faces", [])) for mesh in meshes.values())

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
            expanded_triangle_count += 1
            key = triangle_key(points)
            instance_id = item.get("id", "<missing>")
            # Entries are processed one instance at a time, so `last` also
            # identifies duplicate faces emitted by the same source instance.
            record = triangles.get(key)
            if record is None:
                triangles[key] = [instance_id, instance_id, 1, False, False]
            else:
                if record[1] == instance_id:
                    record[3] = True
                else:
                    record[4] = True
                record[1] = instance_id
                record[2] += 1
            max_edge, area = triangle_metrics(points)
            for threshold in (10.0, 50.0, 100.0):
                if max_edge > threshold:
                    edge_threshold_counts[f">{int(threshold)}m"] += 1
            if max_edge > 50.0:
                large_sources[(item.get("id", "<missing>"), mesh_id,
                               item.get("parent") or "<no-parent>")] += 1
            row = {
                "maxEdgeMeters": max_edge,
                "areaSquareMeters": area,
                "instance": instance_id,
                "geometry": mesh_id,
                "face": face_index,
            }
            score = (max_edge, area)
            if len(largest_triangles) < 25:
                heapq.heappush(largest_triangles, (score, expanded_triangle_count, row))
            elif score > largest_triangles[0][0]:
                heapq.heapreplace(largest_triangles, (score, expanded_triangle_count, row))

    duplicate_groups = Counter()
    duplicate_excess = 0
    for first, last, count, same_instance, cross_instance in triangles.values():
        if count <= 1:
            continue
        duplicate_groups["all"] += 1
        duplicate_excess += count - 1
        if same_instance and not cross_instance:
            duplicate_groups["sameInstanceOnly"] += 1
        elif cross_instance and not same_instance:
            duplicate_groups["crossInstanceOnly"] += 1
        elif same_instance and cross_instance:
            duplicate_groups["both"] += 1

    repeated_meshes = [
        {"geometry": mesh_id, "instanceCount": count,
         "triangleCountPerMesh": mesh_triangle_counts.get(mesh_id)}
        for mesh_id, count in mesh_use.items() if count > 1
    ]
    largest_triangles = [row for _, _, row in sorted(largest_triangles, key=lambda item: item[0], reverse=True)]
    conversion = None
    converted_path = civic / "object-scene-v1.json"
    if converted_path.is_file():
        converted = load(converted_path)
        source_map = next((extension.get("data", {}).get("instanceToObjectPart", {})
                           for extension in converted.get("extensions", [])
                           if extension.get("id") == "warp.legacy-source-map"), {})
        conversion = {
            "schema": converted.get("schema"),
            "revision": converted.get("revision"),
            "assetCount": len(converted.get("assets", [])),
            "objectInstanceCount": len(converted.get("instances", [])),
            "sourceMapEntries": len(source_map),
            "sourceMapComplete": set(source_map) == set(instance_ids),
        }

    report = {
        "sceneRevision": scene.get("revision"),
        "sceneName": scene.get("name"),
        "sectorCount": len(scene.get("sectors", [])),
        "geometryDocumentCount": len(geometry_docs),
        "instanceDocumentCount": len(instance_docs),
        "lightingDocumentCount": len(lighting_docs),
        "cameraDocumentCount": len(camera_docs),
        "meshAndPrimitiveDefinitionCount": len(meshes),
        "sceneInstanceCount": len(instances),
        "uniqueInstanceIdCount": len(instance_ids),
        "duplicateInstanceIds": {key: count for key, count in instance_ids.items() if count > 1},
        "uniqueParentPathCount": len(by_parent),
        "topParentInstanceCounts": by_parent.most_common(30),
        "reusedGeometryDefinitions": repeated_meshes,
        "uniqueDefinitionTriangleCount": unique_definition_triangle_count,
        "expandedInstanceTriangleCount": expanded_triangle_count,
        "exactDuplicateTriangleGroups": dict(duplicate_groups),
        "extraTriangleOccurrencesInDuplicateGroups": duplicate_excess,
        "largestWorldSpaceTriangles": largest_triangles[:25],
        "expandedTrianglesByMaximumEdgeLength": dict(edge_threshold_counts),
        "instancesWithTrianglesOver50m": [
            {"instance": instance_id, "geometry": geometry_id, "parent": parent,
             "triangleCount": count}
            for (instance_id, geometry_id, parent), count in large_sources.most_common()
        ],
        "proceduralOrUnexpandedGeometryInstances": dict(unsupported),
        "objectConversion": conversion,
        "limits": [
            "Exact duplicates use 1e-5 m world-space vertex quantization and ignore winding.",
            "Duplicate groups inside one instance can be intentional two-sided surfaces.",
            "Procedural geometry is counted but not expanded into triangles by this audit.",
            "This audit does not classify partial intersections or coplanar surfaces with different triangulations.",
        ],
    }
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
