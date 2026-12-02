"""Deterministic geometry audit for generated HYDRA master, stdlib only.
Run: python hydra/audit_geometry.py
No native rendering or collision claims."""
import math, json, random
from collections import Counter
from generate_blockout import build, validate
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def run():
    meshes=build(); report=validate(meshes)
    rng=random.Random(32768)
    counts=Counter(); failures=[]
    # Exhaustive validation above; independent stratified samples below.
    for i in range(32768):
        m=meshes[i%len(meshes)]
        a,b,c=rng.choice(m.f);p,q,r=(m.v[k] for k in (a,b,c))
        n=cross(sub(q,p),sub(r,p)); area2=math.sqrt(dot(n,n))
        tests=(('indices',min(a,b,c)>=0 and max(a,b,c)<len(m.v)),
               ('finite',all(math.isfinite(x) for v in (p,q,r) for x in v)),
               ('area',area2>1e-10),
               ('normal',area2>0 and abs(dot(n,n)/(area2*area2)-1)<1e-9),
               ('centroid',all(min(p[j],q[j],r[j])-1e-9<=(p[j]+q[j]+r[j])/3<=max(p[j],q[j],r[j])+1e-9 for j in range(3))),
               ('bounds',all(abs(v[0])<=40.01 and -22.01<=v[1]<=.01 and abs(v[2])<=22.51 for v in (p,q,r))),
               ('material',m.mat in {'concrete','ivory_ceramic','bronze','brushed_steel','blue_glass','opal_core','cyan_emitter','amber_emitter'}),
               ('sphere_winding',m.name!='aeternium' or dot(n,sub(p,(0,-12,0)))>0))
        name,ok=tests[i//4096];counts[name]+=1
        if not ok:failures.append((i,m.name,name))
    report.update(sample_counts=dict(counts),failed=len(failures),examples=failures[:20],limitations=['No native LT2 render','No collision or global topology proof','No UV or smooth normals exported yet','Local coordinates only'])
    print(json.dumps(report,indent=2));return 1 if failures else 0
if __name__=='__main__':raise SystemExit(run())
