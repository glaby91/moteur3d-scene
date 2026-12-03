"""Independent visual assets, Blender-native. Fictional equipment, not certified hardware.
First fabrication candidates only; no scene assembly or automatic artistic approval."""
import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector, Matrix
from itertools import product
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
family=sys.argv[sys.argv.index('--')+2]
def material(name,color,rough,metal=0,trans=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 (p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')).default_value=trans
 n=m.node_tree.nodes;l=m.node_tree.links;tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=1;tex.inputs['Detail'].default_value=3
 tc=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(1400,1400,120) if metal else (300,300,300);l.new(tc.outputs['Object'],mapping.inputs[0]);l.new(mapping.outputs[0],tex.inputs['Vector'])
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.12;b.inputs['Distance'].default_value=.000015;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal']);return m
def reset():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mats():
 return [material(*p) for p in [('INOX-D',(.55,.61,.66),.38,1),('BRONZIUM',(.56,.31,.12),.36,1),('CERAM-X rouge',(.32,.026,.018),.28),('CERAM-X ivoire',(.83,.77,.65),.29),('ELASTRON',(.035,.04,.045),.49),('VITRION',(.95,.98,1),.065,0,1),('LITHON',(.52,.49,.43),.64),('ALUMION',(.65,.69,.73),.48,1)]]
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
def annular(name,profile,m,segments=512,location=(0,0,0),axis='Z'):
 v=[(r*math.cos(math.tau*i/segments),r*math.sin(math.tau*i/segments),z) for r,z in profile for i in range(segments)]
 f=[(j*segments+i,j*segments+(i+1)%segments,((j+1)%len(profile))*segments+(i+1)%segments,((j+1)%len(profile))*segments+i) for j in range(len(profile)) for i in range(segments)]
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m);o.location=location
 import bmesh
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 for p in d.polygons:p.use_smooth=abs(p.normal.z)<.95
 if axis=='X':o.rotation_euler.y=math.pi/2
 if axis=='Y':o.rotation_euler.x=math.pi/2
 return o
def helix(name,center,r,pitch,turns,wire,m,axis='Z'):
 n=turns*96;v=[];faces=[];K=12
 for i in range(n+1):
  a=math.tau*i/96;h=pitch*i/96
  for j in range(K):
   b=math.tau*j/K;rr=r+wire*math.cos(b);p=Vector((rr*math.cos(a),rr*math.sin(a),h+wire*math.sin(b)))
   if axis=='Y':p=Vector((p.x,p.z,-p.y))
   v.append(tuple(p+Vector(center)))
 for i in range(n):
  for j in range(K):faces.append((i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j))
 faces.extend([tuple(reversed(range(K))),tuple(n*K+j for j in range(K))])
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],faces);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m)
 for p in d.polygons:p.use_smooth=True
 return o
def slot_screw(n,p,r,m):
 o=cyl(n,p,r,r*.65,m,'Z',64);tool=box('Slot cutter',(p[0],p[1],p[2]+r*.30),(r*1.6,r*.35,r*.45),m,.00005)
 tool.modifiers.clear();mod=o.modifiers.new('Recessed drive','BOOLEAN');mod.operation='DIFFERENCE';mod.object=tool;tool.hide_render=True;tool.hide_set(True);return o
