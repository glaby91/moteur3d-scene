"""Independent visual assets, Blender-native. Fictional equipment, not certified hardware.
First fabrication candidates only; no scene assembly or automatic artistic approval."""
import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector
from itertools import product
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
family=sys.argv[sys.argv.index('--')+2]
def material(name,color,rough,metal=0,trans=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 (p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')).default_value=trans
 n=m.node_tree.nodes;l=m.node_tree.links;tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=180;tex.inputs['Detail'].default_value=3
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.12;b.inputs['Distance'].default_value=.000015;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal']);return m
def reset():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mats():
 return [material(*p) for p in [('INOX-D',(.55,.61,.66),.25,1),('BRONZIUM',(.56,.31,.12),.26,1),('CERAM-X rouge',(.32,.026,.018),.28),('CERAM-X ivoire',(.83,.77,.65),.29),('ELASTRON',(.035,.04,.045),.49),('VITRION',(.95,.98,1),.065,0,1),('LITHON',(.52,.49,.43),.64),('ALUMION',(.65,.69,.73),.31,1)]]
def finish(o,n,m):
 o.name=n;o.data.materials.append(m);return o
def box(n,p,s,m,r=.01):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=finish(bpy.context.object,n,m);o.dimensions=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 b=o.modifiers.new('Radius','BEVEL');b.width=min(r,min(s)*.22);b.segments=8;return o
def cyl(n,p,r,h,m,axis='Z',seg=256):
 bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=h,location=p);o=finish(bpy.context.object,n,m)
 if axis=='X':o.rotation_euler.y=math.pi/2
 if axis=='Y':o.rotation_euler.x=math.pi/2
 b=o.modifiers.new('Edge radius','BEVEL');b.width=min(.003,r*.1,h*.15);b.segments=6
 for q in o.data.polygons:q.use_smooth=len(q.vertices)==4
 return o
def torus(n,p,r,t,m,axis='Z'):
 bpy.ops.mesh.primitive_torus_add(major_segments=256,minor_segments=32,location=p,major_radius=r,minor_radius=t);o=finish(bpy.context.object,n,m)
 if axis=='X':o.rotation_euler.y=math.pi/2
 if axis=='Y':o.rotation_euler.x=math.pi/2
 for q in o.data.polygons:q.use_smooth=True
 return o
def sphere(n,p,s,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,location=p);o=finish(bpy.context.object,n,m);o.scale=s
 for q in o.data.polygons:q.use_smooth=True
 return o
def text(n,body,p,size,m,rot=(0,0,0)):
 c=bpy.data.curves.new(n,'FONT');c.body=body;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=size*.012;o=bpy.data.objects.new(n,c);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_euler=rot;c.materials.append(m);return o
def sweep(n,points,r,m):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=32;c.bevel_depth=r;c.bevel_resolution=12;c.use_fill_caps=True
 s=c.splines.new('BEZIER');s.bezier_points.add(len(points)-1)
 for b,p in zip(s.bezier_points,points):b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);return o
