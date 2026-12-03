"""Fictional PHOTON-CAP visual assets only. Decorative beam paths, not optical engineering."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
data=json.loads(Path(__file__).with_name('photon-cap-concept.json').read_text())
def mat(n,c,r=.3,metal=0,trans=0,emit=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
 (p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')).default_value=trans
 (p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 if metal:
  nodes=m.node_tree.nodes;links=m.node_tree.links;tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=350; bump=nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.000003;bump.inputs['Strength'].default_value=.15;links.new(tex.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],p.inputs['Normal'])
 return m
def mesh(n,v,f,m):
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);d.materials.append(m)
 import bmesh
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 return o
def ring(n,prof,m,N=512):
 v=[(r*math.cos(math.tau*i/N),r*math.sin(math.tau*i/N),z) for r,z in prof for i in range(N)]
 f=[(j*N+i,j*N+(i+1)%N,((j+1)%len(prof))*N+(i+1)%N,((j+1)%len(prof))*N+i) for j in range(len(prof)) for i in range(N)]
 o=mesh(n,v,f,m)
 for p in o.data.polygons:p.use_smooth=abs(p.normal.z)<.05
 return o
def rod(n,a,b,r,m,segments=64):
 a,b=Vector(a),Vector(b);d=b-a
 bpy.ops.mesh.primitive_cylinder_add(vertices=segments,radius=r,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.name=n;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return o
def orb(n,p,r,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=r,location=p);o=bpy.context.object;o.name=n;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def label(body,p,size,m):
 c=bpy.data.curves.new(body,'FONT');c.body=body;c.align_x='CENTER';c.size=size;c.extrude=size*.015;o=bpy.data.objects.new(body,c);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(math.pi/2,0,0);c.materials.append(m)
def light(loc,target,power,size,color=(1,1,1)):
 d=bpy.data.lights.new('Studio light','AREA');d.energy=power;d.size=size;d.color=color;o=bpy.data.objects.new('Studio light',d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for rec in data['modules']:
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 H=rec['heightMm']/1000;R=rec['diameterMm']/2000;id=rec['id'];c=tuple(int(rec['displayColor'][i:i+2],16)/255 for i in (1,3,5))
 S=mat('INOX-D satin',(.50,.55,.60),.36,1);B=mat('BRONZIUM',(.49,.27,.11),.33,1);I=mat('CERAM-X ivory',(.80,.76,.66),.34);E=mat('ELASTRON',(.025,.028,.032),.68);G=mat('VITRION clear',(.96,.98,1),.035,0,1);M=mat('Decorative optical facets',(.73,.79,.86),.12,1);L=mat('Spectral '+id,c,.23,0,0,4);W=mat('Resonance nucleus',tuple(.45+.55*x for x in c),.2,0,0,7)
 for z in (0,H*.82):
  t=H*.18
  ring('Machined end enclosure',[(R*.18,z),(R*.18,z+t),(R*.91,z+t),(R*.97,z+t*.85),(R*.97,z+t*.15),(R*.91,z)],S)
  for q in (.16,.82):
   zz=z+t*q;ring('Bronze trim ring',[(R*.94,zz-t*.025),(R*.94,zz+t*.025),(R,zz+t*.025),(R,zz-t*.025)],B)
  for k in range(12):
   a=math.tau*k/12;x,y=R*.78*math.cos(a),R*.78*math.sin(a)
   rod('Captive fastener',(x,y,z+t*.82),(x,y,z+t*.99),R*.023,B,12)
 # Closed transparent tube with open central bore; optical effects inside.
 ring('VITRION chamber',[(R*.83,H*.18),(R*.83,H*.82),(R*.86,H*.82),(R*.86,H*.18)],G)
 for k in range(6):
  a=math.tau*k/6+math.pi/6;x,y=R*.91*math.cos(a),R*.91*math.sin(a)
  rod('Independent frame stay',(x,y,H*.18),(x,y,H*.82),R*.022,B)
 # Decorative zig-zag rays terminate on modeled facets. Not a physical ray solution.
 for k in range(3):
  a=math.tau*k/3+.25;v=Vector((math.cos(a),math.sin(a),0))
  pts=[v*R*.60+Vector((0,0,H*.24)), -v*R*.62+Vector((0,0,H*.40)),Vector((0,0,H*.50)),v*R*.62+Vector((0,0,H*.60)),-v*R*.60+Vector((0,0,H*.76))]
  for j,p in enumerate(pts):
   if j!=2:
    normal=(Vector((0,0,H*.5))-p).normalized()
    rod('Decorative reflector mount',p-normal*R*.025,p,R*.105,M,128)
  for a,b in zip(pts,pts[1:]):rod('Visible artistic spectral beam',a,b,R*.004,L,32)
 orb('Central fictional resonance',(0,0,H*.5),R*.115,W)
 for q in (-.03,0,.03):
  z=H*(.5+q);ring('Resonance halo',[(R*.20,z-.002*H),(R*.20,z+.002*H),(R*.211,z+.002*H),(R*.211,z-.002*H)],L,256)
 # Identification and abstract connection markers are separate assets.
 label('CSE PHOTON-CAP',(0,-R*.98,H*.095),R*.065,I);label(id+'  /  '+str(rec['resonanceWavelengthNm'])+' nm',(0,-R*.98,H*.05),R*.048,I)
 for x in (-R*.32,R*.32):
  rod('Abstract bus terminal',(x,0,H*.91),(x,0,H*.99),R*.095,B)
 scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
 parts=[];lo=[float('inf')]*3;hi=[-float('inf')]*3
 for o in list(scene.objects):
  if o.type not in ('MESH','CURVE','FONT'):continue
  ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
  for v in me.vertices:
   p=o.matrix_world@v.co
   for i in range(3):
    assert math.isfinite(p[i]);lo[i]=min(lo[i],p[i]);hi[i]=max(hi[i],p[i])
  parts.append({'name':o.name,'triangles':len(me.loop_triangles)});ev.to_mesh_clear()
 assert hi[2]-lo[2]<=H+.0005 and max(hi[0]-lo[0],hi[1]-lo[1])<=2*R+.0005
 folder=out/id;folder.mkdir(exist_ok=True)
 report={**rec,'actualBoundsM':[lo,hi],'parts':parts,'triangles':sum(p['triangles'] for p in parts),'status':'UNREVIEWED','limits':'Visual fictional asset; no optical storage or electrical manufacturing specification. Static charge-state preview.'}
 (folder/'report.json').write_text(json.dumps(report,indent=2))
 (folder/'dimensions.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="700" viewBox="0 0 600 700"><rect width="600" height="700" fill="white"/><g fill="none" stroke="#243449" stroke-width="2"><rect x="{300-200*R/H}" y="100" width="{400*R/H}" height="400" rx="8"/><path d="M100 100 V500 M90 100 H110 M90 500 H110 M{300-200*R/H} 550 H{300+200*R/H}"/></g><g font-family="sans-serif" fill="#243449" font-size="18"><text x="30" y="40">CSE PHOTON-CAP {id} — visual envelope</text><text x="20" y="300">{rec["heightMm"]} mm</text><text x="220" y="580">Ø {rec["diameterMm"]} mm</text><text x="30" y="650">Fictional concept — not manufacturing drawing</text></g></svg>')
 scene.render.engine='CYCLES';scene.cycles.samples=256;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.015;scene.cycles.use_denoising=False;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100;scene.world.color=(.10,.10,.10)
 center=Vector((0,0,H*.5))
 for p,power,size in [((2,-3,3),1100,2.5),((-3,-1,2),850,2),((1,3,2),1000,2)]:light(center+Vector(p)*H,center,power*H*H,size*H)
 d=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',d);scene.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO';d.ortho_scale=H*2.05
 for j,(name,vec) in enumerate([('perspective',(1.4,-3,.9)),('front',(0,-4,0))]):
  cam.location=center+Vector(vec)*H;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
  if j==0:bpy.ops.wm.save_as_mainfile(filepath=str(folder/(id+'.blend')))
  scene.render.filepath=str(folder/(name+'.png'));bpy.ops.render.render(write_still=True)
 print(id,report['triangles'],flush=True)
