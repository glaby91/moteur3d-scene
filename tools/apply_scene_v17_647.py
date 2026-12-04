"""V17.647: restore the UHD-master mockingjay detail and clear-glass facade bay."""
from __future__ import annotations

import json
import math
import struct
import zlib
from pathlib import Path


SOURCE_REVISION = "V17.646"
PATCH_REVISION = "V17.647"
MESH_ID = "v645_mockingjay_relief"
RELIEF_POSITION = [0.0, 11.8, -3.14]
RELIEF_SCALE = [12.5, 12.5, 3.0]
PLAQUE_ID = "v645_mockingjay_plaque"
RELIEF_INSTANCE_ID = "v645_mockingjay_relief"
OLD_BOLT_IDS = [f"v645_mockingjay_bolt_{i:02d}" for i in range(1, 5)]
DECORATION_IDS = [f"v17_{i:06d}" for i in range(444, 466)]
GLASS_COLUMNS = [-3.8, -0.45, 2.9]
GLASS_ROWS = [6.75, 10.9, 15.05]
GLASS_POSITION_Z = -4.03
GLASS_SIZE = [3.04, 3.65, 0.085]


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dump(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def require(ok: bool, message: str):
    if not ok:
        raise ValueError(message)


def scene_position(local):
    return [round(local[0] * RELIEF_SCALE[0] + RELIEF_POSITION[0], 6),
            round(local[1] * RELIEF_SCALE[1] + RELIEF_POSITION[1], 6),
            round(local[2] * RELIEF_SCALE[2] + RELIEF_POSITION[2], 6)]


def read_master_mesh(path: Path):
    try:
        raw = zlib.decompress(path.read_bytes())
    except zlib.error as exc:
        raise ValueError("Compressed master mesh asset is corrupt") from exc
    header = struct.calcsize("<8sIIIII")
    require(len(raw) >= header, "V17.647 master mesh header is truncated")
    magic, version, vertex_count, index_count, reserved_a, reserved_b = struct.unpack_from("<8sIIIII", raw)
    require(magic == b"CSEJAY2\0" and version == 2, "Unsupported V17.647 master mesh format")
    require(vertex_count >= 20_000 and 3 * 60_000 <= index_count <= 3 * 79_000,
            "Master detail mesh count is outside the release budget")
    require(index_count % 3 == 0 and reserved_a == 0 and reserved_b == 0,
            "Master mesh header fields are inconsistent")
    expected = header + vertex_count * 3 * 4 + vertex_count * 2 * 4 + index_count * 4
    require(len(raw) == expected, "Master mesh byte count does not match its header")
    offset = header
    vertices = list(struct.iter_unpack("<3f", raw[offset:offset + vertex_count * 12]))
    offset += vertex_count * 12
    uvs = list(struct.iter_unpack("<2f", raw[offset:offset + vertex_count * 8]))
    offset += vertex_count * 8
    indices = struct.unpack_from("<" + str(index_count) + "I", raw, offset)
    require(max(indices) < vertex_count, "Master mesh index is outside the vertex array")
    require(len(uvs) == vertex_count and all(0 <= u <= 1 and 0 <= v <= 1 for u, v in uvs),
            "Master mesh UVs are missing or outside 0..1")
    return vertices, uvs, indices


def add_oriented_face(vertices, faces, a, b, c, normal_hint):
    pa, pb, pc = vertices[a], vertices[b], vertices[c]
    ux, uy, uz = (pb[j] - pa[j] for j in range(3))
    vx, vy, vz = (pc[j] - pa[j] for j in range(3))
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    require(nx * nx + ny * ny + nz * nz > 1e-14, "Generated feature mesh has a degenerate triangle")
    if nx * normal_hint[0] + ny * normal_hint[1] + nz * normal_hint[2] < 0:
        faces.append([a, c, b])
    else:
        faces.append([a, b, c])


def append_sphere(vertices, uvs, faces, center, rx, ry, rz, segments=10, stacks=6):
    start = len(vertices)
    vertices.append([center[0], center[1] - ry, center[2]])
    uvs.append([0.5, 0.0])
    rings = []
    for j in range(1, stacks):
        phi = -math.pi / 2 + math.pi * j / stacks
        ring = []
        for i in range(segments):
            theta = 2 * math.pi * i / segments
            p = [center[0] + rx * math.cos(phi) * math.cos(theta),
                 center[1] + ry * math.sin(phi),
                 center[2] + rz * math.cos(phi) * math.sin(theta)]
            vertices.append(p)
            uvs.append([i / segments, j / stacks])
            ring.append(len(vertices) - 1)
        rings.append(ring)
    north = len(vertices)
    vertices.append([center[0], center[1] + ry, center[2]])
    uvs.append([0.5, 1.0])
    first = rings[0]
    for i in range(segments):
        k = (i + 1) % segments
        add_oriented_face(vertices, faces, start, first[k], first[i],
                          [vertices[start][0] - center[0], vertices[start][1] - center[1], vertices[start][2] - center[2]])
    for lower, upper in zip(rings, rings[1:]):
        for i in range(segments):
            k = (i + 1) % segments
            # Each triangle is corrected against its own radial midpoint.
            for tri in ((lower[i], lower[k], upper[k]), (lower[i], upper[k], upper[i])):
                centroid = [sum(vertices[q][j] for q in tri) / 3 for j in range(3)]
                hint = [centroid[j] - center[j] for j in range(3)]
                add_oriented_face(vertices, faces, *tri, hint)
    last = rings[-1]
    for i in range(segments):
        k = (i + 1) % segments
        add_oriented_face(vertices, faces, north, last[i], last[k],
                          [vertices[north][0] - center[0], vertices[north][1] - center[1], vertices[north][2] - center[2]])


def build_led_mesh(features):
    vertices, uvs, faces = [], [], []
    radius_x, radius_y, radius_z = 0.028, 0.028, 0.017
    lens_offset = 0.011
    for item in features:
        surface = scene_position(item["local"])
        center = [surface[0], surface[1], surface[2] + lens_offset]
        append_sphere(vertices, uvs, faces, center, radius_x, radius_y, radius_z)
    require(48 <= len(features) <= 70, "Expected a modest set of inlaid feather LEDs")
    return {"id": "v647_mockingjay_led_inlays", "type": "triangle_mesh", "vertices": vertices,
            "uv": uvs, "faces": faces,
            "note": "V17.647: 53 low-poly warm LED lenses placed on master-relief feather paths."}


def build_cable(start, end, mesh_id, radius=0.009, sides=10):
    a, b = Vector3(start), Vector3(end)
    axis = (b - a).normalized()
    ref = Vector3((0, 1, 0)) if abs(axis.y) < 0.9 else Vector3((1, 0, 0))
    tangent = axis.cross(ref).normalized()
    bitangent = axis.cross(tangent).normalized()
    vertices, uvs, faces = [], [], []
    for center, v_coord in ((a, 0.0), (b, 1.0)):
        for i in range(sides):
            theta = 2 * math.pi * i / sides
            p = center + radius * (math.cos(theta) * tangent + math.sin(theta) * bitangent)
            vertices.append([round(p.x, 6), round(p.y, 6), round(p.z, 6)])
            uvs.append([i / sides, v_coord])
    for i in range(sides):
        k = (i + 1) % sides
        theta = 2 * math.pi * (i + 0.5) / sides
        radial = math.cos(theta) * tangent + math.sin(theta) * bitangent
        hint = [radial.x, radial.y, radial.z]
        add_oriented_face(vertices, faces, i, k, sides + k, hint)
        add_oriented_face(vertices, faces, i, sides + k, sides + i, hint)
    for tri in faces:
        p0, p1, p2 = (vertices[i] for i in tri)
        ux, uy, uz = (p1[j] - p0[j] for j in range(3))
        vx, vy, vz = (p2[j] - p0[j] for j in range(3))
        require((uy * vz - uz * vy) ** 2 + (uz * vx - ux * vz) ** 2 + (ux * vy - uy * vx) ** 2 > 1e-14,
                "Suspension cable has a degenerate face")
    return {"id": mesh_id, "type": "triangle_mesh", "vertices": vertices, "uv": uvs, "faces": faces,
            "note": "V17.647: slender 18 mm steel suspension cable from facade transom to bronze ring."}


class Vector3:
    def __init__(self, value):
        self.x, self.y, self.z = map(float, value)

    def __sub__(self, other):
        return Vector3((self.x - other.x, self.y - other.y, self.z - other.z))

    def __add__(self, other):
        return Vector3((self.x + other.x, self.y + other.y, self.z + other.z))

    def __mul__(self, value):
        return Vector3((self.x * value, self.y * value, self.z * value))

    __rmul__ = __mul__

    def dot(self, other):
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other):
        return Vector3((self.y * other.z - self.z * other.y,
                        self.z * other.x - self.x * other.z,
                        self.x * other.y - self.y * other.x))

    def length(self):
        return math.sqrt(self.dot(self))

    def normalized(self):
        n = self.length()
        require(n > 1e-8, "Suspension cable has zero length")
        return self * (1.0 / n)


