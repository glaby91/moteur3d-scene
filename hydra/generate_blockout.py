"""Standalone HYDRA blockout generator; local Y-up metres, no engine integration.
OBJ source meshes by object, not a native scene package. Python stdlib only."""
import math, json, pathlib, sys
from itertools import product
TAU=math.tau
MASTER_TOLERANCE=.0005
def curve_segments(radius, minimum=12, multiple=1, tolerance=MASTER_TOLERANCE):
    """Chord sagitta <= tolerance for a circular analytic surface."""
    if not math.isfinite(radius) or radius<=0 or tolerance<=0 or multiple<1:
        raise ValueError("Invalid curve specification")
    # asin form avoids cancellation for very large radius/tolerance ratios.
    half_angle=2*math.asin(math.sqrt(min(1.,tolerance/(2*radius))))
    n=max(minimum,math.ceil(math.pi/half_angle))
    return ((n+multiple-1)//multiple)*multiple
BALCONY_SEGMENTS=curve_segments(13.5,192,192)
class Mesh:
    def __init__(self,name,mat):
        self.name=name; self.mat=mat; self.v=[]; self.f=[]
    def quad(self,a,b,c,d):
        k=len(self.v); self.v.extend((a,b,c,d)); self.f.extend(((k,k+1,k+2),(k,k+2,k+3)))
    def box(self,c,s,step=.35):
        # Six outward-oriented gridded surfaces, independent hard edges.
        for axis in range(3):
            u=(axis+1)%3; v=(axis+2)%3
            nu=max(1,math.ceil(s[u]/step)); nv=max(1,math.ceil(s[v]/step))
            for sign in (-1,1):
                def p(i,j):
                    q=list(c);q[axis]+=sign*s[axis]/2;q[u]+=s[u]*(i/nu-.5);q[v]+=s[v]*(j/nv-.5);return tuple(q)
                for i,j in product(range(nu),range(nv)):
                    pts=[p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)]
                    self.quad(*(pts if sign>0 else pts[::-1]))
    def ring(self,y,inner,outer,height,n=192):
        n=curve_segments(outer,n,192) if outer==13.5 else curve_segments(outer,n,4)
        # Closed annulus, radial subdivisions; Y up.
        nr=max(1,math.ceil((outer-inner)/.3)); ny=max(1,math.ceil(height/.3))
        def p(r,h,i):
            a=TAU*i/n; return (r*math.cos(a),h,r*math.sin(a))
        for i in range(n):
            for j in range(nr):
                a=inner+(outer-inner)*j/nr;b=inner+(outer-inner)*(j+1)/nr
                self.quad(p(a,y+height/2,i),p(a,y+height/2,i+1),p(b,y+height/2,i+1),p(b,y+height/2,i))
                self.quad(p(a,y-height/2,i),p(b,y-height/2,i),p(b,y-height/2,i+1),p(a,y-height/2,i+1))
            for j in range(ny):
                a=y-height/2+height*j/ny;b=y-height/2+height*(j+1)/ny
                self.quad(p(outer,a,i),p(outer,b,i),p(outer,b,i+1),p(outer,a,i+1))
                self.quad(p(inner,a,i),p(inner,a,i+1),p(inner,b,i+1),p(inner,b,i))
    def tube(self,a,b,r,n=48):
        # Six-sided fastener heads are intentional polygons, not cylinders.
        if n!=6:n=curve_segments(r,n,4)
        d=[b[i]-a[i] for i in range(3)];l=math.sqrt(sum(x*x for x in d));w=[x/l for x in d]
        cross=lambda x,y:(x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0])
        u=cross(w,(0,1,0) if abs(w[1])<.9 else (1,0,0));m=math.sqrt(sum(x*x for x in u));u=[x/m for x in u];v=cross(w,u)
        def p(t,i):
            k=TAU*i/n;return tuple(a[j]+t*d[j]+r*(u[j]*math.cos(k)+v[j]*math.sin(k)) for j in range(3))
        ns=max(1,math.ceil(l/.3))
        for i,j in product(range(n),range(ns)):
            self.quad(p(j/ns,i),p(j/ns,i+1),p((j+1)/ns,i+1),p((j+1)/ns,i))
        for i in range(n):
            k=len(self.v);self.v.extend((tuple(a),p(0,i+1),p(0,i),tuple(b),p(1,i),p(1,i+1)));self.f.extend(((k,k+1,k+2),(k+3,k+4,k+5)))
