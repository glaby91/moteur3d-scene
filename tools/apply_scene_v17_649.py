"""V17.649: add three suspended, planar hexagonal reflector panels to the pool hall."""
from __future__ import annotations

import json
import math
from pathlib import Path


SOURCE_REVISION = "V17.648"
PATCH_REVISION = "V17.649"
MIRROR_RADIUS = 2.0  # 4 m vertex-to-vertex reflective aperture
MIRROR_X = -30.25
MIRROR_Y = 11.2
MIRROR_ZS = (-42.0, -36.0, -30.0)
MURAL_Z = -54.14
ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def hex_vertices(radius, x=0.0):
    # Ordered around the vertical axis so the front face normal points toward +X.
    return [[x, radius * math.cos(i * math.pi / 3), radius * math.sin(i * math.pi / 3)]
            for i in range(6)]


def uv_for(point, radius=MIRROR_RADIUS):
    return [0.5 + point[2] / (2 * radius), 0.5 + point[1] / (2 * radius)]


def build_reflector_mesh():
    rim = hex_vertices(MIRROR_RADIUS)
    vertices = [[0.0, 0.0, 0.0], *rim]
    uv = [[0.5, 0.5], *[uv_for(p) for p in rim]]
    faces = [[0, 1 + i, 1 + ((i + 1) % 6)] for i in range(6)]
    return {"id": "v649_hexmirror_aperture", "type": "triangle_mesh",
            "vertices": vertices, "uv": uv, "faces": faces,
            "note": "V17.649: flat 4 m hexagonal mirror aperture, facing the pool hall (+X)."}


def build_frame_mesh():
    # Narrow champagne-aluminium rim set just in front of the mirror glass.
    outer = hex_vertices(2.08, x=0.055)
    inner = hex_vertices(MIRROR_RADIUS, x=0.055)
    vertices = outer + inner
    uv = [uv_for(p, 2.08) for p in vertices]
    faces = []
    for i in range(6):
        j = (i + 1) % 6
        faces.extend(([i, j, 6 + j], [i, 6 + j, 6 + i]))
    return {"id": "v649_hexmirror_frame", "type": "triangle_mesh",
            "vertices": vertices, "uv": uv, "faces": faces,
            "note": "V17.649: slim champagne-anodised frame around the 4 m reflective aperture."}


def append_cylinder(vertices, uv, faces, start, end, radius, sides=8):
    direction = [end[i] - start[i] for i in range(3)]
    length = math.sqrt(sum(x * x for x in direction))
    require(length > 0.1, "Suspension cable is too short")
    axis = [x / length for x in direction]
    reference = [0.0, 1.0, 0.0] if abs(axis[1]) < 0.9 else [0.0, 0.0, 1.0]
    cross = [axis[1] * reference[2] - axis[2] * reference[1],
             axis[2] * reference[0] - axis[0] * reference[2],
             axis[0] * reference[1] - axis[1] * reference[0]]
    cross_length = math.sqrt(sum(x * x for x in cross))
    u = [x / cross_length for x in cross]
    v = [axis[1] * u[2] - axis[2] * u[1],
         axis[2] * u[0] - axis[0] * u[2],
         axis[0] * u[1] - axis[1] * u[0]]
    base = len(vertices)
    for endpoint in (start, end):
        for i in range(sides):
            angle = 2 * math.pi * i / sides
            vertices.append([endpoint[k] + radius * (math.cos(angle) * u[k] + math.sin(angle) * v[k])
                             for k in range(3)])
            uv.append([i / sides, 0.0 if endpoint is start else 1.0])
    for i in range(sides):
        j = (i + 1) % sides
        faces.extend(([base + i, base + j, base + sides + j],
                      [base + i, base + sides + j, base + sides + i]))
    for i in range(1, sides - 1):
        faces.extend(([base + sides, base + sides + i, base + sides + i + 1],
                      [base, base + i + 1, base + i]))


