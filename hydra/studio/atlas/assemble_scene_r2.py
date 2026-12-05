#!/usr/bin/env python3
"""Build a reviewable, non-final Blender layout study from HYDRA asset artifacts."""
import bpy
import json
import math
import os
import sys
from pathlib import Path
from mathutils import Matrix, Vector

EXPECTED = [
    'ARC-WALL-001','ARC-FLOOR-001','ARC-DOOR-001','ARC-STAIR-001','ARC-ARCH-001',
    'CLG-PUMP-001','CLG-VALVE-001','CLG-TANK-001','CLG-HX-001','CLG-TEE-001',
    'CLG-RED-001','CLG-SUPPORT-001','PWR-CAB-001','PWR-TRAY-001','PWR-ISO-001',
    'CTL-CONSOLE-001','CTL-JBOX-001','BIO-PLANTER-001','BIO-FILTER-001','FUR-TABLE-001',
    'FUR-CHAIR-001','VENT-GRILLE-001','VENT-DUCT-001','SEC-SAS-001','DEC-MOSAIC-001',
    'AET-CORE-001','AET-CONV-001','BIO-PLANT-001','ARC-LIFT-001','ARC-RAIL-001',
    'CLG-001','PIPE-ELBOW-001','ARC-COLUMN-001','FUR-BENCH-001','CTL-BUTTON-001',
    'CTL-GAUGE-001','MEC-ROTOR-001','PC-01','PC-02','PC-03','PC-04','PC-05','PC-06',
    'CSE-LUMINA-C01','CSE-LUMINA-P01'
]
# Target centre (x, y), floor elevation, yaw in degrees, z offset above the floor, role.
P = {
 'ARC-WALL-001':(0,16.555,1.5,0,0,'wall'), 'ARC-FLOOR-001':(-3,-13,1.5,0,0,'floor'),
 'ARC-DOOR-001':(-20,-14,1.5,180,0,'partition'), 'ARC-STAIR-001':(-22,9,1.5,0,0,'floor'),
 'ARC-ARCH-001':(0,13,1.5,0,0,'floor'), 'ARC-LIFT-001':(22,13,1.5,0,0,'floor'),
 'ARC-RAIL-001':(6.5,0,1.5,90,0,'floor'), 'ARC-COLUMN-001':(-20,12,1.5,0,0,'floor'),
 'SEC-SAS-001':(-20.5,-10,1.5,0,0,'floor'), 'DEC-MOSAIC-001':(12,16.63,1.5,0,0.45,'wall'),
 'BIO-PLANTER-001':(15.5,-12,1.5,0,0,'floor'), 'BIO-PLANT-001':(19,-12,1.5,0,0,'floor'),
 'CSE-LUMINA-C01':(-16,0,1.5,0,0,'floor'), 'CSE-LUMINA-P01':(16,0,1.5,0,0,'floor'),
 'FUR-BENCH-001':(11,-13,1.5,90,0,'floor'),
 'CTL-CONSOLE-001':(0,-12,-6,0,0,'floor'), 'FUR-TABLE-001':(-6,-12,-6,0,0,'floor'),
 'FUR-CHAIR-001':(-6,-8.5,-6,180,0,'floor'), 'CTL-BUTTON-001':(.45,-12,-6,0,1.15,'mounted'),
 'CTL-GAUGE-001':(-.45,-12,-6,0,1.15,'mounted'), 'PWR-CAB-001':(21,3,-6,0,0,'floor'), 'PWR-ISO-001':(16,2.904,-6,0,1.1,'mounted'),
 'PWR-TRAY-001':(12,4,-6,0,6.63,'ceiling'), 'VENT-DUCT-001':(0,14,-6,0,6.35,'ceiling'),
 'CTL-JBOX-001':(12,16.595,-6,0,1.7,'wall'),
 'VENT-GRILLE-001':(-12,16.615,-6,0,2.0,'wall'),
 'AET-CORE-001':(0,0,-31.5,0,0,'floor'), 'AET-CONV-001':(4.5,0,-31.5,0,0,'floor'),
 'PC-01':(-14,0,-31.5,0,0,'floor'), 'PC-02':(-6,-11,-31.5,0,0,'floor'),
 'PC-03':(8,-9,-31.5,0,0,'floor'), 'PC-04':(12,0,-31.5,0,0,'floor'),
 'PC-05':(6,11,-31.5,0,0,'floor'), 'PC-06':(-8,12,-31.5,0,0,'floor'),
 'CLG-TANK-001':(-19.5,-3,-21,0,0,'floor'), 'CLG-PUMP-001':(-15.5,-3,-21,0,0,'floor'),
 'CLG-HX-001':(-11.5,-3,-21,0,0,'floor'), 'CLG-VALVE-001':(-7.5,-3,-21,0,0,'floor'),
 'CLG-001':(-19,5,-21,0,0,'floor'), 'PIPE-ELBOW-001':(-16,5,-21,0,0,'floor'),
 'CLG-TEE-001':(-13,5,-21,0,0,'floor'), 'CLG-RED-001':(-10,5,-21,0,0,'floor'),
 'CLG-SUPPORT-001':(-7.3,5,-21,0,0,'floor'), 'MEC-ROTOR-001':(-12,8,-13.5,0,0,'floor'),
 'BIO-FILTER-001':(12,8,-13.5,0,0,'floor')
}


