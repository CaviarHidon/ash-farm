"""The fractured observatory. Author-space cm, with the processional way along +Y.

Gate is placed at the basin origin. GateRotor uses centre-relative coordinates
so all of its bearings turn as one rigid body about the author's Y axis.
"""
from math import ceil, cos, radians, sin
from random import Random


CENTER = (1200, 16700, 5150)
DECK = 618
GATE = "Gate"
ROTOR = "GateRotor"


def _site(x, y, z):
    return CENTER[0]+x, CENTER[1]+y, z


def _polar(group, angle, r, depth):
    a = radians(angle)
    u, v = r*cos(a), r*sin(a)
    if group == ROTOR:
        return u, depth, v
    if group == "paving":
        return _site(u, -v, depth)
    return _site(u, depth, CENTER[2]+v)


def _loft(s, group, mat, rings):
    """Closed solid. The section winds anticlockwise along the sweep."""
    n = len(rings[0])
    last = (len(rings)-1)*n
    faces = [tuple(reversed(range(n))), tuple(range(last, last+n))]
    for start in range(0, last, n):
        for k in range(n):
            i, j = start+k, start+(k+1) % n
            faces.append((i, j, j+n, i+n))
    s.prism(group, mat, [p for ring in rings for p in ring], faces)


def _arc(s, group, mat, begin, end, inner, outer, front, back, bevel=0):
    c = bevel
    if c:
        profile = [(inner+c,front), (outer-c,front), (outer,front+c), (outer,back-c),
                   (outer-c,back), (inner+c,back), (inner,back-c), (inner,front+c)]
    else:
        profile = [(inner,front), (outer,front), (outer,back), (inner,back)]
    count = ceil((end-begin)/4)
    rings = [[_polar(group, begin+(end-begin)*i/count, r, y) for r, y in profile]
             for i in range(count+1)]
    _loft(s, GATE if group == "paving" else group, mat, rings)


def _needle(s, group, mat, angle, r, depth, length, width, thickness, twist=0):
    """An uneven double-ended faceted crystal, aligned radially in the ring."""
    x,y,z = _polar(group, angle, r, depth)
    a = radians(angle+twist)
    def point(u, v, w):
        return x+u*cos(a)-w*sin(a), y+v, z+u*sin(a)+w*cos(a)
    verts = [point(0, thickness*cos(j*radians(60)), width*sin(j*radians(60)))
             for j in range(6)]
    verts += [point(length*.63, 0, 0), point(-length*.37, 0, 0)]
    faces = [(k,(k+1)%6,6) for k in range(6)] + [((k+1)%6,k,7) for k in range(6)]
    s.prism(group, mat, verts, faces)


def _crown(s):
    # A plated, hollow-looking outer race. Two unequal missing sectors expose
    # the return conduits and the short flanges on either side of the fracture.
    for i in range(24):
        if i in (2,3,4,13):
            continue
        a = 15*i
        _arc(s,GATE,"eclipse",a+.08,a+14.92,3090,3760,-253,253,56)
        _arc(s,GATE,"brass",a+.3,a+14.7,3016,3120,-133,133,25)
        _arc(s,GATE,"aether",a+.94,a+14.06,3028,3073,-147,147)
        _arc(s,GATE,"eclipse",a+.5,a+14.5,2965,3032,-101,101)
        # Offset the ceramic outer shell; the gaps become shadowed expansion joints.
        _arc(s,GATE,"ceramic" if i not in (1,5,12,21) else "concrete_dark",
             a+.58,a+14.42,3510,3820,-308,308,54)
        for side in (-1,1):
            def facing(mat, lo, hi, r0, r1, d, t, chamfer=0):
                _arc(s,GATE,mat,a+lo,a+hi,r0,r1,side*d-t,side*d+t,chamfer)
            facing("brass",.56,14.44,3460,3532,266,29,10)
            facing("zinc",.7,14.3,3154,3191,260,18)
            facing("eclipse",1.1,13.9,3604,3662,310,9)
            if i not in (1,5,12,14):
                facing("aether",2.2,11.4,3627,3640,320,4)
            for j in range(3):
                facing("brass" if j == 0 else "zinc",1+j*.92,1.40+j*.92,
                       3225,3422-44*j,260,18)
            if i % 3 == 0:
                p = _polar(GATE,a+8,3320,side*252)
                q = _polar(GATE,a+8,3320,side*333)
                s.cyl(GATE,"brass",p,q,112,12)
                s.cyl(GATE,"eclipse",q,_polar(GATE,a+8,3320,side*347),84,12)
                _needle(s,GATE,"amber_arc",a+8,3314,side*348,134,27,16)
        if i in (0,6,8,10,12,15,21,23):
            _arc(s,GATE,"eclipse",a+.22,a+3,3730,4068,-145,145,30)
            _needle(s,GATE,"ceramic",a+1.6,4040,0,612 if i in (6,8,10) else 334,104,122)
    for a,b in ((30,39),(65,75),(195,204),(208,210)):
        for r,d in ((3090,-42),(3260,170),(3495,-170)):
            _arc(s,GATE,"brass" if r == 3090 else "rust",a-.3,b+.3,r,r+63,d-30,d+30)
    # The ceramic shell is pulled apart along one side, with suspended shards
    # decreasing in size towards the centre of the missing arc.
    for a,b,r,d in ((30.7,34.6,3670,81),(68.5,74.3,3815,-41),(61,65,3980,-240),
                    (40.3,43.9,3180,166),(198,204,3720,138),(206,209,3320,-119)):
        _arc(s,GATE,"concrete_dark",a,b,r-227,r+90,d-160,d+160,43)
        _arc(s,GATE,"ceramic",a+.28,b-.28,r+30,r+185,d-181,d+181,26)
    rng = Random(578)
    for a,span,num in ((34,35,39),(197,11,13)):
        for j in range(num):
            length = rng.uniform(74,338)
            _needle(s,GATE,rng.choice(("basalt","eclipse","ceramic","brass","lilac")),
                    a+rng.random()*span,rng.uniform(2850,4170),rng.uniform(-540,540),
                    length,.21*length,.16*length,rng.uniform(-76,76))


