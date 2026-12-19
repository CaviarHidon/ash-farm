"""Blender -b --factory-startup --python-exit-code 1 -P Tools/Caldera/build_overgrowth.py.

Reproduce the structural anchors in memory, then discard the ruins. This overlay
does not write to the base meshes or consume the original placement RNG.
"""
from math import atan2, cos, pi, sin, tau
from pathlib import Path
from random import Random
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"ArtSource/Caldera/Overgrowth"
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT/"Tools"/p) for p in ("M04/Warehouse", "Fauna", "Caldera")]
import rim
from station_geometry import Station, add, mul, unit, cross
from warden import sweep

LIGHT = ("lilac", "fault_amber", "sunset")


class Colony(rim.Block):
    subdued=False

    def prism(self, group, mat, verts, faces):
        if self.subdued:
            # Keep the elevated supply line cool and the skyline quiet. The
            # breach and the three host organisms retain the full palette.
            mat={"orange":"oxblood","sunset":"oxblood","lilac":"geode",
                 "fault_amber":"bone"}.get(mat,mat)
        self.name = "RimVeins" if mat in LIGHT else "RimGrowth"
        # Validate per face. A single vine can run up one side of the hall,
        # across the roof and down the other in a continuous welded sweep.
        mapped = [(100*e,100*n,100*z) for x,y,z in verts for e,n in [self.xy(x,y)]]
        xs,ys,zs=zip(*mapped)
        a,b,c,d=min(xs),max(xs),min(ys),max(ys)
        regions=[bounds for bounds in self.city.keepouts
                 if a<bounds[1] and b>bounds[0] and c<bounds[3] and d>bounds[2]]
        passage=[(x,y,z) for x,y,z in self.city.passage
                 if a<x+55 and b>x-55 and c<y+55 and d>y-55 and min(zs)<z+220]
        if regions or passage:
            for face in faces:
                xx,yy,zz=zip(*(mapped[i] for i in face))
                for left,right,front,back,key in regions:
                    if min(xx)<right and max(xx)>left and min(yy)<back and max(yy)>front:
                        raise ValueError(("Reserved",key,mat,min(xx),min(yy),min(zz)))
                for x,y,z in passage:
                    if min(xx)<x+55 and max(xx)>x-55 and min(yy)<y+55 and max(yy)>y-55 and min(zz)<z+220:
                        raise ValueError(("Passage",mat,x,y))
        self.city.prism(self.name,mat,mapped,faces)

    def stem(self, mat, path, widths, sides=6, axis=(1,0,0)):
        sweep(self, "", mat, path, widths, sides, axis)

    def bulb(self, m, p, r, axis=(0,0,1), stretch=1.38, n=8):
        seq = (-1,-.64,.06,.63,1)
        self.stem(m, [add(p,mul(axis,stretch*u*r)) for u in seq],
                  [r*t for t in (.11,.78,1,.72,.08)], n)


def veins(s, path, widths, base="eclipse", light="lilac", n=7):
    # A narrower illuminated cord is embedded in the cambium.
    s.stem(base, path, widths, n)
    s.stem(light, [add(p,(0,-.91*r,.21*r)) for p,r in zip(path,widths)],
           [.17*r for r in widths], 4)


def eggs(s, root, size, count=3):
    for i in range(count):
        r=size*s.r.uniform(.58,1)
        a=i*2.4
        x,y,z=size*.86*cos(a),size*.86*sin(a),-r*s.r.uniform(1.6,3.6)
        p=add(root,(x,y,z))
        s.stem("jade", [root,add(root,(x,y,z*.39)),p],[r*.33,r*.19,r*.73],4)
        s.bulb("geode" if i%2 else "oxblood",p,r,n=7 if i==0 else 6)
        s.stem("fault_amber" if i%2 else "lilac",
               [add(p,(0,-.65*r,-r*.81)),add(p,(0,-r,-.11*r)),add(p,(0,-.7*r,r*.59))],
               [.06*r,.27*r,.08*r],5)
        for k in range(3 if i==0 else 1):
            d=(cos(k*tau/3),sin(k*tau/3),0)
            path=[add(p,add(mul(d,u*r),(0,0,v*r))) for u,v in
                  ((.17,1.34),(.85,.72),(1.07,-.19),(.48,-1.27))]
            s.stem("bone" if k==1 else "eclipse",path,[.21*r,.23*r,.17*r,.024*r],4)


