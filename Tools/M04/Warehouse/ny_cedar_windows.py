"""Structural openings shared between the Cedar shell and the runtime panes.

Axes are local east, north and up in metres. Wall origins lie on the centre
plane of each 14 cm wall. An opening with zero divisions is a passage.
"""
import ny_cedar as site
from ny_plan import world

F,U=site.FLOORS
RIDGE=-2.125
PEAK=4.78
PITCH=.34
EAVE=PEAK-PITCH*3.375
LIGHTS=((8.78,9.76),(11.04,12.02))
# side, centre plane, left/right extent, floor, top, openings, cladding
WALLS=[
    ('south',-1.43,-5.5,1.25,0,6.57,[
        (-5.015,.765,0,2.64,0,0),(-3.30,-.95,U+.61,U+2.65,4,3)],'white'),
    ('south',.07,1.25,5.50,F,6.57,[
        (2.32,4.12,F,F+2.42,0,0),(2.63,3.91,U+.48,U+2.56,2,3)],'coal'),
    ('west',-5.43,-1.36,8.04,F,6.57,[
        (5.05,6.65,F+1.1,F+2.45,2,1),(1.03,3.01,U+.92,U+2.52,3,2)],'white'),
    ('east',1.18,-1.36,0,0,6.57,[],'white'),
    ('east',5.43,.14,8.04,F,6.57,[
        (2.9,4.75,U+.19,U+2.53,3,3)],'coal'),
    ('north',8.11,1.25,5.5,F,6.57,[
        (2.04,3.93,F,F+2.55,0,0),(4.03,5.08,F+.09,F+2.55,2,3),
        (2.18,4.74,U+.58,U+2.53,4,2)],'coal'),
    ('north',8.11,-5.50,1.25,U,6.57,[
        (-3.905,-2.255,U+1.48,U+2.53,2,1)],'white'),
    ('west',-5.43,8.04,12.86,F,EAVE,[],'white'),
    ('east',1.18,8.18,12.86,F,EAVE,[(9.1,12,F+.36,F+2.60,4,3)],'white'),
    ('north',12.93,-5.50,1.25,F,EAVE,[
        (-4.54,-1.58,F+.04,F+2.68,4,3),(-1.58,.27,F,F+2.68,0,0)],'white')
]


def panes(table):
    def emit(point,w,h,columns,rows,kind=6):
        x,y,z=point
        e,n,t=world(site.X+x,site.Y+y,site.Z+z)
        def axis(v):
            return v[1]*100,v[0]*100,v[2]*100
        table.emit((n,e,t),axis(w),axis(h),kind,columns,rows,0)

    for face,plane,_,_,_,_,openings,_ in WALLS:
        side=face in ('east','west')
        for a,b,lo,hi,n,m in openings:
            if n:
                c=(a+b)/2
                span=b-a-.08
                emit((plane,c,(lo+hi)/2) if side else (c,plane,(lo+hi)/2),
                     (0,span,0) if side else (span,0,0),(0,0,hi-lo-.08),n,m)
    # Glazed peak and two pairs of roof lights in the vaulted sitting room.
    emit((RIDGE,12.93,3.985),(4.60,0,0),(0,0,.77),1,1,1)
    for sign in (-1,1):
        for a,b in LIGHTS:
            emit((RIDGE+sign*1.67,(a+b)/2,PEAK-1.67*PITCH+.058),
                 (0,b-a-.04,0),(-sign*1.08,0,1.08*PITCH),1,1)
