"""V17.641: restore visible ceiling-light pools on the underpass floor in LT2."""
from __future__ import annotations
import json, math
from pathlib import Path

MESH_ID = "v641_underpass_lit_slab_1m"
TARGET_INSTANCE = "v17_000011"
TARGET_LIGHTS = {f"civic-light-{i:03d}" for i in range(22, 26)}
NEW_RADIUS = 20.0
NEW_INTENSITY = 2.3
NX, NZ = 26, 50


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def add_triangle(vertices, uvs, faces, points, tex):
    base = len(vertices)
    vertices.extend([list(p) for p in points])
    uvs.extend([list(t) for t in tex])
    faces.append([base, base + 1, base + 2])


def grid_slab_mesh():
    vertices, uvs, faces = [], [], []
    def top(x, z):
        return (x, 0.5, z)
    def uv(x, z):
        return (x + 0.5, z + 0.5)
    # Subdivide only the large horizontal surface. Each cell is 1 m x 1 m,
    # allowing LT2's per-triangle light sample to resolve the actual light falloff.
    # Shared vertices across top cells preserve LT2 edge continuity while the
    # vertical sides keep independent vertices and their original hard edges.
    for iz in range(NZ + 1):
        z = -0.5 + iz / NZ
        for ix in range(NX + 1):
            x = -0.5 + ix / NX
            vertices.append([x, 0.5, z])
            uvs.append([x + 0.5, z + 0.5])
    def top_index(ix, iz):
        return iz * (NX + 1) + ix
    for iz in range(NZ):
        for ix in range(NX):
            a = top_index(ix, iz)
            b = top_index(ix, iz + 1)
            c = top_index(ix + 1, iz + 1)
            d = top_index(ix + 1, iz)
            faces.extend(([a, b, c], [a, c, d]))
    # Closed bottom and four sides, outward-facing, at the same box bounds.
    quads = [
        # bottom (-Y)
        [(-.5,-.5,-.5),(.5,-.5,-.5),(.5,-.5,.5),(-.5,-.5,.5)],
        # +X
        [(.5,-.5,-.5),(.5,.5,-.5),(.5,.5,.5),(.5,-.5,.5)],
        # -X
        [(-.5,-.5,.5),(-.5,.5,.5),(-.5,.5,-.5),(-.5,-.5,-.5)],
        # +Z
        [(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)],
        # -Z
        [(.5,-.5,-.5),(-.5,-.5,-.5),(-.5,.5,-.5),(.5,.5,-.5)],
    ]
    for q in quads:
        t = [(0,0),(1,0),(1,1),(0,1)]
        add_triangle(vertices, uvs, faces, (q[0],q[1],q[2]), (t[0],t[1],t[2]))
        add_triangle(vertices, uvs, faces, (q[0],q[2],q[3]), (t[0],t[2],t[3]))
    return {"id": MESH_ID, "type": "triangle_mesh", "vertices": vertices, "uv": uvs,
            "faces": faces, "note": "V17.641: 1m top grid for LT2 per-triangle local-light sampling; same unit-box bounds."}


