"""Fictional power facility architectural infill, not engineering design.
Y-up metres. Assemblies and visible connected utility networks."""
import math
def add_architecture(mesh,box):
    def tube(name,mat,a,b,r=.12,n=32):mesh(name,mat).tube(a,b,r,n)
    def B(name,mat,c,s):box(name,mat,c,s,.30)
    for side in (-1,1):
        for i in range(19):
            x=-36+i*4
            B(f'arch_pilaster_{side}_{i}','concrete',(x,-11,side*21.25),(.44,20,.50))
            for j,(lo,hi) in enumerate(((-20,-15),(-13.8,-10),(-9,-5),(-3.8,-1.2))):
                cx=x+1.9
                if cx>38 or (abs(cx)<10 and j in (1,2)):continue
                B(f'arch_panel_{side}_{i}_{j}','ivory_ceramic',(cx,(lo+hi)/2,side*21.39),(3.34,hi-lo,.18))
                for edge in (-1,1):
                    B(f'arch_trim_{side}_{i}_{j}_{edge}','bronze',(cx+edge*1.72,(lo+hi)/2,side*21.25),(.07,hi-lo,.12))
        for y in (-20.7,-14.5,-9.5,-4.5,-1.3):
            B(f'arch_belt_{side}_{y}','brushed_steel',(0,y,side*21.18),(78,.20,.42))
    for i,x in enumerate(range(-36,37,6)):
        B(f'arch_beam_x_{i}','concrete',(x,-1.24,0),(.46,.48,42))
    for j,z in enumerate((-20,-14,-8,0,8,14,20)):
        B(f'arch_beam_z_{j}','concrete',(0,-1.20,z),(78,.40,.40))
    for side in (-1,1):
        for i in range(12):
            z=-19.25+i*3.5
            B(f'arch_coffer_{side}_{i}','ivory_ceramic',(side*11,-1.14,z),(4.8,.28,2.7))
            B(f'arch_coffer_light_{side}_{i}','amber_emitter',(side*11,-1.31,z),(3.8,.06,.12))
        for y in (-4,-9,-14):
            # Service decks begin beyond radial gallery junction; omit overlapping central strip.
            for j,(lo,hi) in enumerate(((-21,-4),(4,21))):
                B(f'arch_deck_{side}_{y}_{j}','concrete',(side*36.5,y-.20,(lo+hi)/2),(5,.40,hi-lo))
                tube(f'arch_deck_rail_{side}_{y}_{j}','bronze',(side*34.05,y+1.05,lo),(side*34.05,y+1.05,hi),.05)
                for k in range(10):
                    z=lo+(hi-lo)*k/9
                    tube(f'arch_deck_post_{side}_{y}_{j}_{k}','bronze',(side*34.05,y,z),(side*34.05,y+1.05,z),.045)
        for j,y in enumerate((-19.4,-16.8,-11.8,-6.8,-2.0)):
            x=side*37.4;r=.19 if j%2 else .28
            tube(f'arch_trunk_{side}_{j}','brushed_steel',(x,y,-20),(x,y,20),r,64)
            for i,z in enumerate(range(-18,19,3)):
                tube(f'arch_collar_{side}_{j}_{i}','bronze',(x,y,z-.07),(x,y,z+.07),r+.05)
                B(f'arch_bracket_{side}_{j}_{i}','brushed_steel',(side*38.2,y-.30,z),(1.6,.18,.24))
        for i,z in enumerate((-18,-12,-6,6,12,18)):
            tube(f'arch_riser_{side}_{i}','bronze',(side*37.4,-20.4,z),(side*37.4,-2,z),.14,48)
    mesh('arch_collector_ring','brushed_steel').ring(-19,12,12.35,.35)
    for i in range(12):
        a=math.tau*i/12
        def p(r,y,t=a):return (r*math.cos(t),y,r*math.sin(t))
        B(f'arch_node_plinth_{i}','concrete',p(13.6,-20.8),(1.8,.4,1.8))
        tube(f'arch_node_body_{i}','brushed_steel',p(13.6,-20.6),p(13.6,-18.5),.62,64)
        tube(f'arch_node_feed_{i}','bronze',p(12.1,-19),p(13.6,-19),.20,48)
        tube(f'arch_node_cap_{i}','cyan_emitter',p(13.6,-18.5),p(13.6,-18.42),.50,64)
    # Distribution banks and control cabinets on foundation, outside stair footprint.
    for side in (-1,1):
        for i,z in enumerate((-17,-13,13,17)):
            x=side*34
            B(f'arch_cab_base_{side}_{i}','concrete',(x,-20.88,z),(2.8,.24,2.8))
            B(f'arch_cab_body_{side}_{i}','brushed_steel',(x,-19.45,z),(2.45,2.62,2.35))
            for j in range(3):
                zz=z+(j-1)*.72
                B(f'arch_cab_door_{side}_{i}_{j}','ivory_ceramic',(x-side*1.245,-19.45,zz),(.06,2.36,.68))
                B(f'arch_cab_handle_{side}_{i}_{j}','bronze',(x-side*1.30,-19.35,zz+.23),(.08,.30,.055))
                B(f'arch_cab_indicator_{side}_{i}_{j}','cyan_emitter',(x-side*1.29,-18.48,zz),(.04,.06,.16))
                for k in range(6):
                    B(f'arch_cab_vent_{side}_{i}_{j}_{k}','bronze',(x-side*1.29,-20.28+k*.07,zz),(.035,.025,.42))
            tube(f'arch_cab_feed_{side}_{i}','bronze',(x,-18.14,z),(x,-17.4,z),.11)
            tube(f'arch_cab_feed_h_{side}_{i}','bronze',(x,-17.4,z),(side*37.4,-17.4,z),.11)
            tube(f'arch_cab_feed_v_{side}_{i}','bronze',(side*37.4,-17.4,z),(side*37.4,-16.8,z),.11)
        # Main fictional output branches, connected to collector and side trunks.
        for j,z in enumerate((-2,2)):
            x0=side*math.sqrt(12.15**2-z*z)
            tube(f'arch_output_{side}_{j}','brushed_steel',(x0,-19,z),(side*37.4,-19,z),.23,64)
            tube(f'arch_output_joint_{side}_{j}','bronze',(side*37.4,-19,z),(side*37.4,-19.4,z),.24)
        # Ventilation runs in ceiling service zone.
        for j,z in enumerate((-11,11)):
            B(f'arch_duct_{side}_{j}','brushed_steel',(side*27,-2,z),(22,.65,.85))
            for k in range(7):
                x=side*(17+k*3)
                B(f'arch_duct_flange_{side}_{j}_{k}','bronze',(x,-2,z),(.08,.75,.95))
                B(f'arch_duct_grille_{side}_{j}_{k}','brushed_steel',(x,-2.36,z),(.7,.08,.56))
    # Outer balcony railings, portals kept clear around radial bridges.
    for y in (-4,-9,-14):
        for i in range(192):
            a=math.tau*i/192;b=math.tau*(i+1)/192
            if min(abs((i+.5)-k*48) for k in range(5))<10:continue
            def q(t,h):return (13.42*math.cos(t),h,13.42*math.sin(t))
            tube(f'arch_outer_rail_{y}_{i}','bronze',q(a,y+1.05),q(b,y+1.05),.045,16)
            if i%3==0:tube(f'arch_outer_post_{y}_{i}','bronze',q(a,y),q(a,y+1.05),.035,16)
