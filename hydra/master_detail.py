"""High detail geometric ornaments and machine assemblies for HYDRA master.
All dimensions are artistic, not engineering specifications."""
import math
from itertools import product
def add_master_details(mesh,box):
    def tube(name,mat,a,b,r,n=48):
        mesh(name,mat).tube(a,b,r,n)
    # Radial machined collars and geometric bolt heads on core rings.
    for y in (-17,-12,-7):
        for i in range(96):
            a=math.tau*i/96
            x,z=5.8*math.cos(a),5.8*math.sin(a)
            tube(f'core_bolt_{y}_{i}','brushed_steel',(x,y+.225,z),(x,y+.29,z),.065,6)
            tube(f'core_washer_{y}_{i}','bronze',(x,y+.225,z),(x,y+.24,z),.095,32)
        for i in range(24):
            a=math.tau*i/24
            p=lambda r,h:(r*math.cos(a),h,r*math.sin(a))
            tube(f'core_strut_{y}_{i}','brushed_steel',p(6.03,y),p(7.5,y+.7),.12,64)
            tube(f'core_collar_{y}_{i}','bronze',p(6.12,y+.043),p(6.30,y+.129),.19,64)
    # Ribbed motor housings with end caps, collars and fasteners.
    for side,i in product((-1,1),range(4)):
        x=side*(24+i*3.5); y=-19.8
        for j in range(36):
            a=math.tau*j/36
            xx=x+.64*math.cos(a); yy=y+.64*math.sin(a)
            tube(f'motor_fin_{side}_{i}_{j}','brushed_steel',(xx,yy,8.15),(xx,yy,9.85),.045,24)
        for k,z in enumerate((7.94,10.06)):
            tube(f'motor_flange_{side}_{i}_{k}','bronze',(x,y,z-.06),(x,y,z+.06),.73,96)
            for j in range(16):
                a=math.tau*j/16;xx=x+.67*math.cos(a);yy=y+.67*math.sin(a)
                tube(f'motor_bolt_{side}_{i}_{k}_{j}','brushed_steel',(xx,yy,z-.085),(xx,yy,z+.085),.036,6)
    # Individually modeled console dials, bezels, needles and switches.
    for i in range(8):
        x=23+i*2
        for row,col in product(range(2),range(5)):
            xx=x+(col-2)*.24;yy=-8.17+row*.25
            base=f'dial_{i}_{row}_{col}'
            tube(base+'_bezel','brushed_steel',(xx,yy,7.56),(xx,yy,7.59),.095,64)
            tube(base+'_face','ivory_ceramic',(xx,yy,7.545),(xx,yy,7.56),.078,64)
            a=(row*5+col)*.41
            tube(base+'_needle','bronze',(xx,yy,7.542),(xx+.06*math.cos(a),yy+.06*math.sin(a),7.542),.004,12)
        for j in range(10):
            xx=x+(j-4.5)*.12
            tube(f'switch_{i}_{j}','bronze',(xx,-8.65,7.59),(xx,-8.65,7.50),.035,24)
    # Upper and lower bronze architectural bands on individual pilasters.
    for x,z in product((-20,20),(-13,-6.5,0,6.5,13)):
        for y in (-20,-15,-10,-5,-1.5):
            box(f'pillar_band_{x}_{z}_{y}','bronze',(x,y,z),(2.08,.12,2.08),.15)
    # Relief mosaic: individually modeled tesserae grouped by material.
    for side in (-1,1):
        for row,col in product(range(36),range(120)):
            x=(col-59.5)*.14; y=-8+(row-17.5)*.14
            r=math.hypot(x,y+8)
            mat='bronze' if abs(r-2.1)<.20 or abs(r-1.05)<.12 else ('ivory_ceramic' if (row+col)%7 else 'brushed_steel')
            box(f'mosaic_{side}_{row}_{col}',mat,(x,y,side*21.48),(.132,.132,.045),.14)
