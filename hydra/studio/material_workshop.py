"""CSE fictional material library. Actual Blender shaders and illustrative lattice models.
No claim of real synthesis, lifetime or spectral radiation physics."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
canon=json.loads(Path(__file__).with_name('materials-canon.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
# RGB linear artistic values, roughness, metallic, transmission, microtexture scale (m), bump (m)
params=[((.55,.61,.66),.39,1,0,.001,.000002),((.94,.98,1),.065,0,1,.004,0),((.83,.77,.65),.36,0,0,.003,.000008),((.56,.31,.12),.36,1,0,.0015,.000003),((.52,.49,.43),.77,0,0,.018,.00015),((.035,.04,.045),.68,0,0,.002,.000015),((.72,.32,.13),.32,1,0,.001,.000002),((.65,.69,.73),.49,1,0,.001,.000003)]
def shader(name,color,rough,metal,trans,scale,bump):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 (p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')).default_value=trans
 p.inputs['IOR'].default_value=1.48 if trans else 1.5
 tc=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1/scale,1/scale,1/scale*(.15 if metal else 1))
 l.new(tc.outputs['Object'],v.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=3;l.new(v.outputs[0],noise.inputs['Vector'])
 if name=='CSE-LITHON':
  noise.inputs['Detail'].default_value=5;noise.inputs['Roughness'].default_value=.75
 if not trans:
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*[c*(.65 if name=='CSE-LITHON' else .90) for c in color],1);ramp.color_ramp.elements[1].color=(*[min(1,c*(1.25 if name=='CSE-LITHON' else 1.08)) for c in color],1);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
  b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=bump;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
  remap=n.new('ShaderNodeMapRange');remap.inputs['To Min'].default_value=max(0,rough-.035);remap.inputs['To Max'].default_value=min(1,rough+.035);l.new(noise.outputs['Fac'],remap.inputs['Value']);l.new(remap.outputs[0],p.inputs['Roughness'])
 m.asset_mark();return m
def cube(name,loc,dimensions,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dimensions;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);b=o.modifiers.new('Rounded edges','BEVEL');b.width=min(dimensions)*.12;b.segments=8;return o
def sphere(name,loc,r,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=r,location=loc);o=bpy.context.object;o.name=name;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def label(body,loc,size,mat):
 c=bpy.data.curves.new(body,'FONT');c.body=body;c.align_x='CENTER';c.size=size;c.extrude=.0005;o=bpy.data.objects.new(body,c);bpy.context.scene.collection.objects.link(o);o.location=loc;c.materials.append(mat)
def simple(name,col,metal=0,rough=.5):return shader(name,col,rough,metal,0,.02,0)
base=simple('Studio charcoal',(.045,.055,.065));white=simple('Studio lettering',(.8,.85,.88))
cube('Display backdrop',(0,0,-.12),(12,7,.2),base)
records=[]
for i,(rec,p) in enumerate(zip(canon['materials'],params)):
 m=shader(rec['id'],*p);x=(i%4-1.5)*2.65;y=(.5-i//4)*2.8
 sphere(rec['id']+' / sphere',(x-.55,y,.48),.43,m)
 if rec['id']=='CSE-VITRION':
  cube('Reference contrast behind glass',(x+.52,y,.012),(.76,.76,.018),white)
  for k in range(5):cube('Transmission test stripe',(x+.20+k*.16,y,.025),(.045,.65,.008),base)
 cube(rec['id']+' / surface coupon',(x+.52,y,.25),(.78,.78,.45),m)
 label(rec['id'],(x,y-.78,.015),.19,white)
 label(' / '.join(rec['elements']),(x,y-1.04,.015),.12,white)
 info={**rec,'shader':{'baseColorLinear':p[0],'roughness':p[1],'metallic':p[2],'transmission':p[3],'featureScaleM':p[4],'bumpM':p[5]},'textureType':'editable procedural object-space nodes; no external bitmap maps baked yet','revision':'R2','validation':'design preview only; spectral RGB swatches remain nonphysical'}
 records.append(info)
 (out/(rec['id']+'.json')).write_text(json.dumps(info,indent=2))
# Spectral display: discrete artistic RGB lines, not physically calculated dispersion.
for j,(name,c) in enumerate([('violet',(.35,.03,1)),('blue',(.02,.2,1)),('cyan',(.01,.9,1)),('green',(.08,1,.18)),('amber',(1,.64,.04)),('red',(1,.035,.02))]):
 m=bpy.data.materials.new('Spectral '+name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);(p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(*c,1);p.inputs['Emission Strength'].default_value=2;m.asset_mark()
 cube('Spectral line '+name,(-.65+j*.26,-3.0,.03),(.13,.25,.04),m)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=256;scene.cycles.use_denoising=False;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
def area(loc,power,size):
 d=bpy.data.lights.new('Softbox','AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new('Softbox',d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
area((-4,-3,8),2200,5);area((4,3,7),1800,4)
d=bpy.data.cameras.new('Material review');o=bpy.data.objects.new('Material review',d);scene.collection.objects.link(o);o.location=(0,-1.7,16);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=12.4;scene.camera=o
scene.world.color=(.15,.15,.15)
(out/'material-library.json').write_text(json.dumps(records,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'CSE-Materials-UHD.blend'));scene.render.filepath=str(out/'materials.png');bpy.ops.render.render(write_still=True)
print('CSE material assets:',len(records),'spectral materials: 6',flush=True)
