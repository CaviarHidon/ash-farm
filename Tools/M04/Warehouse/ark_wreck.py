"""ARK 17 field laboratory. Local +X is the split stern, local Z=0 is the salt pan.

The service deck is continuous down to the original ramp lip. The broken dorsal
skin leaves the route visible from the game's high camera. Everything, including
the ramp, uses the same collision mesh as the rest of the basin.
"""
from math import cos, sin, radians
from random import Random

from station_geometry import outward


def _p(x, y, z):
    return -15000 + x, -5000 + y, 95 + z


def _box(s, m, c, size, bevel=0, rot=(0, 0, 0)):
    s.box("Ark", m, _p(*c), size, bevel, rot)


def _strut(s, m, a, b, w, h=None):
    s.beam("Ark", m, _p(*a), _p(*b), w, h)


def _tube(s, m, a, b, r, n=8):
    s.cyl("Ark", m, _p(*a), _p(*b), r, n)


def _wiring(s, m, start, end, sag, r, n=9):
    prev = start
    for i in range(1, n+1):
        t = i/n
        x, y, z = (a + (b-a)*t for a, b in zip(start, end))
        pt = (x, y, z-4*t*(1-t)*sag)
        _tube(s, m, prev, pt, r, 6)
        prev = pt


def _skin(s, m, front, back):
    """A closed convex armour panel extruded between two corresponding outlines."""
    pts = [_p(*v) for v in front+back]
    n = len(front)
    centre = tuple(sum(row)/len(pts) for row in zip(*pts))
    faces = [tuple(range(n)), tuple(range(n, n*2))]
    faces += [(i, (i+1)%n, n+(i+1)%n, n+i) for i in range(n)]
    s.prism("Ark", m, pts, [outward(pts, f, centre) for f in faces])


def _polar(x, y, z, radius, degrees):
    a = radians(degrees)
    return x, y + radius*cos(a), z + radius*sin(a)


def _band(s, m, y, z, x0, x1, r0, r1, depth, a=0, b=360, steps=24):
    """Tapered annulus with a real interior. Partial arcs expose their end caps."""
    rings = []
    faces = []
    for i in range(steps+1):
        t = a+(b-a)*i/steps
        rings.extend(_polar(x,y,z,r,t) for x,r in
                     ((x0,r0),(x1,r1),(x1,r1-depth),(x0,r0-depth)))
        if i:
            k = (i-1)*4
            for j in range(4):
                u,v = k+j,k+(j+1)%4
                faces.append((u,u+4,v+4,v))
    if b-a < 359.99:
        faces.extend(((0,1,2,3),(steps*4+3,steps*4+2,steps*4+1,steps*4)))
    s.prism("Ark", m, [_p(*p) for p in rings], faces)


def _deck(s):
    # The ramp is one planar surface: 8.53 degrees, 120 cm rise in 800 cm.
    _skin(s,"tread",[(3300,-480,0),(2500,-480,120),(2500,480,120),(3300,480,0)],
          [(3300,-480,-28),(2500,-480,92),(2500,480,92),(3300,480,-28)])
    _box(s,"steel",(445,0,50),(4110,1350,140))
    for side in (-1,1):
        y = side*424
        _strut(s,"eclipse",(3295,y,-3),(2500,y,116),85,38)
        _strut(s,"rust",(3295,y+39*side,5),(2500,y+39*side,124),13,26)
        for i in range(4):
            x = 2550+193*i
            z = (3300-x)*.15
            _strut(s,"ceramic",(x,y,z+17),(x+158,y,z-6.7),52,7)
            _strut(s,"aether",(x+13,y,z+19.5),(x+71,y,z+10.8),12,5)
        for x in (2550,2840,3130):
            _box(s,"dark",(x,y,(3300-x)*.075-7),(62,99,(3300-x)*.15+5))
        for x in range(-1320,2390,268):
            _box(s,"ink",(x,side*337,122),(265,130,4))
            for k in range(7):
                _box(s,"zinc",(x-110+k*36,side*337,126),(13,110,5))
            _box(s,"steel",(x,side*473,121),(265,135,4))
            _box(s,"brass",(x,side*254,122),(242,13,4))
            _box(s,"aether" if side>0 else "amber_arc",(x+93,side*254,125),(35,8,2))
        for k in range(4):
            for i in range(3):
                _box(s,"old_paint",(2260-k*903-28*i,side*184,121),(15,68,1.5),
                     rot=(0,0,side*25))
    # Shallow longitudinal expansion joints stop at the ramp hinge.
    for k in range(16):
        x = 2460-k*255
        _box(s,"dark",(x,0,120.5),(3,497,1))
    for side in (-1,1):
        _tube(s,"zinc",(2438,side*456,123),(2438,side*533,123),19,12)
        _box(s,"oxblood",(2315,side*573,179),(248,103,127),6)
        _box(s,"steel",(2315,side*573,247),(241,89,12))


