"""Small remnants of front and back yards, placed between the new street alignments."""
from math import cos,hypot,radians,sin
from random import Random
import ny_frontage
import ny_lanes as lanes
import ny_verges
import ny_curve

RADIUS = {"tree":1.9,"wall":2.6,"fence":2.8,"utility":2.15,"scrub":1.05}


def locations(lot,units):
    bounds=ny_frontage.limits(lot)
    edges=lanes.rim(lot)
    bounds=[(a,b,z+(2.04 if lanes.width(*e) else .12)) for (a,b,z),e in zip(bounds,edges)]
    corners=[lanes.node(a) for a,_ in edges]
    xs,ys=zip(*corners)
    walks=[]
    boxes=[]
    for u in units:
        t=radians(u.yaw)
        boxes.append((u.x,u.y,cos(t),sin(t),u.w/2,u.h/2,t))
        if not u.ruined:
            door=ny_verges.doorstep(u)
            path=lanes.line(*edges[u.frontage])
            x,y=door
            s=ny_verges.nearest(path,door)
            a,b=ny_curve.frame(path,s)[:2]
            walks.append((x,y,a-x,b-y))
    # A loose row of private enclosures follows a wall, never the old
    # nominal parcel boundary. Keep a clear approach from every curb.
    r=Random(units[0].seed*181+77617)
    placed=[]
    def available(x,y,radius):
        if any(a*x+b*y<z+radius for a,b,z in bounds):
            return False
        for u,v,c,s,w,h,t in boxes:
            dx,dy=x-u,y-v
            across,behind=c*dx+s*dy,c*dy-s*dx
            extra=1.85 if behind< -h else .85
            if hypot(max(0,abs(across)-w),max(0,abs(behind)-h))<radius+extra:
                return False
        for u,v,dx,dy in walks:
            f=min(1,max(0,((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy)))
            if hypot(x-u-f*dx,y-v-f*dy)<radius+2:
                return False
        return all(hypot(x-u,y-v)>radius+w+1.15 for u,v,w in placed)
    for n in range(r.randint(3,7)):
        if n<3:
            kind=r.choice(("wall","tree","utility","fence","tree","wall"))
        else:
            kind=r.choice(("tree","scrub","scrub","scrub","scrub"))
        radius=RADIUS[kind]
        for attempt in range(22):
            x,y=r.uniform(min(xs),max(xs)),r.uniform(min(ys),max(ys))
            if available(x,y,radius):
                u,v,c,s,w,h,t=min(boxes,key=lambda b:hypot(x-b[0],y-b[1]))
                if abs((x-u)*c+(y-v)*s)>w:
                    t+=1.57079633
                placed.append((x,y,radius))
                yield x,y,t+r.uniform(-.16,.16),kind
                break


def build(d,lot,units):
    import ny_yard_props
    r=Random(units[0].seed*43+8819)
    for x,y,yaw,kind in locations(lot,units):
        ny_yard_props.draw(d,r,x,y,yaw,kind)