def build():
    out=[]
    def mesh(name,mat):
        m=Mesh(name,mat);out.append(m);return m
    def box(name,mat,c,s,step=.35):mesh(name,mat).box(c,s,step)
    box('foundation','concrete',(0,-21.5,0),(80,1,45))
    box('roof','concrete',(0,-.5,0),(80,1,45))
    for sign in (-1,1):
        box('wall_x_'+str(sign),'concrete',(sign*39.5,-11,0),(1,20,45))
        box('wall_z_'+str(sign),'concrete',(0,-11,sign*22),(78,20,1))
    for x,z in product((-20,20),(-13,-6.5,0,6.5,13)):
        box(f'pillar_{x}_{z}','concrete',(x,-11,z),(2,20,2))
    for y in (-4,-9,-14):
        mesh(f'balcony_{y}','ivory_ceramic').ring(y-.2,10,13.5,.4)
        mesh(f'handrail_{y}','bronze').ring(y+1.05,9.95,10.05,.08)
        for i in range(96):
            a=TAU*i/96;x=10*math.cos(a);z=10*math.sin(a)
            mesh(f'baluster_{y}_{i}','bronze').tube((x,y,z),(x,y+1.05,z),.035,12)
        for sign in (-1,1):
            # Join the polygonal balcony exactly at its existing vertices.
            # Grid the bridge radially and transversely; no coplanar overlap.
            for axis,limit in ((0,39.0),(2,21.5)):
                m=mesh(f'gallery_{axis}_{y}_{sign}','concrete')
                n=BALCONY_SEGMENTS; half=9*n//192
                a0=(0 if axis==0 else n//4)+(0 if sign==1 else n//2)
                def point(k,t,h):
                    a=TAU*(a0+k)/n
                    x,z=13.5*math.cos(a),13.5*math.sin(a)
                    if axis==0:x+=(sign*limit-x)*t
                    else:z+=(sign*limit-z)*t
                    return (x,h,z)
                nt=math.ceil((limit-12.5)/.3)
                for k in range(-half,half):
                    for j in range(nt):
                        t,u=j/nt,(j+1)/nt
                        for h,up in ((y,True),(y-.4,False)):
                            pts=[point(k,t,h),point(k+1,t,h),point(k+1,u,h),point(k,u,h)]
                            a,b,c=pts[:3]
                            ny=(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2])
                            m.quad(*(pts if (ny>0)==up else pts[::-1]))
                # Side faces and far end; the inner edge is shared with the balcony.
                for k,reverse in ((-half,True),(half,False)):
                    for j in range(nt):
                        t,u=j/nt,(j+1)/nt
                        pts=[point(k,t,y-.4),point(k,u,y-.4),point(k,u,y),point(k,t,y)]
                        m.quad(*(pts[::-1] if reverse else pts))
                for k in range(-half,half):
                    m.quad(point(k,1,y-.4),point(k+1,1,y-.4),point(k+1,1,y),point(k,1,y))
    for y in (-17,-12,-7):
        mesh(f'core_ring_{y}','bronze').ring(y,5.6,6,.45)
        mesh(f'core_emitter_{y}','cyan_emitter').ring(y+.25,5.7,5.85,.04)
    # Segmented transparent enclosure; opaque frames separate from glass.
    for i in range(32):
        a=TAU*i/32;b=TAU*(i+1)/32
        p=lambda t,y:(6*math.cos(t),y,6*math.sin(t))
        m=mesh(f'glass_{i}','blue_glass')
        for j in range(56):
            lo=-19+j*.25;hi=lo+.25
            m.quad(p(a,lo),p(a,hi),p(b,hi),p(b,lo))
        mesh(f'frame_{i}','brushed_steel').tube(p(a,-19),p(a,-5),.09,24)
    # Sphere uses triangular polar caps and quads between latitude rings.
    m=mesh('aeternium','opal_core'); n=curve_segments(.6,96,4,MASTER_TOLERANCE/2); lat=n//2
    def p(i,j):
        a=TAU*i/n;b=math.pi*j/lat;return (.6*math.sin(b)*math.cos(a),-12+.6*math.cos(b),.6*math.sin(b)*math.sin(a))
    for i in range(n):
        for j in range(1,lat-1):m.quad(p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1))
        k=len(m.v);m.v.extend((p(0,0),p(i+1,1),p(i,1),p(0,lat),p(i,lat-1),p(i+1,lat-1)));m.f.extend(((k,k+1,k+2),(k+3,k+4,k+5)))
    for i in range(12):
        a=TAU*i/12
        q=lambda r,y,t=a:(r*math.cos(t),y,r*math.sin(t))
        mesh(f'artery_{i}','brushed_steel').tube(q(6.1,-16),q(9.5,-18),.35)
        for j,delta in enumerate((-.12,.12)):
            mesh(f'branch_{i}_{j}','bronze').tube(q(9.5,-18),q(12,-19,a+delta),.15)
    from detail import add_details
    add_details(mesh, box)
    from master_detail import add_master_details
    add_master_details(mesh, box)
    return out
