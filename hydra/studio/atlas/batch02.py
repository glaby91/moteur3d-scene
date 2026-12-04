"""Atlas batch 01: independent visual masters, provisional dimensions, not certified CAD."""
import bpy, math, sys, json, html
from pathlib import Path
from mathutils import Vector
from collections import Counter
sys.path.insert(0,str(Path(__file__).parent.parent))
sys.path.insert(0,str(Path(__file__).parent))
from cse_materials_r6 import canonical_material
from dimension_fit import fit_scene_to_nominal
out=Path(sys.argv[sys.argv.index('--')+1]);target=sys.argv[sys.argv.index('--')+2]
catalog=json.loads(Path(__file__).with_name('catalog.json').read_text())
rec=next(x for x in catalog['records'] if x['id']==target)
assert target not in catalog['batch01']
out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
M={k:canonical_material('CSE-'+k) for k in ('INOX-D','ALUMION','BRONZIUM','CERAM-X','LITHON','ELASTRON','VITRION')}
def box(n,p,d,m,b=.008):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(M[m])
 if b>0:
  q=o.modifiers.new('Precision edges','BEVEL');q.width=min(b,min(d)*.24);q.segments=8
  o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def cyl(n,p,r,h,m,axis='Z',segments=128):
 bpy.ops.mesh.primitive_cylinder_add(vertices=segments,radius=r,depth=h,location=p);o=bpy.context.object;o.name=n;o.data.materials.append(M[m])
 if axis=='X':o.rotation_euler.y=math.pi/2
 if axis=='Y':o.rotation_euler.x=math.pi/2
 for q in o.data.polygons:q.use_smooth=len(q.vertices)==4
 return o
def ring(n,p,ro,ri,h,m,axis='Z',N=128):
 v=[(r*math.cos(math.tau*j/N),r*math.sin(math.tau*j/N),z) for r,z in ((ro,-h/2),(ro,h/2),(ri,h/2),(ri,-h/2)) for j in range(N)]
 f=[(k*N+j,k*N+(j+1)%N,((k+1)%4)*N+(j+1)%N,((k+1)%4)*N+j) for k in range(4) for j in range(N)]
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=p;d.materials.append(M[m])
 import bmesh
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 if axis=='X':o.rotation_euler.y=math.pi/2
 if axis=='Y':o.rotation_euler.x=math.pi/2
 for q in d.polygons:q.use_smooth=abs(q.normal.z)<.1
 return o
def flange(n,p,axis='X',ro=.205,ri=.145):
 ring(n,p,ro,ri,.04,'INOX-D',axis)
 for j in range(12):
  a=math.tau*j/12;r=(ro+ri)/2
  q=(p[0],p[1]+r*math.cos(a),p[2]+r*math.sin(a)) if axis=='X' else (p[0]+r*math.cos(a),p[1],p[2]+r*math.sin(a)) if axis=='Y' else (p[0]+r*math.cos(a),p[1]+r*math.sin(a),p[2])
  cyl('Illustrative flange fastener',q,.012,.05,'BRONZIUM',axis,6)
ports=[]
def port(n,p,d,kind='CLG',diam=.290):
 ports.append({'id':n,'positionM':p,'direction':d,'type':kind,'nominalBoreM':diam,'status':'proposed; no mating validation'})
def label(n,body,p,size=.045):
 c=bpy.data.curves.new(n,'FONT');c.body=body;c.align_x='CENTER';c.size=size;o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler.x=math.pi/2;c.materials.append(M['BRONZIUM']);return o
if target=='ARC-STAIR-001':
 for i in range(16):
  box('Independent tread',(0,-1.8+(i+.5)*.225,(i+.5)*.15),(1.5,.225,.15),'LITHON')
  for x in (-.69,.69):cyl('Baluster',(x,-1.8+(i+.5)*.225,i*.15+.60),.018,1.0,'BRONZIUM')
 for x in (-.69,.69):
  o=box('Inclined stringer',(x,0,1.2),(.10,4.16,.22),'INOX-D');o.rotation_euler.x=math.atan2(2.4,3.6)
 for x in (-.69,.69):
  o=box('Continuous bronze handrail',(x,0,2.18),(.055,4.16,.045),'BRONZIUM',.012);o.rotation_euler.x=math.atan2(2.4,3.6)
