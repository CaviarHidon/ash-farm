"""Total losses on residential and office lots. Dimensions in metres, south at -Y."""
from math import cos, hypot, sin, tau
from random import Random

from ny_housing import farm_neighbourhood


def _extrude(d, mat, rim, delta):
    """Extrude a planar rim along its outward normal, including the broken edge."""
    n = len(rim)
    cap = [(x+delta[0], y+delta[1], z+delta[2]) for x,y,z in rim]
    faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    d.surface(mat, rim+cap, faces)


def _wall(d, r, mat, a, b, heights):
    # The masonry breaks along short mortar courses, then shears diagonally.
    dx,dy = b[0]-a[0],b[1]-a[1]
    k = .36/hypot(dx,dy)
    rim = [a,b]
    for i in reversed(range(len(heights))):
        t = i/(len(heights)-1)
        z = heights[i]*r.uniform(.91,1.07)
        rim.append((a[0]+t*dx,a[1]+t*dy,z))
        if i:
            t -= r.uniform(.27,.7)/(len(heights)-1)
            rim.append((a[0]+t*dx,a[1]+t*dy,z-r.uniform(.02,.12)))
    _extrude(d,mat,rim,(dy*k,-dx*k,0))
    if hasattr(d,"ruin_tile"):
        tile=d.ruin_tile(*a[:2])
        # Follow the *actual* jagged edge, including mirrored party walls.
        # Each surviving shelf holds part of a brick course with an exposed
        # bed joint. The separate RNG keeps the slab and rubble seeds intact.
        wear=Random(round(a[0]*683+b[1]*127))
        nx,ny=dy*k,-dx*k
        for p,q in zip(rim[2::2],rim[3::2]):
            span=hypot(q[0]-p[0],q[1]-p[1])
            count=max(1,round(span/(.32 if farm_neighbourhood(d.lot) else .81)))
            for i in range(count):
                if wear.random()<.29:
                    continue
                def point(t,f):
                    return tuple(u+(v-u)*t/count+off for u,v,off in
                                 zip(p,q,(nx*f,ny*f,-.024)))
                start,end=i+.022,i+.98
                depth=wear.uniform(.52,1.04)
                course=[point(start,.06),point(end,.06),
                        point(end,depth),point(start,depth)]
                _extrude(tile,wear.choice(("shale","rust","concrete_dark","sandstone")),
                         course,(0,0,wear.uniform(.085,.17)))


def _slab(d, r, p, mat, toe, crest, width, rise):
    # One edge buried at grade, the other resting on a crushed pier. The
    # irregular perimeter stays in a single inclined plane even on wide lots.
    x,y,_ = p(*toe,0)
    u,v,_ = p(*crest,0)
    dx,dy = u-x,v-y
    k = width/hypot(dx,dy)

    def at(t,s):
        return (x+t*dx-s*k*dy, y+t*dy+s*k*dx, .21+t*rise)

    outline = [(0,-.32),(.18,-.49),(.39,-.38),(.43,-.48),
               (.91,-.46),(1,-.21),(.89,-.16),(1,.1),(.97,.42),
               (.63,.5),(.6,.36),(.32,.45),(.15,.33),(0,.45)]
    rim = [at(t,s*r.uniform(.86,1)) for t,s in outline]
    _extrude(d,mat,[(a,b,c-.29) for a,b,c in rim],(0,0,.29))
    a,b,c = at(.81,0)
    d.beam("concrete_dark",(a,b,0),(a,b,c-.15),.54)
    if hasattr(d,"ruin_tile"):
        tile = d.ruin_tile(*p(0,0)[:2])
        _slab_detail(tile,at,rim,width,hypot(dx,dy))


def _slab_detail(d,at,rim,width,length):
    """Lay a buckled sash on the actual slab plane, with rods bent over the lip."""
    r = Random(round(sum(rim[0])*911))
    def on(t,s,h=.048):
        x,y,z = at(t,s)
        return x,y,z+h
    half = min(.225,1.16/width)
    base = r.uniform(.32,.48)
    end = base+min(.3,1.78/length)
    skew = r.uniform(-.07,.07)
    for side in (-1,1):
        d.beam("steel",on(base,side*half),on(end,side*half+skew),.086)
    for f in (0,.45,1):
        t = base+(end-base)*f
        d.beam("dark",on(t,-half+f*skew),on(t,half+f*skew),.079)
    d.beam("zinc",on(base,0),on(end,skew),.045)
    d.surface("ink",[on(base,0),on(base,half),on(end,half+skew),
                     on(base+.43*(end-base),.62*half),on(end,skew)],
              [(0,3,1),(1,3,2),(2,3,4)])
    for i in (2,3,7,9,10,11):
        x,y,z = rim[i]
        a,b,_ = at(.5,0)
        scale = r.uniform(.22,.47)/hypot(x-a,y-b)
        bend = x+(x-a)*scale,y+(y-b)*scale,z-.16
        d.beam("rust",(x,y,z-.13),bend,.049)
        d.beam("steel",bend,(bend[0]+.1,bend[1]-.08,z-r.uniform(.38,.81)),.037)