def cli():
    argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if len(argv) < 2:
        raise SystemExit('Usage: assemble_scene_r2.py -- OUT_DIR ASSET_ROOT [ASSET_ROOT ...]')
    return Path(argv[0]).resolve(), [Path(x).resolve() for x in argv[1:]]


def locate_assets(roots):
    found = {}
    for root in roots:
        for blend in root.rglob('*.blend'):
            if blend.name.endswith('.blend1'):
                continue
            asset_id = None
            for report in (blend.parent/'report.json', blend.parent.parent/'report.json'):
                if report.exists():
                    try:
                        asset_id = json.loads(report.read_text()).get('id')
                    except Exception:
                        pass
                    if asset_id:
                        break
            if not asset_id:
                parent_ids=[blend.parent.name,blend.parent.parent.name if blend.parent.parent else '']
                asset_id=next((x for x in parent_ids if x in EXPECTED),None)
                if not asset_id:
                    stem = blend.stem.replace('_R8E','')
                    asset_id = stem
            if asset_id in EXPECTED:
                if asset_id not in found or blend.stat().st_mtime > found[asset_id].stat().st_mtime:
                    found[asset_id] = blend
    missing = sorted(set(EXPECTED)-set(found))
    if missing:
        raise RuntimeError('Missing assets: '+', '.join(missing))
    return found


def reset_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.name != 'Collection':
            bpy.data.collections.remove(c)
    scene=bpy.context.scene
    for c in list(scene.collection.children):
        scene.collection.children.unlink(c)
    root=bpy.data.collections.get('Collection')
    if root:
        scene.collection.children.link(root)
        root.name='HYDRA | Scene Study'
    else:
        root=bpy.data.collections.new('HYDRA | Scene Study'); scene.collection.children.link(root)
    return root


def material(name, color, metallic=0.0, roughness=0.45, emission=None, strength=0.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1.0); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1.0)
    bs.inputs['Metallic'].default_value=metallic
    bs.inputs['Roughness'].default_value=roughness
    if emission:
        key='Emission Color' if 'Emission Color' in bs.inputs else 'Emission'
        bs.inputs[key].default_value=(*emission,1.0)
        bs.inputs['Emission Strength'].default_value=strength
    return m


def link_obj(obj, collection):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)


def asset_bounds(objects):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    mins=[float('inf')]*3; maxs=[float('-inf')]*3; seen=False
    for o in objects:
        if o.type not in {'MESH','CURVE','SURFACE','FONT','META'}:
            continue
        ev=o.evaluated_get(deps)
        if ev.type=='MESH':
            points=(ev.matrix_world @ Vector(corner) for corner in ev.bound_box)
        else:
            mesh=ev.to_mesh()
            points=(ev.matrix_world @ v.co for v in mesh.vertices)
        for p in points:
            seen=True
            for i,value in enumerate(p):
                mins[i]=min(mins[i],value); maxs[i]=max(maxs[i],value)
        if ev.type!='MESH': ev.to_mesh_clear()
    if not seen:
        return (0,0,0,0,0,0)
    return (*mins,*maxs)


def append_asset(asset_id, path, root_collection):
    collection=bpy.data.collections.new('ASSET | '+asset_id)
    root_collection.children.link(collection)
    with bpy.data.libraries.load(str(path), link=False) as (src,dst):
        dst.objects=list(src.objects)
    objects=[o for o in dst.objects if o is not None]
    for o in objects[:]:
        if o.type in {'CAMERA','LIGHT'} or (asset_id=='MEC-ROTOR-001' and o.name=='STUDIO FLOOR'):
            bpy.data.objects.remove(o, do_unlink=True); objects.remove(o)
        else:
            link_obj(o,collection)
    bpy.context.view_layer.update()
    return objects, collection


