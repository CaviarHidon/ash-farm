"""A small October garden. Metres, with the front door facing -Y."""
from math import sin, cos, pi, sqrt, tau, exp
from random import Random


# A two-sided material keeps thin leaves and the scalloped canvas canopy
# readable from the ground. The lower twigs have a duller colour than the tips.
BARK = "wood#63452e"
BROWN = "wood#483428"
MOSS = "leaf#464e25"
GREEN = (MOSS, "leaf#6e7845", "leaf#96974d")
AUTUMN = (GREEN[1], "leaf#b79935", "leaf#d68a30", "leaf#934721", "leaf#efbd50")
POST = "#264033"
CLAY = "rust"
GOLD = "#d8932e"


def _offset(p, a, radius, dz):
    return p[0] + cos(a)*radius, p[1] + sin(a)*radius, p[2] + dz


def _tube(g, mat, points, radii, n):
    """Open-ended, tapered limbs. All rings in a limb share the same seam."""
    verts, faces = [], []
    for i, ((x, y, z), r) in enumerate(zip(points, radii)):
        for j in range(n):
            a = tau*j/n
            verts.append((x+r*cos(a), y+r*sin(a), z))
            if i:
                p, q = i*n+j, i*n+(j+1)%n
                faces.append((p-n, q-n, q, p))
    g.mesh(mat, verts, faces)


def _leaf(g, mat, origin, a, length, rise, maple=True):
    """Fold the palmate outline around the central vein."""
    x, y, z = origin
    c, s = cos(a)*length, sin(a)*length
    def p(u, v, fold):
        return (x+c*u-s*v, y+s*u+c*v, z+rise*u+fold*length)
    if maple:
        g.mesh(mat, [origin, p(.16,-.31,.07), p(.34,-.25,.03),
                     p(.62,-.46,.14), p(.56,-.14,.06), p(1,0,-.1),
                     p(.56,.14,.03), p(.62,.46,.18), p(.28,.27,.09)],
               [(0,1,2), (2,3,4), (0,2,4), (0,4,5), (0,5,6), (0,6,8), (6,7,8)])
    else:
        g.mesh(mat, [origin, p(.44,-.27,.13), p(1,0,-.13), p(.44,.27,.08)],
               [(0,1,2), (0,2,3)])


def _tree(g, rng, x, y, scale, limbs):
    u = rng.uniform
    root = (x,y,-.045)
    crotch = (x+.085*scale, y-.12*scale, 2.38*scale)
    _tube(g, BARK, [root,(x,y,.31*scale),(x-.05*scale,y+.03,1.12*scale),crotch],
          [r*scale for r in (.38,.25,.19,.18)], 12)
    for j in range(8):
        a = tau*j/8
        g.rod(BARK, _offset(root,a,.08*scale,.33*scale),
              _offset(root,a,u(.46,.85)*scale,.02), .145*scale,.043*scale,n=6)
    g.solid((x,y,1.1*scale),(.36*scale,.36*scale,2.2*scale))

    def fork(p, angle, run, rise, radius, level, hue):
        # Repeated forks and small lateral kinks prevent a radial silhouette.
        elbow = _offset(p, angle+u(-.49,.49), run*.56, rise*.44)
        tip = _offset(p, angle, run, rise)
        if level:
            _tube(g,BARK if level>1 else BROWN,[p,elbow,tip],
                  [radius,radius*.77,radius*.51], (0,4,6,9)[level])
            for j in (range(-2,3) if level < 3 else (-1,0,1)):
                a = angle+j*u(.58,.97) + u(-.32,.32)
                reach = scale*(.42+.145*level)*u(.63,1.39)
                fork(elbow if j in (-2, -1) else tip, a, reach,
                     scale*(.14+.22*level)*u(.45,1.66),
                     radius*.47, level-1, rng.choice((hue,hue,1,2,4)))
        else:
            _tube(g, BROWN, [p,tip], [.01*scale,.004*scale], 3)
            for i in range(9):
                t = (i+1)/9
                pos = _offset(p,angle,run*t,rise*t)
                a = angle + (-1)**i*u(.4,2.32)
                length = u(.16,.29)*sqrt(scale)
                colour = rng.choice((hue,hue,hue,1,2,4)) if i>2 else rng.choice((0,1,hue,3))
                _leaf(g,AUTUMN[colour],pos,a,length,length*u(-.84,.67))

    for i in range(limbs):
        a = i*2.39996 + .51
        base = crotch if i!=1 else (x-.05*scale,y+.03,1.12*scale)
        fork(base, a, scale*u(.55,1.8), scale*u(1.14,2.76), .116*scale, 3,
             rng.choice((0,1,1,2,3,4)))


