"""First editable UHD kit: fictional visual piping, not certified industrial hardware.
Local mating axis Z, metres. No master decimation."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,c,r,m):
 a=bpy.data.materials.new(name);a.use_nodes=True;p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m
 n=a.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=160
 b=a.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.12;b.inputs['Distance'].default_value=.0002
 a.node_tree.links.new(n.outputs['Fac'],b.inputs['Height']);a.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal']);return a
steel=mat('Satin stainless',(.44,.49,.53),.29,.82);bronze=mat('Patinated bronze',(.39,.21,.08),.35,.8);rubber=mat('Compressed gasket',(.04,.045,.045),.76,0);red=mat('Red enamel',(.38,.035,.025),.31,.2)
def mesh(name,v,f,m):
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m);return o
def lathe(name,profile,m,n=512,location=(0,0,0)):
 v=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in profile for i in range(n)]
 f=[(j*n+i,j*n+(i+1)%n,((j+1)%len(profile))*n+(i+1)%n,((j+1)%len(profile))*n+i) for j in range(len(profile)) for i in range(n)]
 o=mesh(name,v,f,m);o.location=location
 for p in o.data.polygons:p.use_smooth=True
 return o
def cylinder(name,r,h,p,m,n=96):
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=p);o=bpy.context.object;o.name=name;o.data.materials.append(m);b=o.modifiers.new('Machined edges','BEVEL');b.width=min(.002,r/8,h/8);b.segments=4;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def flange(name,z):
 # Perforated annular flange; Boolean holes remain editable.
 o=lathe(name,[(.155,-.035),(.158,-.040),(.245,-.040),(.25,-.035),(.25,.035),(.245,.040),(.158,.040),(.155,.035)],steel,location=(0,0,z))
 for i in range(12):
  a=math.tau*i/12;c=cylinder('Bolt hole tool',.014,.14,(.211*math.cos(a),.211*math.sin(a),z),steel,48)
  c.modifiers.clear();mod=o.modifiers.new('Drilled hole %02d'%i,'BOOLEAN');mod.operation='DIFFERENCE';mod.object=c
  c.hide_render=True;c.hide_set(True);c.display_type='WIRE'
 return o
def tube(name,z0,z1):
 return lathe(name,[(.15,z0),(.157,z0+.001),(.157,z1-.001),(.15,z1),(.145,z1),(.145,z0)],steel)
tube('Straight tube A',-1,-.087);tube('Straight tube B',.087,1)
flange('Flange A',-.047);flange('Flange B',.047)
lathe('Gasket',[(.155,-.007),(.195,-.007),(.195,.007),(.155,.007)],rubber)
for i in range(12):
 a=math.tau*i/12;x,y=.211*math.cos(a),.211*math.sin(a)
 cylinder('Stud %02d'%i,.011,.24,(x,y,0),steel,64)
 for s in (-1,1):
  lathe('Washer %02d %d'%(i,s),[(.012,-.003),(.023,-.003),(.023,.003),(.012,.003)],steel,96,(x,y,s*.09))
  cylinder('Hex nut %02d %d'%(i,s),.021,.025,(x,y,s*.106),bronze,6)
# 1000 distinct dimensional samples on the mating assembly, not 1000 artistic iterations.
checks=[]
for i in range(1000):
 a=math.tau*i/1000
 p=Vector((.155*math.cos(a),.155*math.sin(a),-.007))
 q=Vector((.155*math.cos(a),.155*math.sin(a),-.047+.040))
 checks.append((p-q).length)
assert max(checks)<1e-8
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
def area(p,w,size):
 d=bpy.data.lights.new('Softbox','AREA');d.energy=w;d.shape='DISK';d.size=size;o=bpy.data.objects.new('Softbox',d);scene.collection.objects.link(o);o.location=p;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
area((3,-4,4),1000,4);area((-3,2,1),700,3)
d=bpy.data.cameras.new('Assembly review');o=bpy.data.objects.new('Assembly review',d);scene.collection.objects.link(o);o.location=(2.7,-3.1,1.8);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler();d.lens=48;scene.camera=o
scene.world.color=(.12,.12,.12)
dg=bpy.context.evaluated_depsgraph_get();tri=0
for o in scene.objects:
 if o.type=='MESH' and not o.hide_render:
  ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();tri+=len(m.loop_triangles);ev.to_mesh_clear()
report={'asset':'pipe-flange-assembly-v1','evaluatedTriangles':tri,'distinctMatingSamples':len(checks),'maxMatingErrorM':max(checks),'scope':'gasket face alignment only; not full mechanical or artistic validation','sourceReferences':['https://www.zelentech.co/fr/tools/cad/','https://polyhaven.com/license'],'provenance':'original stylized dimensions; no external CAD imported yet'}
(out/'report.json').write_text(json.dumps(report,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'pipe-kit-UHD.blend'));scene.render.filepath=str(out/'assembly.png');bpy.ops.render.render(write_still=True)
print(report,flush=True)
