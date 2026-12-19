"""Blender -b --python-exit-code 1 -P Tools/Caldera/build_sentries.py -- --preview

One bind pose per species. Centimetres, X forward, Y left before FBX conversion.
"""
from collections import Counter
import json
from math import cos, sin, tau, pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"ArtSource/Caldera/Sentries"
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE),str(ROOT/"Tools/M04/Warehouse")]
from build_station import Station, make_part, build_material, PALETTE, export_part, collection
from build_basin import LAND
from build_warden import ue
from warden import sweep, pod, skin

MOTH, JELLY, BAT = ("Sentry_"+k for k in ("Lantern","Prism","Ember"))


def membrane(s,g,k,face,nu,nv,fn,d):
    # Explicit cap walls hold up when the player looks along the trailing edge.
    front,back,quads = [],[],[]
    for i in range(nu+1):
        for j in range(nv+1):
            t,u=i/nu,j/nv
            front.append(fn(t,u,0))
            back.append(fn(t,u,-d))
            if i*j:
                a=len(front)-1
                q=(a-nv-2,a-1,a,a-nv-1)
                quads.append(q if k>0 else q[::-1])
    skin(s,g,front,back,quads,face,face)


def lantern(s):
    s.pivot(MOTH,(0,0,0))
    # A ribbed light organ hangs below the thorax, visible from underneath.
    pod(s,MOTH,"jade",(6,0,1),(29,20,20),12)
    pod(s,MOTH,"eclipse",(29,0,3),(16,16,14),10)
    sweep(s,MOTH,"fault_warm",[(-7,0,-3),(-25,0,-12),(-40,0,-18),(-53,0,-21)],
          [11,14,11,3],10)
    for i in range(3):
        x,z,r=-16-i*12,-8-5*i,16-i*1.6
        sweep(s,MOTH,"jade",[(x+4,0,z+4),(x,0,z),(x-3,0,z+1)],
              [r-4,r+1.6,r-3],9)
    for side,k in (("L",1),("R",-1)):
        pod(s,MOTH,"fault_warm",(39,k*10,3),(5,5,6),8)
        sweep(s,MOTH,"bone",[(21,k*3,13),(31,k*12,18),(43,k*17,23),
              (55,k*27,31),(62,k*40,32)],[3.3,3,2.1,1.4,.28],6)
        for i in range(5):
            x,y,z=34+4.5*i,13.4+3.1*i,20+2.55*i
            sweep(s,MOTH,"bone",[(x,k*y,z),(x-4,k*(y+6),z+5),
                  (x-8,k*(y+12-i),z+6-i)],[1.3,1,.16],5)
        for i in range(3):
            x=22-i*10
            sweep(s,MOTH,"eclipse",[(x,k*12,-6),(x-2,k*22,-17),(x+8,k*22,-29),
                  (x+12,k*14,-32)],[3.4,2.9,1.5,.24],5)
            sweep(s,MOTH,"bone",[(x+7,2*k,13),(x,k*9,19),(x-17,k*8,23-i)],
                  [4,6,.37],6)
        g=MOTH+side
        s.pivot(g,(12,k*14,5))

        def fore(t,u,d=0):
            f=sin(pi*t)
            length=(26+56*f)*(1-.88*t**4)
            x=19+31*f+6*t
            z=6+41*t+9*f
            return (x-u*length*.82+d*.58,k*(14+119*t),
                    z-.54*u*length+d+4*sin(u*pi))
        def hind(t,u,d=0):
            length=17+38*sin(pi*t)
            return (-4-68*t-u*length*.65+d*.5,k*(12+71*t-7*u),
                    1-13*t-.7*u*length+d)
        membrane(s,g,k,"jade",16,5,fore,1.5)
        membrane(s,g,k,"eclipse",12,4,hind,1.3)
        sweep(s,g,"bone",[fore(t/10,0) for t in range(11)],
              [6-.53*i for i in range(11)],7)
        for i in range(5):
            t=.055+.164*i
            # Outer spars curve around the sensory eye at mid-chord.
            stop=.26 if i>=3 else 1.
            sweep(s,g,"eclipse",[fore(t+.119*u,u,-.75) for u in (0,.4*stop,.7*stop,stop)],
                  [3.7,2.8,1.8,.33],6)
            sweep(s,g,"bone",[hind(t+.082*u,u,-.8) for u in (0,.48,.97)],
                  [2.4,1.35,.27],5)
        # Curved eye markings, following the contour of the living membrane.
        for r,m,d in [(1.,"eclipse",2.4),(.77,"bone",1.3),(.46,"fault_warm",1.4)]:
            sweep(s,g,m,[fore(.68+.164*r*cos(a),.52+.25*r*sin(a),-2.2)
                  for a in [tau*i/20 for i in range(21)]],[d]*21,5)
        sweep(s,g,"eclipse",[fore(.68,u,-2.5) for u in (.38,.52,.65)],[.32,2.7,.32],6)
        sweep(s,g,"jade",[hind(.68,.4),hind(.96,.5),(-102,k*94,-20),
              (-123,k*87,-31),(-146,k*64,-28)],[(5,8),(6,8),5,4,.34],7)
        pod(s,g,"fault_warm",(-124,k*86,-31),(5,4,4),7)


