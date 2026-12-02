"""V17.640: refine the monument hill, tighten its uplights, and thicken planting."""
from __future__ import annotations
import copy, json, math, random, re
from collections import Counter, defaultdict
from pathlib import Path

VEGETATION_ADD = 360
SMOOTHING = 0.35
MIN_PLANT_GAP = 0.78


def load(path: Path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def dump(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8')


def loop_refine(mesh: dict):
    verts=[tuple(map(float,v)) for v in mesh['vertices']]
    uvs=[tuple(map(float,v)) for v in mesh['uv']]
    require(len(verts)==len(uvs),'Hill UV/vertex count mismatch')
    unique=[];seen=set();removed=0
    for face in mesh['faces']:
        require(len(face)==3,'Hill contains non-triangle face')
        key=tuple(sorted(map(int,face)))
        if key in seen:
            removed+=1
            continue
        seen.add(key);unique.append(tuple(map(int,face)))
    require(len(verts)==2802 and len(mesh['faces'])==10864 and len(unique)==5600 and removed==5264,
            'Unexpected V17.639 hill topology')
    edges=defaultdict(list);neighbors=[set() for _ in verts]
    for a,b,c in unique:
        for x,y,z in ((a,b,c),(b,c,a),(c,a,b)):
            edges[tuple(sorted((x,y)))].append(z)
            neighbors[x].add(y);neighbors[y].add(x)
    require(all(len(opposites)==2 for opposites in edges.values()),'Hill is not a closed manifold after duplicate-face removal')
    # Conservative Loop smoothing: retain most of the authored profile while removing visible facets.
    old=[]
    for i,p in enumerate(verts):
        n=len(neighbors[i]);require(n>=3,'Invalid hill vertex valence')
        beta=3.0/16.0 if n==3 else 3.0/(8.0*n)
        target=tuple((1.0-n*beta)*p[k]+beta*sum(verts[j][k] for j in sorted(neighbors[i])) for k in range(3))
        old.append(tuple(p[k]+SMOOTHING*(target[k]-p[k]) for k in range(3)))
    edge_index={};new_verts=list(old);new_uvs=list(uvs)
    for edge,opposites in edges.items():
        a,b=edge;c,d=opposites
        linear=tuple(.5*(verts[a][k]+verts[b][k]) for k in range(3))
        target=tuple(.375*(verts[a][k]+verts[b][k])+.125*(verts[c][k]+verts[d][k]) for k in range(3))
        p=tuple(linear[k]+SMOOTHING*(target[k]-linear[k]) for k in range(3))
        edge_index[edge]=len(new_verts);new_verts.append(p)
        new_uvs.append(tuple(.5*(uvs[a][k]+uvs[b][k]) for k in range(2)))
    refined=[]
    for a,b,c in unique:
        ab=edge_index[tuple(sorted((a,b)))];bc=edge_index[tuple(sorted((b,c)))];ca=edge_index[tuple(sorted((c,a)))]
        refined.extend(((a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)))
    require(len(refined)==22400 and len(new_verts)==11202,'Unexpected refined hill count')
    edge_counts=Counter(tuple(sorted((f[i],f[(i+1)%3]))) for f in refined for i in range(3))
    require(set(edge_counts.values())=={2},'Refined hill has open/nonmanifold edges')
    for f in refined:
        a,b,c=(new_verts[i] for i in f)
        ux,uy,uz=(b[k]-a[k] for k in range(3));vx,vy,vz=(c[k]-a[k] for k in range(3))
        area2=math.sqrt((uy*vz-uz*vy)**2+(uz*vx-ux*vz)**2+(ux*vy-uy*vx)**2)
        require(area2>1e-8,'Degenerate refined hill triangle')
    result=copy.deepcopy(mesh)
    result['vertices']=[list(v) for v in new_verts]
    result['uv']=[list(v) for v in new_uvs]
    result['faces']=[list(f) for f in refined]
    result['note']='V17.640: duplicate reverse faces removed; conservative Loop refinement from 5,600 unique to 22,400 outward triangles; authored 1.20m mound profile retained.'
    return result,{'sourceVertices':len(verts),'sourceFaces':len(mesh['faces']),'duplicateReverseFacesRemoved':removed,
                   'uniqueSourceTriangles':len(unique),'vertices':len(new_verts),'triangles':len(refined),'smoothingFactor':SMOOTHING}


def normal(a,b,c):
    u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)]
    return [u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]