def hollow_elbow(m):
 v=[];f=[];N=256;K=256;R=.45
 for i in range(N+1):
  a=math.pi/2*i/N
  for r in (.157,.145):
   for j in range(K):
    b=math.tau*j/K;v.append(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b)))
 for i in range(N):
  for j in range(K):
   for side in (0,1):
    k=i*2*K+side*K;z=(i+1)*2*K+side*K;q=(j+1)%K
    face=(k+j,k+q,z+q,z+j);f.append(face if side==0 else face[::-1])
 for i in (0,N):
  k=i*2*K
  for j in range(K):
   q=(j+1)%K;face=(k+j,k+K+j,k+K+q,k+q);f.append(face if i==0 else face[::-1])
 d=bpy.data.meshes.new('Elbow hollow wall');d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new('Elbow hollow wall',d);bpy.context.collection.objects.link(o);d.materials.append(m)
 import bmesh
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 for p in d.polygons:p.use_smooth=True
def build(id,M):
 S,B,R,I,E,G,L,A=M
 if id=='PIPE-ELBOW-001':
  hollow_elbow(S)
  return '90 degree hollow elbow; visual bore 290 mm',{'bendRadiusM':.45,'insideDiameterM':.29,'outsideDiameterM':.314},[{'position':[.45,0,0],'direction':[0,-1,0]},{'position':[0,.45,0],'direction':[-1,0,0]}]
 if id=='CTL-BUTTON-001':
  box('Mounting plate',(0,0,.002),(.042,.042,.004),A,.002)
  cyl('Threaded housing',(0,0,-.010),.012,.025,S);torus('Retention ring',(0,0,.006),.0145,.002,B)
  cyl('Red cap',(0,0,.012),.014,.011,R)
  for r in (.003,.006,.009,.012):torus('Grip ring',(0,0,.0175),r,.00035,R)
  for x,y in product((-.016,.016),repeat=2):cyl('Plate screw',(x,y,.005),.0025,.002,S,64);box('Screw slot',(x,y,.0061),(.003,.0006,.0003),E,.0001)
  for x in (-.005,.005):box('Terminal',(x,0,-.026),(.003,.006,.012),B,.0005)
  return 'Momentary command button; visual movement target 3.5 mm',{'panelWidthM':.042,'capDiameterM':.028,'travelM':.0035},[{'type':'panel mount','position':[0,0,0]},{'type':'control terminals','position':[0,0,-.032]}]
 if id=='CTL-GAUGE-001':
  cyl('Gauge body',(0,0,0),.058,.044,S);torus('Bezel',(0,0,.024),.055,.004,B);cyl('Dial',(0,0,.024),.050,.002,I)
  for i in range(41):
   a=math.radians(225-i*270/40);r=.044;o=box('Dial tick',(r*math.cos(a),r*math.sin(a),.026),(.006 if i%5==0 else .003,.0008,.0006),E,.0001);o.rotation_euler.z=a
  for i in range(5):
   a=math.radians(225-i*270/4);text('Dial number',str(i),(.033*math.cos(a),.033*math.sin(a),.027),.007,E)
  o=box('Needle',(.010,.014,.028),(.037,.0017,.0015),R,.0003);o.rotation_euler.z=math.radians(55);cyl('Needle hub',(0,0,.029),.004,.003,B);cyl('Lens',(0,0,.032),.052,.002,G)
  cyl('Process connector',(0,-.066,0),.009,.022,B,'Y',64)
  text('Dial unit','CSE / bar',(0,-.017,.027),.006,E)
  return 'Analog pressure indicator; illustrative dial only',{'diameterM':.12},[{'type':'instrument interface','position':[0,-.077,0],'direction':[0,-1,0]}]
 if id=='ARC-LAMP-001':
  box('Mounting back',(0,0,0),(.20,.055,.82),A,.025)
  for x in (-.085,.085):box('Bronze frame',(x,-.045,0),(.025,.055,.78),B,.009)
  box('Opal diffuser',(0,-.056,0),(.14,.07,.69),I,.024)
  for z in (-.39,.39):box('End cap',(0,-.04,z),(.20,.12,.065),B,.012)
  for z in (-.33,.33):
   for x in (-.075,.075):cyl('Mounting screw',(x,-.073,z),.004,.004,S,'Y',48)
  return 'Vertical architectural light, replaceable diffuser',{'heightM':.845,'widthM':.2},[{'type':'wall mount','position':[0,.0275,0]}]
 if id=='ARC-COLUMN-001':
  box('Foundation plinth',(0,0,.15),(1.2,1.2,.30),L,.04);box('Stepped base',(0,0,.38),(1.04,1.04,.16),I,.04)
  cyl('Octagonal shaft',(0,0,2.1),.52,3.28,I,'Z',8)
  for i in range(8):
   a=math.tau*i/8;x=.49*math.cos(a);y=.49*math.sin(a)
   o=box('Vertical bronze flute',(x,y,2.1),(.075,.055,3.25),B,.014);o.rotation_euler.z=a
   sweep('Sculptural capital rib',[(x,y,3.66),(.58*math.cos(a),.58*math.sin(a),3.97),(.72*math.cos(a),.72*math.sin(a),4.31)],.075,B)
  box('Capital crown',(0,0,4.40),(1.45,1.45,.20),I,.04)
  return 'Monumental modular column; decorative structural representation',{'heightM':4.5,'baseWidthM':1.2},[{'type':'floor','position':[0,0,0]},{'type':'ceiling','position':[0,0,4.5]}]
 if id=='FUR-BENCH-001':
  box('Stone base',(0,0,.16),(2.4,.74,.32),L,.07);box('Bronze trim',(0,0,.32),(2.4,.75,.035),B,.01)
  for i in range(4):
   x=(i-1.5)*.57;box('Seat cushion',(x,-.04,.41),(.56,.66,.15),R,.06);box('Back cushion',(x,.31,.72),(.56,.16,.53),R,.07)
  for x in (-1.19,1.19):sweep('Arm rest',[(x,-.28,.45),(x,-.26,.68),(x,.23,.70),(x,.31,.46)],.024,B)
  return 'Public salon bench',{'widthM':2.4,'seatHeightM':.485},[{'type':'floor','position':[0,0,0]}]
 if id=='MEC-ROTOR-001':
  # Abstract mechanical display only, no real radioactive technology.
  for z in (-.32,.32):
   torus('Massive annular rotor rim',(0,0,z),1.25,.16,S);torus('Bronze inlay',(0,0,z+.12),1.25,.025,B)
   for i in range(12):
    a=math.tau*i/12;o=box('Radial spoke',(.65*math.cos(a),.65*math.sin(a),z),(1.02,.16,.18),S,.045);o.rotation_euler.z=a
  cyl('Central hub',(0,0,0),.27,.85,A)
  for i in range(24):
   a=math.tau*i/24;cyl('Independent fastening stud',(1.25*math.cos(a),1.25*math.sin(a),.50),.025,.07,B,'Z',64)
  return 'Fictional slow-inertia rotor visual study',{'outerDiameterM':2.82,'heightM':1.0},[{'type':'fictional shaft interface','position':[0,0,.425]}]
 raise ValueError(id)
