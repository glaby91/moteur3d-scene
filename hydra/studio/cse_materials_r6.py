"""Shared CSE R6 editable procedural material definitions; artistic, not physical certification."""
import bpy
params=[((.49,.54,.58),.38,1,0,.001,.000002),((.97,.99,1),.025,0,1,.004,0),((.83,.77,.65),.31,0,0,.003,.000008),((.48,.27,.11),.40,1,0,.0015,.000003),((.39,.36,.30),.78,0,0,.018,.00015),((.018,.021,.024),.72,0,0,.002,.000015),((.72,.32,.13),.32,1,0,.001,.000002),((.76,.78,.80),.58,1,0,.001,.000003)]
def shader(name,color,rough,metal,trans,scale,bump):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 (p.inputs.get('Transmission Weight') or p.inputs.get('Transmission')).default_value=trans
 p.inputs['IOR'].default_value=1.48 if trans else 1.5
 tc=n.new('ShaderNodeTexCoord');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1/scale,1/scale,1/scale*(.15 if metal else 1))
 l.new(tc.outputs['Object'],v.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=3;l.new(v.outputs[0],noise.inputs['Vector'])
 if metal:
  anis=p.inputs.get('Anisotropic IOR Level') or p.inputs.get('Anisotropic')
  if anis is not None:anis.default_value=.32 if name=='CSE-INOX-D' else .14
 if name=='CSE-LITHON':
  noise.inputs['Detail'].default_value=5;noise.inputs['Roughness'].default_value=.75
  # Mineral aggregate at two scales and subtle sedimentary veining.
  coarse=n.new('ShaderNodeTexNoise');coarse.inputs['Scale'].default_value=7;coarse.inputs['Detail'].default_value=4;l.new(tc.outputs['Object'],coarse.inputs['Vector'])
  grain=n.new('ShaderNodeTexVoronoi');grain.inputs['Scale'].default_value=125;l.new(tc.outputs['Object'],grain.inputs['Vector'])
  blend=n.new('ShaderNodeMixRGB');blend.blend_type='MULTIPLY';blend.inputs[0].default_value=.42;l.new(coarse.outputs['Fac'],blend.inputs[1]);l.new(grain.outputs['Distance'],blend.inputs[2])
 if name=='CSE-CERAM-X':
  noise.inputs['Detail'].default_value=5
  coat=p.inputs.get('Coat Weight') or p.inputs.get('Clearcoat')
  if coat is not None:coat.default_value=.12
 if not trans:
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*[c*(.65 if name=='CSE-LITHON' else .90) for c in color],1);ramp.color_ramp.elements[1].color=(*[min(1,c*(1.25 if name=='CSE-LITHON' else 1.08)) for c in color],1);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
  if name=='CSE-LITHON':
   l.new(blend.outputs[0],ramp.inputs[0]);ramp.color_ramp.elements[0].color=(.12,.105,.085,1);ramp.color_ramp.elements[1].color=(.64,.59,.49,1)
  b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=bump;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
  remap=n.new('ShaderNodeMapRange');remap.inputs['To Min'].default_value=max(0,rough-.035);remap.inputs['To Max'].default_value=min(1,rough+.035);l.new(noise.outputs['Fac'],remap.inputs['Value']);l.new(remap.outputs[0],p.inputs['Roughness'])
 # Multiscale variation without assigning a repeating bitmap to every object.
 if not trans:
  if metal:
   detail=n.new('ShaderNodeTexNoise');detail.inputs['Scale'].default_value=1;detail.inputs['Detail'].default_value=2;l.new(v.outputs[0],detail.inputs['Vector'])
   roughmap=n.new('ShaderNodeMapRange');roughmap.inputs['To Min'].default_value=max(.05,rough-.07);roughmap.inputs['To Max'].default_value=min(.95,rough+.07);l.new(detail.outputs['Fac'],roughmap.inputs['Value']);l.new(roughmap.outputs[0],p.inputs['Roughness'])
  elif name=='CSE-LITHON':
   warp=n.new('ShaderNodeTexNoise');warp.inputs['Scale'].default_value=5;warp.inputs['Detail'].default_value=5;l.new(tc.outputs['Object'],warp.inputs['Vector'])
   sc=n.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=.22;l.new(warp.outputs['Color'],sc.inputs[0])
   add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(tc.outputs['Object'],add.inputs[0]);l.new(sc.outputs[0],add.inputs[1])
   vein=n.new('ShaderNodeTexVoronoi');vein.feature='DISTANCE_TO_EDGE';vein.inputs['Scale'].default_value=5;l.new(add.outputs[0],vein.inputs['Vector'])
   mask=n.new('ShaderNodeMapRange');mask.inputs['From Min'].default_value=.006;mask.inputs['From Max'].default_value=.045;mask.inputs['To Min'].default_value=.28;mask.inputs['To Max'].default_value=0;l.new(vein.outputs['Distance'],mask.inputs['Value'])
   mix=n.new('ShaderNodeMixRGB');mix.inputs[2].default_value=(.43,.39,.32,1);l.new(mask.outputs[0],mix.inputs[0]);l.new(ramp.outputs[0],mix.inputs[1]);l.new(mix.outputs[0],p.inputs['Base Color'])
 # R6: distinct surface families and nonuniform optical depth.
 if name=='CSE-CERAM-X':
  cloud=n.new('ShaderNodeTexNoise');cloud.inputs['Scale'].default_value=24;cloud.inputs['Detail'].default_value=5;l.new(tc.outputs['Object'],cloud.inputs['Vector'])
  cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(*[c*.75 for c in color],1);cr.color_ramp.elements[1].color=(*[min(1,c*1.10) for c in color],1);l.new(cloud.outputs['Fac'],cr.inputs[0]);l.new(cr.outputs[0],p.inputs['Base Color'])
  rm=n.new('ShaderNodeMapRange');rm.inputs['To Min'].default_value=.22;rm.inputs['To Max'].default_value=.39;l.new(cloud.outputs['Fac'],rm.inputs['Value']);l.new(rm.outputs[0],p.inputs['Roughness'])
 elif name=='CSE-LITHON':
  grain2=n.new('ShaderNodeTexNoise');grain2.inputs['Scale'].default_value=82;grain2.inputs['Detail'].default_value=5;l.new(tc.outputs['Object'],grain2.inputs['Vector'])
  prev=p.inputs['Base Color'].links[0].from_socket
  gm=n.new('ShaderNodeMixRGB');gm.blend_type='MULTIPLY';gm.inputs[0].default_value=.22;l.new(prev,gm.inputs[1]);l.new(grain2.outputs['Fac'],gm.inputs[2]);l.new(gm.outputs[0],p.inputs['Base Color'])
  rm=n.new('ShaderNodeMapRange');rm.inputs['To Min'].default_value=.48;rm.inputs['To Max'].default_value=.78;l.new(coarse.outputs['Fac'],rm.inputs['Value']);l.new(rm.outputs[0],p.inputs['Roughness'])
 elif name=='CSE-VITRION':
  p.inputs['IOR'].default_value=1.46
  cloud=n.new('ShaderNodeTexNoise');cloud.inputs['Scale'].default_value=45;l.new(tc.outputs['Object'],cloud.inputs['Vector'])
  rm=n.new('ShaderNodeMapRange');rm.inputs['To Min'].default_value=.012;rm.inputs['To Max'].default_value=.035;l.new(cloud.outputs['Fac'],rm.inputs['Value']);l.new(rm.outputs[0],p.inputs['Roughness'])
 elif name=='CSE-ELASTRON':
  grain2=n.new('ShaderNodeTexNoise');grain2.inputs['Scale'].default_value=850;grain2.inputs['Detail'].default_value=2;l.new(tc.outputs['Object'],grain2.inputs['Vector'])
  b2=n.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.15;b2.inputs['Distance'].default_value=.000009;l.new(grain2.outputs['Fac'],b2.inputs['Height']);l.new(b.outputs[0],b2.inputs['Normal']);l.new(b2.outputs[0],p.inputs['Normal'])
 m.asset_mark();return m

IDS=['CSE-INOX-D','CSE-VITRION','CSE-CERAM-X','CSE-BRONZIUM','CSE-LITHON','CSE-ELASTRON','CSE-CUPRION','CSE-ALUMION']
def canonical_material(name):
 return shader(name,*params[IDS.index(name)])
