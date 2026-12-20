"""Fittings for both grounded airports, in ny_services._airport's lot space.

The compressed east-west game strips keep their existing tarmac, threshold
bars and centre stripes. The identifiers recall JFK's 13R/31L and LaGuardia's
13/31 on the FAA field diagrams. Lighting and marking references are AIM
2-1 and 2-3. Lamps are static lenses, some failed, not live guidance.
"""
from math import atan2, cos, degrees, radians, sin, tau
from random import Random

import ny_plan as plan
from ny_services import _Lot


SIDES = (-1,1)
RUNWAY, RAMP, EXIT = .111, .10, .085


def _paint(m, mat, x, y, w, depth, h=.01):
    m.strip(mat,(x,y-depth*.5,h),(x,y+depth*.5,h),w)


def _curve(m, mat, points, width, h):
    # Continuous bevel-free ribbon along a sequence of planar tangents.
    ring = []
    for i,(x,y) in enumerate(points):
        a,b = points[max(0,i-1)],points[min(len(points)-1,i+1)]
        u,v = b[0]-a[0],b[1]-a[1]
        if i==0 and abs(u)<.25*abs(v):
            u=0  # Butt squarely against the intact taxiway stripe.
        d = width*.5/(u*u+v*v)**.5
        ring.extend(((x+v*d,y-u*d,h),(x-v*d,y+u*d,h)))
    m.surface(mat,ring,[(i,i+2,i+3,i+1) for i in range(0,len(ring)-2,2)])


def _markings(city):
    # Stencil sections read from the threshold towards the centre of the
    # runway. Their longitudinal extent stays below the 4.65 m paint gap.
    for mark in ("13","31","R","L"):
        m = city.model("StripCode"+mark)
        for i,ch in enumerate(mark):
            x = (i-(len(mark)-1)/2)*2.839
            if ch=="1":
                _paint(m,"white",x+.183,0,.548,3.774)
                m.strip("white",(x-.791,.787,.011),(x+.023,1.707,.011),.477)
            if ch=="3":
                _paint(m,"white",x-.17,1.634,1.668,.506)
                _paint(m,"white",x-.17,-1.634,1.668,.506)
                _paint(m,"white",x+.014,-.014,1.228,.457)
                for s in SIDES:
                    _paint(m,"white",x+.79,.981*s,.537,1.674,.012)
            if ch=="L":
                _paint(m,"white",x-.728,0,.546,3.454)
                _paint(m,"white",x+.3,-1.479,1.473,.496)
            if ch=="R":
                _paint(m,"white",x-.752,0,.544,3.451)
                _paint(m,"white",x+.176,1.493,1.267,.465)
                _paint(m,"white",x+.192,.103,1.242,.461)
                _paint(m,"white",x+.684,.791,.517,1.331,.012)
                m.strip("white",(x+.018,-.145,.01),(x+.938,-1.614,.01),.552)

    m = city.model("StripTouchdown")
    for side in SIDES:
        # Distinguish the aiming point from paired touchdown bars. Keep the
        # shoulders of each partially erased marking visibly uneven.
        for dy in (-.36,.36):
            _paint(m,"white",0,side*6.941+dy,5.462,.411)
        for i in range(9):
            length = 7.381-.341*((i*7)%5)*.159
            if i==2 and side>0:
                length -= .86
            _paint(m,"white",12.913,side*6.941+(i-4)*.224,length,.224)

    # Pressed black rubber is concentrated in two landing zones. Eroded
    # tails break up the contact patch instead of darkening an entire lane.
    for key,seed in (("StripScuffA",41),("StripScuffB",75)):
        m = city.model(key)
        r = Random(seed)
        for track in (-3.562,-2.076,2.076,3.562):
            for j in range(6):
                y = track+(j-2.5)*.126+r.uniform(-.03,.03)
                start = r.uniform(-13,-3)
                for i in range(4):
                    stop = min(14,start+r.uniform(.29,6.759))
                    if stop-start<.092:
                        break
                    z = .005+j*.0006
                    off = .179*sin(start*.146)
                    width = r.uniform(.027,.14)
                    u = y+.179*sin(stop*.146)
                    m.surface("soot" if j%3 else "basalt",[
                        (start,y+off-width*.14,z),(stop,u-width*.39,z),
                        (stop,u+width*.61,z),(start,y+off+width*.21,z)],[(0,1,2,3)])
                    start = stop+r.uniform(.046,1.467)

    m = city.model("StripPatch")
    m.surface("basalt",[(-2.3,-.693,.004),(1.814,-.724,.004),
                        (2.217,.139,.004),(1.955,.71,.004),(-1.844,.743,.004)],
              [(0,1,2,3,4)])
    _curve(m,"fissure",[(-2.474,-.411),(-1.928,-.366),(-1.241,.068),
                         (-.716,-.075),(-.248,.292),(.343,.263),(.951,.828)],.056,.009)
    _curve(m,"fissure",[(-.692,-.07),(-.178,-.339),(.103,-.418),(.41,-.973)],.026,.01)
    for i in range(4):
        _paint(m,"soot",1.812-i*.639,-.554,.374,.037)