elif target=='ARC-ARCH-001':
 for i in range(24):
  a=math.pi*(i+.5)/24;o=box('Independent voussoir',(1.55*math.cos(a),0,2.4+1.55*math.sin(a)),(.49,.45,.205),'CERAM-X');o.rotation_euler.y=-a
 for x in (-1.55,1.55):box('Arch springing pier',(x,0,1.2),(.49,.45,2.4),'LITHON')
elif target=='ARC-LIFT-001':
 box('Cabin floor',(0,0,.08),(2.4,2.4,.16),'LITHON')
 box('Cabin crown',(0,0,3.02),(2.4,2.4,.16),'BRONZIUM')
 for x in (-1.15,1.15):
  for y in (-1.15,1.15):box('Cabin stile',(x,y,1.55),(.10,.10,2.94),'INOX-D')
 for x in (-1.15,1.15):box('Side glazing',(x,0,1.55),(.025,2.18,2.83),'VITRION',.002)
 box('Rear glazing',(0,1.15,1.55),(2.18,.025,2.83),'VITRION',.002)
 for x in (-.55,.55):box('Sliding glass leaf',(x,-1.15,1.55),(1.08,.04,2.83),'VITRION',.002)
elif target=='ARC-RAIL-001':
 for x in (-.95,0,.95):box('Railing post',(x,0,.53),(.06,.08,1.06),'INOX-D')
 box('Handrail',(0,0,1.07),(2,.12,.06),'BRONZIUM')
 for x in (-.475,.475):box('Safety glazing',(x,0,.53),(.88,.025,.90),'VITRION',.002)
elif target=='CLG-TEE-001':
 # Union solid outer cylinders, subtract continuous connected inner bore.
 def boolean(o,tool,op):
  bpy.context.view_layer.objects.active=o
  m=o.modifiers.new('Continuous junction', 'BOOLEAN');m.operation=op;m.solver='EXACT';m.object=tool
  bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(tool,do_unlink=True)
 body=cyl('Unified tee outer body',(0,0,.157),.157,.90,'INOX-D','X',192)
 boolean(body,cyl('Branch blank',(0,.2215,.157),.157,.443,'INOX-D','Y',192),'UNION')
 boolean(body,cyl('Main bore cutter',(0,0,.157),.145,.94,'INOX-D','X',192),'DIFFERENCE')
 boolean(body,cyl('Branch bore cutter',(0,.24,.157),.145,.50,'INOX-D','Y',192),'DIFFERENCE')
 port('A',[-.45,0,.157],[-1,0,0]);port('B',[.45,0,.157],[1,0,0]);port('C',[0,.443,.157],[0,1,0])
elif target=='CLG-RED-001':
 N=192;v=[(x,r*math.cos(math.tau*j/N),.157+r*math.sin(math.tau*j/N)) for x,r in [(-.25,.157),(.25,.107),(.25,.095),(-.25,.145)] for j in range(N)]
 faces=[(k*N+j,k*N+(j+1)%N,((k+1)%4)*N+(j+1)%N,((k+1)%4)*N+j) for k in range(4) for j in range(N)]
 d=bpy.data.meshes.new('Reducer');d.from_pydata(v,[],faces);d.update();o=bpy.data.objects.new('Reducer shell',d);bpy.context.collection.objects.link(o);d.materials.append(M['INOX-D'])
 port('A',[-.25,0,.157],[-1,0,0]);port('B',[.25,0,.157],[1,0,0],diam=.19)
