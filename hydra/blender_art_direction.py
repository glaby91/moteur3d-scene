"""Blender-native art direction pass. Editable curves, text, materials and lighting."""
import bpy, math
from mathutils import Vector
def enhance(materials):
    scene=bpy.context.scene
    col=bpy.data.collections.new('CSE HYDRA - Architectural design');scene.collection.children.link(col)
    def link(o):col.objects.link(o);return o
    def mat(name,color,rough=.4,metal=0,emit=0):
        m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
        if emit:
            e=p.inputs.get('Emission Color') or p.inputs.get('Emission');e.default_value=(*color,1);p.inputs['Emission Strength'].default_value=emit
        return m
    dark=mat('Graphite enamel',(.055,.078,.084),.32,.45)
    brass=materials['bronze'];ivory=materials['ivory_ceramic']
    glow=mat('Pearlescent warm light',(.96,.81,.56),.25,0,2)
    teal=mat('Aeternium capillary light',(.055,.62,.65),.23,.1,1.3)
    red=mat('Soviet red enamel',(.33,.035,.025),.36,.2)
    for name in ('concrete','ivory_ceramic','bronze','brushed_steel'):
        m=materials[name];nodes=m.node_tree.nodes;links=m.node_tree.links;p=nodes.get('Principled BSDF')
        tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=75 if name in ('concrete','ivory_ceramic') else 180
        tex.inputs['Detail'].default_value=3
        coord=nodes.new('ShaderNodeTexCoord');links.new(coord.outputs['Object'],tex.inputs['Vector'])
        bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22 if name=='concrete' else .10
        bump.inputs['Distance'].default_value=.012 if name=='concrete' else .002
        links.new(tex.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],p.inputs['Normal'])
        ramp=nodes.new('ShaderNodeValToRGB');base=tuple(p.inputs['Base Color'].default_value)
        for e,f in zip(ramp.color_ramp.elements,(.68,1.12)):e.color=tuple(min(1,x*f) for x in base[:3])+(1,)
        links.new(tex.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],p.inputs['Base Color'])
    def curve(name,pts,r,m):
        c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=16;c.bevel_depth=r;c.bevel_resolution=4;c.use_fill_caps=True
        s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
        for b,p in zip(s.bezier_points,pts):b.co=p;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
        o=link(bpy.data.objects.new(name,c));c.materials.append(m);return o
    def box(name,loc,dimensions,m,bevel=.025):
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dimensions
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        for c in list(o.users_collection):c.objects.unlink(o)
        col.objects.link(o);o.data.materials.append(m)
        if bevel:
            b=o.modifiers.new('Machined edges','BEVEL');b.width=bevel;b.segments=3
            o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
        return o
    def text(name,body,loc,size,m,rot=(math.pi/2,0,0)):
        c=bpy.data.curves.new(name,'FONT');c.body=body;c.size=size;c.extrude=.012;c.bevel_depth=.003;c.align_x='CENTER'
        o=link(bpy.data.objects.new(name,c));o.location=loc;o.rotation_euler=rot;c.materials.append(m);return o
    def polar(r,a,z):return (r*math.cos(a),r*math.sin(a),z)
    # Continuous sculptural ribs and paired utility veins on the upper ceiling.
    for i in range(12):
        a=math.tau*i/12
        if i%3==0:continue
        pts=[polar(6.1,a,-5.1),polar(7.5,a,-2.5),polar(11,a,-1.8),polar(16,a,-1.8)]
        curve('Radial structural rib %02d'%i,pts,.24,ivory)
        curve('Integrated light %02d'%i,[(x,y,z-.23) for x,y,z in pts],.035,glow)
        for j in (-1,1):
            curve('Paired vascular branch %02d %d'%(i,j),[polar(6.1,a,-5.4),polar(8,a+j*.045,-3.1),polar(12,a+j*.10,-2.0),polar(16,a+j*.14,-2)],.10,brass)
    # Core: restrained nacre heart and concentric, connected luminous paths.
    for i in range(8):
        a=math.tau*i/8
        pts=[polar(.57,a,-12),polar(1.6,a+.25,-11.3),polar(3.2,a+.35,-10.0),polar(4.8,a,-8),polar(5.65,a,-7)]
        curve('Core branch %02d'%i,pts,.055,teal)
        curve('Core return %02d'%i,[polar(.57,a,-12),polar(1.5,a-.24,-13),polar(3.5,a-.30,-15),polar(5.65,a,-17)],.07,teal)
    # Main sign on the south inner wall; face towards hall. Logo intentionally omitted.
    box('Principal signage panel',(0,21.10,-6.8),(9,.18,2.4),ivory,.06)
    text('Official name','CSE HYDRA-00-ALPHA',(0,20.98,-6.55),.55,dark)
    text('Secondary inscription','A E T E R N I U M',(0,20.98,-7.15),.28,brass)
    box('Reserved logo mounting panel',(0,20.97,-5.90),(1.0,.04,.45),ivory,.02)
    # Local lighting and legible surfaces within every existing room.
    for side in (-1,1):
        for level,z in enumerate((-14,-9,-4)):
            for j,y in enumerate((-17,-11,11,17)):
                x=side*29.5
                d=bpy.data.lights.new(f'Room {side} {level} {j}','AREA');d.energy=150;d.shape='RECTANGLE';d.size=3.0;d.size_y=1.6;d.color=(1,.86,.68)
                o=link(bpy.data.objects.new(d.name,d));o.location=(x,y,z+3.06)
                # Default area light points down -Z.
                box(f'Room threshold {side} {level} {j}',(side*34.05,y,z+.035),(.32,1.8,.07),brass,.012)
                box(f'Room wall graphic {side} {level} {j}',(side*32.5,y+2.67,z+2.5),(1.45,.045,.36),dark,.025)
                text(f'Room ID {side} {level} {j}',f'{["ENERGY","CONTROL","SERVICE"][level]} / {j+1:02d}',(side*32.5,y+2.64,z+2.40),.105,glow)
    scene.view_settings.exposure=.5
    return len(col.objects)