def _turnoffs(city):
    # Existing yellow centrelines end at Y=-23 and -6. Complete each at
    # both ends. The curve reaches the runway between the 44 and 55 bars.
    for label,s in (("West",-1),("East",1)):
        m = city.model("TaxiCurve"+label)
        arc=[]
        for j in range(25):
            t = j/24
            x = 64-14.654*t*t*(3-2*t)
            y = -23-9*t*(2-t)
            arc.append((s*x,y))
        _curve(m,"old_paint",arc,.211,RUNWAY+.011)
        arc=[]
        for i in range(13):
            t = tau*i/48
            arc.append((s*(62.011+1.989*cos(t)),-6+1.989*sin(t)))
        _curve(m,"old_paint",arc,.211,RAMP+.011)
        for d in SIDES:
            for x in (5.371,5.668):
                _paint(m,"old_paint",s*64+d*x,-14.492,.126,8.687,EXIT+.009)
            for i in range(4):
                _paint(m,"old_paint",s*64+d*.431,-13.007+.759*i,.113,.447,EXIT+.011)

    m = city.model("TaxiHold")
    for d in SIDES:
        for j in range(2):
            _paint(m,"yellow",d*2.767,.155+j*.306,5.074,.154)
            for i in range(5):
                _paint(m,"yellow",d*(.783+i*1.031),-.155-j*.306,.64,.154)

    # Apron motor road follows the parked tow train on its actual towbar
    # axis. Both edges taper out before the broken airframe and front steps.
    m = city.model("ApronRoad")
    _paint(m,"old_paint",0,0,1,.143)
    for s in SIDES:
        for i in range(2):
            _paint(m,"white",(i-.5)*.5,s*1.91,.316,.119)
    m = city.model("ApronLead")
    for a,b in ((.1,1.841),(1.983,3.097)):
        _curve(m,"old_paint",[(0,a),(0,b)],.174,.013)
    _paint(m,"old_paint",0,3.211,2.214,.188)
    for s in SIDES:
        _paint(m,"old_paint",s*.933,2.692,.192,.797)

    m = city.model("ApronBay")
    for d in SIDES:
        _paint(m,"old_paint",d*3.055,0,.118,3.891)
        _paint(m,"old_paint",0,d*1.981,6.209,.129)
        for j in range(3):
            m.strip("old_paint",(d*(2.162+j*.276),-1.865,.01),
                    (d*(1.902+j*.276),-1.371,.01),.125)
            m.strip("old_paint",(d*(2.162+j*.276),1.865,.01),
                    (d*(1.902+j*.276),1.371,.01),.125)
    # Clear hatch marks bounded by the two sides of the pedestrian walk.
    m = city.model("ApronWalk")
    for s in SIDES:
        _paint(m,"white",s*1.751,0,.112,15.984)
    for i in range(8):
        _paint(m,"white",0,-7.493+i*.517,3.041,.193)