families={'networks':['PIPE-ELBOW-001'],'instruments':['CTL-BUTTON-001','CTL-GAUGE-001'],'architecture':['ARC-LAMP-001','ARC-COLUMN-001'],'furniture':['FUR-BENCH-001'],'machines':['MEC-ROTOR-001']}
for id in families[family]:
 reset();M=mats();desc,dimensions,ports=build(id,M)
 scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
 parts=[];coords=[]
 for o in list(scene.objects):
  if o.type not in ('MESH','CURVE','FONT'):continue
  ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
  verts=[o.matrix_world@v.co for v in me.vertices];coords+=verts
  parts.append({'name':o.name,'triangles':len(me.loop_triangles),'finite':all(math.isfinite(c) for v in verts for c in v)})
  ev.to_mesh_clear()
 assert parts and all(p['finite'] and p['triangles']>0 for p in parts)
 lo=Vector(tuple(min(v[i] for v in coords) for i in range(3)));hi=Vector(tuple(max(v[i] for v in coords) for i in range(3)));center=(lo+hi)/2;extent=max(hi-lo)
 report={'id':id,'function':desc,'designDimensions':dimensions,'actualBoundsM':[list(lo),list(hi)],'ports':ports,'parts':parts,'triangles':sum(p['triangles'] for p in parts),'status':'UNREVIEWED','limits':'First fabrication; no external CAD, physical certification, 1000 iterations or artistic acceptance claimed.'}
 folder=out/id;folder.mkdir(exist_ok=True);(folder/'report.json').write_text(json.dumps(report,indent=2))
 scene.render.engine='CYCLES';scene.cycles.samples=96;scene.cycles.use_denoising=False;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100;scene.world.color=(.13,.13,.13)
 for p,power,size in [((3,-4,5),1200,4),((-4,1,3),900,3),((1,4,2),650,3)]:
  d=bpy.data.lights.new('Softbox','AREA');d.energy=power*extent**2;d.size=size*extent;o=bpy.data.objects.new('Softbox',d);scene.collection.objects.link(o);o.location=center+Vector(p)*extent;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
 d=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',d);scene.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO';d.ortho_scale=extent*1.95
 for j,(name,vec) in enumerate([('perspective',(2,-3,2)),('front',(0,-4,0)),('top',(0,0,4))]):
  cam.location=center+Vector(vec)*extent;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
  if j==0:bpy.ops.wm.save_as_mainfile(filepath=str(folder/(id+'.blend')))
  scene.render.filepath=str(folder/(name+'.png'));bpy.ops.render.render(write_still=True)
 print(id,report['triangles'],flush=True)
