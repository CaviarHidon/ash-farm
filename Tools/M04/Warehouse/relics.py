"""The old distribution network around the basin. World-space centimetres."""
from math import cos, sin, sqrt, tau
from random import Random


def _lathe(s, group, xy, profile, sides=16):
    """Turn a profile of (absolute height, radius, finish of the preceding band)."""
    rings = [[(xy[0]+r*cos(tau*i/sides), xy[1]+r*sin(tau*i/sides), z)
              for i in range(sides)] for z, r, _ in profile]
    for i, (_, _, mat) in enumerate(profile[1:]):
        faces = [(j, (j+1) % sides, sides+(j+1) % sides, sides+j) for j in range(sides)]
        s.prism(group, mat, rings[i]+rings[i+1], faces)
    s.prism(group, profile[1][2], rings[0], [tuple(reversed(range(sides)))])
    s.prism(group, profile[-1][2], rings[-1], [tuple(range(sides))])


def _cable(s, group, a, b, sag, thickness=6, steps=12):
    prev = a
    for i in range(1, steps+1):
        t = i/steps
        x, y, z = (p+(q-p)*t for p, q in zip(a, b))
        end = (x, y, z-4*t*(1-t)*sag)
        s.beam(group, "ink", prev, end, thickness)
        prev = end