elif target=='CLG-SUPPORT-001':
 box('Base plate',(0,0,.035),(.60,.45,.07),'INOX-D')
 box('Support stem',(0,0,.17),(.17,.18,.27),'INOX-D')
 ring('Split collar visual envelope',(0,0,.36),.19,.157,.16,'INOX-D','X')
 ring('Elastomer liner',(0,0,.36),.157,.150,.15,'ELASTRON','X')
elif target=='PWR-TRAY-001':
 for y in (-.19,.19):box('Tray rail',(0,y,.06),(2,.02,.12),'ALUMION')
 for i in range(20):box('Cross rung',(-.95+i*.10,0,.015),(.04,.36,.03),'INOX-D')
elif target=='PWR-ISO-001':
 box('Insulating enclosure',(0,0,.20),(.30,.18,.40),'CERAM-X')
 cyl('Selector hub',(0,-.10,.23),.06,.025,'INOX-D','Y');box('Selector handle',(0,-.125,.23),(.12,.035,.025),'ELASTRON')
 for x in (-.08,.08):cyl('Cable entry',(x,0,.02),.023,.04,'INOX-D')
elif target=='CTL-JBOX-001':
 box('Junction enclosure',(0,0,.125),(.30,.14,.25),'ALUMION')
 box('Cover',(0,-.075,.125),(.29,.01,.24),'ALUMION')
 for x in (-.09,0,.09):cyl('Cable gland',(x,0,.012),.018,.024,'ELASTRON')
elif target=='FUR-CHAIR-001':
 # A sculpted continuous upholstered seat/back shell with distinct frame.
 def shell(name,rows,mat):
  N=64;v=[]
  for z,y,w,depth in rows:
   for j in range(N):
    t=math.tau*j/N;v.append((w*math.cos(t),y+depth*math.sin(t),z+.025*math.cos(t)**2))
  faces=[(k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j) for k in range(len(rows)-1) for j in range(N)]
  faces.extend([tuple(reversed(range(N))),tuple((len(rows)-1)*N+j for j in range(N))])
  d=bpy.data.meshes.new(name);d.from_pydata(v,[],faces);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(M[mat])
  import bmesh
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
  for p in d.polygons:p.use_smooth=len(p.vertices)==4
  return o
 cyl('Pedestal',(0,0,.24),.060,.36,'INOX-D')
 for i in range(5):
  ang=math.tau*i/5;o=box('Sculpted radial foot',(.15*math.cos(ang),.15*math.sin(ang),.045),(.30,.075,.09),'INOX-D',.025);o.rotation_euler.z=ang
 shell('Upholstered seat',[(.42,0,.24,.25),(.44,0,.28,.28),(.49,0,.28,.28),(.515,0,.24,.24)],'ELASTRON')
 shell('Continuous sculpted back',[(.49,.20,.23,.055),(.57,.225,.245,.065),(.72,.25,.26,.067),(.90,.26,.25,.065),(1.04,.24,.20,.045),(1.075,.23,.14,.030)],'CERAM-X')
 shell('Independent padded back',[(.54,.16,.20,.045),(.66,.175,.23,.050),(.83,.19,.235,.055),(1.00,.18,.18,.04),(1.04,.18,.12,.02)],'ELASTRON')
 for x in (-.287,.287):
  box('Arm support',(x,.04,.59),(.035,.045,.20),'BRONZIUM',.01)
  box('Rounded armrest',(x,.015,.71),(.076,.36,.065),'ELASTRON',.024)
elif target=='VENT-DUCT-001':
 for y in (-.24,.24):box('Side duct skin',(0,y,.20),(1.6,.02,.40),'ALUMION')
 for z in (.01,.39):box('Horizontal duct skin',(0,0,z),(1.6,.46,.02),'ALUMION')
 for x in (-.78,.78):
  for y in (-.235,.235):box('End flange vertical',(x,y,.20),(.04,.03,.40),'ALUMION')
  for z in (.02,.38):box('End flange horizontal',(x,0,z),(.04,.48,.04),'ALUMION')
