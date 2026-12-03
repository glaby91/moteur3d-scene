"""V17.643: apply the user's blue/red/lime indoor lighting selection."""
from __future__ import annotations
import json
from pathlib import Path

BLUE_LIGHTS = [f"civic-light-{i:03d}" for i in range(40, 48)]
RED_LIGHTS = ["civic-light-035"]
LIME_LIGHTS = [f"civic-light-{i:03d}" for i in range(22, 26)]
COLORS = {"blue": [35, 100, 255], "red": [255, 35, 35], "lime": [145, 255, 20]}
MATERIALS = {k: f"v643_diffuser_{k}" for k in COLORS}


def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def dump(p, obj):
    p.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def apply_patch(scene_path):
    scene_path = Path(scene_path)
    root = scene_path.parent
    scene = load(scene_path)
    require(scene.get("revision") == "V17.642", "Expected V17.642 as color-selection base")
    lights_path = root / "lighting/v8-nine-anomalies.json"
    light_doc = load(lights_path)
    lights = {x["id"]: x for x in light_doc["lights"]}
    fixture_path = root / "instances/v639-ceiling-luminaires.json"
    fixture_doc = load(fixture_path)
    instances = {x["id"]: x for x in fixture_doc["instances"]}
    material_path = root / "materials/v639-ceiling-luminaires.json"
    material_doc = load(material_path)
    materials = {x["id"]: x for x in material_doc["materials"]}
    require("v639_ceiling_diffuser" in materials, "Base opal material is missing")
    groups = (("blue", BLUE_LIGHTS), ("red", RED_LIGHTS), ("lime", LIME_LIGHTS))
    changed = []
    for color_name, ids in groups:
        material_id = MATERIALS[color_name]
        require(material_id not in materials, f"Color material already exists: {material_id}")
        rgb = COLORS[color_name]
        base = materials["v639_ceiling_diffuser"]
        material = {**base, "id": material_id,
                    "baseColor": [round(x / 255.0, 6) for x in rgb],
                    "emission": {"color": [round(x / 255.0, 6) for x in rgb],
                                 "intensity": base.get("emission", {}).get("intensity", 0.65)}}
        material_doc["materials"].append(material)
        for light_id in ids:
            require(light_id in lights, f"Missing source: {light_id}")
            light = lights[light_id]
            owner = light.get("owner")
            require(owner and owner in instances, f"Physical diffuser missing: {light_id}")
            fixture = instances[owner]
            require(fixture.get("material") == "v639_ceiling_diffuser",
                    f"Unexpected source diffuser material: {light_id}")
            old = {k: light[k] for k in ("position", "radius", "intensity", "color", "owner")}
            light["color"] = rgb
            fixture["material"] = material_id
            changed.append({"light": light_id, "colorName": color_name, "colorRGB": rgb,
                            "diffuser": owner, "position": old["position"],
                            "radius": old["radius"], "intensity": old["intensity"],
                            "oldColor": old["color"]})
    require(len(changed) == 13, "Expected 8 blue, 1 red and 4 lime sources")
    # Verify unrelated source parameters and all selected fixture ownership remain intact.
    for item in changed:
        light = lights[item["light"]]
        require(light["owner"] == item["diffuser"] and light["position"] == item["position"]
                and light["radius"] == item["radius"] and light["intensity"] == item["intensity"],
                f"Color update modified non-color lighting parameters: {item['light']}")
        require(instances[item["diffuser"]]["material"] == MATERIALS[item["colorName"]],
                f"Diffuser color does not match source color: {item['light']}")
    scene["revision"] = scene["sceneVersion"] = "V17.643"
    dump(lights_path, light_doc)
    dump(fixture_path, fixture_doc)
    dump(material_path, material_doc)
    dump(scene_path, scene)
    report = {"revision": "V17.643", "selection": {
        "option8": {"zone": "entry cornice", "lights": BLUE_LIGHTS, "color": "blue", "rgb": COLORS["blue"]},
        "option1": {"zone": "elevator approach", "lights": RED_LIGHTS, "color": "red", "rgb": COLORS["red"]},
        "option4": {"zone": "opposite side", "lights": LIME_LIGHTS, "color": "lime", "rgb": COLORS["lime"]}},
        "sourcesUpdated": len(changed), "intensitiesAndRadiiChanged": False,
        "positionsAndDirectionsChanged": False, "lt2AlgorithmsChanged": False}
    (root / "reports").mkdir(exist_ok=True)
    dump(root / "reports/v643-interior-color-selection.json", report)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    import sys
    apply_patch(sys.argv[1])