def _viaduct(s, ground):
    """A curved grade with a sheared span. Keep the northbound road under the western span."""
    group = "Viaduct"
    rng = Random(8307)

    def centreline(x):
        return 8780+.125*x+.000017*x*x

    def point(x, side=0, drop=0):
        return x, centreline(x)+side, level+.022*x+drop

    def girder(a, b, w, depth, mat="concrete_dark"):
        s.beam(group, mat, point(*a), point(*b), w, depth)

    # Tie all piers to one grade, even along the excavated channel.
    piers = [-11100, -8700, -6100, -3260, 3080, 5620, 8100, 10300]
    level = 1690 + max(ground(x, centreline(x))-.022*x for x in piers+[0])
    fallen = ground(380, centreline(380))-level+48
    for x in piers + [-610]:
        _, y, top = point(x)
        base = ground(x, y)-170
        if x == -610:
            top = base+1040
        s.box(group, "concrete_dark", (x, y, base+103), (420, 684, 238), 12)
        s.box(group, "concrete", (x, y, (base+top-500)/2), (207, 375, top-500-base), 22)
        for side in (-1, 1):
            girder_z = top-280 if x != -610 else top-rng.randint(340, 510)
            s.beam(group, "concrete", (x, y+side*94, top-582), (x, y+side*368, girder_z), 186, 165)
            if x == -610:
                if side == -1:
                    cable_anchor = (x, y-323, girder_z-42)
                for offset in (-61, 29, 68):
                    s.beam(group, "rust", (x+offset, y+side*339, girder_z-48),
                           (x+offset+32, y+side*487, girder_z+rng.randint(60, 184)), 10)
        if x != -610:
            s.box(group, "concrete_dark", (x, y, top-274), (246, 1130, 112), 10)
            for offset in (-398, -134, 134, 398):
                s.box(group, "rubber", (x, y+offset, top-203), (120, 105, 34))

    # The slab is divided transversely only at its two sheared ends. Non-planar
    # breaks also expose the darker section of four separate prestressed beams.
    for span, (a, b, za, zb) in enumerate([
            (-11690, -11100, 0, 0), (-11100, -8700, 0, 0), (-8700, -6100, 0, 0),
            (-6100, -3260, 0, 0), (-3260, -2220, 0, -116),
            (380, 2940, fallen, -222), (3010, 5620, 0, 0), (5620, 8100, 0, 0),
            (8100, 10300, 0, 0), (10300, 11600, 0, -190)]):
        cut = span in (4, 5, 6, 9)
        count = 14 if cut else 1
        verts = []
        for j in range(count+1):
            y = -519+1038*j/count
            u = a+(rng.uniform(-92, 74) if span in (5, 6) else 0)
            v = b+(rng.uniform(-91, 100) if span in (4, 5, 9) else 0)
            verts.extend([point(u, y, za), point(v, y, zb), point(v, y, zb-58), point(u, y, za-58)])
        faces = [(3, 2, 1, 0), tuple(range(4*count, 4*count+4))]
        for j in range(count):
            for k in range(4):
                p, q = 4*j+k, 4*j+(k+1) % 4
                faces.append((p, q, q+4, p+4))
        s.prism(group, "concrete_dark" if span == 5 else "floor", verts, faces)
        for y in (-398, -134, 134, 398):
            girder((a, y, za-112), (b, y, zb-112), 54, 119)
            girder((a, y, za-172), (b, y, zb-172), 108, 32, "concrete")
            if span in (4, 9):
                for k in (-24, 14):
                    girder((b-48, y+k, zb-122), (b+rng.randint(92, 275), y+2*k, zb-rng.randint(127, 325)), 9, 9, "rust")
        for side in (-1, 1):
            y = side*491
            girder((a, y, za+12), (b, y, zb+12), 52, 35, "concrete")
            bays = round((b-a)/208)
            last = None
            for k in range(bays+1):
                t = (k+.03)/(bays+.06)
                x, z = a+(b-a)*t, za+(zb-za)*t
                if cut and rng.random() < .28:
                    last = None
                    continue
                tip = (x, y+side*(rng.uniform(16, 65) if cut else 0), z+(62 if cut else 102))
                girder((x, y, z+21), tip, 12, 12, "rust")
                if last:
                    girder(last, tip, 12, 23, "steel")
                last = tip
            if not cut and span % 2 == 0:
                x = a+477
                bend = 293 if span == 8 else 0
                girder((x, y, 12), (x+bend, y, 595), 18, 18, "dark")
                girder((x+bend, y, 595), (x+bend, y-side*124, 674), 14, 14, "dark")
                girder((x+bend, y-side*120, 674), (x+bend, y-side*237, 674), 42, 24, "zinc")
    # Unlit road signs on a light open gantry.
    for y in (-462, 462):
        for x in (-5150, -5030):
            girder((x, y, 0), (x, y, 621), 21, 21, "steel")
    for z in (512, 621):
        girder((-5150, -462, z), (-5150, 462, z), 19, 19, "rust")
        girder((-5030, -462, z), (-5030, 462, z), 19, 19, "rust")
    for k in range(8):
        girder((-5150, -462+k*115, 512), (-5150, -347+k*115, 621), 15, 15, "steel")
    for y in (-209, 175):
        s.box(group, "painted", point(-5010, y, 560), (35, 334, 196), 6, rot=(9 if y < 0 else 0, 0, 0))
    _cable(s, group, point(-2290, -494, -97), cable_anchor, 220, 10)
    for _ in range(32):
        x = rng.uniform(-2000, 200)
        _, y, _ = point(x, rng.uniform(-660, 650))
        # Leave the cart track underneath the broken span open.
        if abs(x+1430)<545:
            x = -1975 if x<-1430 else -885
        s.box(group, rng.choice(("concrete_dark", "concrete", "basalt")),
              (x, y, ground(x, y)), (rng.uniform(155, 455), rng.uniform(125, 319), rng.uniform(87, 164)),
              14, (rng.uniform(-29, 26), rng.uniform(-43, 42), rng.uniform(0, 180)))


