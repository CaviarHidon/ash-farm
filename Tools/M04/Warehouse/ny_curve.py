"""Shared metre-space stations for street furniture and pavement details."""
from bisect import bisect_right
from functools import lru_cache
from math import hypot


@lru_cache(maxsize=256)
def _stations(line):
    distances = [0.]
    spans = []
    for (x,y),(u,v) in zip(line,line[1:]):
        dx,dy = u-x,v-y
        span = hypot(dx,dy)
        if span:
            spans.append((x,y,dx/span,dy/span))
            distances.append(distances[-1]+span)
    if not spans:
        raise ValueError("A street needs two distinct points")
    return distances,spans


def length(polyline):
    """Total length along the street centreline, in metres."""
    distances,_ = _stations(tuple(map(tuple,polyline)))
    return distances[-1]


def frame(polyline,distance):
    """Return east, north and a unit tangent at a station along the polyline.

    Positions stay on the segments. Blend the two directions near each bend
    so offset strips meet without a seam. Extend both ends for junction marks.
    """
    distances,spans = _stations(tuple(map(tuple,polyline)))
    i = max(0,min(len(spans)-1,bisect_right(distances,distance)-1))
    x,y,tx,ty = spans[i]
    along = distance-distances[i]
    x,y = x+along*tx,y+along*ty
    remaining = distances[i+1]-distance
    reach = min(6.,.5*(distances[i+1]-distances[i]))
    near = min(along,remaining)
    other = i-1 if along<remaining else i+1
    if near<reach and 0<=other<len(spans):
        _,_,ax,ay = spans[other]
        t = .5*(1-near/reach)
        dx,dy = tx+t*(ax-tx),ty+t*(ay-ty)
        norm = hypot(dx,dy)
        if norm:
            tx,ty = dx/norm,dy/norm
    return x,y,tx,ty
