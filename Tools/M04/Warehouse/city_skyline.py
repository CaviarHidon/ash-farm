"""Relief work on five Manhattan landmarks, in the original survey frames.

Mounts come from ny_landmark_detail, ny_landmark_exteriors and ny_services.
The separate detail layer never needs to cover a doorway or supply new glass.
"""
from math import atan2, cos, degrees, pi, sin, tau

import ny_access
from ny_landmarks import _rect, _wall
from ny_service_detail import _Set


def _relief(m, mat, rim, ridge):
    """Facets of a raised stone carving or folded metal stamping, facing south."""
    ring = list(rim)
    if sum(a[0]*b[2]-b[0]*a[2] for a,b in zip(ring,ring[1:]+ring[:1])) < 0:
        ring.reverse()
    n = len(ring)
    m.surface(mat,ring+[ridge],[(i,(i+1)%n,n) for i in range(n)])


def _moulding(m, mat, sections, sides=24, x=0, z=0):
    """Turn an inside-to-outside section around the dial's horizontal axle."""
    points = [(x+r*cos(i*tau/sides),y,z+r*sin(i*tau/sides))
              for r,y in sections for i in range(sides)]
    m.surface(mat,points,[(i,i+sides,j+sides,j) for k in range(len(sections)-1)
                          for u in range(sides) for i,j in
                          [(k*sides+u,k*sides+(u+1)%sides)]])


def _carve(m, mat, sections, sides=12):
    """Horizontal oval sections, from the underside of a carving to its crown."""
    points = [(x+w*cos(i*tau/sides),y+d*sin(i*tau/sides),z)
              for x,y,z,w,d in sections for i in range(sides)]
    n = len(points)
    faces = [tuple(reversed(range(sides))),tuple(range(n-sides,n))]
    for k in range(len(sections)-1):
        for i in range(sides):
            a,b = k*sides+i,k*sides+(i+1)%sides
            faces.append((a,b,b+sides,a+sides))
    m.surface(mat,points,faces)


def _empire(city, x, y):
    # Lower wings of the Fifth Avenue entrance, after the July 1931 Pencil
    # Points elevation. Both birds turn towards the grille. Stop below the
    # 10.066 m sill, and leave the central gilt sunburst in its own recess.
    for s,name in ((-1,"SkyEagleWest"),(1,"SkyEagleEast")):
        m = city.model(name)
        for i in range(3):
            m.block("concrete",(.13*s*i,.035+.065*i,.04-i*.17),
                    (.84-i*.13,.69-.14*i,.18),bevel=.034)
        _carve(m,"ceramic",[(0,-.074,.11,.18,.19),(0,-.23,.42,.31,.31),
                              (0,-.16,.83,.38,.47),(0,-.08,1.11,.25,.32)])
        _carve(m,"white",[(0,-.24,.87,.193,.23),(-.04*s,-.332,1.1,.241,.247),
                           (-.098*s,-.35,1.28,.208,.21),(-.131*s,-.387,1.35,.133,.111)])
        _carve(m,"ceramic",[(-.394*s,-.525,.898,.019,.036),(-.318*s,-.515,1.064,.156,.117),
                             (-.209*s,-.47,1.179,.163,.108)],8)
        m.tube("concrete_dark",(-.128*s,-.51,1.208),(-.128*s,-.592,1.208),.051,8)
        m.beam("white",(.056*s,-.523,1.305),(-.271*s,-.584,1.21),.086,.062)
        for t in (-1,1):
            _carve(m,"ceramic",[(.421*t,-.137,.113,.091,.134),(.349*t,-.17,.51,.16,.195),
                                 (.314*t,-.14,.968,.209,.237),(.448*t,-.11,1.243,.071,.121)],8)
            for i in range(3):
                # The folded wings sit against the stepped portal, with the
                # last pinions longer and farther back than the primaries.
                a,b = t*(.14+.119*i),t*(.274+.12*i)
                v = -.396+.093*i
                _relief(m,"ceramic" if i%2 else "white",
                        [(a,v,.44),(a,v,.956),(b,v+.05,1.213+.048*i),
                         (b,v+.053,.295-.094*i)],((a+b)*.5,v-.145,.82))
                u = t*(.094+i*.071)
                m.beam("ceramic",(u,-.214,.268),(u,-.38,.082),.062)
        for i in (-1,0,1):
            # Follow the breast contour so the ribs read continuously
            # instead of flashing in and out of the underlying facets.
            m.beam("concrete",(.095*i,-.551+.025*abs(i),.433),
                   (.106*i,-.635+.034*abs(i),.817),.051)
        city.place(name,(x+s*3.385,y-.83,8.634),reach=94)

    # Folded aluminium spandrels, one unit per intact bay on the podium.
    # Cast sills project farther than the metal and cap the upper edges.
    m = city.model("SkySpandrel")
    m.block("steel",(0,-.14,0),(.884,.133,.343))
    for i in range(-3,4):
        u = .12*i
        h = .154-.017*abs(i)
        _relief(m,"zinc",[(u-.055,-.205,-.15),(u+.055,-.205,-.15),
                           (u+.055,-.205,h-.048),(u,-.205,h),(u-.055,-.205,h-.048)],
                (u,-.291,-.007))
    for i in range(-11,12):
        u = 30*i/23
        if abs(u)>4.65:
            for j in range(4):
                city.place("SkySpandrel",(x+u,y,5.224+2.25*j),reach=65)


