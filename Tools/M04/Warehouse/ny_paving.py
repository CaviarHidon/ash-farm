"""Continuous residential yards and street-facing pavements, in city metres."""
from math import dist, hypot

import ny_lanes as lanes


def _delta(p,q):
    return q[0]-p[0],q[1]-p[1]


def _move(p,v,t):
    return p[0]+v[0]*t,p[1]+v[1]*t


def _cross(u,v):
    return u[0]*v[1]-u[1]*v[0]


def _offset(path,w):
    if not w:
        return list(path)
    normals=[]
    for p,q in zip(path,path[1:]):
        x,y=_delta(p,q)
        n=hypot(x,y)
        normals.append((-y/n,x/n))
    result=[_move(path[0],normals[0],w)]
    for p,(x,y),(u,v) in zip(path[1:],normals,normals[1:]):
        result.append(_move(p,(x+u,y+v),w/(1+x*u+y*v)))
    result.append(_move(path[-1],normals[-1],w))
    return result


def _join(left,right):
    # An acute crossing can consume several samples on one arm.
    while True:
        p,q=left[-1],right[0]
        u,v=_delta(p,left[-2]),_delta(q,right[1])
        d=_delta(p,q)
        a=_cross(d,v)/_cross(u,v)
        b=_cross(d,u)/_cross(u,v)
        if a>=1 and len(left)>2:
            left.pop()
        elif b>=1 and len(right)>2:
            right.pop(0)
        else:
            left[-1]=right[0]=_move(p,u,a)
            return


def _cut(path,d):
    p=path[0]
    while dist(p,path[1])<=d:
        path.pop(1)
    path[0]=_move(p,_delta(p,path[1]),d/dist(p,path[1]))


def _opposite(a,b,inset,sign=1):
    # Where the neighbouring parcel's curb meets a common garden edge.
    x,y=a
    dx,dy=_delta(a,b)
    other=(x+sign*dy,y-sign*dx)
    w=lanes.width(a,other)
    if w:
        seam=list(lanes.line(b,a))
        _join(seam,_offset(lanes.line(a,other),sign*(w+inset)))
        return seam[-1]


def _ring(edges,widths,inset):
    sides=[_offset(lanes.line(*e),w+inset if w else 0.)
           for e,w in zip(edges,widths)]
    corners=[]
    for i,right in enumerate(sides):
        left=sides[i-1]
        _join(left,right)
        a,b=edges[i]
        u,v=edges[i-1]
        p=lanes.node(a)
        if not widths[i-1] and not widths[i]:
            # The outside of a bend falls in the lot with no street on
            # either edge. Bridge the two exposed ends with a rounded curb.
            left[-1]=_opposite(v,u,inset,-1)
            right[0]=_opposite(a,b,inset)
            middle=tuple((3*x+3*y-2*z)/4 for x,y,z in zip(left[-1],right[0],p))
            corners.append([left[-1],middle,right[0]])
            continue
        if not widths[i-1] or not widths[i]:
            # A continuing street can change width at a T junction. Put
            # both lots on the same point of the seam, on the wider side.
            q=_opposite(a,b,inset) if not widths[i] else _opposite(v,u,inset,-1)
            if q and dist(p,q)>dist(p,right[0]):
                left[-1]=right[0]=q
            corners.append([])
            continue
        # Ease the exposed curb, never the shared boundary of two yards.
        p=right[0]
        left.reverse()
        _cut(left,1.95-inset*.8)
        left.reverse()
        _cut(right,1.95-inset*.8)
        middle=tuple((a+2*b+c)/4 for a,b,c in zip(left[-1],p,right[0]))
        corners.append([left[-1],middle,right[0]])
    # Curvature on the inside of a turn can collapse a sample interval.
    # Keep both curb ends fixed and discard the redundant interior sample.
    for side in sides:
        for k in range(len(side)-2,0,-1):
            if min(dist(side[k],side[k-1]),dist(side[k],side[k+1]))<.48:
                side.pop(k)
    return sides,corners


def _walk(d,outer,inner):
    # Zipper the two polylines; trimmed bends need not have equal counts.
    def stations(line):
        lengths=[0.]
        for p,q in zip(line,line[1:]):
            lengths.append(lengths[-1]+dist(p,q))
        return [v/lengths[-1] for v in lengths]+[2.]
    a,b=stations(outer),stations(inner)
    i=j=0
    n=len(outer)
    faces=[]
    while i<n-1 or j<len(inner)-1:
        if a[i+1]<=b[j+1]:
            faces.append((i,i+1,n+j))
            i+=1
        else:
            faces.append((i,n+j+1,n+j))
            j+=1
    d.surface("floor",[(x,y,.106) for x,y in outer+inner],faces)
    d.surface("concrete",[(x,y,z) for z in (0.,.106) for x,y in outer],
              [(k,k+1,k+1+n,k+n) for k in range(n-1)])


def build(d,lot):
    edges=lanes.rim(lot)
    widths=[lanes.width(*e) for e in edges]
    outer,curbs=_ring(edges,widths,0.)
    inner,corners=_ring(edges,widths,1.7)
    yard=[]
    for i,w in enumerate(widths):
        if curbs[i]:
            _walk(d,curbs[i],corners[i])
            yard.extend(corners[i][:-1])
        if w:
            _walk(d,outer[i],inner[i])
        yard.extend(inner[i][:-1])
    centre=tuple(sum(v)/4 for v in zip(*(lanes.node(a) for a,b in edges)))
    n=len(yard)
    d.surface("alluvium",[(x,y,.106) for x,y in yard+[centre]],
              [(n,k,(k+1)%n) for k in range(n)])