elif target=='SEC-SAS-001':
 box('Airlock floor',(0,0,.05),(2.4,2.2,.10),'LITHON')
 box('Airlock roof',(0,0,2.85),(2.4,2.2,.10),'INOX-D')
 for x in (-1.15,1.15):box('Side partition',(x,0,1.45),(.10,2.2,2.7),'CERAM-X')
 for y in (-1.05,1.05):
  for x in (-.55,.55):box('Transparent door leaf',(x,y,1.45),(1.06,.04,2.65),'VITRION')
elif target=='DEC-MOSAIC-001':
 box('Mosaic mineral backing',(0,0,.8),(2.4,.084,1.6),'LITHON',.004)
 columns,rows=40,26
 dx,dz=2.4/columns,1.6/rows
 vertices=[];faces=[];material_ids=[]
 for i in range(columns):
  for j in range(rows):
   x0=-1.2+i*dx+.0025;x1=-1.2+(i+1)*dx-.0025
   z0=j*dz+.0025;z1=(j+1)*dz-.0025
   first=len(vertices)
   vertices.extend([(x0,-.048,z0),(x1,-.048,z0),(x1,-.048,z1),(x0,-.048,z1)])
   faces.append((first,first+1,first+2,first+3))
   motif=abs(math.sin(i*.27)*12+13-j)<1.2
   material_ids.append(1 if motif else 0 if (i+j)%5 else 2)
 mesh=bpy.data.meshes.new('Joined tessera field');mesh.from_pydata(vertices,[],faces);mesh.update()
 tile_field=bpy.data.objects.new('Modular ceramic mosaic relief',mesh);bpy.context.collection.objects.link(tile_field)
 for material in (M['CERAM-X'],M['BRONZIUM'],M['LITHON']):mesh.materials.append(material)
 for polygon,material_id in zip(mesh.polygons,material_ids):polygon.material_index=material_id
 tile_field['cell_count']=columns*rows;tile_field['construction']='single joined surface mesh with per-face material assignments'
elif target=='BIO-FILTER-001':
 ring('Filter vessel',(0,0,.45),.23,.21,.76,'VITRION')
 for z in (.05,.85):cyl('Filter end cover',(0,0,z),.25,.10,'INOX-D')
 cyl('Visible cartridge',(0,0,.45),.12,.70,'CERAM-X')
