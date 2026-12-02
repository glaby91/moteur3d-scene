"""Assemble an isolated HYDRA test scene using the shipped scene manifest schema."""
import json, pathlib, zipfile, io, hashlib, sys, copy
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def assemble(root):
    source=read(pathlib.Path('source-archive.json'))
    raw=b''.join((pathlib.Path('payload')/p).read_bytes() for p in source['parts'])
    assert hashlib.sha256(raw).hexdigest()==source['sha256']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        base=json.loads(z.read('benchmark-civic/scene.json'))
        # Record actual schema and camera example for review; do not copy old geometry.
        print('BASE MANIFEST',json.dumps(base)[:18000])
    lib=read(root/'library-manifest.json')['sectorLibraries']
    doc=copy.deepcopy(base)
    sector=copy.deepcopy(base['sectors'][0])
    for key,value in lib.items():sector[key]=value
    # Clear inherited file references in unused sector libraries.
    for key,value in list(sector.items()):
        if key not in lib and isinstance(value,list) and value and all(isinstance(x,str) and x.endswith('.json') for x in value):
            sector[key]=[]
    doc['sectors']=[sector]
    doc['revision']='HYDRA-R4'
    # Keep manifest structure, replace known camera vectors in-place.
    def cameras(node):
        if isinstance(node,dict):
            if isinstance(node.get('eye'),list) and len(node['eye'])==3 and isinstance(node.get('target'),list) and len(node['target'])==3:
                node['eye']=[0,-2.3,-17];node['target']=[0,-11,0]
            for v in node.values():cameras(v)
        elif isinstance(node,list):
            for v in node:cameras(v)
    cameras(doc)
    write(root/'scene.json',doc)
    # Copy only required native library files; preserve original scene unmodified.
    for paths in lib.values():
        for p in paths:assert (root/p).is_file(),p
    out=root.parent/'HYDRA-R4-scene.zip'
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p in root.rglob('*'):
            if p.is_file():z.write(p,'benchmark-civic/'+p.relative_to(root).as_posix())
        z.writestr('SCENE_VERSION.json',json.dumps(dict(schema=1,revision='HYDRA-R4',scene='benchmark-civic/scene.json')))
    with zipfile.ZipFile(out) as z:assert z.testzip() is None
    print('HYDRA standalone candidate:',out,'; runtime loading not validated')
if __name__=='__main__':assemble(pathlib.Path(sys.argv[1]))
