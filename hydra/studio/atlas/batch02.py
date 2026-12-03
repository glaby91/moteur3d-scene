"""Atlas batch 01: independent visual masters, provisional dimensions, not certified CAD."""
import bpy, math, sys, json, html
from pathlib import Path
from mathutils import Vector
from collections import Counter
sys.path.insert(0,str(Path(__file__).parent.parent))
from cse_materials_r6 import canonical_material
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
 cyl('Pedestal',(0,0,.25),.055,.44,'INOX-D')
 for i in range(5):
  a=math.tau*i/5;o=box('Radial leg',(.14*math.cos(a),.14*math.sin(a),.06),(.30,.045,.06),'INOX-D');o.rotation_euler.z=a
 box('Seat',(0,0,.49),(.55,.53,.10),'ELASTRON',.04)
 box('Backrest',(0,.22,.85),(.53,.10,.50),'CERAM-X',.04)
 for x in (-.29,.29):box('Armrest',(x,0,.72),(.07,.38,.07),'ELASTRON')
 # Sculpted curved back with upholstered padding and support columns.
 for x in (-.22,.22):
  box('Back support',(x,.23,.64),(.035,.05,.31),'INOX-D')
  box('Arm support',(x*1.3,0,.59),(.035,.045,.20),'BRONZIUM')
 for i in range(7):
  x=(i-3)*.07;box('Back upholstery channel',(x,.157+.035*(x/.21)**2,.85),(.067,.07,.45),'ELASTRON',.025)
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
 box('Mosaic support',(0,0,.8),(2.4,.07,1.6),'LITHON')
 for i in range(40):
  for j in range(26):
   mat='BRONZIUM' if abs(math.sin(i*.27)*12+13-j)<1.2 else 'CERAM-X' if (i+j)%5 else 'LITHON'
   box('Individual tessera',(-1.17+i*.06,-.04,.03+j*.06),(.057,.014,.057),mat,.001)
elif target=='BIO-FILTER-001':
 ring('Filter vessel',(0,0,.45),.23,.21,.76,'VITRION')
 for z in (.05,.85):cyl('Filter end cover',(0,0,z),.25,.10,'INOX-D')
 cyl('Visible cartridge',(0,0,.45),.12,.70,'CERAM-X')
elif target=='BIO-PLANT-001':
 # Original stylized botanical proxy, separate leaf meshes; material canon extension pending.
 green=bpy.data.materials.new('Botanical leaf provisional');green.diffuse_color=(.04,.24,.065,1);M['LEAF']=green
 bark=bpy.data.materials.new('Botanical bark provisional');bark.diffuse_color=(.19,.095,.045,1);M['BARK']=bark
 cyl('Trunk',(0,0,.9),.085,1.8,'BARK')
 import random
 rng=random.Random(44)
 def twig(a,b,r):
  delta=Vector(b)-Vector(a);o=cyl('Tapered woody branch',(Vector(a)+Vector(b))/2,r,delta.length,'BARK',segments=32);o.rotation_euler=delta.to_track_quat('Z','Y').to_euler()
 for k in range(18):
  a=k*2.399963;z=1.15+.065*k;root=(0,0,min(z,1.76));tip=(.55*math.cos(a),.55*math.sin(a),z+.35)
  twig(root,tip,.023)
  for q in range(4):
   aa=a+(q-1.5)*.52;end=(tip[0]+.14*math.cos(aa),tip[1]+.14*math.sin(aa),tip[2]+.12)
   twig(tip,end,.008)
   for i in range(12):
    t=rng.random();p=Vector(tip).lerp(Vector(end),t);ang=rng.uniform(0,math.tau);p+=Vector((.075*math.cos(ang),.075*math.sin(ang),rng.uniform(-.05,.05)))
    # Curved elliptical leaf, separate mesh with midrib and camber.
    L=rng.uniform(.075,.125);W=L*.42;v=[(-L/2,0,0),(0,-W/2,0),(L/2,0,0),(0,W/2,0),(0,0,.012)]
    d=bpy.data.meshes.new('Leaf blade');d.from_pydata(v,[],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]);d.update();o=bpy.data.objects.new('Leaf blade',d);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(rng.uniform(-.6,.6),rng.uniform(-.5,.5),ang);d.materials.append(green)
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
scene=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();parts=[];coords=[]
for o in scene.objects:
 if o.type not in ('MESH','CURVE','FONT') or o.get('visual_only'):continue
 ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();vs=[ev.matrix_world@v.co for v in me.vertices]
 assert vs and all(math.isfinite(x) for v in vs for x in v)
 coords+=vs;parts.append({'name':o.name,'triangles':len(me.loop_triangles),'materials':[m.name for m in o.data.materials]});ev.to_mesh_clear()
lo=Vector([min(v[i] for v in coords) for i in range(3)]);hi=Vector([max(v[i] for v in coords) for i in range(3)]);center=(lo+hi)/2;extent=max(hi-lo)
report={**rec,'revision':'R2','status':'UNREVIEWED_VISUAL_PROTOTYPE','actualBoundsM':[list(lo),list(hi)],'actualSizeMm':list((hi-lo)*1000),'ports':ports,'parts':parts,'triangles':sum(p['triangles'] for p in parts),'bom':dict(Counter(p['name'].split('.')[0] for p in parts)),'validationEvidence':['finite evaluated vertices','triangle inventory'],'limitations':'No verified pressure/electrical ratings, collision or port mating test; some geometry decorative and some interfaces not modeled; not STEP/CAD or production drawings.'}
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