def polar(r,a,z):
    return (r*cos(a),r*sin(a),z)


def prism(s):
    s.pivot(JELLY,(0,0,0))
    # Hexagonal prism vault, with an exposed suspended star rather than a face.
    sweep(s,JELLY,"geode",[(0,0,z) for z in (-16,1,18,40,47)],[28,65,57,32,12],12)
    sweep(s,JELLY,"aether",[(0,0,z) for z in (-49,-31,-14,0)],[1,19,21,9],6)
    for i in range(6):
        a=tau*i/6
        sweep(s,JELLY,"jade",[polar(r,a,z) for r,z in
              [(4,46),(34,42),(57,28),(72,9),(68,-8)]],
              [8,(17,10),(28,12),(30,9),1],7,(-sin(a),cos(a),0))
        sweep(s,JELLY,"aether",[polar(r,a,z) for r,z in
              [(8,53),(37,48),(62,32),(74,9)]],[.42,3.8,3,.6],5)
        sweep(s,JELLY,"brass",[polar(r,a+.24,z) for r,z in
              [(35,25),(40,53),(33,68),(9,87)]],[9,6,3,.54],6)
        sweep(s,JELLY,"jade",[polar(r,a,z) for r,z in
              [(30,2),(22,-33),(3,-49)]],[8,4,.31],6)
    # The scale on the independently precessing bezel marks six directions.
    ring=JELLY+"Ring"
    s.pivot(ring,(0,0,7))
    for i in range(6):
        a=tau*i/6
        for r,m,width in [(101,"brass",3.3),(96,"lilac",1.2)]:
            sweep(s,ring,m,[polar(r,a+.04+t*.096,7) for t in range(11)],[width]*11,6)
        sweep(s,ring,"geode",[polar(102,a,z) for z in (-12,4,10,26)],
              [.45,6,7,.42],6)
        pod(s,ring,"lilac",polar(107,a,7),(4,4,4),7)
        for j in range(3):
            t=a+.262*(j+1)
            sweep(s,ring,"brass",[polar(100,t,7),polar(107,t,7),polar(112 if j!=1 else 118,t,7)],
                  [2.5,2,.4],5)
    fringe=JELLY+"Fringe"
    s.pivot(fringe,(0,0,-12))
    for i in range(6):
        a=tau*i/6+.19
        end=-100-18*cos(a*3)
        chain=[polar(r,a+q,z) for r,q,z in [(51,0,4),(60,.05,-17),(53,.12,-34),
               (41,.23,-57),(44,.37,-74),(60,.48,end)]]
        sweep(s,fringe,"geode",chain,[7,9,7,5,3,.44],7)
        sweep(s,fringe,"jade",[polar(49,a,1),polar(57,a,-16),
              polar(66,a,-33),polar(61,a,-52)],[(12,13),14,9,.55],6)
        pod(s,fringe,"lilac",chain[-2],(5,5,8),7)
        sweep(s,fringe,"lilac",[chain[3],polar(47,a-.025,-77),
              polar(52,a-.13,end+7)],[2.1,1.13,.3],5)


