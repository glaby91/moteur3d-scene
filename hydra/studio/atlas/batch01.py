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
assert target in catalog['batch01']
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
if target=='ARC-WALL-001':
 box('Mineral backing',(0,.016,2.25),(1.2,.18,4.5),'LITHON')
 box('Rear mounting layer',(0,.094,2.25),(1.2,.024,4.5),'INOX-D',.002)
 for i in range(6):
  z=.375+i*.75;box('Removable ceramic facing',(0,-.106,z),(1.12,.032,.738),'CERAM-X')
  for x in (-.48,.48):box('Bronze inlay',(x,-.128,z),(.010,.012,.70),'BRONZIUM')
  for x in (-.33,.33):box('Shallow ceramic pilaster',(x,-.128,z),(.085,.012,.67),'CERAM-X',.004)
 for x in (-.58,.58):box('Edge fixing rail',(x,-.105,2.25),(.04,.04,4.48),'INOX-D')
 for z in (.25,4.25):
  box('Recessed mineral relief band',(0,-.119,z),(.88,.012,.16),'LITHON',.005)
  for i in range(7):
   box('Relief inlay',((i-3)*.10,-.128,z),(.045,.012,.09),'BRONZIUM',.004)
elif target=='ARC-FLOOR-001':
 box('Honed mineral slab',(0,0,.035),(1.2,1.2,.07),'LITHON')
 for x in (-.565,.565):box('Bronze edge',(x,0,.075),(.02,1.15,.01),'BRONZIUM',.001)
 for y in (-.565,.565):box('Bronze edge',(0,y,.075),(1.11,.02,.01),'BRONZIUM',.001)
elif target=='ARC-DOOR-001':
 for x in (-.76,.76):box('Fixed jamb',(x,0,1.3),(.08,.24,2.6),'INOX-D')
 box('Header',(0,0,2.55),(1.44,.24,.1),'BRONZIUM')
 for x in (-.36,.36):
  for xx in (x-.32,x+.32):box('Leaf stile',(xx,0,1.24),(.06,.07,2.44),'INOX-D')
  for z in (.07,2.41):box('Leaf rail',(x,0,z),(.64,.07,.07),'BRONZIUM')
  box('Optical glass leaf',(x,0,1.24),(.59,.025,2.26),'VITRION',.002)
  box('Pull handle',(x*.22,-.065,1.15),(.025,.055,.35),'BRONZIUM')
  for z in (.35,2.1):cyl('Hinge barrel',(math.copysign(.70,x),0,z),.016,.12,'BRONZIUM')
elif target=='CLG-PUMP-001':
 box('Machine base',(0,0,.065),(1.8,.95,.13),'INOX-D')
 cyl('Volute casing',(-.40,0,.58),.37,.32,'INOX-D','X')
 ring('Volute inspection cover',(-.58,0,.58),.35,.17,.055,'BRONZIUM','X')
 cyl('Motor housing',(.39,0,.58),.235,.66,'ALUMION','X')
 for j in range(32):
  a=math.tau*j/32;o=box('Motor cooling fin',(.39,.245*math.cos(a),.58+.245*math.sin(a)),(.50,.045,.018),'ALUMION',.003);o.rotation_euler.x=a-math.pi/2
 cyl('Coupling guard',(-.035,0,.58),.135,.24,'BRONZIUM','X')
 for x in (-.56,.35):
  for y in (-.20,.20):box('Mounting foot',(x,y,.185),(.22,.15,.11),'INOX-D')
 ring('Suction neck',(-.75,0,.58),.157,.145,.22,'INOX-D','X');flange('Suction flange',(-.87,0,.58))
 ring('Discharge neck',(-.40,0,1.04),.157,.145,.30,'INOX-D');flange('Discharge flange',(-.40,0,1.225),'Z')
 port('IN',[-.89,0,.58],[-1,0,0]);port('OUT',[-.40,0,1.245],[0,0,1])
elif target=='CLG-VALVE-001':
 ring('Hollow visual valve body',(0,0,.25),.19,.145,.52,'INOX-D','X')
 for x in (-.30,.30):flange('Pipe flange',(x,0,.25))
 box('Bonnet',(0,0,.44),(.27,.26,.13),'INOX-D')
 cyl('Stem',(0,0,.6425),.027,.325,'BRONZIUM')
 ring('Handwheel rim',(0,0,.8325),.25,.218,.035,'BRONZIUM')
 for a in range(4):
  o=box('Handwheel spoke',(0,0,.8325),(.436,.025,.025),'BRONZIUM');o.rotation_euler.z=a*math.pi/4
 port('A',[-.32,0,.25],[-1,0,0]);port('B',[.32,0,.25],[1,0,0])
