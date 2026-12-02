"""Export independent native-format HYDRA libraries. Not a complete runtime scene.
Preserves every triangle; chunks per object to published scene mesh limits.
No modifications to existing scene, no binary cache or native validation."""
import json, pathlib, sys, math
from generate_blockout import build,validate
from mesh_attributes import attributes
PALETTE={
'concrete':([.45,.46,.45],.84,0,0),
'ivory_ceramic':([.82,.78,.65],.24,0,0),
'bronze':([.53,.32,.13],.32,.82,0),
'brushed_steel':([.55,.59,.62],.31,1,0),
'blue_glass':([.22,.55,.72],.08,0,.75),
'opal_core':([.92,.98,1],.18,0,0),
'cyan_emitter':([.15,.8,.9],.25,0,0),
'amber_emitter':([1,.65,.25],.28,0,0)}
EMISSION={'opal_core':([.85,.96,1],.30),'cyan_emitter':([.15,.8,1],.40),'amber_emitter':([1,.72,.38],.55)}
def dump(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',encoding='utf-8') as f:json.dump(data,f,separators=(',',':'),allow_nan=False)
def export(root):
    meshes=build(); report=validate(meshes)
    mats=[];sets=[];instances=[];files=[];batch=[];batch_faces=0;total=0
    for name,(color,rough,metal,trans) in PALETTE.items():
        ident='hydra_'+name;tex='tex_'+ident
        mat=dict(id=ident,baseColor=color,roughness=rough,metallic=metal,transmission=trans,ior=1.5,textureSet=tex)
        if name in EMISSION:
            c,i=EMISSION[name];mat['emission']=dict(color=c,intensity=i)
        mats.append(mat)
        # Native proven procedural solid pattern; HD photographic textures not supplied.
        sets.append(dict(id=tex,material=ident,pattern='solid',resolution=64,channels=['albedo'],baseColor=color,roughness=rough))
    def flush():
        nonlocal batch,batch_faces
        if not batch:return
        rel=f'geometry/hydra_{len(files):04d}.json'
        dump(root/rel,dict(format='m3d-geometry-v1',units='m',meshes=batch))
        files.append(rel);batch=[];batch_faces=0
    for m in meshes:
        # Keep hard-edge/UV seams by corner-key deduplication within each chunk.
        vertices=[];uv=[];normals=[];faces=[];lookup={};chunk=0
        def emit():
            nonlocal vertices,uv,normals,faces,lookup,chunk,batch_faces,total
            if not faces:return
            ident=f'hydra_geo_{m.name}_{chunk:03d}'
            assert len(vertices)<=200000 and len(faces)<=60000
            assert len(vertices)==len(uv)==len(normals)
            if batch_faces+len(faces)>100000:flush()
            batch.append(dict(id=ident,type='triangle_mesh',vertices=vertices,uv=uv,normals=normals,faces=faces))
            batch_faces+=len(faces);total+=len(faces)
            instances.append(dict(id=f'hydra_obj_{m.name}_{chunk:03d}',parent='HYDRA/'+m.name,geometry=ident,material='hydra_'+m.mat,position=[0,0,0],size=[1,1,1],rotationY=0))
            chunk+=1;vertices=[];uv=[];normals=[];faces=[];lookup={}
        for corners in attributes(m):
            if len(faces)>=60000:emit()
            face=[]
            for idx,t,n in corners:
                p=m.v[idx];key=(tuple(p),tuple(t),tuple(n))
                if key not in lookup:
                    lookup[key]=len(vertices);vertices.append(p);uv.append(t);normals.append(n)
                face.append(lookup[key])
            assert len(set(face))==3
            faces.append(face)
        emit()
    flush()
    assert total==report['triangles']
    lights=[]
    def light(name,pos,radius,intensity,color):
        lights.append(dict(id='hydra_light_'+name,position=pos,radius=radius,intensity=intensity,color=color,group='interior'))
    light('core',[0,-12,0],8,.22,[210,243,255])
    for y in (-17,-12,-7):
        for i in range(8):
            a=math.tau*i/8
            light(f'ring_{y}_{i}',[5.4*math.cos(a),y+.65,5.4*math.sin(a)],5,.18,[75,195,255])
    for side in (-1,1):
        for i in range(8):
            light(f'ceiling_{side}_{i}',[side*17,-2.3,-10+i*2.8],7,.45,[255,209,155])
    for y in (-4,-9,-14):
        for i in range(8):
            a=math.tau*i/8
            light(f'balcony_{y}_{i}',[12*math.cos(a),y+.3,12*math.sin(a)],4,.23,[255,223,181])
    rels={'geometry':files,'materials':['materials/hydra.json'],'pbr':['pbr/hydra.json'],'instances':['instances/hydra.json'],'lighting':['lighting/hydra.json']}
    dump(root/rels['materials'][0],{'materials':mats})
    dump(root/rels['pbr'][0],{'sets':sets})
    dump(root/rels['instances'][0],{'instances':instances})
    dump(root/rels['lighting'][0],{'lights':lights})
    ids={i['id'] for i in instances};assert len(ids)==len(instances)
    assert all(i['material'] in {m['id'] for m in mats} for i in instances)
    report.update(nativeLibraryFiles=len(files),nativeInstances=len(instances),nativeTriangles=total,lights=len(lights),materials=len(mats),status='native-format libraries only; scene entry point and runtime validation pending')
    dump(root/'library-manifest.json',{'format':'hydra-library-v1','sectorLibraries':rels,'localCoordinates':True,'report':report})
    print(json.dumps(report,indent=2))
if __name__=='__main__':export(pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'hydra-output/native'))
