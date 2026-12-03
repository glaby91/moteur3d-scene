"""Constructive interior build: 24 bays x four layers, plus four integration layers."""
from itertools import product
def add_rooms(mesh,box):
    def B(n,m,c,s):box(n,m,c,s,.30)
    def T(n,m,a,b,r=.04):mesh(n,m).tube(a,b,r,24)
    passes=[]
    for side,y,z in product((-1,1),(-14,-9,-4),(-17,-11,11,17)):
        p=f'room_{side}_{y}_{z}'
        def b(n,m,x,h,zz,s):B(p+'_'+n,m,(side*x,y+h,z+zz),s)
        def t(n,m,a,b,r=.04):T(p+'_'+n,m,(side*a[0],y+a[1],z+a[2]),(side*b[0],y+b[1],z+b[2]),r)
        b('floor','concrete',29.5,-.2,0,(9,.4,5.8))
        b('ceiling','concrete',29.5,3.45,0,(9,.2,5.8))
        for e in (-1,1):b(f'partition_{e}','ivory_ceramic',29.5,1.6,e*2.85,(9,3.2,.10))
        b('sill','concrete',25.05,.42,0,(.20,.84,5.6))
        b('header','concrete',25.05,3.1,0,(.20,.55,5.6))
        for j in range(5):
            zz=(j-2)*1.1
            b(f'window_{j}','blue_glass',25.05,1.78,zz,(.045,1.88,1.05))
            b(f'window_post_{j}','bronze',25.05,1.78,zz-.55,(.12,1.88,.055))
        passes.append(p+'/shell')
        for i,j in product(range(9),range(6)):b(f'tile_{i}_{j}','ivory_ceramic',25.5+i,.012,(j-2.5)*.95,(.992,.024,.942))
        for i,e in product(range(9),(-1,1)):
            b(f'panel_{i}_{e}','brushed_steel',25.5+i,1.7,e*2.76,(.94,2.65,.06))
            b(f'base_{i}_{e}','bronze',25.5+i,.13,e*2.70,(.99,.22,.07))
        for i in range(4):
            b(f'ceiling_panel_{i}','ivory_ceramic',26.2+i*2,3.26,0,(1.72,.12,4.9))
            b(f'light_{i}','amber_emitter',26.2+i*2,3.17,0,(.10,.055,4.1))
        passes.append(p+'/surfaces')
        for j in range(5):
            x=26.3+j*1.35;n=f'station_{j}'
            if y==-14:
                b(n+'_base','concrete',x,.10,1.95,(1.2,.2,1.25))
                b(n+'_body','brushed_steel',x,1.25,1.95,(1.1,2.1,1.06))
                b(n+'_door','ivory_ceramic',x,1.30,1.40,(1.02,1.9,.06))
                b(n+'_display','cyan_emitter',x,1.75,1.36,(.56,.28,.035))
                b(n+'_handle','bronze',x+.37,1.12,1.32,(.06,.30,.07))
                for k in range(12):b(n+f'_vent_{k}','bronze',x,.37+k*.045,1.36,(.74,.019,.035))
            elif y==-9:
                b(n+'_desk','bronze',x,.52,1.95,(1.2,1,.95))
                b(n+'_top','ivory_ceramic',x,1.04,1.95,(1.24,.08,1.05))
                b(n+'_frame','brushed_steel',x,1.43,2.26,(.98,.65,.16))
                b(n+'_screen','cyan_emitter',x,1.43,2.17,(.89,.54,.025))
                for k in range(10):b(n+f'_key_{k}','brushed_steel',x+(k-4.5)*.085,1.10,1.71,(.064,.035,.07))
                t(n+'_chair','bronze',(x,.05,.85),(x,.48,.85),.07)
                b(n+'_seat','bronze',x,.53,.85,(.56,.13,.56))
                b(n+'_back','ivory_ceramic',x,.85,.58,(.54,.55,.12))
            else:
                b(n+'_bench','bronze',x,.49,1.95,(1.2,.92,.78))
                b(n+'_counter','ivory_ceramic',x,.99,1.95,(1.26,.08,.84))
                for k in range(3):b(n+f'_drawer_{k}','brushed_steel',x,.22+k*.24,1.54,(1.05,.19,.04))
                b(n+'_terminal','cyan_emitter',x,1.27,2.16,(.65,.42,.12))
            t(n+'_service','bronze',(x,2.3 if y==-14 else 1.65,2.35),(x,2.9,2.35),.035)
        passes.append(p+'/equipment')
        for dz in (-2.35,2.35):
            for i in range(2):t(f'tray_{dz}_{i}','brushed_steel',(25.5,2.9,dz+(i-.5)*.19),(37.4,2.9,dz+(i-.5)*.19),.035)
            for i in range(16):b(f'rung_{dz}_{i}','bronze',25.7+i*.70,2.9,dz,(.045,.045,.30))
            t(f'tray_link_{dz}','bronze',(37.4,2.9,dz),(37.4,2.0,dz),.06)
            t(f'trunk_link_{dz}','bronze',(37.4,2.0,dz),(37.4,2.0,0),.06)
        passes.append(p+'/networks')
    for side,y in product((-1,1),(-14,-9,-4)):
        for z in (-17,-11,11,17):
            B(f'portal_{side}_{y}_{z}','bronze',(side*34.05,y+3.1,z),(.20,.20,5.5))
    passes.append('portal integration')
    for side,y in product((-1,1),(-14,-9,-4)):
        for z in (-20,-16,-12,-8,8,12,16,20):
            B(f'walkway_finish_{side}_{y}_{z}','ivory_ceramic',(side*36.5,y+.012,z),(4.85,.024,1.8))
    passes.append('circulation finish')
    for side in (-1,1):
        for z in (-17,-11,11,17):
            T(f'vertical_service_{side}_{z}','bronze',(side*37.4,-19.4,z),(side*37.4,-2,z),.09)
    passes.append('vertical networks')
    for side,y,z in product((-1,1),(-14,-9,-4),(-17,-11,11,17)):
        B(f'portal_lamp_{side}_{y}_{z}','amber_emitter',(side*34,y+2.98,z),(.10,.055,1.6))
    passes.append('portal lighting')
    assert len(passes)==100
    return passes
