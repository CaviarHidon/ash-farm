"""Power, water, dry treatment plants, relief sheds and the two airfields.

The municipal lots use ny_services._Lot, including its scale and 106 mm
sidewalk datum. Details supplement the surviving equipment. All clear ground
between entrances, along the repair aisle and on the runway stays open.
"""
from math import cos, sin, tau

import ny_plan as plan
from ny_services import _Lot


SIDES = (-1,1)


def _loop(m,mat,points,r=.024):
    for a,b in zip(points,points[1:]+points[:1]):
        m.tube(mat,a,b,r,6)


def _around(n,r=1):
    return [(r*cos(tau*i/n),r*sin(tau*i/n)) for i in range(n)]


def _dial(m,x,y,z,r):
    m.tube("face_steel",(x,y+.087,z),(x,y,z),r,16)
    m.tube("enamel",(x,y+.003,z),(x,y-.014,z),r*.873,16)
    for i in range(9):
        a = tau*(i-1)/12
        m.beam("dark",(x+r*.636*cos(a),y-.019,z+r*.636*sin(a)),
               (x+r*.811*cos(a),y-.019,z+r*.811*sin(a)),r*.073)
    m.beam("oxblood",(x-.14*r,y-.034,z-.066*r),(x+.58*r,y-.034,z+.31*r),r*.103)
    m.tube("dark",(x,y-.014,z),(x,y-.052,z),.123*r,8)