def _lamps(city):
    # A shallow two-faced fixture below the level of the old paint. Outer
    # lens is teal in the station palette. Inward end-of-strip lens is red.
    for failed in (False,True):
        m = city.model("StripThresholdOff" if failed else "StripThreshold")
        m.tube("dark",(0,0,-.006),(0,0,.014),.287,12)
        m.tube("face_zinc",(0,0,.013),(0,0,.021),.253,12)
        m.block("dark",(0,0,.024),(.163,.319,.017))
        for d,mat in ((-1,"aether"),(1,"sunset")):
            m.block("ink" if failed else mat,(d*.084,0,.026),(.047,.236,.013))
        for x in (-.141,.141):
            for y in (-.154,.154):
                m.tube("face_steel",(x,y,.018),(x,y,.026),.022,6)

    m = city.model("StripLens")
    # Fit the surviving hood and collar of city_gridworks.AirEdge exactly.
    for s in SIDES:
        m.block("warm",(s*.085,0,.386),(.031,.071,.079))

    m = city.model("TaxiBlue")
    m.tube("dark",(0,0,-.012),(0,0,.048),.194,10)
    m.tube("old_paint",(0,0,0),(0,0,.244),.072)
    m.tube("face_zinc",(0,0,.198),(0,0,.262),.121)
    m.tube("painted",(0,0,.24),(0,0,.42),.103,10)
    m.tube("aether",(0,0,.312),(0,0,.356),.108,10)
    m.tube("dark",(0,0,.416),(0,0,.457),.108,10)
    for s in SIDES:
        m.tube("face_zinc",(s*.143,0,.037),(s*.143,0,.074),.026,6)

    # Low hinged PAPI boxes at the left edge for each approach. Some have
    # lost a lens or have both bulbs dark since the airfields were closed.
    for suffix,glass in (("Red","sunset"),("White","warm"),("Off","ink")):
        m = city.model("StripGlide"+suffix)
        m.block("face_concrete",(0,0,.056),(.981,1.233,.128),bevel=.021)
        for x,y in ((.288,0),(-.274,-.36),(-.274,.36)):
            m.tube("face_steel",(x,y,.108),(x,y,.18),.107)
            m.tube("face_zinc",(x,y,.154),(x,y,.591),.053)
            m.tube("rust",(x,y,.278),(x,y,.349),.081)
        m.block("old_paint",(0,0,.731),(.854,.987,.39),bevel=.034)
        m.block("face_zinc",(0,0,.954),(.968,1.048,.071),bevel=.016)
        m.block("dark",(-.441,0,.749),(.109,.918,.328))
        for d in SIDES:
            y = d*.227
            m.tube("face_steel",(-.469,y,.753),(-.543,y,.753),.153,10)
            m.tube("ink",(-.541,y,.753),(-.556,y,.753),.128,10)
            m.tube(glass,(-.551,y,.753),(-.565,y,.753),.085,12)
            for i in range(4):
                m.block("dark",(.263,d*.499,.644+i*.054),(.177,.021,.018))
        m.tube("rubber",(.193,-.211,.098),(.193,-.211,.554),.037)

    m = city.model("TaxiGuard")
    m.block("face_concrete",(0,0,.067),(1.034,.64,.152),bevel=.029)
    m.tube("old_paint",(0,0,.142),(0,0,.792),.085)
    m.tube("face_steel",(0,0,.135),(0,0,.21),.137)
    m.block("old_paint",(0,0,1.023),(.901,.308,.521),bevel=.041)
    for x in (-.212,.212):
        m.tube("dark",(x,0,1.012),(x,-.254,1.012),.186,12)
        m.tube("amber_arc" if x<0 else "brass",(x,-.242,1.012),(x,-.266,1.012),.119,12)
        m.block("face_steel",(x,-.257,1.193),(.366,.219,.032))


