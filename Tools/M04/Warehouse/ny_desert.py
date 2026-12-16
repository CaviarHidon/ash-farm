"""Dry floodplain and layered badlands around the city. Coordinates in metres."""
from bisect import bisect_right
from math import cos, hypot, sin, tau
from random import Random

import ny_plan as plan


_LAND = [(a*plan.DX,b*plan.DX,c*plan.DY,e*plan.DY)
         for district in plan.LAND.values() for a,b,c,e in district]


def _ease(a,b,x):
    t = max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)


def _distance(x,y):
    return min(hypot(max(a-x,x-b,0),max(c-y,y-e,0)) for a,b,c,e in _LAND)


def _basin(x,y):
    return max(abs(x-834),abs(y+1110))


def _height(x,y):
    if 582<=x<=666 and -474<=y<=-326:
        return -11
    r = _basin(x,y)
    if r<=440:
        return -72
    shore = _distance(x,y)
    if shore<=6:
        return -.3
    broad = sin(x/137+y/252)+.68*cos(y/89-x/147)+.5*sin(y/51+x/63)
    ripple = sin(x/21+y/63+2*sin(y/94))+.44*cos(y/11-x/7)+.2*sin(y/5+x/4)
    # Eroded channels between sandbars and wind-scoured benches.
    z = -.30-min(8.7,(shore-6)*.36)
    z += _ease(26,67,shore)*(.73*ripple+.59*broad)
    # Leave cover over the lower edges of all the ten-metre caissons.
    z = max(-9.60,z)
    for a,b in plan.TUNNELS.values():
        x0,y0=plan.metres(a)
        x1,_=plan.metres(b)
        if x0+6<=x<=x1-6 and abs(y-y0)<17:
            z=min(z,-.54-min(7.8,(x-x0-6)*.31,(x1-x-6)*.31))
    # Three bands of sandstone. Vary the crest in both plan and elevation.
    rim = shore+47*broad+14*ripple
    z += _ease(110,285,shore)*(
        _ease(115,236,rim)*(22+7*broad+4*ripple)
        + _ease(245,372,rim)*(47+13*broad+5*ripple)
        + _ease(392,608,rim)*(92+32*broad+13*ripple))
    z += _ease(560,960,shore)*(140+45*broad+16*ripple)
    if r<515:
        return -72+_ease(440,515,r)*(67+1.7*ripple)
    # Join the caldera without covering its traversable interior.
    if r<650:
        z = min(z,-5+1.7*ripple+_ease(515,650,r)*166)
    return z


def _terrain(d):
    # Sample street edges and the exact square opening over the original map.
    xs = set(range(-60,1501,12)) | {582,666}
    ys = set(range(-650,1791,10)) | {-474,-326}
    for left,right,front,back in _LAND:
        xs.update((left-6,right+6))
        ys.update((front-6,back+6))
    for sign in (-1,1):
        for radius in (416,425,440,455,470,485,500,515):
            xs.add(834+sign*radius)
            ys.add(-1110+sign*radius)
    xs.update(range(-1180,-60,28))
    xs.update(range(1528,2621,28))
    ys.update(range(-2580,-650,25))
    ys.update(range(1815,2891,25))
    xs,ys = sorted(xs),sorted(ys)
    n=len(xs)
    verts=[(x,y,_height(x,y)) for y in ys for x in xs]
    faces=[]
    for j,y in enumerate(ys[:-1]):
        for i,x in enumerate(xs[:-1]):
            if _basin((x+xs[i+1])/2,(y+ys[j+1])/2)<416:
                continue
            a=j*n+i
            faces.extend(((a,a+1,a+n+1),(a,a+n+1,a+n)))
    d.surface("alluvium",verts,faces)

    def ground(x,y):
        i,j = bisect_right(xs,x)-1,bisect_right(ys,y)-1
        u,v=(x-xs[i])/(xs[i+1]-xs[i]),(y-ys[j])/(ys[j+1]-ys[j])
        k=j*n+i
        a,b,c,e=(verts[p][2] for p in (k,k+1,k+n,k+n+1))
        return a*(1-max(u,v))+e*min(u,v)+b*max(0,u-v)+c*max(0,v-u)
    return ground


def _butte(d,rng,ground,x,y,r):
    angle=rng.random()*tau
    sides=7 if r>7 else 5
    ca,sa=cos(angle),sin(angle)
    pts=[]
    for i in range(sides):
        a=tau*(i+rng.uniform(-.21,.21))/sides
        u,v=cos(a)*r,sin(a)*r*rng.uniform(.45,.86)
        pts.append((u*ca-v*sa,u*sa+v*ca,r*rng.uniform(-.11,.11)))
    h=r*rng.uniform(.48,1.28)
    z=ground(x,y)
    low=min(z,min(ground(x+u,y+v) for u,v,_ in pts))-.55*h
    foot=[(x+u,y+v,low) for u,v,_ in pts]
    mat=rng.choice(("sandstone","shale","basalt"))
    strata=((.88,.47,mat),(.78,.57,"shale"),(.94,.68,"sandstone"),(.65,1,mat)) if r>7 else ((.61,.91,mat),)
    walls=[(k,(k+1)%sides,(k+1)%sides+sides,k+sides) for k in range(sides)]
    for size,lift,m in strata:
        top=[(x+size*u+.15*r*lift,y+size*v,z+h*lift+w) for u,v,w in pts]
        cap=[tuple(range(sides,sides*2))] if lift==strata[-1][1] else []
        d.surface(m,foot+top,walls+cap)
        foot=top


def build(d):
    ground=_terrain(d)
    rng=Random(1408)
    corridors = [(*plan.metres(a),*plan.metres(b)) for a,b,_ in plan.BRIDGES.values()]
    corridors.extend((*plan.metres(a),*plan.metres(b)) for a,b in plan.TUNNELS.values())
    corridors.append((672,-1110,672,-560))
    def clear(x,y,r):
        return (_basin(x,y)>456+r and _distance(x,y)>9+r and
                all(x<a-10-r or x>b+10+r or y<c-10-r or y>e+10+r for a,c,b,e in corridors))
    for _ in range(1550):
        x,y=rng.uniform(-605,2050),rng.uniform(-1690,2310)
        gap=_distance(x,y)
        r=rng.uniform(14,81) if gap>188 else rng.uniform(1.2,8.8)
        if clear(x,y,1.25*r):
            _butte(d,rng,ground,x,y,r)
    # Concentrate loose stones and dead brush near the former river banks.
    for _ in range(3600):
        x,y=rng.uniform(-105,1545),rng.uniform(-665,1825)
        if _distance(x,y)>105 or not clear(x,y,6):
            continue
        for i in range(4):
            u,v=x+rng.uniform(-3,3),y+rng.uniform(-3,3)
            _butte(d,rng,ground,u,v,rng.uniform(.16,2.1)/(1+i*.4))
        z=ground(x,y)
        for i in range(6):
            a,h=rng.random()*tau,rng.uniform(.3,1.37)
            d.beam("bark" if i%2 else "brush",(x,y,z-.12),
                   (x+h*.6*cos(a),y+h*.6*sin(a),z+h),.07,.11)
