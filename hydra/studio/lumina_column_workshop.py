"""LUMINA-P01: open photonic architectural light sculpture, fictional suspension."""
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
cyan=material('Cyan luminous filament',(.015,.68,1),.23,0,5)
edge=material('Cyan crystal edge',(.025,.8,1),.22,0,3.8)
glass=material('VITRION cyan optical shell',(.06,.68,.85),.08)
n=glass.node_tree.nodes;l=glass.node_tree.links;p=n.get('Principled BSDF');(p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')).default_value=.82
tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.62;l.new(p.outputs[0],mix.inputs[1]);l.new(tr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
# Open photonic column: visual energy sculpture without enclosing tube.
box('Black optical foundation',(0,0,.045),(.32,.32,.09),black)
box('Polished projector face',(0,0,.096),(.30,.30,.012),top)
def ring(name,r,z,t,m):
 pts=[(r*math.cos(math.tau*j/256),r*math.sin(math.tau*j/256),z) for j in range(257)]
 return line(name,[pts],t,m)
for r in (.055,.105,.138):ring('Concentric optical aperture',r,.105,.002,edge)
# A narrow waist and flared luminous extremities; separate filament objects.
for i in range(24):
 phase=math.tau*i/24
 pts=[]
 for j in range(241):
  t=j/240;z=.11+2.20*t
  r=.034+.058*abs(math.cos(math.pi*t))**1.7+.006*math.sin(t*math.tau*3+phase)
  a=phase+t*math.tau*(.65 if i%2 else -.65)
  pts.append((r*math.cos(a),r*math.sin(a),z))
 line('Independent luminous photonic stream', [pts],.00095 if i%3 else .0016,cyan)
for i in range(7):
 z=.17+i*.345;r=.07+.039*abs(math.cos(math.pi*i/6))
 ring('Floating spectral guide',r,z,.0014,edge)
for i in range(32):
 a=math.tau*i/32
 pts=[]
 for j in range(31):
  t=j/30;r=.13*(1-t)+.043*t;z=.11+.22*t
  pts.append((r*math.cos(a+.4*t),r*math.sin(a+.4*t),z))
 line('Optical launch filament',[pts],.0007,edge)
# Upper floating optical crown is visual-only, not a physical levitation claim.
for r in (.045,.092,.125):ring('Floating upper optical crown',r,2.31,.0018,edge)
layout=[]
scene=bpy.context.scene;scene.frame_set(1);scene.frame_end=241
# Genuine evaluated mesh inventory, excluding studio.
dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update();parts=[]
for o in scene.objects:
 if o.type not in ('MESH','CURVE'):continue
 ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();assert len(m.vertices)>0 and all(math.isfinite(c) for v in m.vertices for c in v.co);parts.append({'name':o.name,'triangles':len(m.loop_triangles)});ev.to_mesh_clear()
(out/'report.json').write_text(json.dumps({'id':'CSE-LUMINA-P01','revision':'R1','status':'UNREVIEWED','streams':24,'heightM':2.312,'pedestalM':[.32,.32,.102],'parts':parts,'triangles':sum(p['triangles'] for p in parts),'limits':'Provisional dimensions; fictional suspension; no collision or visual acceptance yet; procedural material and line art.'},indent=2))
ground=material('Studio dark floor',(.075,.085,.09),.28)
box('Studio ground',(0,0,-.045),(12,12,.08),ground)
def area(name,p,t,power,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
area('Soft key',(2,-3,4),(0,0,1),220,3,(.72,.87,1));area('Cyan reflected light',(0,0,.22),(0,0,1.3),35,.4,(.04,.7,1))
scene.world.color=(.025,.025,.025)
scene.render.engine='CYCLES';scene.cycles.samples=256;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.015;scene.cycles.use_denoising=False
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.use_nodes=True;n=scene.node_tree.nodes;l=scene.node_tree.links;n.clear();rl=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.threshold=1.5;g.size=7;c=n.new('CompositorNodeComposite');l.new(rl.outputs['Image'],g.inputs['Image']);l.new(g.outputs['Image'],c.inputs['Image'])
d=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',d);bpy.context.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO'
for j,(name,eye,target,scale) in enumerate([('hero',(2,-5,2.4),(0,0,1.16),4.5),('front',(0,-5,1.16),(0,0,1.16),4.5),('detail',(1,-4,1.1),(0,0,.26),.8)]):
 cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=scale
 if j==0:bpy.ops.wm.save_as_mainfile(filepath=str(out/'CSE-LUMINA-P01.blend'))
 scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
