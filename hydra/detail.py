"""Additional independent architectural prototype objects."""
import math
def add_details(mesh,box):
    # Stair towers in the four corners outside the circular observation hall.
    for side in (-1,1):
        for level,(low,high) in enumerate(((-21,-14),(-14,-9),(-9,-4))):
            n=math.ceil((high-low)/.17);rise=(high-low)/n
            for i in range(n):
                y=low+(i+1)*rise
                x=side*30;z=-18+(i+.5)*.30
                box(f'stair_{side}_{level}_{i}','ivory_ceramic',(x,y-.12,z),(3.5,.24,.30),.22)
            box(f'landing_{side}_{level}','concrete',(side*30,high-.2,-18+n*.30+1.5),(3.5,.4,3))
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
