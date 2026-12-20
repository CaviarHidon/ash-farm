"""Wind-sheared, soft-edged sand plumes. All dimensions here are local metres."""
from math import cos, sin, pi
from random import Random
import ny_curve
import ny_lanes
import ny_plan as plan


def build(d, edges):
    rng = Random(5696)
    active = set(edges)
    geo = d.s.groups[d.group]
    geo.sand_uv = []
    geo.density = []

    def plume(x,y,z,length,height,angle,alpha,edge=None):
        # Vary the wind gradient with height. A curving strip catches
        # oblique views and keeps the edges out of focus at eye level.
        verts, faces = [], []
        u0,v0 = rng.random(),rng.random()
        path = None
        if edge:
            if edge not in active:
                return
            a,b = edge
            path = ny_lanes.line(a,b)
            if len(path)==2 and path[0]==plan.metres(a) and path[1]==plan.metres(b):
                path = None
                if a[1]!=b[1]:
                    angle += pi/2
            else:
                span = ny_curve.length(path)
                length = min(length,.94*span)
        cx,sx = cos(angle),sin(angle)
        for j,v in enumerate((0,.12,.31,.55,.78,1)):
            for i in range(13):
                u=i/12
                distance=(u-.5)*length
                curl=length*(.023*sin(2*pi*u+2*v)+.037*cos(4*u-v))
                rise=height*(.64+.36*sin(pi*u))*(1+.13*sin(13*u+v))
                if path is not None:
                    u1,v1,tx,ty = ny_curve.frame(path,span/2+cx*distance-sx*curl)
                    lateral = sx*distance+cx*curl
                    u1,v1 = u1-ty*lateral,v1+tx*lateral
                else:
                    u1,v1 = x+cx*distance-sx*curl,y+sx*distance+cx*curl
                verts.append((u1,v1,z+v*rise))
                geo.sand_uv.append((u0+u*1.18-v*.22, v0+v*.72))
                geo.density.append(alpha*max(0,sin(pi*u))**1.3*max(0,sin(pi*v))**.66*(1.25-v))
                if i and j:
                    a=j*13+i
                    faces.append((a-14,a-13,a,a-1))
        d.surface("windblown",verts,faces)

    # Replay also the retired streets' random draws (including the UV phase),
    # so removing a lane cannot reshuffle the farm, bridges or valley plumes.
    for a,b in plan.roads(plan.lots()[1]):
        x,y = plan.metres(((a[0]+b[0])/2,(a[1]+b[1])/2))
        # Sheltered farm and station square. Denser drifts in the exposed grid.
        if 557<x<693 and -495<y<-299:
            continue
        if rng.random()>(.35 if a[0]<9 else .20):
            continue
        plume(x,y,-.17,rng.uniform(13,30),rng.uniform(.96,3.95),
              rng.uniform(-.22,.22),rng.uniform(.23,.53),(a,b))
    for x,y,z in ((72,635,0),(144,482,0),(672,-546,0),(446,120,.1),
                  (384,120,.02),(744,-442,0),(142,116,0),(227,480,0)):
        for i in range(3):
            plume(x+4*i,y+1.9*i-2.1,z-.19,21+i*4,1.16+i*.87,.16*i-.18,.46)
    # Long, low veils on the exposed floor of the East River cut.
    for k in range(126):
        x=rng.uniform(352,529)
        y=rng.uniform(-146,861)
        plume(x,y,-9.2,rng.uniform(57,167),rng.uniform(5,21),rng.uniform(-.46,.54),rng.uniform(.29,.51))
    for k in range(105):
        x,y=rng.choice(((-59,rng.uniform(20,1340)),(rng.uniform(230,1220),-128),
                        (rng.uniform(160,940),1028),(rng.uniform(117,392),740)))
        plume(x,y,rng.uniform(1,11),rng.uniform(79,210),rng.uniform(8,23),rng.uniform(-.38,.53),.19)

