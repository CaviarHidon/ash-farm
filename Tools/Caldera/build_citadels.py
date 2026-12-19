"""Blender -b --factory-startup --python-exit-code 1 -P Tools/Caldera/build_citadels.py -- --preview

The split-dome observatory and the paired induction furnace. Coordinates are
basin-local centimetres. The parasite is a third mesh with the same origin.
"""
import json
from math import cos, degrees, hypot, pi, radians, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"ArtSource/Caldera/Citadels"
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT/"Tools"/p) for p in ("M04/Warehouse", "Caldera", "Fauna")]
from build_station import build_material, PALETTE, collection, export_part, make_part
from build_basin import LAND
from station_geometry import Station
from sanctum import solid, arc
import rim


DOME, SPIRE, BLIGHT = "CitadelDome", "CitadelSpire", "CitadelBlight"
SITES = {DOME: (9100, 17800), SPIRE: (-14500, -12500)}


def polar(r, a, z):
    return Vector((r*cos(a), r*sin(a), z))


def line(a, b, n):
    return [a+(b-a)*i/n for i in range(n+1)]


class Works(Station):
    """Each monument has an open ground floor following the original landscape."""
    def __init__(self):
        super().__init__()
        self.survey = rim.Survey()
        self.random = Random(12317)
        self.occupied = list(rim.keepouts())
        self.bounds = {}

    def site(self, name):
        self.site_name = name
        self.x, self.y = SITES[name]
        # Full footprint checks against swept flock, survey and path envelopes.
        # Both centres lie clear of the inner hall and of the perimeter aqueducts.
        r = 3260 if name==DOME else 2950
        for x, y, w, label in self.occupied:
            if max(abs(self.x-x*100), abs(self.y-y*100)) < r+w*100:
                raise ValueError(f"{name} overlaps reserved area {label}")
        if next(self.survey.obstacles(self.x, self.y, 2400), None) is not None:
            raise ValueError(f"Check the terrain under {name}")
        self.bounds[name] = r
        self.clearance = max(self.survey.ground(self.x+i,self.y+j)
                             for i in range(-120,121,40) for j in range(-2400,2401,40))+300
        for k in range(-2400,2401,40):
            if next(self.survey.obstacles(self.x, self.y+k, 75), None) is not None:
                raise ValueError("Existing obstacle on ground-level tour")

    def ground(self, p):
        return self.survey.ground(self.x+p[0], self.y+p[1])

    def prism(self, group, mat, verts, faces):
        g = group or self.site_name
        xs, ys, zs = zip(*verts)
        if max(map(abs, (*xs, *ys))) > self.bounds[self.site_name]:
            raise ValueError(("Outside reserved site", g, mat, max(xs), min(ys)))
        if min(zs) < self.clearance:
            if min(xs)<124 and max(xs)>-124:
                raise ValueError(("Tour obstructed", g, mat, min(zs)))
        super().prism(g, mat, [(x+self.x,y+self.y,z) for x,y,z in verts], faces)

    def ring(self, z, r, w, h, m, a=0, sweep=tau, n=64):
        arc(self, "", m, (0,0,z), r, r+w, h, degrees(a), degrees(sweep), n, floor=True)

    def post(self, p, start, end, r, top, m, n=8, lean=(0,0)):
        solid(self, "", m, *[[(p[0]+rad*cos(i*tau/n)+lean[0]*t, p[1]+rad*sin(i*tau/n)+lean[1]*t, z)
                               for i in range(n)] for t, rad, z in ((0,r,start), (1,top,end))])

    def box_at(self, r, a, z, size, m, bevel=0):
        self.box("", m, polar(r,a,z), size, bevel, (0,0,degrees(a)))