def build(id,M):
 S,B,R,I,E,G,L,A=M
 if id=='PIPE-ELBOW-001':
  hollow_elbow(S)
  for loc,axis in [((.45,0,0),'Y'),((0,.45,0),'X')]:
   annular('Machined end collar',[(.145,-.009),(.145,.009),(.155,.009),(.159,.005),(.159,-.005),(.155,-.009)],S,location=loc,axis=axis)
  return '90 degree hollow elbow; visual bore 290 mm',{'bendRadiusM':.45,'insideDiameterM':.29,'outsideDiameterM':.314},[{'position':[.45,0,0],'direction':[0,-1,0]},{'position':[0,.45,0],'direction':[-1,0,0]}]
 if id=='CTL-BUTTON-001':
  box('Mounting plate',(0,0,.002),(.042,.042,.004),A,.002)
  cyl('Threaded housing core',(0,0,-.010),.0114,.025,S);helix('Housing thread',(0,0,-.021),.0118,.0015,14,.00045,S);torus('Retention ring',(0,0,.006),.0145,.002,B)
  cyl('Red cap',(0,0,.012),.014,.011,R)
  for r in (.003,.006,.009,.012):torus('Grip ring',(0,0,.0175),r,.00035,R)
  for x,y in product((-.016,.016),repeat=2):slot_screw('Plate screw',(x,y,.005),.0025,S)
  box('Insulated contact housing',(0,0,-.025),(.022,.019,.012),E,.002)
  cyl('Moving stem',(0,0,-.001),.004,.020,S)
  helix('Return spring',(0,0,-.015),.006,.002,6,.00045,S)
  text('Panel legend','CSE / START',(0,-.018,.0041),.003,E)
  for x in (-.005,.005):box('Terminal',(x,0,-.026),(.003,.006,.012),B,.0005)
  return 'Momentary command button; visual movement target 3.5 mm',{'panelWidthM':.042,'capDiameterM':.028,'travelM':.0035},[{'type':'panel mount','position':[0,0,0]},{'type':'control terminals','position':[0,0,-.032]}]
 if id=='CTL-GAUGE-001':
  cyl('Gauge rear body',(0,0,-.007),.058,.030,S)
  annular('Bezel housing',[(.052,-.007),(.052,.009),(.057,.009),(.060,.006),(.060,-.007)],B,location=(0,0,.025))
  cyl('Dial',(0,0,.024),.050,.002,I)
  torus('Case seam',(0,0,-.017),.057,.001,S)
  for i in range(41):
   a=math.radians(225-i*270/40);r=.044;o=box('Dial tick',(r*math.cos(a),r*math.sin(a),.026),(.006 if i%5==0 else .003,.0008,.0006),E,.0001);o.rotation_euler.z=a
  for i in range(5):
   a=math.radians(225-i*270/4);text('Dial number',str(i),(.033*math.cos(a),.033*math.sin(a),.027),.007,E)
  o=box('Needle',(.010,.014,.028),(.037,.0017,.0015),R,.0003);o.rotation_euler.z=math.radians(55);cyl('Needle hub',(0,0,.029),.004,.003,B);cyl('Recessed lens',(0,0,.033),.0518,.0018,G)
  cyl('Wrench hex',(0,-.066,0),.012,.014,B,'Y',6)
  cyl('Process connector core',(0,-.081,0),.0075,.018,S,'Y',96)
  helix('Process connector thread',(0,-.089,0),.008,.0015,10,.00045,S,'Y')
  text('Dial unit','CSE / bar',(0,-.017,.027),.006,E)
  return 'Analog pressure indicator; illustrative dial only',{'diameterM':.12},[{'type':'instrument interface','position':[0,-.09,0],'direction':[0,-1,0]}]
 if id=='ARC-LAMP-001':
  box('Mounting back',(0,0,0),(.20,.055,.82),A,.025)
  for x in (-.085,.085):box('Bronze frame',(x,-.045,0),(.025,.055,.78),B,.009)
  opal=material('VITRION opal warm diffuser',(.93,.80,.58),.32,0,.18)
  p=opal.node_tree.nodes.get('Principled BSDF');(p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(1,.72,.36,1);p.inputs['Emission Strength'].default_value=2.2
  box('Opal diffuser',(0,-.056,0),(.14,.07,.69),opal,.024)
  for z in (-.26,-.13,0,.13,.26):box('Diffuser retaining rib',(0,-.093,z),(.15,.009,.009),B,.002)
  d=bpy.data.lights.new('Warm functional source','AREA');d.energy=12;d.shape='RECTANGLE';d.size=.12;d.size_y=.65;o=bpy.data.objects.new('Warm functional source',d);bpy.context.scene.collection.objects.link(o);o.location=(0,-.102,0);o.rotation_euler=(math.pi/2,0,0)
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
   sweep('Sculptural capital rib',[(x,y,3.66),(.58*math.cos(a),.58*math.sin(a),3.97),(.60*math.cos(a),.60*math.sin(a),4.23)],.055,B)
  box('Capital lower molding',(0,0,3.72),(1.10,1.10,.10),I,.025)
  box('Capital intermediate molding',(0,0,4.28),(1.32,1.32,.08),B,.018)
  box('Capital crown',(0,0,4.40),(1.45,1.45,.20),I,.04)
  for z in (.32,.48,3.65):
   box('Stepped architectural molding',(0,0,z),(1.08,1.08,.055),B,.014)
  return 'Monumental modular column; decorative structural representation',{'heightM':4.5,'baseWidthM':1.2},[{'type':'floor','position':[0,0,0]},{'type':'ceiling','position':[0,0,4.5]}]
 if id=='FUR-BENCH-001':
  box('Stone base',(0,0,.16),(2.4,.74,.32),L,.07);box('Bronze trim',(0,0,.32),(2.4,.75,.035),B,.01)
  cloth=material('CSE ELASTRON woven upholstery',(.18,.024,.018),.72);seam=material('CSE upholstery thread',(.36,.09,.055),.78)
  for i in range(4):
   x=(i-1.5)*.57
   seat=box('Seat cushion',(x,-.04,.41),(.56,.66,.15),cloth,.07)
   back=box('Inclined back cushion',(x,.30,.72),(.56,.16,.53),cloth,.07);back.rotation_euler.x=-.12
   for dx in (-.25,.25):sweep('Seat piping',[(x+dx,-.33,.435),(x+dx,-.29,.474),(x+dx,.20,.474),(x+dx,.26,.435)],.002,seam)
   for k in range(26):
    box('Upholstery stitch',(x-.25+k*.019,-.335,.44),(.009,.0014,.0014),seam,.0002)
  for x in (-1.174,1.174):
   sweep('Arm rest',[(x,-.28,.45),(x,-.26,.68),(x,.23,.70),(x,.31,.46)],.024,B)
   for y in (-.28,.28):box('Arm anchor',(x,y,.36),(.045,.065,.035),S,.005)
  return 'Public salon bench',{'widthM':2.4,'seatHeightM':.485},[{'type':'floor','position':[0,0,0]}]
 if id=='MEC-ROTOR-001':
  # Closed annular mass with separate visual sectors, stationary pedestal and bearing housings.
  annular('Annular flywheel mass',[(.86,-.27),(.84,-.23),(.84,.23),(.86,.27),(1.37,.27),(1.41,.23),(1.41,-.23),(1.37,-.27)],S)
  annular('Inner structural web',[(.28,-.12),(.28,.12),(.86,.12),(.86,-.12)],A)
  for z in (-.30,.30):
   annular('Removable face cladding',[(.87,-.025),(.87,.025),(1.37,.025),(1.37,-.025)],B,location=(0,0,z))
   for i in range(24):
    a=math.tau*i/24
    o=box('Segment seam',(1.12*math.cos(a),1.12*math.sin(a),z+(.026 if z>0 else -.026)),(.47,.008,.003),E,.001);o.rotation_euler.z=a
    for radius in (.94,1.30):cyl('Face fastener',(radius*math.cos(a),radius*math.sin(a),z+(.040 if z>0 else -.040)),.018,.025,S,'Z',12)
  annular('Central bearing sleeve',[(.18,-.46),(.18,.46),(.28,.46),(.28,-.46)],S)
  cyl('Abstract shaft',(0,0,0),.17,1.0,A)
  for z in (-.39,.39):annular('Stationary bearing housing',[(.285,-.045),(.285,.045),(.39,.045),(.39,-.045)],S,location=(0,0,z))
  for z in (-.18,.18):torus('Optical position marker track',(0,0,z),1.415,.007,G)
  return 'Fictional slow-inertia rotor visual study; separate rim, web, shaft and bearing interfaces',{'outerDiameterM':2.844,'heightM':1.0},[{'type':'fictional shaft interface','position':[0,0,.5]},{'type':'fictional shaft interface','position':[0,0,-.5]}]
 raise ValueError(id)
families={'networks':['PIPE-ELBOW-001'],'instruments':['CTL-BUTTON-001','CTL-GAUGE-001'],'architecture':['ARC-LAMP-001','ARC-COLUMN-001'],'furniture':['FUR-BENCH-001'],'machines':['MEC-ROTOR-001']}
for id in families[family]:
 reset();M=mats();desc,dimensions,ports=build(id,M)
 scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
 parts=[];coords=[]
 for o in list(scene.objects):
  if o.type not in ('MESH','CURVE','FONT') or o.hide_render:continue
  ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
  verts=[o.matrix_world@v.co for v in me.vertices];coords+=verts
  parts.append({'name':o.name,'triangles':len(me.loop_triangles),'finite':all(math.isfinite(c) for v in verts for c in v)})
  ev.to_mesh_clear()
 assert parts and all(p['finite'] and p['triangles']>0 for p in parts)
 lo=Vector(tuple(min(v[i] for v in coords) for i in range(3)));hi=Vector(tuple(max(v[i] for v in coords) for i in range(3)));center=(lo+hi)/2;extent=max(hi-lo)
 report={'id':id,'function':desc,'designDimensions':dimensions,'actualBoundsM':[list(lo),list(hi)],'ports':ports,'parts':parts,'triangles':sum(p['triangles'] for p in parts),'revision':'R2','axisConvention':'Blender Z-up; convert (x,y,z) to (x,z,-y) for WARP','status':'UNREVIEWED','limits':'Corrected fabrication candidate; no external CAD, physical certification, 1000 iterations or artistic acceptance claimed.'}
 folder=out/id;folder.mkdir(exist_ok=True);(folder/'report.json').write_text(json.dumps(report,indent=2))
 scene.render.engine='CYCLES';scene.cycles.samples=160;scene.cycles.use_denoising=False;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100;scene.world.color=(.13,.13,.13)
 for p,power,size in [((3,-4,5),1200,4),((-4,1,3),900,3),((1,4,2),650,3)]:
  d=bpy.data.lights.new('Softbox','AREA');d.energy=power*extent**2;d.size=size*extent;o=bpy.data.objects.new('Softbox',d);scene.collection.objects.link(o);o.location=center+Vector(p)*extent;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
 d=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',d);scene.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO';d.ortho_scale=extent*2.08
 for j,(name,vec) in enumerate([('perspective',(2,-3,2)),('front',(0,-4,0)),('top',(0,0,4))]):
  cam.location=center+Vector(vec)*extent;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
  if j==0:bpy.ops.wm.save_as_mainfile(filepath=str(folder/(id+'.blend')))
  scene.render.filepath=str(folder/(name+'.png'));bpy.ops.render.render(write_still=True)
 print(id,report['triangles'],flush=True)