def _pier(d, r, p, u, v, height):
    """Reinforcement still rooted in the broken end of a concrete column."""
    x,y,z = p(u,v,height)
    d.beam("concrete_dark",p(u,v,0),(x,y,z),.53)
    for i in (-1,0,1):
        a = x+.16*i
        bend = (a+.09*i,y-.17,z+r.uniform(.37,.68))
        d.beam("rust",(a,y,z-.1),bend,.053)
        d.beam("rust",bend,(a+.28*i,y-r.uniform(.25,.87),z+r.uniform(.42,1.29)),.05)


def _heap(d, r, p, mat, u, v, a, b, height):
    # A broken ridgeline and a scoured toe. The skirt sinks below pavement.
    verts = [p(u+a*i,v+b*j,0) for i,j in
             ((-.93,-.58),(-.16,-.98),(.45,-.66),(.98,-.43),(.69,.77),
              (-.12,.95),(-.82,.65))]
    verts += [p(u+a*i,v+b*j,z*height) for i,j,z in
              ((-.38,-.18,r.uniform(.48,.98)),(.24,-.28,.74),(.17,.26,1))]
    faces = [(0,1,7),(1,8,7),(1,2,8),(2,3,8),(3,4,8),(4,9,8),
             (4,5,9),(5,6,9),(6,7,9),(6,0,7),(7,8,9)]
    d.surface(mat,verts,faces)
    if hasattr(d,"ruin_tile"):
        tile = d.ruin_tile(*p(0,0)[:2])
        rubble = Random(round(sum(verts[0])*1087))
        local=farm_neighbourhood(d.lot)
        for face in (faces if local else faces[::3]):
            for _ in range(2 if local else 1):
                # Sample the sloping support triangle, not its bounding box.
                s,t = sorted((rubble.random(),rubble.random()))
                point = tuple(sum(k*verts[i][j] for k,i in zip((s,t-s,1-t),face))
                              for j in range(3))
                _fragment(tile,rubble,point,rubble.uniform(.14,.56))


def _fragment(d,r,origin,size):
    """Asymmetric broken masonry with one embedded edge and a chipped top."""
    x,y,z = origin
    angle = r.random()*tau
    a,b = size*cos(angle),size*sin(angle)
    def point(i,j,k):
        return x+a*i-b*j,y+b*i+a*j,z+size*k
    height = r.uniform(.33,.93)
    verts = [point(-1,-.46,-.34),point(.83,-.63,-.31),point(1,.51,-.36),
             point(-.76,.55,-.31),point(-.65,-.37,height),point(.88,-.33,.22),
             point(.57,.34,r.uniform(.23,.56)),point(-.66,.49,height*.7)]
    mat = r.choice(("concrete","rust","shale","basalt","concrete_dark","floor","oxblood"))
    d.surface(mat,verts,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6),(4,6,7)])


