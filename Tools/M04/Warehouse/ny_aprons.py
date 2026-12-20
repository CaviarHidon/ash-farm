"""Street-level curb drops on the edges of the rectangular city pads.

The UE collision mesh and the instanced edging use the same cross-sections.
Coordinates are in ny_plan metres. A walk goes from left to right with its
interior on the left, the same convention as city_pavement.frontages.
"""
from functools import lru_cache
from math import dist

import ny_lanes
import ny_plan as plan


DEPTH=1.057
HALF=.676
FLARE=.842
TOP=.106
LOW=.014


def faces(p,q):
    """Whether the existing straight street carries painted crossings."""
    return p[1] in (-6,3,5,9,15,17,21,35) if p[1]==q[1] else p[0] in (2,5,6,14,20,24)


def outline(lot,w,h):
    x,y=plan.metres(lot)
    x1,y1=x+w*plan.DX-5,y+h*plan.DY-5
    corners=[(x+5,y+5),(x1,y+5),(x1,y1),(x+5,y1)]
    return tuple(zip(corners,corners[1:]+corners[:1]))


def point(a,b,s,t=0):
    length=dist(a,b)
    u,v=(b[0]-a[0])/length,(b[1]-a[1])/length
    return a[0]+s*u-t*v,a[1]+s*v+t*u


@lru_cache(maxsize=1)
def landings():
    import ny_housing
    houses=ny_housing.inventory()[0]
    result={}
    for lot,(w,h,kind) in sorted(plan.lots()[1].items()):
        if lot in houses or kind in ("farm","plaza"):
            continue
        i,j=lot
        for (a,b),(dx,dy),start,n in zip(outline(lot,w,h),((1,0),(0,1),(-1,0),(0,-1)),
                                        (lot,(i+w,j),(i+w,j+h),(i,j+h)),(w,h,w,h)):
            step=plan.DX if dx else plan.DY
            cuts=[]
            for k in range(n):
                p=(start[0]+dx*k,start[1]+dy*k)
                q=(p[0]+dx,p[1]+dy)
                if not faces(p,q) or ny_lanes.width(p,q)!=5 or len(ny_lanes.line(p,q))!=2:
                    continue
                if ny_lanes.node(p)!=plan.metres(p) or ny_lanes.node(q)!=plan.metres(q):
                    continue
                # Keep the two survey marks from lost_city._furniture.
                for at in ((6.91,step-7.12) if p<q else (7.12,step-6.91)):
                    offset=step*k+at-5
                    x,y=point(a,b,offset)
                    # Broadway runs over its old grid on a separate deck.
                    if 148<y<820 and abs(x-288+.3*(y-160))<13:
                        continue
                    if DEPTH+FLARE<offset<dist(a,b)-DEPTH-FLARE:
                        cuts.append(offset)
            if cuts:
                result[a,b]=tuple(cuts)
    return result


def pave(d,lot,w,h,mat):
    """Build a solid-height core and four graded edge strips. At either end
    of a ramp a pair of triangular wings folds up to the full-height curb."""
    edges=outline(lot,w,h)
    marks=landings()
    if not any(e in marks for e in edges):
        return False
    (x,y),(u,v)=edges[0][0],edges[2][0]
    d.block(mat,((x+u)/2,(y+v)/2,.046),(u-x-DEPTH*2,v-y-DEPTH*2,.12))
    for a,b in edges:
        length=dist(a,b)
        profile=[(0.,TOP)]
        for s in marks.get((a,b),()):
            profile.extend(((s-FLARE,TOP),(s-HALF,LOW),(s+HALF,LOW),(s+FLARE,TOP)))
        profile.append((length,TOP))
        for (s,z),(q,r) in zip(profile,profile[1:]):
            left,right=point(a,b,s),point(a,b,q)
            d.surface("concrete",[(*left,-.014),(*right,-.014),(*right,r),(*left,z)],[(0,1,2,3)])
            inside_left=point(a,b,max(s,DEPTH),DEPTH)
            inside_right=point(a,b,min(q,length-DEPTH),DEPTH)
            # The mitre between neighbouring strips bisects the corner.
            roof=[(*left,z),(*right,r),(*inside_right,TOP),(*inside_left,TOP)]
            d.surface("concrete" if min(z,r)<TOP else mat,roof,
                      [(0,1,3),(1,2,3)] if z>r else [(0,1,2),(0,2,3)])
    return True