def _power(s, ground):
    """Three intact lattice structures and an interrupted circuit at the basin edge."""
    g = "Power"
    previous = {}
    for x, y, lean, broken in ((5910, -14800, -320, False), (5400, -6640, 78, False),
                               (5190, 1860, -55, False), (5650, 6980, 645, True)):
        base = ground(x, y)
        def p(dx, dy, h):
            return x+dx+lean*h/2200, y+dy, base+h

        def beam(a, b, w, mat="dark"):
            s.beam(g, mat, p(*a), p(*b), w)

        stages = [(0, 366), (503, 250), (932, 146), (1250, 94)]
        if not broken:
            stages += [(1550, 111), (1840, 97), (2120, 76), (2400, 27)]
        else:
            stages += [(1420, 96)]

        def leg_width(z):
            for (a, u), (b, v) in zip(stages, stages[1:]):
                if a <= z <= b:
                    return u+(v-u)*(z-a)/(b-a)
            raise ValueError("Unsupported crossarm")
        for u in (-1, 1):
            for v in (-1, 1):
                tx, ty, _ = p(366*u, 366*v, 0)
                low = min(ground(tx, ty), base)-110
                s.box(g, "concrete_dark", (tx, ty, (low+base+75)/2), (119, 119, base+75-low), 7)
                for (z0, w0), (z1, w1) in zip(stages, stages[1:]):
                    beam((u*w0, v*w0, z0), (u*w1, v*w1, z1), 25)
                    if u > 0:
                        beam((u*w1, v*w1, z1), (-u*w1, v*w1, z1), 15)
                    if v > 0:
                        beam((u*w1, v*w1, z1), (u*w1, -v*w1, z1), 15)
                    beam((u*w0, v*w0, z0), (-u*w1, v*w1, z1), 12, "rust")
                    beam((u*w0, v*w0, z0), (u*w1, -v*w1, z1), 12, "steel")
        for side in (-1, 1):
            arms = ((1350, 410),) if broken else ((1320, 508), (1710, 438), (2090, 352))
            for tier, (h, reach) in enumerate(arms):
                dx = reach*side
                dz = h-(442 if broken and side > 0 else 0)
                for yy in (-1, 1):
                    for z in (h-96, h+64):
                        width = leg_width(z)
                        beam((side*width, yy*width, z), (dx, 0, dz), 20)
                beam((dx, 0, dz), (dx, 0, dz-124), 17)
                for k in range(4):
                    s.cyl(g, "painted", p(dx, 0, dz-25*k-24), p(dx, 0, dz-25*k-12), 23, 7)
                hook = p(dx, 0, dz-124)
                key = (side, tier)
                if key in previous:
                    _cable(s, g, previous[key], hook, 324+79*tier)
                previous[key] = hook
                if broken:
                    _cable(s, g, hook, (x+1210*side, y+397, ground(x+1210*side, y+397)), 265)


_BINS = (-11100, -9930, -7660)
_LIFT, _ROW = -8905, 5330


def grain_paths(ground):
    """Local cm. The foundation, ramp and walk test share the sampled grade."""
    paths = {}
    for i, x in enumerate((*_BINS, _LIFT)):
        tower = x == _LIFT
        a, b = (205,250) if tower else (546,546)
        # Keep the ramp toe north of the jerboa habitat around (-8592,3909).
        start = 4700 if tower else 4480
        front = _ROW-b
        floor = 17 + max(ground(x+dx,_ROW+dy)
                         for dx in range(-a,a+1,40) for dy in range(-b,b+1,40)
                         if tower or dx*dx+dy*dy <= a*a)
        name = "GrainLiftRoom" if tower else f"GrainBin{i+1:02d}"
        paths[name] = [(x,start,ground(x,start)+5),(x,front-12,floor+1.5),
                       (x,front+45,floor+1.5),(x,_ROW+32,floor)]
    return paths