def _brush(g, rng, x, y, z, size, flower=False):
    u = rng.uniform
    # Shaded core under layered, overlapping leaf whorls.
    g.ell(MOSS, (x,y,z+.52*size), (.77*size,.76*size,.66*size), n=9, rings=5)
    for j in range(105):
        a = j*2.39996
        h = u(-.53,1)
        r = sqrt(1-h*h)*size
        p = _offset((x,y,z), a, r*.67, (h*.57+.52)*size)
        _leaf(g,rng.choice(GREEN if h>.15 else GREEN[:2]), p, a+u(-.66,.66),
              u(.36,.63)*size,(.08+h*.4)*size,False)
    if flower:
        for j in range(7):
            a = j*2.39996
            c = _offset((x,y,z),a,u(.23,.88)*size,size*u(1.01,1.46))
            g.rod(MOSS,(x,y,z+.58*size),c,size*.018,n=4)
            colour = rng.choice(("leaf#e8b797","leaf#e8d39b"))
            g.ell(colour,c,(size*.18,)*3,n=6,rings=4)
            for i in range(12):
                p = _offset(c,i*2.4,size*u(.055,.16),size*u(0,.16))
                for k in range(3):
                    _leaf(g,rng.choice((colour,colour,"leaf#fbe4ba")),p,k*2.094,
                          size*.094,size*u(0,.071),False)


def _grasses(g, rng, x, y, size):
    for i in range(44):
        a = i*2.39996
        r, h = rng.uniform(.3,1.27)*size, rng.uniform(.68,1.53)*size
        p = (x,y,0)
        v = []
        for run,dz,width in ((.16,0,.042),(.34,.71,.036),(.68,.96,.028)):
            c = _offset(p,a,run*r,dz*h)
            for sign in (-1,1):
                v.append(_offset(c,a+pi/2,sign*width*size,0))
        v.append(_offset(p,a,r,h*.78))
        g.mesh(rng.choice((*GREEN,AUTUMN[1])),v,[(0,2,3,1),(2,4,5,3),(4,6,5)])


def _pot(g,rng,x,y,z,s):
    for r, r2, h, dh in ((.17,.25,0,.39),(.258,.258,.35,.055),(.16,.19,0,.05)):
        g.rod(CLAY,(x,y,z+s*h),(x,y,z+s*(h+dh)),s*r,s*r2,n=14)
    g.rod(BROWN,(x,y,z+s*.401),(x,y,z+s*.408),.228*s,n=14)
    _brush(g,rng,x,y,z+.41*s,.29*s,True)


def _mail(g,x,y):
    # Rolled steel mailbox with separate front lip, catch and a hinged flag.
    g.box(POST,(x,y,.53),(.10,.10,1.07),.006)
    g.box(POST,(x,y-.03,.97),(.13,.50,.085),.005)
    g.rod(POST,(x,y,.72),(x,y-.22,.97),.033,n=6)
    for d,r,depth,mat in ((-.03,.152,.52,POST),(-.298,.158,.018,"iron"),
                          (-.311,.145,.012,POST),(.22,.158,.021,"iron")):
        outline = [(x+r,1.02)]
        outline += [(x+r*cos(pi*i/12),1.19+r*sin(pi*i/12)) for i in range(13)]
        outline.append((x-r,1.02))
        m = len(outline)
        verts = [(u,y+d+v,h) for v in (-depth/2,depth/2) for u,h in outline]
        faces = [(j,m+j,m+(j+1)%m,(j+1)%m) for j in range(m)]
        faces.extend([tuple(range(m)),tuple(reversed(range(m,m*2)))])
        g.mesh(mat,verts,faces)
    g.box("brass",(x,y-.32,1.303),(.054,.03,.034),.005)
    g.box("rust",(x+.165,y-.03,1.174),(.018,.25,.026),.002)
    g.box("rust",(x+.165,y+.067,1.144),(.019,.071,.068),.002)
    g.rod("brass",(x+.148,y-.149,1.174),(x+.181,y-.149,1.174),.023)
    g.solid((x,y,.67),(.19,.30,1.34))