def validate(meshes):
    names=set();tri=0
    for m in meshes:
        assert m.name not in names;names.add(m.name)
        assert all(math.isfinite(x) for v in m.v for x in v)
        for a,b,c in m.f:
            assert len({a,b,c})==3 and min(a,b,c)>=0 and max(a,b,c)<len(m.v)
            u=[m.v[b][i]-m.v[a][i] for i in range(3)];v=[m.v[c][i]-m.v[a][i] for i in range(3)]
            cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
            assert sum(x*x for x in cross)>1e-20,m.name
        tri+=len(m.f)
    return {'objects':len(meshes),'triangles':tri,'status':'geometry-only; no native LT2 validation'}
def main():
    out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'hydra-output');out.mkdir(parents=True,exist_ok=True)
    meshes=build();report=validate(meshes)
    (out/'hydra.mtl').write_text("newmtl concrete\nKd .45 .46 .45\nd 1\nillum 2\n\nnewmtl ivory_ceramic\nKd .82 .78 .65\nd 1\nillum 2\n\nnewmtl bronze\nKd .53 .32 .13\nd 1\nillum 2\n\nnewmtl brushed_steel\nKd .55 .59 .62\nd 1\nillum 2\n\nnewmtl blue_glass\nKd .22 .55 .72\nd .25\nillum 2\n\nnewmtl opal_core\nKd .92 .98 1\nd 1\nillum 2\n\nnewmtl cyan_emitter\nKd .15 .8 .9\nd 1\nillum 2\n\nnewmtl amber_emitter\nKd 1 .65 .25\nd 1\nillum 2\n")
    with (out/'hydra.obj').open('w') as f:
        f.write('mtllib hydra.mtl\n')
        offset=1
        for m in meshes:
            f.write(f'o {m.name}\nusemtl {m.mat}\n')
            for v in m.v:f.write('v %.9g %.9g %.9g\n'%v)
            for a,b,c in m.f:f.write(f'f {a+offset} {b+offset} {c+offset}\n')
            offset+=len(m.v)
    (out/'report.json').write_text(json.dumps(report,indent=2));print(report)
if __name__=='__main__':main()
