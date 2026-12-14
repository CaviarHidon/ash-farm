"""Walkable approaches to the two surviving ends of the Greyline viaduct.

Author-space centimetres. The centre span stays broken. Each approach starts
at terrain grade and ends at a railed lookout above the break.
"""
from math import atan2, degrees, hypot


GROUP = "Causeway"
WEST = (-17800, 10840)
EAST = (17800, 14900)
PIERS = (-11100, -8700, -6100, -3260, 3080, 5620, 8100, 10300)


def _axis(x):
    return 8780+.125*x+.000017*x*x


def _grade(ground):
    # Match relics._viaduct exactly, including the reference under the lost span.
    return 1690 + max(ground(x,_axis(x))-.022*x for x in (*PIERS,0))


def _at(a, b, t, y=0, z=0):
    return (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])+y, a[2]+t*(b[2]-a[2])+z)


def _sample(a, b, x):
    return _at(a,b,(x-a[0])/(b[0]-a[0]))


def routes(ground):
    """Toe-to-lookout centre lines for route checking and editor bookmarks."""
    level = _grade(ground)
    def deck(x, drop=0):
        return x, _axis(x), level+.022*x+drop
    west = [(*WEST,ground(*WEST)), deck(-11690)]
    west += [deck(x) for x in PIERS[:4]]
    west.append(_sample(west[-1],deck(-2220,-116),-2640))
    # The east end is torn at different X values in each transverse strip.
    # A steel splice starts beyond the longest exposed rebar and lands on
    # intact concrete at 10300. Its slope clears all 14 torn slab profiles.
    head = (11760, _axis(11600)+(14900-_axis(11600))*160/6200, level+69)
    east = [(*EAST,ground(*EAST)), head, deck(10300,3), deck(8100), deck(5620)]
    east.append(_sample(east[-1],deck(3010),3340))
    return {"BridgeWest": west, "BridgeEast": east}


def _slab(s, mat, a, b, half, depth, offset=0, lift=0):
    """Solid shear prism with a horizontal cross section, facing up both ways."""
    if a[0] > b[0]:
        a,b = b,a
    verts = [_at(a,b,t,offset+y,lift+h) for h in (-depth,0)
             for t,y in ((0,-half),(1,-half),(1,half),(0,half))]
    s.prism(GROUP,mat,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),
                              (1,2,6,5),(2,3,7,6),(3,0,4,7)])


def _corners(s, a, b, offset):
    # Raised cat's eyes remain outside the clear centre strip.
    for t in (.17,.5,.83):
        p = _at(a,b,t,offset,2)
        s.box(GROUP,"steel",p,(18,18,7),1.4)
        s.box(GROUP,"amber_arc",(p[0],p[1],p[2]+3.5),(12,9,3))


def _approach(s,ground,a,b):
    span = abs(b[0]-a[0])
    # The terrain designer grades the two abutments to 900. Avoid silently
    # introducing a pitch too steep to climb after later landscape changes.
    if abs(a[2]-b[2])/span > .4244:
        raise ValueError("Regrade the viaduct approach to a pitch below 23 degrees")
    _slab(s,"tarmac",a,b,461,55)
    for side in (-1,1):
        _slab(s,"concrete_dark",a,b,52,98,side*356,-55)
        _slab(s,"concrete",a,b,33,56,side*440,26)
        _slab(s,"old_paint",a,b,5,2,side*366,1.3)
        count = round(span/232)
        last = None
        for i in range(count+1):
            t = (i+.2)/(count+.4)
            def p(h):
                return _at(a,b,t,side*442,h)
            s.box(GROUP,"steel",p(78),(13,15,118))
            s.box(GROUP,"rust",p(31),(29,24,11))
            if last is not None:
                s.beam(GROUP,"steel",last[0],p(128),8,15)
                s.beam(GROUP,"zinc",last[1],p(68),9,23)
            last = p(128),p(68)
            if i%3 == 0:
                s.box(GROUP,"eclipse",p(147),(15,30,36),3)
                s.box(GROUP,"amber_arc",p(149),(17,19,11),1)
        for k in range(5):
            _corners(s,_at(a,b,k/5),_at(a,b,(k+1)/5),side*387)
    # Slide bearings and hammerhead caps follow the deck. Footings sit below
    # the actual triangulated terrain instead of using a constant depth.
    for i in range(1,7):
        t = (i-.18)/6
        x,y,z = _at(a,b,t)
        low = min(ground(x,y+dy) for dy in (-350,0,350))-75
        top = z-269
        if top-low < 120:
            continue
        s.box(GROUP,"concrete_dark",(x,y,low+59),(374,788,137),12)
        s.box(GROUP,"concrete",(x,y,(top+low)/2),(213,381,top-low),13)
        s.box(GROUP,"concrete_dark",(x,y,top+36),(231,942,72),7)
        for side in (-1,1):
            s.beam(GROUP,"concrete",(x,y+side*130,top-min(209,top-low-20)),
                   (x,y+side*354,top+12),114,97)
            s.box(GROUP,"rubber",(x,y+side*356,z-167),(92,94,63),4)
    # An expansion plate over the cold joint. Neither edge catches the capsule.
    _slab(s,"hatch",_at(a,b,.993),b,410,6,0,2)


