"""V17.639: replace eight unsupported point sources with physical ceiling fixtures."""
import json
import math
from pathlib import Path

def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def require(ok,msg):
    if not ok: raise ValueError(msg)

def apply_patch(scene):
    scene=Path(scene);root=scene.parent;doc=load(scene)
    # The publisher retains the base revision until every migration succeeds.
    require(doc['revision'] in ('V17.629','V17.638'),'Unexpected base revision')
    z=load(root/'reports/zlight001.json')
    t=load(root/'reports/truck-normals-v638.json')
    require(z.get('afterAuthored')==103 and len(z.get('attached',[]))==32 and len(z.get('removedOrphanCornice',[]))==6,'Z Light 001 prerequisite missing or invalid')
    require(t.get('before')==38994 and t.get('after')==29650 and t.get('flipped')==86 and t.get('duplicatesRemoved')==9344,'Truck V17.638 prerequisite missing or invalid')
    truck=load(root/'geometry/camion-icecream-v17-627.json')
    require(sum(len(m['faces']) for m in truck['meshes'])==29650,'Truck geometry prerequisite mismatch')
    rel='lighting/v8-nine-anomalies.json'
    sectors=[s for s in doc['sectors'] if rel in s.get('lighting',[])]
    require(len(sectors)==1,'Expected one lighting sector');sector=sectors[0]
    owners={o['id']:o for s in doc['sectors'] for f in s.get('instances',[]) for o in load(root/f)['instances']}
    mats={m['id']:m for s in doc['sectors'] for f in s.get('materials',[]) for m in load(root/f)['materials']}
    require('plaza_luminaire_bezel' in mats and 'v633_opal_rib' in mats,'Missing reference materials')
    material=dict(mats['v633_opal_rib']);material.update(id='v639_ceiling_diffuser',baseColor=[.94,.94,.96],emission={'color':[247/255,248/255,251/255],'intensity':.65})
    require(material['id'] not in mats,'Duplicate diffuser')
    data=load(root/rel);ids={f'civic-light-{i:03d}' for i in range(18,26)}
    fixtures=[];report=[]
    for light in data['lights']:
        ident=light['id']
        if ident not in ids: continue
        i=int(ident.rsplit('-',1)[1]);west=i<22;idx=(i-18)%4
        expected=[-38 if west else 38,8.68,[-45,-34,-23,-12][idx]]
        require(light['position']==expected and 'owner' not in light,'Unexpected source '+ident)
        support=owners['v633_floor_structure_01' if west else 'v7_close_east_stair_floor_90']
        require(support['geometry']=='unit_box' and abs(support.get('rotationY',0))<1e-6,'Unsupported slab')
        p=support['position'];size=support['size'];lo=[p[k]-size[k]/2 for k in range(3)];hi=[p[k]+size[k]/2 for k in range(3)]
        x=expected[0] if west else lo[0]+.30;z=expected[2];y=lo[1]
        require(abs(y-8.85)<1e-6 and lo[0]<=x-.20<=x+.20<=hi[0] and lo[2]<=z-.325<=z+.325<=hi[2],'Fixture outside support')
        prefix='v639_ceiling_'+ident.rsplit('-',1)[1];parent='Hall/Luminaires plafonniers/'+prefix
        body={'id':prefix+'_housing','parent':parent,'geometry':'unit_box','material':'plaza_luminaire_bezel','position':[x,y-.06,z],'size':[.40,.12,.65],'rotationY':0}
        diffuser={'id':prefix+'_diffuser','parent':parent,'geometry':'unit_box','material':material['id'],'position':[x,y-.135,z],'size':[.36,.03,.61],'rotationY':0}
        require(body['id'] not in owners and diffuser['id'] not in owners,'Duplicate fixture')
        fixtures.extend([body,diffuser]);light.update(owner=diffuser['id'],localOffset=[0,-.035,0],position=[x,y-.17,z],localDirection=[0,-1,0],coneCos=0.0)
        require(math.dist(light['position'],[diffuser['position'][0],diffuser['position'][1]-.035,diffuser['position'][2]])<1e-8,'Emitter transform')
        report.append({'light':ident,'support':support['id'],'owner':diffuser['id'],'oldPosition':expected,'newPosition':light['position'],'coneCos':0,'direction':[0,-1,0]})
    require(len(report)==8 and len(fixtures)==16,'Missing fixtures')
    ip='instances/v639-ceiling-luminaires.json';mp='materials/v639-ceiling-luminaires.json'
    require(ip not in sector['instances'] and mp not in sector['materials'],'Migration already applied')
    sector['instances'].append(ip);sector['materials'].append(mp)
    dump(root/ip,{'instances':fixtures});dump(root/mp,{'materials':[material]});dump(root/rel,data);dump(scene,doc)
    dump(root/'reports/zlight002.json',{'lights':report,'fixtureObjects':16,'physicalLuminaires':8,'sourcesAdded':0,'sourcesRemoved':0,'unassociatedRemaining':63,'scope':'eight middle-level sources; other sources require individual audit'})
    print('V17.639: 8 downward-facing physical fixtures, 16 opaque boxes, east sources reattached to actual slab')
