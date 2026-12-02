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
    # Actual source schema uses position, not eye. Keep v4_place for
    # compatibility with the engine's default camera selector.
    views=[
        dict(id='v4_place',name='01 - HYDRA arrival balcony',position=eye,target=target,fovDegrees=70),
        dict(id='v4_face',name='02 - Observatory',position=[12,-7.3,0],target=[0,-12,0],fovDegrees=70),
        dict(id='hydra_lower',name='03 - Lower balcony',position=[0,-12.3,12],target=[0,-12,0],fovDegrees=70),
        dict(id='hydra_floor',name='04 - Foundation hall',position=[0,-19.3,-9],target=[0,-12,0],fovDegrees=70)]
    assert cameras[0]['format']=='m3d-cameras-v1'
    cameras=[dict(format='m3d-cameras-v1',cameras=views)]
    count=len(views)
    write(root/'cameras/hydra_0.json',cameras[0])
    sector['cameras']=[f'cameras/hydra_{i}.json' for i in range(len(cameras))]
    for i,e in enumerate(environments):
        print('SOURCE ENVIRONMENT SCHEMA',json.dumps(e)[:8000])
        write(root/f'environment/hydra_{i}.json',e)
    sector['environment']=[f'environment/hydra_{i}.json' for i in range(len(environments))]
    doc['sectors']=[sector];doc['revision']='HYDRA-R6';doc['sceneVersion']='HYDRA-R6';doc['name']='HYDRA-01 AETERNUM R6'
    write(root/'scene.json',doc)
    for key,paths in sector.items():
        if isinstance(paths,list):
            for p in paths:
                if isinstance(p,str) and p.endswith('.json'):assert (root/p).is_file(),p
    assert 10<math.hypot(eye[0],eye[2])<13.5 and abs(eye[1]+4-1.7)<1e-8
    write(root/'camera-audit.json',dict(relocatedCameras=count,eye=eye,target=target,walkableDeckY=-4,eyeHeight=1.7))
    out=root.parent/'HYDRA-R6-scene.zip'
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p in root.rglob('*'):
            if p.is_file():z.write(p,'benchmark-civic/'+p.relative_to(root).as_posix())
        z.writestr('SCENE_VERSION.json',json.dumps(dict(schema=1,revision='HYDRA-R6',scene='benchmark-civic/scene.json')))
    with zipfile.ZipFile(out) as z:assert z.testzip() is None
    print('HYDRA R6 camera count:',count,'eye:',eye,'target:',target,'; runtime loading not validated')
if __name__=='__main__':assemble(pathlib.Path(sys.argv[1]))
