"""Brooklyn's working farm. Retain the playable central tile and grade its verges to the kerbs."""
from math import sin, tau
from random import Random

import basin
import ny_plan as plan
import scrub
from station_geometry import Station


def build(d,ground):
    s,group = d.s,d.group
    rng = Random(428)
    def soil(x,y):
        return plan.farm_height(ground,x,y)

    # Common vertices and diagonal convention on all seams with SM_Basin.
    def axis(lo,hi):
        return [lo]+[v for v in basin.GRID if lo<v<hi]+[hi]
    # Underlap the street by 20 cm at the four exterior seams. Rays cast
    # exactly on a shared FBX boundary can otherwise miss both triangles.
    for west,east,south,north in ((-4220,4220,-9420,-3600),(-4220,4220,3600,5420),
                                 (-4220,-3600,-3600,3600),(3600,4220,-3600,3600)):
        xs,ys = axis(west,east),axis(south,north)
        pts = [(x,y,soil(x,y)) for y in ys for x in xs]
        n = len(xs)
        faces = []
        for row in range(len(ys)-1):
            for i in range(row*n,(row+1)*n-1):
                faces.extend(((i,i+1,i+n+1),(i,i+n+1,i+n)))
        s.prism(group,"alluvium",pts,faces)

    # A pair of weathered yard signs, with lamps on the inside of the gate.
    for x,y,face,label in ((0,-9080,"front","SEED   RESERVE"),(650,5140,"back","GREYLINE")):
        for u in (x-375,x+375):
            s.box(group,"concrete_dark",(u,y,38),(61,62,152),4)
            s.box(group,"rust",(u,y,318),(28,28,566),2)
            for z in (135,181,229):
                s.box(group,"old_paint",(u,y,z),(29,29,21))
            s.box(group,"warm",(u,y,409),(34,35,18))
        s.box(group,"steel",(x,y,524),(839,28,137),3)
        for direction in (-1,1):
            side = "front" if direction<0 else "back"
            s.box(group,"painted",(x,y+direction*16,524),(818,6,123))
            s.text(group,"paper",label if side==face else "BROOKLYN  /  Q",
                   (x,y+direction*20,536),53,side)
            s.box(group,"old_paint",(x,y+direction*20,476),(770,5,6))
    # Pipework running down the east side to a bank of reclaimed rain tanks.
    for y in range(-8200,4600,600):
        s.box(group,"concrete_dark",(3520,y,soil(3520,y)/2+91),(58,63,255-soil(3520,y)))
        for x,r in ((3503,14),(3540,10)):
            s.cyl(group,"rust",(x,y,231),(x,y+600,231),r,10)
            s.cyl(group,"steel",(x,y+22,231),(x,y+30,231),r+4,10)
    for y in (-8410,-7670,-6930):
        x=3090
        s.cyl(group,"concrete_dark",(x,y,-240),(x,y,77),319,16)
        s.cyl(group,"olive",(x,y,75),(x,y,491),286,16)
        for z in (85,254,477):
            s.cyl(group,"rust",(x,y,z),(x,y,z+18),297,16)
        s.cyl(group,"dark",(x,y,491),(x,y,504),265,16)
        s.cyl(group,"steel",(x,y,500),(x,y,542),91,12)
        s.cyl(group,"steel",(x+240,y,232),(3503,y,232),15,8)
        for z in range(122,481,34):
            s.box(group,"steel",(x-302,y,z),(7,65,5))
        for v in (y-30,y+30):
            s.box(group,"rust",(x-301,v,320),(9,8,496))
    # Southern strip of old cultivation furrows. Retain the undisturbed
    # centre lane and the local fauna ranges on its eastern side.
    for x in range(-3260,-1130,174):
        for y in range(-8330,-4350,155):
            u,v = x+20*sin(y/500), x+20*sin((y+155)/500)
            s.beam(group,"gravel",(u,y,soil(u,y)-7),(v,y+155,soil(v,y+155)-7),92,32)
            if rng.random()<.48:
                s.beam(group,"straw",(u,y,soil(u,y)),(u+17,y-8,soil(u,y)+43),5)
    # Split-rail fences, interrupted for the road exits and loading areas.
    for x,start,end in ((-3940,-9010,-890),(-3940,-150,5020),(3900,-9010,4950)):
        prev = None
        for y in range(start,end,324):
            z=soil(x,y)
            s.box(group,"wood",(x,y,z+63),(18,18,163),rot=(0,rng.uniform(-7,7),0))
            if prev and rng.random()>.13:
                for h in (50,105):
                    s.beam(group,"wood",(x,prev[0],prev[1]+h),(x,y,z+h),10,17)
            prev = y,z
    # Keep the same rock and vegetation silhouettes as the southern basin.
    props = Station()
    for x,y in ((-3360,-2600),(-3200,4430),(-1780,3720),(2930,4260),(2870,-2440),
                (2710,-4350),(-3630,-7940),(-890,-8780),(1990,-8670),(3180,710)):
        scrub._snag(props,rng,soil,x,y,rng.randint(410,780),True)
        for i in range(16):
            u,v = x+rng.uniform(-282,290),y+rng.uniform(-370,370)
            scrub._rock(props,rng,soil,u,v,rng.uniform(12,116),rng.random()*tau,.12,
                        rng.choice(("sandstone","shale","basalt")),False)
            for _ in range(3):
                scrub._grass(props,rng,soil,u+rng.uniform(-110,110),v+rng.uniform(-125,125),
                             rng.uniform(17,69),False)
    for g in props.groups.values():
        base = s.groups[group]
        offset = len(base.vertices)
        base.vertices.extend(g.vertices)
        base.faces.extend(tuple(offset+i for i in face) for face in g.faces)
        for slot in g.slots:
            if slot not in base.slots:
                base.slots.append(slot)
        base.indices.extend(base.slots.index(g.slots[i]) for i in g.indices)


    # Light poles on the outside of the windbreak. The fixtures share their
    # position with the NY_Field lights in install_site_lights.
    for x in (-1570,1350):
        z=soil(x,-1420)
        s.box(group,"concrete_dark",(x,-1420,z+20),(57,57,107),3)
        s.cyl(group,"steel",(x,-1420,z),(x,-1420,628),9,8)
        s.beam(group,"rust",(x,-1420,549),(x,-1360,606),7)
        s.box(group,"steel",(x,-1386,610),(13,77,14))
        s.box(group,"dark",(x,-1340,607),(106,22,49),3,rot=(-24,0,0))
        s.box(group,"warm",(x,-1327,601),(94,6,39),rot=(-24,0,0))

    # Broken concrete verges connect the open yard to the municipal sidewalk.
    for y,gap in ((-9250,0),(5250,650)):
        for x in range(-3920,4010,390):
            if abs(x-gap)<630:
                continue
            s.box(group,"concrete_dark",(x,y,-14),(385,270,43),4)
            if rng.random()<.44:
                s.box(group,"concrete",(x,y,41),(291,57,72),4)
                for offset in (-95,86):
                    s.box(group,"old_paint",(x+offset,y,51),(29,59,44),rot=(0,24,0))
    # Covered salvage bins either side of the gate. Keep the middle clear
    # for the footpath to Kings Highway.
    for x,y in ((-1030,4670),(2210,4570),(1490,-8850)):
        for i in range(3):
            for level in range(2 if i==1 else 1):
                u=x+160*i
                z=34+132*level
                s.box(group,"wood",(u,y,z+53),(141,105,111),3)
                for a in (-51,51):
                    s.box(group,"dark",(u+a,y,z+53),(10,109,113))
                for a in (-46,46):
                    s.box(group,"bark",(u,y+a,z-10),(147,14,26))
                s.box(group,"paper",(u,y+54,z+54),(31,4,19))
        for u in (x-120,x+462):
            for v in (y-100,y+100):
                s.beam(group,"rust",(u,v,soil(u,v)-10),(u,v,372),10)
        s.box(group,"olive",(x+170,y,370),(630,246,11),rot=(6,0,0))
        for u in range(x-100,x+466,93):
            s.box(group,"rust",(u,y,376),(5,250,6),rot=(6,0,0))
    # A row of stripped hoop houses continues the open furrows. Drought
    # has torn away sections of linen and exposed the irrigation drippers.
    for bay,cx in enumerate((-2850,-1910)):
        rows=[]
        for i in range(9):
            y=-5390+419*i
            profile=[(cx+dx,y,z) for dx,z in ((-396,146),(-388,330),(-290,435),
                                                (0,521),(290,435),(388,330),(396,146))]
            for u,v,h in (profile[0],profile[-1]):
                s.beam(group,"steel",(u,v,soil(u,v)-23),(u,v,h),10)
            for a,b in zip(profile,profile[1:]):
                s.beam(group,"rust",a,b,11)
            if rows:
                for j in (0,2,3,4,6):
                    s.beam(group,"steel",rows[-1][j],profile[j],9)
                for j in range(1,5):
                    if (bay==1 and i in (4,5,6)) or rng.random()<.24:
                        continue
                    a,b,c,e=rows[-1][j],rows[-1][j+1],profile[j+1],profile[j]
                    centre=tuple(sum(p[k] for p in (a,b,c,e))/4 for k in range(3))
                    centre=centre[:2]+(centre[2]-rng.uniform(17,42),)
                    s.prism(group,"olive" if bay==0 else "ochre",[a,b,c,e,centre],
                            [(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
            rows.append(profile)
        for x in (cx-265,cx-128,cx+128,cx+265):
            for y in range(-5260,-2300,240):
                a,b=soil(x,y),soil(x,y+240)
                s.beam(group,"wood",(x,y,a+21),(x,y+240,b+21),78,41)
                s.beam(group,"gravel",(x,y,a+44),(x,y+240,b+44),69,7)
                s.beam(group,"rubber",(x+11,y,a+50),(x+11,y+240,b+50),7)
                for offset in (44,118,190):
                    z=a+(b-a)*offset/240+48
                    s.beam(group,"straw",(x,y+offset,z),(x-14,y+offset,z+rng.uniform(21,62)),5)

