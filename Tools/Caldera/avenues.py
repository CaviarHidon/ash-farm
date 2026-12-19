"""Caldera processional routes. Basin-local east/north cm, draped over terrain.
The atlas reads the same literal centrelines as the mesh builder. District 3
denotes the public orbit. The axial branches use the three gate colours.
"""
from functools import lru_cache
from math import ceil, cos, dist, hypot, sin, tau

GROUP = "TerritoryTrails"
CENTER = (329,291)
RADIUS = 7620

# Keep these tables literal for the atlas. Four gaps at bearings 64, 132, 224
# and 320 degrees are occupied by the paved survey roses. Break the orbit on
# both sides of the highway, the fallen viaduct and the granary foundations.
ROUTES = (
    # Courtyard entrances. Preserve the existing highway between its shoulders.
    (0, ((-1871,291),(-2570,291),(-3430,291))),
    (0, ((329,2491),(329,3020),(47,3420),(-1470,4310),(-2490,4670),(-3540,5320))),
    (1, ((570,3062),(464,3770),(115,4490),(-225,5230),(-245,5600),(62,5860),(674,5980),(1760,6190),
         (2630,6620),(3443,7027))),
    (2, ((329,-1909),(329,-3240),(-75,-3750),(-1680,-4260),(-2920,-4920),(-3600,-5000))),
    (2, ((-4525,-5000),(-4902,-5002))),
    # Southeast gate turns below the old windbreak to reach the crystal pit.
    (3, ((2380,-566),(2540,-982),(3020,-1310),(3920,-1430),(4510,-1980),
         (4710,-2900),(5050,-3870),(5190,-4440),(5560,-4520),(5918,-4570))),
    (3, ((6355,-4775),(6900,-5250),(7540,-5790),(8200,-6120),(8680,-7130),
         (9230,-8160),(10250,-8770))),
    # North-west grand entrance. End at the original mosaic and pick up again
    # beyond the nave. The gate controls remain clear ahead of the workshops.
    (0, ((-4939,6138),(-5560,7190),(-7310,8660),(-8910,10460),(-10790,11940),
         (-11950,12830),(-12454,13340),(-12600,13850))),
    (0, ((-12600,16010),(-12600,17220))),
    (0, ((-12724,16226),(-13410,16226),(-13750,16331),(-13880,16504))),
    (0, ((-12476,16226),(-11790,16226),(-11450,16331),(-11320,16504))),
    (0, ((-12850,17470),(-13730,17470),(-14194,17592),(-14400,17826),(-14400,18000))),
    (0, ((-12350,17470),(-11270,17470),(-10806,17592),(-10600,17826),(-10600,18000))),
    # North-east. Bend around the east spore colony and beneath the viaduct.
    (1, ((3847,7316),(4460,7850),(6040,8120),(6640,8300),(7060,8660),
         (7860,9490),(8950,10800),(9100,11320),(9100,13450))),
    (1, ((9100,13950),(9100,14550))),
    (1, ((8850,13700),(6490,13700),(5940,13930),(5700,14520),(5700,17100))),
    (1, ((9350,13700),(11710,13700),(12260,13930),(12500,14520),(12500,17100))),
    # South-west. Leave the Ark route before the wreck's service ramp.
    (2, ((-5402,-5002),(-9990,-5000),(-10630,-5250),(-11170,-5890),
         (-11590,-6800),(-12210,-7510),(-12940,-7900),(-14250,-7900))),
    (2, ((-14500,-8150),(-14500,-8480))),
    (2, ((-14750,-7900),(-16500,-7900),(-17370,-8070),(-17970,-8530),
         (-18350,-9810),(-18350,-13300),(-18110,-13970),(-17700,-14470),(-17700,-14800))),
    (2, ((-11260,-6420),(-10980,-7210),(-10980,-9930),(-11300,-11180),(-11300,-11800))),
    # Public orbit. Short chords keep the curve within 2.7 cm of the circle.
    (3, ((6334,-4400),(6566,-4086),(6783,-3760),(6982,-3424),(7164,-3077),
         (7328,-2722),(7473,-2359),(7600,-1989),(7707,-1613),(7795,-1232),
         (7864,-847),(7912,-459),(7941,-69),(7949,322),(7937,713),
         (7906,1103),(7854,1491),(7782,1875),(7691,2256),(7581,2631),
         (7451,3000),(7303,3362),(7136,3716),(6951,4060),(6749,4395),
         (6530,4719),(6295,5031),(6044,5331),(5778,5618),(5497,5891),
         (5203,6148),(4896,6391),(4577,6617),(4247,6827),(3906,7019))),
    (3, ((3428,7252),(3060,7405),(2684,7538),(2301,7651),(1913,7744),
         (1521,7817),(1126,7869),(728,7901),(329,7911),(-70,7901),
         (-468,7869))),
    (3, ((-1255,7744),(-1621,7657),(-1982,7552),(-2338,7429),(-2687,7289),
         (-3028,7131),(-3362,6957),(-3686,6767))),
    (3, ((-4964,5772),(-5233,5500),(-5487,5214),(-5726,4917),(-5951,4607))),
    (3, ((-6399,3868),(-6572,3521),(-6728,3166),(-6865,2803),(-6983,2434),
         (-7083,2059),(-7163,1680),(-7224,1297),(-7266,911),(-7287,524),
         (-7289,136),(-7272,-252),(-7234,-638),(-7177,-1021),(-7101,-1402),
         (-7005,-1777),(-6890,-2148),(-6757,-2512),(-6605,-2869),(-6435,-3218),
         (-6248,-3557),(-6044,-3887),(-5823,-4206),(-5586,-4513),(-5334,-4808))),
    (3, ((-4964,-5190),(-4695,-5438),(-4415,-5672))),
    (3, ((-3365,-6374),(-3016,-6556),(-2658,-6719),(-2292,-6864),(-1918,-6990),
         (-1539,-7096),(-1155,-7183),(-767,-7250),(-376,-7296),(17,-7323),
         (411,-7329),(804,-7314),(1197,-7279),(1587,-7224),(1973,-7149),
         (2355,-7055),(2732,-6940),(3103,-6806),(3466,-6653),(3820,-6482),
         (4166,-6293),(4501,-6086),(4824,-5862),(5136,-5621),(5435,-5365),
         (5721,-5094),(5992,-4808))),
)