def _marker(g,x,y):
    for z,h,r,r2,mat in ((0,.05,.07,.06,"iron"),(.05,.25,.023,.023,"iron"),
                            (.30,.02,.062,.063,"brass"),(.32,.092,.048,.048,"glow"),
                            (.412,.03,.086,.045,"iron"),(.442,.01,.021,.021,"brass")):
        g.rod(mat,(x,y,z),(x,y,z+h),r,r2,n=8)
    for a in range(4):
        p = _offset((x,y,.32),a*pi/2,.05,0)
        g.rod("iron",p,(p[0],p[1],.412),.005,n=4)


def _hydrant(g,x,y):
    for h,h2,r,r2,mat in ((0,.075,.195,.195,"iron"),(.075,.625,.124,.124,GOLD),
                           (.62,.68,.177,.177,POST),(.68,.81,.152,.049,POST),
                           (.81,.856,.042,.042,"brass")):
        g.rod(mat,(x,y,h),(x,y,h2),r,r2,n=12)
    for a in (0,pi,-pi/2):
        def p(d):
            return _offset((x,y,.42),a,d,0)
        g.rod(GOLD,p(.08),p(.18),.088,n=12)
        g.rod("iron",p(.18),p(.19),.091,n=12)
        g.rod(GOLD,p(.19),p(.225),.098,.078,n=12)
        g.rod(GOLD,p(.225),p(.262),.039,n=6)
    for j in range(8):
        p = _offset((x,y,.074),j*pi/4,.159,0)
        g.rod("steel",p,(p[0],p[1],.103),.014,n=6)
    g.solid((x,y,.41),(.32,.32,.82))


def _parasol(g,x,y,z):
    panel = "leaf#f2dcb5"
    def axis(h):
        return x,y,z+h
    g.rod("iron",axis(0),axis(.086),.255,.22,n=16)
    g.rod("walnut",axis(.075),axis(2.645),.027,n=12)
    g.rod("brass",axis(1.53),axis(1.69),.052,n=12)
    # The panel hems dip between the eight ribs. A smaller raised second
    # canopy provides a vent and casts a fine shadow onto the main panels.
    for j in range(8):
        a = pi/8 + tau*j/8
        matte = panel if j%2 else "leaf#e9d1ad"
        for cap in (False,True):
            verts, faces = [], []
            for i in range(6):
                t = i/5
                u = (1-t)*cos(a) + t*cos(a+pi/4)
                v = (1-t)*sin(a) + t*sin(a+pi/4)
                r = .32 if cap else 1.56
                for k in range(5):
                    f = .03+.97*k/4
                    h = 2.64-.104*f if cap else 2.577-.523*f
                    h -= (.012 if cap else .052)*sin(pi*t)*f
                    verts.append((x+u*r*f,y+v*r*f,z+h))
                    if i and k:
                        m = len(verts)-1
                        faces.append((m-6,m-5,m,m-1))
            g.mesh(matte,verts,faces)
        end = _offset(axis(2.045),a,1.566,0)
        g.rod("walnut",axis(2.551),end,.014,.011,n=6)
        g.rod("walnut",axis(1.64),_offset(axis(2.367),a,.56,0),.009,n=6)
        g.rod("brass",end,_offset(end,a,.031,-.01),.014,n=8)
    g.ell("brass",axis(2.666),(.054,.054,.05),n=10,rings=5)


def _chair(g, x, y, z, degrees):
    a = degrees*pi/180
    def p(u,v,h):
        return x+u*cos(a)-v*sin(a), y+v*cos(a)+u*sin(a), z+h
    for i in (-1,1):
        for j in (-1,1):
            g.rod("walnut",p(i*.236,j*.227,.002),p(i*.19,j*.17,.423),
                  .016,.022,n=7)
        g.rod("oak",p(.195*i,.173,.423),p(.212*i,.293,.931),.022,n=7)
        g.rod("oak",p(.195*i,-.192,.421),p(.195*i,.192,.421),.026,n=7)
    g.box("oak",p(0,0,.424),(.422,.418,.043),.009,degrees)
    g.box("linen",p(0,-.01,.473),(.432,.412,.072),.033,degrees)
    for h,v in ((.59,.211),(.899,.286)):
        g.rod("oak",p(-.216,v,h),p(.216,v,h),.026,n=8)
    for i in range(-6,7):
        g.rod(BARK,p(i*.028,.211,.59),p(i*.029,.286,.898),.009,n=5)
    for i in range(9):
        g.rod("oak",p(-.195,.223+.007*i,.624+.03*i),
              p(.195,.223+.007*i,.624+.03*i),.006,n=5)
    g.solid(p(0,.014,.28),(.42,.40,.56))


