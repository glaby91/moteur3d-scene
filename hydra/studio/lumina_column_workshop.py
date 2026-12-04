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
bronze=material('BRONZIUM optical bearing',(.46,.26,.12),.34,.88)
cyan=material('Cyan luminous filament',(.008,.48,.75),.23,0,2.1)
edge=material('Cyan crystal edge',(.015,.65,.90),.22,0,2.4)
glass=material('VITRION cyan optical shell',(.06,.68,.85),.08)
n=glass.node_tree.nodes;l=glass.node_tree.links;p=n.get('Principled BSDF');(p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')).default_value=.82
tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.62;l.new(p.outputs[0],mix.inputs[1]);l.new(tr.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
# Open photonic column: visual energy sculpture without enclosing tube.
box('Black optical foundation',(0,0,.055),(.44,.44,.11),black)
box('Polished projector face',(0,0,.116),(.42,.42,.014),top)
def ring(name,r,z,t,m):
 pts=[(r*math.cos(math.tau*j/256),r*math.sin(math.tau*j/256),z) for j in range(257)]
 return line(name,[pts],t,m)
for r in (.075,.145,.190):ring('Concentric optical aperture',r,.124,.0025,edge)
for r in (.198,.211):ring('R2 bronze projector bearing',r,.126,.003,bronze)
# Layered soft emissive volume: fuller core, still open and uncaged above the base.
for idx,(radius,density,emission) in enumerate([(.178,.24,1.18),(.130,.34,1.7),(.068,.45,2.25)]):
 m=bpy.data.materials.new('Photon volume layer '+str(idx));m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 outnode=n.new('ShaderNodeOutputMaterial');vol=n.new('ShaderNodeVolumePrincipled');vol.inputs['Color'].default_value=(.02,.52,.78,1);vol.inputs['Density'].default_value=density;vol.inputs['Emission Color'].default_value=(.015,.42,.75,1)
 tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=5;tex.inputs['Detail'].default_value=3
 tc=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeMapping');l.new(tc.outputs['Generated'],mapping.inputs['Vector']);l.new(mapping.outputs[0],tex.inputs['Vector'])
 mapping.inputs['Location'].default_value[2]=0;mapping.inputs['Location'].keyframe_insert(data_path='default_value',index=2,frame=1);mapping.inputs['Location'].default_value[2]=-1.5;mapping.inputs['Location'].keyframe_insert(data_path='default_value',index=2,frame=241)
 sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sep.inputs[0])
 fade=n.new('ShaderNodeMath');fade.operation='MULTIPLY';fade.inputs[1].default_value=math.pi;l.new(sep.outputs['Z'],fade.inputs[0])
 sin=n.new('ShaderNodeMath');sin.operation='SINE';l.new(fade.outputs[0],sin.inputs[0])
 # Nonzero base emission with gentle fade toward the open upper end.
 base=n.new('ShaderNodeMath');base.operation='MULTIPLY_ADD';base.inputs[1].default_value=.82;base.inputs[2].default_value=.18;l.new(sin.outputs[0],base.inputs[0])
 mult=n.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=emission;l.new(tex.outputs['Fac'],mult.inputs[0])
 envelope=n.new('ShaderNodeMath');envelope.operation='MULTIPLY';l.new(mult.outputs[0],envelope.inputs[0]);l.new(base.outputs[0],envelope.inputs[1]);l.new(envelope.outputs[0],vol.inputs['Emission Strength'])
 den=n.new('ShaderNodeMath');den.operation='MULTIPLY';den.inputs[1].default_value=density;l.new(base.outputs[0],den.inputs[0]);l.new(den.outputs[0],vol.inputs['Density']);l.new(vol.outputs['Volume'],outnode.inputs['Volume'])
 v=[];faces=[];N=96;K=96
 for j in range(K+1):
  t=j/K;r=radius*(.70+.30*math.sin(math.pi*t)**.45)*(1+.10*math.sin(t*math.tau*2+idx))
  for k in range(N):
   a=math.tau*k/N;rr=r*(1+.07*math.sin(3*a+t*math.tau*2+idx));v.append((rr*math.cos(a),rr*math.sin(a),.102+2.208*t))
 for j in range(K):
  for k in range(N):faces.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 faces.extend([tuple(reversed(range(N))),tuple(K*N+k for k in range(N))]);mesh('Closed photon volume',v,faces,m)
for i in range(4):
 a=math.tau*i/4;r=.197
 line('R2 projector-to-core support fin',[[(r*math.cos(a),r*math.sin(a),.126),(.166*math.cos(a),.166*math.sin(a),.30)]],.0045,bronze)
for i in range(5):
 phase=math.tau*i/5;pts=[]
 for j in range(241):
  t=.98*j/240;r=.060+.030*math.sin(math.pi*t)+.008*math.sin(t*math.tau*2+i);a=phase+t*math.tau*.75+.32*math.sin(t*math.tau*3+i);pts.append((r*math.cos(a),r*math.sin(a),.124+2.186*t))
 line('R2 broadened ascending optical stream',[pts],.0012,cyan)
layout=[]
scene=bpy.context.scene;scene.frame_set(1);scene.frame_end=241
# Genuine evaluated mesh inventory, excluding studio.
dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update();parts=[]
for o in scene.objects:
 if o.type not in ('MESH','CURVE'):continue
 ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();assert len(m.vertices)>0 and all(math.isfinite(c) for v in m.vertices for c in v.co);parts.append({'name':o.name,'triangles':len(m.loop_triangles)});ev.to_mesh_clear()
(out/'report.json').write_text(json.dumps({'id':'CSE-LUMINA-P01','revision':'R6','status':'UNREVIEWED','streams':5,'volumeLayers':3,'heightM':2.312,'pedestalM':[.44,.44,.112],'parts':parts,'triangles':sum(p['triangles'] for p in parts),'limits':'Provisional dimensions; widened open luminous core and anchored base details are visual only; no collision or visual acceptance yet; procedural material and line art.'},indent=2))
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
for j,(name,eye,target,scale) in enumerate([('hero',(2,-5,2.4),(0,0,1.16),4.5),('front',(0,-5,1.16),(0,0,1.16),4.5),('detail',(1,-4,1.1),(0,0,.26),.8)]):
 cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=scale
 if j==0:bpy.ops.wm.save_as_mainfile(filepath=str(out/'CSE-LUMINA-P01.blend'))
 scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