def _orrery(s):
    # Two thin orbital tracks at different depths. Wide gaps between the three
    # counterweights make the in-game rotation visible even at a distance.
    for i in range(12):
        a = 30*i
        _arc(s,ROTOR,"brass",a+.09,a+29.91,2338,2410,-42,42,13)
        _arc(s,ROTOR,"lilac",a+.18,a+29.82,2306,2353,-27,27)
        if i not in (1,5,9):
            _arc(s,ROTOR,"eclipse",a+.5,a+29.5,2507,2590,34,164,17)
            _arc(s,ROTOR,"ceramic",a+1.3,a+28.7,2525,2554,14,40)
        for j in range(3):
            phi = a+j*10+2
            _arc(s,ROTOR,"brass",phi,phi+.72,2170 if j == 0 else 2240,2316,-16,16)
        if i%4 != 1:
            s.beam(ROTOR,"brass",_polar(ROTOR,a+15,2374,12),
                   _polar(ROTOR,a+18,2544,98),36,60)
    for a in (14,134,254):
        _arc(s,ROTOR,"eclipse",a-6,a+6,2074,2678,-144,195,44)
        for d in (-1,1):
            p = _polar(ROTOR,a,2370,130*d)
            q = _polar(ROTOR,a,2370,230*d)
            s.cyl(ROTOR,"ceramic",p,q,201,12)
            s.cyl(ROTOR,"brass",q,_polar(ROTOR,a,2370,247*d),144,12)
            _needle(s,ROTOR,"aether",a,2350,248*d,240,54,68)
        _needle(s,ROTOR,"eclipse",a,1870,0,1048,177,106,180)
        _needle(s,ROTOR,"brass",a,1750,-14,886,92,129,180)
        _needle(s,ROTOR,"lilac",a,1630,-14,449,33,141,180)
    # Suspended stellar focus. Its silhouette remains legible against open sky.
    for a in (8,128,248):
        _arc(s,ROTOR,"brass",a,a+101,738,790,-38,38,9)
        _arc(s,ROTOR,"aether",a+5,a+74,710,748,-14,14)
    _needle(s,ROTOR,"eclipse",73,0,0,1275,265,227)
    _needle(s,ROTOR,"lilac",73,0,0,1160,182,284)
    _needle(s,ROTOR,"aether",73,0,0,862,60,345)


def _tier(s, mat, levels):
    """Stepped or raked plinths. Each level specifies x,y,z, half-extents and cut."""
    rings = []
    for x,y,z,u,v,c in levels:
        rings.append([_site(x+a,y+b,z) for a,b in (
            (-u+c,-v),(u-c,-v),(u,-v+c),(u,v-c),
            (u-c,v),(-u+c,v),(-u,v-c),(-u,-v+c))])
    _loft(s,GATE,mat,rings)