def build(d, x, y, w, h, wall, office=False):
    """Replace a whole building, including its ground floor. No room or lights."""
    r = Random(round(x*7013+y*3571))
    style = r.randrange(4)
    side = r.choice((-1,1))
    span = min(w,h)
    brick = "shale" if wall in ("canvas","wood") else wall

    def p(u,v,z=0):
        return (x+u*side*w,y+v*h,z)

    # Open cellar footprint. A low sill and chips mark the old street edge.
    d.block("basalt",p(0,0,.08),(.94*w,.94*h,.16))
    _wall(d,r,brick,p(-.45,-.43),p(r.uniform(-.23,-.04),-.43),(.91,1.34,.48,.69,.29))
    _wall(d,r,"concrete_dark",p(.45,.44),p(.45,-.41),(.88,.46,.65,.3,.72,.43))

    if office:
        # The lift core and a single bent column line distinguish a sheared
        # office podium from a low house. All supports end on the slab.
        top=r.uniform(5.8,9.3)
        _wall(d,r,"concrete",p(-.15,.38),p(.16,.38),(top*.61,top,top*.79,3.2))
        _wall(d,r,"basalt",p(-.15,.38),p(-.15,.18),(top*.67,4.2,2.8))
        for u in (-.36,.36):
            _pier(d,r,p,u,.325,top*.57)
            d.beam("rust",p(u,.325,top*.52),p(u*.41,.36,top*.44),.37,.53)
        d.beam("steel",p(-.36,.325,top*.55),p(-.36,-.28,.21),.32,.53)

    if style == 0:
        # Pancake failure. Only the lower courses of the party wall remain.
        _wall(d,r,brick,p(-.45,.44),p(-.45,-.18),(2.61,1.93,2.13,.8,.51))
        for i in range(3):
            _slab(d,r,p,("basalt","floor","concrete")[i],
                  (.37-.09*i,-.08*i),(-.38,.01+.06*i),span*(.61-.08*i),1.4+.73*i)
        _pier(d,r,p,.36,-.32,r.uniform(.83,1.61))
    elif style == 1:
        # The corner of a stairwell survived. Slabs have slid out of their seats.
        peak = r.uniform(4.9,6.5)
        _wall(d,r,brick,p(-.45,.43),p(-.45,-.42),(peak,4.52,4.95,2.65,1.04,1.5,.36))
        _wall(d,r,brick,p(-.45,.43),p(.28,.43),(peak,3.89,3.12,3.42,1.32,.55))
        _slab(d,r,p,"floor",(-.14,-.35),(-.12,.36),span*.45,3.17)
        _pier(d,r,p,-.38,.37,peak-.25)
        d.beam("rust",p(-.43,.24,3.6),p(.29,.1,.12),.29,.42)
    elif style == 2:
        # Two leaning halves of a floor over a collapsed central bay.
        _wall(d,r,brick,p(.44,.43),p(-.43,.43),(3.84,2.26,.75,.42,1.32,1.04))
        for s in (-1,1):
            z = r.uniform(2.16,4.19)
            _slab(d,r,p,"concrete",(.015*s,-.16),(.39*s,-.09),span*.48,z)
            _pier(d,r,p,.39*s,-.28,z+.35)
        d.beam("steel",p(-.34,.28,.15),p(.23,-.21,1.94),.27)
    else:
        # A bent steel bay, with the header still attached at one end.
        peak = r.uniform(3.75,5.31)
        _pier(d,r,p,-.32,-.24,peak)
        _wall(d,r,brick,p(.44,.43),p(-.24,.43),(.85,1.1,2.81,3.5,1.74,.66))
        _slab(d,r,p,"floor",(.31,-.17),(.06,.34),span*.43,2.73)
        joint = p(-.06,-.24,peak-.72)
        d.beam("rust",p(-.32,-.24,peak-.18),joint,.39,.48)
        d.beam("rust",joint,p(.31,-.36,.15),.39,.48)
        d.beam("steel",p(-.32,-.24,peak-.22),p(-.36,.35,.16),.28)

    # Interlocking piles of different grain, then the smaller loose fragments
    # visible at eye level. Mirroring the lot also reverses the heap windings.
    for u,v,a,b in ((-.21,.16,.26,.3),(.18,.21,.28,.25),
                    (.03,-.12,.36,.28),(.29,-.28,.17,.19),(-.29,-.25,.18,.21)):
        _heap(d,r,p,r.choice(("shale","basalt","gravel")),u,v,side*a,b,
              r.uniform(.34,.71)*min(a*w,b*h))
    local=farm_neighbourhood(d.lot)
    for i in range(18 if local else 7):
        u = r.uniform(-.41,.41)
        v = r.uniform(-.43,-.32) if i<10 else r.uniform(-.29,.37)
        t = r.uniform(.14,.46) if i<10 else r.uniform(.36,.91)
        mat = r.choice((brick,"shale","concrete","concrete_dark","sandstone"))
        d.block(mat,p(u,v,.14+t*.23),(t*1.5,t,t*.71),
                rot=(r.uniform(-40,40),r.uniform(-37,37),r.uniform(-90,90)))
    if hasattr(d,"ruin_tile"):
        tile = d.ruin_tile(x,y)
        # A torn riser on the old frontage. Anchor both legs to the cellar
        # slab, away from the pavement. No active fittings survive here.
        a,b,c=p(.24,-.402,.15),p(.24,-.402,.88),p(.26,-.388,1.14)
        tile.tube("rust",a,b,.098,8)
        tile.tube("steel",p(.24,-.402,.66),p(.24,-.402,.74),.154,8)
        tile.tube("rust",b,c,.095,8)
        for i in range(3):
            u=.22-i*.019
            bend=p(u,-.414,.43+i*.19)
            tile.beam("steel",p(u,-.414,.12),bend,.047)
            tile.beam("rubber",bend,p(u-.062,-.423,.38),.041)
        for i in range(28 if local else 8):
            _fragment(tile,r,p(r.uniform(-.44,.44),r.uniform(-.46,-.33),.16),r.uniform(.07,.26))