def streamer(s, p, length, w, lit=False):
    phase=s.r.uniform(0,tau)
    path=[add(p,(length*.084*(sin(5*t+phase)-sin(phase)),
                 length*.044*(cos(6*t)-1),-length*t)) for t in (0,.24,.55,.86,1)]
    s.stem(s.r.choice(("jade","eclipse","geode")),path,[w*u for u in (1,.8,.59,.34,.11)],4)
    if lit:
        s.stem("sunset", [add(path[-2],(0,0,t*w)) for t in (-1.4,0,1.4)],
               [w*.12,w*.59,w*.1],4)


def fan(s, anchor, yaw, radius, arc=2.55, grand=False):
    """Asymmetric bracket fungus. Gills under a fleshy scalloped lip."""
    n=52 if grand else 8
    turn=s.r.uniform(0,tau)
    full=arc==tau
    def polar(u,t,h):
        a=yaw+arc*(u-.5)
        radial=t*radius*(1+.052*cos(7*a+turn)+.034*sin(3*a))
        return add(anchor,(radial*cos(a),radial*sin(a)*(.68 if grand else 1),
                            radius*(h+t*(.07*cos(3*a+turn)+.042*cos(9*a)+.12*sin(a)))))
    def band(inner,outer,m):
        v=[polar(i/n,r,z) for r,z in (inner,outer) for i in range(n+1)]
        s.prism("",m,v,[(i,i+1,i+n+2,i+n+1) for i in range(n)])
    profile=[(.04,-.12),(.35,-.038),(.78,-.123),(.989,-.14),(1.01,-.108),
             (.96,-.03),(.74,.115),(.39,.247),(.005,.287)]
    for i,m in enumerate(("eclipse","bone","oxblood","orange","oxblood","geode","jade","eclipse")):
        band(profile[i],profile[i+1],m)
    band((.968,-.146),(.995,-.141),"sunset")
    if grand:
        band((1.004,-.13),(1.016,-.11),"lilac")
    if not full:
        for u in (0,1):
            verts=[polar(u,r,z) for r,z in profile]
            s.prism("","eclipse",verts,[tuple(range(len(verts)))[::-1 if u else 1]])
        s.prism("","eclipse",[polar(u,*profile[i]) for u,i in ((0,0),(1,0),(1,-1),(0,-1))],
                [(0,1,2,3)])
    else:
        s.bulb("eclipse",polar(.5,0,.21),.115*radius,n=10)
    for j in range(0 if grand else 1,n,2 if grand else 4):
        u=(j+.4)/n
        s.stem("orange" if j%4==0 else "bone",
               [polar(u,t,h) for t,h in ((.18,-.087),(.36,-.049),(.72,-.13),(.978,-.14))],
               [radius*w for w in (.023,.022,.014,.004)],5 if grand else 4)
        if grand:
            s.stem("oxblood" if j%4 else "jade",
                   [polar(u,t,h) for t,h in ((.13,.28),(.4,.251),(.74,.126),(.96,-.027))],
                   [radius*w for w in (.02,.032,.03,.008)],5)
            for i in range(2):
                t=.49+.31*i
                pos=polar(u,t,.216 if i==0 else .079)
                s.bulb("bone" if i else "lilac",pos,s.r.uniform(.009,.026)*radius,stretch=.74,n=5)
            streamer(s,polar(u,.94,-.123),radius*s.r.uniform(.22,.94),radius*.017,j%4==0)
            if j%10==0:
                eggs(s,polar(u,.84,-.089),.065*radius,3)