def _nozzle(s, side):
    # A crushed engine is partly buried. Its opposite still has two live ion bands.
    live = side > 0
    y,z = 1150*side, (505 if live else 300)
    x = 2130 if live else 1850
    def tube(mat, a, b, r):
        _tube(s,mat,(x+a,y,z),(x+b,y,z),r,24)
    def band(mat, a, b, r, end, d, lo=0, hi=360, n=24):
        _band(s,mat,y,z,x+a,x+b,r,end,d,lo,hi,n)
    tube("steel",-2300,-228,352)
    tube("eclipse",-248,-178,398)
    tube("dark",-180,-130,324)
    for offset in (-1990,-1490,-990,-490):
        tube("rust",offset-23,offset+23,398)
        tube("steel",offset-12,offset+12,411)
    for i in range(12):
        a = 30*i
        if not live and 1 < i < 5:
            continue
        band("ceramic" if i%3 else "painted",-1940,-298,393,442,36,a+1,a+29,3)
        band("oxblood",-752,-618,417,433,19,a+1,a+29,3)
        band("dark",-256,273,420,495,113,a,a+30,3)
        band("steel",-211,254,313,393,27,a+1,a+27,3)
        band("ceramic" if i%4 else "rust",-195,291,445,516,38,a+3,a+27,2)
        band("eclipse",231,301,501,513,120,a+1,a+29,3)
        band("zinc",296,310,510,512,30,a+3,a+27,2)
        if live or i%4==0:
            band("aether" if live else "amber_arc",303,314,435,435,13,a+3,a+24,3)
        _strut(s,"steel",_polar(x-483,y,z,437,a),_polar(x+212,y,z,497,a),24)
    for r in (271,151):
        band("aether" if live else "rust",-127,-99,r,r,18)
    for i in range(16):
        _strut(s,"zinc",_polar(x-89,y,z,74,i*22.5),
               _polar(x-111,y,z,252,i*22.5+13),24,19)
    tube("steel",-130,-49,110)
    tube("ink",-50,-37,78)
    tube("aether" if live else "eclipse",-40,-26,54)
    for i in range(4):
        x0 = x - 1560 + 400*i
        _box(s,"dark",(x0,y,85),(154,403,218))
        _strut(s,"steel",(x0,side*620,354),(x0,side*899,z+96),91,128)
        _strut(s,"rust",(x0,side*654,123),(x0,side*889,z-81),55,97)
    if not live:
        for i in range(4):
            _wiring(s,"brass" if i==1 else "rubber",
                    (x-1980,y-163+18*i,z+346),(x+180,y+89+23*i,z+422),
                    158+i*41,10+i)


