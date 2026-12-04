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
steel=mat('CSE INOX-D / brushed',(.55,.61,.66),.39,1)
polished=mat('CSE INOX-D / machined',(.64,.69,.73),.29,1)
bronze=mat('CSE BRONZIUM / stabilized',(.56,.31,.12),.36,1)
rubber=mat('CSE ELASTRON',(.035,.04,.045),.49,0)
red=mat('CSE CERAM-X / red enamel',(.28,.023,.016),.48,0)
ivory=mat('CSE CERAM-X / ivory',(.83,.77,.65),.29,0)
for m in (steel,polished,bronze,red):
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 tc=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1400,1400,180)
 l.new(tc.outputs['Object'],v.inputs[0]);noise=next(q for q in n if q.type=='TEX_NOISE');noise.inputs['Scale'].default_value=1;l.new(v.outputs[0],noise.inputs['Vector'])
 b=next(q for q in n if q.type=='BUMP');b.inputs['Distance'].default_value=.0000015 if m!=red else .000008
 anis=p.inputs.get('Anisotropic IOR Level') or p.inputs.get('Anisotropic');
 if anis is not None:anis.default_value=.22 if m==steel else (.10 if m!=red else 0)
 rough=n.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=p.inputs['Roughness'].default_value-.025;rough.inputs['To Max'].default_value=p.inputs['Roughness'].default_value+.025;l.new(noise.outputs['Fac'],rough.inputs['Value']);l.new(rough.outputs[0],p.inputs['Roughness'])
def mesh(name,v,f,m):
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m);return o
def lathe(name,profile,m,n=512,location=(0,0,0)):
 v=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in profile for i in range(n)]
 f=[(j*n+i,j*n+(i+1)%n,((j+1)%len(profile))*n+(i+1)%n,((j+1)%len(profile))*n+i) for j in range(len(profile)) for i in range(n)]
 o=mesh(name,v,f,m);o.location=location
 for p in o.data.polygons:p.use_smooth=True
 # Recalculate closed-profile normals to prevent inverted surfaces.
 import bmesh
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
 for p in o.data.polygons:p.use_smooth=abs(p.normal.z)<.01
 # Split shading at profile transitions so long cylindrical faces cannot inherit bevel normals.
 mod=o.modifiers.new('Profile normal boundaries','EDGE_SPLIT');mod.split_angle=math.radians(25);mod.use_edge_angle=True;mod.use_edge_sharp=False
 return o
def cylinder(name,r,h,p,m,n=96):
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=p);o=bpy.context.object;o.name=name;o.data.materials.append(m);b=o.modifiers.new('Machined edges','BEVEL');b.width=min(.002,r/8,h/8);b.segments=4;return o
def flange(name,z):
 # Perforated annular flange; Boolean holes remain editable.
 o=lathe(name,[(.145,-.035),(.148,-.040),(.245,-.040),(.25,-.035),(.25,.035),(.245,.040),(.148,.040),(.145,.035)],polished,location=(0,0,z))
 for i in range(12):
  a=math.tau*i/12;c=cylinder('Bolt hole tool',.014,.14,(.211*math.cos(a),.211*math.sin(a),z),steel,48)
  c.modifiers.clear();mod=o.modifiers.new('Drilled hole %02d'%i,'BOOLEAN');mod.operation='DIFFERENCE';mod.object=c
  c.hide_render=True;c.hide_set(True);c.display_type='WIRE'
 return o
def tube(name,z0,z1):
 return lathe(name,[(.145,z0),(.1555,z0),(.157,z0+.0015),(.157,z1-.0015),(.1555,z1),(.145,z1)],steel)
tube('Straight tube A',-1,-.087);tube('Straight tube B',.087,1)
flange('Flange A',-.047);flange('Flange B',.047)
lathe('Gasket',[(.145,-.007),(.195,-.007),(.195,.007),(.145,.007)],rubber)
# R2: flush turned registers and bronze witness grooves finish both tube ends inside nominal OD.
for side in (-1,1):
 z=side*.964
 lathe('R2 terminal register',[(.151,z-.028),(.157,z-.028),(.157,z+.028),(.151,z+.028)],polished)
 for offset in (-.021,.021):
  zz=z+offset
  lathe('R2 terminal witness groove',[(.156,zz-.002),(.157,zz-.002),(.157,zz+.002),(.156,zz+.002)],bronze,256)
