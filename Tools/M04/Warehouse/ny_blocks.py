"""New York street walls, roof silhouettes and landmark lots. All dimensions in metres.

The curb and the pavement belong to the road generator. This module only fills the
buildable parcel. Recesses, glazing and cladding use outward-facing quads so hundreds
of blocks can share the same FBX budget as a handful of detailed hero buildings.
"""
from math import cos, sin, tau


def _loft(d, mat, lower, upper):
    """Join two counterclockwise outlines with identical vertex counts."""
    n = len(lower)
    d.surface(mat, lower + upper,
              [tuple(reversed(range(n))), tuple(range(n, 2*n))] +
              [(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)])


def _walls(x, y, w, h):
    return ((x-w/2, y-h/2), (x+w/2, y-h/2), (x+w/2, y+h/2), (x-w/2, y+h/2))


def _panel(d, mat, a, b, low, high, left=0, right=1, offset=.045):
    """Panel along the outside of an arbitrarily oriented facade."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    k = offset / (dx*dx + dy*dy)**.5
    u, v = a[0]+dy*k, a[1]-dx*k
    d.surface(mat, [(u+dx*t, v+dy*t, z) for t,z in
                    ((left, low), (right, low), (right, high), (left, high))],
              [(0, 1, 2, 3)])


def _windows(d, r, corners, base, roof, wall, floors, bays, glass="ink"):
    # Separate glazing strips from the applied masonry piers. Missing strips
    # expose larger areas of weathered, boarded-up wall.
    pitch = (roof-base)/floors
    for side, a in enumerate(corners):
        b = corners[(side+1) % len(corners)]
        for i in range(floors):
            if r.random() < .09:
                continue
            z = base+i*pitch
            _panel(d, glass, a, b, z+.21*pitch, z+.79*pitch, .065, .935)
            if r.random() < .032:
                u = r.randrange(bays)
                _panel(d, "warm", a, b, z+.29*pitch, z+.41*pitch,
                       (u+.38)/bays, (u+.64)/bays, .085)
        for i in range(1, bays):
            _panel(d, wall, a, b, base, roof, (i-.14)/bays, (i+.14)/bays, .105)


def _store(d, r, x, front, w):
    a, b = (x-w/2,front), (x+w/2,front)
    _panel(d, "dark", a, b, .1, 2.88, .09, .91)
    _panel(d, "rust", a, b, .05, 2.6, .18, .44, .09)
    shade = r.choice(("oxblood", "brass", "olive", "painted", "rust", "canvas"))
    d.block(shade, (x,front-.63,3.08), (w*.86,1.35,.28),
            rot=(r.choice((0,0,0,12)), r.choice((0,0,0,-4)), 0))


def _tank(d, x, y, z, detail=False):
    # Rooftop water tank on a narrow iron pedestal with a conical sheet-metal cap.
    d.block("dark", (x,y,z+.84), (2,2,1.7))
    d.tube("rust", (x,y,z+1.6), (x,y,z+5.15), 1.65, 10)
    ring = [(x+1.9*cos(i*tau/10), y+1.9*sin(i*tau/10), z+5.15) for i in range(10)]
    d.surface("steel", ring+[(x,y,z+6.25)], [(i,(i+1)%10,10) for i in range(10)])
    if detail:
        for t in (1.74, 2.9, 4.1, 5.02):
            d.tube("dark", (x,y,z+t), (x,y,z+t+.085), 1.72, 10)
        for side in (-1,1):
            d.beam("steel", (x+side*.42,y-1.8,z), (x+side*.42,y-1.8,z+5.4), .09)
        for i in range(14):
            d.beam("rust", (x-.42,y-1.8,z+i*.37), (x+.42,y-1.8,z+i*.37), .065)


def _wreck(d, r, x, y, w, h, z):
    # The lift shaft, one snapped floor plate and columns sheared at different heights.
    d.block("concrete_dark", (x+.16*w,y+.09*h,z+2.45), (.46*w,.54*h,5))
    d.block("floor", (x+.15*w,y,z+3.3), (.56*w,.91*h,.44), rot=(0,-5,0))
    for t in (-.39,.35):
        d.beam("rust", (x-.36*w,y+t*h,z),
               (x-.4*w,y+t*h,z+r.uniform(2,7)), .33)
    d.beam("steel", (x-.36*w,y-.39*h,z+.24), (x-.12*w,y-.39*h,z+2.9), .22)


def _roof(d, r, x, y, w, h, z):
    v = r.random()
    if v < .33:
        _wreck(d, r, x,y,w,h,z)
    elif v < .55:
        _tank(d, x+.15*w,y-.15*h,z)
    else:
        d.block("concrete_dark", (x-.14*w,y+.12*h,z+1.5), (w*.48,h*.42,3))
        d.block("dark", (x+.23*w,y-.19*h,z+.7), (w*.16,h*.22,1.4))
        if v > .78:
            d.beam("rust", (x-.25*w,y,z+3), (x-.25*w+.7,y,z+9), .24)


def _scorch(d,r,x,y,w,h,z):
    # Burnt window bays and tapering soot streaks on the street walls.
    corners = _walls(x,y,w,h)
    for side,a in enumerate(corners):
        b = corners[(side+1)%4]
        u = r.uniform(.19,.65)
        low = r.uniform(.33,.74)*z
        _panel(d,"rubber",a,b,low,z+.04,u,u+.17,.14)
        for k in range(3):
            t = u+.065*k
            _panel(d,r.choice(("basalt","grease","rubber")),a,b,low*r.uniform(.42,.95),
                   low+.13,t,t+r.uniform(.016,.04),.175)


def _collapse(d,r,x,y,w,h,z,levels,wall,tall):
    """Floors hanging off an exposed stair core, with progressive edge failure."""
    sx,sy = r.choice((-1,1)),r.choice((-1,1))
    def point(u,v,t):
        return x+sx*w*u,y+sy*h*v,z+t
    def broken(mat,outline):
        if sx*sy<0:
            outline.reverse()
        _loft(d,mat,[point(u,v,t-.42) for u,v,t in outline],
              [point(u,v,t) for u,v,t in outline])
    pitch = 4.15 if tall else 3.15
    top = pitch*levels
    # The surviving rooms form an off-centre stack; the front face and
    # opposite end are torn away. Choose between a bare shaft and a broad wall.
    ax = r.uniform(.23,.49)
    core = r.uniform(1.0,1.24)*top
    d.block("basalt",point(.4-ax/2,.15,core/2),(ax*w,h*.51,core))
    if tall:
        _windows(d,r,_walls(*point(.4-ax/2,.15,0)[:2],ax*w,h*.51),
                 z,z+core,wall,levels,3)
        d.block(wall,point(.24,.415,top*.46),(.49*w,.13*h,.93*top))
    for j in range(1,levels+1):
        # Triangulated broken comb edge. The underside follows the same slope.
        back = .48
        left = -.48 + r.uniform(.04,.54)*(j/levels)**2
        lip = r.uniform(-.48,-.18)
        tilt = r.uniform(.4,3.2) if j==levels or r.random()<.32 else .15
        shape = [(left,lip),(.08,lip+.1),(.18,lip-.01),(.29,lip+.05),
                 (.47,lip-.015),(.47,back),(left,back)]
        broken(r.choice(("concrete_dark","floor","concrete")),
               [(u,v,j*pitch-tilt*(.47-u)) for u,v in shape])
    # Standing columns alternate with a snapped one and a fallen diagonal.
    for u,v in ((-.4,.34),(-.37,-.36),(.38,-.36),(.11,-.36)):
        end = r.uniform(.28,1.24)*top
        d.beam("rust",point(u,v,-.18),point(u+r.uniform(-.04,.04),v,end),.41)
    d.beam("steel",point(-.4,-.36,.1),point(.12,-.33,pitch*1.2),.41)
    if tall:
        # Building-scale gash. One edge of the outer curtain wall has unzipped;
        # a sheared floor and dangling girders silhouette against the sky.
        for k in range(levels):
            if k%3==2:
                continue
            d.beam("rust",point(-.37,-.36,k*pitch),point(.11,-.36,k*pitch+.33),.33)
            d.beam("steel",point(.11,-.36,k*pitch+.33),point(-.37,-.36,(k+1)*pitch),.22)
        d.beam("concrete_dark",point(-.4,-.29,top*.27),point(.09,-.26,top*.69),h*.32,.66)
        for k in range(5):
            u = .38-ax*r.random()
            v = r.uniform(.04,.34)
            knee = point(u,v,core+r.uniform(1.4,4.8))
            d.beam("rust",point(u,v,core-.35),knee,.21)
            d.beam("steel",knee,point(u+r.uniform(-.09,.09),v-.14,core+r.uniform(2.6,6.1)),.16)
        # Remnant of an outer shear wall with a ragged top, facing the adjacent street.
        for i in range(4):
            length = top*r.uniform(.38,.88)
            d.block(wall,point(.46,.36-.174*i,length/2),(.52,h*.18,length))
    # Concrete spalls in the exposed stairwell. Each pile has a broken ridge.
    for _ in range(7 if tall else 3):
        u,v = r.uniform(-.33,.08),r.uniform(-.33,.14)
        a,b = r.uniform(.04,.12),r.uniform(.05,.125)
        verts = [point(u-a,v-b,-.05),point(u+a,v-b,-.05),point(u+a,v+b,-.05),
                 point(u-a,v+b,-.05),point(u-.03,v,r.uniform(.8,2.8))]
        faces = [(i,(i+1)%4,4) for i in range(4)]
        d.surface(r.choice(("shale","floor","basalt")),verts,
                  faces if sx*sy>0 else [f[::-1] for f in faces])


def _rows(d, r, district, x, y, w, h):
    floors = {"Harlem":(4,8), "Bronx":(3,7), "Queens":(2,5),
              "Brooklyn":(3,6)}
    bricks = ("shale","rust","concrete_dark","sandstone","concrete","oxblood")
    # Double lots have staggered courtyards. A few apartment houses fill the
    # entire frontage, especially in the Bronx and along the Harlem grid.
    count = 1 if r.random() < .37 else 2
    split = r.uniform(.41,.59)
    spans = [(0,1)] if count == 1 else [(0,split),(split,1)]
    for i, (start,end) in enumerate(spans):
        u = x + w*(start+end-1)*.5
        width, depth = w*(end-start)-1.2, h*r.uniform(.55,.79)
        v = y-h/2+depth/2+r.uniform(1.7, h-depth-.6)
        n = r.randint(*floors[district])
        broken = r.random()<.46 and not i
        lost = r.randint(1,min(3,n-1)) if broken else 0
        n -= lost
        z = 3.6+3.1*n
        wall = r.choice(bricks)
        d.block(wall, (u,v,z*.5), (width,depth,z))
        _windows(d,r,_walls(u,v,width,depth),3.6,z,wall,n,4 if count==1 else 3)
        d.block("concrete_dark", (u,v,z+.18), (width+.55,depth+.55,.38))
        _store(d,r,u,v-depth/2,width)
        if broken:
            _scorch(d,r,u,v,width,depth,z)
            _collapse(d,r,u,v,width,depth,z+.37,lost,wall,False)
        elif not i:
            _roof(d,r,u,v,width,depth,z+.37)


def _houses(d, r, x, y, w, h):
    # Pitched roofs, chimneys and porches along the outer boroughs.
    for side in (-1,1):
        u, v = x+side*w*.245, y+r.uniform(-.02,.07)*h
        a, b = .18*w, r.uniform(.23,.31)*h
        z = r.choice((3.5,6.5))
        wall = r.choice(("concrete", "sandstone", "canvas", "rust", "wood"))
        d.block(wall, (u,v,z/2), (2*a,2*b,z))
        _windows(d,r,_walls(u,v,2*a,2*b),0,z,wall,round(z/3),2)
        outline = [(u+a*t,height) for t,height in ((-1.09,z-.09),(1.09,z-.09),(0,z+3.2))]
        broken = r.random()<.31
        _loft(d, "shale", [(i,v+b+.55,k) for i,k in outline],
              [(i,v+(.22 if broken else -1)*b-.55,k) for i,k in outline])
        if broken:
            for t in (-.91,-.38):
                d.beam("rust",(u-a,v+b*t,z),(u,v+b*t,z+3.15),.23)
                d.beam("steel",(u,v+b*t,z+3.15),(u+a,v+b*t,z),.24)
            d.block("shale",(u+a*.3,v-b*.6,z+.9),(a*.91,b*.67,.45),rot=(11,32,4))
            _scorch(d,r,u,v,2*a,2*b,z)
        d.block("rust", (u+a*.49,v,z+1.47), (.86,1.2,3.65))
        d.block("wood", (u,v-b-.32,1.25), (1.6,.75,2.5))
        d.block("dark", (u,v-b-.88,2.65), (a*1.3,1.85,.26), rot=(7,0,0))
        if r.random() < .56:
            d.block("brush", (u-a*.69,v-b-2,.62), (.85,3.8,1.3), rot=(0,8,0))


def _tower(d, r, x, y, w, h, district):
    wall = r.choice(("concrete","concrete_dark","ceramic","shale","rust","zinc"))
    crown = r.choice(("steel","concrete_dark","ceramic"))
    glass = r.choice(("dark","ink","ink","steel"))
    base = r.choice((7.6,11.2,14.8))
    d.block(wall,(x,y,base/2),(w,h,base))
    _store(d,r,x,y-h/2,w)
    _windows(d,r,_walls(x,y,w,h),3.6,base,wall,round((base-3.6)/3.6),5)
    d.block(crown,(x,y,base), (w+.68,h+.68,.65))
    z = r.triangular(31,128,82) if district=="Midtown" else r.triangular(30,118,61)
    a, b = w*r.uniform(.52,.88), h*r.uniform(.56,.91)
    u, v = x+r.uniform(-.45,.45)*(w-a), y+r.uniform(-.45,.45)*(h-b)
    collapse = r.random()<.62
    if collapse:
        levels = max(2,min(9,round((z-base)*r.uniform(.28,.68)/4.15)))
        z -= levels*4.15
    d.block(wall,(u,v,(base+z)*.5),(a,b,z-base))
    _windows(d,r,_walls(u,v,a,b),base,z,wall,max(1,round((z-base)/4.4)),5,glass)
    if collapse:
        _scorch(d,r,u,v,a,b,z)
        _collapse(d,r,u,v,a,b,z,levels,wall,True)
        return
    if r.random() < .48:
        d.block(crown,(u,v,z), (a+.8,b+.8,.9))
        a, b = .78*a,.78*b
        d.block(glass,(u,v,z+4), (a,b,8))
        z += 8
    d.block(crown,(u,v,z+.26), (a+.25,b+.25,.56))
    _roof(d,r,u,v,a,b,z+.54)


def _tenement(d, r, x, y, w, h):
    for j, brick in enumerate(("rust","shale","concrete_dark")):
        u, a, b = x+(j-1)*w/3, w/3-.33, h*(.72 if j==1 else .66)
        front = y-h/2+2.6
        v = front+b/2
        n = (5,6,4)[j]
        z = 3.85+3.2*n
        d.block(brick,(u,v,z/2),(a,b,z))
        _windows(d,r,_walls(u,v,a,b),3.85,z,brick,n,4)
        _store(d,r,u,front,a)
        d.block("ink",(u,front-.11,3.75),(a*.92,.26,1.02))
        d.sign("paper",("LAUNDRY", "MARKET", "PHARMACY")[j],(u,front-.27,3.75),.62)
        for k in (-1,1):
            d.beam("wood",(u+.01*a,front-.15,1.45+k*.8),
                   (u+.38*a,front-.15,1.45-k*.8),.21,.17)
        # Fire escape zigzags past a row of plywood shutters. Lowest flight
        # has torn loose, leaving the boardwalk clear.
        for i in range(n):
            t = 4.12+3.2*i
            d.block("dark",(u,front-.76,t),(4.7,1.6,.18))
            d.beam("rust",(u-2.29,front-1.52,t+.95),(u+2.29,front-1.52,t+.95),.09)
            for k in range(-4,5):
                d.beam("steel",(u+k*.56,front-1.53,t),(u+k*.56,front-1.53,t+.95),.062)
            side = (-1)**i
            if i:
                d.beam("rust",(u+side*1.65,front-.84,t),(u-side*1.65,front-.84,t-3.2),.83,.16)
            if r.random() < .68:
                d.block("wood",(u-side*a*.34,front-.16,t+1.15),(1.45,.15,2.1),rot=(0,9,0))
            if i%2:
                d.block("olive",(u+1.22,front-1.64,t-.21),(1.54,.08,2.38),rot=(4,0,0))
        d.block("concrete",(u,v,z+.14),(a+.16,b+.71,.38))
        if j==0:
            _tank(d,u,v-.19*b,z+.33,True)
        else:
            _wreck(d,r,u,v,a,b,z+.33)


def _spire(d, x, y, base, height):
    for f, t, radius, mat in ((0,.38,.94,"steel"),(.38,.76,.52,"rust"),
                              (.76,.98,.21,"steel"),(.98,1,.25,"amber_arc")):
        d.tube(mat, (x,y,base+height*f), (x,y,base+height*t), radius)
    for i in range(4):
        a = tau*i/4
        d.beam("dark", (x+2*cos(a),y+2*sin(a),base), (x,y,base+height*.36), .22)


def _deco(d, r, x, y, w, h, empire):
    # Repeated limestone setbacks on Empire. Chrysler terminates in a
    # stepped stainless-steel sunburst with triangular attic lights.
    tiers = ((1,15),(.86,26),(.71,39),(.59,108),(.49,121),(.38,131),(.27,138)) if empire else (
             (1,18),(.86,32),(.69,81),(.61,99))
    z = 0
    for scale, top in tiers:
        a, b = w*scale,h*scale
        d.block("concrete",(x,y,(z+top)/2),(a,b,top-z))
        _windows(d,r,_walls(x,y,a,b),max(z,3.6),top,"ceramic",max(1,round((top-z)/3.7)),8)
        for side in (-1,1):
            for t in (-.42,-.22,.22,.42):
                d.block("ceramic",(x+t*a,y+side*b/2,(z+top)/2),(.72,.76,top-z+.32))
                d.block("ceramic",(x+side*a/2,y+t*b,(z+top)/2),(.76,.72,top-z+.32))
        d.block("concrete_dark",(x,y,top),(a+.98,b+.98,.48))
        z = top
    _store(d,r,x,y-h/2,w)
    if empire:
        for i,(radius, mat) in enumerate(((4.2,"steel"),(3.65,"ceramic"),(2.6,"steel"))):
            d.tube(mat,(x,y,z+i*4),(x,y,z+(i+1)*4),radius,12)
        _spire(d,x,y,z+12,30)
    else:
        for i in range(7):
            radius = min(w,h)*.34*(1-i*.13)
            centre = z+i*4.4
            d.tube("zinc",(x,y,centre),(x,y,centre+4.55),radius,12)
            for k in range(12):
                angle = k*tau/12
                def pt(t,dz):
                    return (x+radius*1.025*cos(angle+t),y+radius*1.025*sin(angle+t),centre+dz)
                d.surface("ink",[pt(-.21,.28),pt(.21,.28),pt(0,3.76)],[(0,1,2)])
            d.tube("steel",(x,y,centre+4.1),(x,y,centre+4.45),radius+.22,12)
        _spire(d,x,y,z+30.8,21)
    # Loose cradle and a damaged maintenance mast.
    d.beam("rust",(x-.35*w,y-h*.41,18),(x-.29*w,y-h*.36,36),.32)
    d.beam("rust",(x+.35*w,y-h*.41,18),(x+.26*w,y-h*.36,32),.29)
    d.block("dark",(x,y-h*.45,18),(w*.74,1.2,.95),rot=(0,4,0))


def _world_trade(d, x, y, w, h):
    # Eight triangular planes rise from the square base to a rotated square
    # at the observation floor. Keep facets separate so FBX preserves creases.
    a, b = .46*w, .46*h
    d.block("concrete_dark",(x,y,9),(2*a,2*b,18))
    low = [(u,v,18) for u,v in _walls(x,y,2*a,2*b)]
    high = [(x,y-.93*b,143),(x+.93*a,y,143),(x,y+.93*b,143),(x-.93*a,y,143)]
    for i in range(4):
        j = (i+1)%4
        d.surface("steel", [low[i],low[j],high[i]], [(0,1,2)])
        d.surface("dark", [low[j],high[j],high[i]], [(0,1,2)])
        for u in (i,j):
            d.beam("zinc",low[u],high[i],.59)
        d.beam("concrete",high[i],high[j],1.22)
        for step in range(1,31):
            f = step/32
            def edge(u,v):
                return tuple((1-f)*p+f*q for p,q in zip(low[u],high[v]))
            col = "ink" if step%4 else "zinc"
            d.beam(col,edge(i,i),edge(j,i),.26,.45)
            d.beam(col,edge(j,i),edge(j,j),.26,.45)
    _loft(d,"dark",high,[(u,v,146) for u,v,_ in high])
    _spire(d,x,y,146,33)
    d.block("ink",(x,y-b,4),(w*.42,.31,8))
    d.block("concrete",(x,y-b-.8,8),(w*.49,2.2,.72))
    d.sign("paper","ONE   /   WTC",(x,y-b-.32,5),1.06)


def _flatiron(d, r, x, y, w, h):
    # Narrow, clipped prow at the south end of the parcel.
    def outline(s):
        return [(x+w*u*s,y+h*v*s) for u,v in
                ((-.062,-.46),(.062,-.46),(.435,.36),(.425,.44),(-.425,.44),(-.435,.36))]
    def course(mat, bottom, top, scale):
        _loft(d,mat,[(u,v,bottom) for u,v in outline(scale)],[(u,v,top) for u,v in outline(scale)])
    course("concrete",0,49,1)
    _windows(d,r,outline(1),.25,49,"ceramic",14,6)
    for t in (3.5,7,38.5,42,48.5):
        course("ceramic",t,t+.62,1.055)
    course("concrete_dark",49.12,50,.96)
    _wreck(d,r,x,y+h*.23,.49*w,.33*h,50)


def _times(d, r, x, y, w, h):
    a, b = .64*w,.66*h
    v = y+.055*h
    front = v-b/2
    d.block("shale",(x,v,29),(a,b,58))
    _windows(d,r,_walls(x,v,a,b),4,58,"concrete_dark",15,6)
    _wreck(d,r,x,v,a,b,58)
    for i in (-1,1):
        u = x+i*a*.41
        d.beam("rust",(u,front-.9,0),(u,front-.9,67),.48)
        d.block("dark",(x+i*(a/2+.46),v,20),(1.12,b*.94,30))
        for k in range(4):
            d.block(("oxblood","rust","ink","painted")[k],(x+i*(a/2+1.09),v,9+7.4*k),
                    (.23,b*.82,6.7),rot=(i*(4-k),0,0))
        d.sign("paper","42 ST",(x+i*(a/2+1.25),v,23.8),2.2,"left" if i<0 else "right")
    for i in range(8):
        z = 6+i*7.5
        u = a*.41*(-1)**i
        d.beam("steel",(x+u,front-.88,z),(x-u,front-.88,z+7.5),.36)
    # Faded public bulletins and empty gaps in the sign racks.
    for z, mat, letters, label, size in (
            (6,"ink","amber_arc","TIMES SQ",1.72),(13,"oxblood","paper","EVACUATE",1.61),
            (24,"painted","paper","WATER",2.52),(42,"dark","brass","NO SIGNAL",1.68),
            (57,"ink","paper","MIDTOWN",1.8)):
        d.block(mat,(x,front-1.6,z),(a*.95,1.14,6.5))
        d.sign(letters,label,(x,front-2.21,z),size)
        d.block("rust",(x,front-2.18,z-3.1),(a,1.04,.3))
    d.block("steel",(x,front-1.5,33),(a*.73,1.2,5.47),rot=(0,13,0))
    for i in range(12):
        d.block("warm",(x+a*(i-5.5)/13,front-2.78,3.05),(.21,.19,.18))


def build(d, rng, district, x, y, w, h, kind):
    """Fill a parcel around (x,y). The south-facing edge is at y-h/2."""
    if kind == "block":
        if district in ("Downtown","Midtown"):
            _tower(d,rng,x,y,w-4,h-4,district)
        elif (district=="Queens" and rng.random()<.32):
            _houses(d,rng,x,y,w,h)
        else:
            _rows(d,rng,district,x,y,w,h)
    elif kind == "tenement":
        _tenement(d,rng,x,y,w,h)
    elif kind in ("empire","chrysler"):
        _deco(d,rng,x,y,w-4,h-4,kind=="empire")
    elif kind == "wtc":
        _world_trade(d,x,y,w-4,h-4)
    elif kind == "flatiron":
        _flatiron(d,rng,x,y,w,h)
    elif kind == "times":
        _times(d,rng,x,y,w,h)
    else:
        raise ValueError(f"Unknown New York parcel {kind!r}")