def flower(s, core, radius, tilt, queen=False):
    """A mass of overlapping recurved sepals opens towards the central source."""
    normal=(0,-cos(tilt),sin(tilt))
    vertical=(0,sin(tilt),cos(tilt))
    def p(a,r,h,twist=0):
        return add(core,mul(add(add((r*cos(a)-twist*sin(a),0,0),
                                     mul(vertical,r*sin(a)+twist*cos(a))),mul(normal,h)),radius))
    def directions(a):
        return add((-sin(a),0,0),mul(vertical,cos(a)))
    s.bulb("eclipse",core,radius*.37,normal,.68,16)
    for layer,count in enumerate((15,12,6) if queen else (12,13,9)):
        for i in range(count):
            a=(i+.24*layer)*tau/count
            side=directions(a)
            size=(1.19,.91,.59)[layer]*s.r.uniform(.87,1.14)
            if layer==0 and i%3==0:size*=1.13
            if queen:
                size*=.91+.26*cos(3*a+pi/2)
            width=radius*(.093,.169,.112)[layer]
            lift=(-.27,.09,.32)[layer]
            twist=(i%2-.42)*.17
            coords=[(.13,-.12,0),(.33,.015,0),(.64,lift+.13,twist*.42),
                    (.82,lift+.15,twist*.73),(.97,lift+.07,twist),(1.04,lift-.08,twist*1.13)]
            points=[p(a,r*size,h,t) for r,h,t in coords]
            mat=("jade" if i%2 else "eclipse","geode" if i%3 else "oxblood","oxblood")[layer]
            if queen:
                mat=("eclipse","jade" if i%3 else "bone","geode")[layer]
            s.stem(mat,points,[(width*u,width*v) for u,v in
                   ((.31,.48),(.79,.62),(1,.46),(.82,.31),(.42,.21),(.04,.05))],8,side)
            s.stem(("bone","lilac","sunset")[layer],
                   [add(v,mul(normal,width*w)) for v,w in zip(points,(.44,.5,.4,.31,.2,.04))],
                   [width*w for w in (.18,.14,.13,.095,.062,.014)],5)
            if layer==0:
                s.stem("bone",[points[-2],points[-1],p(a,1.13*size,lift-.24,twist)],
                       [width*.19,width*.106,width*.009],6)
            if layer==2:
                s.bulb("fault_amber",p(a,.51*size,.432,twist*.24),.018*radius,normal,1.8,6)
    # Hollow eye in the throat, with an irregular corona of pollen sacs.
    s.bulb("orange",p(0,0,.21),.237*radius,normal,.83,20)
    s.bulb("eclipse",p(0,0,.255),.183*radius,normal,.94,18)
    s.bulb("fault_amber",p(0,0,.324),.118*radius,normal,.94,18)
    s.stem("eclipse",[p(a,r,.434) for a,r in ((-pi/2,.087),(0,0),(pi/2,.087))],
           [.006*radius,.036*radius,.005*radius],8)
    for j in range(16):
        a=j*tau/16
        h=s.r.uniform(.39,.56)
        path=[p(a,.19,.22),p(a,.31,.33),p(a,.26,h)]
        s.stem("bone",path,[.018*radius,.012*radius,.006*radius],5)
        s.bulb("lilac" if j%3 else "fault_amber",path[-1],.027*radius,normal,1.34,6)
    if queen:
        # Three recurved jaws and an uneven fringe of grasping rootlets.
        for j in range(3):
            for side in (-1,1):
                a=pi/2+j*tau/3+.19*side
                points=[p(a,rad,h,side*t) for rad,h,t in
                        ((.27,.14,0),(.46,.31,.08),(.75,.38,.16),(1.08,.54,.11),
                         (1.26,.79,-.02),(1.19,.99,-.15))]
                veins(s,points,[1.77,2.04,1.74,1.31,.85,.26],"eclipse","fault_amber")
                for idx in (2,3,4):
                    u=points[idx]
                    tangent=mul(directions(a),side)
                    s.stem("bone",[u,add(u,mul(tangent,2.13)),
                                   add(u,add(mul(tangent,4.4),mul(normal,2.41)))],
                           [1.21,.64,.052],7)
                s.stem("bone",points[-2:]+[p(a,1.01,1.1,-.27*side)],[.9,.47,.043],8)