def _grain_door(s, path, front, title):
    """Load ramp, skids and a distorted overhead shutter, facing south."""
    g = "Relics"
    x,_,floor = path[-1]
    for a,b in zip(path[:2],path[1:3]):
        verts = [(x+u,y,z+dz) for dz in (0,-26)
                 for u,(_,y,z) in ((-142,a),(142,a),(142,b),(-142,b))]
        s.prism(g,"tread",verts,[(0,1,2,3),(7,6,5,4)]+
                [(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)])
    for side in (-1,1):
        u = x+side*139
        for a,b in zip(path[:2],path[1:3]):
            s.beam(g,"old_paint",(u,a[1],a[2]+5),(u,b[1],b[2]+5),12,12)
        s.box(g,"steel",(u,front,floor+162),(20,45,324),2)
        s.box(g,"old_paint",(u,front-25,floor+108),(19,6,146))
        for k in range(4):
            s.box(g,"dark",(u,front-30,floor+54+k*34),(20,5,16),rot=(0,side*24,0))
        s.box(g,"rust",(u+side*20,front-10,floor+257),(19,42,106),rot=(0,side*8,0))
    s.box(g,"rust",(x,front-8,floor+322),(345,68,52),6,rot=(0,-3,0))
    s.box(g,"ink",(x,front-45,floor+328),(271,8,48))
    s.text(g,"paper",title,(x,front-50,floor+329),29)
    s.box(g,"warm",(x-44,front-25,floor+290),(78,21,6))
    _cable(s,g,(x-139,front-49,floor+306),(x+139,front-49,floor+302),34,4,7)


def _grain_bin(s, i, h, path):
    """An accessible maintenance deck beneath each surviving grain hopper."""
    g = "Relics"
    x,y,z = path[-1][0],_ROW,path[-1][2]
    finish = ("painted","concrete_dark","rust")[i]
    def ring(k, radius, height):
        a = tau*k/20
        return x+radius*cos(a), y+radius*sin(a), z+height

    _lathe(s,g,(x,y),[(z-337,546,None),(z-13,546,"concrete_dark"),
                       (z,546,"steel")],20)
    # Both sides of the corrugated shell and the reveals at the gaps are real
    # geometry. Sectors 14/15 face south. Two lost side panels admit daylight.
    for j in range(20):
        bands = [(0,498,finish)]
        if j in (14,15):
            bands = [(317,498,finish)]
        elif j in (0,1,8,9):
            bands = [(0,106,"concrete_dark"),(367,498,finish)]
            if j != (0 if i==1 else 8):
                s.beam(g,"rust",ring(j,470,97),ring(j+1,470,379),13)
            else:
                s.beam(g,"steel",ring(j,472,371),ring(j+.64,415,266),12)
                s.beam(g,"rust",ring(j+.64,415,266),ring(j+.67,431,204),9)
        for lo,hi,material in bands:
            verts = [ring(k,r,t) for t in (lo,hi)
                     for k,r in ((j,491),(j+1,491),(j+1,458),(j,458))]
            s.prism(g,material,verts,[(3,2,1,0),(4,5,6,7)]+
                    [(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)])
        if j%2==0:
            s.cyl(g,"steel",ring(j,491,0),ring(j,491,h-z),13,6)
        if j not in (14,15):
            s.beam(g,"rust",ring(j,494,51),ring(j+1,494,51),13,15)
        s.beam(g,"dark",ring(j,496,432),ring(j+1,496,432),17,17)
    _lathe(s,g,(x,y),[(z+498,491,None),(h-146,491,finish),(h-54,491,"white"),
                       (h,491,finish),(h+10,528,"dark"),(h+258,71,"rust"),
                       (h+321,71,"steel")],20)
    for level in range(667,int(h-z),250):
        s.cyl(g,"dark",(x,y,z+level),(x,y,z+level+14),501,20)
    _grain_door(s,path,y-473,f"BIN   /   0{i+1}")
    # Truss, dented funnel, inspection lamp and an off-centre discharge tube.
    for u in (-213,213):
        s.beam(g,"steel",(x+u,y-397,z+468),(x+u,y+397,z+468),22,34)
        s.box(g,"warm",(x+u,y-161,z+446),(22,91,9))
    _lathe(s,g,(x,y+148),[(z+305,49,None),(z+341,49,"steel"),
                           (z+452,183,"rust"),(z+498,183,"dark")],12)
    s.beam(g,"steel",(x,y+148,z+336),(x-196,y+173,z+226),55)
    s.cyl(g,"rust",(x-196,y+173,z+227),(x-196,y+173,z+151),36)
    _cable(s,g,(x-213,y-305,z+465),(x+213,y-237,z+464),98,5)
    # A different fate for each compartment. Leave the central aisle open.
    if i==0:
        for u,v in ((-208,176),(-304,53),(241,126)):
            _lathe(s,g,(x+u,y+v),[(z,58,None),(z+12,61,"dark"),
                   (z+101,61,"painted"),(z+110,65,"steel"),(z+118,58,"ochre")],12)
        for k in range(4):
            s.box(g,"canvas",(x+236,y-171,z+18+k*34),(118,78,35),12,(0,0,k*9))
    elif i==1:
        for j in range(3):
            u = x+241 if j==0 else x-241
            v = y-128 if j==2 else y+122
            s.box(g,"wood",(u,v,z+71),(131,127,141),5)
            for a in (-41,41):
                s.box(g,"rust",(u+a,v,z+71),(11,131,144))
            s.beam(g,"wood",(u-56,v-69,z+12),(u+56,v-69,z+132),14)
        s.box(g,"rust",(x+241,y-105,z+21),(144,198,37),8)
        s.beam(g,"steel",(x+241,y-178,z+26),(x+241,y-249,z+128),13)
        s.box(g,"rubber",(x+241,y-249,z+128),(81,14,14))
    else:
        for side in (-1,1):
            u = x+side*269
            s.box(g,"wood",(u,y,z+25),(109,244,52),6)
            s.box(g,"canvas",(u,y,z+59),(104,238,18),7)
            s.box(g,"olive",(u,y-31,z+73),(113,169,17),6)
            s.box(g,"paper",(u,y+83,z+80),(77,42,23),9,rot=(0,0,8*side))
        s.box(g,"dark",(x,y+362,z+172),(324,13,131),3)
        s.text(g,"old_paint","RATIONS",(x,y+354,z+189),39)
        s.text(g,"paper","LAST   04",(x,y+354,z+143),28)


