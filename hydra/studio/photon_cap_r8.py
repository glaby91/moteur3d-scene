"""PHOTON-CAP R8 PC-01 visual master. Fictional optical effect, not real energy-storage engineering."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]);out.mkdir(parents=True,exist_ok=True)
spec=json.loads(Path(__file__).with_name('photon-cap-concept.json').read_text())
def mat(name,c,r=.35,metal=0,trans=0,emit=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
 (p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')).default_value=trans
 (p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 return m
def mesh(name,v,f,m):
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m)
 import bmesh
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 return o
def ring(name,r0,r1,z0,z1,m,n=512):
 profile=[(r0,z0),(r1-.002,z0),(r1,z0+.002),(r1,z1-.002),(r1-.002,z1),(r0,z1)]
 v=[(r*math.cos(math.tau*i/n),r*math.sin(math.tau*i/n),z) for r,z in profile for i in range(n)]
 f=[(j*n+i,j*n+(i+1)%n,((j+1)%len(profile))*n+(i+1)%n,((j+1)%len(profile))*n+i) for j in range(len(profile)) for i in range(n)]
 o=mesh(name,v,f,m)
 for p in o.data.polygons:p.use_smooth=abs(p.normal.z)<.01
 return o
def box(name,p,dim,m,bevel=.004):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 b=o.modifiers.new('Machined edges','BEVEL');b.width=min(bevel,min(dim)*.2);b.segments=10
 for q in o.data.polygons:q.use_smooth=True
 o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def cyl(name,p,r,h,m,n=128):
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=p);o=bpy.context.object;o.name=name;o.data.materials.append(m)
 for q in o.data.polygons:q.use_smooth=len(q.vertices)==4
 return o
def line(name,pts,r,m):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=5;c.use_fill_caps=True
 s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,v in zip(s.points,pts):p.co=(*v,1)
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(m);return o
def text(name,body,p,size,m):
 c=bpy.data.curves.new(name,'FONT');c.body=body;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=0
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler.x=math.pi/2;c.materials.append(m);return o
def srgb(h):
 a=[int(h[i:i+2],16)/255 for i in (1,3,5)];return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a)
def light(name,p,target,power,size,color=(1,1,1)):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for rec in spec['modules']:
 if len(args)>1 and rec['id']!=args[1]:continue
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 H=rec['heightMm']/1000;R=rec['diameterMm']/2000;col=srgb(rec['displayColor']);k=R/.5
 if rec['id']=='PC-01':col=(.85,.004,.001)
 S=mat('CSE INOX-D satin',(.49,.54,.58),.38,1);B=mat('CSE BRONZIUM',(.48,.27,.11),.38,1);I=mat('CSE CERAM-X',(.83,.77,.65),.31);E=mat('CSE ELASTRON',(.018,.021,.024),.68);G=mat('CSE VITRION',(.97,.99,1),.025,0,1);L=mat('CSE LITHON',(.39,.36,.30),.72)
 beam=mat('Spectral guide '+str(rec['resonanceWavelengthNm']),col,.2,emit=2.2);halo=mat('Holographic glyphs',col,.35,emit=1.6)
 # Artistic transparent shell: deliberately reduces reflection for readability.
 n=G.node_tree.nodes;l=G.node_tree.links;p=n.get('Principled BSDF');tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.96;l.new(p.outputs[0],mix.inputs[1]);l.new(tr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
 for m in (S,B,L):
  n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');tc=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1400,1400,180) if m!=L else (35,35,35);l.new(tc.outputs['Object'],v.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;l.new(v.outputs[0],noise.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.000003 if m!=L else .00015;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
 # Dimensions refer to the physical module, holographic annotations are separate.
 cyl('Mineral pedestal',(0,0,.045*H),R,.09*H,L)
 for z0,z1,r,m in [( .09,.13,.98,S),(.13,.15,.94,B),(.23,.27,.98,S),(.73,.77,.98,S),(.85,.87,.94,B),(.87,.94,.98,S),(.94,1,.85,S)]:
  # Sculpted radial profile; recessed service belt exposes independent cassettes.
  N=512
  profile=[(.25*R,z0*H),(.83*r*R,z0*H),(r*R,(z0+.12*(z1-z0))*H),(.86*r*R,(z0+.38*(z1-z0))*H),(.86*r*R,(z0+.62*(z1-z0))*H),(r*R,(z0+.88*(z1-z0))*H),(.83*r*R,z1*H),(.25*R,z1*H)]
  v=[(rr*math.cos(math.tau*j/N),rr*math.sin(math.tau*j/N),zz) for rr,zz in profile for j in range(N)]
  faces=[(q*N+j,q*N+(j+1)%N,((q+1)%len(profile))*N+(j+1)%N,((q+1)%len(profile))*N+j) for q in range(len(profile)) for j in range(N)]
  o=mesh('Reprofiled machined crown',v,faces,m)
  for p in o.data.polygons:p.use_smooth=abs(p.normal.z)<.1
 # Visible stepped machining and removable service sectors, rather than flat collars.
 for z in (.108,.252,.748,.901):
  for j in range(12):
   a=math.tau*j/12
   o=box('Recessed service cassette',(.902*R*math.cos(a),.902*R*math.sin(a),z*H),(.085*R,.19*R,.018*H),E,.002*k);o.rotation_euler.z=a
   for sign in (-1,1):
    p=Vector((.96*R*math.cos(a),.96*R*math.sin(a),z*H))+Vector((-math.sin(a),math.cos(a),0))*sign*.054*R
    o=box('Cassette bronze retaining strip',p,(.021*R,.018*R,.016*H),B,.001*k);o.rotation_euler.z=a
 for z in (.118,.245,.755,.923):
  ring('Fine bronze machining reveal',.90*R,.982*R,z*H,(z+.0018)*H,B)
 # Exposed radial machined reliefs on the upper shoulder, within nominal envelope.
 for j in range(16):
  a=math.tau*j/16
  o=box('Raised radial crown rib',(.79*R*math.cos(a),.79*R*math.sin(a),.973*H),(.26*R,.060*R,.022*H),B,.002*k);o.rotation_euler.z=a
  o=box('Dark radial inspection inset',(.72*R*math.cos(a+.10),.72*R*math.sin(a+.10),.997*H),(.21*R,.035*R,.004*H),E,.0006*k);o.rotation_euler.z=a+.10
 # Independent machined collars and gasket seams.
 for z in (.092,.127,.235,.265,.735,.765,.873,.935):
  ring('Machined edge band',.93*R,.992*R,z*H,(z+.003)*H,S)
 for z in (.148,.228,.772,.848):
  ring('Elastomer sealing lip',.77*R,.89*R,z*H,(z+.004)*H,E)
 for bottom in (.15,.77):
  for j in range(4):
   z=(bottom+.01+j*.018)*H;ring('Ceramic insulation rib',.32*R,.82*R,z,z+.012*H,I)
 ring('Transparent optical envelope',.82*R,.85*R,.27*H,.73*H,G)
 for j in range(16):
  a=math.tau*j/16
  for z in (.105,.89):
   x=.91*R*math.cos(a);y=.91*R*math.sin(a)
   cyl('Captive crown bolt',(x,y,z*H),.023*R,.012*H,B,6)
 for j in range(8):
  a=math.tau*j/8;x=.91*R*math.cos(a);y=.91*R*math.sin(a)
  cyl('Tie rod',(x,y,.50*H),.014*R,.55*H,S,64)
  for z in (.25,.75,.91):cyl('Independent hex fastener',(x,y,z*H),.034*R,.012*H,B,6)
 # Stylized optical facets and visible straight-line rebounds: not ray-optics design.
 pts=[]
 for j in range(8):
  a=math.tau*j/8+.15;z=H*(.31 if j%2==0 else .69)
  p=Vector((.65*R*math.cos(a),.65*R*math.sin(a),z));pts.append(p)
  o=box('Decorative optical facet',p,(.38*R,.27*R,.065*R),S,.003*k)
  # Faceted triangular reflective insert on each artistic mirror.
  facet=mesh('Polished triangular mirror insert',[(-.17*R,-.105*R,.034*R),(.17*R,-.105*R,.034*R),(0,.12*R,.045*R)],[(0,1,2)],B)
  facet.parent=o
  for sign in (-1,1):
   bracket=box('Mirror support shoe',(0,0,0),(.055*R,.19*R,.045*R),B,.001*k);bracket.parent=o;bracket.location=(sign*.15*R,0,-.045*R)
  o.rotation_euler=(Vector((0,0,.5*H))-p).to_track_quat('Z','Y').to_euler()
 center=(0,0,.5*H)
 for j in range(4):
  line('Visible fictional beam rebound '+str(j),[pts[j],pts[j+4],center,pts[(j+1)%8]],.006*R,beam)
 for j in range(5):
  radius=R*(.09+j*.043);coords=[(radius*math.cos(math.tau*i/128),radius*math.sin(math.tau*i/128),.5*H) for i in range(129)]
  o=line('Central resonance ring',coords,.004*R,beam)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.065*R,location=center);bpy.context.object.name='Fictional resonance focus';bpy.context.object.data.materials.append(beam)
 # Routed decorative auxiliary connections within nominal cylindrical envelope.
 for sign in (-1,1):
  x=sign*.63*R;y=.55*R
  line('Auxiliary return conduit',[(x,y,.12*H),(x,y,.18*H),(x,y,.80*H),(x,y,.87*H),(x*.6,y,.89*H)],.035*R,B)
  for z in (.18,.42,.66,.80):
   box('Conduit retaining bracket',(x,y,z*H),(.12*R,.10*R,.025*H),S,.002)
 # Separate visible auxiliary service fittings (fictional equipment interfaces).
 for sign in (-1,1):
  x=sign*.63*R;y=.55*R
  for z in (.18,.80):
   fitting=ring('Auxiliary union collar',.034*R,.053*R,z*H-.012*H,z*H+.012*H,S)
   fitting.location.x=x;fitting.location.y=y
 # R9: two inset side-facing service sockets, kept inside the physical crown envelope.
 for a in (-math.pi/2-.45,-math.pi/2+.45):
  direction=Vector((math.cos(a),math.sin(a),0))
  center=Vector((.91*R*math.cos(a),.91*R*math.sin(a),.252*H))
  socket=cyl('R9 fictional service socket body',tuple(center),.046*R,.078*R,S,96)
  socket.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
  face_center=center+direction*.039*R
  face=cyl('R9 service socket ceramic face',tuple(face_center),.027*R,.008*R,E,96)
  face.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
  lip=ring('R9 service socket bronze lip',.029*R,.039*R,-.003*R,.003*R,B,128)
  lip.location=face_center+direction*.0045*R;lip.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
  pin=cyl('R9 service socket central marker',tuple(face_center+direction*.005*R),.008*R,.004*R,beam,64)
  pin.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
 for j in range(2):
  x=(-1 if j==0 else 1)*.34*R
  box('Recessed bus terminal',(x,-.35*R,.115*H),(.16*R,.24*R,.04*H),B)
 for j in range(2):
  x=(-1 if j==0 else 1)*.45*R
  cyl('Holographic projector housing',(x,-.38*R,.955*H),.075*R,.07*H,S)
  cyl('Projector optical aperture',(x,-.38*R,.992*H),.045*R,.012*H,halo)
 # Curved label strips are inset into the front face of the pedestal.
 for j in range(9):
  x=(j-4)*.078*R;y=-math.sqrt((.982*R)**2-x*x)
  o=box('Identification plaque segment',(x,y,.06*H),(.080*R,.014*R,.045*H),E,.001*k)
  o.rotation_euler.z=math.atan2(x,-y)
 text('Identification',rec['id']+' / CSE PHOTON-CAP',(0,-.999*R,.06*H),.033*R,I)
 physical=[o for o in bpy.context.scene.objects if o.type in ('MESH','CURVE','FONT')]
 scene=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();parts=[]
 for o in physical:
  ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();v=[o.matrix_world@p.co for p in me.vertices]
  assert v and all(math.isfinite(x) for p in v for x in p)
  parts.append({'name':o.name,'triangles':len(me.loop_triangles),'boundsM':[[min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]]});ev.to_mesh_clear()
 # Display-only state; normalized values, not real power ratings.
 charge=.72;conf=.985;warp=1+charge*rec['relativeResponseRate']
 holo=[]
 # The translucent annotation plane stays illustrative; R9 brackets attach it to the crown.
 hy=-.42*R;hz=H+.40*R;hw=1.12*R;hh=.38*R
 nmat=mat('Holo transparent field',(.025,.08,.14),.5,emit=.5)
 n=nmat.node_tree.nodes;l=nmat.node_tree.links;p=n.get('Principled BSDF');tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.78;l.new(p.outputs[0],mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n.get('Material Output').inputs[0])
 holo.append(mesh('Mounted holographic field',[(-hw,hy,hz-hh),(hw,hy,hz-hh),(hw,hy,hz+hh),(-hw,hy,hz+hh)],[(0,1,2,3)],nmat))
 # R9 paired crown struts and side rails visibly carry the transparent HUD.
 for sign in (-1,1):
  x=sign*.95*R
  line('R9 HUD crown support strut',[(sign*.82*R,-.12*R,.965*H),(x,hy+.018*R,H+.055*R)],.010*R,B)
  box('R9 HUD side bracket',(x,hy+.018*R,H+.070*R),(.035*R,.028*R,.12*R),S,.004*R)
  cyl('R9 HUD anchor pin',(x,hy+.018*R,H+.014*R),.018*R,.018*R,B,12)
 holo.append(line('Holo outline',[(-hw,hy-.002,hz-hh),(hw,hy-.002,hz-hh),(hw,hy-.002,hz+hh),(-hw,hy-.002,hz+hh),(-hw,hy-.002,hz-hh)],.003*R,halo))
 for i,body in enumerate([rec['id']+'  /  '+str(rec['resonanceWavelengthNm'])+' nm',f'CHARGE {charge*100:.0f} %',f'CONFINEMENT {conf*100:.1f} %',f'INDICE WARP {warp:.3f}',f'CAPACITE REL. {rec["relativeCapacity"]*100:.0f} %']):
  holo.append(text('Hologram '+str(i),body,(-.28*R,hy-.004,H+.65*R-i*.115*R),.083*R,halo))
 for i in range(72):
  a=math.tau*i/72;b=math.tau*(i+1)/72
  if i/72<charge:
   holo.append(line('Charge arc',[(.62*R+.23*R*math.cos(a),hy-.006,hz+.23*R*math.sin(a)),(.62*R+.23*R*math.cos(b),hy-.006,hz+.23*R*math.sin(b))],.012*R,halo))
 for i in range(4):
  x0=-.48*R+i*.25*R
  holo.append(line('Charge segment',[(x0,-.48*R,H+.09*R),(x0+.2*R,-.48*R,H+.09*R)],.006*R,halo))
 for i in range(11):
  x=-.94*R+i*.10*R
  holo.append(line('Holo trend grid tick',[(x,hy-.006,H+.075*R),(x,hy-.006,H+.10*R)],.0018*R,halo))
 holo.append(line('Holo illustrative trend', [(-.94*R+i*.025*R,hy-.008,H+.12*R+.015*R*math.sin(i*.48)) for i in range(41)],.003*R,halo))
 folder=out/rec['id'];folder.mkdir(exist_ok=True)
 report={**rec,'revision':'R9 prototype','status':'UNREVIEWED','parts':parts,'triangles':sum(p['triangles'] for p in parts),'dimensionsScope':'nominal physical envelope; annotations excluded; verify measured bounds before acceptance','interfaces':[{'id':'BUS-A','positionM':[-.34*R,-.35*R,.115*H]},{'id':'BUS-B','positionM':[.34*R,-.35*R,.115*H]}],'displayState':{'charge':charge,'confinement':conf,'warpIndex':warp},'limitations':'decorative optical paths and illustrative data only; R9 service sockets and HUD supports are visual details, not validated cooling or control interfaces; not real optical energy storage or certified hardware'}
 # 100 deterministic automated checks: 20 spatial groups x 5 checks.
 # These are sampled checks, not 100 independent redesign iterations.
 checks=[]
 for j in range(20):
  group=parts[j::20]
  tests=[('nonempty',bool(group)),('positive triangles',all(p['triangles']>0 for p in group)),('finite bounds',all(math.isfinite(x) for p in group for b in p['boundsM'] for x in b)),('ordered bounds',all(all(a<=b for a,b in zip(*p['boundsM'])) for p in group)),('nominal envelope AABB',all(all(abs(x)<=R+.0005 for x in b[:2]) and -.0005<=b[2]<=H+.0005 for p in group for b in p['boundsM']))]
  for name,ok in tests:checks.append({'group':j,'test':name,'passed':ok})
 report['automatedChecks']=checks;report['passedChecks']=sum(c['passed'] for c in checks);report['checkLimitations']='Sampled AABB and mesh report checks only; no collision or visual acceptance.'
 (folder/'report.json').write_text(json.dumps(report,indent=2))
 # Dimensioned vector elevation, derived from the same nominal envelope.
 (folder/'elevation.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="800" viewBox="0 0 600 800"><rect width="600" height="800" fill="white"/><g stroke="#152c42" fill="none" stroke-width="2"><rect x="180" y="100" width="240" height="550"/><rect x="198" y="248.5" width="204" height="253"/><path d="M150 100 H120 V650 H150 M180 690 V710 H420 V690"/></g><g font-family="sans-serif" fill="#152c42" font-size="18"><text x="30" y="55">{rec["id"]} / nominal elevation</text><text x="12" y="375">{rec["heightMm"]} mm</text><text x="245" y="740">{rec["diameterMm"]} mm</text><text x="30" y="775">Concept dimensions — not manufacturing drawing</text></g></svg>')
 scene.render.engine='CYCLES';scene.cycles.samples=512;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.015;scene.cycles.use_denoising=False
 scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
 scene.world.color=(.045,.045,.045)
 scene.use_nodes=True;n=scene.node_tree.nodes;l=scene.node_tree.links;n.clear();rl=n.new('CompositorNodeRLayers');gl=n.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=1.5;gl.size=7;co=n.new('CompositorNodeComposite');l.new(rl.outputs['Image'],gl.inputs['Image']);l.new(gl.outputs['Image'],co.inputs['Image'])
 box('Studio ground',(0,0,-.03*H),(5*H,5*H,.05*H),L)
 light('Key',(2*H,-3*H,3*H),(0,0,H/2),260*H*H,1.8*H);light('Rim',(-2*H,H,2*H),(0,0,H/2),190*H*H,1.4*H)
 d=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',d);bpy.context.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO'
 for name,eye,scale in [('hero',(.7*H,-3*H,1.15*H),2.45*H),('front',(0,-3*H,.65*H),2.35*H),('optical_detail',(H,-2*H,.8*H),1.1*H),('crown_detail',(H,-2*H,2*H),.85*H)]:
  cam.location=eye;cam.rotation_euler=(Vector((0,0,.90*H if name=='crown_detail' else .55*H))-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=scale
  if name=='hero':bpy.ops.wm.save_as_mainfile(filepath=str(folder/(rec['id']+'.blend')))
  scene.render.filepath=str(folder/(name+'.png'));bpy.ops.render.render(write_still=True)
 print(rec['id'],report['triangles'],flush=True)