def _keel(s):
    # The forward hull ploughed into the flat. Increasing sweep and roll make the
    # upper bridge read as a broken nose rather than a rectangular tail wall.
    def profile(x,w,h,shift):
        return [(x,shift+w*v,-80+h*z) for v,z in
                ((-.69,0),(-1,.34),(-.86,.72),(-.47,1),(.49,1),(.91,.7),(1,.26),(.74,0))]
    frames = [(-3480,365,232,-280),(-2900,723,762,-185),
              (-2210,1028,1378,-81),(-1450,886,1274,0)]
    for left,right in zip(frames,frames[1:]):
        _skin(s,"painted" if left[0] == -2900 else "eclipse",profile(*left),profile(*right))
    for side in (-1,1):
        for j in range(4):
            x = -2310+j*296
            y = (896-24*j)*side-65
            _box(s,"ceramic" if j!=2 else "rust",(x,y,672),(275,174,547),
                 15,rot=(side*15,0,-side*6))
            _box(s,"dark",(x,y+106*side,682),(204,35,161),4,rot=(side*15,0,-side*6))
            for k in range(4):
                _box(s,"zinc",(x,y+side*(147-k*9),630+k*33),(180,41,10),
                     rot=(side*29,0,-side*6))
        _strut(s,"steel",(-3160,-258+side*312,262),(-2175,side*680,1143),69,104)
        _strut(s,"orange",(-3100,-251+side*342,256),(-2152,side*705,1131),27,119)
    # Asymmetric dorsal antenna: split into a pale main spar and a darker trailing vane.
    for offset,material,shape in (
        (0,"ceramic",[(-2720,788),(-1330,2730),(-752,2810),(-1515,1012)]),
        (43,"eclipse",[(-2330,1120),(-1400,2440),(-653,2520),(-1324,1198)]),
    ):
        def edge(dy):
            return [(x,offset+dy+.23*z,z) for x,z in shape]
        _skin(s,material,edge(-78),edge(78))
    for side in (-1,1):
        _strut(s,"rust",(-2405,side*99+301,1260),(-1413,side*99+617,2610),76,49)
        _strut(s,"oxblood",(-2072,side*128+401,1754),(-1010,side*128+506,1944),145,32)
    _strut(s,"dark",(-1330,628,2730),(-752,646,2810),173,48)
    _strut(s,"amber_arc",(-1132,651,2786),(-840,644,2824),124,12)
    # Optical array with a missing mast and frayed leads.
    _box(s,"dark",(-2000,-167,1300),(325,284,214),19)
    for k,h in enumerate((2110,1540,1870)):
        x = -2100+k*110
        _tube(s,"steel",(x,-181,1368),(x,-181,h),21-k*4)
        _tube(s,"zinc",(x,-181,h-73),(x,-181,h+113),10)
        _box(s,"amber_arc",(x,-181,h+117),(22,22,16))
    _wiring(s,"ink",(-2100,-181,2078),(-1880,-181,1760),210,5)


def _wings(s):
    # Foils share a tapered root. On the port side only the inboard stubs remain.
    for side,tip,high in ((1,3150,147),(-1,1840,361)):
        def surface(t):
            return (side*(726+(tip-726)*t),763+(high-763)*t)
        def wing(t,cut):
            y,z = surface(t)
            x = -1610+2230*t
            half = 763-605*t
            return [(x-half,y,z+cut),(x+half,y,z+cut),(x+half-15,y,z+114+cut),
                    (x-half+30,y,z+114+cut)]
        _skin(s,"dark",wing(0,0),wing(1,0))
        for lo,hi,m in ((0,.21,"rust"),(.22,.57,"ceramic"),(.58,.69,"orange"),(.7,1,"painted")):
            _skin(s,m,wing(lo,29),wing(hi,29))
        for k in range(4):
            t = .28+k*.18
            a,b = wing(t,41),wing(t+.13,41)
            _strut(s,"steel",a[2],a[3],27)
            _strut(s,"eclipse",a[3],b[2],24)
        _strut(s,"steel",(-1680,side*901,670),(560,side*tip,high-62),94,132)
        _strut(s,"rust",(400,side*tip,-22),(624,side*tip,high+23),114,91)
        _box(s,"eclipse",(400,side*tip,10),(366,168,89),9)
    # A foreshortened canard torn off at the root. It leans in the debris field.
    for i in range(3):
        y = -2250-129*i
        _strut(s,("eclipse","ceramic","rust")[i],
               (-1140+i*93,y,650-98*i),(407,y+447,-62),105,118)
    _strut(s,"rust",(-1070,-2460,492),(-900,-2181,574),96)
    _wiring(s,"rubber",(-876,-2236,580),(-1198,-1632,745),261,15)