def _abutments(s):
    # The ring floats over two asymmetrical banks of gravity anchors. Keep a
    # clear space between the pole shoes and the lower edge of the crown.
    for side in (-1,1):
        x = 2960*side
        _tier(s,"concrete_dark",[(x,0,482,772,1150,265),(x,0,846,707,1102,251),
                                 (x,0,916,655,1002,201)])
        _tier(s,"eclipse",[(x,0,916,620,936,177),(x+side*164,0,1490,511,795,118)])
        _tier(s,"brass",[(x+side*164,0,1490,519,803,119),(x+side*174,0,1550,515,799,118)])
        _tier(s,"eclipse",[(x+side*174,0,1550,470,710,119),(x+side*295,0,1888,343,538,98)])
        for dy in (-465,0,465):
            pole = x+side*326
            for z1,z2,r,mat in ((1834,1980,233,"concrete_dark"),(1980,2010,201,"brass"),
                                  (2010,2038,174,"aether"),(2038,2120,187,"eclipse")):
                s.cyl(GATE,mat,_site(pole,dy,z1),_site(pole,dy,z2),r,12)
        for dy in (-1,1):
            for dx in (-380,0,380):
                s.beam(GATE,"ceramic",_site(x+dx,dy*936,946),_site(x+dx+side*155,dy*800,1450),185,105)
            for j in range(4):
                s.box(GATE,"zinc",_site(x+side*222,dy*1152,593+j*62),(501,104,30),5)
        # The surviving spire is twice the height of its broken counterpart.
        tall = 3690 if side < 0 else 2510
        outer = side*3860
        _tier(s,"eclipse",[(outer,0,472,311,631,126),(outer,0,1250,222,487,81),
                           (side*3990,0,tall,143,266,65)])
        for dy in (-1,1):
            s.beam(GATE,"brass",_site(outer,dy*487,1250),_site(side*3990,dy*266,tall),126,62)
            s.beam(GATE,"aether",_site(outer,dy*530,1250),_site(side*3990,dy*306,tall-7),29,34)
        _tier(s,"ceramic",[(side*3990,0,tall,145,267,66),(side*4080,0,tall+354,65,114,44)])
        for y in (-1350,1350):
            x0 = side*2320
            apex = 2260 if side*(1 if y>0 else -1) > 0 else 1540
            _tier(s,"basalt",[(x0,y,463,380,447,166),(x0,y,860,284,327,97)])
            _tier(s,"ceramic",[(x0,y,860,250,299,85),(x0+side*173,y,apex,137,163,46)])
            for d in (-1,1):
                s.beam(GATE,"eclipse",_site(x0,d*297+y,865),
                       _site(x0+side*173,d*165+y,apex),124,38)
                s.beam(GATE,"amber_arc",_site(x0,d*321+y,871),
                       _site(x0+side*173,d*189+y,apex-6),23,19)
            _tier(s,"brass",[(x0+side*173,y,apex,143,170,47),(x0+side*194,y,apex+151,55,72,32)])