def _patio(g,rng):
    z = .062
    for i in range(6):
        for j in range(9):
            g.box("stone",(-4.5+j*.8,12.31+i*.62,.021),(.791,.614,.082),.008)
    g.solid((-1.3,13.86,.01),(7.2,3.72,.102))
    x,y = -1.59,13.94
    for i in range(-3,4):
        g.box("wood" if i%2 else "oak",(x,y+.133*i,z+.767),(1.96,.127,.056),.008)
    for i in (-1,1):
        g.box("walnut",(x,y+.341*i,z+.682),(1.67,.065,.125),.003)
        g.box("walnut",(x+.799*i,y,z+.682),(.068,.73,.125),.003)
        for j in (-1,1):
            g.box("oak",(x+.791*i,y+.336*j,z+.37),(.094,.094,.74),.007)
    g.solid((x,y,z+.394),(1.955,.916,.788))
    _parasol(g,x,y,z)
    for dx,dy,angle in ((.39,.77,4),(-.39,.83,-8),(-.46,-.76,176),
                        (.39,-.81,183),(-1.223,.06,89),(1.256,-.08,-95)):
        _chair(g,x+dx,y+dy,z,angle)
    for sign in (-1,1):
        for dx in (.43,-.43):
            u,v = x+dx,y+.266*sign
            g.rod("ivory",(u,v,z+.794),(u,v,z+.81),.103,.126,n=14)
            g.rod("sage",(u+.191,v,z+.794),(u+.191,v,z+.914),.033,.04,n=10)
    _pot(g,rng,x-.265,y+.024,z+.795,.42)
    _pot(g,rng,.619,12.694,z,.91)
    _pot(g,rng,-4.47,15.32,z,.99)
    _pot(g,rng,-4.08,15.37,z,.72)
    _grill(g, -4.19, 13.47,z)


def _grill(g, x, y, z):
    # Enamel gas grill beside the table. Face the controls into the yard.
    def p(a,b,c):
        return x+a,y+b,z+c
    g.box("black",p(0,0,.518),(.557,.902,.697),.024)
    g.box("steel",p(0,0,.825),(.625,.962,.113),.014)
    g.box("iron",p(0,.03,.94),(.623,.826,.194),.061)
    g.box("iron",p(0,.03,1.06),(.579,.81,.245),.107)
    g.rod("steel",p(-.46,.409,.966),p(.46,.409,.966),.021,n=10)
    g.rod("steel",p(0,.292,1.101),p(0,.329,1.127),.058,n=14)
    for i in (-1,1):
        g.box("iron",p(i*.136,.449,.499),(.262,.034,.503),.008)
        g.box("steel",p(i*.057,.481,.613),(.016,.044,.193),.005)
        g.box("steel",p(i*.463,0,.828),(.311,.568,.052),.009)
        g.rod("steel",p(i*.273,.302,.964),p(i*.273,.411,.964),.021,n=8)
        for j in (-1,1):
            g.rod("black",p(i*.241,j*.366,.099),p(i*.297,j*.366,.099),.099,n=12)
            g.rod("steel",p(i*.239,j*.366,.099),p(i*.306,j*.366,.099),.043,n=10)
    for i in range(-2,3):
        g.rod("black",p(i*.113,.475,.819),p(i*.113,.526,.819),.041,n=8)
        g.rod("steel",p(i*.113,.526,.819),p(i*.113,.534,.819),.027,n=8)
    g.solid(p(0,0,.56),(.68,1.02,1.12))


def _litter(g, rng, x, y, w, d, count):
    """Concentrate leaves on turf. Keep the stone steps and walking strip clear."""
    for _ in range(count):
        u = rng.uniform(x,x+w)
        v = rng.uniform(y,y+d)
        length = rng.uniform(.055,.155)
        _leaf(g,rng.choice(AUTUMN),(u,v,.016),rng.random()*tau,length,
              rng.uniform(-.003,.018))