def build_cables():
    vertices, uv, faces = [], [], []
    for z in MIRROR_ZS:
        for side in (-1, 1):
            # Ceiling truss to the upper side vertex of the panel, kept behind the frame.
            start = [-31.12, 18.4, z + side * 1.46]
            end = [MIRROR_X - 0.025, MIRROR_Y + 1.0, z + side * 1.46]
            append_cylinder(vertices, uv, faces, start, end, radius=0.023, sides=8)
    return {"id": "v649_hexmirror_suspension_cables", "type": "triangle_mesh",
            "vertices": vertices, "uv": uv, "faces": faces,
            "note": "V17.649: six fine stainless-steel suspension cables connect the mirrors to the roof truss."}


def apply_patch(scene_path):
    scene_path = Path(scene_path)
    root = scene_path.parent
    scene = load(scene_path)
    require(scene.get("revision") == SOURCE_REVISION,
            f"Expected {SOURCE_REVISION} as the patch base, found {scene.get('revision')}")
    require(len(MIRROR_ZS) == 3 and len(set(MIRROR_ZS)) == 3, "Expected three distinct mirror locations")
    require(all(math.isfinite(z) for z in MIRROR_ZS), "Mirror placement contains non-finite coordinates")
    nearest_mirror_edge = min(MIRROR_ZS) - MIRROR_RADIUS * math.sin(math.pi / 3)
    mural_clearance = abs(MURAL_Z - nearest_mirror_edge)
    require(mural_clearance > 8.0, "Mirror group is too close to the pool mural")

    sector = next((s for s in scene.get("sectors", []) if s.get("id") == "benchmark-leger"), None)
    require(sector is not None, "Missing benchmark-leger scene sector")
    file_refs = {
        "geometry": "geometry/v17_649-suspended-hex-mirrors.json",
        "instances": "instances/v17_649-suspended-hex-mirrors.json",
        "materials": "materials/v17_649-suspended-hex-mirrors.json",
        "pbr": "pbr/v17_649-suspended-hex-mirrors.json",
    }
    for key, path in file_refs.items():
        refs = sector.setdefault(key, [])
        require(path not in refs, f"Duplicate {key} reference: {path}")
        refs.append(path)

    geometry = {"format": "m3d-geometry-v1", "units": "m",
                "meshes": [build_reflector_mesh(), build_frame_mesh(), build_cables()]}
    instances = {"format": "m3d-instances-v1", "instances": []}
    for index, z in enumerate(MIRROR_ZS, 1):
        suffix = f"{index:02d}"
        instances["instances"].extend([
            {"id": f"v649_hexmirror_reflector_{suffix}",
             "parent": f"Interieur/Piscine olympique/Miroirs hexagonaux suspendus/{suffix} — miroir plan 4 m",
             "geometry": "v649_hexmirror_aperture", "material": "v649_hexmirror_silver",
             "position": [MIRROR_X, MIRROR_Y, z], "size": [1, 1, 1], "rotationY": 0,
             "planarReflection": "enabled"},
            {"id": f"v649_hexmirror_frame_{suffix}",
             "parent": f"Interieur/Piscine olympique/Miroirs hexagonaux suspendus/{suffix} — cadre aluminium",
             "geometry": "v649_hexmirror_frame", "material": "v649_hexmirror_frame_metal",
             "position": [MIRROR_X, MIRROR_Y, z], "size": [1, 1, 1], "rotationY": 0},
        ])
    instances["instances"].append({
        "id": "v649_hexmirror_suspension_cables",
        "parent": "Interieur/Piscine olympique/Miroirs hexagonaux suspendus/suspentes acier",
        "geometry": "v649_hexmirror_suspension_cables", "material": "v649_hexmirror_cable_steel",
        "position": [0, 0, 0], "size": [1, 1, 1], "rotationY": 0,
    })

    materials = {"format": "m3d-materials-v1", "materials": [
        {"id": "v649_hexmirror_silver", "baseColor": [0.76, 0.84, 0.9], "roughness": 0.035,
         "metallic": 0.98, "transmission": 0.02, "ior": 1.5, "opticalMirror": True,
         "textureSet": "tex_v649_hexmirror_silver",
         "origin": "V17.649: flat silvered-glass mirror aperture, 2% optical transmission keeps it in the runtime Z Escargot receiver index."},
        {"id": "v649_hexmirror_frame_metal", "baseColor": [0.61, 0.46, 0.25], "roughness": 0.24,
         "metallic": 0.88, "transmission": 0.0, "ior": 1.5, "textureSet": "tex_v649_hexmirror_frame_metal",
         "origin": "V17.649: narrow champagne-anodised aluminium hexagonal trim."},
        {"id": "v649_hexmirror_cable_steel", "baseColor": [0.22, 0.26, 0.3], "roughness": 0.23,
         "metallic": 0.9, "transmission": 0.0, "ior": 1.5, "textureSet": "tex_v649_hexmirror_cable_steel",
         "origin": "V17.649: slim dark stainless-steel roof suspension cables."},
    ]}
    pbr = {"format": "m3d-pbr-v1", "library": "CSE WARP V17 suspended hexagonal mirrors",
           "textureResolutionTarget": 128, "channels": 1, "sets": [
        {"id": "tex_v649_hexmirror_silver", "material": "v649_hexmirror_silver", "pattern": "solid",
         "resolution": 128, "channels": ["albedo"], "baseColor": [0.76, 0.84, 0.9], "roughness": 0.035,
         "status": "V17.649: polished silver mirror surfaces; the planar receiver is authored separately from the frame."},
        {"id": "tex_v649_hexmirror_frame_metal", "material": "v649_hexmirror_frame_metal", "pattern": "solid",
         "resolution": 128, "channels": ["albedo"], "baseColor": [0.61, 0.46, 0.25], "roughness": 0.24,
         "status": "V17.649: slim champagne-anodised frame."},
        {"id": "tex_v649_hexmirror_cable_steel", "material": "v649_hexmirror_cable_steel", "pattern": "solid",
         "resolution": 128, "channels": ["albedo"], "baseColor": [0.22, 0.26, 0.3], "roughness": 0.23,
         "status": "V17.649: fine suspension cables."},
    ]}

    for relative, value in ((file_refs["geometry"], geometry), (file_refs["instances"], instances),
                            (file_refs["materials"], materials), (file_refs["pbr"], pbr)):
        dump(root / relative, value)

    policy = scene.setdefault("zReflectAuthorPolicy", {})
    policy["sceneRevision"] = PATCH_REVISION
    policy["sceneTag"] = "scene-reflect-V17.649"
    policy["baseSceneTag"] = "scene-reflect-V17.648"
    rules = policy.setdefault("materialRules", {})
    rules["v649_hexmirror_silver"] = {"planarReflection": "enabled"}
    rules["v649_hexmirror_frame_metal"] = {"planarReflection": "disabled"}
    rules["v649_hexmirror_cable_steel"] = {"planarReflection": "disabled"}
    scene["revision"] = scene["sceneVersion"] = PATCH_REVISION
    scene["name"] = "CSE WARP V17.649 — miroirs hexagonaux suspendus dans le hall de piscine"
    dump(scene_path, scene)

    report = {
        "revision": PATCH_REVISION,
        "baseRevision": SOURCE_REVISION,
        "mirrorCount": 3,
        "reflectiveApertureM": {"vertexToVertex": 4.0, "flatToFlat": round(2 * MIRROR_RADIUS * math.cos(math.pi / 6), 6)},
        "positions": [[MIRROR_X, MIRROR_Y, z] for z in MIRROR_ZS],
        "frontNormal": [1.0, 0.0, 0.0],
        "receiver": "flat hexagonal faces, author-policy planarReflection=enabled",
        "framesAndCables": "separate non-reflective materials",
        "muralPlaneZ": MURAL_Z,
        "nearestMirrorClearanceFromMuralM": round(mural_clearance, 3),
        "frescoUnchanged": True,
        "rippledWaterReceiverSupport": "not implemented by this scene patch",
        "validation": {"threeDistinctInstances": True, "finitePlacement": True,
                       "mirrorAperturesPlanar": True, "muralClearanceOver8m": True},
    }
    dump(root / "reports/v649-suspended-hex-mirrors.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    import sys
    apply_patch(sys.argv[1])