def tube(s, group, mat, points, widths, n=8):
    """Swept tubing. Parallel-transport the frame through vertical tangents."""
    v, f = [], []
    u = None
    for i,p in enumerate(points):
        axis = (points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        if u is None:
            u = axis.orthogonal().normalized()
        else:
            u = (u-u.dot(axis)*axis).normalized()
        b = axis.cross(u)
        w = widths[i] if isinstance(widths, list) else widths
        v.extend(tuple(p+w*(u*cos(j*tau/n)+b*sin(j*tau/n))) for j in range(n))
        if i:
            for j in range(n):
                a, c = (i-1)*n+j, (i-1)*n+(j+1)%n
                f.append((a,c,c+n,a+n))
    f.extend([tuple(reversed(range(n))), tuple(range(len(v)-n,len(v)))])
    s.prism(group, mat, v, f)


def growth(s, path, scale, phase, branch=True):
    """Pulsating nodules, side roots and pale hooked bone emerging from a dark vein."""
    count = len(path)-1
    widths = [scale*(.17+.85*sin(pi*t)**.47)*(.94+.17*sin(phase+14*t)) for t in line(0,1,count)]
    tube(s, BLIGHT, "geode", path, widths, 10)
    radial = [Vector((p.x,p.y,0)).normalized() for p in path]
    for sign in (-1,1):
        vein = []
        for i,p in enumerate(path):
            n = radial[i]
            side = Vector((-n.y,n.x,0))
            vein.append(p+widths[i]*(n*(.6+.19*sin(phase+i*.6))+side*sign*.68))
        tube(s, BLIGHT, "eclipse", vein, [w*.41 for w in widths], 7)
    for i in range(2,count-1,3):
        w, p, n = widths[i], path[i], radial[i]
        t = (path[i+1]-path[i-1]).normalized()
        side = Vector((-n.y,n.x,0))
        z = Vector((0,0,1))
        tip = p+n*w*.84
        offset = side*w*sin(i+phase)
        for cover, factor, mat in ((.04,.73,"eclipse"),(.37,.54,"signal"),(.54,.29,"fault_amber")):
            center = tip+offset*.34+n*w*cover
            tube(s, BLIGHT, mat, [center+t*w*d for d in (-factor*1.3,0,factor*1.3)],
                 [w*factor*.38,w*factor,w*factor*.38], 8)
        for sign in (-1,1):
            h = w*(1.05+.5*sin(phase+i*.72+sign))
            d = side*sign
            start = p+d*w*.52
            claw = [start, start+(n+d)*h, start+(n*2+d*1.16+z*.9)*h, start+(n*2.3+d*.85+z*2.27)*h]
            tube(s, BLIGHT,"bone",claw,[w*.67,w*.54,w*.32,1.4],7)
        if branch and i%2:
            sign = 1 if i%4==1 else -1
            tendril = [p+side*sign*w*3*u+n*w*sin(pi*u)+t*w*(2*u*u-u)-z*w*1.4*u for u in line(0,1,9)]
            tube(s, BLIGHT,"geode",tendril,[w*(.53-.5*u) for u in line(0,1,9)],6)


def support(s, pos, roof, width):
    bottom = s.ground(pos)
    for a,b,r,end,m in ((bottom-340,bottom+270,1.27,1.12,"basalt"),
                        (bottom+261,bottom+341,1.17,.95,"ceramic"),
                        (bottom+334,roof,.89,.71,"basalt"),
                        (roof-198,roof+69,.85,1.46,"ceramic")):
        s.post(pos,a,b,r*width,end*width,m)
    for z in (bottom+97,bottom+232,bottom+340,roof-192,roof-139):
        r = width*(1.24 if z<=bottom+251 else 1.02)
        s.post(pos,z,z+21,r,r*.99,"brass")
    for i in range(4):
        delta = polar(width*.75,tau*i/4,0)
        p = pos+delta
        s.post(p,bottom+304,roof-124,width*.18,width*.14,"ceramic")
        p += delta*.21
        s.post(p,bottom+326,bottom+502,17,17,"dark")
        s.post(p,bottom+461,bottom+573,11,11,"fault_cyan")


def balcony(s, z, r, depth, count, broken=()):
    # Solid annular gallery with a walkable ledge and discontinuous handrails.
    s.ring(z-63,r-depth,depth,126,"basalt")
    s.ring(z+61,r-depth+6,depth-6,21,"ceramic")
    s.ring(z+13,r-18,68,43,"brass")
    s.ring(z-41,r-11,34,12,"fault_warm")
    for i in range(count):
        a = tau*i/count
        s.box_at(r-138,a,z-132,(351,88,190),"dark",9)
        s.box_at(r-24,a,z-105,(188,49,126),"brass")
        if i not in broken:
            for j in range(3):
                s.box_at(r-21,a+tau*j/(count*3),z+117,(14,14,108),"dark")
            for h in (111,166):
                s.ring(z+h,r-32,22,10,"brass",a,tau/count,4)


def recorder(s, base):
    # The telescope slides through the missing south panels of the dome.
    axis = Vector((0,-.809,.588)).normalized()
    pivot = Vector((0,0,base))
    for a,b,r,m in ((-1240,1220,392,"dark"),(-971,-450,522,"rust"),
                    (1080,2590,369,"patina"),(2540,3120,416,"dark"),
                    (3060,3350,483,"brass"),(3348,3360,415,"dark"),(3357,3369,374,"fault_cyan")):
        s.cyl("",m,pivot+axis*a,pivot+axis*b,r,32)
    for t,r in ((-1130,454),(-551,557),(-115,437),(561,437),(1220,429),(2350,418),(2770,465),(3220,534)):
        s.cyl("","brass",pivot+axis*t,pivot+axis*(t+53),r,32)
    side = Vector((1,0,0))
    for j in range(12):
        angle = j*tau/12
        n = side*cos(angle)+axis.cross(side)*sin(angle)
        s.cyl("","brass",pivot+axis*1160+n*369,pivot+axis*2770+n*390,27,8)
        s.cyl("","dark",pivot+axis*3180+n*484,pivot+axis*3380+n*484,46,8)
    s.cyl("","rust",pivot-side*1940,pivot+side*1940,267,16)
    for sign in (-1,1):
        for r,d,m in ((570,848,"dark"),(495,872,"brass"),(377,909,"fault_cyan")):
            s.cyl("",m,pivot+side*sign*463,pivot+side*sign*d,r,24)


def planetarium(s):
    s.site(DOME)
    base = 6920
    # A tall, open undercroft and two levels of stoa beneath the main drum.
    for i in range(12):
        a = tau*(i+.5)/12
        p = polar(1900,a,0)
        support(s,p,2820,196)
        for h,z in ((2810,4380),(4380,5960)):
            s.post(p,h,z,142,123,"basalt")
            for t in (-1,1):
                q = p+polar(119,a+t*pi/2,0)
                s.post(q,h+74,z-140,39,31,"ceramic")
                s.beam("","ceramic",polar(1900,a,h+835),polar(1900,a+t*tau/24,z-59),108)
            s.post(p,z-249,z,158,215,"brass")
            s.box_at(2035,a,h+676,(54,75,651),"dark",3)
            s.box_at(2063,a,h+676,(14,31,575),"fault_cyan")
        for t in (-1,1):
            s.beam("","rust",polar(1900,a,1910),polar(1900,a+t*tau/24,2820),147)
    for i,h in enumerate((2820,4380,5960)):
        balcony(s,h,2380 if i!=1 else 2240,1210,24,(3,6,7,16,17,18))
    for r,w,z,h,m in ((687,180,2890,336,"dark"),(838,282,2880,152,"brass"),(745,67,2676,64,"fault_amber"),
                      (820,80,4330,124,"brass"),(891,243,5940,260,"basalt"),(715,109,5980,187,"fault_cyan")):
        s.ring(z,r,w,h,m)
    for i in range(12):
        a = i*tau/12
        s.cyl("","brass",polar(798,a,2960),polar(954,a+.42,5960),43)
        s.beam("","dark",polar(813,a,2890),polar(1380,a,2890),73)
    # High machinery is visible through the open telescope slot and broken panels.
    recorder(s,base+270)
    for i in range(32):
        a = i*tau/32
        s.box_at(1950,a,6470,(193,361,791),"dark")
        s.box_at(2026,a,6470,(92,263,593),"rust" if i%7==1 else "patina",9)
        s.box_at(2075,a,6470,(30,42,460),"brass")
        s.box_at(2100,a,6672,(24,114,46),"fault_warm")
    for r,w,z,h,m in ((1700,458,6129,99,"ceramic"),(1978,237,6810,116,"brass"),(1978,171,6920,94,"dark")):
        s.ring(z,r,w,h,m)
    # Copper plates follow true spherical meridians. Narrow joints expose the ribs.
    for i in range(32):
        a,b = tau*i/32,tau*(i+1)/32
        for j in range(9):
            if (22<=i<=25 and j<7) or (21<=i<=26 and 4<=j<=7) or (i+3*j)%53==22:
                continue
            low,high = j*.149+.003,(j+1)*.149-.003
            for mat,thick,inner in (("patina" if (i+2*j)%6 else "rust",37,1978),("brass",18,2014)):
                end = b-.002 if mat!="brass" else a+.017
                solid(s,"",mat,*[[polar(r*cos(t),u,base+r*sin(t))
                                    for u,t in ((a+.002,low),(end,low),(end,high),(a+.002,high))]
                                   for r in (inner,inner+thick)])
        if i%2==0 and i!=24:
            pts=[polar(2020*cos(t),a,base+2020*sin(t)) for t in line(0,1.36,24)]
            tube(s,"","brass" if i%4 else "ceramic",pts,27 if i%4 else 41)
    for j in (1,3,5,7,9):
        t = .149*j
        gap = tau*(3 if 4<=j<=7 else 2)/32 if j<9 else 0
        s.ring(base+2016*sin(t),2016*cos(t)-19,55,38,"brass",-pi/2+gap,tau-2*gap,64)
    # A smaller, open armillary instrument forms the crown.
    s.post((0,0),8850,8990,545,443,"brass",24)
    for i in range(8):
        p=polar(326,tau*i/8,0)
        s.post(p,8980,9410,53,38,"ceramic")
    s.post((0,0),9400,9510,452,440,"brass",24)
    s.post((0,0),9510,9880,441,54,"patina",16)
    s.post((0,0),9860,10440,69,4,"brass")
    for j in range(2):
        pts = [Vector((372*cos(t), 289*sin(t)*(-1)**j, 9840+314*sin(t))) for t in line(0,tau,48)]
        tube(s,"","brass",pts,24)
    # Small companion cupolas change the skyline near the lowest terrace.
    for i in (0,4,6,10):
        a=(i+.5)*tau/12
        p=polar(2500,a,0)
        for sign in (-1,1):
            s.beam("","ceramic",polar(1910,a+sign*.16,3460),polar(2510,a,4420),156)
        for z, end, r, top, mat in ((4350,4510,412,372,"brass"),(4510,5080,310,274,"basalt"),
                                    (5080,5140,367,356,"ceramic"),(5140,5300,340,287,"patina"),
                                    (5300,5460,287,173,"patina"),(5460,5530,173,74,"brass"),
                                    (5530,5810,64,4,"brass")):
            s.post(p,z,end,r,top,mat,16)
        for j in range(8):
            q=p+polar(299,tau*j/8,0)
            s.post(q,4510,5100,32,24,"brass")
            s.post(q,4680,4970,39,34,"fault_warm")
    for j,a in enumerate((3.4,4.17,5.54,.28,1.94)):
        pts = []
        for t in line(0,1,48):
            h = 1850+6670*t
            r = 2105+238*sin(pi*t)**2+149*sin(11*t+j)
            if h>base:
                r = (2080**2-(h-base)**2)**.5+95
            pts.append(polar(r,a+.59*t+.19*sin(13*t+j),h))
        growth(s,pts,186 if j%2==0 else 128,j)


def furnace(s):
    s.site(SPIRE)
    # Four heavy caissons straddle the valley. The former blast pipe has
    # fractured into two opposing tapered ribs and a suspended ceramic crucible.
    for i in range(4):
        a = pi/4+i*pi/2
        p = polar(1670,a,0)
        support(s,p,3580,294)
        for j in (-1,1):
            s.beam("","ceramic",polar(1670,a,2580),polar(1870,a+j*.59,3630),221)
            u = polar(1960,a+j*.065,0)
            low=s.ground(u)
            s.post(u,low-270,3570,89,78,"rust")
            for h in line(low+180,3380,6):
                s.post(u,h,h+43,105,105,"brass")
    balcony(s,3670,2250,1320,24,(2,3,4,9,16,20))
    for h,r,w,d,m in ((3400,690,270,371,"dark"),(3280,625,98,45,"fault_amber"),
                      (3850,946,247,320,"ceramic"),(4130,852,487,242,"basalt"),
                      (4220,1161,281,65,"brass"),(4380,850,104,76,"fault_warm")):
        s.ring(h,r,w,d,m)
    # The inner shaft has windows between ceramic ribs, with three incomplete
    # superheater decks. A visitor can land on the rim of any intact gallery.
    for i in range(12):
        a=tau*(i+.5)/12
        tip = 10350+1020*sin(9*a)+510*cos(3*a)
        s.post(polar(850,a,0),4190,tip,137,68,"dark")
        s.post(polar(932,a,0),4165,tip-77,71,32,"ceramic")
        for k in range(7):
            z=4560+k*807
            if z+574>tip:
                break
            s.box_at(951,a,z,(151,152,406),"brass",6)
            s.box_at(1030,a,z,(36,52,355),"fault_amber")
        s.post(polar(879,a,0),tip-80,tip+401,94,8,"brass")
    for i,z in enumerate((5510,8040,9680)):
        for j in range(12):
            if (j+i)%7==1 or i==2 and j in (7,8,9):
                continue
            a=j*tau/12
            for r,w,h,d,m in ((703,489,z,178,"basalt"),(1150,91,z,119,"ceramic"),
                              (1207,94,z+52,42,"brass"),(735,288,z+132,99,"rust")):
                s.ring(h,r,w,d,m,a+.001,tau/12-.002,6)
    # A cylindrical induction core glimmers through the missing cladding.
    for i,(low,high,w,R,m) in enumerate(((4290,5160,360,581,"dark"),(5140,6870,582,493,"rust"),
                                        (6850,8260,492,621,"dark"),(8250,9720,620,236,"rust"),
                                        (9690,10180,237,49,"brass"))):
        s.post((0,0),low,high,w,R,m,16)
        for t in (.1,.29,.62,.81):
            h = low+t*(high-low)
            r=w+t*(R-w)
            s.ring(h,r-26,48,51,"fault_amber" if i%2 else "brass")
    # Opposed helical half-girders with hollow, fractured crowns. Their exposed
    # outer faces carry old conductor bars, radiator slits and bolted ferrules.
    for side in range(2):
        level = 15580 if not side else 13870
        def spiral(t, dr=0, d=0):
            a = pi*side+.47+t*7.23
            r = 1910-783*t+269*sin(2*pi*t)+dr+760*t**6
            return polar(r,a+d,3640+(level-3640)*t)
        for i in range(76):
            a,b = i/76,(i+1)/76
            if side and i in (58,59,60,74,75):
                continue
            for dr,w,offset,spread,m in ((0,229,0,.219,"basalt"),(186,84,-.194,.056,"ceramic"),
                                          (188,57,.173,.073,"brass"),(231,36,.03,.104,"dark"),
                                          (265,13,.04,.022,"fault_amber")):
                solid(s,"",m,*[[spiral(t,dr+w*sign,offset+spread*j)
                                 for sign,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                                for t in (a+.00016,b-.00016)])
            if i%4==0:
                for offset in (-.104,.135):
                    s.cyl("","brass",spiral(a,205,offset),spiral(a,345,offset),56,8)
                    s.cyl("","dark",spiral(a,342,offset),spiral(a,368,offset),40,6)
            if i%8==0 and i<60:
                center = spiral(a)
                s.beam("","brass",center,Vector((center.x*.46,center.y*.46,center.z-161)),117)
            if i%6==2 and i>14:
                p = spiral(a,258,-.188)
                q = spiral(b,404,-.167)
                z = p.z+287+238*a
                s.post(p,p.z-81,z,69,4,"ceramic",6,(q.x-p.x,q.y-p.y))
        for j in range(-2,3):
            t = .996 if not side else .969
            p = spiral(t,100*sin(j),j*.069)
            direction = polar(285,j*.27+side*pi+2,0)
            s.post(p,p.z-277,p.z+238+173*cos(j*2.9),109,7,"ceramic" if j%2 else "brass",
                   6,(direction.x,direction.y))
        for start, end, offset, width in ((.025,.62,-.2,162),(.41,.97,.05,194),(.24,.52,.25,94)):
            pts=[spiral(t,287+71*sin(t*33),offset+.22*sin(t*22+side)) for t in line(start,end,47)]
            growth(s,pts,width,7+side+start)
    for i in range(4):
        angle = pi/4+i*pi/2
        z = s.ground(polar(1920,angle,0))
        path=[polar(1930+192*sin(3*t),angle+.062*sin(9*t),z-106+(3890-z)*t) for t in line(0,1,22)]
        growth(s,path,112,i,False)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    OUT.mkdir(parents=True, exist_ok=True)
    s=Works()
    planetarium(s)
    furnace(s)
    coll=collection("Caldera | Outer works")
    groups, materials=[], {}
    for name,geo in s.groups.items():
        for key in geo.slots:
            if key not in materials:
                if not (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file():
                    raise RuntimeError("Missing Greyline material "+key)
                materials[key] = build_material(key,{**PALETTE, **LAND}[key])
        obj=make_part(name,geo,(0,0,0),coll,materials,
                      {"ceramic":420,"basalt":610,"rust":390,"patina":450},smooth=True)
        mesh=obj.data
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid mesh "+name)
        mesh.calc_loop_triangles()
        if any(t.area<=1e-12 for t in mesh.loop_triangles):
            raise RuntimeError("Degenerate faces on "+name)
        bounds = [[round(f(c),3) for c in zip(*((x,-y,z) for x,y,z in geo.vertices))]
                  for f in (min,max)]
        group=dict(name=name,materials=geo.slots,triangles=len(mesh.loop_triangles),
                   file=name+".fbx",bounds=bounds)
        if name==BLIGHT:
            # The scenery importer reserves complex collision for solid parts only.
            group["motion"]=dict(visibility="polluted")
        groups.append(group)
        export_part(obj,[],OUT)
    (OUT/"citadels.json").write_text(json.dumps(dict(groups=groups,units="cm",centres=SITES,
        axes="bounds in FBX, centres in basin E/N"),indent=2)+"\n",encoding="utf-8")
    print("ASHFARM_CITADELS_EXPORT",[(g["name"],g["triangles"]) for g in groups])


def preview():
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=4
    scene.cycles.use_denoising=True
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new("Sky")
    scene.world.color=(.5,.61,.75)
    bpy.ops.object.light_add(type="SUN",location=(70,-39,48))
    sun=bpy.context.object
    sun.rotation_euler=Vector((-70,39,-48)).to_track_quat("-Z","Y").to_euler()
    sun.data.energy,sun.data.color,sun.data.angle=4.7,(1,.79,.58),.065
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.data.clip_end=360
    scene.render.resolution_x,scene.render.resolution_y=808,1152
    for name,delta,target,lens in ((DOME,(-58,-129,42),52,41),(SPIRE,(121,148,47),80,38)):
        x,y=(p/100 for p in SITES[name])
        cam.location=Vector((x,y,0))+Vector(delta)
        cam.rotation_euler=(Vector((x,y,target))-cam.location).to_track_quat("-Z","Y").to_euler()
        cam.data.lens=lens
        scene.render.filepath=str(OUT/(name+".png"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    build()
    if "--preview" in sys.argv:
        preview()