def hall(s, west):
    h=s.high(7,8)
    for side in (-1,1):
        x=side*5.45
        for i in range(3):
            u,v=x+side*(1.5+1.5*i),-7.1+i*.75
            z=s.z(u,v)
            ramp=[(x,-7,s.z(x,-7)+1.6),(u,v,z+2),(u+side*.88,v,z+.87),
                  (u+side*1.2,v,s.z(u+side*1.2,v)-.46)]
            veins(s,ramp,[.54,.65,.43,.14],"jade","sunset")
            if i%2==0:
                eggs(s,ramp[1],.47,3)
            else:
                fan(s,ramp[1],side*.21,1.67)
        path=[(x+side,-7,s.z(x,-7)-1),(x+side*.7,-8.3,h),
              (x-.48*side,-8.17,h+3.6),(x+side*.65,-6.8,h+7),
              (x*.67,-4,h+10.1),(x*.81,-1,h+12.5),(x*.41,2,h+15),(0,2,h+19)]
        veins(s,path,[1.34,1,.89,1.62,1.23,1.72,2.34,1.94],"jade" if side>0 else "eclipse",n=11)
        for j in range(5):
            y=-6.55+1.2*j
            z=h+3.63+j*1.73
            fan(s,(x,y,z),pi if side<0 else 0,s.r.uniform(2.2,5.83))
        eggs(s,(x,-7.7,h+6),.61,5)
        for j in range(8):
            streamer(s,(x,-7+j*1.4,h+6),s.r.uniform(1.1,4.69),s.r.uniform(.062,.17),True)
        for i in range(3):
            u=side*(9+i*1.4)
            base=path[3]
            stems=[base,(x+side*2,-5,h+9),(u,-3,h+9+i),
                   (u+side*1.4,-4,h+13+i*1.8),(u,-5,h+14+i*1.95)]
            veins(s,stems,[.86,.63,.54,.24,.055],"geode","sunset")
            s.stem("bone",[stems[-2],stems[-1],(u-side,-5.5,h+13.7+i*1.91)],[.22,.13,.012])
    s.stem("eclipse",[(0,2,h+14),(1,2,h+18),(0,2,h+22)],[3.4,2.6,2.22],11)
    if west:
        flower(s,(0,2,h+22),10.1,.34)
    else:
        fan(s,(0,2,h+22),.6,13.3,tau,True)
        fan(s,(4.5,-1,h+13),.36,7.5,3.81)
        # Juvenile caps bud through one side of the old fruiting body.
        for i in range(8):
            x=-5.1+1.13*i
            z=h+27.73+2.7*sin(i*1.23)
            y=2+1.6*cos(i*2.3)
            limb=[(x,y,h+22.6),(x-.6,y+.9,h+25.4),(x-1.5,y+1.18,z+.5)]
            veins(s,limb,[.69,.53,.32],"geode","sunset")
            if i%3:
                s.bulb("oxblood",limb[-1],.64,stretch=1.4)
                s.bulb("lilac",add(limb[-1],(0,-.37,.52)),.29)
            else:
                fan(s,limb[-1],i*.75,2.92,tau)
    for j in range(7):
        a=j*.49
        streamer(s,(5.41*cos(a),-8,h+5+6.32*sin(a)),s.r.uniform(1,2.7),.11,True)


def tower(s, height):
    h=s.high(5,5)
    z=h+height
    for j in range(3):
        path=[]
        widths=[]
        for i in range(20):
            t=i/19
            a=t*5.35+j*tau/3
            r=6.7-3.3*t+.68*sin(t*17+j)
            path.append((r*cos(a),r*sin(a),h-5+(height+6)*t))
            widths.append(1.8*(.75+.53*(1-t)+.19*cos(j+t*12)))
        veins(s,path,widths,("eclipse","jade","geode")[j],"lilac" if j else "fault_amber")
        a=j*tau/3
        roots=[path[2]]
        for i in range(4):
            x=(7+i*1.38)*cos(a+i*.15)
            y=(7+i*1.38)*sin(a+i*.15)
            roots.append((x,y,s.z(x,y)+(2.6,1.73,.49,-.51)[i]))
        veins(s,roots,[1.31,.96,.73,.48,.17],"eclipse","sunset")
        for i in (7,13,17):
            x,y,u=path[i]
            a=atan2(y,x)
            r=s.r.uniform(3.3,7.2)*1.52
            fan(s,(x,y,u),a,r,2.43)
            if i==13:
                eggs(s,(x,y,u),.7,2)
            for k in range(3):
                streamer(s,(x+r*.91*cos(a+k*.38),y+r*.91*sin(a+k*.38),u-.9),
                         s.r.uniform(5,15),.21,True)
    for side in (-1,1):
        veins(s,[(side*2,-1,z-18),(side*8,-5,z-7),(side*4,-7,z-1),
                 (side*1,-6,z+6)],[2.37,3.24,4,4.8],"eclipse","sunset",12)
        for i in range(4):
            dx=side*(14+3.4*i)
            path=[(side*4,-4,z-10),(side*11,-5,z-12),(dx,-8,z-5-i*1.18),
                  (dx+side*5,-6,z+4.4-i),(dx+side*4.4,-2,z+8.7-i),
                  (dx+side*1.5,-1,z+11.56-i)]
            veins(s,path,[1.92,1.67,1.44,1.13,.67,.17],"jade" if i%2 else "geode","sunset",9)
            eggs(s,path[2],1.26,3)
            s.stem("bone",[path[-2],path[-1],(dx,-1,z+10-i)],[.6,.37,.04])
    flower(s,(0,-7,z+5),21,.08,True)


def drain(s,h):
    s.subdued=True
    for j in range(2):
        a=-pi/2+j*.67
        path=[(4*cos(a+t),4*sin(a+t),h-4+t*17) for t in (0,.2,.48,.73,.94)]
        s.stem("jade",path,[.21,.61,.51,.44,.16])
        fan(s,path[2],a+.5,2.3)
        streamer(s,path[3],5,.14)