def _signs(city):
    # Taxiing towards the runway faces south. The eastern threshold is
    # therefore at left on each mandatory panel. Reverse carries a boundary
    # symbol for vehicles returning to the apron.
    for prefix,message in (("A","31L - 13R"),("B","31 - 13")):
        for number in ("1","2"):
            key = prefix+number
            m = city.model("TaxiSign"+key)
            m.block("face_concrete",(0,0,.066),(4.101,.748,.154),bevel=.036)
            for x in (-1.489,-.256,1.486):
                m.tube("face_steel",(x,0,.113),(x,0,.628),.084)
                m.tube("face_zinc",(x,0,.142),(x,0,.226),.134)
            m.block("dark",(0,0,.997),(3.837,.33,1.061),bevel=.052)
            m.block("old_paint",(-1.337,-.164,.99),(1.022,.045,.902))
            m.block("ink",(-1.337,-.191,.99),(.943,.019,.816))
            m.sign("old_paint",key,(-1.337,-.215,.999),.443)
            m.block("oxblood",(.543,-.171,.99),(2.584,.041,.902))
            m.sign("enamel",message,(.543,-.205,.999),.42)
            m.block("old_paint",(0,.163,.99),(3.65,.05,.918))
            for i in range(2):
                m.block("dark",(0,.197,.752+i*.157),(3.447,.041,.081))
                for j in range(-3,4):
                    m.block("dark",(j*.497,.197,1.079+i*.157),(.287,.041,.081))
            m.block("face_zinc",(0,0,1.549),(3.862,.414,.069))
            for x in (-1.874,-.788,1.874):
                for z in (.613,1.409):
                    m.tube("face_zinc",(x,-.159,z),(x,-.212,z),.023,6)