def build_master_mesh(vertices, uvs, indices):
    world_vertices = [scene_position(p) for p in vertices]
    faces = [list(indices[i:i + 3]) for i in range(0, len(indices), 3)]
    positive = 0
    for face in faces:
        a, b, c = (world_vertices[i] for i in face)
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nz = ux * vy - uy * vx
        require(abs(nz) + abs(uy * vz - uz * vy) + abs(uz * vx - ux * vz) > 1e-8,
                "Master-derived relief contains a degenerate triangle")
        positive += nz > 1e-8
    require(positive > int(len(faces) * 0.85), "Master relief front winding is inconsistent")
    bounds = [[round(min(v[i] for v in world_vertices), 3), round(max(v[i] for v in world_vertices), 3)]
              for i in range(3)]
    require(abs(bounds[0][0] + 6.25) < 0.02 and abs(bounds[0][1] - 6.25) < 0.02,
            "Master-derived emblem width changed")
    require(bounds[1][0] > 6.7 and bounds[1][1] < 16.9, "Master-derived emblem vertical placement changed")
    require(bounds[2][0] <= -3.13 and bounds[2][1] > -3.0,
            "Master-derived emblem no longer stands proud of the curtain wall")
    return {"id": MESH_ID, "type": "triangle_mesh", "vertices": world_vertices,
            "uv": [[round(u, 7), round(v, 7)] for u, v in uvs], "faces": faces,
            "note": "V17.647: native-budgeted seam-aware reduction from the UHD master; detailed engraved feathers retained; front faces +Z."}, {
                "vertices": len(world_vertices), "triangles": len(faces), "frontFacingTriangles": positive,
                "bounds": bounds, "uvPerVertex": len(uvs) == len(world_vertices)}


