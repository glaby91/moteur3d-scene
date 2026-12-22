#!/usr/bin/env python3
"""Convert the released legacy V17 scene to an object-first v1 sidecar.

The legacy package is read only. The output keeps stable references to the
original geometry/material documents, but places every mesh under an
asset-local part transform and emits scene-level object placements. Repeated
components with the same parent and legacy transform are assembled into one
placed object. The two geodes share one 639-part asset. The pool cupola is a
12-part assembly with two geometry-derived prismatic joints. Their travel is
recorded in the object descriptor; collision-clearance sweeps and runtime
actuation remain separate engine work.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections import defaultdict
from pathlib import Path


GEODE_PREFIX = "v653_zorb_"
CUPOLA_IDS = {
    "v523_pool_cupola_arches", "v523_pool_cupola_purlins",
    "v523_pool_cupola_roof_curb",
    "v600_cupola_leaf_0_inst", "v600_cupola_leaf_1_inst",
    "v600_cupola_leaf_2_inst",
    "v600_cupola_guide_0_0_inst", "v600_cupola_guide_0_1_inst",
    "v600_cupola_guide_1_0_inst", "v600_cupola_guide_1_1_inst",
    "v600_cupola_guide_2_0_inst", "v600_cupola_guide_2_1_inst",
}


def load(path: Path):
    with path.open("r", encoding="utf-8-sig") as stream:
        return json.load(stream)


def dump(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def safe(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value).strip("._") or "unnamed"


def vector(value, fallback):
    if isinstance(value, list) and len(value) == 3:
        result = [float(v) for v in value]
        if all(math.isfinite(v) for v in result):
            return result
    return list(fallback)


def quaternion_y(degrees: float):
    half = math.radians(float(degrees)) * 0.5
    return [0.0, math.sin(half), 0.0, math.cos(half)]


def transform(position, rotation_y=0.0, scale=(1.0, 1.0, 1.0)):
    return {
        "translation": [float(v) for v in position],
        "rotation": quaternion_y(rotation_y),
        "scale": [float(v) for v in scale],
    }


def rotate_y(point, degrees):
    angle = math.radians(float(degrees))
    c, s = math.cos(angle), math.sin(angle)
    x, y, z = point
    return [x * c + z * s, y, -x * s + z * c]


def mesh_resource(geometry_id: str, definitions: dict[str, dict]):
    if geometry_id in definitions:
        return definitions[geometry_id]["resource"]
    if geometry_id in ("unit_box", "unit_sphere"):
        return "builtin#" + geometry_id
    raise ValueError(f"unresolved legacy geometry reference: {geometry_id}")


def local_bounds(geometry_id: str, definitions: dict[str, dict]):
    """Return source-mesh-space bounds, including centered procedural shapes."""
    if geometry_id == "unit_box":
        return [-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]
    if geometry_id == "unit_sphere":
        return [-1.0, -1.0, -1.0], [1.0, 1.0, 1.0]
    definition = definitions.get(geometry_id, {}).get("definition", {})
    vertices = definition.get("vertices")
    if isinstance(vertices, list) and vertices:
        if isinstance(vertices[0], (int, float)):
            if len(vertices) % 3:
                raise ValueError(f"flat vertex array has a non-3 stride: {geometry_id}")
            points = [vertices[i:i + 3] for i in range(0, len(vertices), 3)]
        else:
            points = vertices
        return ([min(float(p[j]) for p in points) for j in range(3)],
                [max(float(p[j]) for p in points) for j in range(3)])
    if definition.get("type") == "box" and isinstance(definition.get("size"), list):
        half = [float(v) * 0.5 for v in definition["size"]]
        return ([-v for v in half], half)
    if definition.get("type") == "uv_sphere":
        radius = float(definition.get("radius", 1.0))
        return ([-radius] * 3, [radius] * 3)
    if definition.get("type") == "foliage_canopy":
        size = vector(definition.get("size"), (0.0, 0.0, 0.0))
        half = [v * 0.5 for v in size]
        return ([-v for v in half], half)
    if geometry_id in definitions:
        # A procedural mesh without explicit extents is authored at its own
        # origin. Its instance translation remains the object origin.
        return [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    raise ValueError(f"cannot derive local bounds for {geometry_id}")


def inst_transform(item):
    return (vector(item.get("position"), (0.0, 0.0, 0.0)),
            float(item.get("rotationY", 0.0)),
            vector(item.get("size"), (1.0, 1.0, 1.0)))


def transformed_bounds(bounds, position, rotation_y, scale):
    lo, hi = bounds
    points = []
    for x in (lo[0], hi[0]):
        for y in (lo[1], hi[1]):
            for z in (lo[2], hi[2]):
                scaled = [x * scale[0], y * scale[1], z * scale[2]]
                rotated = rotate_y(scaled, rotation_y)
                points.append([position[i] + rotated[i] for i in range(3)])
    return ([min(p[j] for p in points) for j in range(3)],
            [max(p[j] for p in points) for j in range(3)])


def bounds_center(bounds):
    lo, hi = bounds
    return [(lo[i] + hi[i]) * 0.5 for i in range(3)]


def union_bounds(bounds_list):
    if not bounds_list:
        return [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    return ([min(b[0][i] for b in bounds_list) for i in range(3)],
            [max(b[1][i] for b in bounds_list) for i in range(3)])


def local_pivot_for_group(group, definitions):
    # All normal members in a group have the same legacy transform. Recenter
    # their union in mesh space, then transfer that offset into the root pose.
    bounds = [local_bounds(str(item["geometry"]), definitions) for item in group]
    return bounds_center(union_bounds(bounds))


def group_key(item, index):
    parent = str(item.get("parent", "")).strip()
    if not parent:
        # No parent path means there is no evidence that coincident placements
        # belong to one assembly. Keep such source instances distinct.
        return ("__no_group__", str(item["id"]), index)
    position, rotation_y, scale = inst_transform(item)
    return (parent, tuple(position), rotation_y, tuple(scale))


def group_signature(group):
    return tuple(sorted((str(item["geometry"]), str(item["material"])) for item in group))


def stable_hash(value, length=16):
    encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()[:length]


def add_mapping(mapping, source_id, object_id, part_id):
    if source_id in mapping:
        raise ValueError(f"source instance was mapped more than once: {source_id}")
    mapping[source_id] = {"object": object_id, "part": part_id}


def world_bounds_for_instance(item, definitions):
    bounds = local_bounds(str(item["geometry"]), definitions)
    position, rotation_y, scale = inst_transform(item)
    return transformed_bounds(bounds, position, rotation_y, scale)


def convert(scene_root: Path, output_path: Path | None = None):
    civic = scene_root / "benchmark-civic"
    source_path = civic / "scene.json"
    if not source_path.is_file():
        raise SystemExit(f"scene not found: {source_path}")
    source = load(source_path)

    definitions: dict[str, dict] = {}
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
            for mesh in data.get("meshes", []) + data.get("primitives", []):
                if mesh.get("id"):
                    definitions[mesh["id"]] = {
                        "resource": f"{relative}#{mesh['id']}",
                        "definition": mesh,
                    }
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
                                if str(light.get("owner", "")).startswith(GEODE_PREFIX))
        for relative in sector.get("cameras", []):
            data = load(civic / relative)
            camera_files.append(relative)
            geode_cameras.extend(camera for camera in data.get("cameras", [])
                                 if str(camera.get("id", "")).startswith(GEODE_PREFIX))

    instance_ids = [str(item.get("id", "")) for item in instances]
    if len(set(instance_ids)) != len(instance_ids):
        raise ValueError("legacy scene contains duplicate instance IDs")
    for item in instances:
        if not item.get("geometry") or not item.get("material"):
            raise ValueError(f"legacy instance lacks geometry/material: {item.get('id')}")
        mesh_resource(str(item["geometry"]), definitions)

    assets: dict[str, dict] = {}
    converted_instances: list[dict] = []
    source_map: dict[str, dict] = {}

    # First form genuine object placements from legacy members that share both
    # a named parent and one transform. Different placements remain separate.
    normal_groups: dict[tuple, list[dict]] = defaultdict(list)
    geode_groups = {"right": [], "left": []}
    cupola_items = []
    normal_indexes = 0
    for item in instances:
        object_id = str(item["id"])
        if object_id.startswith(GEODE_PREFIX):
            side = "left" if object_id.endswith("_left") else "right"
            geode_groups[side].append(item)
        elif object_id in CUPOLA_IDS:
            cupola_items.append(item)
        else:
            normal_groups[group_key(item, normal_indexes)].append(item)
            normal_indexes += 1

    grouped_legacy_component_count = 0
    for group in normal_groups.values():
        group = sorted(group, key=lambda x: (str(x["geometry"]), str(x["material"]), str(x["id"])))
        grouped_legacy_component_count += len(group)
        pivot = local_pivot_for_group(group, definitions)
        asset_signature = group_signature(group)
        asset_id = "legacy.assembly." + stable_hash(asset_signature)
        if asset_id not in assets:
            parts = []
            slots = {}
            for part_index, item in enumerate(group):
                part_id = f"part.{part_index:04d}"
                geometry_id = str(item["geometry"])
                material_id = str(item["material"])
                slot = f"material.{part_index:04d}"
                slots[slot] = materials.get(material_id, material_id)
                parts.append({
                    "id": part_id,
                    "mesh": mesh_resource(geometry_id, definitions),
                    "materialSlot": slot,
                    "transform": transform([-v for v in pivot]),
                    "semantic": ["legacy-component"],
                })
            assets[asset_id] = {
                "id": asset_id,
                "parts": parts,
                "materials": slots,
                "properties": {
                    "semantic": ["legacy-imported-object"],
                    "sourceGeometries": sorted({str(item["geometry"]) for item in group}),
                    "localOrigin": "center-of-component-bounds",
                },
            }
        instance_id = (str(group[0]["id"]) if len(group) == 1 else
                       "object." + stable_hash(sorted(str(item["id"]) for item in group)))
        position, rotation_y, scale = inst_transform(group[0])
        transformed_pivot = rotate_y([pivot[i] * scale[i] for i in range(3)], rotation_y)
        root_position = [position[i] + transformed_pivot[i] for i in range(3)]
        parent_values = sorted({str(item.get("parent", "")).strip() for item in group if item.get("parent")})
        converted_instances.append({
            "id": instance_id,
            "asset": asset_id,
            "transform": transform(root_position, rotation_y, scale),
            "properties": {
                "legacyParent": parent_values[0] if len(parent_values) == 1 else parent_values,
                "legacySourceIds": [str(item["id"]) for item in group],
            },
        })
        for part_index, item in enumerate(group):
            add_mapping(source_map, str(item["id"]), instance_id, f"part.{part_index:04d}")

    # The roof shell, the fixed leaf, two sliding leaves, and six rails form
    # one placed assembly. Each member keeps its source transform in the
    # assembly-local frame, so the two glass leaves can move independently.
    if {str(item["id"]) for item in cupola_items} != CUPOLA_IDS:
        missing = sorted(CUPOLA_IDS - {str(item["id"]) for item in cupola_items})
        extra = sorted({str(item["id"]) for item in cupola_items} - CUPOLA_IDS)
        raise ValueError(f"V17.653 cupola membership differs from expected: missing={missing}, extra={extra}")
    cupola_bounds = union_bounds([world_bounds_for_instance(item, definitions) for item in cupola_items])
    cupola_center = bounds_center(cupola_bounds)
    cupola_by_id = {str(item["id"]): item for item in cupola_items}

    def cupola_local_z_bounds(source_id):
        bounds = world_bounds_for_instance(cupola_by_id[source_id], definitions)
        return [bounds[0][2] - cupola_center[2],
                bounds[1][2] - cupola_center[2]]

    fixed_leaf_id = "v600_cupola_leaf_0_inst"
    fixed_leaf_z = cupola_local_z_bounds(fixed_leaf_id)
    fixed_leaf_center_z = sum(fixed_leaf_z) * 0.5

    def sliding_joint(source_id, joint_suffix):
        moving_z = cupola_local_z_bounds(source_id)
        fixed_width = fixed_leaf_z[1] - fixed_leaf_z[0]
        moving_width = moving_z[1] - moving_z[0]
        if abs(fixed_width - moving_width) > 1e-5:
            raise ValueError(
                f"cupola leaf widths do not support direct stack alignment: "
                f"fixed={fixed_width}, {source_id}={moving_width}")
        open_displacement = round(fixed_leaf_center_z - sum(moving_z) * 0.5, 6)
        if abs(open_displacement) < 1e-6:
            raise ValueError(f"cupola sliding leaf has zero derived travel: {source_id}")
        open_bounds = [round(moving_z[0] + open_displacement, 6),
                       round(moving_z[1] + open_displacement, 6)]
        if max(abs(open_bounds[i] - fixed_leaf_z[i]) for i in range(2)) > 1e-5:
            raise ValueError(f"cupola leaf does not align with fixed panel: {source_id}")
        part_id = "cupola." + safe(source_id)
        return {
            "partId": part_id,
            "type": "prismatic",
            "axisLocal": [0, 0, 1],
            "axisBasis": "cupola-assembly",
            "referencePose": "fully-closed",
            "referencePositionMeters": 0.0,
            "limitsMeters": [min(open_displacement, 0.0), max(open_displacement, 0.0)],
            "strokeMeters": abs(open_displacement),
            "endStops": [
                {"id": "fully-closed", "positionMeters": 0.0,
                 "event": f"warp.cupola.{joint_suffix}.closed-limit",
                 "action": "emit-event-and-cut-motor"},
                {"id": "fully-open", "positionMeters": open_displacement,
                 "event": f"warp.cupola.{joint_suffix}.open-limit",
                 "action": "emit-event-and-cut-motor"},
            ],
            "limitDerivation": {
                "method": "align-panel-z-bounds-with-fixed-leaf",
                "referencePartId": "cupola." + safe(fixed_leaf_id),
                "movingLeafClosedBoundsLocalZMeters": [round(v, 6) for v in moving_z],
                "fixedLeafBoundsLocalZMeters": [round(v, 6) for v in fixed_leaf_z],
                "movingLeafOpenBoundsLocalZMeters": open_bounds,
                "source": "V17.653 triangle-mesh bounds; panel widths match",
            },
        }

    cupola_asset_id = "v17.653.asset.pool-cupola"
    cupola_parts = []
    cupola_materials = {}
    for item in sorted(cupola_items, key=lambda x: str(x["id"])):
        old_id = str(item["id"])
        part_id = "cupola." + safe(old_id)
        material_id = str(item["material"])
        slot = "material." + safe(material_id)
        cupola_materials[slot] = materials.get(material_id, material_id)
        position, rotation_y, scale = inst_transform(item)
        local_position = [position[i] - cupola_center[i] for i in range(3)]
        if "v600_cupola_leaf_0" in old_id:
            semantic = ["glass-panel", "fixed"]
        elif "v600_cupola_leaf_" in old_id:
            semantic = ["glass-panel", "sliding"]
        elif "v600_cupola_guide_" in old_id:
            semantic = ["guide-rail"]
        else:
            semantic = ["cupola-frame"]
        cupola_parts.append({
            "id": part_id,
            "mesh": mesh_resource(str(item["geometry"]), definitions),
            "materialSlot": slot,
            "transform": transform(local_position, rotation_y, scale),
            "semantic": semantic,
        })
        add_mapping(source_map, old_id, "v17.653.pool-cupola", part_id)
    assets[cupola_asset_id] = {
        "id": cupola_asset_id,
        "parts": cupola_parts,
        "materials": cupola_materials,
        "properties": {
            "semantic": ["pool-cupola", "movable-assembly"],
            "panelCount": 3,
            "slidingPanelCount": 2,
            "guideRailCount": 6,
            "localOrigin": "assembly-bounds-center",
        },
        "extensions": [{
            "id": "warp.articulation", "version": "1.0",
            "data": {
                "state": "configured-in-descriptor",
                "source": "V17.653 panel bounds; travel derived by stacking both movable leaves over the fixed leaf",
                "referencePose": "fully-closed",
                "positionConvention": "signed displacement in meters from the V17.653 closed pose along axisLocal",
                "collisionClearanceValidation": "pending-swept-volume-check",
                "runtimeExecution": "not-integrated",
                "actuatorPolicy": {
                    "controlOwner": "scene-script",
                    "cutMotorAtEndStop": True,
                    "emitEndStopEvent": True,
                },
                "joints": [
                    {"partId": "cupola.v600_cupola_leaf_0_inst", "type": "fixed"},
                    sliding_joint("v600_cupola_leaf_1_inst", "leaf-1"),
                    sliding_joint("v600_cupola_leaf_2_inst", "leaf-2"),
                ],
            },
        }],
    }
    converted_instances.append({
        "id": "v17.653.pool-cupola",
        "asset": cupola_asset_id,
        "transform": transform(cupola_center),
        "properties": {"legacyParent": "Architecture/Palais/Piscine", "legacySourceIds": sorted(CUPOLA_IDS)},
    })

    # Share the mirrored geode mesh set only after checking every paired mesh,
    # material, and instance scale. A mismatched left component aborts the
    # conversion instead of silently substituting the right one.
    right, left = geode_groups["right"], geode_groups["left"]
    if not right or not left:
        raise ValueError("expected both V17.653 geode instance groups")
    def normalized_key(item):
        value = str(item["id"])[len(GEODE_PREFIX):]
        return value[:-5] if value.endswith("_left") else value
    right_by_key = {normalized_key(item): item for item in right}
    left_by_key = {normalized_key(item): item for item in left}
    if set(right_by_key) != set(left_by_key):
        raise ValueError("left and right geode component IDs do not pair exactly")
    for key in right_by_key:
        a, b = right_by_key[key], left_by_key[key]
        ga = definitions[str(a["geometry"])]["definition"]
        gb = definitions[str(b["geometry"])]["definition"]
        if {k: v for k, v in ga.items() if k != "id"} != {k: v for k, v in gb.items() if k != "id"}:
            raise ValueError(f"geode mesh pair is not identical: {a['geometry']} / {b['geometry']}")
        for field in ("size", "rotationY", "material"):
            if a.get(field) != b.get(field):
                raise ValueError(f"geode pair differs at {field}: {a['id']} / {b['id']}")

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
    geode_materials = {}
    for key in sorted(right_by_key):
        item = right_by_key[key]
        part_id = "geode." + safe(key)
        material_id = str(item["material"])
        slot = "material." + safe(material_id)
        geode_materials[slot] = materials.get(material_id, material_id)
        position, rotation_y, scale = inst_transform(item)
        semantic = (["reflector"] if "_out" in key else
                    ["interior-surface"] if "_in" in key else
                    ["geode-frame"] if "frame" in key else
                    ["geode-base"] if "plinth" in key else ["geode-component"])
        geode_parts.append({
            "id": part_id,
            "mesh": mesh_resource(str(item["geometry"]), definitions),
            "materialSlot": slot,
            "transform": transform([position[i] - center_right[i] for i in range(3)], rotation_y, scale),
            "semantic": semantic,
        })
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
        {"id": "warp.surface", "version": "1.0",
         "data": {"interiorSemantic": "interior-surface", "interiorMaterial": "v653_zorb_mural"}},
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
        "materials": geode_materials,
        "properties": {"semantic": ["geode", "mirrored", "movable-assembly"],
                       "sharedByInstances": ["v17.653.geode.right", "v17.653.geode.left"]},
        "extensions": geode_extensions,
    }
    for side, group, center in (("right", right, center_right), ("left", left, center_left)):
        root_id = f"v17.653.geode.{side}"
        converted_instances.append({
            "id": root_id,
            "asset": geode_asset_id,
            "transform": transform(center),
            "properties": {"legacyParent": "Place/Zorb", "legacySourceIds": sorted(str(x["id"]) for x in group)},
        })
        for item in group:
            key = normalized_key(item)
            add_mapping(source_map, str(item["id"]), root_id, "geode." + safe(key))

    output_scene = {
        "schema": "warp.object-scene/1",
        "sceneId": source.get("name", "cse-warp-v17"),
        "revision": source.get("revision", "V17.653"),
        "assets": sorted(assets.values(), key=lambda item: item["id"]),
        "instances": sorted(converted_instances, key=lambda item: item["id"]),
        "extensions": [
            {"id": "warp.legacy-sector-links", "version": "1.0", "data": {
                "geometryDocuments": geometry_files,
                "instanceDocuments": instance_files,
                "lightingDocuments": lighting_files,
                "cameraDocuments": camera_files,
                "sourceRevision": source.get("revision"),
                "sourceRepository": "glaby91/moteur3d-scene",
            }},
            {"id": "warp.legacy-source-map", "version": "1.0", "data": {
                "sourceInstanceCount": len(instances),
                "instanceToObjectPart": source_map,
                "groupedSourceComponents": grouped_legacy_component_count,
            }},
        ],
    }

    # Structural and referential validation before writing the sidecar.
    asset_ids = {asset["id"] for asset in output_scene["assets"]}
    object_ids = {instance["id"] for instance in output_scene["instances"]}
    if len(asset_ids) != len(output_scene["assets"]) or len(object_ids) != len(output_scene["instances"]):
        raise ValueError("conversion produced duplicate asset or object IDs")
    for instance in output_scene["instances"]:
        if instance["asset"] not in asset_ids:
            raise ValueError(f"unresolved asset on instance {instance['id']}")
    for asset in output_scene["assets"]:
        for part in asset["parts"]:
            if part["materialSlot"] not in asset["materials"]:
                raise ValueError(f"unresolved material slot on {asset['id']}.{part['id']}")
    if set(source_map) != set(instance_ids):
        missing = sorted(set(instance_ids) - set(source_map))[:10]
        extra = sorted(set(source_map) - set(instance_ids))[:10]
        raise ValueError(f"source-to-object map is incomplete: missing={missing}, extra={extra}")

    destination = output_path or civic / "object-scene-v1.json"
    dump(destination, output_scene)
    return {
        "output": str(destination),
        "sourceRevision": source.get("revision"),
        "legacyInstanceCount": len(instances),
        "objectInstanceCount": len(converted_instances),
        "assetCount": len(assets),
        "cupolaPartCount": len(cupola_parts),
        "geodePartCountPerInstance": len(geode_parts),
        "geodeMeshPairsVerified": len(right_by_key),
        "geometryResourcesReferenced": len(definitions),
        "sourceMapComplete": len(source_map) == len(instances),
        "sourceSceneModified": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene_root", type=Path,
                        help="staged scene root containing benchmark-civic/scene.json")
    parser.add_argument("--output", type=Path,
                        help="output JSON path (default: benchmark-civic/object-scene-v1.json)")
    args = parser.parse_args()
    print(json.dumps(convert(args.scene_root, args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