def ember(s):
    s.pivot(BAT,(0,0,0))
    sweep(s,BAT,"dark",[(x,0,z) for x,z in [(-69,-10),(-46,-5),(-15,0),(9,2),
           (23,3),(37,1)]],[3,12,(15,18),(22,24),(26,23),(15,12)],12,(0,1,0))
    sweep(s,BAT,"rust",[(33,0,2),(39,0,9),(50,0,5),(57,0,-1)],
          [16,18,14,7],9)
    sweep(s,BAT,"signal",[(12,0,-12),(26,0,-19),(44,0,-13)],
          [8,7,.6],7)
    for i in range(4):
        x=15-14*i
        sweep(s,BAT,"rust",[(x+7,0,12),(x,0,25-3*i),(x-22,0,37-4*i)],
              [8,7,.4],6)
    for side,k in (("L",1),("R",-1)):
        # Folded ears, split upper lip and heat fissures between the ribs.
        sweep(s,BAT,"dark",[(32,k*11,9),(32,k*20,24),(22,k*26,36),(12,k*27,45)],
              [(9,11),(13,8),(8,5),.63],7)
        sweep(s,BAT,"rust",[(42,k*20,17),(39,k*22,25),(22,k*26,39)],
              [3.8,5,.3],6)
        pod(s,BAT,"signal",(50,k*10,8),(5,5,3.8),8)
        sweep(s,BAT,"dark",[(39,k*9,-3),(53,k*7,-7),(49,k*6,-21)],
              [6,4,.5],6)
        for i in range(4):
            x=22-10*i
            sweep(s,BAT,"rust",[(x+6,10*k,-4),(x+3,(23-i)*k,-7),
                  (x-2,14*k,-19),(x-10,k*5,-24+i)],
                  [5,4,3.6,.6],6)
            sweep(s,BAT,"signal",[(x+6,18*k,-9),(x+2,15*k,-17),(x-7,k*6,-22)],
                  [1.5,2,.52],5)
        sweep(s,BAT,"dark",[(-24,k*9,-1),(-36,k*23,-17),(-62,k*16,-12),
              (-68,k*15,-18)],[8,6,3,.6],6)
        g=BAT+side
        s.pivot(g,(19,k*15,9))
        # Metacarpals converge at the wrist. The skin scallops between digits.
        tips=[(68,95,34),(15,145,25),(-40,131,13),(-65,98,-2),
              (-72,61,-12),(-33,23,-7)]
        wrist=Vector((37,k*66,25))

        def ray(i,t):
            tip=Vector((tips[i][0],k*tips[i][1],tips[i][2]))
            return wrist.lerp(tip,t)+Vector((5*sin(pi*t),3*k*sin(pi*t),8*sin(pi*t)))
        def web(t,u,d=0):
            j=min(4,int(t*5))
            v=t*5-j
            r=.055+.945*u-((.10 if j==0 else .19)*sin(pi*v)*u*u)
            p=ray(j,r).lerp(ray(j+1,r),v)
            p.z+=d-3.1*sin(pi*v)*sin(pi*r)
            return tuple(p)

        # The sheet order is reversed relative to the ventral lantern wings.
        membrane(s,g,-k,"rust",25,5,web,1.35)
        for j in range(len(tips)):
            sweep(s,g,"dark",[ray(j,t) for t in (0,.27,.68,.95,1.035)],
                  [4,3.5,3,2,.43],6)
            if j<5:
                sweep(s,g,"signal",[web((j+.2)/5,u,-1.7) for u in (.15,.44,.72,.92)],
                      [.37,1.5,1.3,.24],5)
        sweep(s,g,"dark",[(19,15*k,9),(5,33*k,9),(8,44*k,14),wrist,
              (51,68*k,39),(62,62*k,52)],[9,9,7,8,4,.63],8)
        pod(s,g,"signal",(38,67*k,21),(5,5,5),7)
        sweep(s,g,"dark",[(10,k*39,11),(1,k*55,15),(-14,k*57,23)],
              [5,3,.28],6)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.scene.unit_settings.system='METRIC'
    OUT.mkdir(parents=True,exist_ok=True)
    s=Station()
    lantern(s)
    prism(s)
    ember(s)
    coll=collection("Caldera patrols")
    mats,parts,objects={},[],{}
    for name,g in s.groups.items():
        pivot=s.pivots[name]
        for key in g.slots:
            if key not in mats:
                assert (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file(),key
                mats[key]=build_material(key,PALETTE[key] if key in PALETTE else LAND[key])
        counts=Counter(tuple(sorted((u,v))) for f in g.faces for u,v in zip(f,f[1:]+f[:1]))
        assert all(n==2 for n in counts.values()), name
        obj=objects[name]=make_part(name,g,pivot,coll,mats,smooth=True)
        mesh=obj.data
        assert not mesh.validate(verbose=True),name
        mesh.calc_loop_triangles()
        assert all(t.area>1.e-12 for t in mesh.loop_triangles),name
        local=[ue(Vector(v)-Vector(pivot)) for v in g.vertices]
        bounds=[[extreme(axis) for axis in zip(*local)] for extreme in (min,max)]
        export_part(obj,[],OUT)
        parts.append(dict(name=name,file=name+".fbx",pivot=ue(pivot),bounds=bounds,
                          materials=g.slots,triangles=len(mesh.loop_triangles)))
    for n,key in enumerate((MOTH,JELLY,BAT)):
        selected=[part for part in parts if part["name"].startswith(key)]
        assert len(selected)==3
        assert sum(part["triangles"] for part in selected)<8500,key
        assert sum(len(part["materials"]) for part in selected)<=13,key
        for part in selected:
            obj=objects[part["name"]]
            obj.location.y+=3.1*(n-1)
            if part["name"]=="Sentry_PrismRing":
                obj.rotation_euler=(.13,-.27,.18)
    (OUT/"layout.json").write_text(json.dumps(dict(units="cm",axes="Unreal",groups=parts),indent=2)+"\n")
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.region_3d.view_distance=9.
            view.region_3d.view_rotation=Vector((10,0,-2)).to_track_quat("Z","Y")
            view.shading.color_type='MATERIAL'
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Sentries.blend"),compress=True)
    print("SENTRIES_READY",[(p["name"],p["triangles"]) for p in parts])


def preview():
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=10
    scene.cycles.use_denoising=True
    scene.render.resolution_x,scene.render.resolution_y=1730,590
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new("Basin twilight")
    scene.world.color=(.057,.069,.094)
    for p,rgb,power in [((3,3,6),(1,.81,.56),1340),((-3,-3,3),(.4,.8,1),1080),
                         ((-2,4,1),(1,.57,.23),620),((4,0,-3),(.52,.72,1),460)]:
        bpy.ops.object.light_add(type="AREA",location=p)
        light=bpy.context.object
        light.data.energy,light.data.color,light.data.size=power,rgb,4
        light.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(11.,.7,-5.7))
    cam=scene.camera=bpy.context.object
    cam.rotation_euler=(Vector((0,0,-.07))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=9.6
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(OUT/"Sentries.png")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    build()
    if "--preview" in sys.argv:
        preview()
