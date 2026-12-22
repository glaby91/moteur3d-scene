"""Z-ORB V17.653: mirrored plaza twin, outer mirrors, 360-degree inner mural."""
from __future__ import annotations
import argparse, copy, hashlib, json, math, zipfile, shutil, subprocess, sys
from collections import Counter
from pathlib import Path
from apply_scene_v17_649 import append_cylinder

REV="V17.653"
TAG="scene-reflect-V17.653"
BASE="V17.649"
PREFIX="v653_zorb_"
R=6.0
def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def dump(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
def require(ok,msg):
    if not ok: raise ValueError(msg)
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def mul(a,s): return tuple(x*s for x in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a): return math.sqrt(dot(a,a))
def unit(a): return mul(a,1/norm(a))
def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def sphere():
    t=(1+math.sqrt(5))/2
    v=[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]
    v=[unit(p) for p in v]
    f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(2):
        cache={}
        def mid(a,b):
            k=tuple(sorted((a,b)))
            if k not in cache:
                cache[k]=len(v);v.append(unit(add(v[a],v[b])))
            return cache[k]
        out=[]
        for a,b,c in f:
            ab,bc,ca=mid(a,b),mid(b,c),mid(c,a)
            out.extend([(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)])
        f=out
    edges=Counter(tuple(sorted((f0[i],f0[(i+1)%3]))) for f0 in f for i in range(3))
    require(len(f)==320 and len(v)==162 and set(edges.values())=={2},"icosphere topology")
    return [add(mul(p,R),(0,4.8,0)) for p in v],f
def clip(poly,k,b,sign):
    out=[]
    for a,c in zip(poly,poly[1:]+poly[:1]):
        d,e=sign*(a[k]-b),sign*(c[k]-b)
        if d>=-1e-10: out.append(a)
        if (d>=-1e-10)!=(e>=-1e-10):
            t=d/(d-e);p=add(a,mul(sub(c,a),t));out.append(p)
    clean=[]
    for p in out:
        if not clean or norm(sub(p,clean[-1]))>1e-7: clean.append(p)
    if len(clean)>1 and norm(sub(clean[0],clean[-1]))<1e-7: clean.pop()
    return clean
def make_mesh(id,vs,fs,uv=None):
    require(vs and fs,"empty mesh "+id)
    for p in vs: require(all(math.isfinite(x) for x in p),"non-finite vertex")
    for a,b,c in fs:
        require(norm(cross(sub(vs[b],vs[a]),sub(vs[c],vs[a])))>1e-9,"degenerate "+id)
    return {"id":id,"type":"triangle_mesh","vertices":vs,"uv":uv if uv is not None else [[p[0]/12+.5,p[1]/12] for p in vs],"faces":fs}
def bounds(mesh,obj):
    sz=obj.get("size",[1,1,1]);pos=obj.get("position",[0,0,0])
    if not all(isinstance(x,(int,float)) and math.isfinite(x) for x in sz+pos): raise ValueError("invalid instance")
    if mesh and mesh.get("vertices"):
        v=mesh["vertices"]
        lo=[min(p[i] for p in v) for i in range(3)];hi=[max(p[i] for p in v) for i in range(3)]
    elif mesh and mesh.get("type") in ("box","uv_sphere") or obj["geometry"] in ("unit_box","unit_sphere"):
        lo=[-.5]*3;hi=[.5]*3
    else: raise ValueError("unsupported geometry "+str(obj["geometry"]))
    # RotationY is authored in degrees (native bridge converts to radians).
    a=math.radians(obj.get("rotationY",0));co,si=math.cos(a),math.sin(a)
    corners=[]
    for x in (lo[0],hi[0]):
        for y in (lo[1],hi[1]):
            for z in (lo[2],hi[2]):
                x0,y0,z0=x*sz[0],y*sz[1],z*sz[2]
                corners.append((pos[0]+x0*co+z0*si,pos[1]+y0,pos[2]-x0*si+z0*co))
    return ([min(p[i] for p in corners) for i in range(3)],[max(p[i] for p in corners) for i in range(3)])
def choose_site(root,scene,prefer=(44,25)):
    # Conservative AABB clearance on existing objects. Only flat low plaza/terrain
    # boxes may support the base. No geometry deletion or scene-specific engine code.
    meshes={};objs=[];seen=set()
    for s in scene["sectors"]:
        for rel in s.get("geometry",[]):
            for m in load(root/rel)["meshes"]: meshes[m["id"]]=m
        for rel in s.get("instances",[]):
            if rel in seen: continue
            seen.add(rel);objs+=load(root/rel)["instances"]
    boxes=[]
    # cache mesh bounds to avoid repeatedly scanning shared vertices
    compact={}
    for k,m in meshes.items():
        vs=m.get("vertices")
        if vs:
            compact[k]={"type":m.get("type"),"vertices":[[min(p[i] for p in vs) for i in range(3)],[max(p[i] for p in vs) for i in range(3)]]}
        else: compact[k]=m
    for o in objs:
        lo,hi=bounds(compact.get(o["geometry"]),o)
        parent=o.get("parent","")
        flat=(o["geometry"]=="unit_box" or compact.get(o["geometry"],{}).get("type")=="box") and hi[1]-lo[1]<=.75 and hi[1]<=1.1 and parent.startswith(("Terrain/","Place/"))
        boxes.append((lo,hi,flat,o["id"]))
    # Search plaza band away from palace, with front approach (+Z).
    candidates=[]
    for x in range(-58,59,2):
        for z in range(14,79,2):
            samples=[(x+dx,z+dz) for dx in (-4,0,4) for dz in (-4,0,4)]
            heights=[]
            for px,pz in samples:
                tops=[hi[1] for lo,hi,flat,_ in boxes if flat and lo[0]<=px<=hi[0] and lo[2]<=pz<=hi[2]]
                if not tops: break
                heights.append(max(tops))
            if len(heights)!=9 or max(heights)-min(heights)>.12: continue
            y=max(heights)
            overlap=[id for lo,hi,flat,id in boxes if hi[1]>y+.035 and lo[1]<y+11.5 and hi[0]>x-6.8 and lo[0]<x+6.8 and hi[2]>z-6.8 and lo[2]<z+8.0]
            if overlap: continue
            candidates.append((abs(x-prefer[0])+.65*abs(z-prefer[1]),x,y,z))
    require(candidates,"No conservatively clear 12 m site on plaza; do not overwrite existing objects")
    _,x,y,z=min(candidates)
    return (x,y,z),{"existingInstancesScanned":len(objs),"clearSites":len(candidates),"method":"AABB conservative clearance + nine support samples; not a native collision test","center":[x,y,z]}
def apply(stage,source,engine):
    root=stage/"benchmark-civic";p=root/"scene.json";doc=load(p)
    require(doc["revision"]==BASE,"wrong scene base")
    center,placement=choose_site(root,doc)
    second,placement2=choose_site(root,doc,(-center[0],center[2]))
    require(abs(second[0]+center[0])<=2 and abs(second[2]-center[2])<=2,"opposite geode site is not symmetric to the first")
    sec=next(s for s in doc["sectors"] if s["id"]=="benchmark-leger")
    g=[];inst=[];materials=[];sets=[];lights=[];cams=[]
    def mat(name,color,rough,metal=0,trans=0,em=None):
        id=PREFIX+name; m={"id":id,"baseColor":color,"roughness":rough,"metallic":metal,"transmission":trans,"ior":1.5,"textureSet":"tex_"+id}
        if name=="mirror": m["opticalMirror"]=True
        if em: m["emission"]={"color":[1,.83,.62],"intensity":em}
        materials.append(m)
        setting={"id":"tex_"+id,"material":id,"pattern":"solid","resolution":128,"channels":["albedo"],"baseColor":color,"roughness":rough}
        if name=="mural":
            source=Path(__file__).resolve().parents[1]/"assets"/"geode_mural.jpg"
            target=root/"textures"/"geode_mural.jpg"
            require(source.is_file(),"missing approved 360 mural texture")
            target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
            setting.update(pattern="concrete",resolution=2048,imageFile="textures/geode_mural.jpg")
        sets.append(setting)
        return id
    mirror=mat("mirror",[.76,.84,.9],.035,.98,.02)
    mural=mat("mural",[.46,.43,.38],.92,0)
    steel=mat("steel",[.32,.37,.42],.24,.88)
    concrete=mat("concrete",[.49,.47,.44],.65)
    floor=mat("floor",[.43,.46,.48],.32,.15)
    lamp=mat("lamp",[1,.83,.62],.35,em=6.5)
    def instance(id,mesh,material,pos=center,size=(1,1,1),opt=False):
        inst.append({"id":PREFIX+id,"parent":"Place/Z-ORB/"+id,"geometry":mesh,"material":material,"position":list(pos),"size":list(size),"rotationY":0,"planarReflection":"enabled" if opt else "disabled"})
    def mesh_instance(name,vs,fs,material,opt=False,uv=None):
        mid=PREFIX+name;g.append(make_mesh(mid,vs,fs,uv));instance(name,mid,material,opt=opt)
    v,faces=sphere();edge_set={};panels=0;area=0
    for fid,face in enumerate(faces):
        a,b,c=[v[i] for i in face]
        n=unit(cross(sub(b,a),sub(c,a)))
        if dot(n,sub(a,(0,4.8,0)))<0: b,c=c,b;n=mul(n,-1)
        poly=clip([a,b,c],1,.6,1)
        if len(poly)<3: continue
        # The door opens toward +Z. Clip to two jambs and lintel, no hidden door face.
        parts=[poly]
        if max(q[2] for q in poly)>3 and min(q[2] for q in poly)>0:
            left=clip(poly,0,-1.25,-1);right=clip(poly,0,1.25,1)
            mid=clip(clip(poly,0,-1.25,1),0,1.25,-1)
            top=clip(mid,1,3.0,1)
            parts=[left,right,top]
        for j,q in enumerate(parts):
            if len(q)<3: continue
            tris=[(0,k,k+1) for k in range(1,len(q)-1) if norm(cross(sub(q[k],q[0]),sub(q[k+1],q[0])))>1e-8]
            if not tris: continue
            # one independent planar receiver per face and side; offset inner face
            # avoids coplanar Z-fighting. Tiny separation is intentional.
            name=f"facet_{fid:03d}_{j}"
            mesh_instance(name+"_out",q,tris,mirror,True)
            inner=[sub(t,mul(n,.035)) for t in q]
            uv=[]
            for px,py,pz in inner:
                u=.5+math.atan2(px,pz)/(2*math.pi)
                v0=.5-math.asin(max(-1,min(1,(py-4.8)/R)))/math.pi
                uv.append([u,v0])
            if max(t[0] for t in uv)-min(t[0] for t in uv)>.5:
                uv=[[u+1 if u<.5 else u,v0] for u,v0 in uv]
            mesh_instance(name+"_in",inner,[(a,c,b) for a,b,c in tris],mural,False,uv)
            panels+=1
            area+=sum(norm(cross(sub(q[b],q[a]),sub(q[c],q[a])))/2 for a,b,c in tris)
            for a,b in zip(q,q[1:]+q[:1]):
                k=tuple(sorted((tuple(round(x,6) for x in a),tuple(round(x,6) for x in b))))
                edge_set[k]=(a,b)
    require(200<=panels<=450,"unexpected number of clipped mirror panels")
    # Slim struts along the panel edges; clipped seams/door boundaries included.
    vs=[];uv=[];fs=[]
    for a,b in edge_set.values():
        if norm(sub(a,b))>.1001: append_cylinder(vs,uv,fs,a,b,.035,8)
    mesh_instance("frame",vs,fs,steel)
    # Circular plinth and flat floor. Cylinder helper produces closed ends.
    for name,y0,y1,r,material in [("plinth",.0,.48,4.65,concrete),("floor",.48,.6,4.58,floor)]:
        vs=[];uv=[];fs=[];append_cylinder(vs,uv,fs,(0,y0,0),(0,y1,0),r,64)
        mesh_instance(name,vs,fs,material)
    # Three shallow external steps (all touch ground), no interior stair.
    for i,(y,z,d) in enumerate([(.2,6.15,.42),(.4,5.73,.42),(.6,5.015,1.01)]):
        instance("step_"+str(i+1),"unit_box",concrete,add(center,(0,y/2,z)),(2.65,y,d))
    # Fill remaining short entrance approach with top landing at floor height.
    instance("entry_landing","unit_box",floor,add(center,(0,.3,4.12)),(2.55,.6,.82))
    # 12 visible emissive fixtures plus real point lights, each placed inside shell.
    for i in range(12):
        angle=2*math.pi*(i%6)/6+(math.pi/6 if i>=6 else 0)
        yy=2.0 if i<6 else 7.3
        rr=math.sqrt(R*R-(yy-4.8)**2)-.48
        pos=add(center,(rr*math.cos(angle),yy,rr*math.sin(angle)))
        # A low ring fixture must not obstruct the door.
        if i<6 and abs(pos[0]-center[0])<1.6 and pos[2]>center[2]: pos=add(center,(1.8,yy,rr*.85))
        id="light_"+str(i+1).zfill(2)
        instance(id,"unit_box",lamp,pos,(.18,.18,.18))
        inward=unit(sub(add(center,(0,4.8,0)),pos));lp=add(pos,mul(inward,.18))
        lights.append({"id":PREFIX+id,"owner":PREFIX+id,"localOffset":list(mul(inward,.18)),"position":list(lp),"radius":9,"intensity":1.35,"color":[255,226,194]})
    for name,eye,target,fov in [
        ("approche",(0,1.7,12),(0,4.5,0),66),("facade",(10,3.3,12),(0,4.8,0),66),
        ("ouest",(-10,3.0,1),(0,4.8,0),68),("arriere",(0,2.4,-12),(0,4.8,0),66),
        ("seuil",(0,2.3,4.7),(0,4.4,0),80),("interieur",(0,2.3,0),(0,4.8,-5),85),
        ("interieur_retour",(0,2.3,-1),(0,2.8,5),85),("plafond",(0,2.3,0),(0,10.5,.1),85)]:
        cams.append({"id":PREFIX+name,"name":"Z-ORB · "+name,"position":list(add(center,eye)),"target":list(add(center,target)),"fovDegrees":fov})
    # Duplicate the complete assembly only after every fixture is built:
    # mirror/mural panels, struts, plinth, floor, steps, landing and lamp bodies.
    dx=second[0]-center[0]
    source_mesh_count=len(g)
    source_instance_count=len(inst)
    geometry_map={}
    for mesh in list(g):
        clone=copy.deepcopy(mesh);clone["id"]=mesh["id"]+"_left"
        geometry_map[mesh["id"]]=clone["id"]
        g.append(clone)
    for obj in list(inst):
        clone=copy.deepcopy(obj);clone["id"]=obj["id"]+"_left"
        clone["parent"]=clone["parent"]+"/Geode gauche"
        clone["geometry"]=geometry_map.get(obj["geometry"],obj["geometry"])
        clone["position"][0]+=dx
        inst.append(clone)
    require(len(g)==2*source_mesh_count,"not all geode assembly meshes were duplicated")
    require(len(inst)==2*source_instance_count,"not all geode assembly instances were duplicated")
    require(len({o["id"] for o in inst})==len(inst),"duplicate instance after full twin duplication")
    require(abs((center[0]+second[0]))<=2 and abs(center[2]-second[2])<=2,"twin geodes are not placed symmetrically")
    for light in list(lights):
        clone=copy.deepcopy(light);clone["id"]+="_left";clone["owner"]+="_left"
        clone["position"][0]+=dx;lights.append(clone)
    for camera in list(cams):
        clone=copy.deepcopy(camera);clone["id"]+="_left";clone["name"]+=" — gauche"
        clone["position"][0]+=dx;clone["target"][0]+=dx;cams.append(clone)
    refs={"geometry":{"format":"m3d-geometry-v1","units":"m","meshes":g},"instances":{"format":"m3d-instances-v1","instances":inst},"materials":{"format":"m3d-materials-v1","materials":materials},"pbr":{"format":"m3d-pbr-v1","library":"Z-ORB","textureResolutionTarget":128,"channels":1,"sets":sets},"lighting":{"format":"m3d-lighting-v1","lights":lights},"cameras":{"format":"m3d-cameras-v1","cameras":cams}}
    # Append point lights to an existing referenced document, preserving global sky/time.
    light_rel=sec["lighting"][0];ld=load(root/light_rel)
    require(isinstance(ld.get("lights"),list),"unexpected lighting schema")
    ld["lights"].extend(lights);dump(root/light_rel,ld)
    for key,val in refs.items():
        if key=="lighting": continue
        rel=key+"/v17_650-z-orb.json";require(rel not in sec.setdefault(key,[]),"duplicate ref")
        sec[key].append(rel);dump(root/rel,val)
    require(len({i["id"] for i in inst})==len(inst),"duplicate instance")
    # Test the entrance analytically against actual clipped polygons using
    # conservative projected X/Y bounding boxes at front-side panel positions.
    for mesh in g:
        if "_facet_" not in mesh["id"]: continue
        for a,b,c in mesh["faces"]:
            q=[mesh["vertices"][i] for i in (a,b,c)]
            if min(t[2] for t in q)>2.8:
                require(not (min(t[0] for t in q)>-1.10 and max(t[0] for t in q)<1.10 and min(t[1] for t in q)>.66 and max(t[1] for t in q)<2.90),"panel blocks door")
    policy=doc["zReflectAuthorPolicy"];policy.update(sceneRevision=REV,sceneTag=TAG,baseSceneTag="scene-reflect-"+BASE)
    for m in materials: policy.setdefault("materialRules",{})[m["id"]]={"planarReflection":"enabled" if m["id"]==mirror else "disabled"}
    doc.update(revision=REV,sceneVersion=REV,name="CSE WARP V17.653 — mirrored geodes and 360 mural")
    dump(p,doc)
    pre=root/"precomputed";pre.mkdir(exist_ok=True)
    for name in ("csp001-bvh.bin","zreflect-candidates.json","zreflect-index.json","manifest.json"): (pre/name).unlink(missing_ok=True)
    dump(pre/"zreflect-policy.json",policy)
    dump(pre/"reflection-probes.json",{"schema":1,"sceneRevision":REV,"probes":policy.get("sharedProbes",[])})
    meta={"schema":1,"revision":REV,"scene":"benchmark-civic/scene.json","sourceCommit":source,"repository":"glaby91/moteur3d-scene","engineCommit":engine,"channel":"principal-z-orb","tag":TAG}
    dump(stage/"SCENE_VERSION.json",meta);dump(root/"SCENE_VERSION.json",meta)
    report={"revision":REV,"base":BASE,"placement":placement,"initialFaces":320,"clippedPanels":panels,"independentMirrorReceivers":4*panels,"secondGeodeCenter":list(second),"innerMaterial":"360-degree image mural","mirrorAreaOneSideM2":area,"uniqueFrameSegments":len(edge_set),"completeAssemblyDuplicated":True,"sourceAssemblyMeshes":source_mesh_count,"sourceAssemblyInstances":source_instance_count,"newInstances":len(inst),"newMeshes":len(g),"newTriangles":sum(len(m["faces"]) for m in g)+12*sum(o["geometry"]=="unit_box" for o in inst),"newLights":len(lights),"newCameras":len(cams),"checks":{"finiteNondegenerateMeshes":True,"icosphereTopology":True,"distinctInstanceIds":True,"doorClearanceBasic":True},"limitations":["native collisions untested","no GPU image or FPS claim","mirror limit unchanged","no recursive reflections"]}
    dump(root/"reports/v653-z-orb.json",report);print(json.dumps(report,indent=2))
def package(stage,out,native=False):
    root=stage/"benchmark-civic";pre=root/"precomputed";out.mkdir(parents=True,exist_ok=True)
    converter=Path(__file__).with_name("convert_scene_to_object_v1.py")
    require(converter.is_file(),"missing object-first scene converter")
    subprocess.run([sys.executable,str(converter),str(stage)],check=True)
    meta=load(stage/"SCENE_VERSION.json")
    if native:
        names=("csp001-bvh.bin","zreflect-candidates.json","zreflect-index.json","zreflect-policy.json","reflection-probes.json")
        for n in names: require((pre/n).is_file() and (pre/n).stat().st_size>0,"missing native "+n)
        cat=load(pre/"zreflect-candidates.json");idx=load(pre/"zreflect-index.json")["payload"]
        require(cat["revision"]==REV,"wrong native catalogue revision")
        rec=[o for o in cat["objects"] if o.get("material")==PREFIX+"mirror"]
        expected=load(root/"reports/v653-z-orb.json")["independentMirrorReceivers"]
        represented={t for p in idx["planes"] for t in p["triangles"]}
        tri={t for o in rec for t in range(o["firstTriangle"],o["firstTriangle"]+o["triangleCount"])}
        report={"expectedReceivers":expected,"cataloguedReceivers":len(rec),"receiverTriangles":len(tri),"representedTriangles":len(tri&represented),"catalogueCounts":cat["counts"],"cameraSimulation":cat.get("cameraSimulation",[]),"indexParity":all(v.get("indexParity",False) for v in cat.get("cameraSimulation",[])),"rejectedZOrb":[o for o in cat.get("rejected",[]) if PREFIX in o.get("objectId","")],"gpuValidation":"not performed"}
        dump(root/"reports/v653-z-orb-native.json",report);dump(out/"native-report.json",report)
        files={n:{"sizeBytes":(pre/n).stat().st_size,"sha256":sha(pre/n)} for n in names}
        dump(pre/"manifest.json",{"schema":1,"sceneRevision":REV,"engineCommit":meta["engineCommit"],"files":files,"sharedProbeRendering":"not-implemented","runtimeOpticalIndex":"native-generated; see diagnostic report"})
    name="V17-scene.zip" if native else "V17-scene-source.zip"
    with zipfile.ZipFile(out/name,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for f in sorted(stage.rglob("*")):
            if f.is_file(): z.write(f,f.relative_to(stage).as_posix())
    with zipfile.ZipFile(out/name) as z: require(z.testzip() is None,"archive CRC")
    shutil.copyfile(stage/"SCENE_VERSION.json",out/"SCENE_VERSION.json")
    shutil.copyfile(root/"reports/v653-z-orb.json",out/"geometry-report.json")
    print(name,sha(out/name))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("command",choices=["apply","source","native"]);p.add_argument("--stage",type=Path,required=True);p.add_argument("--out",type=Path,default=Path("dist"));p.add_argument("--source",default="");p.add_argument("--engine",default="")
    a=p.parse_args()
    if a.command=="apply": apply(a.stage,a.source,a.engine)
    else: package(a.stage,a.out,a.command=="native")