def _hold(s):
    # Six broken frames on the spine. At the split the upper skin is completely
    # missing, leaving a transverse sightline through the cargo bay.
    for side in (-1,1):
        for i in range(6):
            x = -1380+i*612
            tall = side==1 or i not in (1,2,4)
            roof = 907 if tall else 384
            y = 647*side
            _box(s,"eclipse",(x,y,roof*.5),(87,110,roof),9)
            _box(s,"rust",(x,y-58*side,299),(91,26,148),3)
            _box(s,"orange",(x,y-76*side,305),(90,14,42))
            if tall:
                a = (x,y,872)
                b = (x,side*(236 if i%2==0 else 374),1145 if i%2==0 else 1049)
                _strut(s,"steel",a,b,107,109)
                _strut(s,"ceramic",(x,y+side*40,900),(x,b[1],b[2]+68),95,73)
                _strut(s,"brass",(x,y-side*31,750),(x,b[1],b[2]-49),32)
                _box(s,"dark",(x,b[1],b[2]),(139,72,126),5)
                _box(s,"amber_arc" if i%3==0 else "aether",(x+71,b[1],b[2]),(10,42,57))
            if i==5:
                continue
            _box(s,"rust",(x+306,side*665,106),(557,92,312))
            if not tall:
                _strut(s,"painted",(x+25,y,341),(x+596,y,221),55,75)
                continue
            _box(s,"painted",(x+305,y,500),(542,61,608))
            _box(s,"steel",(x+305,y-side*40,714),(531,32,178),3)
            for j in range(3):
                _box(s,"ink",(x+131+174*j,y-side*57,718),(156,8,123))
                for k in range(5):
                    _box(s,"zinc",(x+131+174*j,y-side*65,673+k*21),
                         (148,12,7),rot=(side*29,0,0))
            for z,mat in ((237,"steel"),(284,"brass"),(561,"oxblood")):
                _tube(s,mat,(x+32,y-side*50,z),(x+581,y-side*50,z),15)
            _wiring(s,"rubber",(x,y-side*57,830),(x+576,y-side*52,768),93+14*i,9)
            if side==1 or i in (0,3):
                _box(s,"ceramic" if i%3 else "rust",(x+306,side*735,469),(541,80,615),17)
                _box(s,"orange",(x+306,side*782,500),(513,23,91))
        _box(s,"dark",(2070,y,454),(642,138,844),17)
        _box(s,"ceramic",(2393,y,543),(83,141,665),9)
        _box(s,"eclipse",(2437,y,524),(24,108,477),3)
        for k in range(6):
            _box(s,"aether" if side>0 or k<3 else "steel",(2452,y,342+71*k),(13,32,56))
        _strut(s,"eclipse",(2197,y,804),(2197,side*306,1099),224,118)
        _strut(s,"ceramic",(2325,y,823),(2325,side*306,1118),97,128)
        _strut(s,"amber_arc",(2377,y,826),(2377,side*306,1121),13,18)
    _box(s,"steel",(2197,0,1102),(216,688,128),13)
    _box(s,"eclipse",(2321,0,1101),(47,642,112),6)
    _box(s,"orange",(2348,-239,1101),(13,118,107))
    s.text("Ark","ink","17",_p(2357,-239,1101),72,"right")
    s.text("Ark","ceramic","ARK   /   VAULT",_p(2347,62,1101),53,"right")
    _box(s,"aether",(2204,0,1033),(129,501,16))
    # Service lighting along the ribs and a bent conduit attached at both ends.
    for x,side,z,m in ((1100,-1,423,"amber_arc"),(230,1,431,"aether")):
        _box(s,"steel",(x,side*590,z),(265,65,32),4)
        _box(s,m,(x,side*556,z-6),(240,13,16))
    _wiring(s,"brass",(1700,585,792),(464,582,783),182,8)
    _wiring(s,"rubber",(2292,311,1101),(738,598,886),214,11)
    _wiring(s,"ink",(-1380,-602,725),(-774,-617,332),235,12)


def _cargo(s):
    # Sealed core specimens. The player can walk along the centre to the core.
    for j,x in enumerate((-1050,-615,-175,277,735)):
        y = 490
        _box(s,"steel",(x,y,151),(314,218,62),9)
        _box(s,"dark",(x,y,192),(293,216,22))
        _tube(s,"patina" if j in (0,3) else "painted",(x,y,201),(x,y,437),103,12)
        for z in (206,318,413):
            _tube(s,"zinc",(x,y,z),(x,y,z+22),115,12)
        for dy in (-1,1):
            for dx in (-1,1):
                _tube(s,"dark",(x+82*dx,y+82*dy,168),(x+82*dx,y+82*dy,463),10)
        _tube(s,"eclipse",(x,y,435),(x,y,470),133,12)
        _tube(s,"brass",(x,y,470),(x,y,485),64,10)
        _box(s,"ceramic",(x,y-106,264),(132,16,72),3)
        _box(s,"aether" if j in (1,4) else "amber_arc",(x,y-116,292),(107,7,7))
        s.text("Ark","ink","V / %02d"%(31+j),_p(x,y-116,259),25)
        for k in range(3):
            _box(s,"ink",(x+36*k-36,y-114,241),(25,5,4))
    for i,(x,y) in enumerate(((-840,-452),(-460,-461),(381,-468),(817,-466),(1530,-436))):
        _box(s,"dark",(x,y,143),(342,215,46),6)
        _box(s,"rust" if i==3 else "painted",(x,y,216),(320,213,124),9)
        _box(s,"ceramic",(x,y,284),(331,217,25),5)
        for side in (-1,1):
            _box(s,"steel",(x+side*112,y,224),(24,223,151),5)
        _box(s,"ink",(x,y+109,229),(169,12,62))
        _box(s,"amber_arc" if i<2 else "old_paint",(x-54,y+117,229),(29,7,46))
        for k in range(4):
            _box(s,"zinc",(x+18,y+116,213+k*11),(90,6,5))
        if i in (0,4):
            _box(s,"oxblood",(x+33,y,327),(103,66,59),5)
            _box(s,"steel",(x+33,y,358),(109,71,9))
            _strut(s,"rubber",(x+11,y,363),(x+56,y,363),9)