def place_asset(asset_id, objects, collection):
    x,y,floor,yaw,zoff,role=P[asset_id]
    bounds=asset_bounds(objects)
    old=Vector(((bounds[0]+bounds[3])/2,(bounds[1]+bounds[4])/2,bounds[2]))
    dest=Vector((x,y,floor+zoff))
    transform=Matrix.Translation(dest) @ Matrix.Rotation(math.radians(yaw),4,'Z') @ Matrix.Translation(-old)
    # Flatten imported parenting first, then apply one shared placement transform.
    world={o:o.matrix_world.copy() for o in objects}
    root_obj=bpy.data.objects.new('PLACEMENT | '+asset_id,None)
    collection.objects.link(root_obj)
    root_obj.empty_display_type='PLAIN_AXES'; root_obj.empty_display_size=.25
    for o in objects:
        o.parent=None
        o.matrix_world=world[o]
    for o in objects:
        o.parent=root_obj
        o.matrix_parent_inverse=Matrix.Identity(4)
        o.matrix_world=transform @ world[o]
        o['hydra_asset_id']=asset_id
    root_obj['hydra_asset_id']=asset_id
    bpy.context.view_layer.update()
    b=asset_bounds(objects)
    collection['asset_id']=asset_id; collection['floor_z']=floor; collection['role']=role
    collection['yaw_deg']=yaw; collection['z_offset_m']=zoff
    return {'id':asset_id,'path':str(collection.name),'floorZ':floor,'targetCenterXY':[x,y],
            'zOffset':zoff,'role':role,'yawDeg':yaw,'boundsM':[round(v,5) for v in b],
            'bottomErrorM':round(b[2]-(floor+zoff),6)}


