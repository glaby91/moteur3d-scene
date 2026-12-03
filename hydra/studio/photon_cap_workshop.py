"""PHOTON-CAP R4 visual master. Fictional optical effect, not real energy-storage engineering."""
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
 b=o.modifiers.new('Machined edges','BEVEL');b.width=min(bevel,min(dim)*.2);b.segments=5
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
 S=mat('CSE INOX-D satin',(.49,.54,.58),.38,1);B=mat('CSE BRONZIUM',(.48,.27,.11),.38,1);I=mat('CSE CERAM-X',(.83,.77,.65),.31);E=mat('CSE ELASTRON',(.018,.021,.024),.68);G=mat('CSE VITRION',(.97,.99,1),.025,0,1);L=mat('CSE LITHON',(.39,.36,.30),.72)
 beam=mat('Spectral guide '+str(rec['resonanceWavelengthNm']),col,.2,emit=7);halo=mat('Holographic glyphs',col,.35,emit=2)
 for m in (S,B,L):
  n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');tc=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1400,1400,180) if m!=L else (35,35,35);l.new(tc.outputs['Object'],v.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;l.new(v.outputs[0],noise.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.000003 if m!=L else .00015;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
 # Dimensions refer to the physical module, holographic annotations are separate.
 cyl('Mineral pedestal',(0,0,.045*H),R,.09*H,L)
 for z0,z1,r,m in [( .09,.13,.98,S),(.13,.15,.94,B),(.23,.27,.98,S),(.73,.77,.98,S),(.85,.87,.94,B),(.87,.94,.98,S),(.94,1,.85,S)]:
  ring('Machined crown',.25*R,r*R,z0*H,z1*H,m)
 for bottom in (.15,.77):
  for j in range(4):
   z=(bottom+.01+j*.018)*H;ring('Ceramic insulation rib',.32*R,.82*R,z,z+.012*H,I)
 ring('Transparent optical envelope',.82*R,.85*R,.27*H,.73*H,G)
 for j in range(12):
  a=math.tau*j/12;x=.91*R*math.cos(a);y=.91*R*math.sin(a)
  cyl('Tie rod',(x,y,.50*H),.014*R,.55*H,S,64)
  for z in (.25,.75,.91):cyl('Independent hex fastener',(x,y,z*H),.034*R,.012*H,B,6)
 # Stylized optical facets and visible straight-line rebounds: not ray-optics design.
 pts=[]
 for j in range(8):
  a=math.tau*j/8+.15;z=H*(.31 if j%2==0 else .69)
  p=Vector((.65*R*math.cos(a),.65*R*math.sin(a),z));pts.append(p)
  o=box('Decorative optical facet',p,(.26*R,.17*R,.035*R),S,.003*k)
  o.rotation_euler=(Vector((0,0,.5*H))-p).to_track_quat('Z','Y').to_euler()
 center=(0,0,.5*H)
 for j in range(4):
  line('Visible fictional beam rebound '+str(j),[pts[j],pts[j+4],center,pts[(j+1)%8]],.003*R,beam)
 for j in range(3):
  radius=R*(.12+j*.045);coords=[(radius*math.cos(math.tau*i/128),radius*math.sin(math.tau*i/128),.5*H) for i in range(129)]
  o=line('Central resonance ring',coords,.004*R,beam)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.035*R,location=center);bpy.context.object.name='Fictional resonance focus';bpy.context.object.data.materials.append(beam)
 for j in range(2):
  x=(-1 if j==0 else 1)*.34*R
  box('Recessed bus terminal',(x,-.35*R,.115*H),(.16*R,.24*R,.04*H),B)
 for j in range(2):
  x=(-1 if j==0 else 1)*.45*R
  cyl('Holographic projector housing',(x,-.38*R,.955*H),.075*R,.07*H,S)
  cyl('Projector optical aperture',(x,-.38*R,.992*H),.045*R,.012*H,halo)
 box('Identification plate',(0,-.965*R,.06*H),(.8*R,.035*R,.055*H),E)
 text('Identification',rec['id']+' / CSE PHOTON-CAP',(0,-.985*R,.06*H),.055*R,I)
 physical=[o for o in bpy.context.scene.objects if o.type in ('MESH','CURVE','FONT')]
 scene=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();parts=[]
 for o in physical:
  ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();v=[o.matrix_world@p.co for p in me.vertices]
  assert v and all(math.isfinite(x) for p in v for x in p)
  parts.append({'name':o.name,'triangles':len(me.loop_triangles),'boundsM':[[min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]]});ev.to_mesh_clear()
 # Display-only state; normalized values, not real power ratings.
 charge=.72;conf=.985;warp=1+charge*rec['relativeResponseRate']
 holo=[]
 for i,body in enumerate([rec['id']+'  /  '+str(rec['resonanceWavelengthNm'])+' nm',f'CHARGE {charge*100:.0f} %',f'CONFINEMENT {conf*100:.1f} %',f'INDICE WARP {warp:.3f}',f'CAPACITE REL. {rec["relativeCapacity"]*100:.0f} %']):
  holo.append(text('Hologram '+str(i),body,(0,-.48*R,H+.23*R-i*.075*R),.055*R,halo))
 for i in range(4):
  x0=-.48*R+i*.25*R
  holo.append(line('Charge segment',[(x0,-.48*R,H-.17*R),(x0+.2*R,-.48*R,H-.17*R)],.006*R,halo))
 folder=out/rec['id'];folder.mkdir(exist_ok=True)
 report={**rec,'revision':'R4 prototype','status':'UNREVIEWED','parts':parts,'triangles':sum(p['triangles'] for p in parts),'dimensionsScope':'nominal physical envelope; annotations excluded; verify measured bounds before acceptance','interfaces':[{'id':'BUS-A','positionM':[-.34*R,-.35*R,.115*H]},{'id':'BUS-B','positionM':[.34*R,-.35*R,.115*H]}],'displayState':{'charge':charge,'confinement':conf,'warpIndex':warp},'limitations':'decorative optical paths and illustrative data only; cooling and control connectors not yet modeled; not real optical energy storage or certified hardware'}
 (folder/'report.json').write_text(json.dumps(report,indent=2))
 # Dimensioned vector elevation, derived from the same nominal envelope.
 (folder/'elevation.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="800" viewBox="0 0 600 800"><rect width="600" height="800" fill="white"/><g stroke="#152c42" fill="none" stroke-width="2"><rect x="180" y="100" width="240" height="550"/><rect x="198" y="248.5" width="204" height="253"/><path d="M150 100 H120 V650 H150 M180 690 V710 H420 V690"/></g><g font-family="sans-serif" fill="#152c42" font-size="18"><text x="30" y="55">{rec["id"]} / nominal elevation</text><text x="12" y="375">{rec["heightMm"]} mm</text><text x="245" y="740">{rec["diameterMm"]} mm</text><text x="30" y="775">Concept dimensions — not manufacturing drawing</text></g></svg>')
 scene.render.engine='CYCLES';scene.cycles.samples=256;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.015;scene.cycles.use_denoising=False
 scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
 scene.world.color=(.10,.10,.10)
 box('Studio ground',(0,0,-.03*H),(5*H,5*H,.05*H),L)
 light('Key',(2*H,-3*H,3*H),(0,0,H/2),900*H*H,1.8*H);light('Rim',(-2*H,H,2*H),(0,0,H/2),700*H*H,1.4*H)
 d=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',d);bpy.context.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO'
 for name,eye,scale in [('hero',(1.6*H,-3*H,1.5*H),2.3*H),('front',(0,-3*H,.55*H),2.1*H),('optical_detail',(H,-2*H,.8*H),1.1*H)]:
  cam.location=eye;cam.rotation_euler=(Vector((0,0,.55*H))-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=scale
  if name=='hero':bpy.ops.wm.save_as_mainfile(filepath=str(folder/(rec['id']+'.blend')))
  scene.render.filepath=str(folder/(name+'.png'));bpy.ops.render.render(write_still=True)
 print(rec['id'],report['triangles'],flush=True)