def _switchyard(city):
    # The base shape of each existing HV bushing is a ceramic cylinder.
    # Build a stack of sloped, overhanging sheds round its actual diameter.
    m = city.model("GridBushing")
    n = 14
    for i in range(8):
        z = .155+i*.168
        r = .599 if i%2==0 else .536
        points = [(x,y,z+h) for a,h in ((.409,0),(r,-.033),(r,.006),(.408,.067))
                  for x,y in _around(n,a)]
        faces = [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
        m.surface("ceramic",points,[tuple(v+k*n for v in f) for k in range(3) for f in faces])
    m.tube("face_steel",(0,0,.005),(0,0,.104),.674,16)
    for x,y in _around(10,.603):
        m.tube("face_zinc",(x,y,.086),(x,y,.142),.042,6)
    m.tube("brass",(0,0,1.427),(0,0,1.566),.511,12)
    m.tube("face_zinc",(0,0,1.85),(0,0,1.955),.377,12)
    m.tube("brass",(0,0,1.934),(0,0,2.193),.146)
    m.block("face_steel",(0,0,2.143),(.391,.291,.104))

    m = city.model("GridJumper")
    m.tube("rubber",(-.5,0,0),(.5,0,0),.044)

    m = city.model("GridRadiator")
    # One bank of oil cooler fins fits between two existing stiffeners.
    for z in (.674,4.32):
        m.tube("face_steel",(0,-.317,z),(0,.031,z),.089,10)
        m.tube("face_steel",(-.445,-.318,z),(.445,-.318,z),.074)
        m.tube("face_zinc",(0,-.133,z),(0,-.067,z),.129,8)
    for i in range(7):
        x = (i-3)*.119
        m.block("face_zinc",(x,-.269,2.497),(.044,.422,3.682))
    for z in (1.048,3.927):
        m.block("face_steel",(0,-.497,z),(.824,.055,.069))

    m = city.model("GridControl")
    # Instrument boxes clear the lightning flash marking at the centre.
    m.block("dark",(0,-.178,0),(.889,.369,1.447),bevel=.034)
    m.block("face_steel",(0,-.36,0),(.825,.097,1.346))
    m.block("face_zinc",(0,-.276,.755),(1.067,.643,.083),rot=(8,0,0))
    _dial(m,0,-.467,.292,.237)
    for d in SIDES:
        m.tube("face_zinc",(d*.17,-.173,-.705),(d*.17,-.173,-2.427),.053)
        m.tube("dark",(d*.17,-.401,-.157),(d*.17,-.466,-.157),.08)
        m.tube("old_paint" if d>0 else "oxblood",
               (d*.17,-.445,-.157),(d*.17,-.506,-.157),.063)
    for i in range(4):
        m.block("dark",(0,-.411,-.316-i*.069),(.53,.024,.035))

    m = city.model("GridTank")
    m.block("face_steel",(0,0,.083),(5.023,7.179,.161),bevel=.039)
    m.block("face_zinc",(0,0,5.078),(4.927,7.112,.082))
    m.tube("steel",(-1.73,-2.76,5.85),(-1.73,2.76,5.85),.579,14)
    for d in SIDES:
        m.tube("face_zinc",(-1.73,d*2.647,5.85),(-1.73,d*2.799,5.85),.612,14)
        m.block("face_steel",(-1.73,d*1.92,5.427),(1.213,.157,.69))
        m.tube("rust",(-1.73,d*1.92,5.85),(-1.73,d*2.049,5.85),.619,14)
        for j in range(14):
            y = (j-6.5)*.5
            m.tube("face_steel",(d*2.279,y,5.106),(d*2.279,y,5.181),.058,6)
    m.tube("face_steel",(-1.73,-2.45,5.83),(-1.73,-3.167,5.83),.129)
    m.tube("face_steel",(-1.73,-3.16,5.83),(-1.73,-3.16,5.064),.122)
    _dial(m,-1.73,-2.867,5.85,.257)

    m = city.model("GridCrossarm")
    m.block("face_steel",(0,.048,0),(18.893,.293,.153))
    for n in range(18):
        x = -9+n
        m.beam("face_zinc",(x,.016,0),(x+1,.016,.711),.064)
        m.beam("face_zinc",(x+1,.016,0),(x,.016,.711),.064)
        m.block("dark",(x+.5,-.067,.353),(.121,.111,.138))


def _reservoir(city):
    m = city.model("HydroFlange")
    # Twin bands around each 1.66 m coupling, retaining the original pipe.
    for d in SIDES:
        m.tube("face_zinc",(0,d*.121,0),(0,d*.19,0),.888,16)
    for x,z in _around(12,.792):
        m.tube("face_steel",(x,-.248,z),(x,.247,z),.061,6)
    m.tube("rubber",(0,-.026,0),(0,.026,0),.839,16)

    m = city.model("HydroWheel")
    m.tube("face_steel",(0,.103,0),(0,-.727,0),.497,12)
    m.tube("patina",(0,-.634,0),(0,-.811,0),.576,16)
    for x,z in _around(10,.476):
        m.tube("face_zinc",(x,-.796,z),(x,-.856,z),.04,6)
    m.tube("brass",(0,-.81,0),(0,-1.143,0),.092)
    _loop(m,"oxblood",[(x,-1.07,z) for x,z in _around(18,.427)],.039)
    for x,z in _around(5,.427):
        m.tube("oxblood",(0,-1.07,0),(x,-1.07,z),.031)
    m.tube("brass",(0,-.246,.521),(0,-.246,1.209),.049)
    m.tube("face_steel",(0,-.21,1.209),(0,-.498,1.209),.082)
    _dial(m,0,-.534,1.209,.245)
    for d in SIDES:
        m.block("face_steel",(d*.624,0,-.904),(.175,.747,1.142))
        m.block("face_concrete",(d*.624,0,-1.388),(.437,.989,.244))

    m = city.model("HydroGallery")
    # Leave the ladder gap on the south face. The two reservoirs are 9 m
    # apart, so the maximum projections of both walks must stay below 4.5.
    ring = _around(32,4.361)
    _loop(m,"face_steel",[(x,y,-.902) for x,y in _around(16,3.182)],.139)
    for i,(x,y) in enumerate(ring):
        u,v = ring[(i+1)%32]
        m.beam("tread",(x*.936,y*.936,0),(u*.936,v*.936,0),.723,.131)
        if i%2==0 and i!=24:
            m.tube("face_steel",(x,y,.026),(x,y,1.134),.039)
            m.beam("face_steel",(x,y,-.034),(x*.721,y*.721,-.922),.116)
        if i not in (23,24):
            for z in (.577,1.088):
                m.tube("face_zinc",(x,y,z),(u,v,z),.036,6)
    for x,y in _around(16,4.099):
        m.beam("face_steel",(x,y,.301),(x,y,6.773),.064)
        m.beam("face_zinc",(x*1.037,y*1.037,6.973),(x*.068,y*.068,8.559),.079)
    for d in SIDES:
        m.tube("face_steel",(d*.844,-4.277,.015),(d*.844,-4.277,1.146),.046)
    for i in range(5):
        arc = [(x,-4.366-abs(y),1.31+i*1.37) for x,y in _around(12,.56)[0:7]]
        for a,b in zip(arc,arc[1:]):
            m.tube("face_zinc",a,b,.032,6)
        for d in SIDES:
            m.tube("face_zinc",(d*.552,-4.366,1.31+i*1.37),(d*.409,-4.366,1.31+i*1.37),.032)
    for i in (2,3,4):
        x,y = _around(12,.56)[i]
        m.tube("face_steel",(x,-4.366-y,1.31),(x,-4.366-y,6.79),.031)

    m = city.model("FilterWalk")
    for z in (1.128,2.539):
        for i,(x,y) in enumerate(_around(16,4.661)):
            u,v = _around(16,4.661)[(i+1)%16]
            m.beam("face_steel",(x,y,z),(u,v,z),.092,.137)
            if z>2:
                m.tube("face_zinc",(x,y,z),(x,y,z+1.27),.044)
                for h in (.658,1.206):
                    m.tube("face_zinc",(x,y,z+h),(u,v,z+h),.04)
    for d in SIDES:
        for j in range(9):
            m.block("tread",(0,d*(1.03+.409*j),3.294),(1.035,.389,.043))
        for s in SIDES:
            for y in (1.242,2.928):
                m.tube("face_zinc",(s*.515,y*d,3.231),(s*.515,y*d,3.979),.033)
    m.tube("face_steel",(0,0,4.499),(0,0,4.947),.638,12)
    m.tube("old_paint",(0,0,4.887),(0,0,5.048),.711,12)
    for x,y in _around(12,.549):
        m.tube("dark",(x,y,5.04),(x,y,5.117),.048,6)

    m = city.model("FilterStack")
    ring = _around(16,2.147)
    for i,(x,y) in enumerate(ring):
        u,v = ring[(i+1)%16]
        m.beam("tread",(x*.891,y*.891,0),(u*.891,v*.891,0),.718,.124)
        m.beam("face_zinc",(x,y,.961),(u,v,.961),.063)
        if i%2==0:
            m.beam("face_steel",(x,y,-.031),(x,y,1.012),.076)
            m.beam("face_steel",(x,y,0),(x*.684,y*.684,-.808),.089)
    for i in range(6):
        m.block("face_zinc",(0,-1.738,.213+i*.38),(.695,.083,.064))
    for d in SIDES:
        m.beam("face_steel",(d*.339,-1.727,.021),(d*.339,-1.727,2.397),.073)
    m.tube("face_steel",(0,-1.835,.067),(0,-1.835,2.761),.044)
    m.tube("signal",(0,-1.835,2.739),(0,-1.835,2.857),.084)


def _repair(city):
    m = city.model("DepotExtract")
    m.tube("dark",(0,0,-.016),(0,0,.046),1.339,16)
    for i in range(10):
        a = tau*i/10
        m.block("face_zinc",(.773*cos(a),.773*sin(a),.111),
                (.882,.213,.055),rot=(24,0,36*i+17))
        m.tube("face_steel",(1.256*cos(a),1.256*sin(a),-.021),
               (1.256*cos(a),1.256*sin(a),.333),.044)
    for r in (.502,.751,1.,1.257):
        _loop(m,"face_steel",[(x,y,.338) for x,y in _around(20,r)],.027)
    for x,y in _around(10,1.259):
        m.tube("face_zinc",(x,y,.339),(x*.216,y*.216,.339),.021)
    m.tube("face_steel",(0,0,.041),(0,0,.382),.31,12)
    m.tube("old_paint",(0,0,.37),(0,0,.396),.205,10)

    m = city.model("DepotHub")
    m.tube("face_steel",(0,-.018,0),(0,.031,0),.461,14)
    m.tube("dark",(0,-.053,0),(0,-.014,0),.397,14)
    m.tube("face_zinc",(0,-.092,0),(0,-.037,0),.199,10)
    for x,z in _around(6,.311):
        m.tube("face_steel",(x,-.073,z),(x,-.047,z),.054,6)
    for x,z in _around(6,.128):
        m.tube("brass",(x,-.123,z),(x,-.087,z),.028,6)

    m = city.model("DepotMotor")
    # The old truck has lost its hood and front wings. The new block sits
    # between the existing frame rails, one manifold on either side.
    m.block("face_steel",(0,-.411,1.177),(2.668,.227,.235))
    m.block("dark",(0,.296,1.711),(1.568,1.326,.902),bevel=.114)
    m.block("face_steel",(0,-.429,1.774),(1.893,.138,1.124),bevel=.079)
    m.block("rubber",(0,-.511,1.806),(1.683,.058,.888))
    for i in range(15):
        m.block("face_zinc",((i-7)*.106,-.549,1.81),(.044,.035,.814))
    m.block("rust",(0,.396,2.293),(1.323,1.544,.316),bevel=.089)
    for d in SIDES:
        for j in range(5):
            y = -.233+j*.261
            m.tube("face_zinc",(.462*d,y,2.387),(.953*d,y,2.273),.068)
            m.tube("rust",(.952*d,y,2.273),(.982*d,y,1.813),.071)
        m.tube("face_steel",(.983*d,-.287,1.83),(.983*d,1.188,1.83),.114)
        m.tube("dark",(.338*d,1.26,2.236),(.338*d,.18,2.521),.063)
        m.block("old_paint",(d*1.041,-.527,1.138),(.24,.049,.139))
    m.block("face_steel",(0,-.803,1.019),(3.062,.224,.198),bevel=.028)
    for d in SIDES:
        m.beam("face_steel",(d*1.243,-.807,1.019),(d*1.243,-.39,1.171),.122)

    m = city.model("DepotRack")
    m.block("face_steel",(0,0,0),(4.17,.147,2.232))
    for i in range(8):
        x = (i-3.5)*.451
        length = .47+.106*(i%4)
        m.tube("dark",(x,-.073,.868),(x,-.276,.868),.048)
        _loop(m,"face_zinc",[(x+u,-.178,.804+v) for u,v in _around(8,.12)],.032)
        m.block("face_zinc",(x,-.177,.66-length/2),(.084,.072,length))
        for s in SIDES:
            m.beam("face_zinc",(x,-.179,.68-length),(x+.108*s,-.179,.53-length),.076)
            m.beam("face_zinc",(x+.108*s,-.179,.53-length),(x+.103*s,-.179,.409-length),.076)
    m.block("face_steel",(0,-.188,-.88),(4.177,.441,.104))
    for i in range(5):
        m.block("old_paint" if i%2 else "rust",((i-2)*.738,-.282,-.719),(.657,.287,.214))


def _airside(city):
    m = city.model("AirWind")
    m.tube("face_concrete",(0,0,0),(0,0,.282),.491,12)
    m.tube("face_zinc",(0,0,.281),(0,0,5.914),.081,10)
    for x,y in _around(6,.339):
        m.tube("face_steel",(x,y,.253),(x,y,.35),.052,6)
        m.beam("face_steel",(x,y,.303),(0,0,.81),.057)
    m.tube("dark",(0,0,4.749),(0,0,5.328),.118)
    m.tube("face_steel",(0,0,5.883),(0,0,5.999),.159)
    m.tube("signal",(0,0,5.998),(0,0,6.181),.113)
    for d in SIDES:
        m.beam("face_steel",(0,0,5.012),(.439,d*.484,5.18),.039)
    _loop(m,"face_steel",[(.439,y,5.18+z) for y,z in _around(16,.476)],.032)
    # Five tapered fabric bands sag under their own weight. Open rings and
    # reversed internal faces keep the windsock hollow from both approaches.
    def ring(i,inner=0):
        f = i/10
        r = .474-.323*f-inner
        return [(.437+3.552*f+.45*z*f,y+.336*f*f,5.18-.697*f*f+z)
                for y,z in _around(16,r)]
    for i in range(10):
        faces = [(j,(j+1)%16,(j+1)%16+16,j+16) for j in range(16)]
        colour = "orange" if i//2%2==0 else "white"
        m.surface(colour,ring(i)+ring(i+1),faces)
        m.surface(colour,ring(i,.007)+ring(i+1,.007),[f[::-1] for f in faces])

    m = city.model("AirEdge")
    m.tube("face_steel",(0,0,0),(0,0,.089),.211,10)
    m.tube("old_paint",(0,0,.077),(0,0,.328),.074)
    m.tube("dark",(0,0,.253),(0,0,.333),.138,10)
    m.tube("enamel",(0,0,.316),(0,0,.438),.086)
    m.tube("face_steel",(0,0,.437),(0,0,.466),.106)
    for x,y in _around(4,.154):
        m.tube("face_zinc",(x,y,.079),(x,y,.116),.029,6)

    m = city.model("AirMarker")
    m.block("rubber",(0,0,.044),(.522,.529,.078),bevel=.019)
    rings = ((.191,.08),(.135,.29),(.105,.398),(.067,.54),(.034,.644))
    for j,((r,z),(t,h)) in enumerate(zip(rings,rings[1:])):
        pts = [(x,y,k) for rad,k in ((r,z),(t,h)) for x,y in _around(12,rad)]
        m.surface("orange" if j%2==0 else "enamel",pts,
                  [(i,(i+1)%12,(i+1)%12+12,i+12) for i in range(12)])

    m = city.model("AirRadar")
    m.tube("face_steel",(0,0,-.017),(0,0,.233),1.067,12)
    m.tube("face_zinc",(0,0,.171),(0,0,1.188),.693,12)
    m.tube("dark",(0,0,1.16),(0,0,1.45),.773,12)
    m.block("face_steel",(0,0,1.534),(4.911,.367,.203))
    for d in SIDES:
        m.beam("face_steel",(d*2.297,0,1.496),(d*2.297,.314,2.913),.098)
        m.beam("face_zinc",(d*.426,.234,1.382),(d*2.297,.314,2.913),.098)
        m.block("face_zinc",(d*2.297,.357,2.913),(.278,.34,.326))
    for i in range(16):
        x = (i-7.5)*.302
        m.block("enamel",(x,.102,2.27),(.246,.085,1.186),rot=(-13,0,0))
    for z in (1.689,2.876):
        m.block("face_steel",(0,.343 if z>2 else .067,z),(4.891,.161,.112))
    m.tube("face_steel",(0,.38,2.795),(0,.38,3.273),.065)
    m.tube("signal",(0,.38,3.246),(0,.38,3.439),.081)

    m = city.model("AirGate")
    # The undamaged upper gate number stays visible. Add the concertina
    # below it, a suspended drive axle, a bogie and hoses on the lower sill.
    m.block("dark",(0,-.541,3.122),(3.44,.279,2.864))
    m.block("rubber",(0,-.684,3.122),(2.674,.082,2.574))
    for s in SIDES:
        for i in range(8):
            m.block("face_steel",(s*1.562,-.659-i*.089,3.076),(.382,.056,2.974))
        m.block("face_steel",(s*1.55,-1.019,3.095),(.179,.831,2.921))
        m.block("rubber",(s*1.535,-1.431,3.079),(.329,.147,3.106),bevel=.046)
        m.tube("face_zinc",(s*1.112,1.341,.387),(s*1.112,1.341,1.142),.167)
        m.tube("rubber",(s*.889,1.341,.496),(s*1.436,1.341,.496),.392,12)
        m.tube("face_steel",(s*1.427,1.341,.496),(s*1.485,1.341,.496),.223,10)
    m.block("rubber",(0,-1.432,4.526),(3.272,.174,.235))
    m.block("rubber",(0,-1.014,4.515),(3.073,.823,.142))
    m.block("tread",(0,-1.027,1.688),(3.28,.934,.147))
    for i in range(8):
        m.block("old_paint",(-1.409+i*.399,-1.505,1.688),(.247,.035,.119))
    m.tube("face_steel",(-1.19,1.341,.508),(1.19,1.341,.508),.161)

    m = city.model("AirTrunk")
    for s in SIDES:
        m.block("face_steel",(s*1.591,0,0),(.121,11.427,.151))
        for i in range(8):
            y = (i-3.5)*1.434
            m.block("face_zinc",(s*1.583,y,.836),(.084,.068,1.671))
            m.beam("face_steel",(s*1.575,y,0),(s*.683,y,.986),.096)
        m.tube("rubber",(s*1.221,-5.71,.076),(s*1.221,5.71,.076),.079)
    for j in range(7):
        m.block("face_steel",(0,(j-3)*1.523,.051),(3.177,.099,.086))

    # The abandoned ground train has a proper towbar, wheels and a covered
    # baggage rack. Its tyre datum is the top of the surviving apron slab.
    def wheels(model,x,h,r):
        model.tube("face_steel",(x,-.704,r),(x,.704,r),.074)
        for d in SIDES:
            for extent,rad,mat in ((.752,r,"rubber"),(.796,r*.582,"face_zinc"),
                                   (.826,r*.23,"dark")):
                model.tube(mat,(x,d*.535,r),(x,d*extent,r),rad,12)
            for u,z in _around(5,r*.365):
                model.tube("face_steel",(x+u,d*.784,z+r),(x+u,d*.814,z+r),.024,6)
            model.block("face_steel",(x,d*.489,h/2+r/2),(.166,.07,h-r))

    m = city.model("AirTug")
    for x in (-1.058,1.094):
        wheels(m,x,.669,.367)
    m.block("old_paint",(0,0,.642),(3.19,1.434,.294),bevel=.078)
    m.block("old_paint",(-.958,0,.925),(1.251,1.463,.411),bevel=.071)
    m.block("face_steel",(1.068,0,.912),(.974,1.424,.376))
    m.block("dark",(1.595,0,.711),(.165,1.569,.263))
    for d in SIDES:
        m.block("rubber",(-.33,d*.348,1.001),(.527,.513,.127),bevel=.046)
        m.block("rubber",(-.557,d*.348,1.233),(.123,.517,.555),rot=(0,-9,0),bevel=.044)
        m.block("dark",(.513,d*.681,1.516),(.087,.081,1.49))
        m.beam("dark",(-.83,d*.673,1.105),(-.683,d*.673,2.221),.074)
        m.block("enamel",(1.556,d*.521,.925),(.034,.178,.141))
        for i in range(5):
            m.block("dark",(-1.363+i*.132,.731*d,.94),(.053,.031,.215))
    m.block("face_steel",(-.094,0,2.253),(1.634,1.623,.095),bevel=.027)
    m.tube("dark",(-.392,.288,2.262),(-.392,.288,2.401),.107)
    m.tube("old_paint",(-.392,.288,2.384),(-.392,.288,2.525),.086)
    m.beam("face_steel",(.493,-.34,.794),(.141,-.34,1.345),.073)
    _loop(m,"rubber",[(.141+x,-.34+y,1.345) for x,y in _around(10,.217)],.024)
    m.block("dark",(-1.526,0,.391),(.364,.222,.126))

    m = city.model("AirDolly")
    for x in (-.846,.872):
        wheels(m,x,.443,.221)
    m.block("face_steel",(0,0,.471),(2.547,1.547,.163))
    for s in SIDES:
        m.block("face_zinc",(s*1.248,0,1.239),(.089,1.556,1.484))
        m.block("old_paint",(0,s*.752,.831),(2.505,.061,.578))
        m.block("face_zinc",(0,s*.743,1.376),(.076,.059,1.198))
        m.block("dark",(-1.198,s*.677,1.287),(.092,.109,1.498))
        m.beam("face_steel",(1.036,s*.615,.436),(2.212,0,.39),.066)
    m.tube("brass",(2.174,0,.316),(2.174,0,.464),.056)
    m.block("face_zinc",(0,0,2.017),(2.684,1.737,.126),bevel=.031)
    m.block("face_steel",(-1.303,0,.394),(.36,.172,.098))
    for i,mat in enumerate(("olive","rust","canvas","dark")):
        x = (i-1.5)*.538
        m.block(mat,(x,0,1.012),(.491,1.212,.927),bevel=.058)
        for s in SIDES:
            m.block("rubber",(x+s*.151,0,1.012),(.047,1.23,.943))

    m = city.model("AirSteps")
    for s in SIDES:
        wheels(m,s*1.591,.54,.265)
        m.block("face_steel",(0,s*.624,.488),(4.294,.119,.17))
        m.beam("face_steel",(-1.948,s*.612,.457),(2.061,s*.612,2.881),.117)
        m.tube("old_paint",(-1.982,s*.661,1.362),(2.087,s*.661,3.886),.047)
        for i in (0,4,8,12):
            m.block("face_zinc",(-1.947+i*.33,s*.655,.904+i*.204),(.071,.067,1.087))
        m.beam("face_zinc",(1.697,s*.619,.491),(1.697,s*.619,2.61),.091)
    for i in range(13):
        m.block("tread",(-1.948+i*.33,0,.442+i*.202),(.368,1.269,.081))
        m.block("old_paint",(-2.138+i*.33,0,.451+i*.202),(.029,1.26,.064))

    m = city.model("AirTurbine")
    # Broken nacelle beside the existing snapped wing. A gap in the fan
    # reveals the dark throat and the inner shell of the inlet ring.
    m.tube("face_zinc",(-.915,0,0),(1.177,0,0),.962,20)
    m.tube("face_steel",(-1.064,0,0),(-.876,0,0),.977,20)
    m.tube("dark",(-1.089,0,0),(-1.004,0,0),.896,20)
    m.tube("face_steel",(1.131,0,0),(1.615,0,0),.768,16)
    m.tube("rubber",(1.521,0,0),(1.699,0,0),.701,16)
    for i in range(17):
        if i in (6,7,11):
            continue
        a = tau*i/17
        m.block("face_zinc",(-1.126,.517*cos(a),.517*sin(a)),(.066,.604,.121),
                rot=(i*360/17+14,0,0))
    m.tube("face_steel",(-1.325,0,0),(-1.079,0,0),.237,14)
    m.tube("old_paint",(-1.345,0,0),(-1.279,0,0),.146,10)
    # Split cowl and fasteners. Set rivets halfway across each surviving
    # facet so they seat in the actual twenty-sided shell.
    for x in (-.661,.803):
        m.tube("dark",(x-.017,0,0),(x+.017,0,0),.968,20)
        for i in range(16):
            a = tau*(i-2.5)/20
            y,z = cos(a),sin(a)
            u = x+.068 if x<0 else x-.068
            m.tube("face_steel",(u,y*.945,z*.945),(u,y*.963,z*.963),.017,6)
    for s in SIDES:
        m.block("face_steel",(.069,.961*s,0),(2.019,.027,.036))
        for x in (-.432,.484):
            m.block("dark",(x,.967*s,0),(.157,.039,.184))
            m.block("face_zinc",(x,.99*s,0),(.098,.034,.129))
    for i in range(12):
        a = tau*(i+.5)/12
        y,z = cos(a)*.925,sin(a)*.925
        m.tube("dark",(-1.056,y,z),(-1.081,y,z),.018,6)


def _power(put,line):
    for i,x in enumerate((1.2,7.7)):
        put("GridTank",x,-2,0)
        for side in SIDES:
            put("GridControl",x+1.587*side,-5.563,2.378)
            for j in range(6):
                put("GridRadiator",x+2.391*side,j-4.5,0,yaw=90*side)
        for j,y in enumerate((-4,-2,0)):
            put("GridBushing",x,y,5.108)
            if i==1 and j==1:
                continue  # Retain the original jumper on the middle bushing.
            end = (2+5*(i+j//2),7.1,(15.6,13.5,11)[j]+1.537)
            last = (x,y,7.241)
            for k in range(1,8):
                t = k/7
                pt = (x+t*(end[0]-x)+(1-j)*1.17*4*t*(1-t),
                      y+t*(end[1]-y),7.241+(end[2]-7.241)*t-4.99*t*(1-t))
                line("GridJumper",last,pt)
                last = pt
    for z in (11,13.5,15.6):
        put("GridCrossarm",6.6,6.867,z-.817)
        for x in (2,7,12):
            put("GridBushing",x,7.1,z+.041,scale=(.674,.674,.698))


def _airport(put,jfk):
    for d in SIDES:
        put("AirWind",d*77.851,-13.411 if d>0 else -48.372,0,yaw=16)
        for j in range(-12,13):
            x = j*6.965
            if d>0 and abs(abs(x)-64)<7:
                continue
            put("AirEdge",x,-32+d*13.467,.002)
    put("AirRadar",55.573 if jfk else 64.384,26.251,35,yaw=27 if jfk else -32)
    for x in (-50,-27,9,32):
        put("AirGate",x,0,0)
        put("AirTrunk",x,9.415,3.569)
        for d in SIDES:
            put("AirMarker",x+d*2.707,-1.074,.102)
    put("AirSteps",36.934,2.117,.105,yaw=180)
    put("AirSteps",-54.324,1.933,.105)
    put("AirTurbine",-36.545,-11.322,.965,yaw=18)
    # Work the two trains in opposite directions. Tow eyes couple without
    # fouling the wing wreck, the pedestrian spine or a runway turnoff.
    d = 1 if jfk else -1
    for j,name in enumerate(("AirTug","AirDolly","AirDolly")):
        put(name,19.79+d*(3.79-j*3.651),-4.011,.102,yaw=0 if jfk else 180)
    for x,y in ((15.121,-2.728),(22.558,-2.632),(35.724,3.886),(-47.223,2.613)):
        put("AirMarker",x,y,.102)


def build(city):
    _switchyard(city)
    _reservoir(city)
    _repair(city)
    _airside(city)
    cells,parcels = plan.lots()
    for (i,j),(w,h,kind) in sorted(parcels.items()):
        if kind not in ("power","water","waste","depot","airport"):
            continue
        width,depth = (180,108) if kind=="airport" else (36,28)
        k = min((plan.DX*w-14)/width,(plan.DY*h-14)/depth)
        p = _Lot(None,None,cells[i,j],*plan.metres((i+w/2,j+h/2)),k)
        def put(model,x,y,z,yaw=0,scale=(1,1,1)):
            if model in ("AirWind","AirRadar","HydroGallery","FilterStack"):
                reach = 152
            elif model=="AirEdge":
                reach = 145  # Same distance as the inset lenses in city_airside.
            else:
                reach = 118 if model.startswith("Air") else 78
            city.place(model,p.at((x,y,z)),yaw,tuple(s*k for s in scale),reach=reach)
        def line(model,a,b):
            city.aligned(model,p.at(a),p.at(b),scale_y=k,scale_z=k,reach=92)
        if kind=="power":
            _power(put,line)
        elif kind=="water":
            for x in (2,11):
                put("HydroGallery",x,5,8.751)
                put("HydroWheel",x,-5,1.5)
                for y in (-3.535,-.245):
                    put("HydroFlange",x,y,1.5)
        elif kind=="waste":
            for x in (1.6,11.6):
                put("FilterWalk",x,-2.8,0)
            for index,z in enumerate((24,14.6,21)):
                put("FilterStack",.5+5.7*index,8,z-2.109)
        elif kind=="depot":
            for x in (-12.6,-7.1,-1.59):
                put("DepotExtract",x,9,11.07)
            for d in SIDES:
                for y in (-.31,3.59):
                    put("DepotHub",9.62+d*1.572,y,1.29,yaw=90*d)
            put("DepotMotor",9.62,0,0)
            put("DepotRack",9.61,10.605,3.052)
        else:
            _airport(put,p.y<400)
