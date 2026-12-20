"""Fit rigid homes inside the street bounds, with room for porches and paths."""
from dataclasses import replace
from functools import lru_cache
from math import atan2, cos, degrees, hypot, radians, sin
from random import Random

import ny_lanes as lanes
import ny_plan


@lru_cache(maxsize=1)
def _ramps():
    import ny_transit
    # Only the bank carrying the access ramp needs additional setback for
    # projecting window units, shutters, pipes and balconies.
    sides=set()
    for _,_,path in ny_transit.ramps():
        (x,y,_),(u,v,_)=path[:2]
        i,j=int(x//ny_plan.DX),int(y//ny_plan.DY)
        if x==u:
            side=3 if x/ny_plan.DX-i<.5 else 1
        else:
            side=0 if y/ny_plan.DY-j<.5 else 2
        sides.add(lanes.rim((i,j))[side])
    return sides


def limits(lot):
    """Interior supporting lines for the four sides, including the inward
    crest of each curved curb. A shared yard needs no street reservation.
    """
    result=[]
    for a,b in lanes.rim(lot):
        path=lanes.line(a,b)
        x,y=path[0]
        u,v=path[-1]
        length=hypot(u-x,v-y)
        nx,ny=(y-v)/length,(u-x)/length
        k=max(nx*i+ny*j for i,j in path)
        result.append((nx,ny,k+(7.55 if (a,b) in _ramps() else lanes.width(a,b))))
    return result


def _centres(bounds,axis,w,h,gap):
    """Feasible translations of a rotated envelope via half-plane intersection."""
    c,s=axis
    planes=[(x,y,z+gap+.5*(w*abs(x*c+y*s)+h*abs(y*c-x*s))) for x,y,z in bounds]
    pts=[]
    for i,(a,b,k) in enumerate(planes):
        for u,v,l in planes[:i]:
            det=a*v-b*u
            if abs(det)<1e-6:
                continue
            x,y=(k*v-l*b)/det,(l*a-k*u)/det
            if all(x*r+y*t>=f-1e-7 for r,t,f in planes):
                pts.append((x,y))
    return pts


def _slider(bounds,x,y,c,s,w,h,angle):
    """Possible offsets along the depth axis for an individual building."""
    u,v=cos(angle),sin(angle)
    left,right=-20.,20.
    for nx,ny,k in bounds:
        clearance=nx*x+ny*y-k-.78-.5*(abs(nx*u+ny*v)*w+abs(ny*u-nx*v)*h)
        rate=ny*c-nx*s
        if rate>1e-6:
            left=max(left,-clearance/rate)
        elif rate< -1e-6:
            right=min(right,-clearance/rate)
        elif clearance<0:
            return 1.,0.
    return left,right


def place(lot,units):
    """Choose the street a row actually faces. Preserve the whole floor plan,
    and slide each half independently relative to its neighbour.
    """
    r=Random(units[0].seed*643+473)
    bounds=limits(lot)
    pair=len(units)==2
    gap=2.5 if pair else 0.
    width=sum(h.w for h in units)+gap
    depth=max(h.h for h in units)
    best=None
    for side,(a,b) in enumerate(lanes.rim(lot)):
        if not lanes.width(a,b):
            continue
        nx,ny,_=bounds[side]
        street=atan2(-nx,ny)
        # A mixture of buildings following the street and older oblique lots.
        bias=r.uniform(-10,10)
        priority=r.uniform(0.,.12)+.06*(len(lanes.line(a,b))>2)
        for yaw in (street+radians(bias),street,round(degrees(street)/90)*radians(90)):
            c,s=cos(yaw),sin(yaw)
            low,high=.56,1.
            for _ in range(6):
                scale=(low+high)/2
                w=max(23.5 if pair else 14.,scale*width)
                h=max(11.6,scale*depth)
                if _centres(bounds,(c,s),w,h,1.23):
                    low=scale
                else:
                    high=scale
            score=low+priority+.07*(yaw!=street and abs(yaw-street)>.035)-.10*abs(yaw-street)
            if not best or score>best[0]:
                best=score,side,yaw,low
    _,side,yaw,scale=best
    c,s=cos(yaw),sin(yaw)
    w=max(23.5 if pair else 14.,scale*width)*r.uniform(.91,1)
    h=max(11.6,scale*depth)
    pts=_centres(bounds,(c,s),w,h,1.23)
    if not pts:
        # Short, pinched parcels prefer the orientation with the largest fit.
        candidates=[]
        for i,(a,b) in enumerate(lanes.rim(lot)):
            if not lanes.width(a,b):
                continue
            for off in range(-24,25,4):
                angle=radians(i*90+off)
                for k in range(6):
                    w0,h0=(23.7 if pair else 14.)-.7*k,12.-.29*k
                    pts=_centres(bounds,(cos(angle),sin(angle)),w0,h0,.95)
                    if pts:
                        candidates.append((k,abs(off),i,angle,w0,h0,pts))
                        break
        assert candidates,lot
        _,_,side,yaw,w,h,pts=min(candidates)
        c,s=cos(yaw),sin(yaw)
    x0,y0=map(lambda z:sum(z)/len(z),zip(*pts))
    u,v=r.choice(pts)
    t=r.uniform(.12,.82)
    x0,y0=x0+t*(u-x0),y0+t*(v-y0)
    split=max(.47,min(.53,units[0].w/(width-gap))) if w<28 else r.uniform(.445,.555)
    widths=((w-gap)*split,(w-gap)*(1-split)) if pair else (w,)
    arranged=[]
    for n,(home,dw) in enumerate(zip(units,widths)):
        dx=(1 if n else -1)*(w-dw)/2
        x,y=x0+dx*c,y0+dx*s
        dh=min(h,max(11.2,h*home.h/depth*r.uniform(.9,1)))
        delta=r.uniform(-1,1)*min(.076,1.34/dh) if pair else 0.
        for turn in (yaw+delta,yaw):
            lo,hi=_slider(bounds,x,y,c,s,dw,dh,turn)
            if lo<=hi:
                break
        assert lo<=hi,(lot,dw,dh)
        # Unequal setbacks on adjoining houses break the continuous wall.
        step=lo+(hi-lo)*r.uniform(.06,.94)
        arranged.append(replace(home,x=x-s*step,y=y+c*step,w=dw,h=dh,
                                yaw=degrees(turn),frontage=side))
    return arranged
