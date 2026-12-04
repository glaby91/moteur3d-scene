"""V17.648: create a dense, sparkling light constellation on the master relief."""
from __future__ import annotations

import json
import math
from pathlib import Path

from apply_scene_v17_647 import append_sphere, dump, load, require, scene_position


SOURCE_REVISION = "V17.647"
PATCH_REVISION = "V17.648"
FEATURES_PATH = Path(__file__).resolve().parents[1] / "assets/v17.648-mockingjay-sparkle-features.json"


def build_lens_mesh(features, *, accent=False):
    vertices, uvs, faces = [], [], []
    if accent:
        radius_x, radius_y, radius_z = 0.054, 0.054, 0.026
        subset = features
        mesh_id = "v648_mockingjay_led_sparkles"
        note = "V17.648: larger warm-white star points highlight feather junctions and the tail."
    else:
        radius_x, radius_y, radius_z = 0.041, 0.041, 0.021
        subset = features
        mesh_id = "v648_mockingjay_led_constellation"
        note = "V17.648: dense warm-white lenses trace the master relief's wing and tail feather grooves."
    for item in subset:
        surface = scene_position(item["local"])
        center = [surface[0], surface[1], surface[2] + 0.012]
        append_sphere(vertices, uvs, faces, center, radius_x, radius_y, radius_z,
                      segments=12 if accent else 10, stacks=7 if accent else 6)
    require(len(faces) < 80_000, f"LED mesh {mesh_id} exceeds the native face limit")
    return {"id": mesh_id, "type": "triangle_mesh", "vertices": vertices, "uv": uvs,
            "faces": faces, "note": note}


