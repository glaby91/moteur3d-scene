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
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.000004 if metal else (.00025 if 'LITHON' in name else .000015);l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
 if metal:
  anis=p.inputs.get('Anisotropic IOR Level') or p.inputs.get('Anisotropic')
  if anis is not None:anis.default_value=.25 if 'INOX' in name else .12
 if 'LITHON' in name:
  coarse=n.new('ShaderNodeTexNoise');coarse.inputs['Scale'].default_value=12;coarse.inputs['Detail'].default_value=5;l.new(tc.outputs['Object'],coarse.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.11,.095,.075,1);ramp.color_ramp.elements[1].color=(.65,.60,.51,1);l.new(coarse.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 if 'CERAM-X' in name:
  broad=n.new('ShaderNodeTexNoise');broad.inputs['Scale'].default_value=38;broad.inputs['Detail'].default_value=4;l.new(tc.outputs['Object'],broad.inputs['Vector'])
  cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(*[x*.72 for x in color],1);cr.color_ramp.elements[1].color=(*[min(1,x*1.12) for x in color],1);l.new(broad.outputs['Fac'],cr.inputs[0]);l.new(cr.outputs[0],p.inputs['Base Color'])
 return m
def reset():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mats():
 return [material(*p) for p in [('INOX-D',(.55,.61,.66),.39,1),('BRONZIUM',(.56,.31,.12),.36,1),('CERAM-X rouge',(.20,.012,.008),.38),('CERAM-X ivoire',(.83,.77,.65),.29),('ELASTRON',(.035,.04,.045),.49),('VITRION',(.95,.98,1),.065,0,1),('LITHON',(.39,.36,.30),.76),('ALUMION',(.65,.69,.73),.48,1)]]
def finish(o,n,m):
 o.name=n;o.data.materials.append(m);return o
def box(n,p,s,m,r=.01):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=finish(bpy.context.object,n,m);o.dimensions=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 b=o.modifiers.new('Radius','BEVEL');b.width=min(r,min(s)*.22);b.segments=12
 for q in o.data.polygons:q.use_smooth=True
 w=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL');w.keep_sharp=True
 return o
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
 # 192 axial by 128 circumferential samples keep the 290 mm bore smooth at
 # 1080p while avoiding the six-hundred-thousand-triangle R6 oversampling.
 v=[];f=[];N=192;K=128;R=.45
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
 # Explicit analytical normals for the two toroidal surfaces; flat end caps.
 normals=[]
 for p in d.polygons:
  is_cap=all((d.vertices[i].co.y<1e-7 for i in p.vertices)) or all((d.vertices[i].co.x<1e-7 for i in p.vertices))
  p.use_smooth=not is_cap
  for li in p.loop_indices:
   co=d.vertices[d.loops[li].vertex_index].co
   if is_cap:normal=p.normal.copy()
   else:
    a=math.atan2(co.y,co.x);rad=Vector((math.cos(a),math.sin(a),0));normal=(co-.45*rad).normalized()
    if (co-.45*rad).length<.151:normal=-normal
   normals.append(tuple(normal))
 d.normals_split_custom_set(normals)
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
def sector(name,r0,r1,z0,z1,a0,a1,m,n=96):
 v=[];faces=[]
 for i in range(n+1):
  a=a0+(a1-a0)*i/n
  for r,z in [(r0,z0),(r1,z0),(r1,z1),(r0,z1)]:v.append((r*math.cos(a),r*math.sin(a),z))
 for i in range(n):
  for j in range(4):faces.append((4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4,4*(i+1)+j))
 faces.extend([(3,2,1,0),tuple(4*n+j for j in range(4))])
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],faces);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m)
 import bmesh
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 bevel=o.modifiers.new('Precision edge finish','BEVEL');bevel.width=min(.008,(r1-r0)/10,(z1-z0)/10);bevel.segments=5
 return o
def cushion(name,center,size,m):
 # Rounded superellipsoid: separate mesh, soft crown rather than a beveled hard box.
 v=[];faces=[];N=96;K=192
 def sp(x,p):return math.copysign(abs(x)**p,x)
 for i in range(1,N):
  t=math.pi*i/N
  for j in range(K):
   a=math.tau*j/K
   v.append((size[0]/2*sp(math.sin(t),.32)*sp(math.cos(a),.28),size[1]/2*sp(math.sin(t),.32)*sp(math.sin(a),.28),size[2]/2*sp(math.cos(t),.48)))
 for i in range(N-2):
  for j in range(K):faces.append((i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j))
 v.extend([(0,0,size[2]/2),(0,0,-size[2]/2)])
 for j in range(K):
  faces.append((len(v)-2,(j+1)%K,j));faces.append((len(v)-1,(N-2)*K+j,(N-2)*K+(j+1)%K))
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],faces);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=center;d.materials.append(m)
 import bmesh
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 for p in d.polygons:p.use_smooth=True
 return o
