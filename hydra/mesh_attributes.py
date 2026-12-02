"""OBJ and native geometry attribute preparation, no decimation."""
import math
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
    l=math.sqrt(sum(x*x for x in a))
    if not l:raise ValueError("Degenerate normal")
    return tuple(x/l for x in a)
def attributes(m):
    # Weld for normal calculation only. Preserve original topology and hard creases.
    face_normals=[]; adjacent={}
    for face in m.f:
        a,b,c=(m.v[i] for i in face); n=unit(cross(sub(b,a),sub(c,a)))
        face_normals.append(n)
        for i in face:
            key=tuple(round(x,8) for x in m.v[i])
            adjacent.setdefault(key,set()).add(n)
    for face,n in zip(m.f,face_normals):
        axis=max(range(3),key=lambda j:abs(n[j]))
        u,v=(axis+1)%3,(axis+2)%3
        corners=[]
        for i in face:
            p=m.v[i]; key=tuple(round(x,8) for x in p)
            # Smooth analytic curves; retain edges sharper than 35 degrees.
            candidates=[q for q in adjacent[key] if sum(a*b for a,b in zip(n,q))>=.819152]
            normal=unit(tuple(sum(q[j] for q in candidates) for j in range(3)))
            if m.name=='aeternium':normal=unit(sub(p,(0,-12,0)))
            corners.append((i,(p[u],p[v]),normal))
        yield corners
def write_obj(meshes,path):
    with path.open('w') as f:
        f.write('mtllib hydra.mtl\n')
        offset=1; attr=1
        for m in meshes:
            f.write(f'o {m.name}\nusemtl {m.mat}\n')
            for v in m.v:f.write('v %.9g %.9g %.9g\n'%v)
            for corners in attributes(m):
                for _,uv,n in corners:
                    f.write('vt %.9g %.9g\n'%uv)
                    f.write('vn %.9g %.9g %.9g\n'%n)
                f.write('f '+' '.join(f'{i+offset}/{attr+j}/{attr+j}' for j,(i,_,_) in enumerate(corners))+'\n')
                attr+=3
            offset+=len(m.v)