def _collector(s):
    # A deeply recessed superconducting collector occupies the end bulkhead.
    cx,cz = -1450,585
    _box(s,"dark",(cx-12,0,569),(80,1540,1174),12)
    _tube(s,"eclipse",(cx,0,cz),(cx+73,0,cz),477,28)
    for i in range(14):
        a = 360*i/14
        _band(s,"ceramic" if i%4 else "rust",0,cz,cx+48,cx+126,453,484,77,
              a+1,a+24,3)
        _band(s,"aether" if i not in (3,8,12) else "steel",0,cz,
              cx+128,cx+135,450,450,11,a+3,a+20,3)
        _band(s,"zinc",0,cz,cx+61,cx+99,322,397,45,a+1,a+23,3)
        _strut(s,"ceramic",_polar(cx+116,0,cz,173,a+10),
               _polar(cx+95,0,cz,303,a+26),27)
        _strut(s,"lilac",_polar(cx+134,0,cz,184,a+10),
               _polar(cx+112,0,cz,287,a+24),10)
    for r,d,m in ((310,17,"brass"),(288,7,"lilac"),(195,19,"eclipse"),(168,13,"aether")):
        _band(s,m,0,cz,cx+71,cx+148,r,r,d,steps=28)
    _tube(s,"ink",(cx+66,0,cz),(cx+133,0,cz),149,20)
    for r,dx,m in ((133,154,"steel"),(112,183,"eclipse"),(89,209,"lilac"),(46,223,"aether")):
        _tube(s,m,(cx+130,0,cz),(cx+dx,0,cz),r,12)
    for side in (-1,1):
        _box(s,"rust",(cx+87,side*568,567),(114,110,906),8)
        for k in range(6):
            _box(s,"zinc",(cx+146,side*568,312+k*81),(27,92,56))
            _box(s,"ink",(cx+162,side*568,312+k*81),(12,61,34))
        for k in range(3):
            _wiring(s,"rubber" if k%2 else "brass",(cx+100,side*565,286+47*k),
                    (cx+151,side*(157+20*k),cz-367),93-13*k,9)


def _scatter(s, ground):
    rng = Random(370)
    for _ in range(103):
        x = rng.uniform(-2970,3280)
        y = rng.choice((-1,1))*rng.uniform(1680,2490)
        if x*x+y*y > 4050*4050:
            continue
        z = ground(-15000+x,-5000+y)-95
        length = rng.uniform(30,274)
        _box(s,rng.choice(("rust","painted","shale","ceramic","steel","basalt")),
             (x,y,z),(length,rng.uniform(17,102),rng.uniform(18,62)),rot=(
                 rng.uniform(-23,21),rng.uniform(-34,26),rng.uniform(-23,17)))
    for side in (-1,1):
        for i in range(7):
            x = 2740+i*196
            y = side*(1160+rng.uniform(-120,120))
            _box(s,"shale",(x,y,-4),(rng.uniform(128,266),85,rng.uniform(28,88)),
                 rot=(13,-5,rng.uniform(-13,13)))
        _strut(s,"steel",(2470,side*1330,130),(3060,side*1611,-15),48,78)
        _strut(s,"rust",(2250,side*1184,-67),(2496,side*1330,137),57,100)


def build(s, ground):
    _deck(s)
    _keel(s)
    _wings(s)
    _hold(s)
    _cargo(s)
    _collector(s)
    for side in (-1,1):
        _nozzle(s,side)
    _scatter(s,ground)
