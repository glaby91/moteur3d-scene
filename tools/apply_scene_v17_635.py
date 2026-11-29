"""V17.635: remove exactly the obsolete V4b backrests replaced by V608."""
import json
from collections import Counter
from pathlib import Path

def apply_patch(scene):
    path=Path(scene).parent/'instances/v442-corrections.json'
    doc=json.loads(path.read_text(encoding='utf-8-sig'))
    instances=doc['instances']
    prefix='Place/Banc ovale béton/'
    old=[x for x in instances if x.get('parent')==prefix+'V4b Dossier continu']
    new=[x for x in instances if x.get('parent')==prefix+'Dossier béton courbe']
    seats=[x for x in instances if x.get('parent')==prefix+'Assise']
    supports=[x for x in instances if x.get('parent')==prefix+'Piétement']
    expected={f'v4_{n:06d}' for start in range(6628,6724,12) for n in range(start,start+10)}
    if len(old)!=80 or {x['id'] for x in old}!=expected:
        raise ValueError('Unexpected V4b backrest population')
    if len(new)!=80 or len(seats)!=80 or len(supports)!=40:
        raise ValueError('Unexpected preserved bench population')
    if {x['id'] for x in new}!={'v608_bench_backrest_'+x['id'] for x in seats}:
        raise ValueError('V608 replacements do not match seats')
    if Counter(x['rotationY'] for x in old)!=Counter(x['rotationY'] for x in new):
        raise ValueError('V4b/V608 rotations differ')
    if any(x['geometry']!='unit_box' or x['material']!='prp_concrete_raw' for x in old+new):
        raise ValueError('Unexpected backrest geometry/material')
    if len({x['id'] for x in instances})!=len(instances):
        raise ValueError('Duplicate source IDs')
    doc['instances']=[x for x in instances if x['id'] not in expected]
    path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('V17.635: removed 80 V4b boxes / 960 triangles; V608, seats and supports preserved')
