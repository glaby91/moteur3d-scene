"""Assemble isolated HYDRA test scene with real camera and environment libraries."""
import json, pathlib, zipfile, io, hashlib, sys, copy, math
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def assemble(root):
    source=read(pathlib.Path('source-archive.json'))
    raw=b''.join((pathlib.Path('payload')/p).read_bytes() for p in source['parts'])
    assert hashlib.sha256(raw).hexdigest()==source['sha256']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        base=json.loads(z.read('benchmark-civic/scene.json'))
        original=base['sectors'][0]
        cameras=[json.loads(z.read('benchmark-civic/'+p)) for p in original['cameras']]
        environments=[json.loads(z.read('benchmark-civic/'+p)) for p in original['environment']]
    lib=read(root/'library-manifest.json')['sectorLibraries']
    doc=copy.deepcopy(base);sector=copy.deepcopy(original)
    for key,value in lib.items():sector[key]=value
    for key,value in list(sector.items()):
        if key not in lib and key not in ('cameras','environment') and isinstance(value,list) and value and all(isinstance(x,str) and x.endswith('.json') for x in value):sector[key]=[]
    # Start on a real balcony, eye 1.7 m above deck at Y=-4.
    # Radius 12 m is safely within the annulus [10,13.5].
    eye=[0,-2.3,-12];target=[0,-9,0]
    count=0
    def relocate(node):
        nonlocal count
        if isinstance(node,dict):
            if isinstance(node.get('eye'),list) and len(node['eye'])==3 and isinstance(node.get('target'),list) and len(node['target'])==3:
                node['eye']=eye[:];node['target']=target[:]
                dx,dy,dz=(target[i]-eye[i] for i in range(3))
                if 'yaw' in node:node['yaw']=math.degrees(math.atan2(dz,dx))
                if 'pitch' in node:node['pitch']=math.degrees(math.atan2(dy,math.hypot(dx,dz)))
                count+=1
            for v in node.values():relocate(v)
        elif isinstance(node,list):
            for v in node:relocate(v)
    for i,c in enumerate(cameras):
        print('SOURCE CAMERA SCHEMA',json.dumps(c)[:12000])
        relocate(c);write(root/f'cameras/hydra_{i}.json',c)
    assert count>0,'No recognized camera eye/target pairs'
    sector['cameras']=[f'cameras/hydra_{i}.json' for i in range(len(cameras))]
    for i,e in enumerate(environments):
        print('SOURCE ENVIRONMENT SCHEMA',json.dumps(e)[:8000])
        write(root/f'environment/hydra_{i}.json',e)
    sector['environment']=[f'environment/hydra_{i}.json' for i in range(len(environments))]
    doc['sectors']=[sector];doc['revision']='HYDRA-R5';doc['sceneVersion']='HYDRA-R5';doc['name']='HYDRA-01 AETERNUM R5'
    write(root/'scene.json',doc)
    for key,paths in sector.items():
        if isinstance(paths,list):
            for p in paths:
                if isinstance(p,str) and p.endswith('.json'):assert (root/p).is_file(),p
    assert 10<math.hypot(eye[0],eye[2])<13.5 and abs(eye[1]+4-1.7)<1e-8
    write(root/'camera-audit.json',dict(relocatedCameras=count,eye=eye,target=target,walkableDeckY=-4,eyeHeight=1.7))
    out=root.parent/'HYDRA-R5-scene.zip'
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p in root.rglob('*'):
            if p.is_file():z.write(p,'benchmark-civic/'+p.relative_to(root).as_posix())
        z.writestr('SCENE_VERSION.json',json.dumps(dict(schema=1,revision='HYDRA-R5',scene='benchmark-civic/scene.json')))
    with zipfile.ZipFile(out) as z:assert z.testzip() is None
    print('HYDRA R5 camera count:',count,'eye:',eye,'target:',target,'; runtime loading not validated')
if __name__=='__main__':assemble(pathlib.Path(sys.argv[1]))