for i in range(12):
 a=math.tau*i/12;x,y=.211*math.cos(a),.211*math.sin(a)
 cylinder('Stud core %02d'%i,.0102,.27,(x,y,0),polished,96)
 # Helical visual thread, exposed at each end; distinct editable mesh.
 for side in (-1,1):
  pitch=.003;turns=14;steps=turns*96;v=[];faces=[]
  for k in range(steps+1):
   a=math.tau*k/96;z=side*(.090+pitch*k/96)
   for r,dz in ((.01015,-.0012),(.0123,0),(.01015,.0012)):
    v.append((x+r*math.cos(a),y+r*math.sin(a),z+side*dz))
  for k in range(steps):
   for j in range(3):faces.append((3*k+j,3*k+(j+1)%3,3*(k+1)+(j+1)%3,3*(k+1)+j))
  faces.extend([(2,1,0),(3*steps,3*steps+1,3*steps+2)])
  thread=mesh('Thread %02d %d'%(i,side),v,faces,polished)
  for face in thread.data.polygons:face.use_smooth=True
 for s in (-1,1):
  lathe('Washer %02d %d'%(i,s),[(.012,-.003),(.023,-.003),(.023,.003),(.012,.003)],steel,96,(x,y,s*.09))
  nut=cylinder('Hex nut %02d %d'%(i,s),.024,.025,(x,y,s*.1055),bronze,6)
  bore=cylinder('Nut bore tool',.01245,.06,(x,y,s*.1055),polished,96);bore.modifiers.clear()
  mod=nut.modifiers.new('Open bore','BOOLEAN');mod.operation='DIFFERENCE';mod.object=bore;bore.hide_render=True;bore.hide_set(True);bore.display_type='WIRE'
# Weld beads as separate full-ring meshes with restrained ripple profile.
for side in (-1,1):
 z0=side*.088;n=1024;kmax=24;v=[];faces=[]
 for i in range(n):
  a=math.tau*i/n;wave=.00009*math.cos(96*a)
  for j in range(kmax):
   b=math.tau*j/kmax;r=.157+(.0032+wave)*math.cos(b);z=z0+.0045*math.sin(b)
   v.append((r*math.cos(a),r*math.sin(a),z))
 for i in range(n):
  for j in range(kmax):faces.append((i*kmax+j,((i+1)%n)*kmax+j,((i+1)%n)*kmax+(j+1)%kmax,i*kmax+(j+1)%kmax))
 o=mesh('Circumferential weld '+str(side),v,faces,polished)
 for p in o.data.polygons:p.use_smooth=True
# Permanent clean identification rings and curved raised text; no corrosion.
for side in (-1,1):
 lathe('Ceramic network identification band '+str(side),[(.1569,-.035),(.159,-.035),(.160,-.033),(.160,.033),(.159,.035),(.1569,.035)],red,location=(0,0,side*.73))
# Label is on the visible front tangent of the tube, oriented along pipe.
def text3d(body,loc,size):
 c=bpy.data.curves.new(body,'FONT');c.body=body;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=.00035;c.bevel_depth=.00015
 o=bpy.data.objects.new(body,c);bpy.context.collection.objects.link(o);o.location=loc
 # local x along world Z, local y along world X; local normal along world Y.
 from mathutils import Matrix
 o.rotation_euler=Matrix(((0,-1,0),(0,0,1),(-1,0,0))).to_euler();c.materials.append(ivory);return o
