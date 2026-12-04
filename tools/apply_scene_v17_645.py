"""V17.645: mount the bronze mockingjay relief on the civic palace facade."""
from __future__ import annotations

import json
import math
import shutil
import struct
from pathlib import Path


PATCH_REVISION = "V17.645"
SOURCE_REVISION = "V17.644"
MESH_ID = "v645_mockingjay_relief"
INSTANCE_IDS = {
    "plaque": "v645_mockingjay_plaque",
    "relief": "v645_mockingjay_relief",
    "bolts": [f"v645_mockingjay_bolt_{i:02d}" for i in range(1, 5)],
}
PLATE_POSITION = [0.0, 11.8, -4.355]
PLATE_SIZE = [18.0, 14.2, 0.32]
RELIEF_POSITION = [0.0, 11.8, -4.615]
RELIEF_SCALE = [12.5, 12.5, 3.0]
FRONT_FACADE_Z = -4.175
ENTRANCE_CORNICE = {"position": [0, 4.35, -4.6], "size": [96, 0.4, 0.74]}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dump(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def require(ok: bool, message: str):
    if not ok:
        raise ValueError(message)


def read_mesh_asset(path: Path):
    raw = path.read_bytes()
    header_size = struct.calcsize("<8sIIIII")
    require(len(raw) >= header_size, "Mockingjay binary mesh is truncated")
    magic, version, vertex_count, index_count, reserved_a, reserved_b = struct.unpack_from("<8sIIIII", raw)
    require(magic == b"CSEJAY1\0" and version == 1, "Unsupported mockingjay mesh asset")
    require(reserved_a == 0 and reserved_b == 0, "Mockingjay mesh header has nonzero reserved fields")
    require(vertex_count == 18132 and index_count == 36280 * 3, "Unexpected mockingjay mesh counts")
    expected_size = header_size + vertex_count * 3 * 4 + vertex_count * 2 * 4 + index_count * 2
    require(len(raw) == expected_size, "Mockingjay mesh byte count does not match its header")
    offset = header_size
    positions = [struct.unpack_from("<3f", raw, offset + i * 12) for i in range(vertex_count)]
    offset += vertex_count * 12
    uvs = [struct.unpack_from("<2f", raw, offset + i * 8) for i in range(vertex_count)]
    offset += vertex_count * 8
    indices = struct.unpack_from("<" + "H" * index_count, raw, offset)
    require(max(indices) < vertex_count, "Mockingjay mesh index is outside the vertex array")
    require(all(0.0 <= u <= 1.0 and 0.0 <= v <= 1.0 for u, v in uvs), "Mockingjay UV is outside 0..1")
    return positions, uvs, indices


def build_relief_mesh(positions, uvs, indices):
    sx, sy, sz = RELIEF_SCALE
    cx, cy, cz = RELIEF_POSITION
    vertices = [
        [round(x * sx + cx, 6), round(y * sy + cy, 6), round(z * sz + cz, 6)]
        for x, y, z in positions
    ]
    faces = [list(indices[i:i + 3]) for i in range(0, len(indices), 3)]
    require(len(faces) == 36280 and len(vertices) == len(uvs), "Mockingjay relief geometry count mismatch")
    # The source mesh front faces point toward -Z, matching the exterior side of the facade.
    outward = 0
    valid = 0
    for face in faces:
        a, b, c = (vertices[i] for i in face)
        ux, uy, uz = (b[j] - a[j] for j in range(3))
        vx, vy, vz = (c[j] - a[j] for j in range(3))
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        area2 = math.sqrt(nx * nx + ny * ny + nz * nz)
        require(area2 > 1e-10, "Mockingjay relief contains a degenerate triangle")
        valid += 1
        if nz < -1e-8:
            outward += 1
    require(valid == len(faces) and outward > 5000, "Mockingjay relief winding does not face the facade exterior")
    return {
        "id": MESH_ID,
        "type": "triangle_mesh",
        "vertices": vertices,
        "uv": [[round(u, 6), round(v, 6)] for u, v in uvs],
        "faces": faces,
        "note": "V17.645 bronze mockingjay relief; compact WARP R5 mesh, front winding toward exterior (-Z).",
    }, {"vertices": len(vertices), "triangles": len(faces), "outwardTriangles": outward}


def apply_patch(scene_path):
    scene_path = Path(scene_path)
    root = scene_path.parent
    scene = load(scene_path)
    require(scene.get("revision") == SOURCE_REVISION, f"Expected {SOURCE_REVISION} as the correction base")
    sectors = scene.get("sectors", [])
    require(len(sectors) == 1, "Unexpected V17 scene sector layout")
    sector = sectors[0]

    instances_path = root / "instances/v17_645-mockingjay.json"
    geometry_path = root / "geometry/v17_645-mockingjay.json"
    materials_path = root / "materials/v17_645-mockingjay.json"
    pbr_path = root / "pbr/v17_645-mockingjay.json"
    texture_path = root / "textures/v17.645-mockingjay-basecolor.jpg"
    require(not instances_path.exists() and not geometry_path.exists(), "V17.645 mockingjay patch is already present")

    source_assets = Path(__file__).resolve().parents[1] / "assets"
    mesh_asset = source_assets / "v17.645-mockingjay.meshbin"
    texture_asset = source_assets / "v17.645-mockingjay-basecolor.jpg"
    require(mesh_asset.is_file() and texture_asset.is_file(), "V17.645 mockingjay source assets are missing")
    positions, uvs, indices = read_mesh_asset(mesh_asset)
    relief_mesh, mesh_report = build_relief_mesh(positions, uvs, indices)

    current_instances = []
    for rel in sector["instances"]:
        current_instances.extend(load(root / rel).get("instances", []))
    by_id = {obj["id"]: obj for obj in current_instances}
    expected_ids = {INSTANCE_IDS["plaque"], INSTANCE_IDS["relief"], *INSTANCE_IDS["bolts"]}
    require(not (expected_ids & by_id.keys()), "A V17.645 mockingjay instance ID already exists")
    cornices = [obj for obj in current_instances if obj.get("id") == "v17_000203"]
    require(len(cornices) == 1 and cornices[0]["position"] == ENTRANCE_CORNICE["position"]
            and cornices[0]["size"] == ENTRANCE_CORNICE["size"], "Entrance cornice bounds changed; re-audit placement")
    require("v17_000445" in by_id and by_id["v17_000445"]["position"][2] > FRONT_FACADE_Z,
            "Expected central facade artwork to remain behind the exterior plane")

    px, py, pz = PLATE_POSITION
    sx, sy, sz = PLATE_SIZE
    cornice_top = ENTRANCE_CORNICE["position"][1] + ENTRANCE_CORNICE["size"][1] / 2
    require(py - sy / 2 > cornice_top + 0.1, "Plaque collides with the entry cornice")
    require(pz + sz / 2 < FRONT_FACADE_Z - 0.01, "Plaque is not clear of the exterior glazing plane")
    require(px - sx / 2 > -50 and px + sx / 2 < 50, "Plaque exceeds the central facade width")
    require(py + sy / 2 < 19.0, "Plaque collides with the upper facade lights")

    plaque_front = pz - sz / 2
    relief_min_z = min(v[2] for v in relief_mesh["vertices"])
    relief_max_z = max(v[2] for v in relief_mesh["vertices"])
    for x, y, z in relief_mesh["vertices"]:
        require(px - sx / 2 + 1.0 <= x <= px + sx / 2 - 1.0, "Relief extends outside the plaque width")
        require(py - sy / 2 + 1.0 <= y <= py + sy / 2 - 1.0, "Relief extends outside the plaque height")
        require(z > plaque_front - 0.15 and z < plaque_front + 0.04,
                "Relief is not mounted flush to the plaque face")
    require(relief_min_z < plaque_front - 0.08 and relief_max_z <= plaque_front + 0.04,
            "Mockingjay relief does not stand proud of the plaque")

    bolts = []
    bolt_z = -4.545
    for bolt_id, x, y in zip(INSTANCE_IDS["bolts"], (-8.0, 8.0, -8.0, 8.0), (5.7, 5.7, 17.9, 17.9)):
        bolts.append({"id": bolt_id, "parent": "Architecture/Palais/Mockingjay facade plaque/bronze fasteners",
                      "geometry": "unit_sphere", "material": "v645_mockingjay_bronze",
                      "position": [x, y, bolt_z], "size": [0.42, 0.42, 0.14], "rotationY": 0})

    instances = [
        {"id": INSTANCE_IDS["plaque"], "parent": "Architecture/Palais/Mockingjay facade plaque",
         "geometry": "unit_box", "material": "prp_concrete_raw", "position": PLATE_POSITION,
         "size": PLATE_SIZE, "rotationY": 0},
        {"id": INSTANCE_IDS["relief"], "parent": "Architecture/Palais/Mockingjay facade plaque/bronze mockingjay relief",
         "geometry": MESH_ID, "material": "v645_mockingjay_bronze", "position": [0, 0, 0],
         "size": [1, 1, 1], "rotationY": 0},
        *bolts,
    ]

    material_doc = {"format": "m3d-materials-v1", "materials": [
        {"id": "v645_mockingjay_bronze", "baseColor": [1.0, 1.0, 1.0], "roughness": 0.34,
         "metallic": 0.88, "transmission": 0.0, "ior": 1.5,
         "textureSet": "tex_v645_mockingjay_bronze", "origin": "WARP R5 bronze mockingjay basecolor texture; authored for V17.645 facade relief"},
    ]}
    pbr_doc = {"format": "m3d-pbr-v1", "library": "CSE WARP V17 authored facade ornament",
               "textureResolutionTarget": 2048, "channels": ["albedo"], "sets": [
        {"id": "tex_v645_mockingjay_bronze", "material": "v645_mockingjay_bronze", "pattern": "image",
         "resolution": 2048, "channels": ["albedo"], "imageFile": "textures/v17.645-mockingjay-basecolor.jpg",
         "status": "V17.645: WARP R5 bronze albedo; RGB converted to JPEG quality 94, UVs retained"},
    ]}

    sector["geometry"].append("geometry/v17_645-mockingjay.json")
    sector["instances"].append("instances/v17_645-mockingjay.json")
    sector["materials"].append("materials/v17_645-mockingjay.json")
    sector["pbr"].append("pbr/v17_645-mockingjay.json")
    dump(geometry_path, {"format": "m3d-geometry-v1", "units": "m", "meshes": [relief_mesh]})
    dump(instances_path, {"format": "m3d-instances-v1", "instances": instances})
    dump(materials_path, material_doc)
    dump(pbr_path, pbr_doc)
    texture_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(texture_asset, texture_path)

    scene["revision"] = scene["sceneVersion"] = PATCH_REVISION
    scene["name"] = "CSE WARP V17.645 — emblème bronze du Geai moqueur"
    policy = scene.get("zReflectAuthorPolicy", {})
    policy["sceneRevision"] = PATCH_REVISION
    policy["sceneTag"] = "scene-reflect-V17.645"
    policy["baseSceneTag"] = "scene-reflect-V17.644"
    policy.setdefault("materialRules", {})["v645_mockingjay_bronze"] = {"planarReflection": "disabled"}
    scene["zReflectAuthorPolicy"] = policy
    dump(scene_path, scene)

    report = {
        "revision": PATCH_REVISION,
        "baseRevision": SOURCE_REVISION,
        "placement": {"plaquePosition": PLATE_POSITION, "plaqueSize": PLATE_SIZE,
                      "reliefCenter": RELIEF_POSITION, "reliefScale": RELIEF_SCALE,
                      "frontExteriorZ": FRONT_FACADE_Z, "corniceClearanceM": round(py - sy / 2 - cornice_top, 3)},
        "asset": {"mesh": MESH_ID, **mesh_report, "material": "v645_mockingjay_bronze",
                  "plaqueMaterial": "prp_concrete_raw", "fasteners": len(bolts)},
        "preserved": {"existingInstancesChanged": 0, "lightSourcesChanged": 0,
                      "existingZReflectMaterialRulesChanged": 0, "newZReflectMaterialRules": 1,
                      "sceneAlgorithmsChanged": 0},
        "validation": {"sourceMeshBounds": "1.0 x 0.794955 x 0.043914 m",
                       "reliefBoundsM": [12.5, 9.937, 0.132],
                       "outwardNormal": "-Z / exterior facade", "uvPerVertex": True,
                       "frontFacadeAndCorniceClearance": True},
        "precomputedSidecars": "must be regenerated by the scene publisher before release",
    }
    dump(root / "reports/v645-mockingjay-facade.json", report)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    import sys
    apply_patch(sys.argv[1])
