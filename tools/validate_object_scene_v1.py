#!/usr/bin/env python3
"""Check V17 object-scene references and world-space transform parity."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from convert_scene_to_object_v1 import load, local_bounds, transform, vector


def quaternion_yaw(quaternion):
    return math.degrees(2.0 * math.atan2(float(quaternion[1]), float(quaternion[3])))


def apply_point(point, pose):
    scaled = [float(point[i]) * float(pose["scale"][i]) for i in range(3)]
    angle = math.radians(quaternion_yaw(pose["rotation"]))
    c, s = math.cos(angle), math.sin(angle)
    x, y, z = scaled
    rotated = [x * c + z * s, y, -x * s + z * c]
    return [float(pose["translation"][i]) + rotated[i] for i in range(3)]


def local_vertices(item, geometry):
    vertices = geometry.get("vertices")
    if isinstance(vertices, list) and vertices:
        if isinstance(vertices[0], (int, float)):
            if len(vertices) % 3:
                raise ValueError(f"invalid flat vertex stride in {item['id']}")
            return [vertices[i:i + 3] for i in range(0, len(vertices), 3)]
        return vertices
    definitions = {str(item["geometry"]): {"definition": geometry}}
    low, high = local_bounds(str(item["geometry"]), definitions)
    return [[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene_root", type=Path)
    parser.add_argument("--object-scene", type=Path,
                        help="defaults to benchmark-civic/object-scene-v1.json")
    args = parser.parse_args()
    civic = args.scene_root / "benchmark-civic"
    legacy = load(civic / "scene.json")
    object_path = args.object_scene or civic / "object-scene-v1.json"
    converted = load(object_path)

    definitions = {}
    legacy_instances = []
    for sector in legacy.get("sectors", []):
        for relative in sector.get("geometry", []):
            document = load(civic / relative)
            for geometry in document.get("meshes", []) + document.get("primitives", []):
                if geometry.get("id"):
                    definitions[geometry["id"]] = geometry
        for relative in sector.get("instances", []):
            legacy_instances.extend(load(civic / relative).get("instances", []))

    assets = {asset["id"]: asset for asset in converted.get("assets", [])}
    roots = {item["id"]: item for item in converted.get("instances", [])}
    mapping = next((extension.get("data", {}).get("instanceToObjectPart", {})
                    for extension in converted.get("extensions", [])
                    if extension.get("id") == "warp.legacy-source-map"), {})
    if len(assets) != len(converted.get("assets", [])):
        raise ValueError("duplicate asset IDs")
    if len(roots) != len(converted.get("instances", [])):
        raise ValueError("duplicate object instance IDs")
    source_ids = {str(item["id"]) for item in legacy_instances}
    if set(mapping) != source_ids:
        raise ValueError(f"incomplete source map: source={len(source_ids)} mapped={len(mapping)}")

    max_error = 0.0
    vertices_checked = 0
    for item in legacy_instances:
        entry = mapping[str(item["id"])]
        root = roots[entry["object"]]
        asset = assets[root["asset"]]
        part = next((part for part in asset["parts"] if part["id"] == entry["part"]), None)
        if part is None:
            raise ValueError(f"missing mapped part for {item['id']}")
        geometry = definitions.get(str(item["geometry"]))
        if geometry is None and item["geometry"] in ("unit_box", "unit_sphere"):
            geometry = {"id": item["geometry"], "type": "builtin"}
        if geometry is None:
            raise ValueError(f"missing legacy geometry {item['geometry']}")
        old_pose = transform(vector(item.get("position"), (0.0, 0.0, 0.0)),
                             item.get("rotationY", 0.0),
                             vector(item.get("size"), (1.0, 1.0, 1.0)))
        for vertex in local_vertices(item, geometry):
            expected = apply_point(vertex, old_pose)
            actual = apply_point(apply_point(vertex, part["transform"]), root["transform"])
            error = max(abs(expected[i] - actual[i]) for i in range(3))
            max_error = max(max_error, error)
            vertices_checked += 1

    report = {
        "sourceRevision": legacy.get("revision"),
        "objectRevision": converted.get("revision"),
        "sourceInstanceCount": len(legacy_instances),
        "sourceMapComplete": True,
        "objectInstanceCount": len(roots),
        "assetCount": len(assets),
        "geometryVerticesChecked": vertices_checked,
        "maximumWorldPositionErrorMeters": max_error,
        "parityToleranceMeters": 1e-8,
        "parityPassed": max_error <= 1e-8,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["parityPassed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
