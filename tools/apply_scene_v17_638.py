"""V17.638: truck-only winding repair and exact oriented face deduplication."""
import collections
import hashlib
import json
from pathlib import Path

GEOMETRY = 'geometry/camion-icecream-v17-627.json'
BASE_SHA = 'e4a6667e9c7c133f5c664097677824dcede46742f0953ef099dee2fb1db75318'
FLIPS = {
    'geo_icecream_cream_paint': [255,256,257,587,588,589,881,883,1214,1216],
    'geo_icecream_turquoise_enamel': [339,1052,1789,2503,2784,3188,3189,3190,3191,3204,3205,3206],
    'geo_icecream_headlamp_glass': list(range(64)),
}
DUPLICATES = {'geo_icecream_wheel_metal':4105, 'geo_icecream_rubber_black':5239}

def need(ok, message):
    if not ok: raise ValueError(message)

def dump(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def apply_patch(scene):
    root=Path(scene).parent; path=root/GEOMETRY
    raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==BASE_SHA,'Unexpected truck geometry; refusing index-based repair')
    data=json.loads(raw); report=[]
    for mesh in data['meshes']:
        ident=mesh['id']; faces=mesh['faces']; before=len(faces)
        vertices=mesh['vertices']; uv=mesh['uv']; normals=mesh.get('normals')
        need(len(uv)==len(vertices) and (normals is None or len(normals)==len(vertices)), 'Invalid attributes')
        attrs=[(tuple(v),tuple(uv[i]),tuple(normals[i]) if normals is not None else ()) for i,v in enumerate(vertices)]
        counts=collections.Counter(i for face in faces for i in face)
        flip=FLIPS.get(ident,[])
        for idx in flip:
            face=faces[idx]; need(len(set(face))==3,'Repeated index')
            if normals is not None:
                for i in face:
                    need(counts[i]==1,'Shared normal must not be changed')
                    normals[i]=[-x for x in normals[i]]
            face[1],face[2]=face[2],face[1]
        # Only exact matches, preserving cyclic winding and all authored attributes.
        seen=set(); keep=[]
        for face in faces:
            a=tuple(attrs[i] for i in face)
            key=min(a,a[1:]+a[:1],a[2:]+a[:2])
            if key not in seen: seen.add(key); keep.append(face)
        removed=before-len(keep)
        need(removed==DUPLICATES.get(ident,0),'Unexpected duplicate count: '+ident)
        mesh['faces']=keep
        # All original vertex/UV arrays remain unchanged; no new geometry.
        report.append({'mesh':ident,'before':before,'after':len(keep),'flipped':flip,'duplicatesRemoved':removed})
    need(sum(r['before'] for r in report)==38994,'Unexpected truck triangle count')
    need(sum(r['after'] for r in report)==29650,'Unexpected final triangle count')
    dump(path,data)
    dump(root/'reports/truck-normals-v638.json',{'baseSHA256':BASE_SHA,'meshes':report,'before':38994,'after':29650,'flipped':86,'duplicatesRemoved':9344,'scope':'truck only; ambiguous interior and wheel orientations preserved'})
    print('V17.638 truck: 86 windings corrected, 9344 strict duplicates removed, 29650 faces retained')