def cube(name, loc, dims, mat, bevel=0.0, collection=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat: o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new('Soft machined edges','BEVEL'); mod.width=bevel; mod.segments=2
        o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    if collection: link_obj(o,collection)
    return o


def curve_line(name, points, mat, radius, collection):
    data=bpy.data.curves.new(name,'CURVE'); data.dimensions='3D'
    data.resolution_u=2; data.bevel_depth=radius; data.bevel_resolution=3; data.use_fill_caps=True
    spline=data.splines.new('POLY'); spline.points.add(len(points)-1)
    for p,co in zip(spline.points,points): p.co=(*co,1.0)
    data.materials.append(mat)
    obj=bpy.data.objects.new(name,data); collection.objects.link(obj)
    return obj


def create_environment(root):
    concrete=material('HYDRA | warm pale mineral',(.38,.42,.43),.22,.34)
    floor_mat=material('HYDRA | graphite ceramic',(.075,.098,.112),.32,.29)
    glass=material('HYDRA | blue-grey vitrion',(.11,.29,.34),.4,.18,(.02,.16,.20),.15)
    bronze=material('HYDRA | restrained bronze',(.39,.23,.095),.78,.27)
    cyan=material('HYDRA | core cyan emission',(.01,.48,.63),.25,.18,(.015,.42,.64),2.0)
    # A compact 48 x 34 m cutaway shell; its south face stays open for inspection.
    cube('Main rear retaining wall',(0,17,-15),(48,.65,33),concrete,.12,root)
    cube('West retaining wall',(-23.75,0,-15),(.5,34,33),concrete,.12,root)
    cube('East retaining wall',(23.75,0,-15),(.5,34,33),concrete,.12,root)
    levels=[1.5,-6.0,-13.5,-21.0,-31.5]
    for i,z in enumerate(levels):
        opening = i < len(levels)-1 and z != -31.5
        # Four thick floor wings preserve the central lightwell on upper levels.
        if opening:
            # Four non-overlapping wings leave a compact 13 x 13 m energy-light shaft.
            cube(f'Floor {z:g} north wing',(0,11.75,z-.22),(48,10.5,.44),floor_mat,.06,root)
            cube(f'Floor {z:g} south wing',(0,-11.75,z-.22),(48,10.5,.44),floor_mat,.06,root)
            cube(f'Floor {z:g} west wing',(-15.25,0,z-.22),(17.5,13,.44),floor_mat,.06,root)
            cube(f'Floor {z:g} east wing',(15.25,0,z-.22),(17.5,13,.44),floor_mat,.06,root)
            # Glass guardrails around the 13 m x 13 m lightwell.
            for side in (-1,1):
                segments=[(-6.5,6.5)]
                if z==1.5 and side==1:
                    # The catalogued 2 m rail section replaces this exact run.
                    segments=[(-6.5,-1.15),(1.15,6.5)]
                for seg_i,(a,b) in enumerate(segments):
                    y=(a+b)/2; length=b-a
                    cube(f'Lightwell glass X {z:g} {side} {seg_i}',(side*6.5,y,z+.62),(.10,length,1.15),glass,.025,root)
                    cube(f'Lightwell cap X {z:g} {side} {seg_i}',(side*6.5,y,z+1.2),(.14,length,.06),bronze,.025,root)
                cube(f'Lightwell glass Y {z:g} {side}',(0,side*6.5,z+.62),(13,.10,1.15),glass,.025,root)
                cube(f'Lightwell cap Y {z:g} {side}',(0,side*6.5,z+1.2),(13,.14,.06),bronze,.025,root)
        else:
            cube(f'Floor {z:g} full',(0,0,z-.22),(48,34,.44),floor_mat,.06,root)
        # Bronze perimeter datum on the main floor plates.
        for xx in (-22.5,22.5): cube(f'Floor edge {z:g} x {xx}',(xx,0,z+.015),(.035,32,.03),bronze,0,root)
        for yy in (-15.5,15.5): cube(f'Floor edge {z:g} y {yy}',(0,yy,z+.015),(46,.035,.03),bronze,0,root)
    # Vertical structural piers: simple repeatable shell geometry, independent of asset prototypes.
    for z0,z1 in zip(levels[1:],levels[:-1]):
        h=z1-z0; cz=(z0+z1)/2
        for xx in (-18,-9,0,9,18):
            cube(f'Back pier {xx} {z0}',(xx,16.5,cz),(.62,.62,h),concrete,.07,root)
            cube(f'Front cutaway pier {xx} {z0}',(xx,-16.5,cz),(.62,.62,h),concrete,.07,root)
        for yy in (-12,0,12):
            cube(f'West pier {yy} {z0}',(-23.2,yy,cz),(.62,.62,h),concrete,.07,root)
            cube(f'East pier {yy} {z0}',(23.2,yy,cz),(.62,.62,h),concrete,.07,root)
    # Luminous core ribs in the central shaft; decorative light only.
    for a in range(8):
        theta=2*math.pi*a/8
        x,y=5.5*math.cos(theta),5.5*math.sin(theta)
        cube(f'Core light rib {a}',(x,y,-15.0),(.09,.09,33.0),cyan,.025,root)
    # A visible, illustrative floor bus links the central energy core to its six photon units.
    bus=bpy.data.collections.new('ENERGY | floor bus and photon links'); root.children.link(bus)
    bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=12,location=(0,0,-31.42),
                                     major_radius=5.35,minor_radius=.075)
    ring=bpy.context.object; ring.name='AET luminous floor bus ring'; ring.data.materials.append(cyan); link_obj(ring,bus)
    for aid in ('PC-01','PC-02','PC-03','PC-04','PC-05','PC-06'):
        x,y=P[aid][0],P[aid][1]; distance=math.hypot(x,y); ux,uy=x/distance,y/distance
        half={ 'PC-01':5.0,'PC-02':4.0,'PC-03':3.1,'PC-04':2.4,'PC-05':1.75,'PC-06':1.25}[aid]
        start=(ux*5.45,uy*5.45,-31.42); end=(ux*(distance-half-.45),uy*(distance-half-.45),-31.42)
        curve_line(f'Photon bus spur | {aid}',(start,end),cyan,.045,bus)
    curve_line('Core to optical converter link',((1.85,0,-31.42),(3.45,0,-31.42)),bronze,.055,bus)
    # Freestanding switch panel carries the small PWR isolator asset at a readable height.
    cube('PWR local isolator backing plate',(16,3.08,-5.05),(.8,.12,1.9),concrete,.04,root)
    cube('PWR local isolator plinth',(16,3.08,-5.95),(.9,.24,.10),bronze,.025,root)
    # A short internal partition gives the door a real opening and a wall plane.
    cube('Entry partition west',(-22.4,-14,3.5),(3.2,.18,4.0),concrete,.035,root)
    cube('Entry partition east',(-15.6,-14,3.5),(7.2,.18,4.0),concrete,.035,root)
    cube('Entry partition lintel',(-20,-14,4.8),(1.6,.18,1.4),concrete,.025,root)
    # Enclosed control bay at level -6 m, with an open 2.4 m portal to the atrium.
    for xx,label in ((-11,'west'),(9,'east')):
        cube(f'Control bay {label} wall',(xx,-12.4,-2.47),(.18,8.8,7.06),concrete,.035,root)
    cube('Control bay north wall west',(-6.1,-8,-2.47),(9.8,.18,7.06),concrete,.035,root)
    cube('Control bay north wall east',(5.1,-8,-2.47),(7.8,.18,7.06),concrete,.035,root)
    cube('Control bay portal lintel',(0,-8,-3.25),(2.4,.18,.30),bronze,.025,root)
    # Process plant bay at level -21 m keeps the vessels and fitting display in one service room.
    for xx,label in ((-21,'west'),(-7,'east')):
        cube(f'Process bay {label} wall',(xx,.5,-17.47),(.18,17,7.06),concrete,.035,root)
    cube('Process bay south wall west',(-18.5,-8,-17.47),(5,.18,7.06),concrete,.035,root)
    cube('Process bay south wall east',(-9.5,-8,-17.47),(5,.18,7.06),concrete,.035,root)
    cube('Process bay access lintel',(-14,-8,-18.425),(4,.18,.35),bronze,.025,root)
    cube('Process bay north wall',(-14,9,-17.47),(14,.18,7.06),concrete,.035,root)
    # A small set of room fixtures per level, with generous source size for soft shadows.
    for idx,z in enumerate(levels):
        above=[v for v in levels if v>z]
        upper=min(above) if above else z+10.5
        ceiling=z+min(5.5,(upper-z)-.75)
        for xx,yy in ((-20,-12),(20,-12),(-20,12),(20,12),(0,-16),(0,16)):
            bpy.ops.object.light_add(type='AREA',location=(xx,yy,ceiling))
            light=bpy.context.object; light.name=f'Warm architectural area {idx} {xx} {yy}'
            light.data.energy=1800; light.data.shape='DISK'; light.data.size=7
            light.data.color=(1.0,.78,.55); light.rotation_euler=(0,0,0)
            link_obj(light,root)
        # Cooler functional work lights on service levels.
        if z < 0:
            bpy.ops.object.light_add(type='AREA',location=(-20,-3,ceiling))
            light=bpy.context.object; light.name=f'Cool service area {idx}'
            light.data.energy=1300; light.data.shape='DISK'; light.data.size=5
            light.data.color=(.60,.82,1.0); link_obj(light,root)
    bpy.ops.object.light_add(type='POINT',location=(0,0,-10.5))
    light=bpy.context.object; light.name='AET core cyan glow'; light.data.energy=550
    light.data.color=(.10,.75,1.0); light.data.shadow_soft_size=4; link_obj(light,root)
    # soft world fill
    scene=bpy.context.scene
    world=bpy.data.worlds.new('HYDRA | deep blue-grey ambience') if not bpy.data.worlds else bpy.data.worlds[0]
    scene.world=world; world.use_nodes=True
    bg=world.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value=(.035,.05,.065,1); bg.inputs['Strength'].default_value=.20
    return {'concrete':concrete,'floor':floor_mat,'glass':glass,'bronze':bronze,'cyan':cyan,'levels':levels}


