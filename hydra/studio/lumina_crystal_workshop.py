"""LUMINA-C01: visual sculpture inspired by user reference, fictional suspension."""
import bpy, math, random, json, sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
rng=random.Random(3101)
def material(name,color,rough=.3,metal=0,emit=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 (p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(*color,1);p.inputs['Emission Strength'].default_value=emit
 return m
def mesh(name,v,f,m):
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);d.materials.append(m)
 import bmesh
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 return o
def box(name,p,dim,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);b=o.modifiers.new('Machined edges','BEVEL');b.width=.006;b.segments=8
 for q in o.data.polygons:q.use_smooth=True
 o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def line(name,paths,r,m,parent=None):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4
 for pts in paths:
  s=c.splines.new('POLY');s.points.add(len(pts)-1)
  for p,v in zip(s.points,pts):p.co=(*v,1)
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(m);o.parent=parent;return o
black=material('INOX-D black satin',(.014,.019,.024),.34,.75)
top=material('Black polished VITRION',(.008,.015,.019),.16,.45)
cyan=material('Cyan luminous filament',(.008,.48,.75),.23,0,2.1)
edge=material('Cyan crystal edge',(.015,.65,.90),.22,0,2.4)
glass=material('VITRION cyan optical shell',(.06,.68,.85),.08)
n=glass.node_tree.nodes;l=glass.node_tree.links;p=n.get('Principled BSDF');(p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')).default_value=.82
tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.62;l.new(p.outputs[0],mix.inputs[1]);l.new(tr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
box('Independent black projector pedestal',(0,0,.065),(1.3,.85,.13),black)
box('Polished optical top',(0,0,.135),(1.27,.82,.018),top)
bpy.ops.mesh.primitive_cylinder_add(vertices=192,radius=.13,depth=.008,location=(0,0,.149));o=bpy.context.object;o.name='Recessed luminous projector aperture';o.data.materials.append(cyan)
# R2: an open bronze cradle rises from the pedestal around the four independent crystals.
cradle_posts=[(-.61,0),(.61,0),(0,-.39),(0,.39)]
for i,(x,y) in enumerate(cradle_posts):
 line('R2 pedestal-anchored crystal cradle post %02d'%i,[[(x,y,.145),(x,y,2.13)]],.0055,edge)
for z in (.19,.66,1.22,1.72,2.13):
 rail=[(.61*math.cos(math.tau*j/128),.39*math.sin(math.tau*j/128),z) for j in range(129)]
 line('R2 continuous oval crystal cradle rail', [rail], .0036, black)
# Layout inferred from reference; dimensions in metres are provisional.
layout=[(-.22,.02,1.65,.29,.43),(-.51,.12,.98,.20,.25),(.40,.16,1.25,.24,.34),(.05,-.13,.53,.23,.29)]
for i,(x,y,z,r,h) in enumerate(layout):
 root=bpy.data.objects.new('CRYSTAL-%02d independent animation root'%(i+1),None);bpy.context.collection.objects.link(root);root.location=(x,y,z)
 N=[5,7,6,5][i]
 crystal_ring_count=N
 v=[(r*(1+rng.uniform(-.23,.23))*math.cos(math.tau*j/N),r*.73*(1+rng.uniform(-.13,.13))*math.sin(math.tau*j/N),h*rng.uniform(-.32,.32)) for j in range(N)]
 v += [(r*[.16,-.25,.33,-.18][i],-r*.10,h),(-r*.12,r*.10,-h*[1,.83,1.1,.94][i])]
 faces=[(N,j,(j+1)%N) for j in range(N)]+[(N+1,(j+1)%N,j) for j in range(N)]
 # Subdivide selected facets into asymmetric shallow fractured planes.
 sv=list(v);sf2=[]
 for j,face in enumerate(faces):
  a,b,c=[Vector(v[k]) for k in face]
  if j%3==i%3:sf2.append(face);continue
  p=(a+b+c)/3;normal=(b-a).cross(c-a).normalized()
  p+=normal*(.012*r*math.sin(j*2.7+i))
  idx=len(sv);sv.append(tuple(p));sf2.extend([(face[0],face[1],idx),(face[1],face[2],idx),(face[2],face[0],idx)])
 o=mesh('Asymmetric fractured crystal shell',sv,sf2,glass);o.parent=root
 edges=set()
 for face in faces:
  for a,b in zip(face,face[1:]+face[:1]):edges.add(tuple(sorted((a,b))))
 line('Luminous faceted edges',[[v[a],v[b]] for a,b in sorted(edges)],.0016,edge,root)
 # Curved fracture membranes with coherent branching along their boundaries.
 paths=[];sheets=[];sf=[]
 for j in range(18):
  a,b,c=[Vector(v[k]) for k in rng.choice(faces)]
  def inner():
   u=rng.random();w=rng.random()
   if u+w>1:u,w=1-u,1-w
   return (a*(1-u-w)+b*u+c*w)*rng.uniform(.40,.94)
  A,B,C,D=[inner() for k in range(4)]
  base=len(sheets);N=24;K=12
  for t in range(N+1):
   u=t/N
   for k in range(K+1):
    w=k/K;pt=A.lerp(B,u).lerp(C.lerp(D,u),w)
    # Convex interpolation remains within local cone.
    pt=pt.lerp((a+b+c)*.20,.12*(.5+.5*math.sin(13*u+7*w+j))*math.sin(math.pi*w))
    sheets.append(tuple(pt))
  for t in range(N):
   for k in range(K):
    z=base+t*(K+1)+k;sf.append((z,z+1,z+K+2,z+K+1))
  paths.append([sheets[base+t*(K+1)] for t in range(N+1)])
  paths.append([sheets[base+t*(K+1)+K] for t in range(N+1)])
 local_cyan=cyan.copy();local_cyan.name='Balanced crystal emission '+str(i)
 local_cyan.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=[3.4,2.7,3.0,1.4][i]
 line('Curved luminous fracture boundaries',paths,.0009,local_cyan,root)
 veil=material('Organic luminous fracture membrane '+str(i),(.005,.42,.55),.40,0,[2.8,2.2,2.5,1.0][i])
 n=veil.node_tree.nodes;l=veil.node_tree.links;p=n.get('Principled BSDF');tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader')
 tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7;noise.inputs['Detail'].default_value=5;l.new(tc.outputs['Generated'],noise.inputs['Vector'])
 ramp=n.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=.55;ramp.inputs['To Max'].default_value=.97;l.new(noise.outputs['Fac'],ramp.inputs['Value']);l.new(ramp.outputs[0],mx.inputs[0]);l.new(p.outputs[0],mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n.get('Material Output').inputs[0])
 o=mesh('Organic fracture membranes',sheets,sf,veil);o.parent=root
 root.rotation_euler=(.08*i,.12*(-1)**i,.22*i);root.keyframe_insert(data_path='rotation_euler',frame=1);root.rotation_euler.z+=math.radians(12 if i%2 else -9);root.keyframe_insert(data_path='rotation_euler',frame=241)
 # A retaining hoop follows the lower third of each crystal; a fine tether reaches the outer cradle.
 scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
 lower_z=v[crystal_ring_count+1][2];collar_z=lower_z+h*.26;collar_radius=r*.42
 collar=[(collar_radius*math.cos(math.tau*j/64),collar_radius*math.sin(math.tau*j/64),collar_z) for j in range(65)]
 line('R2 crystal retaining hoop %02d'%(i+1),[collar],.0045,edge,root)
 contact=root.matrix_world@Vector((0,0,collar_z))
 post=min(cradle_posts,key=lambda p:(p[0]-contact.x)**2+(p[1]-contact.y)**2)
 direction=Vector((post[0]-contact.x,post[1]-contact.y,0)).normalized()
 tip=contact+direction*collar_radius*1.04
 line('R2 pedestal-to-crystal support tether %02d'%(i+1),[[(post[0],post[1],contact.z),tuple(tip)]],.0032,black)
scene=bpy.context.scene;scene.frame_set(1);scene.frame_end=241
# Genuine evaluated mesh inventory, excluding studio.
dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update();parts=[]
for o in scene.objects:
 if o.type not in ('MESH','CURVE'):continue
 ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();assert len(m.vertices)>0 and all(math.isfinite(c) for v in m.vertices for c in v.co);parts.append({'name':o.name,'triangles':len(m.loop_triangles)});ev.to_mesh_clear()
(out/'report.json').write_text(json.dumps({'id':'CSE-LUMINA-C01','revision':'R5','status':'UNREVIEWED','crystals':4,'layoutM':layout,'pedestalM':[1.3,.85,.144],'supportFrameM':{'width':1.22,'depth':.78,'height':2.13,'tethers':4},'parts':parts,'triangles':sum(p['triangles'] for p in parts),'limits':'Provisional dimensions; open visual cradle and tethers are illustrative supports; no mechanical contact validation or visual acceptance yet; procedural material and line art.'},indent=2))
ground=material('Studio dark floor',(.075,.085,.09),.28)
box('Studio ground',(0,0,-.045),(12,12,.08),ground)
def area(name,p,t,power,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area('Soft key',(2,-3,4),(0,0,1),220,3,(.72,.87,1));area('Cyan reflected light',(0,0,.22),(0,0,1.3),35,.4,(.04,.7,1))
scene.world.color=(.025,.025,.025)
scene.render.engine='CYCLES';scene.cycles.samples=384;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.015;scene.cycles.use_denoising=False
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.use_nodes=True;n=scene.node_tree.nodes;l=scene.node_tree.links;n.clear();rl=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.threshold=1.5;g.size=7;c=n.new('CompositorNodeComposite');l.new(rl.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],c.inputs['Image'])
d=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',d);bpy.context.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO'
for j,(name,eye,target,scale) in enumerate([('hero',(2,-5,2.4),(0,0,1.0),3.7),('front',(0,-5,1.1),(0,0,1.05),3.7),('detail',(1,-4,2.3),(-.1,0,1.4),2.2)]):
 cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=scale
 if j==0:bpy.ops.wm.save_as_mainfile(filepath=str(out/'CSE-LUMINA-C01.blend'))
 scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
