"""Z Scene Generator 002: conservative architectural LT profile of V17.653."""
import argparse, copy, hashlib, json, math, pathlib, re, shutil, zipfile
from collections import Counter
P=pathlib.Path
SOURCE="V17.653"
PROFILE="V17.653-LT002"
BUDGET=60000
MIN_FACE_AREA=12.0
TARGET_FACE_AREA=4.0
STRUCT=re.compile(r"mur|wall|sol|floor|dalle|slab|plafond|ceiling|toit|roof|parvis|terrain|paver|plaza|facade|façade|soubassement|deck|cloison|terrasse",re.I)
EXCLUDE=re.compile(r"voiture|porsche|camion|truck|carrosserie|arbre|tree|foliage|vegetation|végétation|fresque|fresco|personnage|mockingjay|geai|z.orb|miroir|mirror|glass|verre|vitr|water|eau|luminaire|lampe|lamp|emiss|mosa[iï]que",re.I)
def read(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def req(x,m):
    if not x:raise ValueError(m)
def refs(root,doc,k):
    return [root/p for p in dict.fromkeys(p for s in doc["sectors"] for p in s.get(k,[]))]
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def box_grid(mid,size,step):
    # Identical local corners, winding and per-face UV scale to native bridge.
    x=y=z=.5
    quads=[((-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)),
           ((x,-y,-z),(-x,-y,-z),(-x,y,-z),(x,y,-z)),
           ((x,-y,z),(x,-y,-z),(x,y,-z),(x,y,z)),
           ((-x,-y,-z),(-x,-y,z),(-x,y,z),(-x,y,-z)),
           ((-x,y,z),(x,y,z),(x,y,-z),(-x,y,-z)),
           ((-x,-y,-z),(x,-y,-z),(x,-y,z),(-x,-y,z))]
    n=[max(1,math.ceil(a/step)) for a in size]
    v=[];uv=[];f=[]
    for k,(a,b,c,d) in enumerate(quads):
        uax,vax=((0,1) if k<2 else (2,1) if k<4 else (0,2))
        nu,nv=n[uax],n[vax];base=len(v)
        for j in range(nv+1):
            t=j/nv
            for i in range(nu+1):
                s=i/nu
                v.append([a[q]+s*(b[q]-a[q])+t*(d[q]-a[q]) for q in range(3)])
                uv.append([s*size[uax]*.5,t*size[vax]*.5])
        for j in range(nv):
            for i in range(nu):
                A=base+j*(nu+1)+i;B=A+1;D=A+nu+1;C=D+1
                f.extend([[A,B,C],[A,C,D]])
    return dict(id=mid,type="triangle_mesh",vertices=v,uv=uv,faces=f),n
def world_area(v,f,size):
    a,b,c=(v[i] for i in f)
    return .5*norm(cross([d*s for d,s in zip(sub(b,a),size)],[d*s for d,s in zip(sub(c,a),size)]))
def plane_grid(mid,m,size,step):
    # Local conforming edge refinement. Only very large source triangles seed
    # refinement; adjacent faces split solely to eliminate hanging edges.
    if m.get("normals") or set(m)-{"id","type","vertices","uv","faces","note"}:return None
    v=copy.deepcopy(m["vertices"]);uv=copy.deepcopy(m.get("uv"))
    if not uv or len(uv)!=len(v):return None
    faces=copy.deepcopy(m["faces"])
    if not faces:return None
    target=max(TARGET_FACE_AREA,step*step/2)
    active=[world_area(v,f,size)>=MIN_FACE_AREA for f in faces]
    if not any(active):return None
    for _ in range(5):
        def geomkey(a,b):return tuple(sorted((tuple(v[a]),tuple(v[b]))))
        marked=set()
        for f,on in zip(faces,active):
            if on and world_area(v,f,size)>target:
                a,b=max(zip(f,f[1:]+f[:1]),key=lambda e:norm([d*s for d,s in zip(sub(v[e[0]],v[e[1]]),size)]))
                marked.add(geomkey(a,b))
        if not marked:break
        cache={};out=[];flags=[]
        def midpoint(a,b):
            k=tuple(sorted((a,b)))
            if k not in cache:
                cache[k]=len(v);v.append([(x+y)*.5 for x,y in zip(v[a],v[b])]);uv.append([(x+y)*.5 for x,y in zip(uv[a],uv[b])])
            return cache[k]
        for f,on in zip(faces,active):
            a,b,c=f;edges=[(a,b),(b,c),(c,a)]
            split=[midpoint(x,y) if geomkey(x,y) in marked else None for x,y in edges]
            n=sum(i is not None for i in split)
            if n==0:parts=[f]
            elif n==1:
                k=next(i for i,x in enumerate(split) if x is not None)
                a,b,c=f[k],f[(k+1)%3],f[(k+2)%3];m0=split[k]
                parts=[[a,m0,c],[m0,b,c]]
            elif n==3:
                x,y,z=split;parts=[[a,x,z],[x,b,y],[z,y,c],[x,y,z]]
            else:
                k=next(i for i,x in enumerate(split) if x is None)
                a,b,c=f[(k+1)%3],f[(k+2)%3],f[k]
                x,y=split[(k+1)%3],split[(k+2)%3]
                parts=[[x,b,y],[a,x,y],[a,y,c]]
            out.extend(parts);flags.extend([on]*len(parts))
        faces,active=out,flags
        if len(faces)>80000 or len(v)>200000:return None
    return dict(id=mid,type="triangle_mesh",vertices=v,uv=uv,faces=faces),[]
def check(m,orig,size):
    v=m["vertices"];f=m["faces"]
    req(len(v)<=200000 and len(f)<=80000 and len(v)==len(m["uv"]),"native limits")
    def metrics(v,f):
        total=0.;signed=[0.,0.,0.]
        for a,b,c in f:
            p=[d*s for d,s in zip(sub(v[b],v[a]),size)]
            q=[d*s for d,s in zip(sub(v[c],v[a]),size)]
            n=cross(p,q);area=norm(n)
            req(area>1e-8,"degenerate triangle")
            total+=area*.5
            for k in range(3):signed[k]+=n[k]
        return total,signed
    a,n=metrics(v,f);b,o=metrics(orig["vertices"],orig["faces"])
    req(abs(a-b)<=max(1e-7,b*1e-9) and norm(sub(n,o))<=max(1e-7,b*1e-9),"area/winding changed")
    for k in range(3):
        req(abs(min(p[k] for p in v)-min(p[k] for p in orig["vertices"]))<1e-8 and abs(max(p[k] for p in v)-max(p[k] for p in orig["vertices"]))<1e-8,"bounds changed")
def main():
    p=argparse.ArgumentParser();p.add_argument("--source",type=P,required=True);p.add_argument("--out",type=P,required=True);a=p.parse_args()
    src=a.source;out=a.out;out.mkdir(parents=True,exist_ok=True)
    doc=read(src/"scene.json");req(doc["revision"]==SOURCE,"wrong source")
    mesh={m["id"]:m for f in refs(src,doc,"geometry") for m in read(f)["meshes"]}
    mats={m["id"]:m for f in refs(src,doc,"materials") for m in read(f)["materials"]}
    basehash=sha(src/"scene.json")
    root=out/"work";lt=root/"lt";shutil.copytree(src,lt)
    instfiles={f.relative_to(src):read(f) for f in refs(src,doc,"instances")}
    candidates=[];skips=Counter();before=0;large_inventory=[]
    def count(m):return len(m["faces"]) if m["type"]=="triangle_mesh" else {"box":12,"uv_sphere":168,"foliage_canopy":288}[m["type"]]
    for f,d in instfiles.items():
        for o in d["instances"]:
            m=mesh[o["geometry"]];before+=count(m)
            label=o.get("parent","")+" "+o["id"]+" "+o["material"]+" "+m["id"]
            mat=mats[o["material"]]
            size=o.get("size",[1,1,1])
            if m["type"]=="box":
                dims=sorted(size);areas=[dims[0]*dims[1]/2,dims[0]*dims[2]/2,dims[1]*dims[2]/2]
                big=sum(4 for a in areas if a>=MIN_FACE_AREA);largest=max(areas)
            elif m["type"]=="triangle_mesh":
                areas=[world_area(m["vertices"],face,size) for face in m["faces"]]
                big=sum(a>=MIN_FACE_AREA for a in areas);largest=max(areas,default=0)
            else:big=0;largest=0
            if big:large_inventory.append(dict(id=o["id"],parent=o.get("parent"),geometry=m["id"],largeFaces=big,maxFaceAreaM2=largest))
            if not STRUCT.search(label):skips["non-architectural"]+=1;continue
            if EXCLUDE.search(label) or o.get("planarReflection")=="enabled" or mat.get("opticalMirror") or mat.get("transmission",0)>.05 or mat.get("emission"):skips["protected optics/art/detail"]+=1;continue
            if "lumaTraceTriangleSamples" in o:skips["authored triangle samples"]+=1;continue
            size=o.get("size",[1,1,1]);dims=sorted(size)
            if m["type"]=="box":
                if dims[1]<2 or dims[2]*dims[1]*.5<MIN_FACE_AREA or dims[0]>.25*dims[1]:skips["small or not slab"]+=1;continue
                area=dims[1]*dims[2]
            elif m["type"]=="triangle_mesh":
                if m.get("normals") or not m.get("uv"):skips["protected mesh attributes"]+=1;continue
                area=largest
                if area<MIN_FACE_AREA:skips["no large triangle"]+=1;continue
            else:skips["existing mesh or nonplanar primitive"]+=1;continue
            interior=bool(re.search("interieur|intérieur|architecture|palais|piscine|hall",label,re.I))
            candidates.append((not interior,-area,o["id"],f,o,m,size))
    added=0;changes=[];new=[];changed=set()
    for outdoor,negarea,id,f,o,m,size in sorted(candidates,key=lambda x:x[:3]):
        mid="lt002_"+id
        step=4.0 if outdoor else 2.5
        for multiplier in (1,2,4,8):
            actual=step*multiplier
            if m["type"]=="box":
                dims=[max(1,math.ceil(s/actual)) for s in size]
                if 4*(dims[0]*dims[1]+dims[0]*dims[2]+dims[1]*dims[2])>80000:continue
                result=box_grid(mid,size,actual);orig=box_grid("original",size,max(size))[0]
            else:
                result=plane_grid(mid,m,size,actual);orig=m
                if result is None:continue
            refined,grid=result;delta=len(refined["faces"])-count(m)
            if delta<=0 or len(refined["faces"])>80000 or added+delta>BUDGET:continue
            try:check(refined,orig,size)
            except ValueError as exc:
                skips["geometry invariant: "+str(exc)]+=1
                break
            req(mid not in mesh,"mesh ID collision")
            mesh[mid]=refined;new.append(refined);added+=delta;changed.add(f)
            changes.append(dict(id=id,parent=o.get("parent"),sourceMesh=o["geometry"],mesh=mid,trianglesBefore=count(m),trianglesAfter=len(refined["faces"]),grid=grid,targetStepM=actual,maxTriangleAreaBeforeM2=max(world_area(orig["vertices"],face,size) for face in orig["faces"]),maxTriangleAreaAfterM2=max(world_area(refined["vertices"],face,size) for face in refined["faces"])))
            o["geometry"]=mid
            break
        else:skips["budget or unsupported plane"]+=1
    req(changes and added>0,"no refinement produced")
    for f in changed:write(lt/f,instfiles[f])
    rel="geometry/lt002-architectural.json";write(lt/rel,dict(format="m3d-geometry-v1",units="m",meshes=new))
    lt_doc=copy.deepcopy(doc);lt_doc["sectors"][0]["geometry"].append(rel);write(lt/"scene.json",lt_doc)
    # Index buffers reference old triangle indices. Keep author policies, never stale compiled caches.
    for name in ("csp001-bvh.bin","zreflect-candidates.json","zreflect-index.json","manifest.json"):
        (lt/"precomputed"/name).unlink(missing_ok=True)
    for f in lt.rglob("*.m3dgi"):f.unlink()
    for k in ("materials","pbr","lighting","cameras","environment"):
        for f in refs(src,doc,k):req(sha(f)==sha(lt/f.relative_to(src)),"changed resource "+str(f))
    report=dict(sourceRevision=SOURCE,profile=PROFILE,sourceManifestSHA256=basehash,sourceTrianglesUpperBound=before,addedTriangles=added,derivedTrianglesUpperBound=before+added,instanceCount=sum(len(d["instances"]) for d in instfiles.values()),changedInstances=len(changes),budget=BUDGET,minSourceFaceAreaM2=MIN_FACE_AREA,targetAreaM2=TARGET_FACE_AREA,skips=dict(skips),changes=changes,validation="static area, winding, bounds, materials and shared data; native rendering not yet validated")
    selected={c["id"] for c in changes}
    report["largeFaceAudit"]=sorted([dict(x,refined=x["id"] in selected) for x in large_inventory],key=lambda x:-x["maxFaceAreaM2"])
    report["sourceLargeFacesAudited"]=sum(x["largeFaces"] for x in large_inventory)
    write(out/"LT002-report.json",report)
    entries={}
    for profile in ("master","dx11","vulkan","lt"):
        dest=lt if profile=="lt" else root/profile
        if profile!="lt":shutil.copytree(src,dest)
        meta=dict(schema=1,profile=profile,sourceRevision=SOURCE,sourceManifestSHA256=basehash,geometryRevision=PROFILE if profile=="lt" else SOURCE,optimizer="architectural-grid-002" if profile=="lt" else "identity",stage="beta",inventory=dict(triangleUpperBound=before+added if profile=="lt" else before,objects=report["instanceCount"]))
        write(dest/"Z_SCENE_PROFILE.json",meta);entries[profile]=dict(path=profile+"/scene.json",**meta)
    write(root/"Z_SCENE_SET.json",dict(schema=1,profiles=entries))
    for profile in entries:
        with zipfile.ZipFile(out/("ZScene-"+profile+".zip"),"w",zipfile.ZIP_DEFLATED,compresslevel=5) as z:
            z.write(root/"Z_SCENE_SET.json","Z_SCENE_SET.json")
            for f in sorted((root/profile).rglob("*")):
                if f.is_file():z.write(f,f.relative_to(root).as_posix())
        with zipfile.ZipFile(out/("ZScene-"+profile+".zip")) as z:req(z.testzip() is None,"archive CRC")
    print(json.dumps({k:v for k,v in report.items() if k not in ("changes","largeFaceAudit")},indent=2))
if __name__=="__main__":main()