def simulated_floor_coverage(lights, instance):
    p, size = instance["position"], instance["size"]
    y = float(p[1]) + float(size[1]) / 2.0
    active = [l for l in lights if l.get("id") in TARGET_LIGHTS]
    values = []
    for iz in range(NZ):
        z0 = float(p[2]) - float(size[2])/2 + iz*float(size[2])/NZ
        z1 = float(p[2]) - float(size[2])/2 + (iz+1)*float(size[2])/NZ
        for ix in range(NX):
            x0 = float(p[0]) - float(size[0])/2 + ix*float(size[0])/NX
            x1 = float(p[0]) - float(size[0])/2 + (ix+1)*float(size[0])/NX
            # Exact centroids of the two triangles used for each cell.
            samples = (((2*x0+x1)/3, (z0+2*z1)/3), ((x0+2*x1)/3, (2*z0+z1)/3))
            for x,z in samples:
                total = 0.0
                for light in active:
                    lx, ly, lz = map(float, light["position"])
                    dx, dy, dz = lx-x, ly-y, lz-z
                    d = math.sqrt(dx*dx+dy*dy+dz*dz)
                    radius = float(light["radius"])
                    if 1e-4 < d < radius and dy > 0:
                        total += float(light["intensity"])*(1-d/radius)**2*(dy/d)*0.27
                values.append(total)
    values.sort()
    return {"triangleCentroidSamples": len(values), "minimumUnoccluded": round(values[0],6),
            "meanUnoccluded": round(sum(values)/len(values),6),
            "p95Unoccluded": round(values[int(len(values)*.95)],6),
            "zeroCoverageFraction": round(sum(v <= 1e-4 for v in values)/len(values),6)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def apply_patch(scene_path):
    scene_path = Path(scene_path)
    root = scene_path.parent
    scene = load(scene_path)
    require(scene.get("revision") == "V17.640", "Expected V17.640 as the underpass-lighting base")
    geom_path = root / "geometry/v7-corrections.json"
    geom = load(geom_path)
    require(not any(m.get("id") == MESH_ID for m in geom.get("meshes", [])), "V17.641 mesh already exists")
    mesh = grid_slab_mesh()
    require(len(mesh["faces"]) == NX*NZ*2 + 10 == 2610, "Unexpected 1m slab triangle count")
    require(len(mesh["vertices"]) == (NX+1)*(NZ+1) + 30 and len(mesh["uv"]) == len(mesh["vertices"]),
            "Underpass mesh should share top-grid vertices for LT2 continuity")
    for face_index, f in enumerate(mesh["faces"]):
        a,b,c = (mesh["vertices"][i] for i in f)
        u=[b[k]-a[k] for k in range(3)]
        v=[c[k]-a[k] for k in range(3)]
        n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        require(sum(x*x for x in n) > 1e-12, "Degenerate underpass mesh triangle")
        if face_index < NX*NZ*2:
            require(n[1] > 0.0, "Underpass grid winding must face upward")
    geom["meshes"].append(mesh)
    inst_path = root / "instances/v442-corrections.json"
    instances = load(inst_path)["instances"]
    targets = [i for i in instances if i.get("id") == TARGET_INSTANCE]
    require(len(targets) == 1, "Expected one underpass floor slab")
    slab = targets[0]
    require(slab.get("geometry") == "unit_box" and slab.get("position") == [37.75,0.27,-30]
            and slab.get("size") == [25.5,0.55,50], "Unexpected underpass floor dimensions")
    slab["geometry"] = MESH_ID
    light_path = root / "lighting/v8-nine-anomalies.json"
    light_doc = load(light_path)
    lights = light_doc["lights"]
    targets_lights = [l for l in lights if l.get("id") in TARGET_LIGHTS]
    require(len(targets_lights) == 4, "Expected four east-side underpass fixtures")
    require(all(abs(float(l["radius"])-11.2)<1e-6 and abs(float(l["intensity"])-1.55)<1e-6
                and l.get("owner","").startswith("v639_ceiling_") for l in targets_lights),
            "Unexpected baseline underpass-light parameters")
    require(all(abs(float(l["position"][0])-39.2)<1e-6 and abs(float(l["position"][1])-8.68)<1e-6
                for l in targets_lights), "Unexpected east-row fixture positions")
    camera = (27.8, 0.545, -8.68)
    nearest = min(math.dist(camera, tuple(map(float,l["position"]))) for l in targets_lights)
    require(nearest > 11.2 and nearest < NEW_RADIUS, "Night screenshot point should demonstrate the radius correction")
    before_sim = simulated_floor_coverage(lights, slab)
    for l in targets_lights:
        l["radius"] = NEW_RADIUS
        l["intensity"] = NEW_INTENSITY
    sim = simulated_floor_coverage(lights, slab)
    require(sim["zeroCoverageFraction"] == 0.0 and sim["meanUnoccluded"] > before_sim["meanUnoccluded"]*8.0,
            "Analytical direct-light coverage did not improve")
    report = {"revision":"V17.641","floor":{"instance":TARGET_INSTANCE,"mesh":MESH_ID,
              "topGridSpacingM":1.0,"sourceTopTriangles":2,"newTopTriangles":NX*NZ*2,
              "newTotalMeshTriangles":len(mesh["faces"]),"dimensionsM":slab["size"],
              "screenshotPointXZ":[27.8,-8.68],"nearestSourceDistanceM":round(nearest,3),
              "oldRadiusM":11.2,"beforeLightingSimulation":before_sim,"lightingSimulation":sim},
              "lights":{"ids":sorted(TARGET_LIGHTS),"before":{"radiusM":11.2,"intensity":1.55},
              "after":{"radiusM":NEW_RADIUS,"intensity":NEW_INTENSITY,"direction":"unchanged: downward"}}}
    scene["revision"] = scene["sceneVersion"] = "V17.641"
    dump(geom_path, geom)
    dump(inst_path, {"instances": instances})
    dump(light_path, light_doc)
    dump(scene_path, scene)
    (root/"reports").mkdir(exist_ok=True)
    dump(root/"reports/v641-underpass-lighting.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    import sys
    apply_patch(sys.argv[1])

