"""New York street walls, roof silhouettes and landmark lots. All dimensions in metres.

The curb and the pavement belong to the road generator. This module only fills the
buildable parcel. Recesses, glazing and cladding use outward-facing quads so hundreds
of blocks can share the same FBX budget as a handful of detailed hero buildings.
"""
from math import cos, sin, tau
from random import Random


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


def _scar(d, mat, a, b, depth, sections):
    """A strip of changing width, from the bottom of a facade upwards."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    k = depth/(dx*dx+dy*dy)**.5
    verts = [(a[0]+t*dx+k*dy, a[1]+t*dy-k*dx, z)
             for left,right,z in sections for t in (left,right)]
    d.surface(mat,verts,[(i,i+1,i+3,i+2) for i in range(0,len(verts)-2,2)])


def _fracture(d, a, b, bottom, pitch, bays, index, severe):
    # A blackened reveal, teeth of broken glass, a snapped mullion and a
    # stepped crack cutting through the lintel. Keep the sill in front of it.
    u = (index+.5)/bays
    t = .28/bays
    lo, hi = bottom+.21*pitch, bottom+.79*pitch
    _panel(d,"fissure",a,b,lo,hi,u-t,u+t,.116)
    _scar(d,"steel",a,b,.129,[(u-t,u+.54*t,lo),(u-.91*t,u-.4*t,lo+.10*pitch),
                              (u-.88*t,u-.85*t,lo+.36*pitch)])
    _scar(d,"zinc",a,b,.135,[(u+.42*t,u+.5*t,lo),(u+.18*t,u+.26*t,lo+.38*pitch)])
    _panel(d,"concrete_dark",a,b,lo-.1,lo,u-t*1.14,u+t*1.14,.16)
    _scar(d,"fissure",a,b,.137,[(u+.21*t,u+.33*t,hi-.06),(u+.06*t,u+.14*t,hi+.19*pitch),
                                (u+.43*t,u+.51*t,hi+.23*pitch),(u+.29*t,u+.30*t,bottom+pitch)])
    if severe:
        _scar(d,"soot",a,b,.114,[(u-1.22*t,u+1.35*t,lo),(u-1.54*t,u+1.47*t,hi),
                                  (u-.78*t,u+1.3*t,hi+.26*pitch),
                                  (u+.14*t,u+.35*t,bottom+1.74*pitch)])
        _scar(d,"wood",a,b,.16,[(u-.94*t,u-.66*t,lo),(u+.70*t,u+.98*t,hi)])


def _drift(d, x, front, w, side):
    # Windward crest against the wall, with a long, scalloped leeward toe.
    reach = min(w*.32,6.2)
    verts = [(x+side*w*.38+side*reach*t,front-dy,z) for t,dy,z in
             ((.29,.02,.02),(-1,.02,.02),(-.6,.58,.02),(-.52,.47,.02),
              (-.18,1.36,.02),(.12,1.22,.02),(.28,.61,.02),(.04,.06,.81),(-.54,.08,.26))]
    faces = [(0,1,8),(0,8,7),(1,2,8),(2,3,8),(3,4,8),(4,7,8),(4,5,7),(5,6,7),(6,0,7)]
    d.surface("dune_sand",verts,faces if side>0 else [f[::-1] for f in faces])


def _windows(d, r, corners, base, roof, wall, floors, bays, glass="ink"):
    # Separate glazing strips from the applied masonry piers. Missing strips
    # expose larger areas of weathered, boarded-up wall.
    pitch = (roof-base)/floors
    # Use an independent sequence so changing detail never moves the next
    # house, modifies a roofline or alters a collapse on the same parcel.
    wear = Random(round(917*corners[0][0]+531*corners[0][1]+13*base))
    extra = wear.choice((1,2,3))
    for side, a in enumerate(corners):
        b = corners[(side+1) % len(corners)]
        for i in range(floors):
            if r.random() < .09:
                continue
            z = base+i*pitch
            _panel(d, glass, a, b, z+.21*pitch, z+.79*pitch, .065, .935)
            if r.random() < .032:
                u = r.randrange(bays)
                lamp = wear.choice(("warm","fault_warm","fault_warm","fault_amber"))
                _panel(d, lamp, a, b, z+.29*pitch, z+.57*pitch,
                       (u+.38)/bays, (u+.64)/bays, .085)
        for i in range(1, bays):
            _panel(d, wall, a, b, base, roof, (i-.14)/bays, (i+.14)/bays, .105)
        if side==0 or (side==extra and wear.random()<.35):
            i = wear.randrange(min(3,floors))
            _fracture(d,a,b,base+pitch*i,pitch,bays,wear.randrange(bays),
                      i+1<floors and wear.random()<.66)
        elif wear.random()<.63:
            u = wear.uniform(.12,.83)
            z = base+pitch*wear.randrange(floors)
            _scar(d,"fissure",a,b,.119,[(u,u+.012,z),(u+.046,u+.055,z+.34*pitch),
                                         (u+.024,u+.033,z+.38*pitch),(u+.08,u+.081,z+.94*pitch)])


def _store(d, r, x, front, w, detailed=False):
    a, b = (x-w/2,front), (x+w/2,front)
    _panel(d, "dark", a, b, .1, 2.88, .09, .91)
    _panel(d, "rust", a, b, .05, 2.6, .18, .44, .09)
    shade = r.choice(("oxblood", "brass", "olive", "painted", "rust", "canvas"))
    d.block(shade, (x,front-.63,3.08), (w*.86,1.35,.28),
            rot=(r.choice((0,0,0,12)), r.choice((0,0,0,-4)), 0))
    wear = Random(round(751*x-133*front))
    side = wear.choice((-1,1))
    _drift(d,x,front,w,side)
    # Buckled roller shutter, a splintered door light and a tipped jamb.
    for i in range(3):
        z = .69+.68*i
        _panel(d,"soot",a,b,z,z+.056,.18,.44,.118)
    _scar(d,"fissure",a,b,.121,[(.27,.283,.08),(.26,.39,.32),
                                (.31,.37,.68),(.33,.338,wear.uniform(.84,2.23))])
    _scar(d,"rust",a,b,.115,[(.64,.65,.08),(.60,.61,2.87)])
    _panel(d,"steel",a,b,1.86,1.95,.44,.91,.132)
    # Ragged underside of the cloth awning, set back from the kerb.
    c,e = (a[0],front-1.32),(b[0],front-1.32)
    u = wear.uniform(.13,.62)
    _scar(d,shade,c,e,.01,[(u+.045,u+.11,2.27),(u,u+.15,2.76),(u,u+.22,3.1)])
    _scar(d,"rust",c,e,.012,[(u+.25,u+.26,2.68),(u+.19,u+.28,3.08)])
    if not detailed and wear.random()<.065:
        # Only scatter baked text on a few shopfronts. Leave most signs dark.
        lamp = wear.choice(("fault_cyan","fault_amber","fault_warm","paper","old_paint"))
        label = wear.choice(("DELI","REPAIR","FOOD","HOTEL","OPEN","SUPPLY","DINER"))
        p = x-side*w*.22
        _panel(d,"soot",c,e,2.655,3.545,.5-side*.22-2.08/w,.5-side*.22+2.08/w,.096)
        d.sign(lamp,label,(p,front-1.43,3.10),.56)
        _panel(d,"rust",c,e,2.57,2.66,.5-side*.22-2.16/w,.5-side*.22+2.16/w,.099)
        _panel(d,lamp,c,e,3.44,3.48,.5-side*.22-1.9/w,.5-side*.22+.75/w,.112)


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
        _scar(d,"soot",a,b,.14,[(u+.04,u+.12,low*.86),(u-.04,u+.21,low),
                                  (u+.025,u+.18,low+.35*(z-low)),(u+.12,u+.22,z+.04)])
        for k in range(3):
            t = u+.065*k
            mat = r.choice(("basalt","fissure","rubber"))
            heel, span = low*r.uniform(.42,.95),r.uniform(.016,.04)
            _scar(d,mat,a,b,.175,[(t-.024,t-.021,heel),(t,t+span,low+.13)])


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
        if j==1 or j==levels:
            # Rebar pulled out of the exposed edge. A doubled three-point
            # strip keeps the bend visible from both streets.
            for k in range(4):
                u = .20+.033*k
                z0 = j*pitch-tilt*(.47-u)-.16
                verts = [point(u+dx+side*.038/w,lip+dy,z0-dz)
                         for dx,dy,dz in ((0,.11,0),(.005,-.004,.16),(.015,-.012,.6+.34*(k%3)))
                         for side in (-1,1)]
                d.surface("rust",verts,[(0,1,3,2),(2,3,5,4),(2,3,1,0),(4,5,3,2)])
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
        _drift(d,u,v-b,2*a,side)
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
        _store(d,r,u,front,a,True)
        lamp = ("fault_cyan","fault_amber","fault_warm")[j]
        d.block("ink",(u,front-1.31,3.54),(a*.92,.26,1.02))
        d.sign(lamp,("LAUNDRY", "MARKET", "PHARMACY")[j],(u,front-1.46,3.54),.62)
        d.block("rust",(u,front-1.46,3.04),(a*.95,.27,.08))
        for k in (-1,1):
            d.block(lamp if k!=j else "zinc",(u+k*.35*a,front-1.46,3.54),(a*.12,.06,.055))
        d.block("rust",(u-a*.42,front-1.04,5.1),(.55,1.2,3.55),rot=(0,-5,0))
        for k in range(3):
            d.block(lamp if k!=j else "soot",(u-a*.42+.08*k,front-1.66,4.4+.69*k),
                    (.20,.04,.46),rot=(0,-5,0))
        for k in (-1,1):
            d.beam("wood",(u+.01*a,front-.15,1.45+k*.8),
                   (u+.38*a,front-.15,1.45-k*.8),.21,.17)
        # Fire escape zigzags past a row of plywood shutters. Lowest flight
        # has torn loose, leaving the boardwalk clear.
        for i in range(n):
            t = 4.12+3.2*i
            d.block("dark",(u,front-.76,t),(4.7,1.6,.18))
            d.beam("rust",(u-2.29,front-1.52,t+.95),(u+2.29,front-1.52,t+.95),.09)
            # Thin street-facing iron strips. Several have buckled or vanished.
            for k in range(-4,5):
                if (k+i+j)%11==4:
                    continue
                lean = .24 if (k-i)%7==1 else 0.
                c = u+k*.56
                d.surface("steel",[(c+dx,front-1.53,t+dz) for dx,dz in
                          ((-.034,0),(.034,0),(.034+lean,.95),(-.034+lean,.95))],[(0,1,2,3)])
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


def _times(d, r, x, y, w, h):
    a, b = .64*w,.66*h
    v = y+.055*h
    front = v-b/2
    d.block("shale",(x,v,29),(a,b,58))
    _windows(d,r,_walls(x,v,a,b),4,58,"concrete_dark",15,6)
    _wreck(d,r,x,v,a,b,58)
    _store(d,r,x,front,a,True)
    _scorch(d,r,x,v,a,b,58)
    for i in (-1,1):
        u = x+i*a*.41
        d.beam("rust",(u,front-.9,0),(u,front-.9,67),.48)
        d.block("dark",(x+i*(a/2+.46),v,20),(1.12,b*.94,30))
        for k in range(4):
            d.block(("oxblood","rust","ink","painted")[k],(x+i*(a/2+1.09),v,9+7.4*k),
                    (.23,b*.82,6.7),rot=(i*(4-k),0,0))
        face = "left" if i<0 else "right"
        q = x+i*(a/2+1.33)
        d.sign("fault_cyan","42 ST",(q,v,23.8),2.2,face)
        d.sign("old_paint","LAST SHOW",(q,v,9),1.34,face)
        for k in range(8):
            d.block("rust" if k%3 else "fault_amber",(q,v-b*.39,7.2+k*3.5),(.16,.20,3.1))
        # Vertical blade signs frame the broken display stack. Lettering and
        # remaining neon have separate circuits from the dying lamps below.
        p = x+i*(a*.50+1.54)
        d.block("rust",(p,front-1.53,12.4),(2.42,1.78,15))
        d.block("soot",(p,front-2.45,12.4),(2.16,.11,14.7))
        for k,letter in enumerate("RADIO" if i<0 else "HOTEL"):
            lamp = "zinc" if k==2+i else ("fault_cyan" if i<0 else "fault_amber")
            d.sign(lamp,letter,(p,front-2.55,17.75-2.67*k),1.59)
        for k in range(6):
            d.block("rust" if k in (0,4) else "fault_warm",
                    (p+i*1.12,front-2.56,6.36+k*2.47),(.082,.085,2.15))
        for z in (6,12,18):
            d.beam("steel",(u,front-.9,z+1),(p,front-1.38,z),.29)
        for dx in (-.95,.95):
            d.beam("rust",(p+dx,front-1.27,.1),(p+dx,front-1.63,5),.24)
        _drift(d,p,front-1.48,5.6,i)
    for i in range(8):
        z = 6+i*7.5
        u = a*.41*(-1)**i
        d.beam("steel",(x+u,front-.88,z),(x-u,front-.88,z+7.5),.36)
    # Faded public bulletins and empty gaps in the sign racks.
    for z, mat, letters, label, size in (
            (6,"ink","fault_amber","TIMES SQ",1.72),(13,"oxblood","fault_warm","EVACUATE",1.61),
            (24,"painted","fault_cyan","WATER",2.52),(42,"dark","brass","NO SIGNAL",1.68),
            (57,"ink","paper","MIDTOWN",1.8)):
        d.block(mat,(x,front-1.6,z),(a*.95,1.14,6.5))
        d.sign(letters,label,(x,front-2.25,z),size)
        d.block("rust",(x,front-2.18,z-3.1),(a,1.04,.3))
        # Dead scan lines, exposed bezel and isolated neon sections. Keep
        # the central text in front of the torn poster and soot patches.
        c,e = (x-a*.47,front-2.17),(x+a*.47,front-2.17)
        for k in range(9):
            start = r.uniform(.03,.83)
            low = z+r.uniform(-2.6,2.65)
            _panel(d,r.choice(("soot","fissure","grease")),c,e,low,low+r.uniform(.04,.16),
                   start,start+r.uniform(.04,.14),.017+.003*k)
        for side in (-1,1):
            p = x+side*a*.451
            d.block("rust",(p,front-2.27,z),(.22,.23,6.42))
            for k in range(4):
                d.block(letters if r.random()<.55 else "grease",
                        (p-side*.39,front-2.36,z-1.97+k*1.35),(.12,.11,1.21))
            for k in range(3):
                d.block("rust" if k==1 and side<0 else letters,
                        (x+side*(1.59+3*k),front-2.33,z+2.74),(2.73,.16,.11))
        t = r.uniform(.08,.86)
        _scar(d,"soot",c,e,.052,[(t,t+.007,z-2.56),(t+.018,t+.052,z+1.4),
                                 (t-.052,t+.083,z+3.25)])
    d.block("steel",(x,front-1.5,33),(a*.73,1.2,5.47),rot=(0,13,0))
    for i in range(27):
        lamp = ("warm","fault_amber","fault_warm","soot","rust","warm")[i%6]
        d.block(lamp,(x+a*(i-13)/28,front-2.78,3.05),(.22,.19,.19))
    for start,end,height,slack in ((-10,2,10.1,1.57),(1.6,11,21,2.76),(-8,7,38.8,4.1)):
        cable = [(x+start+(end-start)*k/8,front-2.81,height-slack*k*(8-k)/16) for k in range(9)]
        for a0,b0 in zip(cable,cable[1:]):
            d.beam("rubber",a0,b0,.073)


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
    elif kind in ("empire","chrysler","wtc","flatiron"):
        import ny_landmarks
        ny_landmarks.build(d,rng,district,x,y,w,h,kind)
    elif kind == "times":
        _times(d,rng,x,y,w,h)
    else:
        raise ValueError(f"Unknown New York parcel {kind!r}")