elif target=='CLG-TANK-001':
 ring('Open-ended vessel shell',(0,0,1.25),.88,.85,1.88,'INOX-D')
 for z in (.30,2.20):cyl('Independent vessel end cover',(0,0,z),.89,.08,'INOX-D')
 for x in (-.55,.55):
  for y in (-.48,.48):box('Vessel support foot',(x,y,.15),(.18,.18,.30),'INOX-D')
 for z in (.40,2.10):ring('External reinforcement',(0,0,z),.90,.87,.045,'BRONZIUM')
 ring('Inspection neck',(0,0,2.29),.28,.24,.12,'INOX-D');cyl('Inspection cover',(0,0,2.375),.31,.05,'BRONZIUM')
 for z in (.55,1.95):
  ring('Nozzle collar',(0,-.84,z),.16,.145,.10,'INOX-D','Y')
  port('LOW' if z<1 else 'HIGH',[0,-.89,z],[0,-1,0])
elif target=='CLG-HX-001':
 box('Top lifting beam',(0,0,1.75),(1.04,.80,.10),'INOX-D')
 box('Base frame',(0,0,.07),(1.2,.85,.14),'INOX-D')
 for j in range(32):box('Independent exchanger plate',(0,-.31+j*.02,.91),(.86,.012,1.36),'INOX-D',.006)
 for y in (-.36,.36):
  box('Pressure frame',(0,y,.91),(1.04,.07,1.58),'ALUMION')
  for x in (-.44,.44):
   for z in (.27,1.55):cyl('Tie rod',(x,0,z),.019,.80,'INOX-D','Y')
 for x in (-.25,.25):
  for z in (.48,1.34):
   ring('Visual nozzle',(x,-.405,z),.12,.095,.04,'BRONZIUM','Y')
   port('P'+str(len(ports)+1),[x,-.425,z],[0,-1,0],diam=.19)
elif target=='PWR-CAB-001':
 box('Cabinet plinth',(0,0,.075),(1,.60,.15),'INOX-D')
 box('Cabinet enclosure',(0,.02,1.13),(.98,.54,1.94),'ALUMION')
 for x in (-.245,.245):
  box('Independent service door',(x,-.267,1.13),(.475,.046,1.92),'CERAM-X')
  box('Door pull',(x+.16,-.294,1.1),(.025,.012,.20),'BRONZIUM')
  for j in range(12):box('Ventilation louvre',(x,-.294,.30+j*.026),(.34,.012,.012),'INOX-D',.002)
 label('Equipment label','CSE / PWR-001',(0,-.293,1.94))
 port('AUX',[0,.29,.2],[0,1,0],'PWR',None)
elif target=='CTL-CONSOLE-001':
 box('Console plinth',(0,0,.07),(1.6,.70,.14),'INOX-D')
 for x in (-.53,.53):box('Sculpted console support',(x,0,.50),(.36,.60,.76),'CERAM-X',.04)
 box('Work surface',(0,0,.91),(1.8,.85,.12),'BRONZIUM',.025)
 o=box('Angled instrumentation deck',(0,.19,1.03154),(1.65,.36,.15),'INOX-D');o.rotation_euler.x=.16
 for x in (-.54,0,.54):
  ring('Projector retainer',(x,.21,1.12),.065,.044,.035,'BRONZIUM')
  cyl('Optical lens',(x,.21,1.13),.042,.016,'VITRION')
 for i in range(10):cyl('Independent control button',(-.62+i*.14,-.25,.987),.021,.025,'CERAM-X')
 # Holographic display independent of physical envelope.
 holo=canonical_material('CSE-VITRION');p=holo.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(.01,.45,.65,1);p.inputs['Emission Strength'].default_value=1.5
 for body,z,size in [('CSE / HYDRA SUPERVISION',1.68,.065),('CLG / ETAT NOMINAL',1.54,.050),('AET / SIMULATION ACTIVE',1.42,.042)]:
  o=label('HOLO',body,(0,.15,z),size);o.data.materials.clear();o.data.materials.append(holo);o['visual_only']=True
 for j in range(17):
  o=box('Holographic chart bar',(-.56+j*.07,.15,1.25),(.043,.002,.025+.018*(1+math.sin(j*.7))),'INOX-D',.0004);o.data.materials.clear();o.data.materials.append(holo);o['visual_only']=True
 label('Console identification','CSE / SUPERVISION',(0,-.427,.88))
 port('DATA',[0,.35,.2],[0,1,0],'CTL',None)