def _lion(m):
    # A small cast lion with separate cheek tufts, brow, muzzle and mane.
    m.tube("concrete",(0,.277,0),(0,-.048,0),.416,16)
    _moulding(m,"ceramic",[(.283,-.044),(.36,-.118),(.402,-.031)],16)
    for i in range(16):
        a = i*pi/8
        def curl(r,t,v):
            return r*sin(a+t),v,r*cos(a+t)
        _relief(m,"paper" if i%3 else "ceramic",
                [curl(.19,-.22,-.124),curl(.329,-.18,-.103),
                 curl(.451,.068,-.032),curl(.298,.239,-.129),curl(.17,.189,-.119)],
                curl(.318,-.035,-.239))
    _carve(m,"ceramic",[(0,-.174,-.236,.11,.098),(0,-.189,-.103,.217,.133),
                         (0,-.17,.134,.225,.16),(0,-.163,.261,.124,.114)])
    for s in (-1,1):
        _carve(m,"paper",[(.083*s,-.30,-.162,.061,.044),
                           (.079*s,-.326,-.098,.095,.091),(.072*s,-.305,-.029,.065,.057)],8)
        m.tube("concrete_dark",(.104*s,-.27,.041),(.104*s,-.325,.041),.035,8)
        m.beam("paper",(.031*s,-.321,.066),(.191*s,-.26,.146),.073,.063)
        _relief(m,"ceramic",[(.09*s,-.19,.173),(.239*s,-.16,.288),
                              (.205*s,-.18,.095)],(.189*s,-.24,.183))
    _carve(m,"concrete",[(0,-.4,-.086,.021,.018),(0,-.387,-.039,.081,.062),
                          (0,-.336,.069,.049,.054)],8)
    m.beam("concrete_dark",(-.087,-.338,-.171),(.087,-.338,-.171),.043,.031)
    _moulding(m,"ceramic",[(.079,-.301),(.084,-.382),(.12,-.356),(.119,-.298)],14,z=-.255)


def _rosette(m):
    m.tube("concrete",(0,.27,0),(0,-.036,0),.416,16)
    _moulding(m,"paper",[(.334,-.031),(.379,-.082),(.412,-.044)],16)
    for i in range(10):
        a = i*tau/10
        def leaf(r,t,v):
            return r*sin(a+t),v,r*cos(a+t)
        _relief(m,"ceramic",[leaf(.055,0,-.05),leaf(.204,.295,-.042),
                              leaf(.334,0,-.047),leaf(.204,-.295,-.042)],
                leaf(.22,0,-.173))
    m.tube("paper",(0,-.035,0),(0,-.174,0),.089,10)


