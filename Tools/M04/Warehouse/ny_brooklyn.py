"""Compressed Brooklyn crossing above the dry East River.

Stone portals, paired steel catenaries, fan stays and stiffening trusses
adapt the bridge described at https://whc.unesco.org/en/tentativelists/6232 .
"""
from math import cosh
from random import Random

import ny_plan


def bridge(d,a,b):
    x,y=ny_plan.metres(a)
    end,_=ny_plan.metres(b)
    left,right=x+6,end-6
    towers=(x+32,end-32)
    rng=Random(1883)

    def p(u,v,z):
        return u,y+v,z
    def box(m,u,v,z,l,w,h):
        d.block(m,p(u,v,z),(l,w,h))
    def tie(m,a,b,w,t=None):
        d.beam(m,p(*a),p(*b),w,t)
    def voussoir(m,u,profile,depth):
        # Extrude a quadrilateral in the YZ plane, reversing mirrored blocks.
        if sum(v*h-z*w for (v,z),(w,h) in zip(profile,profile[1:]+profile[:1]))<0:
            profile=profile[::-1]
        verts=[p(u+s*depth/2,v,h) for s in (-1,1) for v,h in profile]
        d.surface(m,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

    # Continuous pavement. The original evacuation wrecks occupy the side lanes.
    middle=(left+right)/2
    length=right-left
    box("tarmac",middle,0,-.404,length,12,.808)
    for v in (-5.58,-1.78,1.78,5.58):
        box("rust",middle,v,-1.37,length,.48,1.36)
        box("steel",middle,v,-2.02,length,.72,.15)
    for u in range(left+1,right,4):
        box("dark",u,0,-1.23,.36,12.3,.92)
        for v in (-1.67,1.67):
            if rng.random()<.89:
                d.strip("old_paint",p(u,v,.023),p(u+2.94,v,.023),.133)

    for u in towers:
        # A broad caisson supports staggered sandstone courses. An elevated
        # steel lintel keeps the centre pedestrian promenade open at grade.
        box("shale",u,0,-6.39,8.15,19.36,11.72)
        box("concrete_dark",u,0,-1.65,7.8,18.89,2.25)
        box("rust",u,0,5.72,4.43,15.2,1.37)
        for s in (-1,1):
            for h in (5.13,6.36):
                box("steel",u+2.28*s,0,h,.39,14.6,.19)
            for i in range(-6,7):
                tie("dark",(u+2.26*s,i-.5,5.18),(u+2.26*s,i+.5,6.32),.16)
            for side in (-1,1):
                tie("steel",(u+1.79*s,side*6.72,2.91),(u+1.79*s,side*4.24,5.21),.43)
        for v,w,base in ((-7.93,2.28,-.77),(0,1.68,6.34),(7.93,2.28,-.77)):
            box("concrete_dark",u,v,(23.96+base)/2,4.46,w-.17,23.96-base)
            rows=round((23.96-base)/.86)
            dz=(23.96-base)/rows
            for j in range(rows):
                h=base+dz*(j+.5)
                cuts=[-w/2,(-.23 if j%2 else .23)*w,w/2]
                for lo,hi in zip(cuts,cuts[1:]):
                    stone=rng.choice(("concrete","concrete","ceramic","sandstone","concrete_dark"))
                    box(stone,u,v+(lo+hi)/2,h,4.66+rng.uniform(0,.14),hi-lo-.025,dz-.026)
            for h in (7.6,13.3,22.98):
                box("ceramic",u,v,h,5.09,w+.35,.42)
        for side in (-1,1):
            # Each Gothic jamb starts vertically. The two independently
            # curved half arches meet at a point instead of a circular crown.
            for flank in (-1,1):
                def arc(t,r=0):
                    return side*3.815+flank*(2.975+r)*(1-.41*t*t-.59*t**3),13.5+t*(8.93+r*1.55)
                for i in range(11):
                    lo,hi=i/11,(i+1)/11
                    v,z=arc(lo)
                    w,h=arc(hi)
                    voussoir("concrete",u,[(v,z),(w,h),(w,24),(v,24)],4.58)
                    profile=[arc(lo),arc(hi-.001),arc(hi-.001,.71),arc(lo,.71)]
                    for face in (-1,1):
                        voussoir("ceramic" if i%3 else "sandstone",u+face*2.38,profile,.35)
                for face in (-1,1):
                    box("concrete",u+face*2.39,side*3.815+flank*3.19,10.55,.27,.48,5.38)
        for h,w,l,t,mat in ((24.05,18.6,5.13,.54,"ceramic"),(25.63,18.19,4.77,2.69,"concrete"),
                            (27.14,18.8,5.24,.46,"ceramic"),(27.56,18.45,4.84,.43,"sandstone")):
            box(mat,u,0,h,l,w,t)
        for face in (-1,1):
            for i in range(-7,8):
                if abs(i)>3:
                    box("concrete_dark",u+face*2.41,i*1.16,25.66,.22,.34,1.65)
            box("dark",u+face*2.47,0,25.59,.37,8.66,1.88)
            normal="left" if face<0 else "right"
            d.sign("paper","BROOKLYN  BRIDGE",p(u+face*2.68,0,25.9),.54,normal)
            d.sign("old_paint","1 8 8 3",p(u+face*2.68,0,25.12),.4,normal)
        for side in (-1,1):
            box("rust",u,side*8,28.28,.34,.34,1.39)
            box("fault_amber",u,side*8,29.06,.35,.35,.51)

    for side in (-1,1):
        v=side*5.79
        for z,th in ((.11,.33),(1.49,.21),(2.24,.16)):
            box("rust",middle,v,z,length,.26,th)
        for i in range(length//2):
            u=left+i*2
            box("steel",u,v,1.14,.19,.35,2.4)
            if (i+side)%17:
                tie("rust",(u,v,.26),(u+2,v,1.44),.128)
                tie("steel",(u,v,1.44),(u+2,v,.26),.102)
            if (i+side)%9==0:
                box("fault_amber",u,v,2.45,.22,.29,.19)
        for lateral in (1.94,5.79):
            q=side*lateral
            for tower in towers:
                box("dark",tower,q,28.03,3.42,1.13,.67)
                for direction in (-1,1):
                    reach=min(tower-left if direction<0 else right-tower,38)
                    for k in range(1,11):
                        toe=tower+direction*reach*(.27+.07*k)
                        tie("steel" if k%4 else "rust",(tower+direction*1.5,q,27.92),
                            (toe,q,.64 if lateral<2 else 2.23),.062)
                        box("rust",toe,q,.36,.16,.18,.79)
            for start,stop in ((left,towers[0]),towers,(towers[1],right)):
                centre=(start,stop)==towers
                n=round((stop-start)/2)
                def point(j):
                    f=j/n
                    t=abs(2*f-1) if centre else (f if start==left else 1-f)
                    low=5.87 if centre else 1.62
                    return start+f*(stop-start),q,low+(28.38-low)*(cosh(t)-1)/(cosh(1)-1)
                for j in range(n):
                    u,_,z=point(j)
                    tie("dark",point(j),point(j+1),.266)
                    if j==0:
                        box("rust",u,q,.84,.61,.58,1.81)
                    elif (j+side)%13==0:
                        # Snapped suspenders swing clear of the walking lane.
                        tie("rust",point(j),(u+.26,q+side*.24,z*.79),.065)
                        tie("rust",(u+.26,q+side*.24,z*.79),(u-.08,q,z*.64),.054)
                    else:
                        tie("steel",point(j),(u,q,.25),.057)
                        box("rust",u,q,z,.39,.39,.42)
            box("rust",right,q,.83,.68,.64,1.77)
        # Low deposits broken by tire grooves against the outer rail.
        for u in range(left+5,right-5,11):
            pts=[]
            for j in range(9):
                t=j/4-1
                h=(1-t*t)*rng.uniform(.085,.19)
                for offset,z in ((0,-.012),(.74,h),(1,-.02)):
                    pts.append(p(u+5*t,side*(3.1+offset*2.7+.49*t*t*(1-offset)),z))
            faces=[]
            for i in range(24):
                if i%3!=2:
                    f=(i,i+3,i+4,i+1)
                    faces.append(f if side>0 else f[::-1])
            d.surface("dune_sand",pts,faces)