def _equipment(city):
    # Isolator boxes, tied conduits and a maintenance platform, all outside
    # the tug lane. The unlit floodlights face the apron, away from arrivals.
    m = city.model("ApronPole")
    m.block("face_concrete",(0,0,.186),(1.893,1.665,.396),bevel=.073)
    m.tube("face_steel",(0,0,.362),(0,0,.514),.643,10)
    m.tube("face_zinc",(0,0,.439),(0,0,12.582),.209,10)
    for i in range(8):
        a = tau*i/8
        x,y = cos(a),sin(a)
        m.tube("dark",(x*.547,y*.547,.506),(x*.547,y*.547,.609),.048,6)
        m.beam("face_steel",(x*.477,y*.477,.523),(x*.195,y*.195,1.116),.069,.096)
    for z in (2.477,4.899,7.312,9.596,11.731):
        m.tube("dark",(0,0,z-.081),(0,0,z+.081),.242,10)
        m.block("face_steel",(0,.246,z),(.515,.397,.082))
    for d in SIDES:
        m.tube("face_steel",(.229*d,.411,1.296),(.229*d,.411,12.16),.037)
        m.beam("face_steel",(0,0,9.622),(d*1.727,0,11.224),.109)
    for i in range(32):
        z = i*.308+1.477
        m.tube("face_zinc",(-.237,.411,z),(.237,.411,z),.029,6)
    m.block("tread",(0,.047,11.262),(3.914,1.253,.144))
    for i in range(-2,3):
        x = i*.793
        m.block("face_steel",(x,.641,11.831),(.05,.05,1.113))
    for z in (11.829,12.358):
        m.block("face_steel",(0,.641,z),(3.873,.046,.06))
    m.block("face_steel",(0,-.173,12.04),(3.812,.143,.191))
    for i in range(4):
        x = (i-1.5)*.959
        m.block("dark",(x,-.414,12.111),(.824,.373,.712),rot=(21,0,0),bevel=.041)
        m.block("zinc" if i!=2 else "grease",(x,-.61,12.036),(.701,.041,.576),
                rot=(21,0,0))
        for j in (-1,0,1):
            m.block("face_steel",(x+j*.184,-.638,12.025),(.022,.018,.62),
                    rot=(21,0,0))
    m.tube("dark",(0,0,12.566),(0,0,13.141),.082)
    m.tube("sunset",(0,0,13.119),(0,0,13.264),.083)
    m.block("dark",(0,-.36,1.821),(.661,.343,1.035),bevel=.021)
    m.block("face_steel",(0,-.551,1.821),(.601,.057,.997))
    m.block("old_paint",(0,-.594,1.973),(.343,.044,.259))
    for j in range(4):
        m.block("ink",(0,-.582,1.435+j*.056),(.398,.021,.021))
    for d in SIDES:
        m.tube("rust",(d*.128,-.394,.37),(d*.128,-.394,1.346),.046)

    m = city.model("StripWeather")
    # Stevenson screen, wind cups, direction vane and broken field radio.
    m.block("face_concrete",(0,0,.112),(2.314,1.413,.254),bevel=.048)
    m.tube("face_steel",(-.631,0,.213),(-.631,0,4.325),.075)
    m.tube("face_steel",(-.631,0,3.527),(.509,0,3.527),.047)
    m.beam("face_zinc",(-.631,0,2.731),(.271,0,3.527),.048)
    m.tube("dark",(.466,0,3.496),(.466,0,4.038),.061)
    for i in range(3):
        a = i*tau/3
        x,y = .466+.378*cos(a),.378*sin(a)
        m.tube("face_steel",(.466,0,4),(x,y,4),.02,6)
        m.tube("dark",(x+.077*sin(a),y-.077*cos(a),4),(x,y,4),.124,10)
        m.tube("face_zinc",(x,y,4),(x-.041*sin(a),y+.041*cos(a),4),.131,10)
    m.tube("face_steel",(-1.178,0,4.336),(-.104,0,4.336),.033)
    m.block("old_paint",(-1.087,0,4.382),(.371,.039,.269),rot=(0,22,0))
    m.tube("dark",(-.631,0,4.201),(-.631,0,4.468),.061)
    for s in SIDES:
        m.block("face_steel",(.474+s*.285,0,.655),(.088,.382,.867))
        m.beam("face_zinc",(-.626,0,1.727),(-.82,s*.577,.214),.058)
    m.block("dark",(.474,0,1.516),(.71,.611,.962))
    for i in range(12):
        m.block("white",(.474,0,1.048+.078*i),(.893,.809,.039))
    m.block("face_zinc",(.474,0,2.066),(1.007,.962,.108))
    m.block("dark",(-.628,-.151,1.071),(.461,.315,.671))
    m.block("old_paint",(-.628,-.316,1.27),(.275,.028,.094))
    m.tube("rubber",(-.645,-.187,.223),(-.645,-.187,.768),.026)


def _shell(m,sections,nose=False):
    """Continue the existing dodecagonal skin with short tapered courses."""
    def point(section,i):
        x,r,h = section
        a = tau*i/12
        return x,r*cos(a),h+r*sin(a)
    for j,(a,b) in enumerate(zip(sections,sections[1:])):
        for i in range(12):
            pts=[point(a,i),point(a,i+1),point(b,i+1),point(b,i)]
            window = nose and j==1 and i in (1,2,3,4)
            mat = "ink" if window else ("ceramic" if 0<=i<6 else "face_zinc")
            m.surface(mat,pts,[(3,2,1,0) if nose else (0,1,2,3)])
            m.tube("face_steel" if window else "zinc",pts[0],pts[1],.041 if window else .025,6)
            if window or (nose and j==1 and i==5):
                m.beam("face_zinc",pts[0],pts[3],.093)
                m.beam("face_steel",pts[2],pts[3],.061)
            elif i in (0,6):
                m.beam("painted",pts[0],pts[3],.078)
    x,r,h = sections[-1]
    m.tube("face_steel",(x-.035,0,h),(x+.035,0,h),r,12)


