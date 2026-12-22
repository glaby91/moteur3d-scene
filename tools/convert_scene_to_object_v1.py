#!/usr/bin/env python3
"""Convert a staged legacy V17 sector scene to the object-first v1 sidecar.

This is a non-destructive conversion: benchmark-civic/scene.json and its source
resources are left unchanged. Output defaults to object-scene-v1.json beside
scene.json. Geode facet instances are grouped as local parts under two geode
instances; all other legacy instance IDs remain distinct placements.
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path


PREFIX = "v653_zorb_"


def load(path: Path):
    with path.open("r", encoding="utf-8-sig") as stream:
        return json.load(stream)


def dump(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def safe(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def vector(value, fallback):
    if isinstance(value, list) and len(value) == 3:
        return [float(v) for v in value]
    return list(fallback)


def quaternion_y(degrees: float):
    half = math.radians(float(degrees)) * 0.5
    return [0.0, math.sin(half), 0.0, math.cos(half)]


def transform(position, rotation_y=0.0, scale=(1.0, 1.0, 1.0)):
    return {
        "translation": list(position),
        "rotation": quaternion_y(rotation_y),
        "scale": list(scale),
    }


def mesh_resource(geometry_id: str, definitions: dict[str, str]):
    if geometry_id in definitions:
        return definitions[geometry_id]
    if geometry_id in ("unit_box", "unit_sphere"):
        return "builtin#" + geometry_id
    raise ValueError(f"unresolved legacy geometry reference: {geometry_id}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene_root", type=Path,
                        help="staged scene root containing benchmark-civic/scene.json")
    parser.add_argument("--output", type=Path,
                        help="output JSON path (default: benchmark-civic/object-scene-v1.json)")
    args = parser.parse_args()
    root = args.scene_root
    civic = root / "benchmark-civic"
    source_path = civic / "scene.json"
    if not source_path.is_file():
        raise SystemExit(f"scene not found: {source_path}")
    source = load(source_path)

    definitions: dict[str, str] = {}
    instances: list[dict] = []
    geometry_files: list[str] = []
    instance_files: list[str] = []
    lighting_files: list[str] = []
    camera_files: list[str] = []
    geode_lights: list[dict] = []
    geode_cameras: list[dict] = []
    materials: dict[str, str] = {}
    for sector in source.get("sectors", []):
        for relative in sector.get("geometry", []):
            path = civic / relative
            data = load(path)
            geometry_files.append(relative)
            for mesh in data.get("meshes", []):
                if mesh.get("id"):
                    definitions[mesh["id"]] = f"{relative}#{mesh['id']}"
            for primitive in data.get("primitives", []):
                if primitive.get("id"):
                    definitions[primitive["id"]] = f"{relative}#{primitive['id']}"
        for relative in sector.get("materials", []):
            data = load(civic / relative)
            for material in data.get("materials", []):
                if material.get("id"):
                    materials[material["id"]] = material["id"]
        for relative in sector.get("instances", []):
            data = load(civic / relative)
            instance_files.append(relative)
            instances.extend(data.get("instances", []))
        for relative in sector.get("lighting", []):
            data = load(civic / relative)
            lighting_files.append(relative)
            geode_lights.extend(light for light in data.get("lights", [])
                                if str(light.get("owner", "")).startswith(PREFIX))
        for relative in sector.get("cameras", []):
            data = load(civic / relative)
            camera_files.append(relative)
            geode_cameras.extend(camera for camera in data.get("cameras", [])
                                 if str(camera.get("id", "")).startswith(PREFIX))

    instance_ids = [item.get("id", "") for item in instances]
    if len(set(instance_ids)) != len(instance_ids):
        raise ValueError("legacy scene contains duplicate instance IDs")

    assets: dict[str, dict] = {}
    converted_instances: list[dict] = []
    geode_groups = {"right": [], "left": []}
    normal_instances = []
    for item in instances:
        object_id = str(item.get("id", ""))
        if object_id.startswith(PREFIX):
            side = "left" if object_id.endswith("_left") else "right"
            geode_groups[side].append(item)
        else:
            normal_instances.append(item)

    # Convert ordinary legacy geometry reuse into reusable assets keyed by
    # geometry. Per-instance material changes become overrides.
    default_material_by_asset = {}
    for item in normal_instances:
        geometry_id = str(item.get("geometry", ""))
        material_id = str(item.get("material", ""))
        if not geometry_id or not material_id:
            raise ValueError(f"legacy instance lacks geometry/material: {item.get('id')}")
        asset_id = "legacy.asset." + safe(geometry_id)
        slot = "material.default"
        if asset_id not in assets:
            default_material_by_asset[asset_id] = material_id
            assets[asset_id] = {
                "id": asset_id,
                "parts": [{
                    "id": "mesh",
                    "mesh": mesh_resource(geometry_id, definitions),
                    "materialSlot": slot,
                    "semantic": ["legacy-imported"],
                }],
                "materials": {slot: materials.get(material_id, material_id)},
                "properties": {"semantic": ["legacy-imported"], "sourceGeometry": geometry_id},
            }
        position = vector(item.get("position"), (0.0, 0.0, 0.0))
        scale = vector(item.get("size"), (1.0, 1.0, 1.0))
        converted = {
            "id": item["id"],
            "asset": asset_id,
            "transform": transform(position, item.get("rotationY", 0.0), scale),
        }
        if material_id != default_material_by_asset[asset_id]:
            converted["materialOverrides"] = {slot: materials.get(material_id, material_id)}
        if item.get("parent"):
            converted["properties"] = {"legacyParent": item["parent"]}
        converted_instances.append(converted)

    # Group each complete geode assembly under one reusable asset. Its children
    # preserve their local offsets and per-part materials; left mesh copies use
    # the corresponding right-side mesh resource because the source generator
    # deep-copies identical geometry and only translates the instance.
    right = geode_groups["right"]
    left = geode_groups["left"]
    if not right or not left:
        raise ValueError("expected both V17.653 geode instance groups")

    def find_center(group, side):
        suffix = "_left" if side == "left" else ""
        for item in group:
            if str(item.get("id", "")).endswith("plinth" + suffix):
                return vector(item.get("position"), (0.0, 0.0, 0.0))
        raise ValueError(f"could not find {side} geode plinth instance")

    center_right = find_center(right, "right")
    center_left = find_center(left, "left")
    geode_asset_id = "v17.653.asset.mirrored-geode"
    geode_parts = []
    slots = {}
    seen_part_ids = set()
    for side, group, center in (("right", right, center_right), ("left", left, center_left)):
        for item in group:
            old_id = str(item["id"])
            part_id = old_id[len(PREFIX):]
            if side == "left" and part_id.endswith("_left"):
                part_id = part_id[:-5]
            # Same part IDs occur once on each twin; the asset is shared.
            if part_id in seen_part_ids:
                continue
            seen_part_ids.add(part_id)
            geometry_id = str(item.get("geometry", ""))
            if side == "left" and geometry_id.endswith("_left"):
                geometry_id = geometry_id[:-5]
            material_id = str(item.get("material", ""))
            if not geometry_id or not material_id:
                raise ValueError(f"geode part lacks geometry/material: {old_id}")
            slot = "material." + safe(material_id)
            slots[slot] = materials.get(material_id, material_id)
            position = vector(item.get("position"), center)
            local_position = [position[i] - center[i] for i in range(3)]
            part = {
                "id": part_id,
                "mesh": mesh_resource(geometry_id, definitions),
                "materialSlot": slot,
                "transform": transform(local_position, item.get("rotationY", 0.0),
                                       vector(item.get("size"), (1.0, 1.0, 1.0))),
                "semantic": (["reflector"] if "_out" in part_id else
                             ["interior-surface"] if "_in" in part_id else ["geode-component"]),
            }
            geode_parts.append(part)
    local_lights = []
    for light in geode_lights:
        owner = str(light.get("owner", ""))
        if owner.endswith("_left"):
            continue
        position = vector(light.get("position"), center_right)
        local_lights.append({
            "id": owner,
            "position": [position[i] - center_right[i] for i in range(3)],
            "radius": light.get("radius", 0.0),
            "intensity": light.get("intensity", 0.0),
            "color": light.get("color", [255, 255, 255]),
        })
    local_cameras = []
    for camera in geode_cameras:
        camera_id = str(camera.get("id", ""))
        if camera_id.endswith("_left"):
            continue
        position = vector(camera.get("position"), center_right)
        target = vector(camera.get("target"), center_right)
        local_cameras.append({
            "id": camera_id,
            "name": camera.get("name", camera_id),
            "position": [position[i] - center_right[i] for i in range(3)],
            "target": [target[i] - center_right[i] for i in range(3)],
            "fovDegrees": camera.get("fovDegrees", 60.0),
        })
    geode_extensions = [
        {"id": "warp.reflection", "version": "1.0",
         "data": {"mode": "planar", "partsWithSemantic": "reflector"}},
        {"id": "warp.audio-zone", "version": "1.0",
         "data": {"profile": "muffled-interior"}},
    ]
    if local_lights:
        geode_extensions.append({"id": "warp.lighting", "version": "1.0",
                                 "data": {"lights": local_lights}})
    if local_cameras:
        geode_extensions.append({"id": "warp.camera-anchors", "version": "1.0",
                                 "data": {"cameras": local_cameras}})
    assets[geode_asset_id] = {
        "id": geode_asset_id,
        "parts": geode_parts,
        "materials": slots,
        "properties": {"semantic": ["geode", "mirrored", "movable-assembly"]},
        "extensions": geode_extensions,
    }
    converted_instances.extend([
        {"id": "v17.653.geode.right", "asset": geode_asset_id,
         "transform": transform(center_right)},
        {"id": "v17.653.geode.left", "asset": geode_asset_id,
         "transform": transform(center_left)},
    ])

    output = {
        "schema": "warp.object-scene/1",
        "sceneId": source.get("name", "cse-warp-v17"),
        "revision": source.get("revision", "V17.653"),
        "assets": list(assets.values()),
        "instances": converted_instances,
        "extensions": [{
            "id": "warp.legacy-sector-links",
            "version": "1.0",
            "data": {
                "geometryDocuments": geometry_files,
                "instanceDocuments": instance_files,
                "lightingDocuments": lighting_files,
                "cameraDocuments": camera_files,
                "sourceRevision": source.get("revision"),
            },
        }],
    }
    # Basic referential checks before writing the sidecar.
    asset_ids = {asset["id"] for asset in output["assets"]}
    object_ids = {instance["id"] for instance in output["instances"]}
    if len(asset_ids) != len(output["assets"]) or len(object_ids) != len(output["instances"]):
        raise ValueError("conversion produced duplicate IDs")
    for instance in output["instances"]:
        if instance["asset"] not in asset_ids:
            raise ValueError(f"unresolved asset on instance {instance['id']}")
    for asset in output["assets"]:
        for part in asset["parts"]:
            if part["materialSlot"] not in asset["materials"]:
                raise ValueError(f"unresolved material slot on {asset['id']}.{part['id']}")

    destination = args.output or civic / "object-scene-v1.json"
    dump(destination, output)
    print(json.dumps({
        "output": str(destination),
        "sourceRevision": source.get("revision"),
        "assetCount": len(output["assets"]),
        "instanceCount": len(output["instances"]),
        "geodePartCount": len(geode_parts),
        "geometryResourcesReferenced": len(definitions),
        "nonDestructive": True,
    }, indent=2))


if __name__ == "__main__":
    main()
