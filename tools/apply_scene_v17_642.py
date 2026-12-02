"""V17.642: add physical fixtures for the entry cornice and elevator lights."""
from __future__ import annotations
import json
from pathlib import Path

ENTRY = [f"civic-light-{i:03d}" for i in range(40, 48)]
ELEVATOR = ["civic-light-011", "civic-light-027", "civic-light-035"]
EXPECTED = {
    "civic-light-011": [-38, 4.18, -34],
    "civic-light-027": [-38, 13.18, -34],
    "civic-light-035": [-42, 3.4, -32],
    **{f"civic-light-{i:03d}": [x, 4, -2.7] for i, x in zip(range(40, 48), [-39,-26,-13,0,13,26,39,47])},
}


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
    require(scene.get("revision") == "V17.641", "Expected V17.641 source scene")
    lights_path = root / "lighting/v8-nine-anomalies.json"
    lights_doc = load(lights_path)
    lights = {x["id"]: x for x in lights_doc["lights"]}
    fixture_path = root / "instances/v639-ceiling-luminaires.json"
    fixture_doc = load(fixture_path)
    fixtures = fixture_doc["instances"]
    old_ids = {x["id"] for x in fixtures}
    added = []
    for light_id in ENTRY + ELEVATOR:
        require(light_id in lights, f"Missing source: {light_id}")
        light = lights[light_id]
        require(light["position"] == EXPECTED[light_id], f"Unexpected light position: {light_id}")
        require(not light.get("owner"), f"Source already has an owner: {light_id}")
        x,y,z = map(float, light["position"])
        suffix = light_id[-3:]
        if light_id in ENTRY:
            parent = "Architecture/Entree/Eclairage encastre sous corniche/V17.642"
            stem = f"v642_entry_luminaire_{suffix}"
            housing_size, diffuser_size = [3.2, 0.09, 0.32], [3.0, 0.025, 0.24]
            housing_y, diffuser_y = y + 0.105, y + 0.035
        else:
            parent = "Interieur/Ascenseur et paliers/Luminaires visibles/V17.642"
            stem = f"v642_lift_luminaire_{suffix}"
            housing_size, diffuser_size = [0.48, 0.12, 0.72], [0.42, 0.025, 0.64]
            housing_y, diffuser_y = y + 0.105, y + 0.035
        housing_id, diffuser_id = stem + "_housing", stem + "_diffuser"
        require(housing_id not in old_ids and diffuser_id not in old_ids, f"Fixture already exists for {light_id}")
        fixtures.extend([
            {"id": housing_id, "parent": parent, "geometry": "unit_box", "material": "plaza_luminaire_bezel",
             "position": [x, housing_y, z], "size": housing_size, "rotationY": 0},
            {"id": diffuser_id, "parent": parent, "geometry": "unit_box", "material": "v639_ceiling_diffuser",
             "position": [x, diffuser_y, z], "size": diffuser_size, "rotationY": 0},
        ])
        old_ids.update((housing_id, diffuser_id))
        light["owner"] = diffuser_id
        light["localOffset"] = [0, -0.035, 0]
        light["localDirection"] = [0, -1, 0]
        light["coneCos"] = 0.0
        added.append({"light": light_id, "housing": housing_id, "diffuser": diffuser_id,
                      "position": light["position"], "color": light["color"],
                      "radius": light["radius"], "intensity": light["intensity"]})
    require(len(added) == 11, "Expected eight entry and three elevator fixtures")
    for item in added:
        light = lights[item["light"]]
        require(light["owner"] == item["diffuser"] and light["position"] == item["position"],
                f"Broken physical source mapping: {item['light']}")
        require(light["color"] == item["color"] and light["radius"] == item["radius"]
                and light["intensity"] == item["intensity"], f"Lighting changed unexpectedly: {item['light']}")
    scene["revision"] = scene["sceneVersion"] = "V17.642"
    dump(fixture_path, fixture_doc)
    dump(lights_path, lights_doc)
    dump(scene_path, scene)
    report = {"revision":"V17.642", "physicalFixturesAdded":len(added),
              "entryCornice": [x for x in added if x["light"] in ENTRY],
              "elevatorApproachAndLandings": [x for x in added if x["light"] in ELEVATOR],
              "lightingParametersChanged":False, "lt2AlgorithmsChanged":False}
    (root / "reports").mkdir(exist_ok=True)
    dump(root / "reports/v642-physical-light-fixtures.json", report)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    import sys
    apply_patch(sys.argv[1])