elif target=='BIO-PLANT-001':
 import random
 rng=random.Random(44)
 green=bpy.data.materials.new('Botanical leaf provisional');green.use_nodes=True;g=green.node_tree.nodes.get('Principled BSDF');g.inputs['Base Color'].default_value=(.055,.19,.035,1);g.inputs['Roughness'].default_value=.48;M['LEAF']=green
 bark=bpy.data.materials.new('Botanical bark provisional');bark.use_nodes=True;n=bark.node_tree.nodes;l=bark.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.18,.09,.04,1);bs.inputs['Roughness'].default_value=.85;noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=38;bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.003;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],bs.inputs['Normal']);M['BARK']=bark
 def branch(points,radii):
  N=32;v=[];faces=[]
  for i,(p,r) in enumerate(zip(points,radii)):
   p=Vector(p);d=Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)]);q=d.to_track_quat('Z','Y')
   v.extend(tuple(p+q@Vector((r*math.cos(math.tau*j/N),r*math.sin(math.tau*j/N),0))) for j in range(N))
  for k in range(len(points)-1):
   for j in range(N):faces.append((k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j))
  faces.extend([tuple(reversed(range(N))),tuple((len(points)-1)*N+j for j in range(N))])
  d=bpy.data.meshes.new('Tapered branch');d.from_pydata(v,[],faces);d.update();o=bpy.data.objects.new('Tapered branch',d);bpy.context.collection.objects.link(o);d.materials.append(bark)
  for face in d.polygons:face.use_smooth=len(face.vertices)==4
 trunk=[(0,0,0),(.05,-.03,.45),(-.035,.035,.92),(.025,.01,1.35),(-.035,.06,1.85),(0,0,2.25)]
 branch(trunk,[.09,.075,.062,.047,.025,.008])
 for k in range(24):
  a=k*2.399963+rng.uniform(-.35,.35);z=1.05+k*.047;rad=.42+.14*math.sin(math.pi*k/24)
  root=(.015,0,z);mid=(.48*rad*math.cos(a),.48*rad*math.sin(a),z+.19);tip=(rad*math.cos(a),rad*math.sin(a),z+.42)
  branch([root,mid,tip],[.024,.016,.006])
  for j in range(5):
   aa=a+(j-2)*.48;end=(tip[0]+.13*math.cos(aa),tip[1]+.13*math.sin(aa),min(2.69,tip[2]+rng.uniform(.10,.18)))
   branch([tip,tuple(Vector(tip).lerp(Vector(end),.55)+Vector((0,0,.025))),end],[.006,.004,.0015])
   for i in range(14):
    t=rng.random();p=Vector(tip).lerp(Vector(end),t);ang=rng.uniform(0,math.tau);p+=Vector((.06*math.cos(ang),.06*math.sin(ang),rng.uniform(-.05,.05)))
    L=rng.uniform(.075,.12);W=L*.42;v=[];faces=[]
    for h in range(9):
     u=h/8;w=W*.5*math.sin(math.pi*u)
     for c in (-1,0,1):v.append(((u-.5)*L,c*w,.012*math.sin(math.pi*u)*(1-.55*abs(c))))
    for h in range(8):
     for c in range(2):faces.append((h*3+c,h*3+c+1,(h+1)*3+c+1,(h+1)*3+c))
    d=bpy.data.meshes.new('Curved leaf');d.from_pydata(v,[],faces);d.update();o=bpy.data.objects.new('Curved leaf',d);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(rng.uniform(-.8,.8),rng.uniform(-.6,.6),ang);d.materials.append(green)
elif target=='AET-CORE-001':
 # Abstract fictional sculpture, not a physical energy mechanism.
 for z in (.2,5.8):ring('Decorative stationary crown',(0,0,z),1.6,1.18,.4,'INOX-D')
 for i in range(8):
  a=math.tau*i/8;box('Architectural support',(1.42*math.cos(a),1.42*math.sin(a),3),(.16,.16,5.6),'CERAM-X')
 cyl('Abstract optical core',(0,0,3),.75,4.6,'VITRION')
 # Abstract luminous sculpture only, no physical energy mechanism.
 optical=canonical_material('CSE-VITRION');p=optical.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(.02,.37,.52,1);p.inputs['Emission Strength'].default_value=.65;M['OPTICAL']=optical
 for z in (1.2,2.4,3.6,4.8):
  ring('Decorative spectral halo',(0,0,z),.94,.91,.025,'OPTICAL')
 for j in range(8):
  a=math.tau*j/8
  # Sculpted architectural panels on the external stationary frame, ornamental only.
  for z,r,w in [(1.0,1.42,.22),(2.0,1.36,.18),(3.0,1.32,.15),(4.0,1.36,.18),(5.0,1.42,.22)]:
   o=box('Decorative profiled ceramic shell',(r*math.cos(a),r*math.sin(a),z),(.12,w,.92),'CERAM-X',.04);o.rotation_euler.z=a
elif target=='AET-CONV-001':
 box('Decorative converter plinth',(0,0,.1),(2.2,1.5,.2),'INOX-D')
 for x in (-.95,.95):box('Independent side frame',(x,0,1.3),(.25,1.35,2.2),'CERAM-X')
 for z in (.35,2.4):box('Decorative enclosure crown',(0,0,z),(2.1,1.4,.4),'BRONZIUM')
 box('Abstract optical window',(0,-.65,1.35),(1.65,.04,1.55),'VITRION')
 for i in range(7):
  box('Decorative ceramic relief',(-.72+i*.24,.12,1.35),(.16,.18,1.55),'CERAM-X',.035)
 for x in (-.96,.96):
  for z in (.6,2.1):box('Independent bronze trim',(x,-.69,z),(.08,.025,.24),'BRONZIUM')