elif target=='BIO-PLANTER-001':
 box('Planter base',(0,0,.075),(1.4,.60,.15),'LITHON',.025)
 for x in (-.675,.675):box('Mineral end wall',(x,0,.375),(.05,.60,.45),'LITHON',.012)
 for y in (-.275,.275):box('Mineral side wall',(0,y,.375),(1.30,.05,.45),'LITHON',.012)
 for y in (-.275,.275):box('Bronze rim',(0,y,.625),(1.4,.05,.05),'BRONZIUM')
 for x in (-.675,.675):box('Bronze end rim',(x,0,.625),(.05,.50,.05),'BRONZIUM')
 box('Illustrative substrate',(0,0,.30),(1.27,.47,.12),'ELASTRON')
 port('DRAIN',[0,0,0],[0,0,-1],'BIO',.025)
elif target=='VENT-GRILLE-001':
 for x in (-.38,.38):box('Grille end frame',(x,0,.2),(.04,.12,.40),'INOX-D')
 for z in (.02,.38):box('Grille cross frame',(0,0,z),(.72,.12,.04),'INOX-D')
 for j in range(12):
  o=box('Independent angled vane',(0,0,.055+j*.026),(.72,.085,.014),'ALUMION',.002);o.rotation_euler.x=.42
elif target=='FUR-TABLE-001':
 # Sculptural twin pedestals, separate mineral worktop and inlaid bronze seam.
 def oval_profile(name,sections,mat,N=192):
  v=[(cx+rx*math.cos(math.tau*j/N),ry*math.sin(math.tau*j/N),z) for cx,rx,ry,z in sections for j in range(N)]
  faces=[(k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j) for k in range(len(sections)-1) for j in range(N)]
  faces.extend([tuple(reversed(range(N))),tuple((len(sections)-1)*N+j for j in range(N))])
  d=bpy.data.meshes.new(name);d.from_pydata(v,[],faces);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(M[mat])
  import bmesh
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
  for p in d.polygons:p.use_smooth=len(p.vertices)==4
  return o
 oval_profile('Sculpted mineral worktop',[(0,.775,.375,.68),(0,.80,.40,.705),(0,.80,.40,.745),(0,.785,.385,.76)],'LITHON')
 oval_profile('Thin satin bronze reveal',[(0,.753,.353,.668),(0,.775,.375,.68)],'BRONZIUM')
 for sign in (-1,1):
  oval_profile('Independent sculpted pedestal',[(sign*(.48-.075*math.sin(math.pi*i/64)),.17+.085*(abs(2*i/64-1)**2),.17+.07*(abs(2*i/64-1)**2),.668*i/64) for i in range(65)],'LITHON')
  oval_profile('Recessed bronze foot',[(sign*.48,.255,.24,0),(sign*.48,.255,.24,.012)],'BRONZIUM')
else:raise ValueError(target)
envelope_correction=fit_scene_to_nominal(rec,ports,bpy)
scene=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();parts=[];coords=[]
for o in scene.objects:
 if o.type not in ('MESH','CURVE','FONT') or o.get('visual_only'):continue
 ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();vs=[ev.matrix_world@v.co for v in me.vertices]
 assert vs and all(math.isfinite(x) for v in vs for x in v)
 coords+=vs;parts.append({'name':o.name,'triangles':len(me.loop_triangles),'materials':[m.name for m in o.data.materials]});ev.to_mesh_clear()
lo=Vector([min(v[i] for v in coords) for i in range(3)]);hi=Vector([max(v[i] for v in coords) for i in range(3)]);center=(lo+hi)/2;extent=max(hi-lo)
report={**rec,'revision':'R5','status':'RENDERED_UNREVIEWED','actualBoundsM':[list(lo),list(hi)],'actualSizeMm':list((hi-lo)*1000),'envelopeCorrection':envelope_correction,'ports':ports,'parts':parts,'triangles':sum(p['triangles'] for p in parts),'bom':dict(Counter(p['name'].split('.')[0] for p in parts)),'validationEvidence':['finite evaluated vertices','catalog envelope measured','evaluated triangle inventory'],'limitations':'Visual prototype only. Envelope corrections over 1% are deferred and reported for design review; interfaces, mating, function, tolerances and collisions remain unvalidated. Not STEP/CAD or production drawings.'}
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