def _grain_lift(s, datum, path):
    """Machine room in the square elevator shaft, with the lift jammed above."""
    g = "Relics"
    x,y,z = _LIFT,_ROW,path[-1][2]
    roof = datum+2212
    s.box(g,"concrete_dark",(x,y,(z+409+roof)/2),(401,494,roof-z-409),12)
    s.box(g,"shop_floor",(x,y,z-114),(400,494,228))
    s.box(g,"concrete_dark",(x,y+230,z+208),(400,35,416))
    for side in (-1,1):
        u = x+side*186
        s.box(g,"concrete_dark",(u,y,z+52),(31,494,104))
        s.box(g,"concrete_dark",(u,y,z+360),(31,494,106))
        for v in (-175,175):
            s.box(g,"concrete_dark",(u,y+v,z+201),(31,144,215))
        s.box(g,"concrete",(x+side*169,y-228,z+207),(62,37,414))
        s.box(g,"steel",(x+side*119,y+144,z+206),(13,31,414))
        s.cyl(g,"rust",(x+side*81,y+146,z+83),(x+side*81,y+146,z+416),6)
        s.beam(g,"zinc",(u,y-102,z+97),(u,y+83,z+292),7)
        s.box(g,"warm",(x+side*93,y-52,z+404),(21,132,14))
    s.box(g,"concrete_dark",(x,y-228,z+365),(282,37,97))
    _grain_door(s,path,y-247,"LIFT   /   04")
    # Broken belt and bucket chain behind the old control stand.
    s.box(g,"rubber",(x,y+173,z+207),(109,17,414))
    for k in range(6):
        s.box(g,"rust",(x,y+138,z+62*k+32),(96,64,35),3,(-16,0,0))
    s.box(g,"painted",(x-137,y-106,z+62),(55,86,124),4)
    s.box(g,"ink",(x-134,y-106,z+129),(62,87,18),3,rot=(0,14,0))
    for k,mat in enumerate(("warm","oxblood","old_paint")):
        s.box(g,mat,(x-134,y-128+22*k,z+139),(16,14,8),1,rot=(0,14,0))
    for v in (-250,250):
        _cable(s,g,(x-299,y+v,z+618),(x+313,y+v,z+688),179,8)