else:raise ValueError(target)
scene=bpy.context.scene
if target=='BIO-PLANT-001':
 for prefix in ('Tapered branch','Curved leaf'):
  group=[obj for obj in scene.objects if obj.type=='MESH' and obj.name.startswith(prefix)]
  if len(group)>1:
   bpy.ops.object.select_all(action='DESELECT')
   for obj in group:obj.select_set(True)
   bpy.context.view_layer.objects.active=group[0]
   bpy.ops.object.join()
   group[0].name=prefix+' joined'
envelope_correction=fit_scene_to_nominal(rec,ports,bpy)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();parts=[];coords=[]
for o in scene.objects:
 if o.type not in ('MESH','CURVE','FONT') or o.get('visual_only'):continue
 ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();vs=[ev.matrix_world@v.co for v in me.vertices]
 assert vs and all(math.isfinite(x) for v in vs for x in v)
 coords+=vs;parts.append({'name':o.name,'triangles':len(me.loop_triangles),'materials':[m.name for m in o.data.materials]});ev.to_mesh_clear()
lo=Vector([min(v[i] for v in coords) for i in range(3)]);hi=Vector([max(v[i] for v in coords) for i in range(3)]);center=(lo+hi)/2;extent=max(hi-lo)
report={**rec,'revision':'R4','status':'RENDERED_UNREVIEWED','actualBoundsM':[list(lo),list(hi)],'actualSizeMm':list((hi-lo)*1000),'envelopeCorrection':envelope_correction,'ports':ports,'parts':parts,'triangles':sum(p['triangles'] for p in parts),'bom':dict(Counter(p['name'].split('.')[0] for p in parts)),'validationEvidence':['finite evaluated vertices','catalog envelope measured','evaluated triangle inventory'],'limitations':'Visual prototype only. Envelope corrections over 1% are deferred and reported for design review; interfaces, mating, function, tolerances and collisions remain unvalidated. Not STEP/CAD or production drawings.'}
(out/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
# Nominal vs measured dimension sheet, not a manufacturing drawing.
dim=report['actualSizeMm'];esc=html.escape
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="700"><rect width="1000" height="700" fill="white"/><g font-family="sans-serif" fill="#17283c"><text x="40" y="50" font-size="26">'+esc(target+' / '+rec['name'])+'</text><text x="40" y="90" font-size="17">Measured envelope — visual prototype — mm</text>'
for j,(a,b) in enumerate(((0,2),(0,1),(1,2))):
 scale=240/max(dim[a],dim[b]);w=dim[a]*scale;h=dim[b]*scale;x=50+j*320;y=170
 svg+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#17283c" stroke-width="2"/><text x="{x}" y="{y+h+25}" font-size="16">{dim[a]:.1f} x {dim[b]:.1f}</text>'
svg+='<text x="40" y="640" font-size="16">Bounding envelopes only; detailed sections and mating tolerances pending.</text></g></svg>'
(out/'envelopes.svg').write_text(svg)
scene.render.engine='CYCLES';scene.cycles.samples=256;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.02;scene.cycles.use_denoising=False
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100;scene.world.color=(.10,.10,.10)
for pos,power,size in [((3,-4,5),1100,4),((-4,1,3),750,3),((1,4,2),550,3)]:
 d=bpy.data.lights.new('Studio light','AREA');d.energy=power*extent**2;d.size=size*extent;o=bpy.data.objects.new('Studio light',d);scene.collection.objects.link(o);o.location=center+Vector(pos)*extent;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',d);scene.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO'
for j,(name,vec) in enumerate([('hero',(2,-3,2)),('front',(0,-4,0)),('top',(0,0,4))]):
 cam.location=center+Vector(vec)*extent;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=extent*2.25
 if j==0:bpy.ops.wm.save_as_mainfile(filepath=str(out/(target+'.blend')))
 scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
print(target,report['triangles'],flush=True)
