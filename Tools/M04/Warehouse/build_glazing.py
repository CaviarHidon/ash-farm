"""Shared, instanced glazing profiles in centimetres. Run with Blender -b."""
from pathlib import Path
import math
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_station import ART, PALETTE, build_material, collection, export_part, make_part
from station_geometry import Station, outward


def frame(s,tri):
    name = "PeakFrame" if tri else "SashFrame"
    # Local +Y maps to -Y after FBX import. The negative Z lip faces the street.
    ring = [(-50,-50),(50,-50),(0,50)] if tri else [(-50,-50),(50,-50),(50,50),(-50,50)]
    n=len(ring)
    def loop(scale,z):
        return [(x*scale,-y*scale,z) for x,y in ring]
    # A folded return, two raised beads and a recessed neoprene seal.
    profiles=[(1,4.8),(1,-4.9),(.99,-6.1),(.956,-6.1),(.944,-4.7),(.944,-1.8),
              (.925,-1.2),(.925,1.2),(.944,1.8),(.944,4.8)]
    for i,(a,b) in enumerate(zip(profiles,profiles[1:]+profiles[:1])):
        mat="rubber" if 5<=i<=7 else "zinc" if i in (1,3) else "steel"
        s.prism(name,mat,loop(*a)+loop(*b),
                [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)])
    if not tri:
        s.box(name,"zinc",(0,49,-5.25),(100,2.4,4.1))


def distant_frames(s):
    # A metal return and a full-depth reveal at street distance. At the
    # skyline only front and back rims need rasterising. Both keep a clear
    # centre; the separate, destructible pane remains at every distance.
    for level in (1,2):
        name="SashStep"+str(level)
        corners=[(-50,-50),(50,-50),(50,50),(-50,50)]
        loops=[(1,4.8),(1,-5.6),(.929,-5.6),(.929,4.8)]
        points=[(a*x,-a*y,z) for a,z in loops for x,y in corners]
        faces=[]
        for j in range(4):
            if level==2 and j in (0,2):
                continue
            a,b=4*j,4*((j+1)%4)
            faces.extend((a+i,a+(i+1)%4,b+(i+1)%4,b+i) for i in range(4))
        s.prism(name,"steel",points,faces)


def shard(s):
    for name,points in (("PeakLite",[(-47,47),(47,47),(0,-47)]),
                        ("GlassFlake",[(-50,36),(27,48),(50,31),(-22,-50)]),
                        ("GlassEdge",[(-50,50),(50,50),(39,33),(12,21),(-8,-50),(-24,23)])):
        n=len(points)
        vertices=[(x,y,t) for t in (-.47,.47) for x,y in points]
        faces=[tuple(range(n)),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
        center=(0,29,0) if name=="GlassEdge" else (0,0,0)
        s.prism(name,"glass",vertices,[outward(vertices,f,center) for f in faces])


def bond(s):
    # One panel in running bond with two half-bats at the ends of odd courses.
    # The continuous backing supplies mortar. Each front face has its own UV
    # island cut from the corresponding brick in the generated kiln atlas.
    for j in range(8):
        for i in range(-(j%2),8):
            x0=max(0,(i+.5*(j%2))*22)+.41
            x1=min(176,(i+1+.5*(j%2))*22)-.41
            z0,z1=j*7.5+.41,(j+1)*7.5-.41
            relief=.86+.23*math.sin(i*53.1+j*71)
            verts=[]
            for inset,depth in ((0,-.1),(0,relief-.23),(.26,relief)):
                verts += [(x-88,30-z,-depth) for x,z in
                          ((x0+inset,z0+inset),(x1-inset,z0+inset),
                           (x1-inset,z1-inset),(x0+inset,z1-inset))]
            faces=[(k+l,k+(l+1)%4,k+4+(l+1)%4,k+4+l) for k in (0,4) for l in range(4)]
            faces.append((8,9,10,11))
            g=s.groups["RunningBond"]
            if not hasattr(g,"face_uvs"):
                g.face_uvs={}
            for k,f in enumerate(faces):
                if k<4:   # Use the normal dominant-axis mapping on vertical returns.
                    continue
                g.face_uvs[len(g.faces)+k]=[((verts[v][0]+88)/176,1-(30-verts[v][1])/240) for v in f]
            s.prism("RunningBond","steel",verts,faces)


if __name__=="__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
    folder=ART/"Glazing"
    folder.mkdir(exist_ok=True,parents=True)
    s=Station()
    frame(s,False)
    frame(s,True)
    distant_frames(s)
    shard(s)
    bond(s)
    materials={key:build_material(key,PALETTE[key]) for key in ("rubber","steel","zinc","glass")}
    coll=collection("Glazing")
    for name,g in s.groups.items():
        if "--frames-only" in sys.argv and not name.startswith("SashStep"):
            continue
        export_part(make_part(name,g,(0,0,0),coll,materials),[],folder)
