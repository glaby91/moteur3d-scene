"""Independent Blender review of the actual HYDRA master, not concept art."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from generate_blockout import build
from export_native_libraries import PALETTE, EMISSION
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def xyz(v):return (v[0],-v[2],v[1])
materials={}
for key,(color,rough,metal,trans) in PALETTE.items():
    m=bpy.data.materials.new(key);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    t=p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')
    if t:t.default_value=trans
    if key in EMISSION:
        c,i=EMISSION[key];e=p.inputs.get('Emission Color') or p.inputs.get('Emission')
        if e:e.default_value=(*c,1)
        p.inputs['Emission Strength'].default_value=i
    materials[key]=m
# Merge by material for Blender review performance only; no triangle removal.
groups={}
for m in build():
    v,f=groups.setdefault(m.mat,([],[]));offset=len(v)
    v.extend(xyz(p) for p in m.v);f.extend(tuple(offset+i for i in face) for face in m.f)
for name,(v,f) in groups.items():
    data=bpy.data.meshes.new(name);data.from_pydata(v,[],f);data.update()
    ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);data.materials.append(materials[name])
def light(name,pos,power,color,size):
    d=bpy.data.lights.new(name,'POINT');d.energy=power;d.color=color;d.shadow_soft_size=size
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=xyz(pos)
light('core',(0,-12,0),1800,(.25,.78,1),.6)
for y in (-17,-12,-7):
    for i in range(8):
        a=math.tau*i/8;light('ring',(5.4*math.cos(a),y+.65,5.4*math.sin(a)),600,(.2,.75,1),.35)
for side in (-1,1):
    for i in range(8):light('ceiling',(side*17,-2.3,-10+i*2.8),1500,(1,.72,.44),.5)
for y in (-4,-9,-14):
    for i in range(8):
        a=math.tau*i/8;light('balcony',(12*math.cos(a),y+.3,12*math.sin(a)),350,(1,.84,.62),.2)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.world.color=(.03,.03,.03)
d=bpy.data.cameras.new('Review');cam=bpy.data.objects.new('Review',d);bpy.context.collection.objects.link(cam);scene.camera=cam;d.lens=25
views=[('arrival',(0,-2.3,-12),(0,-9,0)),('observatory',(12,-7.3,0),(0,-12,0)),('lower',(0,-19.3,-9),(0,-12,0))]
for name,eye,target in views:
    cam.location=xyz(eye);cam.rotation_euler=(Vector(xyz(target))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'HYDRA-review.blend'))