def _way(s, ground):
    # Single face between the two ramp heads, so the collision surface has no
    # internal kerbs across the walking line. All inlays project by at most 3 cm.
    s.box(GATE,"shop_floor",_site(0,0,558),(1180,5200,120))
    for sign in (-1,1):
        y = sign*3200
        toe = ground(*_site(0,y,0)[:2])
        p = [_site(-590,y,toe),_site(590,y,toe),_site(590,sign*2600,DECK),_site(-590,sign*2600,DECK)]
        if sign > 0:
            p.reverse()
        _loft(s,GATE,"shop_floor",[[(x,v,488) for x,v,_ in p], p])
        for dx in (-1,1):
            for x,mat,w in ((455,"brass",13),(513,"eclipse",42)):
                s.beam(GATE,mat,_site(dx*x,y,toe),_site(dx*x,sign*2600,DECK),w,3)
                s.box(GATE,mat,_site(dx*x,sign*1790,DECK),(w,1620,3))
            for i in range(8):
                t = 1055+i*201
                s.box(GATE,"aether" if i%3 == 0 else "ceramic",
                      _site(dx*513,sign*t,DECK+1.6),(10,116,1.3))
                s.box(GATE,"concrete_dark",_site(dx*565,sign*(t+21),DECK+7),(43,191,18),3)
            for y0,h in ((1340,278),(2190,542),(2780,182)):
                u, v = 781*dx, sign*y0
                _tier(s,"concrete_dark",[(u,v,490,133,155,28),(u,v,639,120,132,28)])
                _tier(s,"eclipse",[(u,v,639,109,119,31),(u+dx*32,v,640+h,69,89,24)])
                for q in (-1,1):
                    s.beam(GATE,"ceramic",_site(u,v+q*120,641),
                           _site(u+dx*32,v+q*90,640+h),96,22)
                    s.beam(GATE,"brass",_site(u,v+q*134,644),
                           _site(u+dx*32,v+q*104,636+h),19,12)
                s.cyl(GATE,"brass",_site(u+dx*32,v,640+h),_site(u+dx*32,v,658+h),74,8)
                s.cyl(GATE,"aether",_site(u+dx*32,v,658+h),_site(u+dx*32,v,696+h),61,8)
                s.cyl(GATE,"eclipse",_site(u+dx*32,v,696+h),_site(u+dx*32,v,722+h),76,8)
            # A low console at each end of the ramp head. Its luminous compass
            # is aimed at the suspended focus rather than at a cardinal direction.
            u,v = dx*523,sign*2510
            s.box(GATE,"eclipse",_site(u,v,679),(104,107,118),8)
            s.box(GATE,"brass",_site(u,v,734),(97,115,17),4)
            s.box(GATE,"dark",_site(u,v,747),(95,112,15),4)
            s.cyl(GATE,"brass",_site(u,v,754),_site(u,v,758),41,16)
            s.cyl(GATE,"eclipse",_site(u,v,758),_site(u,v,760),36,16)
            for a in range(0,360,45):
                t = radians(a)
                s.box(GATE,"ceramic",_site(u+30*cos(t),v+30*sin(t),761),(7,3,2),rot=(0,0,a))
            s.beam(GATE,"amber_arc",_site(u+dx*3,v+sign*13,762),_site(u-dx*6,v-sign*29,762),4,3)
            for z in (677,688,699):
                s.box(GATE,"zinc",_site(u-dx*52,v,z),(9,67,3))
    for side in (-1,1):
        s.box(GATE,"shop_floor",_site(1005*side,0,558),(830,1960,120))
        for y in (-1,1):
            s.box(GATE,"brass",_site(1005*side,944*y,618),(823,19,3))
        # A second pair of ramps leaves three metres clear of the abutment toes.
        toe = ground(*_site(side*1880,0,0)[:2])
        p = [_site(1420*side,-635,618),_site(1880*side,-635,toe),
             _site(1880*side,635,toe),_site(1420*side,635,618)]
        if side < 0:
            p.reverse()
        _loft(s,GATE,"concrete_dark",[[(x,y,488) for x,y,_ in p],p])
        for y in (-596,596):
            s.beam(GATE,"brass",_site(1420*side,y,618),_site(1880*side,y,toe),23,4)
        # Removable bearing tiles at the four corners of the observation deck.
        for y in (-705,705):
            x = 1120*side
            s.box(GATE,"eclipse",_site(x,y,618),(488,319,3),.5)
            for j in range(-3,4):
                s.box(GATE,"hatch",_site(x+j*68,y,620),(65,303,1.7))
                for dy in (-126,126):
                    s.cyl(GATE,"brass",_site(x+j*68,y+dy,620),_site(x+j*68,y+dy,621.6),5,6)
    # Brass planisphere with broken tracks echoing the gaps in the hanging race.
    for i in range(24):
        a = 15*i
        _arc(s,"paving","eclipse",a+.1,a+14.9,792,938,617,619)
        _arc(s,"paving","brass",a+.2,a+14.8,799,809,618.6,620)
        _arc(s,"paving","brass",a+.2,a+14.8,922,930,618.6,620)
        if i not in (2,3,4,13):
            _arc(s,"paving","aether" if i%3 == 0 else "ceramic",a+.9,a+9,848,870,619,620)
            _arc(s,"paving","brass",a+10,a+11.6,833,886,619,620)
        _arc(s,"paving","brass",a+.5,a+14.5,514,537,617.5,619.6)
        if i % 3 == 0:
            for d in (-1,1):
                s.beam(GATE,"brass",_polar("paving",a+7*d,272,618),
                       _polar("paving",a,695 if i%6==0 else 440,618),18,3)
    s.cyl(GATE,"eclipse",_site(0,0,617),_site(0,0,619),255,36)
    s.cyl(GATE,"brass",_site(0,0,619),_site(0,0,620),220,36)
    s.cyl(GATE,"basalt",_site(0,0,620),_site(0,0,621),202,36)
    for a in range(0,360,60):
        for d in (-1,1):
            s.beam(GATE,"lilac",_polar("paving",a+26*d,54,621),
                   _polar("paving",a,176,621),9,1.8)


def build(s, ground):
    _way(s,ground)
    _abutments(s)
    _crown(s)
    _orrery(s)
