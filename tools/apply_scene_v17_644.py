"""V17.644: place entry lights under the real interior cornice and refine floors."""
from __future__ import annotations
import json, math
from pathlib import Path

ENTRY_LIGHTS = [f"civic-light-{i:03d}" for i in range(40, 48)]
ENTRY_X = [-39, -26, -13, 0, 13, 26, 39, 47]
BLUE = [35, 100, 255]
RED = [255, 35, 35]
LIME = [145, 255, 20]
CORNICE = {"position": [0, 4.35, -4.6], "size": [96, 0.4, 0.74]}
ENTRY_Z = -4.6


def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def dump(p, obj):
    p.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def add_tri(vertices, uvs, faces, points, tex):
    base = len(vertices)
    vertices.extend([list(p) for p in points])
    uvs.extend([list(t) for t in tex])
    faces.append([base, base + 1, base + 2])


def box_grid(mesh_id, nx, nz, note):
    vertices, uvs, faces = [], [], []
    for iz in range(nz + 1):
        z = -0.5 + iz / nz
        for ix in range(nx + 1):
            x = -0.5 + ix / nx
            vertices.append([x, 0.5, z])
            uvs.append([ix / nx, iz / nz])
    def idx(ix, iz): return iz * (nx + 1) + ix
    for iz in range(nz):
        for ix in range(nx):
            a, b, c, d = idx(ix, iz), idx(ix, iz + 1), idx(ix + 1, iz + 1), idx(ix + 1, iz)
            faces.extend(([a, b, c], [a, c, d]))
    quads = [
        [(-.5,-.5,-.5),(.5,-.5,-.5),(.5,-.5,.5),(-.5,-.5,.5)],
        [(.5,-.5,-.5),(.5,.5,-.5),(.5,.5,.5),(.5,-.5,.5)],
        [(-.5,-.5,.5),(-.5,.5,.5),(-.5,.5,-.5),(-.5,-.5,-.5)],
        [(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)],
        [(.5,-.5,-.5),(-.5,-.5,-.5),(-.5,.5,-.5),(.5,.5,-.5)],
    ]
    for q in quads:
        t = [(0,0),(1,0),(1,1),(0,1)]
        add_tri(vertices, uvs, faces, (q[0],q[1],q[2]), (t[0],t[1],t[2]))
        add_tri(vertices, uvs, faces, (q[0],q[2],q[3]), (t[0],t[2],t[3]))
    return {"id": mesh_id, "type": "triangle_mesh", "vertices": vertices, "uv": uvs,
            "faces": faces, "note": note}


def plane_grid(mesh_id, xmin, xmax, y, zmin, zmax, nx, nz, note):
    vertices, uvs, faces = [], [], []
    for iz in range(nz + 1):
        z = zmin + (zmax-zmin) * iz / nz
        for ix in range(nx + 1):
            x = xmin + (xmax-xmin) * ix / nx
            vertices.append([x, y, z])
            uvs.append([x/4.0, z/4.0])
    def idx(ix, iz): return iz * (nx + 1) + ix
    for iz in range(nz):
        for ix in range(nx):
            a,b,c,d=idx(ix,iz),idx(ix,iz+1),idx(ix+1,iz+1),idx(ix+1,iz)
            faces.extend(([a,b,c],[a,c,d]))
    return {"id":mesh_id,"type":"triangle_mesh","vertices":vertices,"uv":uvs,"faces":faces,"note":note}