def _cooperative(s, ground):
    """Tile-red water tank, disused grain bins and their conveyor gallery."""
    g = "Relics"
    x, y = -6530, 4450
    z = ground(x, y)
    _lathe(s, g, (x, y), [
        (z+1060, 105, None), (z+1250, 334, "rust"), (z+1325, 384, "dark"),
        (z+1540, 384, "rust"), (z+1666, 384, "white"), (z+1850, 384, "rust"),
        (z+1864, 408, "steel"), (z+1984, 76, "painted"), (z+2065, 76, "dark")], 20)
    s.cyl(g, "rust", (x, y, z-128), (x, y, z+1090), 51)
    for i in range(8):
        def leg(j, r, height):
            return x+r*cos(tau*j/8), y+r*sin(tau*j/8), z+height
        start = leg(i, 391, 0)
        s.beam(g, "steel", (*start[:2], ground(*start[:2])-72), leg(i, 283, 1240), 37)
        for k in (0, 1):
            a, b = 386-k*50, 336-k*50
            s.beam(g, "dark", leg(i, a, 90+536*k), leg(i+1, b, 626+536*k), 17)
            s.beam(g, "rust", leg(i, b, 626+536*k), leg(i+1, b, 626+536*k), 18)
        s.beam(g, "dark", leg(i, 294, 1190), leg(i, 466, 1342), 20)
        s.beam(g, "steel", leg(i, 466, 1342), leg(i+1, 466, 1342), 75, 21)
        s.beam(g, "dark", leg(i, 466, 1342), leg(i, 466, 1446), 10)
        s.beam(g, "rust", leg(i, 466, 1446), leg(i+1, 466, 1446), 10)

    y = _ROW
    datum = max(ground(x, y) for x in (-11100, -8910, -7660))
    routes = grain_paths(ground)
    for i in range(len(_BINS)):
        _grain_bin(s,i,datum+(1570 if i<2 else 1130),routes[f"GrainBin{i+1:02d}"])
    for x in (-9210, -8600):
        for v in (-1, 1):
            yy = y+v*310
            s.beam(g, "steel", (x, yy, ground(x, yy)-154), (x, yy, datum+2300), 54)
            for k in range(5):
                bottom = datum+450*k
                s.beam(g, "rust", (x, yy, bottom), (x, y-v*310, bottom+450), 27)
    _grain_lift(s,datum,routes["GrainLiftRoom"])
    s.box(g, "painted", (-8905, y, datum+2400), (839, 795, 339), 10)
    for x in range(-9210, -8580, 122):
        s.box(g, "ink", (x, y-401, datum+2438), (103, 16, 129))
    for start, stop, slope in ((-11310, -8905, 0), (-8905, -7290, -.28)):
        for side in (-1, 1):
            def pt(i, h):
                dx = (stop-start)*i/10
                return start+dx, y+side*132, datum+1924+h+dx*slope
            for h in (0, 210):
                s.beam(g, "rust", pt(0, h), pt(10, h), 24)
            for i in range(10):
                s.beam(g, "steel", pt(i, (i % 2)*210), pt(i+1, (1-i % 2)*210), 19)
            for x in ((-11100, -9930) if slope == 0 else (-7660,)):
                s.beam(g, "steel", (x, y+132*side, datum+(1590 if slope == 0 else 1190)),
                       (x, y+132*side, datum+1924+(x-start)*slope), 37)