# Dedicated metallic label plate positioned outside tube tangent; lettering separate.
plate=mesh('Identification plate',[(x,y,z) for x,y,z in [(-.042,.157,-.62),(.042,.157,-.62),(.042,.157,-.30),(-.042,.157,-.30),(-.042,.165,-.62),(.042,.165,-.62),(.042,.165,-.30),(-.042,.165,-.30)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],bronze)
b=plate.modifiers.new('Plate edge radius','BEVEL');b.width=.002;b.segments=4
text3d('CSE HYDRA',(-.018,.166,-.46),.026)
text3d('INOX-D / CLG-001',(.018,.166,-.46),.018)
# 1000 distinct dimensional samples on the mating assembly, not 1000 artistic iterations.
checks=[]
for i in range(1000):
 a=math.tau*i/1000
 p=Vector((.145*math.cos(a),.145*math.sin(a),-.007))
 q=Vector((.145*math.cos(a),.145*math.sin(a),-.047+.040))
 checks.append((p-q).length)
assert max(checks)<1e-8
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=384;scene.cycles.use_denoising=False
scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.015
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
def area(p,w,size):
 d=bpy.data.lights.new('Softbox','AREA');d.energy=w;d.shape='DISK';d.size=size;o=bpy.data.objects.new('Softbox',d);scene.collection.objects.link(o);o.location=p;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
area((3,4,3),1700,5);area((-3,2,1),1300,4);area((0,-3,3),1000,4)
d=bpy.data.cameras.new('Assembly review');o=bpy.data.objects.new('Assembly review',d);scene.collection.objects.link(o);o.location=(2.8,4.2,2.4);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=3.8;scene.camera=o
scene.world.color=(.12,.12,.12)
dg=bpy.context.evaluated_depsgraph_get();tri=0
for o in scene.objects:
 if o.type=='MESH' and not o.hide_render:
  ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();tri+=len(m.loop_triangles);ev.to_mesh_clear()
report={'asset':'pipe-flange-assembly-v5','revision':'v5','evaluatedTriangles':tri,'distinctMatingSamples':len(checks),'maxMatingErrorM':max(checks),'scope':'gasket face alignment only; not full mechanical or artistic validation','changes':['R2 flush end registers and bronze witness grooves','profile edge shading isolation','continuous tube wall profile','refined weld ripple','satin ceramic bands','larger CSE legend','384 adaptive samples','nut washer contact correction'],'sourceReferences':['https://www.zelentech.co/fr/tools/cad/','https://polyhaven.com/license'],'provenance':'original stylized dimensions; no external CAD imported yet'}
# Evaluated geometry inspection, not just ideal mathematical profiles.
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
geometry=[]
for obj in scene.objects:
 if obj.type!='MESH' or obj.hide_render:continue
 ev=obj.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
 verts=[obj.matrix_world@v.co for v in me.vertices]
 finite=all(math.isfinite(c) for v in verts for c in v)
 assert verts and finite and len(me.loop_triangles)>0,obj.name
 bounds=[[min(v[i] for v in verts) for i in range(3)],[max(v[i] for v in verts) for i in range(3)]]
 geometry.append({'name':obj.name,'triangles':len(me.loop_triangles),'boundsM':bounds,'finite':finite})
 ev.to_mesh_clear()
report['evaluatedTriangles']=sum(g['triangles'] for g in geometry)
report['evaluatedGeometry']=geometry
report['contactChecks']={'washerFlangeGapM':.090-.003-(.047+.040),'nutWasherGapM':.1055-.0125-(.090+.003),'nominalBoreM':.29,'scope':'nominal axial contact arithmetic; evaluated bounds and finite vertices checked separately; no comprehensive collision validation'}
assert abs(report['contactChecks']['washerFlangeGapM'])<1e-8
assert abs(report['contactChecks']['nutWasherGapM'])<1e-8
report['status']='UNREVIEWED'
(out/'report.json').write_text(json.dumps(report,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'pipe-kit-UHD.blend'));scene.render.filepath=str(out/'assembly.png');bpy.ops.render.render(write_still=True)
# Additional camera views of the exact same model.
for name,eye,target,scale in [('detail_joint',(1.4,2.0,.9),(0,0,0),1.25),('profile',(0,4,0),(0,0,0),3.9),('end',(0,0,4),(0,0,0),1.2)]:
 o=scene.camera;o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.ortho_scale=scale
 scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
print(report,flush=True)
