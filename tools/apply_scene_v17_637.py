"""Z Light 001: migrate the real Monument and Pool scene, no other scene."""
import json
import math
from pathlib import Path

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def dump(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def require(ok,msg):
    if not ok: raise ValueError(msg)

def apply_patch(scene):
    scene=Path(scene); root=scene.parent; doc=load(scene)
    require(doc["revision"] in ("V17.629","V17.634"),"Unexpected scene base")
    owners={}; lighting=[]
    for sector in doc["sectors"]:
        for rel in sector.get("instances",[]):
            for o in load(root/rel)["instances"]:
                require(o["id"] not in owners,"Duplicate owner ID")
                owners[o["id"]]=o
        lighting.extend(sector.get("lighting",[]))
    require(len(owners)==5466,"Unexpected object count")
    require(lighting==["lighting/v8-nine-anomalies.json","lighting/plaza-luminaires-v17-606.json"],"Unexpected lighting resources")
    removed=[]; attached=[]; ids=set(); pending={}
    def attach(light,owner):
        o=owners[owner]; p=light["position"]; q=o["position"]
        dx,dy,dz=(p[i]-q[i] for i in range(3))
        angle=math.radians(o.get("rotationY",0)); c=math.cos(angle); s=math.sin(angle)
        light["owner"]=owner
        light["localOffset"]=[dx*c-dz*s,dy,dx*s+dz*c]
        a,b,d=light["localOffset"]
        result=[q[0]+a*c+d*s,q[1]+b,q[2]-a*s+d*c]
        require(math.dist(p,result)<1e-8,"Owner transform mismatch")
        attached.append(light["id"])
    for rel,count in zip(lighting,(80,29)):
        data=load(root/rel); require(len(data["lights"])==count,"Unexpected light count")
        result=[]
        for i,light in enumerate(data["lights"]):
            if "id" not in light: light["id"]="civic-light-%03d"%i
            ident=light["id"]
            require(ident not in ids,"Duplicate light ID"); ids.add(ident)
            p=light["position"]; require(len(p)==3 and all(math.isfinite(x) for x in p),"Invalid position")
            require(0<light["radius"]<=10000 and 0<=light["intensity"]<=10000,"Invalid light magnitude")
            require(len(light["color"])==3 and all(0<=v<=255 for v in light["color"]),"Invalid color")
            light.setdefault("group","interior")
            # Move the old DX11 facade coordinate rule into explicit scene data.
            if rel==lighting[0] and p[1]==18.85 and p[2]==-2.92:
                j=round((p[0]+43)/8)
                require(0<=j<12 and p[0]==-43+8*j,"Unexpected cornice source")
                owner="v7_upper_facade_lamp_%02d"%j
                if owner not in owners:
                    removed.append({"id":ident,"missingOwner":owner,"position":p})
                    continue
                light["group"]="exterior"
                attach(light,owner)
            elif ident.startswith("v633_lamp_"):
                attach(light,ident.split("_source_")[0]+"_diffuser")
            elif ident.startswith("v610_globe_pool_"):
                attach(light,"plaza_luminaire_"+ident.rsplit("_",1)[1]+"_globe")
            require(light["group"] in ("interior","exterior"),"Invalid light group")
            result.append(light)
        data["lights"]=result; pending[rel]=data
    require(len(removed)==6 and len(attached)==32,"Unexpected migration result")
    require(sum(len(d["lights"]) for d in pending.values())==103,"Unexpected final source count")
    for rel,data in pending.items(): dump(root/rel,data)
    dump(root/"reports/zlight001.json",{"scene":"Place du monument et piscine","objects":5466,"beforeAuthored":109,"afterAuthored":103,"attached":attached,"removedOrphanCornice":removed,"legacyEngineSourcesRemoved":22,"legacySourcesCopied":0,"independentSources":71})
    print("Z Light 001: 109 -> 103 authored lights, 32 attached; 22 obsolete motor sources not copied")