def arcade(s,i,sign,h0,h1):
    # Concentrate the bloom in the split. The other bays keep clear openings.
    if i==rim.BREACH:
        path=[(x,y,h0+(h1-h0)*x/rim.PITCH+z) for x,y,z in
              ((0,-1.83,1),(3,-3,3),(5,-3.51,4.6),(8,-3,2),
               (11,-2.66,-.5),(15,-2.85,3),(19,-2,1))]
        veins(s,path,[.79,.97,1.17,.83,1.04,1.55,.83],"jade","sunset")
        for j in range(1,6):
            x,y,z=path[j]
            length=min(z-s.z(x,y)-3.3,s.r.uniform(3,7))
            if length>.6:
                streamer(s,path[j],length,s.r.uniform(.13,.28),j%2)
        eggs(s,path[4],.6,2)
        fan(s,path[2],-pi/2,3.5)
        return
    s.subdued=True
    y=-2.54 if i in (2,4) else 2.54
    h=h0
    path=[(0,y*.68,h-5),(0,y,h-2),(1,y*1.27,h+1),(3,y,h+7),
          (7,y*1.52,h+9),(12,y*.97,h+11.6),(16,y*1.12,h+7),(19,y,h)]
    if i in (2,4):
        s.stem("jade",path,[.4,.72,.93,.84,.74,.53,.44,.24],7)
        fan(s,path[3],-pi/2,3.36)
        eggs(s,path[5],.48,2)
    else:
        s.stem("eclipse",path[:4],[.21,.54,.47,.12])
        streamer(s,path[3],4.2,.17)


def house(s):
    s.subdued=True
    h=s.high(4,4)
    side=s.r.choice((-1,1))
    x=side*3.6
    path=[(x,-3.6,s.z(x,-3.6)-.76),(x+side*.51,-3.4,h+1.4),(x,-4.04,h+3.18),
          (x*.7,-4.22,h+5.28),(0,-3.92,h+6.31),(-x*.8,-3.93,h+4.34)]
    veins(s,path,[.84,.62,.45,.58,.51,.12],"jade")
    fan(s,path[2],0 if side>0 else pi,s.r.uniform(1.42,3.67))
    if s.r.random()<.45:
        eggs(s,path[3],.51,2)
    else:
        streamer(s,path[-2],2.17,.14,True)
        fan(s,path[3],-1.1,1.84)


def anchors():
    # Both layers use the same placement records and the same terrain query.
    ruins=rim.build()
    station=Station()
    station.random=Random(67146)
    station.survey=ruins.survey
    station.keepouts=ruins.keepouts
    station.passage=ruins.passage
    builders={"hall":hall,"beacon":tower,"conduit":arcade,"end_tower":drain,"tenement":house}
    return station,[(builders[name],p,a,args) for name,p,a,args in ruins.plots]


def build():
    station,plots=anchors()
    for fn,xy,angle,args in plots:
        module=Colony(station,"RimGrowth",xy,angle)
        try:
            fn(module,*args)
        except ValueError as exc:
            raise ValueError((fn.__name__,xy,args)) from exc
    for key,g in station.groups.items():
        print(key,sum(len(face)-2 for face in g.faces),"triangles")
    return station


def export(station):
    import bpy
    from build_station import build_material, PALETTE, collection, export_part, make_part
    from build_basin import LAND
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
    OUT.mkdir(parents=True,exist_ok=True)
    coll=collection("Caldera overgrowth")
    materials,groups={},[]
    for name,geo in station.groups.items():
        for key in geo.slots:
            if key not in materials:
                if not (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file():
                    raise RuntimeError("Missing Greyline material "+key)
                materials[key]=build_material(key,{**PALETTE,**LAND}[key])
        obj=make_part(name,geo,(0,0,0),coll,materials,smooth=True)
        mesh=obj.data
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid mesh "+name)
        mesh.calc_loop_triangles()
        if any(t.area <= 1e-12 for t in mesh.loop_triangles):
            raise RuntimeError("Degenerate faces on "+name)
        bounds=[[round(f(c),3) for c in zip(*((x,-y,z) for x,y,z in geo.vertices))]
                for f in (min,max)]
        groups.append(dict(name=name,materials=geo.slots,triangles=len(mesh.loop_triangles),
                           file=name+".fbx",bounds=bounds))
        export_part(obj,[],OUT)
    (OUT/"overgrowth.json").write_text(json.dumps(dict(groups=groups,units="cm",axes="FBX import before yaw"),
                                                  indent=2)+"\n",encoding="utf-8")
    print("ASHFARM_OVERGROWTH_EXPORT", [(g["name"],g["triangles"]) for g in groups])


if __name__=="__main__":
    station=build()
    if "--check" not in sys.argv:
        export(station)
