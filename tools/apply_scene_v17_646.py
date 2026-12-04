"""V17.646: move the V17.645 mockingjay plaque onto the visible side of the facade."""
from __future__ import annotations

import json
import math
from pathlib import Path

SOURCE_REVISION = "V17.645"
PATCH_REVISION = "V17.646"
MESH_ID = "v645_mockingjay_relief"
PLAQUE_ID = "v645_mockingjay_plaque"
RELIEF_ID = "v645_mockingjay_relief"
BOLT_IDS = [f"v645_mockingjay_bolt_{i:02d}" for i in range(1, 5)]
OLD_PLATE = {"position": [0.0, 11.8, -4.355], "size": [18.0, 14.2, 0.32]}
NEW_PLATE_POSITION = [0.0, 11.8, -3.30]
EXISTING_FACADE_ART_FRONT_Z = -3.57
CORNICE = {"position": [0, 4.35, -4.6], "size": [96, 0.4, 0.74]}
RELIEF_DEPTH = 0.131743


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dump(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def require(ok: bool, message: str):
    if not ok:
        raise ValueError(message)


def apply_patch(scene_path):
    scene_path = Path(scene_path)
    root = scene_path.parent
    scene = load(scene_path)
    require(scene.get("revision") == SOURCE_REVISION, f"Expected {SOURCE_REVISION} as the correction base")

    sector = scene["sectors"][0]
    geometry_rel = "geometry/v17_645-mockingjay.json"
    instances_rel = "instances/v17_645-mockingjay.json"
    require(geometry_rel in sector["geometry"] and instances_rel in sector["instances"],
            "V17.645 mockingjay objects are not referenced by the scene")
    geometry_path = root / geometry_rel
    instances_path = root / instances_rel
    geometry_doc = load(geometry_path)
    instances_doc = load(instances_path)

    objects = []
    for rel in sector["instances"]:
        objects.extend(load(root / rel).get("instances", []))
    by_id = {}
    for obj in objects:
        by_id.setdefault(obj.get("id"), []).append(obj)

    plaque = by_id.get(PLAQUE_ID, [])
    relief = by_id.get(RELIEF_ID, [])
    bolts = [by_id.get(bolt_id, []) for bolt_id in BOLT_IDS]
    require(len(plaque) == 1 and len(relief) == 1 and all(len(x) == 1 for x in bolts),
            "Expected one complete V17.645 mockingjay assembly")
    plaque, relief = plaque[0], relief[0]
    require(plaque["position"] == OLD_PLATE["position"] and plaque["size"] == OLD_PLATE["size"],
            "V17.645 plaque placement changed; re-audit before moving it")
    require(relief.get("geometry") == MESH_ID and relief.get("position") == [0, 0, 0],
            "Unexpected V17.645 relief instance transform")
    instances_by_id = {obj.get("id"): obj for obj in instances_doc.get("instances", [])}
    require(PLAQUE_ID in instances_by_id and all(bolt_id in instances_by_id for bolt_id in BOLT_IDS),
            "Mockingjay instances are not present in the patch file")

    facade_art = [
        obj for obj in objects
        if "Architecture/Palais/Mosaique extérieure du personnage/" in obj.get("parent", "")
        and len(obj.get("position", [])) == 3 and len(obj.get("size", [])) == 3
    ]
    require(any(obj.get("id") == "v17_000445" for obj in facade_art),
            "Central facade artwork is missing; re-audit the mounting plane")
    facade_front_z = max(obj["position"][2] + obj["size"][2] / 2 for obj in facade_art)
    require(abs(facade_front_z - EXISTING_FACADE_ART_FRONT_Z) < 0.002,
            "Facade artwork depth changed; re-audit the mounting clearance")

    camera_doc = None
    for rel in sector.get("cameras", []):
        doc = load(root / rel)
        camera_doc = next((c for c in doc.get("cameras", []) if c.get("id") == "v4_place"), camera_doc)
    require(camera_doc is not None, "Default place camera is missing")
    require(camera_doc["position"][2] > camera_doc["target"][2] > facade_front_z,
            "Camera no longer views the facade from its +Z side")

    instances_by_id[PLAQUE_ID]["position"] = list(NEW_PLATE_POSITION)
    plate_back_z = NEW_PLATE_POSITION[2] - OLD_PLATE["size"][2] / 2
    plate_front_z = NEW_PLATE_POSITION[2] + OLD_PLATE["size"][2] / 2
    facade_clearance = plate_back_z - facade_front_z
    require(facade_clearance >= 0.05,
            "Plaque still intersects or sits behind the facade artwork")

    mesh_list = geometry_doc.get("meshes", [])
    matches = [mesh for mesh in mesh_list if mesh.get("id") == MESH_ID]
    require(len(matches) == 1, "V17.645 relief mesh is missing or duplicated")
    mesh = matches[0]
    vertices = mesh.get("vertices", [])
    faces = mesh.get("faces", [])
    uv = mesh.get("uv", [])
    require(len(vertices) == 18132 and len(faces) == 36280 and len(uv) == len(vertices),
            "Unexpected V17.645 mesh counts or UV mapping")
    old_min_z = min(v[2] for v in vertices)
    old_max_z = max(v[2] for v in vertices)
    require(abs(old_min_z - (-4.615)) < 0.002 and abs(old_max_z - (-4.483258)) < 0.002,
            "V17.645 relief mesh depth changed; re-audit before translation")

    dz = plate_front_z - old_min_z
    for vertex in vertices:
        vertex[2] = round(vertex[2] + dz, 6)
    new_min_z = min(v[2] for v in vertices)
    new_max_z = max(v[2] for v in vertices)
    require(abs(new_min_z - plate_front_z) <= 0.000002,
            "Relief back surface is not flush with the plaque face")
    require(abs((new_max_z - new_min_z) - RELIEF_DEPTH) < 0.001,
            "Relief depth changed during translation")

    x0 = NEW_PLATE_POSITION[0] - OLD_PLATE["size"][0] / 2
    x1 = NEW_PLATE_POSITION[0] + OLD_PLATE["size"][0] / 2
    y0 = NEW_PLATE_POSITION[1] - OLD_PLATE["size"][1] / 2
    y1 = NEW_PLATE_POSITION[1] + OLD_PLATE["size"][1] / 2
    require(all(x0 + 1.0 <= v[0] <= x1 - 1.0 and y0 + 1.0 <= v[1] <= y1 - 1.0
                for v in vertices), "Relief extends outside the plaque margins")

    positive_z_faces = 0
    nondegenerate = 0
    for face in faces:
        require(len(face) == 3 and all(0 <= i < len(vertices) for i in face),
                "Relief face contains an invalid vertex index")
        a, b, c = (vertices[i] for i in face)
        ux, uy, uz = (b[j] - a[j] for j in range(3))
        vx, vy, vz = (c[j] - a[j] for j in range(3))
        nz = ux * vy - uy * vx
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        area2 = math.sqrt(nx * nx + ny * ny + nz * nz)
        require(area2 > 1e-10, "Relief contains a degenerate triangle")
        nondegenerate += 1
        if nz > 1e-8:
            positive_z_faces += 1
    require(nondegenerate == 36280 and positive_z_faces > 5000,
            "Relief has insufficient outward faces toward the facade camera")

    for bolt_id in BOLT_IDS:
        instances_by_id[bolt_id]["position"][2] = -3.12

    mesh["note"] = "WARP R5 bronze mockingjay relief; translated onto the visible +Z facade side in V17.646."
    dump(geometry_path, geometry_doc)
    dump(instances_path, instances_doc)

    cornice_top = CORNICE["position"][1] + CORNICE["size"][1] / 2
    plaque_bottom = NEW_PLATE_POSITION[1] - OLD_PLATE["size"][1] / 2
    plaque_top = NEW_PLATE_POSITION[1] + OLD_PLATE["size"][1] / 2
    cornice_clearance = plaque_bottom - cornice_top
    require(abs(cornice_clearance - 0.15) < 0.001 and plaque_top < 19.0,
            "Plaque vertical clearance changed")

    policy = scene.get("zReflectAuthorPolicy", {})
    policy["sceneRevision"] = PATCH_REVISION
    policy["sceneTag"] = "scene-reflect-V17.646"
    policy["baseSceneTag"] = "scene-reflect-V17.645"
    policy.setdefault("materialRules", {})["v645_mockingjay_bronze"] = {"planarReflection": "disabled"}
    scene["revision"] = scene["sceneVersion"] = PATCH_REVISION
    scene["name"] = "CSE WARP V17.646 — Geai moqueur visible sur la façade"
    scene["zReflectAuthorPolicy"] = policy
    dump(scene_path, scene)

    report = {
        "revision": PATCH_REVISION,
        "baseRevision": SOURCE_REVISION,
        "diagnosis": "V17.645 plaque and relief were behind the facade artwork; the camera observes this facade from +Z.",
        "placement": {
            "facadeArtworkFrontZ": round(facade_front_z, 3),
            "plaqueBackZ": round(plate_back_z, 3),
            "clearanceFromArtworkM": round(facade_clearance, 3),
            "plaqueFrontZ": round(plate_front_z, 3),
            "reliefBoundsZ": [round(new_min_z, 3), round(new_max_z, 3)],
            "cameraFacingDirection": "+Z",
            "corniceClearanceM": round(cornice_clearance, 3)
        },
        "asset": {
            "mesh": MESH_ID,
            "vertices": len(vertices),
            "triangles": len(faces),
            "uvPerVertex": True,
            "positiveZFaces": positive_z_faces,
            "fasteners": len(BOLT_IDS)
        },
        "preserved": {
            "existingFacadeArtworkChanged": 0,
            "lightSourcesChanged": 0,
            "sceneAlgorithmsChanged": 0
        },
        "validation": {
            "plaqueOutsideCurtainWall": True,
            "reliefFlushAndProudOfPlaque": True,
            "meshTopologyUnchanged": True,
            "corniceAndRoofClearance": True
        },
        "precomputedSidecars": "regenerated by the V17.646 native publication workflow"
    }
    dump(root / "reports/v646-mockingjay-facade.json", report)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    import sys
    apply_patch(sys.argv[1])

