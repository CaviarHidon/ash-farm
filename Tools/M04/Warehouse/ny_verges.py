"""Road markings, fixtures and paths using the same metre-space curb plan."""
from math import atan2, cos, degrees, hypot, radians, sin
from random import Random

import ny_curve
import ny_lanes as lanes


def nearest(path,point):
    """Station of the orthogonal projection, including end caps."""
    x,y=point[:2]
    best=(float("inf"),0.)
    along=0.
    for (u,v),(p,q) in zip(path,path[1:]):
        length=hypot(p-u,q-v)
        f=min(1.,max(0.,((x-u)*(p-u)+(y-v)*(q-v))/length**2))
        best=min(best,(hypot(u+f*(p-u)-x,v+f*(q-v)-y),along+length*f))
        along+=length
    return best[1]


def doorstep(home):
    angle=radians(home.yaw)
    return home.x+sin(angle)*home.h/2,home.y-cos(angle)*home.h/2


def courts(d,lot,units):
    # Narrow worn walks lead from the gravel to the shared sidewalk. Leave
    # ruins without paths. Keep the surface just shy of the metal threshold.
    for h in units:
        if h.ruined:
            continue
        a,b=lanes.rim(lot)[h.frontage]
        path=lanes.line(a,b)
        x,y=doorstep(h)
        u,v=ny_curve.frame(path,nearest(path,(x,y)))[:2]
        length=hypot(u-x,v-y)
        width=lanes.width(a,b)
        if length-width<2.48:
            continue
        rng=Random(h.seed*521)
        w=rng.uniform(1.55,2.18)
        tx,ty=(u-x)/length,(v-y)/length
        def p(t):
            return x+tx*t,y+ty*t,.119
        end=length-width-1.30
        n=max(1,round(end/1.62))
        for k in range(n):
            d.strip("floor" if rng.random()<.78 else "concrete",
                    p(k*end/n),p((k+1)*end/n-.045),w)


def furnish(d,a,b):
    import ny_housing
    from lost_city import _wreck
    r=Random(8127+a[0]*773+a[1]*73+int(a[0]==b[0]))
    line=lanes.line(a,b)
    length=ny_curve.length(line)
    half=lanes.width(a,b)
    x0,y0=a
    neighbour=(x0,y0-1) if a[0]!=b[0] else (x0-1,y0)
    doors=[nearest(line,doorstep(unit))
           for lot in (a,neighbour) for unit in ny_housing.inventory()[0].get(lot,())
           if not unit.ruined and lanes.key(*lanes.rim(lot)[unit.frontage])==(a,b)]
    elbows=lanes.layout()[4]
    start=0. if a in elbows else 5.9
    end=length if b in elbows else length-5.9

    def pos(s,t,z):
        x,y,tx,ty=ny_curve.frame(line,s)
        return x-ty*t,y+tx*t,z

    def stripe(lo,hi,t,w,mat):
        n=max(1,round((hi-lo)/1.6))
        verts=[pos(lo+(hi-lo)*i/n,t+off,.037) for i in range(n+1) for off in (-w/2,w/2)]
        d.surface(mat,verts,[(i,i+2,i+3,i+1) for i in range(0,2*n,2)])

    # Through routes retain twin ochre lines. Lanes have a worn broken
    # centre stripe or just a surviving fragment of the outer edge line.
    if half>=4.1:
        for t in (-.15,.15):
            stripe(start,end,t,.098,"old_paint")
    elif r.random()<.69:
        s=start+1
        while s<end-2.5:
            stripe(s,s+2.5,0,.12,"ceramic")
            s+=r.uniform(6.5,8.7)
    if r.random()<.66:
        stripe(start+.7,end-.7,(half-.36)*r.choice((-1,1)),.113,"old_paint")
    if half>3.6 and a not in elbows and r.random()<.22:
        for k in range(-2,3):
            d.strip("paper",pos(5.7,1.22*k,.046),pos(7.32,1.22*k,.046),.44)

    side=r.choice((-1,1))
    # A lamp base just behind the start of a doorway sweep still catches
    # the rounded back of the capsule. Reserve both curbs opposite a door.
    if r.random()<.32:
        s=length*r.uniform(.26,.40)
        s=next((p for p in (s,.22*length,.48*length,.76*length)
                if all(abs(p-u)>3.2 for u in doors)),None)
    else:
        s=None
    if s is not None:
        t=side*(half-.17)
        lean=r.uniform(-.51,.51)
        d.block("concrete_dark",pos(s,t,.33),(.42,.42,.71))
        d.beam("rust",pos(s,t,.56),pos(s+lean,t,5.83),.15)
        d.beam("steel",pos(s+lean,t,5.78),pos(s+lean,t*.53,6.18),.12)
        d.block("ink",pos(s+lean,t*.53,6.14),(.52,.6,.18))
        if r.random()<.53:
            d.block(r.choice(("warm","fault_warm","fault_amber")),pos(s+lean,t*.53,6.02),(.45,.53,.08))
    if half>3.5 and length>31 and r.random()<.12:
        s=length*.62
        if any(abs(s-u)<5.5 for u in doors):
            return
        x,y=pos(s,-side*(half-1),0)[:2]
        _,_,tx,ty=ny_curve.frame(line,s)
        d.orient(x,y,degrees(atan2(ty,tx)))
        _wreck(d,r,x,y,True)
        d.orient(0,0,0)