def _splice(s,a,b):
    _slab(s,"steel",a,b,384,41)
    for side in (-1,1):
        _slab(s,"brass",a,b,6,4,side*330,2)
        _slab(s,"dark",a,b,24,14,side*358,3)
        _corners(s,a,b,side*352)
        # The projecting edge beyond the snapped guard gets a short return.
        p,q = _at(a,b,.006,460*side),_at(a,b,.22,460*side)
        _slab(s,"concrete_dark",p,q,86,56)
        for t in (0,.5,1):
            s.box(GROUP,"steel",_at(p,q,t,0,59),(12,12,133))
        for h in (64,118):
            s.beam(GROUP,"rust",_at(p,q,0,0,h),_at(p,q,1,0,h),8,17)
    for i in range(8):
        u,v = _at(a,b,(i+.02)/8),_at(a,b,(i+.98)/8)
        _slab(s,"hatch",u,v,312,3,0,1.6)
        for side in (-1,1):
            for t in (.12,.88):
                p = _at(u,v,t,side*289,2)
                s.cyl(GROUP,"zinc",p,(p[0],p[1],p[2]+2),5,6)


def _lookout(s,a,b):
    # The sighting instrument points across the salt flats at the observatory.
    # It is offset towards the north parapet so the continuation is visible.
    direction = 1 if b[0]>a[0] else -1
    width = abs(b[0]-a[0])
    def p(dx,dy,dz):
        return _at(a,b,1+dx/width,dy,dz)
    for dy in (-394,-201,0,201,394):
        s.box(GROUP,"concrete_dark",p(125,dy,10),(77,68,57),5)
        s.box(GROUP,"steel",p(125,dy,69),(15,15,115),2)
        s.box(GROUP,"old_paint",p(125,dy,118),(17,17,17))
        s.box(GROUP,"amber_arc",p(125,dy,133),(13,13,11))
    for h in (55,110):
        s.beam(GROUP,"rust",p(125,-449,h),p(125,449,h),12,18)
    s.box(GROUP,"dark",p(116,0,76),(11,380,49),2)
    for j in range(-6,7):
        s.box(GROUP,"old_paint",p(110,j*28,76),(4,14,47),rot=(32*direction,0,0))
    origin = p(-176,284,0)
    yaw = degrees(atan2(16700-origin[1],1200-origin[0]))
    x,y,z = origin
    for bottom,top,r,mat in ((-22,18,57,"concrete_dark"),(18,95,27,"painted"),
                              (95,109,38,"brass"),(109,117,32,"dark")):
        s.cyl(GROUP,mat,(x,y,z+bottom),(x,y,z+top),r,12)
    s.box(GROUP,"steel",(x,y,z+126),(51,48,30),4,(0,0,yaw))
    # Recovered binocular rangefinder with a separate hood over each optic.
    from math import cos, radians, sin
    c,d = cos(radians(yaw)),sin(radians(yaw))
    for dy in (-15,15):
        def lens(t):
            return x+c*t-d*dy, y+d*t+c*dy, z+143+t*.19
        for u,v,r,mat in ((-39,-21,8,"rubber"),(-21,25,12,"eclipse"),
                          (25,43,14,"brass"),(43,48,11,"aether")):
            s.cyl(GROUP,mat,lens(u),lens(v),r,12)


def build(s,ground):
    paths = routes(ground)
    for name,points in paths.items():
        _approach(s,ground,*points[:2])
        if name == "BridgeEast":
            _splice(s,*points[1:3])
        _lookout(s,*points[-2:])
        for i,(a,b) in enumerate(zip(points,points[1:])):
            if name == "BridgeEast" and i == 1:
                continue
            distance = hypot(a[0]-b[0],a[1]-b[1])
            n = max(1,round(distance/460))
            for j in range(n):
                u,v = _at(a,b,(j+.09)/n),_at(a,b,(j+.63)/n)
                _slab(s,"old_paint",u,v,7,2,0,1.45)