def garden(g):
    rng = Random(19447)
    _patio(g,rng)
    _mail(g,-2.26,-6.19)
    _hydrant(g,4.38,-6.31)
    for x in (.42,2.88):
        for y in (-3.6,-5.37):
            _marker(g,x,y)
    _tree(g,rng,-4.43,-4.19,1.03,6)
    # Prune the east-facing canopy to clear the bedroom wall and eaves.
    first=len(g.verts)
    _tree(g,Random(27),-7.24,3.17,1.31,5)
    for v in g.verts[first:]:
        if v.x>-6:
            v.x=-6+.68*(1-exp(-(v.x+6)/.68))
    _tree(g,Random(157),9.56,-1.78,1.25,5)
    meadow(g)
    _tree(g,rng,3.77,17.6,.82,4)

    # Taller plants anchor the corners. A low edge of flowering shrubs
    # follows the shallow arc under the living room windows.
    for x,y,s in ((-5.18,-.89,.69),(-4.28,-.87,.65),(-3.42,-.81,.48),
                  (-2.54,-.79,.49),(-1.77,-.74,.61),(-.83,-.91,.54),
                  (-.61,-1.56,.41),(.11,-2.57,.316),(3.21,-2.57,.32),
                  (3.99,-2.55,.42),(4.54,-2.23,.33),(4.53,-1.16,.36),
                  (-5.64,12.64,.76),(-5.73,13.88,.57),(-5.91,14.92,.69),
                  (-5.64,16.01,.57),(-6.11,16.88,.65),(3.2,12.79,.53),
                  (4.22,12.91,.64),(4.49,13.75,.454),(4.43,14.57,.44),
                  (4.42,15.31,.35),(4.26,16.09,.54),(4.24,16.86,.41)):
        _brush(g,rng,x,y,0,s)
    for x,y,s in ((-3.94,-1.67,.332),(-2.94,-1.52,.371),(-1.31,-1.77,.35),
                  (-.77,-2.13,.42),(3.71,-2.99,.31),(-4.93,-3.8,.27),
                  (-5.61,15.49,.39),(-5.18,16.25,.33),(3.65,13.46,.37),
                  (3.97,15.85,.32),(3.24,17.45,.34)):
        _brush(g,rng,x,y,0,s,True)
    for x,y,s in ((-5.55,-1.45,.55),(-4.69,-1.55,.34),(-2.24,-1.46,.41),
                  (-1.79,-1.69,.29),(-.19,-2.6,.33),(.16,-3.19,.24),
                  (3.16,-3.11,.25),(4.37,-2.83,.39),(4.65,-1.79,.34),
                  (-4.89,-4.41,.27),(-4.03,-4.03,.28),(-5.33,13.42,.35),
                  (-5.31,15.12,.26),(-4.67,16.02,.31),(2.9,13.27,.34),
                  (4.06,14.57,.32),(4.35,17.81,.32),(3.23,18.07,.24)):
        _grasses(g,rng,x,y,s)
    for side in (.21,3.11):
        for n in range(8):
            _brush(g,rng,side+rng.uniform(-.046,.046),-3.51-.372*n,0,rng.uniform(.163,.241))
    _litter(g,rng,-6.62,-6.52,6.46,4.65,232)
    _litter(g,rng,3.42,-6.56,1.34,3.3,43)
    _litter(g,rng,-5.9,15.87,10.56,3.69,103)
    _litter(g,rng,2.76,13.27,1.69,2.33,39)

def meadow(g):
    """Short bent blades thicken the grass along the lawn and patio edges."""
    rng=Random(1864)
    u=rng.uniform
    colors=("leaf#4a5529","leaf#686f36","leaf#86843c","leaf#9e9954")
    for i in range(6800):
        x,y=(u(-7.2,5.52),u(-5.67,-.2)) if i<4000 else (u(-7.2,5.52),u(12.2,20.04))
        if .536<x<2.798 and y<14 or (-4.92<x<2.315 and 12<y<15.78) or (0<x<4.13 and -2.12<y<0):
            continue
        a=u(0,tau)
        h=u(.035,.094)
        for j in range(3):
            a+=2.095
            tip=(x+h*cos(a)*.8,y+h*sin(a)*.8,u(.43,1.01)*h)
            g.mesh(rng.choice(colors),[(x-.011*sin(a),y+.011*cos(a),-.002),
                    (x+.011*sin(a),y-.011*cos(a),-.002),tip],[(0,1,2)])