def subdivide_source_faces(mesh, subdivisions):
    """Subdivide selected planar triangles while interpolating their original UVs."""
    vertices, uvs, faces = mesh["vertices"], mesh["uv"], mesh["faces"]
    require(len(vertices) == len(uvs), "Paver mesh must have one UV per vertex")
    cache = {}
    for i, (p, uv) in enumerate(zip(vertices, uvs)):
        cache[tuple(round(float(v), 10) for v in (*p, *uv))] = i
    new_faces, additions = [], []
    for face_index, face in enumerate(faces):
        n = subdivisions.get(face_index)
        if n is None:
            new_faces.append(face)
            continue
        a, b, c = (vertices[i] for i in face)
        ua, ub, uc = (uvs[i] for i in face)
        points = {}
        def point(i, j):
            key2 = (i,j)
            if key2 in points: return points[key2]
            wa, wb, wc = (n-i-j)/n, i/n, j/n
            pos = [wa*a[k]+wb*b[k]+wc*c[k] for k in range(3)]
            tex = [wa*ua[k]+wb*ub[k]+wc*uc[k] for k in range(2)]
            key = tuple(round(float(v), 10) for v in (*pos, *tex))
            index = cache.get(key)
            if index is None:
                index = len(vertices)
                vertices.append(pos); uvs.append(tex); cache[key] = index
            points[key2] = index
            return index
        local=[]
        for i in range(n):
            for j in range(n-i):
                local.append([point(i,j), point(i+1,j), point(i,j+1)])
                if i+j < n-1:
                    local.append([point(i+1,j), point(i+1,j+1), point(i,j+1)])
        require(len(local)==n*n, f"Unexpected subdivision triangle count for source face {face_index}")
        additions.extend(local)
    mesh["faces"] = new_faces + additions
    return sum(n*n for n in subdivisions.values())


def check_mesh(mesh, expected_top, upward=True):
    vs, fs = mesh["vertices"], mesh["faces"]
    require(len(fs) >= expected_top, f"Too few floor triangles in {mesh['id']}")
    for f in fs[:expected_top]:
        a,b,c=(vs[i] for i in f)
        u=[b[k]-a[k] for k in range(3)]; v=[c[k]-a[k] for k in range(3)]
        ny=u[2]*v[0]-u[0]*v[2]
        area2=math.sqrt(sum(x*x for x in [u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]))
        require(area2 > 1e-10, f"Degenerate floor triangle in {mesh['id']}")
        if upward: require(ny > 0, f"Floor winding is not upward in {mesh['id']}")