def place_plants(vertices,faces,instances):
    rng=random.Random(640)
    top=[];total_area=0.0
    for face in faces:
        a,b,c=(vertices[i] for i in face);n=normal(a,b,c)
        if n[1] <= .10: continue
        area=.5*math.sqrt(sum(x*x for x in n))
        if area<=1e-8:continue
        total_area+=area;top.append((total_area,a,b,c))
    require(len(top)>1000 and total_area>100,'Insufficient top surface triangles for planting')
    current=[]
    for obj in instances:
        if str(obj.get('parent','')).startswith('Place/Butte vegetale/'):
            x,y,z=obj['position']
            current.append((float(x),float(z)))
    cell=MIN_PLANT_GAP
    grid=defaultdict(list)
    for x,z in sorted(set(current)):grid[(math.floor(x/cell),math.floor(z/cell))].append((x,z))
    positions=[]
    def clear(x,z):
        gx,gz=math.floor(x/cell),math.floor(z/cell)
        for ix in range(gx-1,gx+2):
            for iz in range(gz-1,gz+2):
                for ox,oz in grid[(ix,iz)]:
                    if (x-ox)**2+(z-oz)**2<MIN_PLANT_GAP**2:return False
        # Keep a clean reveal around the memorial plinth.
        if x*x+(z-72.0)**2<4.7**2:return False
        return True
    attempts=0
    while len(positions)<VEGETATION_ADD and attempts<200000:
        attempts+=1
        pick=rng.random()*total_area
        lo=0;hi=len(top)-1
        while lo<hi:
            mid=(lo+hi)//2
            if top[mid][0]<pick:lo=mid+1
            else:hi=mid
        _,a,b,c=top[lo]
        r1=math.sqrt(rng.random());r2=rng.random()
        wa=1-r1;wb=r1*(1-r2);wc=r1*r2
        x=wa*a[0]+wb*b[0]+wc*c[0];y=wa*a[1]+wb*b[1]+wc*c[1];z=wa*a[2]+wb*b[2]+wc*c[2]
        if not clear(x,z):continue
        positions.append((x,y,z));grid[(math.floor(x/cell),math.floor(z/cell))].append((x,z))
    require(len(positions)==VEGETATION_ADD,f'Placed only {len(positions)} of {VEGETATION_ADD} requested plants')
    # Learn intact multi-mesh plant clumps from the authored flowers; use native grass and flower assets only.
    groups=defaultdict(list)
    for obj in instances:
        if str(obj.get('parent','')).startswith('Place/Butte vegetale/'):
            g=obj.get('geometry','')
            m=re.match(r'(asset_(?:grass[12]|flower[123]))_\d+$',g)
            if m:groups[(tuple(obj['position']),m.group(1))].append(obj)
    templates=defaultdict(list)
    for (pos,family),objs in groups.items():templates[family].append(objs)
    for family in ('asset_grass1','asset_grass2','asset_flower1','asset_flower2','asset_flower3'):
        require(templates[family],f'Missing intact vegetation template: {family}')
    families=(['asset_grass2']*220+['asset_grass1']*70+['asset_flower1']*25+['asset_flower2']*25+['asset_flower3']*20)
    rng.shuffle(families)
    added=[]
    for i,(pos,family) in enumerate(zip(positions,families)):
        source=rng.choice(templates[family]);angle=float(rng.randrange(360));scale=rng.uniform(.78,1.18)
        for j,template in enumerate(source):
            obj=copy.deepcopy(template)
            obj['id']=f'v640_butte_plant_{i:04d}_{j}'
            obj['parent']='Place/Butte vegetale/Vegétation densifiée V17.640'
            obj['position']=[round(pos[0],5),round(pos[1]+.012,5),round(pos[2],5)]
            obj['size']=[round(float(v)*scale,5) for v in template['size']]
            obj['rotationY']=angle
            added.append(obj)
    return added,{'existingPlantPositions':len(set(current)),'addedPlantPositions':len(positions),
                  'addedInstanceObjects':len(added),'totalPlantPositions':len(set(current))+len(positions),
                  'topSurfaceAreaM2':round(total_area,2),'minSpacingM':MIN_PLANT_GAP,'attempts':attempts,
                  'familyCounts':dict(Counter(families))}


def require(ok,msg):
    if not ok: raise ValueError(msg)


def apply_patch(scene_path):
    scene_path=Path(scene_path);root=scene_path.parent;scene=load(scene_path)
    require(scene.get('revision')=='V17.629','Expected the V17.629 staging revision; prior migrations preserve it until final publication')
    geom_path=root/'geometry/v7-corrections.json';geom=load(geom_path)
    meshes=[m for m in geom.get('meshes',[]) if m.get('id')=='v7_hill_3m20_support_plateau']
    require(len(meshes)==1,'Expected one V17.639 butte mesh')
    refined,mesh_report=loop_refine(meshes[0]);geom['meshes'][geom['meshes'].index(meshes[0])]=refined
    lights_path=root/'lighting/plaza-luminaires-v17-606.json';lights=load(lights_path)
    uplights=[l for l in lights.get('lights',[]) if l.get('id','').startswith('v610_monument_uplight_')]
    require(len(uplights)==4 and all(l['radius']==14.0 and l['intensity']==4.2 for l in uplights),'Unexpected monument uplight baseline')
    for light in uplights:
        light['radius']=12.0;light['intensity']=2.8;light['direction']=[0.0,1.0,0.0];light['coneCos']=0.55
    instances_path=root/'instances/v442-corrections.json';instance_doc=load(instances_path)
    instances=instance_doc['instances']
    hills=[o for o in instances if o.get('id')=='v6_butte_continue']
    require(len(hills)==1 and hills[0].get('geometry')=='v7_hill_3m20_support_plateau','Unexpected hill instance')
    added,plant_report=place_plants(refined['vertices'],refined['faces'],instances)
    require(not any(o.get('id','').startswith('v640_butte_plant_') for o in instances),'V17.640 vegetation already applied')
    instances.extend(added)
    report={'revision':'V17.640','mesh':mesh_report,'lights':{'ids':[l['id'] for l in uplights],'before':{'radius':14.0,'intensity':4.2,'omnidirectional':True},'after':{'radius':12.0,'intensity':2.8,'direction':[0,1,0],'coneCos':0.55}},'vegetation':plant_report}
    scene['revision']=scene['sceneVersion']='V17.640'
    dump(geom_path,geom);dump(lights_path,lights);dump(instances_path,instance_doc);dump(scene_path,scene)
    dump(root/'reports/v640-butte-refinement.json',report)
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    import sys
    apply_patch(sys.argv[1])