def _cooling_towers(s, ground):
    """Hollow shells with ragged rims and a daylight gap above the diagonal columns."""
    g = "Relics"
    rng = Random(601)
    for x, y, broken in ((-2790, -14400, True), (1350, -17100, False)):
        base = ground(x, y)
        n = 40
        def point(j, h, inset=0):
            angle = tau*j/n
            r = 808*sqrt(1+((h-3200)/1940)**2)-inset
            return x+r*cos(angle), y+r*sin(angle), base+h

        for j in range(n):
            for k in (-1, 1):
                tx, ty, _ = point(j, 80)
                s.beam(g, "concrete_dark", (tx, ty, ground(tx, ty)-135), point(j+k, 595), 62)
        rim = []
        for j in range(n):
            loss = max(0, 2010-138*abs(j-10))+rng.uniform(0, 416) if broken else 0
            rim.append(4380-loss)
        for j in range(n):
            k = (j+1) % n
            levels = (560, 684, 1030, 1520, 1950, 2510, 3070, 3570, 3940, 4190, 4320, 4380)
            for lo, hi in zip(levels, levels[1:]):
                if lo >= max(rim[j], rim[k]):
                    break
                # Clip both ends independently against a common rim. A triangle
                # closes the transition where only one side reaches this band.
                corners = [(j, min(lo, rim[j])), (k, min(lo, rim[k]))]
                if lo < rim[k]:
                    corners.append((k, min(hi, rim[k])))
                if lo < rim[j]:
                    corners.append((j, min(hi, rim[j])))
                mat = "rust" if lo == 3940 else "concrete_dark" if lo in (560, 4320) else "concrete"
                for inset in (0, 45):
                    verts = [point(index, h, inset) for index, h in corners]
                    face = tuple(range(len(verts)))
                    s.prism(g, "concrete_dark" if inset else mat, verts, [face[::-1] if inset else face])
            a, b = rim[j], rim[k]
            s.prism(g, "concrete_dark", [point(j, a), point(k, b),
                    point(k, b, 45), point(j, a, 45)], [(0, 1, 2, 3)])
            if broken and rng.random() < .57:
                s.beam(g, "rust", point(j, a-43, 19), point(j+.12, a+rng.uniform(65, 267), 21), 16)


def _windfarm(s, ground):
    g = "Relics"
    for i, (x, y, h, pitch) in enumerate(((14680, -6570, 3500, .44), (18840, -980, 4050, 1.1),
                                          (15560, 5270, 3220, .08))):
        z = ground(x, y)
        hub = z+h
        _lathe(s, g, (x, y), [(z-235, 229, None), (z+146, 218, "concrete_dark"),
            (z+147, 145, "dark"), (hub-460, 92, "white"), (hub-309, 88, "rust"),
            (hub-79, 82, "white")])
        s.box(g, "concrete", (x, y, hub), (581, 254, 264), 54)
        s.cyl(g, "rust", (x-422, y, hub), (x-265, y, hub), 125)
        for j in range(3):
            a = pitch+j*tau/3
            def blade(r, w, u):
                return x-372+u, y+r*cos(a)-w*sin(a), hub+r*sin(a)+w*cos(a)
            length = 392 if (j == i and i != 1) else h*.47
            # Swept leading edge, thick root and a narrow tip.
            verts = [blade(r, w+side*width, u) for u in (-26, 26)
                     for r, w, width in ((57, 0, 43), (316, 32, 101), (length, -77, 15))
                     for side in (-1, 1)]
            faces = [(0, 1, 3, 2), (2, 3, 5, 4), (6, 8, 9, 7), (8, 10, 11, 9)]
            edge = (0, 2, 4, 5, 3, 1, 0)
            faces += [(p, q, q+6, p+6) for p, q in zip(edge, edge[1:])]
            if i == 1:
                s.prism("TurbineRotor", "white", [(a-x+372,b-y,c-hub) for a,b,c in verts], faces)
            else:
                s.prism(g, "white", verts, faces)


def build(s, ground):
    _viaduct(s, ground)
    _power(s, ground)
    _cooperative(s, ground)
    _cooling_towers(s, ground)
    _windfarm(s, ground)
