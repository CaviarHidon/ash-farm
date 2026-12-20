"""Eroded park soil and winter-killed tree silhouettes, in ny_services metres.

The lot RNG places trees, salt beds and tents. Shape variation below is
position-seeded so changing the number of branches never moves an entrance.
"""
from math import cos, sin, tau
from random import Random

from station_geometry import add, cross, mul, sub, unit


def shape_seed(x,y):
    return Random(round(x*3079)+round(y*571)*10007)


def ground(p,w,h):
    # The border dissolves into the original gravel pad. Low relief stays
    # below the four walking paths and the baked cracked mud in the NE.
    r=shape_seed(p.x,p.y)
    nx,ny=round(w/1.62),round(h/1.68)
    v=[]
    faces=[]
    for j in range(ny+1):
        for i in range(nx+1):
            edge=i in (0,nx) or j in (0,ny)
            x=(i/nx-.5)*(w-.4)
            y=(j/ny-.5)*(h-.4)
            if edge:
                x+=r.uniform(-.37,.37)
                y+=r.uniform(-.36,.36)
                z=-.018
            else:
                x+=r.uniform(-.43,.43)
                y+=r.uniform(-.44,.44)
                z=.046+.009*sin(1.18*x-.5*y)+r.uniform(-.01,.009)
            k=len(v)
            v.append((x,y,z))
            if i*j:
                a,b,c,d=k-nx-2,k-nx-1,k,k-1
                faces.extend([(a,b,c),(a,c,d)] if r.random()<.5 else [(a,b,d),(b,c,d)])
    p.mesh("park_loam",v,faces)


def bank(p,mat,rim,peak):
    # Round the windward shoulder and cut a shallow scallop on the lee
    # face. Keep the survey's exact footprint so no path narrows.
    r=shape_seed(*peak[:2])
    n=len(rim)
    verts=[]
    for t,bump in ((0,-.042),(.23,0),(.64,0)):
        for a in rim:
            x,y,z=add(a,mul(sub(peak,a),t))
            z+=bump if not t else (peak[2]-a[2])*(r.uniform(-.081,.095)+.085*t)
            verts.append((x,y,z))
    verts.append(peak)
    faces=[]
    for k in range(n):
        for j in (0,n):
            a,b=j+k,j+(k+1)%n
            faces.extend([(a,b,b+n),(a,b+n,a+n)])
        faces.append((2*n+k,2*n+(k+1)%n,3*n))
    p.mesh({"bark":"shale","straw":"park_silt","ochre":"park_silt",
            "sandstone":"sandstone"}.get(mat,"park_loam"),verts,faces)


def spur(p,r,a,b,width,end,steps=5):
    # Tapering limbs with fluted bark. The cross-section remains normal to
    # the branch even on horizontal snags, with a pale splintered end.
    z=unit(sub(b,a))
    x=unit(cross((1,0,0) if abs(z[0])<.85 else (0,1,0),z))
    y=cross(z,x)
    verts=[]
    angle=r.uniform(0,1)
    big=width>.13
    for t,radius in ([(0,width*1.43),(.18,width*.88),(.63,width*.68),(1,end)] if big else [(0,width),(1,end)]):
        origin=add(a,mul(sub(b,a),t))
        if 0<t<1:
            origin=add(origin,mul(x,width*r.uniform(-.41,.52)))
        for i in range(steps):
            q=tau*i/steps+angle+t*.14
            offset=add(mul(x,cos(q)),mul(y,sin(q)))
            verts.append(add(origin,mul(offset,radius*r.uniform(.85,1.09))))
    top=len(verts)-steps
    sides=[(j+i,j+(i+1)%steps,j+(i+1)%steps+steps,j+i+steps)
           for j in range(0,top,steps) for i in range(steps)]
    sides.append(tuple(range(top,top+steps)))
    p.mesh("park_bole",verts,sides)


def snag(p,base,top,tips,scale,extra):
    r=shape_seed(*base[:2])
    x,y,z=base
    # Thick cambium ridges run into a handful of exposed roots.
    spur(p,r,base,top,.204*scale,.057*scale,7)
    for i in range(4):
        a=tau*i/4+r.uniform(-.36,.36)
        q=(x+.78*scale*cos(a),y+.78*scale*sin(a),-.04)
        spur(p,r,(x,y,.63*scale),q,.091*scale,.063*scale,4)
    parents=[(base,top)]
    for lower,upper,tip in tips:
        spur(p,r,lower,upper,.107*scale,.042*scale)
        spur(p,r,upper,tip,.055*scale,.012*scale,4)
        parents.append((lower,upper))
    for a,b in parents:
        for i in range(4 if extra else 2):
            root=add(a,mul(sub(b,a),r.uniform(.62,.97)))
            yaw=i*2.4+r.uniform(-.75,.75)
            size=r.uniform(.83,1.62)*scale
            mid=add(root,mul((cos(yaw),sin(yaw),r.uniform(.29,1.31)),size))
            spur(p,r,root,mid,.051*scale,.023*scale,4)
            for side in (-1,1):
                k=yaw+side*r.uniform(.16,.88)
                tip=add(mid,mul((cos(k),sin(k),r.uniform(.36,1.96)),size*r.uniform(.37,.74)))
                spur(p,r,mid,tip,.025*scale,.006*scale,3)


def tuft(p,x,y,size):
    r=shape_seed(x,y)
    for k in range(11):
        a=r.uniform(0,tau)
        u,v=.38*size*cos(a),.38*size*sin(a)
        blade=size*r.uniform(.42,1.09)
        base=(x+u,y+v,.039)
        mid=add(base,(.21*blade+.22*u,.15*v,.66*blade))
        top=add(base,(.46*blade+u,.5*v,blade))
        across=(.052*size*sin(a),-.052*size*cos(a),0)
        # Two rows over a triangular section keep the split leaf visible
        # from either side without a masked facing card.
        ring=[across,mul(across,-1),(u*.057,v*.057,0)]
        verts=[add(origin,mul(point,scale)) for origin,scale in ((base,1),(mid,.71)) for point in ring]
        p.mesh("park_silt" if k%3 else "park_loam",verts+[top],
               [(i,(i+1)%3,3+(i+1)%3,i+3) for i in range(3)]+
               [(i+3,3+(i+1)%3,6) for i in range(3)])