def apply_patch(scene_path):
    scene_path=Path(scene_path); root=scene_path.parent; scene=load(scene_path)
    require(scene.get("revision")=="V17.643", "Expected V17.643 as correction base")
    inst_path=root/"instances/v442-corrections.json"; inst_doc=load(inst_path); instances=inst_doc["instances"]
    inst_by_id={x["id"]:x for x in instances}
    light_path=root/"lighting/v8-nine-anomalies.json"; light_doc=load(light_path)
    lights={x["id"]:x for x in light_doc["lights"]}
    # Put the eight blue fixtures on the actual underside of the entrance cornice.
    cornices=[o for o in instances if o.get("id")=="v17_000203"]
    require(len(cornices)==1 and cornices[0]["position"]==CORNICE["position"] and cornices[0]["size"]==CORNICE["size"],
            "Entrance cornice geometry changed; re-audit before moving lights")
    cornice_bottom=CORNICE["position"][1]-CORNICE["size"][1]/2
    fixture_doc=load(root/"instances/v639-ceiling-luminaires.json")
    fixture_by_id={x["id"]:x for x in fixture_doc["instances"]}
    for i,x in zip(range(40,48),ENTRY_X):
        lid=f"civic-light-{i:03d}"; stem=f"v642_entry_luminaire_{i:03d}"
        light=lights[lid]; housing=fixture_by_id[stem+"_housing"]; diffuser=fixture_by_id[stem+"_diffuser"]
        require(light["position"]==[x,4,-2.7] and light["color"]==BLUE, f"Unexpected entry source before correction: {lid}")
        require(housing["position"]==[float(x),4.105,-2.7] and diffuser["position"]==[float(x),4.035,-2.7],
                f"Unexpected entry fixture before correction: {lid}")
        light["position"]=[x,4,ENTRY_Z]
        housing["position"][2]=ENTRY_Z
        diffuser["position"][2]=ENTRY_Z
        require(housing["position"][1]+housing["size"][1]/2 <= cornice_bottom+1e-6,
                "Fixture protrudes into the entrance cornice")
        require(abs(housing["position"][2]-CORNICE["position"][2]) < housing["size"][2]/2,
                "Fixture is outside the physical cornice footprint")
    require(lights["civic-light-035"]["color"]==RED, "Elevator approach color changed")
    require(all(lights[f"civic-light-{i:03d}"]["color"]==LIME for i in range(22,26)), "Opposite-side color selection changed")

    geom_path=root/"geometry/v7-corrections.json"; geom=load(geom_path)
    meshes=geom["meshes"]; mesh_ids={m["id"] for m in meshes}
    paver=next(m for m in meshes if m.get("id")=="v7_cut_paver_0000")
    require(len(paver["faces"])==3673 and len(paver["vertices"])==len(paver["uv"]),
            "Unexpected entrance apron ground mesh")
    apron_top_before=len(paver["faces"])
    apron_added=subdivide_source_faces(paver,{1184:32,1783:46})
    require(len(paver["faces"])==apron_top_before-2+apron_added,
            "Entrance apron mesh subdivision count mismatch")
    check_mesh({"id":"v644_entry_apron_ground","vertices":paver["vertices"],"faces":paver["faces"][-apron_added:]},
               apron_added)
    targets=(("v17_000010","v644_west_elevator_floor_1m",26,50),
             ("v17_000012","v644_entry_hall_floor_1m",50,15))
    for instance_id,mesh_id,nx,nz in targets:
        obj=inst_by_id[instance_id]
        require(obj["geometry"]=="unit_box", f"Unexpected source geometry: {instance_id}")
        require(mesh_id not in mesh_ids, f"Mesh already exists: {mesh_id}")
        mesh=box_grid(mesh_id,nx,nz,"V17.644: 1m top grid for LT2 per-triangle light sampling; same unit-box bounds.")
        check_mesh(mesh,nx*nz*2)
        meshes.append(mesh); mesh_ids.add(mesh_id); obj["geometry"]=mesh_id
    entry=obj=inst_by_id["v17_000482"]
    require(entry["geometry"]=="v7_cut_paver_0004" and entry["position"]==[0,0,0] and entry["size"]==[1,1,1],
            "Unexpected entrance parvis floor instance")
    mesh_id="v644_entry_cornice_parvis_1m"
    require(mesh_id not in mesh_ids, f"Mesh already exists: {mesh_id}")
    mesh=plane_grid(mesh_id,-34,34,0.555,-5.5,17,68,22,
                    "V17.644: 1m grid for the two-triangle entrance parvis floor under the cornice.")
    check_mesh(mesh,68*22*2)
    meshes.append(mesh); entry["geometry"]=mesh_id

    scene["revision"]=scene["sceneVersion"]="V17.644"
    dump(geom_path,geom); dump(inst_path,inst_doc); dump(root/"instances/v639-ceiling-luminaires.json",fixture_doc)
    dump(light_path,light_doc); dump(scene_path,scene)
    report={"revision":"V17.644","entryLights":{"ids":ENTRY_LIGHTS,"oldZ":-2.7,"newZ":ENTRY_Z,
             "corniceCenterZ":CORNICE["position"][2],"corniceZBounds":[-4.97,-4.23],"allFixturesInsideCornice":True},
            "floorMeshes":[{"instance":"v17_000005","mesh":"v7_cut_paver_0000 selected apron faces","originalTopTriangles":2,"refinedTopTriangles":apron_added},
                           {"instance":"v17_000010","mesh":"v644_west_elevator_floor_1m","topTriangles":26*50*2},
                           {"instance":"v17_000012","mesh":"v644_entry_hall_floor_1m","topTriangles":50*15*2},
                           {"instance":"v17_000482","mesh":"v644_entry_cornice_parvis_1m","topTriangles":68*22*2}],
            "selectedColorsPreserved":{"entry":BLUE,"elevatorApproach":RED,"oppositeSide":LIME},
            "lightRadiiIntensitiesDirectionsChanged":False,"lt2AlgorithmsChanged":False}
    (root/"reports").mkdir(exist_ok=True); dump(root/"reports/v644-entry-elevator-floor-lighting.json",report)
    print(json.dumps(report,indent=2,ensure_ascii=False))


if __name__=="__main__":
    import sys
    apply_patch(sys.argv[1])