HUBS = ((0,-4770,5954),(1,3669,7140),(2,-5152,-5002),(3,6166,-4607),
        (0,-12600,17470),(1,9100,13700),(2,-14500,-7900))
METAL = ("patina","painted","rust","brass")
LAMP = ("fault_cyan","lilac","fault_amber","fault_cyan")


def mix(a,b,t):
    return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t


def section(a,b):
    x,y = b[0]-a[0], b[1]-a[1]
    length = hypot(x,y)
    return -y/length,x/length


def joints(points):
    """Mitered section vectors. Turn stations are shared by both adjoining rows."""
    normals = [section(a,b) for a,b in zip(points,points[1:])]
    yield normals[0]
    for (x,y),(u,v) in zip(normals,normals[1:]):
        k = 1/(1+x*u+y*v)
        yield ((x+u)*k,(y+v)*k)
    yield normals[-1]


def build(s,ground):
    # Every corner samples the very same terrain triangles used by the game.
    # Split the worst edge where a tile straddles a break in grade. This saves
    # most triangles on the long flat Ark and sanctum approaches.
    height = lru_cache(maxsize=90000)(ground)
    emitted = 0

    def triangle(mat,a,b,c,lift,depth=0):
        nonlocal emitted
        if depth<7:
            worst = 1.12
            edge = None
            for p,q,r in ((a,b,c),(b,c,a),(c,a,b)):
                m = mix(p,q,.5)
                error = abs(height(*m)-(height(*p)+height(*q))*.5)
                if error>worst:
                    worst,edge = error,(p,m,q,r)
            if edge:
                p,m,q,r = edge
                triangle(mat,p,m,r,lift,depth+1)
                triangle(mat,m,q,r,lift,depth+1)
                return
            # A ridge may enter and leave through the same half-edge. Test
            # the interior too, especially on the steep western ascent.
            m = ((a[0]+b[0]+c[0])/3,(a[1]+b[1]+c[1])/3)
            if abs(height(*m)-(height(*a)+height(*b)+height(*c))/3)>1.21:
                for p,q in ((a,b),(b,c),(c,a)):
                    triangle(mat,p,q,m,lift,depth+1)
                return
        s.prism(GROUP,mat,[(x,y,height(x,y)+lift) for x,y in (a,b,c)],[(0,1,2)])
        emitted += 1

    def tile(mat,a,b,c,d,z):
        triangle(mat,a,b,c,z)
        triangle(mat,a,c,d,z)

    def apron(p,q):
        # A thin dark vertical edge closes the paving on the downhill side.
        s.prism(GROUP,"basalt",[(x,y,height(x,y)+h)
                for h in (2.65,-4) for x,y in (p,q)],[(0,2,3,1)])

    for k,points in ROUTES:
        normals = list(joints(points))
        rows = 0
        for j,(a,b) in enumerate(zip(points,points[1:])):
            orbit = k==3 and all(abs(hypot(p[0]-CENTER[0],p[1]-CENTER[1])-RADIUS)<4 for p in (a,b))
            n = max(1,ceil(dist(a,b)/(123 if orbit else 106)))
            for i in range(n):
                def pt(t,w):
                    u = (i+t)/n
                    x,y = mix(a,b,u)
                    dx,dy = mix(normals[j],normals[j+1],u)
                    return x+dx*w,y+dy*w

                if orbit:
                    # Pale, paired kerbs enclose a continuous dark ribbon. The
                    # inset broken line is readable even when the sand is lit.
                    for side in (-1,1):
                        for u,v,mat in ((1,95,"eclipse"),(95,109,"brass" if rows%4==0 else "fault_cyan"),
                                        (109,144,"ceramic" if rows%12 else "brass")):
                            lo,hi = sorted((side*u,side*v))
                            tile(mat,pt(.01,lo),pt(.99,lo),pt(.99,hi),pt(.01,hi),2.75)
                        p,q = pt(.01,144*side),pt(.99,144*side)
                        if side<0:
                            apron(p,q)
                        else:
                            apron(q,p)
                    if rows%4==0:
                        w = 76 if rows%12==0 else 33
                        tile("brass",pt(.45,-w),pt(.55,-w),pt(.55,w),pt(.45,w),4.61)
                    rows += 1
                    continue
                # Paired slate runs, a narrow exposed joint and segmented kerbs.
                # Positive winding faces up. No bottom faces or collision geometry.
                for side in (-1,1):
                    for left,right,mat,h in ((1.6,98,"basalt",2.5),
                            (98,105,METAL[k] if rows%4 else "brass",2.9),
                            (105,132,"ceramic" if rows%6 in (0,1) else "basalt",2.65)):
                        lo,hi = sorted((side*left,side*right))
                        tile(mat,pt(.014,lo),pt(.986,lo),pt(.986,hi),pt(.014,hi),h)
                    p,q = pt(.014,132*side),pt(.986,132*side)
                    if side<0:
                        apron(p,q)
                    else:
                        apron(q,p)
                # Repeated brass pointers towards the next landmark. The small
                # lamp at each heel shares its colour with the patrol standard.
                if rows%9==2:
                    for side in (-1,1):
                        lo,hi = sorted((side*2,side*54))
                        def mark(w,t):
                            return pt(t-.45*abs(w)/54,w)
                        tile("brass",mark(lo,.68),mark(lo,.81),
                             mark(hi,.81),mark(hi,.68),4.8)
                        lo,hi = sorted((side*112,side*125))
                        tile(LAMP[k],pt(.39,lo),pt(.61,lo),pt(.61,hi),pt(.39,hi),4.66)
                rows += 1

    # Eight-point survey roses mark the three route choices. The long rays match
    # the cardinal axes and line up with the workshop ramp centre lines.
    for k,e,n in HUBS:
        def radial(i,r):
            angle = tau*i/32
            return e+r*cos(angle),n+r*sin(angle)
        for i in range(32):
            triangle("basalt",(e,n),radial(i,93),radial(i+1,93),2.56)
            for r,R,mat in ((93,108,"brass"),(108,192,"basalt"),
                            (192,211,METAL[k]),(211,249,"ceramic")):
                tile(mat,radial(i,r),radial(i,R),radial(i+1,R),radial(i+1,r),2.56)
            if i%4==0:
                triangle("brass",radial(i-1,45),radial(i,173 if i%8==0 else 116),
                         radial(i+1,45),5.31)
                triangle(LAMP[k],radial(i-1,25),radial(i,55),radial(i+1,25),5.85)
    if emitted>70000:
        raise ValueError(f"Avenue triangle budget exceeded: {emitted}")