def build(id,M):
 S,B,R,I,E,G,L,A=M
 if id=='PIPE-ELBOW-001':
  clean=material('INOX-D diagnostic smooth',(.55,.61,.66),.30,1)
  for node in list(clean.node_tree.nodes):
   if node.type=='BUMP':clean.node_tree.nodes.remove(node)
  hollow_elbow(clean)
  for loc,axis in [((.45,0,0),'Y'),((0,.45,0),'X')]:
   annular('Machined end collar',[(.145,-.009),(.145,.009),(.155,.009),(.159,.005),(.159,-.005),(.155,-.009)],S,segments=128,location=loc,axis=axis)
   for j in range(8):
    a=math.tau*j/8
    if axis=='Y':p=(loc[0]+.142*math.cos(a),loc[1]-.014,loc[2]+.142*math.sin(a))
    else:p=(loc[0]-.014,loc[1]+.142*math.cos(a),loc[2]+.142*math.sin(a))
    torus('R2 elbow flange washer',p,.010,.0012,B,axis)
    cyl('R2 elbow flange stud',p,.0065,.012,B,axis,8)
  return '90 degree hollow elbow with eight visual retaining studs per end; visual bore 290 mm',{'bendRadiusM':.45,'insideDiameterM':.29,'outsideDiameterM':.314},[{'type':'CLG proposed','position':[.45,0,0],'direction':[0,1,0],'nominalBoreM':.29,'outsideDiameterM':.314,'status':'proposed; no mating validation'},{'type':'CLG proposed','position':[0,.45,0],'direction':[-1,0,0],'nominalBoreM':.29,'outsideDiameterM':.314,'status':'proposed; no mating validation'}]
 if id=='CTL-BUTTON-001':
  box('Mounting plate',(0,0,.002),(.042,.042,.004),A,.002)
  cyl('Threaded housing core',(0,0,-.010),.0114,.025,S);helix('Housing thread',(0,0,-.0175),.0115,.0015,11,.00035,S);torus('Retention ring',(0,0,.006),.0145,.002,B)
  cap=cyl('Red cap',(0,0,.014),.014,.011,R)
  cap['travel_target_m']=.0035
  moving=[cap]
  for r in (.003,.006,.009,.012):moving.append(torus('Grip ring',(0,0,.0195),r,.00035,R))
  for x,y in product((-.016,.016),repeat=2):slot_screw('Plate screw',(x,y,.005),.0025,S)
  cyl('Thread runout collar',(0,0,-.019),.012,.003,S)
  box('Insulated contact housing',(0,0,-.025),(.022,.019,.012),E,.002)
  moving.append(cyl('Moving stem',(0,0,0),.004,.022,S))
  helix('Return spring',(0,0,-.015),.006,.002,6,.00045,S)
  text('Panel legend','CSE / STOP',(0,-.018,.0041),.003,E)
  for x in (-.005,.005):
   box('Terminal',(x,0,-.026),(.003,.006,.012),B,.0005)
   box('Terminal insulating shoulder',(x,0,-.030),(.0045,.008,.003),I,.0006)
   box('Terminal contact pad',(x,-.0031,-.034),(.003,.001,.004),S,.0003)
  root=bpy.data.objects.new('Button moving group',None);bpy.context.scene.collection.objects.link(root)
  for o in moving:o.parent=root
  for frame,z in [(1,0),(25,-.0035),(49,0)]:
   root.location.z=z;root.keyframe_insert(data_path='location',index=2,frame=frame)
  bpy.context.scene.frame_set(1)
  assert abs(.0035-abs(-.0035))<1e-9
  return 'Momentary command button; visual movement target 3.5 mm (not mechanically verified)',{'panelWidthM':.042,'capDiameterM':.028,'travelM':.0035},[{'type':'panel mount','position':[0,0,0]},{'type':'control terminals','position':[0,0,-.032]}]
 if id=='CTL-GAUGE-001':
  # Smart pressure sensor replaces the analog gauge; independent optical projector.
  # Conventional interface is illustrative, no pressure rating or calibration claimed.
  cyan=material('VITRION holographic cyan',(.015,.65,.92),.28)
  p=cyan.node_tree.nodes.get('Principled BSDF');(p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(.015,.65,.92,1);p.inputs['Emission Strength'].default_value=1.6
  box('Satin sensor enclosure',(0,0,.032),(.088,.064,.064),S,.012)
  box('Independent ceramic electronics cover',(0,0,.067),(.080,.056,.008),I,.004)
  for x in (-.032,.032):
   for y in (-.021,.021):slot_screw('Captive cover screw',(x,y,.073),.003,S)
  annular('Hollow process connection',[(.004,-.016),(.004,.016),(.011,.016),(.011,-.016)],S,location=(0,0,-.016))
  annular('Process interface hex collar',[(.004,-.005),(.004,.005),(.016,.005),(.016,-.005)],B,segments=6,location=(0,0,-.007))
  helix('External process thread',(0,0,-.030),.011,.0015,10,.00045,S)
  for x in (-.024,.024):
   annular('Recessed optical housing',[(.010,-.005),(.010,.005),(.013,.005),(.013,-.005)],S,location=(x,-.013,.079))
   cyl('Dark optical chamber',(x,-.013,.075),.0098,.003,E,'Z',96)
   sphere('Convex optical lens',(x,-.013,.0795),(.0095,.0095,.0035),G)
   torus('Cyan optical aperture',(x,-.013,.0835),.008,.00045,cyan)
   torus('Precision retaining ring',(x,-.013,.084),.011,.0007,S)
  for x in (-.041,.041):
   for j in range(5):box('Heat spreader rib',(x,.004,.014+j*.008),(.004,.038,.0025),A,.0007)
  box('Recessed telemetry connector',(0,.034,.032),(.024,.012,.020),E,.002)
  for x in (-.007,.007):box('Connector contact',(x,.041,.032),(.003,.002,.006),B,.0005)
  text('Permanent asset ID','CSE PT-001',(0,-.0328,.037),.008,I,(math.pi/2,0,0))
  # Floating graphical interface, with separate labels and non-overlapping trend area.
  p=cyan.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Strength'].default_value=3.0
  field=material('Transparent holographic field',(.008,.045,.08),.5)
  n=field.node_tree.nodes;l=field.node_tree.links;p=n.get('Principled BSDF');tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.88;l.new(p.outputs[0],mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n.get('Material Output').inputs[0])
  d=bpy.data.meshes.new('Virtual display surface');d.from_pydata([(-.069,-.018,.105),(.069,-.018,.105),(.069,-.018,.215),(-.069,-.018,.215)],[],[(0,1,2,3)]);d.update();o=bpy.data.objects.new('HOLO transparent field',d);bpy.context.scene.collection.objects.link(o);d.materials.append(field);o['visual_only']=True
  # R2: the transparent display has a real bezel and two short supports into the sensor body.
  for x in (-.073,.073):
   box('R2 telemetry display side bezel',(x,-.014,.160),(.008,.010,.112),S,.002)
  for x in (-.058,.058):
   box('R2 telemetry display mounting standoff',(x,-.010,.088),(.008,.014,.038),B,.002)
  box('R2 telemetry display lower yoke',(0,-.010,.104),(.118,.014,.008),S,.002)
  for label,x,z,sz in [('PT-001 / CLG',0,.203,.009),('2.40 bar',-.021,.179,.016),('T 24.0 C',-.021,.157,.008),('ETAT NOMINAL',0,.112,.008)]:
   o=text('HOLO '+label,label,(x,-.020,z),sz,cyan,(math.pi/2,0,0));o['visual_only']=True
  def holo_line(name,pts,r=.0004):
   c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4
   sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
   for p,v in zip(sp.points,pts):p.co=(*v,1)
   o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);c.materials.append(cyan);o['visual_only']=True;return o
  holo_line('HOLO outline',[(-.069,-.019,.105),(.069,-.019,.105),(.069,-.019,.215),(-.069,-.019,.215),(-.069,-.019,.105)])
  holo_line('HOLO pressure trend',[(-.056+i*.112/40,-.021,.132+.003*math.sin(i*.65)+.0015*math.sin(i*1.7)) for i in range(41)])
  holo_line('HOLO chart baseline',[(-.056,-.021,.124),(.056,-.021,.124)])
  for i in range(24):
   t=math.radians(225-270*i/24);u=math.radians(225-270*(i+1)/24)
   if i<15:holo_line('HOLO pressure gauge segment',[(.041+.015*math.cos(t),-.021,.175+.015*math.sin(t)),(.041+.015*math.cos(u),-.021,.175+.015*math.sin(u))],.00065)
  for i in range(7):
   t=math.radians(225-270*i/6)
   holo_line('HOLO gauge tick',[(.041+.018*math.cos(t),-.021,.175+.018*math.sin(t)),(.041+.020*math.cos(t),-.021,.175+.020*math.sin(t))],.00025)
  for x in (-.065,.065):
   holo_line('HOLO depth marker',[(x,-.018,.108),(x,-.025,.108),(x,-.025,.118)],.0002)
  holo_line('HOLO chart vertical axis',[(-.056,-.021,.124),(-.056,-.021,.143)],.00025)
  for label,x,z in [('bar',-.047,.145),('t',.058,.122)]:
   o=text('HOLO axis '+label,label,(x,-.021,z),.004,cyan,(math.pi/2,0,0));o['visual_only']=True
  for x in (-.024,.024):holo_line('HOLO projection trace',[(x,-.013,.084),(x,-.018,.105)],.00015)
  return 'Smart pressure transmitter with independent holographic telemetry; illustrative reading',{'bodyWidthM':.088,'bodyDepthM':.064,'processBoreM':.008},[{'type':'illustrative hollow process port','position':[0,0,-.032],'direction':[0,0,-1]},{'type':'data and auxiliary power','position':[0,.041,.032],'direction':[0,1,0]}]
 if id=='ARC-LAMP-001':
  # Art Deco wall lantern, 200 x 845 mm, separately manufactured chassis and optical elements.
  opal=material('VITRION ribbed opal',(.96,.87,.72),.24,0,.32)
  p=opal.node_tree.nodes.get('Principled BSDF');(p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(1,.76,.44,1);p.inputs['Emission Strength'].default_value=.45
  box('Recessed mounting chassis',(0,0,0),(.164,.045,.78),A,.012)
  for z in (-.375,.375):
   for j in range(4):
    box('Stepped bronze crown',(0,-.045,z+math.copysign(j*.0138333333,z)),(.200-j*.009,.146-j*.012,.012),B,.004)
  # Individual optical rods form a fluted luminous face with a recessed central light chamber.
  box('Opal inner light chamber',(0,-.047,0),(.145,.055,.70),opal,.012)
  for j in range(11):
   x=(j-5)*.013
   cyl('Fluted optical rod',(x,-.079+abs(x)*.19,0),.0072,.705,opal,'Z',64)
  for x in (-.087,.087):
   box('Sculpted bronze side spine',(x,-.044,0),(.022,.095,.744),B,.007)
   box('Ivory ceramic inlay',(x,-.093,0),(.009,.004,.69),I,.001)
   for z in (-.30,.30):cyl('Visible captive fastener',(x,-.099,z),.004,.003,S,'Y',64)
  for z in (-.335,.335):
   box('Optical retainer',(0,-.085,z),(.164,.022,.017),B,.004)
  d=bpy.data.lights.new('Warm architectural source','AREA');d.energy=10;d.shape='RECTANGLE';d.size=.12;d.size_y=.65;o=bpy.data.objects.new('Warm architectural source',d);bpy.context.scene.collection.objects.link(o);o.location=(0,-.101,0);o.rotation_euler=(math.pi/2,0,0)
  return 'Fluted Art Deco architectural lantern with independent optical rods and bronze chassis',{'heightM':.845,'widthM':.2},[{'type':'wall mount','position':[0,.0275,0]}]
 if id=='ARC-COLUMN-001':
  # Architectural composition: octagonal core, independent carved ceramic panels, bronze ribs,
  # continuous sculpted capital and integrated indirect light. Decorative representation only.
  def octring(n,z,h,r,mat):
   return annular(n,[(.12,-h/2),(.12,h/2),(r-.018,h/2),(r,h/2-.012),(r,-h/2+.012),(r-.018,-h/2)],mat,segments=8,location=(0,0,z))
  box('LITHON foundation plinth',(0,0,.12),(1.2,1.2,.24),L,.025)
  for z,h,w,m in [(.275,.07,1.14,B),(.345,.07,1.08,I),(.405,.05,1.02,B),(.47,.08,.98,I)]:
   box('Stepped base molding',(0,0,z),(w,w,h),m,.014)
  cyl('Octagonal structural core',(0,0,2.035),.44,3.05,L,'Z',8)
  # Eight independent facing panels with recessed central flutes, framed in metal.
  for i in range(8):
   a=math.tau*i/8;rad=Vector((math.cos(a),math.sin(a),0));tan=Vector((-math.sin(a),math.cos(a),0))
   def panel(n,r,t,z,depth,width,height,m,bevel=.008):
    p=rad*r+tan*t+Vector((0,0,z));o=box(n,tuple(p),(depth,width,height),m,bevel);o.rotation_euler.z=a;return o
   panel('Ceramic shaft facing',.441,0,2.04,.10,.342,2.98,I)
   panel('Recessed central flute',.496,0,2.04,.013,.105,2.78,L,.004)
   for t in (-.132,.132):
    panel('Bronze longitudinal inlay',.499,t,2.04,.022,.018,2.90,B,.004)
   for z in (.64,3.43):
    panel('Panel end frieze',.50,0,z,.025,.31,.095,B,.006)
    for k in range(5):
     o=panel('Frieze ivory lozenge',.516,(k-2)*.051,z,.009,.025,.025,I,.003);o.rotation_euler= (Matrix.Rotation(a,4,'Z')@Matrix.Rotation(math.pi/4,4,'X')).to_euler()
  for z,h,r,m in [(3.57,.10,.54,I),(3.65,.06,.57,B),(3.72,.08,.59,I),(4.23,.10,.72,I),(4.31,.06,.725,B)]:
   octring('Continuous capital molding',z,h,r,m)
  # Closed flared capital: profiles are modeled, not a few floating ornamental rods.
  annular('Sculpted flared capital body',[(.20,3.73),(.20,4.24),(.67,4.24),(.64,4.15),(.58,4.04),(.54,3.94),(.51,3.84),(.50,3.73)],I,segments=256)
  glow=material('VITRION concealed warm strip',(.95,.83,.57),.3)
  p=glow.node_tree.nodes.get('Principled BSDF');(p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(1,.72,.35,1);p.inputs['Emission Strength'].default_value=.65
  for i in range(16):
   a=math.tau*i/16
   pts=[(r*math.cos(a),r*math.sin(a),z) for r,z in [(.518,3.76),(.55,3.91),(.60,4.06),(.677,4.20)]]
   sweep('Sculpted bronze capital rib',pts,.024,B)
   pts2=[(r*math.cos(a),r*math.sin(a),z) for r,z in [(.546,3.80),(.58,3.94),(.63,4.08)]]
   sweep('Recessed luminous capital inlay',pts2,.006,glow)
  # Visible shallow sculptural fan reliefs, following the capital surface.
  for i in range(8):
   a=math.tau*i/8
   for j in range(5):
    q=a+(j-2)*.045
    sweep('Capital fan relief',[(.55*math.cos(a),.55*math.sin(a),3.90),(.60*math.cos(q),.60*math.sin(q),4.04),(.65*math.cos(q),.65*math.sin(q),4.16)],.009,B)
  # Individual carved medallions in each capital bay, within existing envelope.
  for i in range(8):
   a=math.tau*i/8
   for j in range(3):
    q=a+(j-1)*.075
    pts=[(.573*math.cos(q),.573*math.sin(q),3.97),(.603*math.cos(q+.035),.603*math.sin(q+.035),4.055),(.641*math.cos(q),.641*math.sin(q),4.145)]
    sweep('Capital leaf relief',pts,.012,I)
  for i in range(8):
   a=math.tau*i/8
   for j in range(3):
    q=a+(j-1)*.09
    sweep('Raised capital bronze petal',[(.56*math.cos(q),.56*math.sin(q),3.93),(.615*math.cos(q+.025),.615*math.sin(q+.025),4.055),(.665*math.cos(q),.665*math.sin(q),4.17)],.014,B)
  box('Crown abacus lower',(0,0,4.375),(1.36,1.36,.07),I,.018)
  box('Crown abacus bronze trim',(0,0,4.425),(1.40,1.40,.03),B,.006)
  box('Crown final bearing plate',(0,0,4.47),(1.45,1.45,.06),I,.012)
  return 'Soviet-inspired Art Deco column with independent ceramic facade panels, carved flared capital and integrated light',{'heightM':4.5,'baseWidthM':1.2,'crownWidthM':1.45},[{'type':'floor','position':[0,0,0]},{'type':'ceiling','position':[0,0,4.5]}]
 if id=='FUR-BENCH-001':
  # New backless monumental public bench, carved mineral shell and bronze shoes.
  # No upholstery, no floating cushions, no imitation leather.
  stone=material('LITHON honed dark green mineral',(.065,.105,.085),.42)
  n=stone.node_tree.nodes;l=stone.node_tree.links;p=n.get('Principled BSDF');tc=n.new('ShaderNodeTexCoord')
  noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7;noise.inputs['Detail'].default_value=6;noise.inputs['Roughness'].default_value=.72;l.new(tc.outputs['Object'],noise.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.025,.045,.038,1);ramp.color_ramp.elements[1].color=(.18,.24,.18,1);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
  fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=380;l.new(tc.outputs['Object'],fine.inputs['Vector']);bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.00008;l.new(fine.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],p.inputs['Normal'])
  # Continuous machined oval profile, rounded edges with independent end supports.
  def oval_shell(name,profile,m):
   v=[];faces=[];N=512
   for rx,ry,z in profile:
    for j in range(N):
     a=math.tau*j/N;v.append((rx*math.cos(a),ry*math.sin(a),z))
   for k in range(len(profile)-1):
    for j in range(N):faces.append((k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j))
   faces.extend([tuple(reversed(range(N))),tuple((len(profile)-1)*N+j for j in range(N))])
   d=bpy.data.meshes.new(name);d.from_pydata(v,[],faces);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m)
   import bmesh
   bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
   for q in d.polygons:q.use_smooth=len(q.vertices)==4
   return o
  oval_shell('Honed monolithic seat',[(1.12,.31,.36),(1.17,.35,.365),(1.195,.375,.385),(1.20,.38,.42),(1.19,.37,.45),(1.16,.34,.47),(1.12,.31,.475)],stone)
  oval_shell('Bronze underside reveal',[(1.07,.29,.342),(1.12,.31,.35),(1.12,.31,.36),(1.07,.29,.36)],B)
  # Sculpted load-bearing visual supports, broad at the seat and curved inward at the waist.
  for sign in (-1,1):
   v=[];faces=[];N=192;K=96
   for j in range(K+1):
    t=j/K;z=.018+.326*t
    cx=sign*(.72-.16*math.sin(math.pi*t)+.02*t)
    rx=.17+.10*t*t;ry=.21+.035*t
    for k in range(N):
     angle=math.tau*k/N;v.append((cx+rx*math.cos(angle),ry*math.sin(angle),z))
   for j in range(K):
    for k in range(N):faces.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
   faces.extend([tuple(reversed(range(N))),tuple(K*N+k for k in range(N))])
   d=bpy.data.meshes.new('Sculpted curved pier');d.from_pydata(v,[],faces);d.update();o=bpy.data.objects.new('Independent sculpted mineral support',d);bpy.context.collection.objects.link(o);d.materials.append(stone)
   import bmesh
   bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
   for q in d.polygons:q.use_smooth=len(q.vertices)==4
   foot=oval_shell('Integrated bronze footing',[(.17,.21,0),(.18,.22,.006),(.17,.21,.018)],B);foot.location.x=sign*.72
  # Fine bronze perimeter inlay makes the seat read as a finished HYDRA furniture piece.
  seat_inlay=[(1.085*math.cos(math.tau*j/128),.275*math.sin(math.tau*j/128),.476) for j in range(129)]
  sweep('R2 continuous bronze seat perimeter inlay',seat_inlay,.0018,B)
  for sign in (-1,1):
   for y in (-.19,.19):
    cyl('R2 sculpted pier fixing cap',(sign*.72,y,.354),.012,.004,B,'Z',48)
  # Nonperiodic mineral vein network: warped Voronoi distance-to-edge, broken by a second noise field.
  warp=n.new('ShaderNodeTexNoise');warp.inputs['Scale'].default_value=4.8;warp.inputs['Detail'].default_value=5;l.new(tc.outputs['Object'],warp.inputs['Vector'])
  sc=n.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=.18;l.new(warp.outputs['Color'],sc.inputs[0])
  add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(tc.outputs['Object'],add.inputs[0]);l.new(sc.outputs[0],add.inputs[1])
  vein=n.new('ShaderNodeTexVoronoi');vein.feature='DISTANCE_TO_EDGE';vein.inputs['Scale'].default_value=6;l.new(add.outputs[0],vein.inputs['Vector'])
  vr=n.new('ShaderNodeValToRGB');vr.color_ramp.elements[0].position=.008;vr.color_ramp.elements[0].color=(.65,.65,.65,1);vr.color_ramp.elements[1].position=.035;vr.color_ramp.elements[1].color=(0,0,0,1);l.new(vein.outputs['Distance'],vr.inputs[0])
  mask=n.new('ShaderNodeMath');mask.operation='MULTIPLY';l.new(vr.outputs[0],mask.inputs[0]);l.new(warp.outputs['Fac'],mask.inputs[1])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[2].default_value=(.19,.25,.20,1);l.new(mask.outputs[0],mix.inputs[0]);l.new(ramp.outputs[0],mix.inputs[1]);l.new(mix.outputs[0],p.inputs['Base Color'])
  # Fine aggregate and spatially varying polish over the existing mineral vein colour.
  grain=n.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=92;grain.inputs['Detail'].default_value=5;l.new(tc.outputs['Object'],grain.inputs['Vector'])
  grainmix=n.new('ShaderNodeMixRGB');grainmix.blend_type='MULTIPLY';grainmix.inputs[0].default_value=.22;l.new(mix.outputs[0],grainmix.inputs[1]);l.new(grain.outputs['Fac'],grainmix.inputs[2]);l.new(grainmix.outputs[0],p.inputs['Base Color'])
  polish=n.new('ShaderNodeMapRange');polish.inputs['To Min'].default_value=.24;polish.inputs['To Max'].default_value=.46;l.new(warp.outputs['Fac'],polish.inputs['Value']);l.new(polish.outputs[0],p.inputs['Roughness'])
  return 'Backless carved oval mineral bench; curved sculptural piers and integrated bronze footings',{'widthM':2.4,'depthM':.76,'seatHeightM':.475},[{'type':'floor','position':[-.72,0,0]},{'type':'floor','position':[.72,0,0]}]
 if id=='MEC-ROTOR-001':
  # Entirely fictional optical/mechanical display. No isotope or nuclear engineering model.
  # Open central aperture, separate stationary architecture and slowly animated annular mass.
  stationary=[]
  moving=[]
  def add(obj,group):group.append(obj);return obj
  for z in (-.46,.46):
   add(annular('Stationary polished bearing crown',[(.92,-.06),(.92,.06),(1.02,.06),(1.02,.035),(1.46,.035),(1.46,.06),(1.60,.06),(1.64,.025),(1.64,-.025),(1.60,-.06),(1.46,-.06),(1.46,-.035),(1.02,-.035),(1.02,-.06)],S,location=(0,0,z)),stationary)
   add(annular('Bronzium crown inlay',[(1.48,-.012),(1.48,.012),(1.57,.012),(1.57,-.012)],B,location=(0,0,z+(.065 if z>0 else -.065))),stationary)
  for z in (-.46,.46):
   for i in range(24):
    a=math.tau*i/24;span=math.tau/24
    add(sector('Stationary crown sculpted ceramic cassette',1.04,1.44,z-.045,z+.045,a+.012,a+span-.012,I,48),stationary)
    for r in (1.01,1.53):
     t=a+span/2;add(cyl('Crown recessed service fastener',(r*math.cos(t),r*math.sin(t),z+math.copysign(.065,z)),.014,.016,B,'Z',48),stationary)
  for z in (-.46,.46):
   for i in range(24):
    a=math.tau*i/24;span=math.tau/24
    zz=z+math.copysign(.047,z)
    add(sector('Exposed sculpted crown rib',1.08,1.40,zz-.007,zz+.007,a+.034,a+.056,B,24),stationary)
    add(sector('Exposed dark crown recess',1.10,1.38,zz-.006,zz+.006,a+.077,a+span-.038,E,32),stationary)
  for i in range(24):
   a=math.tau*i/24;span=math.tau/24
   add(sector('Independent inertial sector',1.04,1.43,-.29,.29,a+.004,a+span-.004,S),moving)
   for z in (-.30,.30):
    add(sector('Ceramic sector face',1.09,1.39,z-.018,z+.018,a+.012,a+span-.012,I),moving)
    add(sector('Bronze sector trim',1.39,1.435,z-.024,z+.024,a+.008,a+span-.008,B),moving)
    for r in (1.13,1.34):
     t=a+span/2;add(cyl('Captive sector fastener',(r*math.cos(t),r*math.sin(t),z+math.copysign(.028,z)),.018,.02,S,'Z',64),moving)
  for i in range(8):
   a=math.tau*i/8;x=1.555*math.cos(a);y=1.555*math.sin(a)
   o=box('Stationary sculptural bridge',(x,y,0),(.14,.20,.82),A,.035);o.rotation_euler.z=a;stationary.append(o)
   for z in (-.35,.35):add(sphere('Optical inspection lens',(x,y,z),(.045,.045,.025),G),stationary)
  for j,c in enumerate([(.38,.025,1),(.025,.20,1),(.02,.85,1),(.06,1,.20),(1,.64,.035),(1,.04,.02)]):
   m=material('Discrete spectral channel '+str(j),c,.22)
   p=m.node_tree.nodes.get('Principled BSDF');(p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(*c,1);p.inputs['Emission Strength'].default_value=.85
   add(torus('Optical spectral guide '+str(j),(0,0,-.15+j*.06),1.455,.007,m),moving)
  # Local optical windows give the spectral channels a visible functional interface.
  for i in range(8):
   a=math.tau*i/8
   for j in range(6):
    mm=bpy.data.materials.get('Discrete spectral channel '+str(j))
    o=box('Spectral diagnostic aperture',(1.630*math.cos(a),1.630*math.sin(a),-.15+j*.06),(.008,.045,.013),mm,.002);o.rotation_euler.z=a;stationary.append(o)
  # Diagnostic panels inside the fixed crown envelope; projection excluded from physical bounds.
  diagnostic=material('Rotor diagnostic cyan',(.012,.43,.65),.3)
  p=diagnostic.node_tree.nodes.get('Principled BSDF');(p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(.012,.43,.65,1);p.inputs['Emission Strength'].default_value=2
  for i in range(8):
   a=math.tau*i/8;rad=Vector((math.cos(a),math.sin(a),0));tan=Vector((-math.sin(a),math.cos(a),0))
   o=box('Fixed diagnostic ceramic insert',tuple(rad*1.615+Vector((0,0,.235))),(.018,.12,.08),E,.003);o.rotation_euler.z=a;stationary.append(o)
   for j in range(4):
    o=box('Optical status indicator',tuple(rad*1.626+tan*((j-1.5)*.021)+Vector((0,0,.235))),(.003,.012,.014),diagnostic,.0005);o.rotation_euler.z=a;stationary.append(o)
  for body,z,size in [('AETERNIUM / CSE',.91,.085),('ROTOR - ETAT NOMINAL',.79,.055),('SPECTRE / 6 CANAUX',.68,.050)]:
   o=text('HOLO rotor diagnostic',body,(0,-1.30,z),size,diagnostic,(math.pi/2,0,0));o['visual_only']=True
  root=bpy.data.objects.new('ROTOR moving assembly',None);bpy.context.scene.collection.objects.link(root)
  for o in moving:o.parent=root
  root.rotation_euler.z=0;root.keyframe_insert(data_path='rotation_euler',frame=1,index=2);root.rotation_euler.z=math.tau/60;root.keyframe_insert(data_path='rotation_euler',frame=241,index=2)
  if root.animation_data and root.animation_data.action:
   for fc in root.animation_data.action.fcurves:
    for k in fc.keyframe_points:k.interpolation='LINEAR'
  bpy.context.scene.frame_set(1)
  return 'Fictional open annular slow-inertia converter visual assembly, independent fixed crowns and moving segments; spectral RGB guides are artistic',{'outerDiameterM':3.28,'heightM':1.074,'clearApertureM':1.84},[{'type':'stationary support','position':[0,0,-.52]},{'type':'fictional optical interface','position':[0,0,0]}]
 raise ValueError(id)
families={'networks':['PIPE-ELBOW-001'],'instruments':['CTL-BUTTON-001','CTL-GAUGE-001'],'architecture':['ARC-COLUMN-001'],'furniture':['FUR-BENCH-001'],'machines':['MEC-ROTOR-001']}
for id in families[family]:
 reset();M=mats();desc,dimensions,ports=build(id,M)
 scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
 parts=[];coords=[]
 for o in list(scene.objects):
  if o.type not in ('MESH','CURVE','FONT') or o.hide_render or o.get('visual_only'):continue
  ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
  verts=[o.matrix_world@v.co for v in me.vertices];coords+=verts
  parts.append({'name':o.name,'triangles':len(me.loop_triangles),'finite':all(math.isfinite(c) for v in verts for c in v)})
  ev.to_mesh_clear()
 assert parts and all(p['finite'] and p['triangles']>0 for p in parts)
 lo=Vector(tuple(min(v[i] for v in coords) for i in range(3)));hi=Vector(tuple(max(v[i] for v in coords) for i in range(3)));center=(lo+hi)/2;extent=max(hi-lo)
 if id=='CTL-GAUGE-001':center.z=.09;extent=.31
 report={'id':id,'function':desc,'designDimensions':dimensions,'actualBoundsM':[list(lo),list(hi)],'ports':ports,'parts':parts,'triangles':sum(p['triangles'] for p in parts),'revision':{'architecture':'R10','furniture':'R10','networks':'R8','machines':'R8','instruments':'R9'}[family],'axisConvention':'Blender Z-up; convert (x,y,z) to (x,z,-y) for WARP','status':'RENDERED_UNREVIEWED','limits':'Regenerated Blender source; no external CAD, physical certification, 1000 iterations, interface mating or artistic acceptance claimed.'}
 if id=='CTL-BUTTON-001':
  root=bpy.data.objects.get('Button moving group');scene.frame_set(1);a=root.location.z;scene.frame_set(25);b=root.location.z;scene.frame_set(1);report['animatedTravelM']=abs(b-a);assert abs(report['animatedTravelM']-.0035)<1e-7
  # Sample moving cap clearance from mounting plate using evaluated world bounds.
  cap=bpy.data.objects.get('Red cap');plate=bpy.data.objects.get('Mounting plate');clearances=[]
  for frame in range(1,50):
   scene.frame_set(frame);bpy.context.view_layer.update()
   cap_min=min((cap.matrix_world@Vector(v)).z for v in cap.bound_box)
   plate_max=max((plate.matrix_world@Vector(v)).z for v in plate.bound_box)
   clearances.append(cap_min-plate_max)
  scene.frame_set(1)
  report['capPlateClearanceM']=min(clearances);report['clearanceSamples']=len(clearances);assert min(clearances)>=.0005,'Insufficient axial cap clearance'
  report['travelLimitations']='Transform displacement and axial cap-to-plate clearance only; no full collision, spring compression or electrical continuity validation.'
 folder=out/id;folder.mkdir(exist_ok=True);(folder/'report.json').write_text(json.dumps(report,indent=2))
 scene.render.engine='CYCLES';scene.cycles.samples=512;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.015;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100;scene.world.color=(.13,.13,.13)
 for p,power,size in [((3,-4,5),1200,4),((-4,1,3),900,3),((1,4,2),650,3)]:
  d=bpy.data.lights.new('Softbox','AREA');d.energy=power*extent**2;d.size=size*extent;o=bpy.data.objects.new('Softbox',d);scene.collection.objects.link(o);o.location=center+Vector(p)*extent;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
 d=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',d);scene.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO';d.ortho_scale=extent*2.08
 for j,(name,vec) in enumerate([('perspective',(2,-3,2)),('front',(0,-4,0)),('top',(0,0,4)),('detail',(2,-3,1))]):
  cam.location=center+Vector(vec)*extent;d.ortho_scale=extent*(1.65 if name=='detail' and id=='CTL-GAUGE-001' else 1.15 if name=='detail' else 2.08);cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
  if j==0:bpy.ops.wm.save_as_mainfile(filepath=str(folder/(id+'.blend')))
  scene.render.filepath=str(folder/(name+'.png'));bpy.ops.render.render(write_still=True)
 print(id,report['triangles'],flush=True)