def camera(name,loc,target,ortho=None):
    bpy.ops.object.camera_add(location=loc); c=bpy.context.object; c.name=name
    c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler()
    if ortho: c.data.type='ORTHO'; c.data.ortho_scale=ortho
    return c


def bounds_for(asset_objs):
    return asset_bounds(asset_objs)


def audit_100(records, object_map, root, materials):
    checks=[]
    def add(category,label,passed,detail):
        checks.append({'pass':len(checks)+1,'category':category,'check':label,'passed':bool(passed),'detail':detail})
    byid={r['id']:r for r in records}
    def deck_covers(z,x,y):
        prefix=f'Floor {z:g} '
        for o in bpy.data.objects:
            if not o.name.startswith(prefix): continue
            if (abs(o.location.z+o.dimensions.z/2-z)<.01 and
                abs(x-o.location.x)<=o.dimensions.x/2 and abs(y-o.location.y)<=o.dimensions.y/2):
                return True
        return False
    # 45 individual placements: support samples, shell clearance, elevation and envelope.
    for rec in records:
        aid=rec['id']; b=rec['boundsM']; floor,offset,role=P[aid][2],P[aid][4],P[aid][5]
        floor_ok=abs(rec['bottomErrorM'])<=.02
        room_ok=(b[0]>=-24.1 and b[3]<=24.1 and b[1]>=-17.1 and b[4]<=17.1 and b[2]>=-31.7 and b[5]<=6.2)
        support_count=9
        support_ok=True
        shell_ok=True
        if role=='floor':
            xs=(b[0],(b[0]+b[3])/2,b[3]); ys=(b[1],(b[1]+b[4])/2,b[4])
            support_count=sum(deck_covers(floor,x,y) for x in xs for y in ys)
            required=6 if aid=='ARC-RAIL-001' else 9
            support_ok=support_count>=required and deck_covers(floor,(b[0]+b[3])/2,(b[1]+b[4])/2)
            # The south face is intentionally open as a cutaway; the other three shell walls must clear floor assets.
            shell_ok=b[0]>=-23.45 and b[3]<=23.45 and b[4]<=16.65
        add('asset_floor_wall_and_envelope',aid,floor_ok and room_ok and support_ok and shell_ok,
            f"support_z={floor+offset:.2f}m, bottom_error={rec['bottomErrorM']:.4f}m, deck_samples={support_count}/9, deck_ok={support_ok}, inner_shell_clear={shell_ok}, in_envelope={room_ok}, bounds={b}")
    # Five level checks verify deck coverage and that the lightwell remains open above its base.
    for z in materials['levels']:
        slabs=[o for o in bpy.data.objects if o.name.startswith(f'Floor {z:g} ')]
        expected_count=1 if z==materials['levels'][-1] else 4
        center_covered=deck_covers(z,0,0)
        ok=len(slabs)==expected_count and center_covered==(z==materials['levels'][-1])
        add('floor_and_lightwell',f'deck_{z:g}m',ok,
            f'pieces={len(slabs)}/{expected_count}; centre covered={center_covered}; '
            f'lightwell_open={not center_covered if z!=materials["levels"][-1] else False}')
    def overlap(a,b):
        return a[0]<b[3]-.02 and a[3]>b[0]+.02 and a[1]<b[4]-.02 and a[4]>b[1]+.02 and a[2]<b[5]-.02 and a[5]>b[2]+.02
    # Five checks examine every asset-to-asset AABB pair on each common level.
    for z in materials['levels']:
        ids=[aid for aid in EXPECTED if abs(P[aid][2]-z)<.001]
        collisions=[]
        for i,aa in enumerate(ids):
            for bb in ids[i+1:]:
                if overlap(byid[aa]['boundsM'],byid[bb]['boundsM']): collisions.append((aa,bb))
        add('same_level_asset_clearance',f'all_asset_pairs_at_{z:g}m',not collisions,
            f'assets={len(ids)}; intersecting AABB pairs={collisions}; broad-phase only')
    # Ten interfaces measure rear-wall contact, ceiling clearance, mounted faces and the door opening.
    for aid in ('ARC-WALL-001','DEC-MOSAIC-001','VENT-GRILLE-001','CTL-JBOX-001'):
        b=byid[aid]['boundsM']; gap=abs(16.675-b[4])
        add('wall_contact',aid,gap<=.015,f'gap to rear-wall inner face={gap:.3f}m')
    for aid in ('PWR-TRAY-001','VENT-DUCT-001'):
        b=byid[aid]['boundsM']; above=[l for l in materials['levels'] if l>P[aid][2]]
        underside=min(above)-.44 if above else P[aid][2]+8.5
        gap=underside-b[5]
        add('ceiling_clearance',aid,.20<=gap<=.42,f'asset-to-slab underside gap={gap:.3f}m')
    iso=byid['PWR-ISO-001']['boundsM']; gap=abs((3.08-.12/2)-iso[4])
    add('mounted_contact','PWR-ISO-001_on_backplate',gap<=.015,f'isolator rear face to plate={gap:.3f}m')
    console_top=byid['CTL-CONSOLE-001']['boundsM'][5]
    for aid in ('CTL-BUTTON-001','CTL-GAUGE-001'):
        gap=abs(byid[aid]['boundsM'][2]-console_top)
        add('mounted_contact',f'{aid}_on_console',gap<=.015,f'base-to-console-top gap={gap:.3f}m')
    door=byid['ARC-DOOR-001']['boundsM']; gap=abs((door[1]+door[4])/2+14.0)
    fits=door[0]>=-20.82 and door[3]<=-19.18 and door[2]>=1.48 and door[5]<=4.12
    add('partition_contact','ARC-DOOR-001_in_partition',gap<=.015 and fits,
        f'centre-to-partition gap={gap:.3f}m; within clear opening={fits}')
    # Ten lighting samples: two supported points on each of five levels.
    lights=[o for o in bpy.data.objects if o.type=='LIGHT']
    sample_points=[(-18,-12,1.5),(18,-12,1.5),(-18,-12,-6),(18,12,-6),
                   (-18,12,-13.5),(18,-12,-13.5),(-18,0,-21),(18,0,-21),(-18,0,-31.5),(18,0,-31.5)]
    for i,pt in enumerate(sample_points):
        power=0.0; p=Vector(pt)
        for l in lights:
            if l.data.type not in {'AREA','POINT','SPOT'}: continue
            d=max(1.0,(l.location-p).length); power+=l.data.energy/(d*d)
        add('lighting',f'illumination_sample_{i+1:02d}',power>=20.0,
            f'proxy={power:.1f}; threshold=20; not measured lux')
    # Fifteen representative display/camera targets stay inside the room envelope.
    targets=['AET-CORE-001','AET-CONV-001','CTL-CONSOLE-001','CLG-TANK-001','CLG-PUMP-001',
             'CLG-HX-001','PWR-CAB-001','SEC-SAS-001','ARC-LIFT-001','ARC-STAIR-001',
             'BIO-PLANTER-001','BIO-PLANT-001','CSE-LUMINA-C01','CSE-LUMINA-P01','MEC-ROTOR-001']
    for aid in targets:
        b=byid[aid]['boundsM']; ok=b[0]>=-24 and b[3]<=24 and b[1]>=-17 and b[4]<=17 and b[2]>=-31.5 and b[5]<=6.2
        add('view_and_room',aid,ok,f'centroid={(round((b[0]+b[3])/2,2),round((b[1]+b[4])/2,2))}; inside envelope={ok}')
    # Ten room-logic checks cover key pairings, circulation and grouped equipment.
    def centre(aid):
        b=byid[aid]['boundsM']; return ((b[0]+b[3])/2,(b[1]+b[4])/2)
    def distance(a,b):
        ca,cb=centre(a),centre(b); return math.hypot(ca[0]-cb[0],ca[1]-cb[1])
    d=distance('ARC-DOOR-001','SEC-SAS-001'); add('room_logic','door_to_airlock',d<=6.0,f'centre distance={d:.2f}m; limit=6.0m')
    d=distance('FUR-TABLE-001','FUR-CHAIR-001'); add('room_logic','table_to_chair',3<=d<=5,f'centre distance={d:.2f}m; target=3–5m')
    d=distance('AET-CORE-001','AET-CONV-001'); add('room_logic','core_to_converter',d<=10,f'centre distance={d:.2f}m; limit=10m')
    pc=[distance('AET-CORE-001',f'PC-0{i}') for i in range(1,7)]; ok=min(pc)>=12 and max(pc)<=22
    add('room_logic','photon_array_around_core',ok,f'radial distances={[round(x,2) for x in pc]}m; target=12–22m')
    lc,lp=centre('CSE-LUMINA-C01'),centre('CSE-LUMINA-P01'); ok=abs(lc[0]+lp[0])<=.1 and abs(lc[1]-lp[1])<=.1
    add('room_logic','lumina_pair_framing',ok,f'centres={lc} and {lp}; mirrored across atrium={ok}')
    d=distance('PWR-CAB-001','PWR-ISO-001'); add('room_logic','power_cabinet_to_isolator',d<=7,f'centre distance={d:.2f}m; limit=7m')
    d=distance('BIO-PLANTER-001','BIO-PLANT-001'); add('room_logic','planter_to_tree',d<=4.5,f'centre distance={d:.2f}m; limit=4.5m')
    process=[distance(a,b) for a,b in (('CLG-TANK-001','CLG-PUMP-001'),('CLG-PUMP-001','CLG-HX-001'),('CLG-HX-001','CLG-VALVE-001'))]
    add('room_logic','process_equipment_sequence',max(process)<=4.5,f'adjacent centre distances={[round(x,2) for x in process]}m; max=4.5m')
    fittings=[distance(a,b) for a,b in (('CLG-001','PIPE-ELBOW-001'),('PIPE-ELBOW-001','CLG-TEE-001'),('CLG-TEE-001','CLG-RED-001'),('CLG-RED-001','CLG-SUPPORT-001'))]
    add('room_logic','pipe_fitting_display_row',max(fittings)<=3.5,f'adjacent centre distances={[round(x,2) for x in fittings]}m; max=3.5m')
    lb=byid['ARC-LIFT-001']['boundsM']; ok=lb[0]>6.5 and lb[1]>6.5 and lb[3]<23.5 and lb[4]<16.65
    add('room_logic','lift_foyer_position',ok,f'base bounds stay on top-level east/north floor wing={ok}')
    if len(checks)!=100: raise AssertionError(f'Expected 100 checks, got {len(checks)}')
    return {'title':'HYDRA R2 scene study — 100-pass layout audit','date':'2026-12-04',
            'scope':'Visual blockout only; dimensions and layouts are provisional; no mechanical/electrical/optical or fabrication validation.',
            'checks':checks,'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks),
            'decision':'PASS' if all(c['passed'] for c in checks) else 'REWORK_REQUIRED',
            'method':'100 checks: 45 asset floor-support samples, wall clearance and room-envelope checks; 5 deck/lightwell checks; same-level asset AABB pairs grouped into 5 checks; 10 wall/ceiling/mount interfaces; 10 inverse-square lighting proxies; 15 view envelopes; and 10 grouping/adjacency checks. Lighting proxy is not measured lux; AABB is broad-phase.'}