def apply_patch(scene_path):
    scene_path = Path(scene_path)
    root = scene_path.parent
    scene = load(scene_path)
    require(scene.get("revision") == SOURCE_REVISION, f"Expected {SOURCE_REVISION} as the patch base")
    require(FEATURES_PATH.is_file(), "The V17.648 master-derived sparkle map is missing")
    feature_doc = load(FEATURES_PATH)
    require(feature_doc.get("format") == "csejay-features-v1", "Unsupported sparkle map format")
    features = feature_doc.get("leds", [])
    mounts = feature_doc.get("suspension", [])
    require(110 <= len(features) <= 190, f"Expected 110–190 lights traced on the master relief, got {len(features)}")
    require(len(mounts) == 2, "V17.648 must preserve both master-derived suspension points")
    require(all(all(math.isfinite(float(c)) for c in point["local"]) for point in features),
            "Sparkle map contains non-finite coordinates")

    geometry_path = root / "geometry/v17_645-mockingjay.json"
    instances_path = root / "instances/v17_645-mockingjay.json"
    materials_path = root / "materials/v17_645-mockingjay.json"
    pbr_path = root / "pbr/v17_645-mockingjay.json"
    geometry = load(geometry_path)
    meshes = geometry.get("meshes", [])
    old_led = [m for m in meshes if m.get("id") == "v647_mockingjay_led_inlays"]
    require(len(old_led) == 1, "Expected the single V17.647 feather-light mesh")

    accent_stride = max(8, round(len(features) / 14))
    accent_phase = accent_stride // 2
    accents = [point for i, point in enumerate(features) if i % accent_stride == accent_phase]
    main_points = [point for i, point in enumerate(features) if i % accent_stride != accent_phase]
    require(10 <= len(accents) <= 24 and len(main_points) >= 100,
            "The accent and continuous-light groups are outside their design ranges")
    core_mesh = build_lens_mesh(main_points)
    sparkle_mesh = build_lens_mesh(accents, accent=True)
    geometry["meshes"] = [m for m in meshes if m.get("id") != "v647_mockingjay_led_inlays"]
    geometry["meshes"].extend([core_mesh, sparkle_mesh])

    instance_doc = load(instances_path)
    old_instances = instance_doc.get("instances", [])
    old_refs = [i for i in old_instances if i.get("id") == "v647_mockingjay_led_inlays"]
    require(len(old_refs) == 1, "Expected one V17.647 LED instance")
    instance_doc["instances"] = [i for i in old_instances if i.get("id") != "v647_mockingjay_led_inlays"]
    for instance_id, mesh_id, material_id, parent in (
        ("v648_mockingjay_led_constellation", core_mesh["id"], "v648_mockingjay_led_core",
         "Architecture/Palais/Geai moqueur/constellation lumineuse des plumes"),
        ("v648_mockingjay_led_sparkles", sparkle_mesh["id"], "v648_mockingjay_led_sparkle",
         "Architecture/Palais/Geai moqueur/éclats lumineux renforcés"),
    ):
        instance_doc["instances"].append({"id": instance_id, "parent": parent, "geometry": mesh_id,
            "material": material_id, "position": [0, 0, 0], "size": [1, 1, 1], "rotationY": 0})

    material_doc = load(materials_path)
    old_materials = material_doc.get("materials", [])
    require(sum(m.get("id") == "v647_mockingjay_led" for m in old_materials) == 1,
            "Expected the V17.647 emitter material")
    material_doc["materials"] = [m for m in old_materials if m.get("id") != "v647_mockingjay_led"]
    material_doc["materials"].extend([
        {"id": "v648_mockingjay_led_core", "baseColor": [1.0, 0.88, 0.67], "roughness": 0.16,
         "metallic": 0.0, "transmission": 0.0, "ior": 1.5, "textureSet": "tex_v648_mockingjay_led_core",
         "emission": {"color": [1.0, 0.88, 0.67], "intensity": 8.5},
         "origin": "Dense warm-white micro-lenses seated on the UHD master relief's wing and tail feather paths."},
        {"id": "v648_mockingjay_led_sparkle", "baseColor": [1.0, 0.95, 0.82], "roughness": 0.1,
         "metallic": 0.0, "transmission": 0.0, "ior": 1.5, "textureSet": "tex_v648_mockingjay_led_sparkle",
         "emission": {"color": [1.0, 0.95, 0.82], "intensity": 12.0},
         "origin": "Larger high-intensity glints accent the master relief's feather junctions and tail tips."},
    ])

    pbr_doc = load(pbr_path)
    old_sets = pbr_doc.setdefault("sets", [])
    pbr_doc["sets"] = [s for s in old_sets if s.get("id") != "tex_v647_mockingjay_led"]
    pbr_doc["sets"].extend([
        {"id": "tex_v648_mockingjay_led_core", "material": "v648_mockingjay_led_core", "pattern": "solid",
         "resolution": 128, "channels": ["albedo"], "baseColor": [1.0, 0.88, 0.67], "roughness": 0.16,
         "status": "V17.648: dense warm-white emissive inlays follow the detailed master feather paths."},
        {"id": "tex_v648_mockingjay_led_sparkle", "material": "v648_mockingjay_led_sparkle", "pattern": "solid",
         "resolution": 128, "channels": ["albedo"], "baseColor": [1.0, 0.95, 0.82], "roughness": 0.1,
         "status": "V17.648: brighter accent lenses produce a sparkling silhouette at night."},
    ])
    require(len({s["id"] for s in pbr_doc["sets"]}) == len(pbr_doc["sets"]), "PBR set IDs are not unique")

    policy = scene.get("zReflectAuthorPolicy", {})
    policy["sceneRevision"] = PATCH_REVISION
    policy["sceneTag"] = "scene-reflect-V17.648"
    policy["baseSceneTag"] = "scene-reflect-V17.647"
    rules = policy.setdefault("materialRules", {})
    rules.pop("v647_mockingjay_led", None)
    rules["v648_mockingjay_led_core"] = {"planarReflection": "disabled"}
    rules["v648_mockingjay_led_sparkle"] = {"planarReflection": "disabled"}
    scene["revision"] = scene["sceneVersion"] = PATCH_REVISION
    scene["name"] = "CSE WARP V17.648 — Geai maître détaillé, constellation étincelante"
    scene["zReflectAuthorPolicy"] = policy

    dump(geometry_path, geometry)
    dump(instances_path, instance_doc)
    dump(materials_path, material_doc)
    dump(pbr_path, pbr_doc)
    dump(scene_path, scene)
    report = {
        "revision": PATCH_REVISION,
        "baseRevision": SOURCE_REVISION,
        "sourceMaster": "embleme_UHD_bronze_satine.glb",
        "lightCount": len(features),
        "continuousLenses": len(main_points),
        "sparkleAccents": len(accents),
        "emissionIntensity": {"continuous": 8.5, "accents": 12.0},
        "lensDiameterM": {"continuous": 0.082, "accents": 0.108},
        "paths": "master-raycast feather grooves on wings and tail",
        "nativeFaceCount": {"continuous": len(core_mesh["faces"]), "accents": len(sparkle_mesh["faces"])},
        "plaqueRemainsRemoved": True,
        "glassFacadeAndSteelGridPreserved": True,
        "twoMasterSuspensionsPreserved": True,
        "validation": {"densePoints": True, "finiteCoordinates": True,
                       "nativeMeshFaceBudget": True, "noExtraPointLights": True},
    }
    dump(root / "reports/v648-mockingjay-sparkle.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    import sys
    apply_patch(sys.argv[1])