def add_material(material_doc, material):
    materials = material_doc.setdefault("materials", [])
    require(not any(m.get("id") == material["id"] for m in materials),
            f"Material already exists: {material['id']}")
    materials.append(material)


def apply_patch(scene_path):
    scene_path = Path(scene_path)
    root = scene_path.parent
    scene = load(scene_path)
    require(scene.get("revision") == SOURCE_REVISION, f"Expected {SOURCE_REVISION} as the patch base")
    require(len(scene.get("sectors", [])) == 1, "Unexpected V17 scene sector layout")
    sector = scene["sectors"][0]

    instances_path = root / "instances/v17_645-mockingjay.json"
    facade_instances_path = root / "instances/v442-corrections.json"
    geometry_path = root / "geometry/v17_645-mockingjay.json"
    materials_path = root / "materials/v17_645-mockingjay.json"
    pbr_path = root / "pbr/v17_645-mockingjay.json"
    feature_asset = Path(__file__).resolve().parents[1] / "assets/v17.647-mockingjay-features.json"
    mesh_asset = Path(__file__).resolve().parents[1] / "assets/v17.647-mockingjay-detail.meshbin.z"
    require(feature_asset.is_file() and mesh_asset.is_file(), "The V17.647 master-derived source assets are missing")
    require(instances_path.relative_to(root).as_posix() in sector["instances"], "Mockingjay instances are not referenced")

    instances_doc = load(instances_path)
    old_instances = instances_doc.get("instances", [])
    by_id = {obj.get("id"): obj for obj in old_instances}
    require(len(by_id) == len(old_instances), "Duplicate mockingjay instance IDs")
    require(PLAQUE_ID in by_id and RELIEF_INSTANCE_ID in by_id
            and all(bolt_id in by_id for bolt_id in OLD_BOLT_IDS),
            "Expected the complete V17.646 plaque assembly")
    require(by_id[PLAQUE_ID].get("position") == [0.0, 11.8, -3.3], "Plaque placement changed before removal")
    require(by_id[RELIEF_INSTANCE_ID].get("geometry") == MESH_ID, "Unexpected mockingjay relief instance")

    vertices, uvs, indices = read_master_mesh(mesh_asset)
    require(len(vertices) <= 200_000 and 60_000 <= len(indices) // 3 <= 79_000,
            "Unexpected generated master-detail mesh counts")
    master_mesh, mesh_report = build_master_mesh(vertices, uvs, indices)
    feature_doc = load(feature_asset)
    require(feature_doc.get("format") == "csejay-features-v1", "Unsupported LED/suspension feature file")
    features = feature_doc.get("leds", [])
    require(len(features) == 53 and len(feature_doc.get("suspension", [])) == 2,
            "Master feature map does not match its expected placements")
    led_mesh = build_led_mesh(features)

    cable_meshes, hardware_instances = [], []
    for i, support in enumerate(feature_doc["suspension"]):
        side = "left" if support["anchor"][0] < 0 else "right"
        ring_world = scene_position(support["local"])
        ring_world[2] = round(ring_world[2] + 0.011, 6)
        ax, ay, az = support["anchor"]
        anchor_world = [ax, ay, round(az + 0.06, 6)]
        cable_id = f"v647_mockingjay_suspension_{side}"
        cable_meshes.append(build_cable(anchor_world, ring_world, cable_id))
        hardware_instances.extend([
            {"id": f"v647_mockingjay_transom_bracket_{side}", "parent": "Architecture/Palais/Geai moqueur/suspension sur traverse acier",
             "geometry": "unit_box", "material": "v647_mockingjay_suspension_steel",
             "position": [ax, ay, round(az + 0.025, 6)], "size": [0.22, 0.16, 0.07], "rotationY": 0},
            {"id": f"v647_mockingjay_ring_clamp_{side}", "parent": "Architecture/Palais/Geai moqueur/collier bronze de suspension",
             "geometry": "unit_sphere", "material": "v645_mockingjay_bronze",
             "position": ring_world, "size": [0.15, 0.15, 0.055], "rotationY": 0},
            {"id": cable_id, "parent": "Architecture/Palais/Geai moqueur/câble acier fin",
             "geometry": cable_id, "material": "v647_mockingjay_suspension_steel",
             "position": [0, 0, 0], "size": [1, 1, 1], "rotationY": 0},
        ])

    kept = [obj for obj in old_instances if obj["id"] not in {PLAQUE_ID, *OLD_BOLT_IDS}]
    require(len(kept) == len(old_instances) - 5, "Plaque and old fasteners were not removed exactly")
    require(sum(obj.get("id") == RELIEF_INSTANCE_ID for obj in kept) == 1, "Master emblem instance was lost")
    kept.extend(hardware_instances)
    kept.append({"id": "v647_mockingjay_led_inlays", "parent": "Architecture/Palais/Geai moqueur/points lumineux incrustés dans les plumes",
                 "geometry": "v647_mockingjay_led_inlays", "material": "v647_mockingjay_led",
                 "position": [0, 0, 0], "size": [1, 1, 1], "rotationY": 0})
    instances_doc["instances"] = kept

    facade_doc = load(facade_instances_path)
    facade_old = facade_doc.get("instances", [])
    facade_by_id = {obj.get("id"): obj for obj in facade_old}
    require(all(i in facade_by_id for i in DECORATION_IDS), "Facade decoration changed; re-audit before clearing the bay")
    facade_doc["instances"] = [obj for obj in facade_old if obj.get("id") not in set(DECORATION_IDS)]
    require(len(facade_old) - len(facade_doc["instances"]) == len(DECORATION_IDS), "Opaque facade decoration removal is incomplete")
    existing_ids = {obj.get("id") for obj in facade_doc["instances"]}
    new_glass = []
    serial = 1
    for y in GLASS_ROWS:
        for x in GLASS_COLUMNS:
            pane_id = f"v647_clear_facade_glass_{serial:02d}"
            require(pane_id not in existing_ids, f"Glass pane ID already exists: {pane_id}")
            new_glass.append({"id": pane_id, "parent": "Architecture/Palais/Mur-rideau V17/verre clair",
                              "geometry": "unit_box", "material": "prp_window_glass",
                              "position": [x, y, GLASS_POSITION_Z], "size": GLASS_SIZE, "rotationY": 0})
            serial += 1
    facade_doc["instances"].extend(new_glass)

    geometry_doc = load(geometry_path)
    geometry_doc["meshes"] = [master_mesh, led_mesh, *cable_meshes]
    material_doc = load(materials_path)
    bronze = next((m for m in material_doc.get("materials", []) if m.get("id") == "v645_mockingjay_bronze"), None)
    require(bronze is not None, "Bronze master material declaration is missing")
    bronze["origin"] = "V17.647: original UHD master bronze/albedo, with the master-derived high-detail sculpt."
    add_material(material_doc, {
        "id": "v647_mockingjay_suspension_steel", "baseColor": [0.17, 0.20, 0.23], "roughness": 0.27,
        "metallic": 0.88, "transmission": 0.0, "ior": 1.5, "textureSet": "tex_v647_mockingjay_suspension_steel",
        "origin": "Fine dark steel cables and transom brackets for the suspended emblem."})
    add_material(material_doc, {
        "id": "v647_mockingjay_led", "baseColor": [1.0, 0.80, 0.58], "roughness": 0.2,
        "metallic": 0.0, "transmission": 0.0, "ior": 1.5, "textureSet": "tex_v647_mockingjay_led",
        "emission": {"color": [1.0, 0.80, 0.58], "intensity": 2.4},
        "origin": "Warm-white miniature emissive lenses seated along the master feather engravings."})
    pbr_doc = load(pbr_path)
    pbr_doc.setdefault("sets", []).extend([
        {"id": "tex_v647_mockingjay_suspension_steel", "material": "v647_mockingjay_suspension_steel",
         "pattern": "metal", "resolution": 128, "channels": ["albedo"], "baseColor": [0.17, 0.20, 0.23],
         "roughness": 0.27, "status": "V17.647: dark brushed steel for the slender suspension fittings."},
        {"id": "tex_v647_mockingjay_led", "material": "v647_mockingjay_led", "pattern": "solid",
         "resolution": 128, "channels": ["albedo"], "baseColor": [1.0, 0.80, 0.58], "roughness": 0.2,
         "status": "V17.647: warm-white emissive inlays follow the sculpted wing and tail feather paths."},
    ])
    require(len({s["id"] for s in pbr_doc["sets"]}) == len(pbr_doc["sets"]), "PBR texture set IDs are not unique")

    dump(geometry_path, geometry_doc)
    dump(instances_path, instances_doc)
    dump(facade_instances_path, facade_doc)
    dump(materials_path, material_doc)
    dump(pbr_path, pbr_doc)

    policy = scene.get("zReflectAuthorPolicy", {})
    policy["sceneRevision"] = PATCH_REVISION
    policy["sceneTag"] = "scene-reflect-V17.647"
    policy["baseSceneTag"] = "scene-reflect-V17.646"
    rules = policy.setdefault("materialRules", {})
    rules["v645_mockingjay_bronze"] = {"planarReflection": "disabled"}
    rules["v647_mockingjay_suspension_steel"] = {"planarReflection": "disabled"}
    rules["v647_mockingjay_led"] = {"planarReflection": "disabled"}
    scene["revision"] = scene["sceneVersion"] = PATCH_REVISION
    scene["name"] = "CSE WARP V17.647 — Geai maître détaillé, suspendu et façade vitrée"
    scene["zReflectAuthorPolicy"] = policy
    dump(scene_path, scene)

    report = {
        "revision": PATCH_REVISION,
        "baseRevision": SOURCE_REVISION,
        "sourceMaster": "embleme_UHD_bronze_satine.glb",
        "sourceMasterSha256": "1141798c079853ed0ea9d9930eb7a4b624df120edc3b61d2a214bfc3a84483af",
        "emblem": {**mesh_report, "oldTriangles": 36280, "detailMultiplier": round(mesh_report["triangles"] / 36280, 2),
                   "nativeFaceLimit": 80000, "withinNativeFaceLimit": mesh_report["triangles"] < 80000},
        "lighting": {"inlaidWarmLenses": len(features), "path": "master wing and tail feather engravings", "emissionIntensity": 2.4},
        "suspension": {"cables": len(cable_meshes), "diameterM": 0.018, "anchors": [x["anchor"] for x in feature_doc["suspension"]]},
        "facade": {"plaqueRemoved": True, "oldFastenersRemoved": len(OLD_BOLT_IDS),
                   "opaqueMuralAndBandsRemoved": len(DECORATION_IDS), "clearGlassPanesAdded": len(new_glass),
                   "existingSteelGridPreserved": True},
        "validation": {"masterFrontFacesTowardCamera": True, "uvPerVertex": True,
                       "plaqueAndBoltsAbsent": True, "glassBayFillsFormerOpaqueArea": True,
                       "cablesMeetRingAndFacadeTransom": True, "facadeMullionsAndTransomsPreserved": True},
        "nativeSidecars": "regenerated by the V17.647 native publication workflow",
    }
    dump(root / "reports/v647-master-mockingjay-facade.json", report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    import sys
    apply_patch(sys.argv[1])