def main():
    out,roots=cli(); out.mkdir(parents=True,exist_ok=True)
    assets=locate_assets(roots)
    root=reset_scene()
    mats=create_environment(root)
    object_map={}; records=[]
    for aid in EXPECTED:
        objs,col=append_asset(aid,assets[aid],root)
        object_map[aid]=objs
        rec=place_asset(aid,objs,col); rec['sourceBlend']=assets[aid].name
        # Recover source revision from report where available.
        rep=assets[aid].parent/'report.json'
        if not rep.exists(): rep=assets[aid].parent.parent/'report.json'
        if rep.exists():
            try:
                d=json.loads(rep.read_text()); rec['revision']=d.get('revision')
                if 'postSaveAudit' in d: rec['sourceAudit']=d['postSaveAudit']
                elif 'postSaveRecount' in d: rec['sourceAudit']=d['postSaveRecount']
            except Exception: pass
        records.append(rec)
    bpy.context.view_layer.update()
    audit=audit_100(records,object_map,root,mats)
    (out/'100_pass_audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False))
    manifest={'project':'CSE HYDRA-00-ALPHA','scene':'R2 multi-level visual layout study',
              'status':'DRAFT_REVIEW_ONLY','units':'metres','up':'Z','planningUndergroundEnvelopeM':[48,34,33],'renderedSceneEnvelopeM':[48,34,37.5],
              'floorElevationsM':mats['levels'],'assetCount':len(records),'assets':records,
              'limitations':'Asset instances keep source scale; the entry atrium rises to about +6m above the +1.5m top datum, so this layout study extends above the 33m underground planning envelope. Shell geometry is a visual environment. System routes and fictional energy features are illustrative only; interfaces, clearances, physics, structure and fabrication are not validated.'}
    (out/'placement_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
    # Saved review views use Eevee for clean, repeatable architectural previews.
    scene=bpy.context.scene
    engine_ids=set(scene.render.bl_rna.properties['engine'].enum_items.keys())
    if 'BLENDER_EEVEE_NEXT' in engine_ids:
        scene.render.engine='BLENDER_EEVEE_NEXT'
    elif 'BLENDER_EEVEE' in engine_ids:
        scene.render.engine='BLENDER_EEVEE'
    else:
        scene.render.engine='CYCLES'
    eevee=getattr(scene,'eevee',None)
    if eevee is not None and hasattr(eevee,'taa_render_samples'):
        eevee.taa_render_samples=64
    scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=False
    scene.view_settings.view_transform='AgX'
    cameras=[('hero',(52,-70,43),(0,0,-14),76),
             ('top',(0,-1,110),(0,0,-14),64),
             ('section',(30,-67,18),(0,0,-14),72),
             ('foyer',(24,-48,19),(0,0,1.5),50),
             ('controls',(6,-45,1),(0,-13,-3),29),
             ('energy',(14,-48,-7),(0,0,-28),38),
             ('process',(-12,-48,-7),(-14,2,-18.5),30)]
    review_cameras={}
    for name,loc,target,scale in cameras:
        cam=camera('Review Camera | '+name,loc,target,scale); link_obj(cam,root)
        review_cameras[name]=cam
        if not os.environ.get('HYDRA_AUDIT_ONLY'):
            hidden=[]
            if name=='section':
                for o in bpy.data.objects:
                    if o.name.startswith('Floor 1.5 '):
                        o.hide_render=True; hidden.append(o)
                for aid,objs in object_map.items():
                    if abs(P[aid][2]-1.5)<.001:
                        for o in objs:
                            o.hide_render=True; hidden.append(o)
            scene.camera=cam
            scene.render.filepath=str(out/f'{name}.png')
            bpy.ops.render.render(write_still=True)
            for o in hidden: o.hide_render=False
    # Keep all review cameras in the saved project and open on the hero composition.
    scene.camera=review_cameras['hero']
    scene.render.filepath='//'
    scene_path=out/'HYDRA-ALPHA-R2-scene-study.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(scene_path))
    summary={'savedBlendReopened':False,'audit100Passed':audit['passed'],'audit100Failed':audit['failed'],
             'assetCount':len(records),'assetIds':sorted(assets),'reviewCameras':sorted(review_cameras),
             'lightCount':sum(o.type=='LIGHT' for o in bpy.data.objects),'decision':audit['decision']}
    (out/'scene_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
    print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__': main()
