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
source_meshes=build()
print('BLENDER SOURCE OBJECTS',len(source_meshes),'TRIANGLES',sum(len(m.f) for m in source_meshes),flush=True)
# Retain individually editable source objects, organized by functional family.
collections={}
for m in source_meshes:
    family=m.name.split('_')[0]
    if family not in collections:
        c=bpy.data.collections.new('HYDRA / '+family);bpy.context.scene.collection.children.link(c);collections[family]=c
    data=bpy.data.meshes.new(m.name);data.from_pydata([xyz(p) for p in m.v],[],m.f);data.update()
    ob=bpy.data.objects.new(m.name,data);collections[family].objects.link(ob);data.materials.append(materials[m.mat])
    if m.name=='aeternium':
        for face in data.polygons:face.use_smooth=True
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
from blender_art_direction import enhance
print('Blender design objects added:',enhance(materials),flush=True)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.world.color=(.03,.03,.03)
d=bpy.data.cameras.new('Review');cam=bpy.data.objects.new('Review',d);bpy.context.collection.objects.link(cam);scene.camera=cam;d.lens=25
views=[
('01_arrival',(0,-2.3,-12),(0,-9,0)),
('02_observatory',(12,-7.3,0),(0,-12,0)),
('03_lower',(0,-19.3,-9),(0,-12,0)),
('04_east_gallery',(27,-2.3,0),(37,-2.3,0)),
('05_west_gallery',(-27,-2.3,0),(-37,-2.3,0)),
('06_east_service',(36,-2.3,-8),(36,-2.3,-18)),
('07_west_service',(-36,-2.3,8),(-36,-2.3,18)),
('08_control_east',(29,-7.3,11),(29,-7.3,13)),
('09_control_west',(-29,-7.3,-11),(-29,-7.3,-9)),
('10_distribution_east',(29,-12.3,17),(29,-12.3,19)),
('11_distribution_west',(-29,-12.3,-17),(-29,-12.3,-15)),
('12_workshop_east',(29,-2.3,17),(29,-2.3,19)),
('13_workshop_west',(-29,-2.3,-17),(-29,-2.3,-15)),
('14_pumps',(23,-19.3,5),(30,-19.5,9)),
('15_cabinets',(-30,-19.3,13),(-34,-19.3,17)),
('16_networks',(35,-19.3,-5),(37,-16,-15)),
('17_ceiling',(18,-2.8,0),(10,-1.6,12)),
('18_stairs',(30,-12.3,-6),(31,-9,-10)),
('19_mosaic',(0,-7.3,18),(0,-8,21)),
('20_collector',(15,-19.3,0),(12,-19,5))]
cam.location=xyz(views[0][1]);cam.rotation_euler=(Vector(xyz(views[0][2]))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'CSE-HYDRA-00-ALPHA.blend'))
for name,eye,target in views[:3]+[views[7],views[9],views[13]]:
    cam.location=xyz(eye);cam.rotation_euler=(Vector(xyz(target))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)

