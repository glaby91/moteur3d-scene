"""CSE fictional material library. Actual Blender shaders and illustrative lattice models.
No claim of real synthesis, lifetime or spectral radiation physics."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
canon=json.loads(Path(__file__).with_name('materials-canon.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
# RGB linear artistic values, roughness, metallic, transmission, microtexture scale (m), bump (m)
sys.path.insert(0,str(Path(__file__).parent))
from cse_materials_r6 import params, shader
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
 cube(rec['id']+' / surface coupon',(x+.52,y,.06 if rec['id']=='CSE-VITRION' else .25),(.78,.78,.045 if rec['id']=='CSE-VITRION' else .45),m)
 label(rec['id'],(x,y-.78,.015),.19,white)
 label(' / '.join(rec['elements']),(x,y-1.04,.015),.12,white)
 info={**rec,'shader':{'baseColorLinear':p[0],'roughness':p[1],'metallic':p[2],'transmission':p[3],'featureScaleM':p[4],'bumpM':p[5]},'textureType':'shared R6 editable procedural object-space PBR nodes; no external bitmap maps baked yet','revision':'R6','validation':'design preview only; spectral RGB swatches remain nonphysical'}
 records.append(info)
 (out/(rec['id']+'.json')).write_text(json.dumps(info,indent=2))
# Spectral display: discrete artistic RGB lines, not physically calculated dispersion.
for j,(name,c) in enumerate([('violet',(.35,.03,1)),('blue',(.02,.2,1)),('cyan',(.01,.9,1)),('green',(.08,1,.18)),('amber',(1,.64,.04)),('red',(1,.035,.02))]):
 m=bpy.data.materials.new('Spectral '+name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);(p.inputs.get('Emission Color') or p.inputs.get('Emission')).default_value=(*c,1);p.inputs['Emission Strength'].default_value=2;m.asset_mark()
 cube('Spectral line '+name,(-.65+j*.26,-3.0,.03),(.13,.25,.04),m)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=512;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.012;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
def area(loc,power,size):
 d=bpy.data.lights.new('Softbox','AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new('Softbox',d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
area((-4,-3,8),2200,5);area((4,3,7),1800,4)
d=bpy.data.cameras.new('Material review');o=bpy.data.objects.new('Material review',d);scene.collection.objects.link(o);o.location=(0,-1.7,16);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=12.4;scene.camera=o
scene.world.color=(.15,.15,.15)
(out/'material-library.json').write_text(json.dumps(records,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'CSE-Materials-UHD.blend'));scene.render.filepath=str(out/'materials.png');bpy.ops.render.render(write_still=True)
print('CSE material assets:',len(records),'spectral materials: 6',flush=True)
