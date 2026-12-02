"""Additional independent architectural prototype objects."""
import math
def add_details(mesh,box):
    # Switchback circulation: two parallel flights per level, joined by
    # a shared landing, with the arrival at the same end on each level.
    for side in (-1,1):
        for level,(low,high) in enumerate(((-21,-14),(-14,-9),(-9,-4))):
            n=2*math.ceil((high-low)/.34); rise=(high-low)/n; half=n//2
            width=1.8; run=half*.30; z0=-4.5; z1=z0-run
            for flight in (0,1):
                x=side*(30+flight*2.0)
                for i in range(half):
                    top=low+(flight*half+i+1)*rise
                    z=z0-(i+.5)*.30 if flight==0 else z1+(i+.5)*.30
                    box(f'stair_{side}_{level}_{flight}_{i}','ivory_ceramic',(x,top-.12,z),(width,.24,.30),.22)
                # Independent handrails follow the rise, at walking height.
                for edge in (-1,1):
                    xx=x+edge*.85
                    a=(xx,low+flight*half*rise+1.05,z0 if flight==0 else z1)
                    b=(xx,low+(flight+1)*half*rise+1.05,z1 if flight==0 else z0)
                    mesh(f'stair_rail_{side}_{level}_{flight}_{edge}','bronze').tube(a,b,.035,24)
            box(f'turn_landing_{side}_{level}','concrete',(side*31,low+half*rise-.2,z1-1),(3.8,.4,2))
            # Bridge from return flight to the X gallery (near z=-3.9).
            box(f'floor_landing_{side}_{level}','concrete',(side*32,high-.2,-4.2),(1.8,.4,.6))
    # Panoramic control room, observation level.
    box('control_deck','concrete',(30,-9.2,9),(16,.4,10))
    for i in range(8):
        x=23+i*2
        box(f'console_{i}','bronze',(x,-8.5,8),(1.6,1,.8),.15)
        box(f'console_screen_{i}','cyan_emitter',(x,-7.85,8.05),(1.25,.25,.12),.10)
        box(f'control_glass_{i}','blue_glass',(x,-7.2,4.1),(1.88,3.2,.06),.25)
        box(f'control_mullion_{i}','brushed_steel',(x-1,-7.2,4.1),(.12,3.2,.12),.15)
    for side in (-1,1):
        for i in range(8):
            x=side*17;z=-10+i*2.8
            box(f'lamp_{side}_{i}','amber_emitter',(x,-2,z),(.3,.15,1.8),.15)
            box(f'lamp_mount_{side}_{i}','bronze',(x,-1.85,z),(.4,.15,1.9),.2)
        for i in range(4):
            x=side*(24+i*3.5)
            box(f'pump_base_{side}_{i}','concrete',(x,-20.7,9),(2.6,.6,3))
            mesh(f'pump_motor_{side}_{i}','brushed_steel').tube((x,-19.8,8),(x,-19.8,10),.65,64)
            mesh(f'pump_pipe_{side}_{i}','bronze').tube((x,-19.8,10),(x,-17.5,10),.22,48)