def _airframe(city):
    # Both fuselage sections and the stranded wing already exist. Leave the
    # crushed belly buried in the apron. Nose ends before the tug lane.
    m = city.model("WreckCockpit")
    _shell(m,[(.026,2.635,0),(-.442,2.437,-.143),
              (-1.509,1.604,-.573),(-1.997,.761,-.784)],True)
    m.tube("zinc",(-1.967,0,-.784),(-2.063,0,-.784),.638,12)
    m.tube("grease",(-2.023,0,-.784),(-2.082,0,-.784),.393,12)
    for i in range(12):
        a = i*tau/12
        y,z = .541*cos(a),.541*sin(a)-.784
        m.tube("face_steel",(-2.052,y,z),(-2.084,y,z),.024,6)
    for s in SIDES:
        m.beam("steel",(-1.449,.16*s,.985),(-1.115,1.081*s,1.001),.042)
        m.beam("rubber",(-1.248,.809*s,1.074),(-1.052,1.421*s,.921),.053)
        m.tube("face_steel",(-.824,2.088*s,-.28),(-1.334,2.208*s,-.293),.042,6)

    m = city.model("WreckWindow")
    # Dress the eight surviving plugs and fit the stripped port side.
    m.block("dark",(0,.118,0),(1.667,.341,.755),bevel=.027)
    m.block("dark",(0,-.081,0),(1.612,.132,.761),bevel=.045)
    for s in SIDES:
        m.block("face_zinc",(0,-.048,.401*s),(1.722,.223,.066))
        m.block("face_steel",(.845*s,-.051,0),(.077,.247,.782))
        for x in (-.762,0,.762):
            m.tube("dark",(x,-.151,.399*s),(x,-.185,.399*s),.017,6)
    m.block("face_steel",(0,-.118,0),(.059,.127,.73))
    m.block("painted",(0,.064,-.772),(2.517,.198,.173))

    m = city.model("WreckBulkhead")
    # At each fracture the backing disk is dark. A partially sheared deck,
    # seats and longitudinal stiffeners project into the gap, leaving daylight.
    m.tube("ink",(-.026,0,0),(.065,0,0),2.472,12)
    def polar(i,r,x):
        a = i*tau/12
        return (x,r*cos(a),r*sin(a))
    for i in range(12):
        m.beam("face_zinc",polar(i,2.427,.083),polar(i+1,2.427,.083),.137)
        if i in (2,6,7):
            continue
        length = .327+.128*(i%3)
        m.beam("rust",polar(i,2.38,.041),polar(i,2.427,length),.084)
        if i in (0,3,5,8,11):
            m.beam("face_zinc",polar(i,2.427,length),polar(i+.694,2.373,length+.123),.103)
        for j in range(2):
            m.tube("steel",polar(i+.154+.162*j,2.263,.047),
                   polar(i+.154+.162*j,2.263,.149),.026,6)
    m.block("face_steel",(.292,0,-.307),(.693,4.823,.161))
    m.block("dark",(.198,0,1.752),(.411,3.266,.189))
    for s in SIDES:
        m.block("canvas",(.235,s*1.297,1.534),(.512,.626,.371),bevel=.037)
        m.beam("face_zinc",(.314,s*1.851,-.38),(.314,s*1.137,-1.842),.098)
        m.block("rust",(.114,s*.761,-1.081),(.221,1.424,1.236))
        for z in (-.706,-1.399):
            m.block("face_steel",(.231,s*.761,z),(.068,1.488,.073))
        for y in (.748,1.512):
            y *= s
            m.block("face_steel",(.289,y,-.048),(.106,.456,.369))
            m.block("painted",(.371,y,.198),(.595,.647,.164),bevel=.038)
            m.block("dark",(.168,y,.581),(.181,.637,.801),rot=(0,-8,0),bevel=.034)
            m.block("canvas",(.128,y,.884),(.163,.484,.209),bevel=.046)
    wire = ((.097,-1.845,1.652),(.516,-1.798,1.497),(.626,-1.699,.714),
            (.666,-1.367,-.267),(.771,-.893,-.748))
    for a,b in zip(wire,wire[1:]):
        m.tube("rubber",a,b,.031,6)

    m = city.model("WreckTail")
    _shell(m,[(-.018,2.584,0),(.685,2.195,.136),(1.704,1.388,.374),(2.471,.812,.571)])
    m.tube("dark",(2.46,0,.571),(2.583,0,.571),.682,12)
    m.tube("face_steel",(2.557,0,.571),(2.61,0,.571),.532,12)
    m.tube("ink",(2.604,0,.571),(2.63,0,.571),.431,12)
    for s in SIDES:
        for i in range(5):
            m.block("face_steel",(-2.306+i*.213,2.54*s,0),(.086,.179,.551))
        # Bent stabilisers. Both roots penetrate the angled aft shell.
        tip = 5.374 if s<0 else 4.511
        outline = [(-3.518,1.041,.96),(-.266,1.041,.96),
                   (.693,tip,.907 if s<0 else 1.837),(-.721,tip,.907 if s<0 else 1.837)]
        pts = [(x,y*s,h+dz) for dz in (-.128,.128) for x,y,h in outline]
        faces = [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
        m.surface("face_zinc",pts,faces if s>0 else [f[::-1] for f in faces])
        m.beam("painted",pts[6],pts[7],.122)
        m.beam("face_steel",pts[4],pts[7],.084)

    m = city.model("WreckFin")
    # The fin uses the original 26 degree rake and its own (unrotated)
    # transverse axis, independent of the angled tail section.
    a = radians(26)
    def fin(u,v,y):
        return u*cos(a)+v*sin(a),y,v*cos(a)-u*sin(a)
    for s in SIDES:
        for u in (-1.952,1.094,1.959):
            m.beam("face_steel",fin(u,-1.45,s*.335),fin(u,4.747,s*.335),.081)
        for v in (.621,3.574,4.332):
            m.beam("face_zinc",fin(-2.066,v,s*.338),fin(2.061,v,s*.338),.053)
        m.beam("old_paint",fin(-2.037,3.901,s*.335),fin(2.031,3.901,s*.335),.263)
        for v in (.79,1.61,2.41,3.2):
            m.block("rust",fin(1.094,v,s*.367),(.265,.081,.099),rot=(0,26,0))

    m = city.model("WreckGear")
    # Local Y follows the near wing. The -5 degree roll raises its free tip
    # 65 cm. A bent wheel bogie carries the spar down to the apron.
    a = radians(-5)
    for x in (-2.765,1.518,2.772):
        m.block("face_steel",(x,-2.318*cos(a),-2.318*sin(a)+.257),
                (.068,10.121,.063),rot=(-5,0,0))
    for i in range(8):
        y = -7.39+i*1.337
        m.block("steel",(0,y*cos(a),y*sin(a)+.251),(5.764,.051,.049),rot=(-5,0,0))
        if i in (1,4,6):
            m.block("face_zinc",(2.133,y*cos(a),y*sin(a)+.311),(1.318,.116,.09))
    for x in (-1.876,-.829,.206,1.261,2.216):
        m.beam("face_steel",(x,-7.285,.636),(x-.128,-7.634,.417),.067)
    m.tube("rust",(-.67,-4.586,.267),(0,-4.769,-.541),.119)
    m.tube("face_steel",(.83,-4.367,.268),(0,-4.769,-.541),.089)
    m.tube("face_zinc",(0,-5.211,-.548),(0,-4.335,-.548),.148)
    for y in (-5.049,-4.491):
        m.tube("rubber",(0,y-.173,-.548),(0,y+.173,-.548),.523,16)
        m.tube("face_steel",(0,y-.191,-.548),(0,y+.191,-.548),.313,12)


def _field(city,p):
    jfk = p.y<400
    def put(name,x,y,z=0,yaw=0,reach=105,length=1):
        city.place(name,p.at((x,y,z)),yaw,(length*p.s,p.s,p.s),reach)

    put("StripScuffA" if jfk else "StripScuffB",-26,-32,RUNWAY)
    put("StripScuffB" if jfk else "StripScuffA",26,-32,RUNWAY,180)
    for i,x in enumerate((-49.433,-9.921,2.75,42.6,55.4)):
        put("StripPatch",x,-32+(1 if i%2 else -1)*(6.218 if jfk else 8.762),
            RUNWAY,7*i-15,reach=58)
    for s in SIDES:
        angle = 0 if s<0 else 180
        put("StripCode13" if s<0 else "StripCode31",s*71.423,-32,RUNWAY,angle-90,168)
        if jfk:
            put("StripCodeR" if s<0 else "StripCodeL",s*60.508,-32,RUNWAY,angle-90,168)
        put("StripTouchdown",s*20.66,-32,RUNWAY,180-angle,168)
        for i in range(-6,7):
            damaged = (i+2*s+(0 if jfk else 1))%5==0
            put("StripThresholdOff" if damaged else "StripThreshold",
                s*86.274,-32+i*1.714,RUNWAY,angle,154)
        for i in range(4):
            state = "Red" if i<2 else "White"
            if s<0 and i==(2 if jfk else 1):
                state = "Off"
            put("StripGlide"+state,s*40,-32-s*(15.186+i*1.606),0,angle,134)
        for i in range(-12,13):
            x = i*6.965
            if (s>0 and abs(abs(x)-64)<7) or (i+s+(0 if jfk else 2))%5==0:
                continue
            put("StripLens",x,-32+s*13.467,.002,reach=145)
        put("TaxiCurveWest" if s<0 else "TaxiCurveEast",0,0,reach=148)
        put("TaxiHold",64*s,-14.713,EXIT,reach=117)
        put("TaxiSign"+("A" if jfk else "B")+("1" if s<0 else "2"),
            64*s+8.753,-14.713,0,180)
        put("TaxiGuard",64*s-6.854,-14.713,0,180)
        for d in SIDES:
            for y in (-17.15,-11.995):
                put("TaxiBlue",64*s+d*6.391,y)
        put("ApronPole",s*73.1,6.851,RAMP,reach=166)

    # Preserve the access spine at x=0. Halt the west station road short
    # of the wreck. Both mobile stair sets stay inside their marked bays.
    for x1,x2,n in ((-62.011,-45.142,4),(4.106,62.011,13)):
        step = (x2-x1)/n
        for i in range(n):
            put("ApronRoad",x1+(i+.5)*step,-4.011,RAMP,length=step)
    for x in (-50,9,32):
        put("ApronLead",x,-4.011,RAMP)
    put("ApronBay",-55.218,1.933,RAMP)
    put("ApronBay",37.378,2.117,RAMP)
    put("ApronWalk",0,5.95,RAMP)
    put("StripWeather",-47.779 if jfk else -32.412,-49.012,reach=115)
    put("WreckCockpit",-43,-5,2.4,reach=132)
    for i in range(8):
        for d in SIDES:
            put("WreckWindow",-41+2.53*i,-5+d*2.572,3.06,90*(1+d),91)
    rake = degrees(atan2(-2,11))
    put("WreckBulkhead",-20.8,-5,2.4)
    put("WreckBulkhead",-18,-6,2.4,rake+180)
    put("WreckTail",-7,-8,2.4,rake,134)
    put("WreckFin",-11,-7.5,6.54,reach=141)
    put("WreckGear",-26,-10.5,1.07,23,113)


def build(city):
    _markings(city)
    _turnoffs(city)
    _lamps(city)
    _signs(city)
    _equipment(city)
    _airframe(city)
    cells,parcels = plan.lots()
    for (i,j),(w,h,kind) in sorted(parcels.items()):
        if kind=="airport":
            scale = min((plan.DX*w-14)/180,(plan.DY*h-14)/108)
            _field(city,_Lot(None,None,cells[i,j],*plan.metres((i+w/2,j+h/2)),scale))