def _flatiron(city, x, y):
    # Alternating lion heads and flower bosses below the upper arcade and
    # at the lower belt course. Follow both converging fronts around the prow.
    _lion(city.model("SkyLion"))
    _rosette(city.model("SkyRosette"))
    ring = [(x+2.43*sin(i*pi/12),y-6.84-2.43*cos(i*pi/12))
            for i in range(-4,5)]+[(x+11.68,y+10.82),(x-11.68,y+10.82)]
    for i in (0,2,4,6,8,10):
        a,b = ring[i],ring[(i+(2 if i<8 else 1))%len(ring)]
        p,w = _wall(a,b)
        yaw = degrees(atan2(b[1]-a[1],b[0]-a[0]))
        n = max(1,round(w/1.48))
        for j in range(n):
            name = "SkyLion" if (j+i//2)%2 else "SkyRosette"
            for h in (11.524,43.536):
                city.place(name,p(w*(j+.5)/n,h,.735 if i<8 else .615),yaw,reach=79)
    # The original radial lights end at 1.101 m, inside the inner rebate.
    m = city.model("SkyOculus")
    for r in (1.178,1.563):
        _moulding(m,"concrete",[(r-.052,.036),(r-.039,-.034),
                                 (r,-.069),(r+.041,-.036),(r+.052,.036)],48)
    for i in range(24):
        def pt(t,r,v):
            a = (i+.5+t)*tau/24
            return r*cos(a),v,r*sin(a)
        _relief(m,"ceramic" if i%3 else "concrete",[pt(-.387,1.39,.01),
                pt(0,1.484,.01),pt(.387,1.39,.01),pt(0,1.247,.01)],pt(0,1.37,-.099))
    city.place("SkyOculus",(x,y-9.81,7.39),reach=76)


def _chrysler(city, x, y):
    # The racing-car frieze in ny_landmark_exteriors has flat disc centres.
    # Fit dished steel hubcaps and a raised hood and windshield to that relief.
    m = city.model("SkyMotor")
    for u in (-1.16,1.18):
        _moulding(m,"steel",[(.297,-.046),(.337,-.138),(.444,-.106),
                              (.471,-.019),(.467,.041)],20,u)
        _moulding(m,"face_zinc",[(.013,-.235),(.179,-.214),(.23,-.157),
                                  (.257,-.131),(.328,-.154),(.349,-.112)],20,u)
        m.tube("steel",(u,-.184,0),(u,-.245,0),.103,10)
        for k in range(6):
            a = k*tau/6
            def bolt(v):
                return u+.149*cos(a),v,.149*sin(a)
            m.tube("white",bolt(-.209),bolt(-.241),.026,6)
    _relief(m,"steel",[(-1.068,.004,.562),(-.889,.004,.961),(-.246,.004,.961),
                        (.227,.004,.589)],(-.485,-.079,.689))
    for u in (-.81,-.354):
        m.beam("zinc",(u-.036,-.059,.553),(u+.041,-.041,.981),.043)
    m.beam("face_zinc",(-1.28,-.046,.538),(.395,-.046,.549),.121,.075)
    _relief(m,"steel",[(.345,.01,.529),(1.795,.01,.437),(1.634,.01,.059),
                        (.271,.01,.096)],(.711,-.088,.329))
    for j in range(7):
        u = .45+.107*j
        m.beam("zinc",(u,-.042,.432),(u-.067,-.046,.196),.044,.107)
    podium = _rect(x,y,20,16.5)
    for j,a in enumerate(podium):
        p,w = _wall(a,podium[(j+1)%4])
        n = 4 if w>18 else 3
        for i in range(n):
            city.place("SkyMotor",p(w*(i+.5)/n,39.33,.49),90*j,reach=103)

    # Nirosta folds between the seven tiers of triangular lights. The crown
    # contracts in both axes at each step. Follow its actual elliptic chords
    # rather than drawing a smooth semicircle across the angular glazing.
    m = city.model("SkyPressings")
    for k in range(7):
        r = 6.95-.76*k
        n = 13-k
        def pt(i,t,d):
            a = i*pi/n
            return r*t*cos(a),-r-d,4.73*k+1.29*r*t*sin(a)
        for i in range(n):
            # Keep even the lowest flashing off the uppermost office windows.
            if k or 0<i<n-1:
                rim = [pt(j,t,d) for j in (i,i+1) for t,d in
                       ((.946,.086),(.978,.211),(1.009,.157),(1.005,-.129))]
                m.surface("face_zinc",rim,[(u,u+1,u+5,u+4) for u in range(3)])
            if i==0:
                continue
            # A tapered central fold gives each stamped ray a highlight from
            # either side. The joint stops short of the triangular pane tip.
            low = max(.109,.62/(1.29*r*sin(i*pi/n))) if not k else .109
            _relief(m,"zinc" if i%2 else "steel",
                    [pt(i,low,.061),pt(i-.31,.444,.042),pt(i,.488,.071),
                     pt(i+.31,.444,.042)],pt(i,.392,.229))
            m.beam("white",pt(i,.468,.116),pt(i,.985,.117),.049,.063)
            for q in (.538,.858):
                m.tube("steel",pt(i,q,.119),pt(i,q,.186),.046,6)
    for j in range(4):
        city.place("SkyPressings",(x,y,103),90*j,reach=174)


def _trade(city, x, y):
    # One WTC has three communications decks supported by a braced ring.
    # Keep the existing railings, dishes, stays and mast as the primary steel.
    m = city.model("SkyComms")
    for j,(r,upper) in enumerate(((5.53,4.76),(4.76,3.92))):
        a = pi/12
        def p(angle,radius,h):
            return radius*sin(angle),-radius*cos(angle),2*j+h
        lo,hi = p(-a,r-.47,.33),p(-a,upper-.13,2.08)
        m.beam("face_zinc",lo,hi,.158)
        m.beam("steel",lo,p(a,upper-.13,2.08),.114)
        m.beam("steel",p(a,r-.47,.33),hi,.114)
        m.beam("dark",hi,p(a,upper-.13,2.08),.16,.302)
        # Dish feeds run under the ring between deck-edge connection boxes.
        m.tube("zinc",p(-a,upper-.09,1.796),p(a,upper-.09,1.796),.048)
        m.block("steel",p(-a,upper-.09,1.786),(.351,.306,.337),rot=(0,0,-15))
    for i in range(12):
        city.place("SkyComms",(x,y,138),i*30,reach=150)

    # Six lattice sectors per broadcast mast section. Match each change
    # of diameter and the pipe collars already present on the taper.
    m = city.model("SkyLattice")
    for u,h,t in ((-.5,0,3.7),(-.5,0,1.85),(.5,1.85,3.7)):
        m.beam("face_zinc",(u,-.866,h),(u if t-h>2 else -u,-.866,t),.087)
    for h in (.137,1.85,3.612):
        m.block("steel",(0,-.87,h),(1.13,.126,.127))
    m.beam("steel",(0,-.87,3.612),(0,-.657,3.612),.156)
    m = city.model("SkyDipoles")
    for h in (.52,2.81):
        m.block("steel",(0,-.959,h),(.861,.47,.126))
    for u in (-.259,.259):
        m.block("white",(u,-1.171,1.688),(.291,.179,2.86),bevel=.052)
        m.tube("dark",(u,-1.102,.301),(u,-1.002,.095),.047)
    for bottom,top,r in ((138,151,1.07),(151,161,.74),(161,173,.49)):
        radius = r*1.33
        step = (top-bottom)/3
        for i in range(3):
            if bottom==138 and i<2:
                continue
            for j in range(6):
                base = (x,y,bottom+step*i)
                scale = (radius,radius,step/3.7)
                city.place("SkyLattice",base,60*j,scale,reach=175)
                if (j+i)%2==0 and bottom<161:
                    city.place("SkyDipoles",base,60*j,scale,reach=175)


def _clock(m):
    # The existing hands sweep in front of the opal face. Place the lead
    # lines and numerals behind them, without hiding the original hour ticks.
    def dial(a,u,r,y):
        return u*cos(a)+r*sin(a),y,r*cos(a)-u*sin(a)
    def stroke(a,l,b,r,t,width,v=-.012):
        points = [dial(a,u,h,v) for u,h in
                  ((l-width,b),(l+width,b),(r+width,t),(r-width,t))]
        m.surface("ink",points,[(0,1,2,3)])
    # Clockmakers' four is IIII on the 42nd Street face.
    for i,number in enumerate(("XII","I","II","III","IIII","V","VI","VII","VIII","IX","X","XI")):
        a = i*tau/12
        widths = [.102 if c=="I" else .177 for c in number]
        left = -sum(widths)/2
        for c,w in zip(number,widths):
            u = left+w/2
            if c=="I":
                stroke(a,u,.963,u,1.331,.025)
            else:
                f = .059 if c=="X" else 0
                stroke(a,u+f,.963,u-.059,1.331,.024)
                stroke(a,u-f,.963,u+.059,1.331,.014,-.015)
            left += w
        for r in (.957,1.327):
            stroke(a,0,r,0,r+.014,.5*sum(widths))
        for j in range(1,5):
            stroke(a+j*tau/60,0,1.593,0,1.695,.014)
        # Radial joints in the centre of the dial and a ring of bronze studs.
        angle = a+pi/12
        stroke(angle,0,.228,0,1.394,.009)
        m.tube("brass",dial(angle,0,1.963,.038),dial(angle,0,1.963,-.069),.059,8)
        rim = [dial(a,u,r,-.005) for u,r in ((0,.205),(.126,.587),(0,.837),(-.126,.587))]
        _relief(m,"canvas" if i%2 else "white",rim,dial(a,0,.598,-.018))
    for r in (.231,.884,1.406,1.731):
        _moulding(m,"steel",[(r-.014,.012),(r-.013,-.023),(r+.014,-.023),(r+.014,.012)],48)
    _moulding(m,"brass",[(1.738,.034),(1.753,-.067),(1.824,-.087),(1.881,-.047),
                          (1.909,.013),(2.003,.013),(2.063,-.048),(2.092,.021)],48)
    _moulding(m,"ceramic",[(2.018,.068),(2.084,-.013),(2.162,-.02),
                            (2.218,.079),(2.218,.72)],36)
    # Twelve projecting stone keys and a wider seat bedded in the architrave.
    for i in range(12):
        a = i*tau/12
        rim = [dial(a,u,r,-.013) for u,r in
               ((-.114,2.078),(.114,2.078),(.181,2.248),(-.181,2.248))]
        _relief(m,"concrete",rim,dial(a,0,2.142,-.131))
    m.block("concrete",(0,.263,-2.248),(1.338,1.22,.224),bevel=.044)


def _column(m):
    # Continuous concave flutes between the two existing bronze collars.
    count = 20
    contour = [(0,.635),(.127,.635),(.279,.603),(.562,.593),(.854,.605)]
    line = [(r*sin((i+t)*tau/count),-r*cos((i+t)*tau/count))
            for i in range(count) for t,r in contour]
    n = len(line)
    m.surface("ceramic",[(x,y,z) for z in (1.255,9.251) for x,y in line],
              [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    for z,r,h in ((1.277,.675,.086),(1.392,.659,.069),(8.419,.665,.097),
                  (9.187,.759,.061),(9.607,.813,.097)):
        m.tube("concrete",(0,0,z),(0,0,z+h),r,20)
    for j in range(12):
        a = j*tau/12
        def leaf(t,r,z):
            return r*sin(a+t),-r*cos(a+t),z
        _relief(m,"concrete" if j%2 else "ceramic",
                [leaf(0,.612,8.434),leaf(-.242,.623,8.906),leaf(-.21,.712,9.087),
                 leaf(0,.827,9.216),leaf(.21,.712,9.087),leaf(.242,.623,8.906)],
                leaf(0,.782,9.021))


def _capital(m):
    # Turn the corner of the square abacus with paired carved volutes.
    m.block("ceramic",(0,-.826,.357),(1.805,.188,.124),bevel=.037)
    m.block("ceramic",(0,-.826,-.371),(1.703,.117,.105))
    for s in (-1,1):
        u = .572*s
        m.tube("concrete_dark",(u,-.813,.033),(u,-.897,.033),.252,16)
        _moulding(m,"white",[(.193,-.892),(.225,-.996),(.263,-.93),(.27,-.815)],16,u,.033)
        def spiral(k):
            a = k*pi/6
            r = .032+.009*k
            return u+s*r*cos(a),-.909,.033+r*sin(a)
        for i in range(18):
            m.beam("ceramic",spiral(i),spiral(i+1),.068,.056)
        m.beam("ceramic",spiral(18),(.18*s,-.897,.234),.086)
    for j in range(-2,3):
        u = .109*j
        z = .271-.048*j*j
        _relief(m,"ceramic",[(0,-.819,-.323),(u-.058,-.819,z-.096),
                              (u,-.857,z),(u+.058,-.819,z-.096)],(.74*u,-.98,z-.153))


def _terminal(city, p):
    _clock(city.model("SkyClock"))
    _column(city.model("SkyFlutes"))
    _capital(city.model("SkyVolutes"))
    city.place("SkyClock",p.at(0,-8.76,14.36),scale=p.s,reach=114)
    for x in (-7.5,-4.5,-2.15,2.15,7.5):  # The sixth column is a 2.4 m stump.
        city.place("SkyFlutes",p.at(x,-8,0),scale=p.s,reach=85)
        for yaw in range(0,360,90):
            city.place("SkyVolutes",p.at(x,-8,10.1),yaw,p.s,reach=85)


def build(city):
    for name,path in ny_access.entrances()[0].items():
        kind = name.split()[-1]
        x,y,z = path[-2]
        if kind=="empire":
            _empire(city,x,y)
        elif kind=="chrysler":
            _chrysler(city,x,y+9.5)
        elif kind=="wtc":
            _trade(city,x,y+9.65)
        elif kind=="flatiron":
            _flatiron(city,x,y+8.055)
        elif kind=="station" and 150<x<380 and 420<y<750:
            _terminal(city,_Set(None,kind,x,y,z))
