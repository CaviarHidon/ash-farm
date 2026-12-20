"""Close-range hardware for the ten road crossings and two drained tubes.

Coordinates along the abutments reproduce lost_city._span, ny_brooklyn.bridge
and lost_city._tunnel. The existing structure owns all collision and lighting.
The outer shoulder is +Y on each model, so the detailed face looks inwards.
"""
from math import cos, cosh, hypot, sin, tau

import ny_plan as plan
from station_geometry import add, mul, sub, unit


SIDES = (-1, 1)


def _plate(m, mat, outline, y, thickness):
    """Extrude a convex counterclockwise outline in local X,Z."""
    n = len(outline)
    points = [(x, y+d*thickness/2, z) for d in SIDES for x,z in outline]
    faces = [tuple(range(n)), tuple(reversed(range(n,2*n)))]
    faces.extend((i,i+n,n+(i+1)%n,(i+1)%n) for i in range(n))
    m.surface(mat, points, faces)


def _bolt(m, x, y, z, r=.032, mat="face_zinc"):
    m.tube(mat, (x,y+.006,z), (x,y-r*.64,z), r, 6)


def _deck_models(city):
    # Interleaved steel fingers over a dark elastomer trough. The existing
    # paint is up to 30 mm proud of the roadway, so the cap clears it.
    m = city.model("SpanExpansion")
    m.block("rubber",(0,0,.018),(.48,10.5,.037))
    for d in SIDES:
        m.block("face_steel",(d*.195,0,.025),(.127,10.5,.035))
        for i in range(20):
            for j in range(2):
                y = -.5*10.5+(2*i+j+(.5+.25*d))*.2625
                m.block("face_zinc",(d*.026,y,.032),(.22,.103,.026))
            y = (i-9.5)*.525
            m.tube("dark",(d*.199,y,.041),(d*.199,y,.048),.032,6)

    # Folded double-wave crash rail. Both skins and all creases run the
    # whole length of a panel. Posts hide the open cut ends.
    m = city.model("SpanGuard")
    profile = ((.025,.17),(.025,.137),(-.063,.079),(-.063,.044),(.006,0),
               (-.063,-.044),(-.063,-.079),(.025,-.137),(.025,-.17))
    path = list(profile)+[(y+.009,z) for y,z in reversed(profile)]
    n = len(path)
    verts = [(x,y,z) for x in (-.5,.5) for y,z in path]
    m.surface("face_zinc",verts,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    m.block("face_steel",(0,.084,.396),(1,.062,.052))

    m = city.model("SpanGuardPost")
    m.block("face_steel",(0,.085,.61),(.112,.101,1.16))
    m.block("dark",(0,.09,.039),(.291,.266,.068))
    m.block("face_steel",(0,.201,.495),(.089,.18,.144))
    m.block("face_zinc",(0,.022,.775),(.142,.047,.36))
    for h in (.706,.832):
        _bolt(m,0,-.067,h,.026,"dark")
    for d in SIDES:
        m.tube("face_zinc",(d*.099,.084,.061),(d*.099,.084,.096),.028,6)
    m.block("dark",(0,.018,1.166),(.146,.052,.179))
    m.block("old_paint",(0,-.012,1.181),(.103,.016,.101))

    m = city.model("SpanScupper")
    m.block("face_steel",(0,0,.015),(.86,.432,.042),bevel=.012)
    m.block("rubber",(0,0,.036),(.767,.339,.012))
    for i in range(-6,7):
        m.block("face_zinc",(i*.057,0,.043),(.021,.34,.013))
    m.block("face_steel",(0,0,.046),(.78,.028,.012))
    # Elbow on the outside of the girder and a rolled discharge lip.
    m.tube("face_steel",(0,.88,-.357),(0,1.184,-.357),.11,10)
    m.tube("face_steel",(0,1.166,-.357),(0,1.166,-2.23),.099,10)
    for z in (-.357,-.862,-1.624,-2.22):
        m.tube("face_zinc",(0,1.166,z-.044),(0,1.166,z+.042),.128,10)
    m.tube("rubber",(0,1.166,-2.26),(0,1.166,-2.273),.092,10)
    m.block("face_steel",(0,.972,-.862),(.143,.402,.09))

    m = city.model("SpanGirder")
    for z in (-.908,-1.994):
        m.block("face_steel",(0,0,z),(1,.434,.102))
    m.block("rust",(0,0,-1.45),(1,.102,1.03))
    for d in SIDES:
        m.beam("face_steel",(d*.49,.079,-1.95),(0,.079,-.951),.079,.108)
        m.block("face_steel",(d*.478,.061,-1.45),(.038,.28,1.01))
    m.block("face_zinc",(0,.141,-1.11),(.129,.06,.242))

    # Small suspension sockets have separate eye plates, cross pin, lock
    # nuts and tension sleeves. The floor plate sits outside the walk line.
    m = city.model("SpanClevis")
    m.block("face_steel",(0,0,.07),(.416,.336,.139),bevel=.018)
    for d in SIDES:
        _plate(m,"rust",[(-.149,.13),(.149,.13),(.079,.462),(-.079,.462)],d*.092,.057)
        for k in SIDES:
            m.tube("face_zinc",(d*.161,k*.116,.119),(d*.161,k*.116,.171),.028,6)
    m.tube("face_steel",(0,-.162,.36),(0,.162,.36),.068,10)
    _bolt(m,0,-.153,.36,.049)
    m.tube("face_zinc",(0,0,.347),(0,0,.787),.067)
    for z in (.536,.732):
        m.tube("face_steel",(0,0,z),(0,0,z+.078),.087,6)

    m = city.model("SpanSwage")
    m.tube("face_steel",(-.5,0,0),(.5,0,0),.068,10)
    for x in (-.426,-.224,.259,.398):
        m.tube("face_zinc",(x-.045,0,0),(x+.045,0,0),.085,10)
    m.tube("brass",(-.15,0,0),(-.081,0,0),.073,6)

    m = city.model("SpanCableBand")
    # Overlap the old square knuckle with twin cheeks. Leave the main
    # cable path free at both ends even on the steep back stays.
    for s in SIDES:
        m.block("face_steel",(0,s*.213,0),(.448,.072,.472),bevel=.014)
        for x in (-.143,.143):
            for h in (-.133,.133):
                m.tube("face_zinc",(x,s*.241,h),(x,s*.277,h),.037,6)
    m.block("rust",(0,0,-.158),(.27,.391,.143))
    m.tube("face_steel",(0,0,-.221),(0,0,-.476),.091)
    m.tube("face_zinc",(0,0,-.46),(0,0,-.52),.102,6)


def _brooklyn_models(city):
    m = city.model("SpanPlanks")
    for i in range(10):
        x = (i-4.5)*.2
        m.block("face_wood" if i not in (1,7) else "wood",(x,0,.008),(.195,2.966,.026))
        for d in SIDES:
            m.tube("dark",(x,d*1.295,.018),(x,d*1.295,.025),.018,6)
    for d in SIDES:
        m.block("face_steel",(0,d*1.49,.014),(1.997,.033,.037))
        m.block("dark",(0,d*1.295,.002),(1.999,.14,.01))

    m = city.model("SpanBrookLintel")
    # Negative Y points away from the tower. Existing header begins at
    # 5.035 m. Keep even the lamp guards higher than the knee braces.
    for z in (5.115,6.391):
        m.block("face_steel",(0,-2.478,z),(14.49,.065,.084))
    for i in range(-7,8):
        m.block("face_steel",(i,-2.408,5.747),(.149,.128,1.156))
        for z in (5.238,5.403,6.081,6.236):
            _bolt(m,i,-2.47,z,.035)
    for d in SIDES:
        m.block("dark",(d*1.35,-2.061,4.991),(1.12,.45,.15),bevel=.04)
        m.block("warm",(d*1.35,-2.061,4.919),(.858,.286,.025))
        for n in range(-2,3):
            m.block("face_zinc",(d*1.35+.161*n,-2.061,4.903),(.021,.318,.025))
        for x in (4.18,5.42):
            m.block("old_paint",(d*x,-2.482,5.723),(.82,.029,.36))
            m.block("dark",(d*x,-2.507,5.723),(.13,.035,.364),rot=(0,d*29,0))

    m = city.model("SpanBrookCornice")
    for z in (24.38,26.81):
        m.block("face_concrete",(0,-2.444,z),(18.17,.295,.143))
    for z in (24.679,26.51):
        m.block("brass",(0,-2.665,z),(8.715,.073,.051))
    for i in range(-14,15):
        m.block("ceramic",(i*.616,-2.456,26.68),(.224,.248,.211))
    for d in SIDES:
        m.block("brass",(d*4.311,-2.665,25.597),(.064,.073,1.86))
        for i in range(4,8):
            x = d*1.16*i
            for z in (24.849,26.461):
                m.block("face_ashlar",(x,-2.474,z),(.515,.28,.206),bevel=.031)
            m.block("ceramic",(x,-2.529,25.652),(.18,.055,1.41))
        # Recessed bronze rosette in the central spandrel above each arch.
        x = d*3.815
        _plate(m,"ceramic",[(x-.227,21.93),(x+.227,21.93),(x+.43,23.691),(x-.43,23.691)],
               -2.538,.212)
        for y,r,mat in ((-2.665,.31,"face_ashlar"),(-2.71,.238,"brass"),(-2.741,.167,"dark")):
            m.tube(mat,(x,y+.068,23.124),(x,y,23.124),r,12)
        for i in range(6):
            angle = tau*i/6
            _bolt(m,x+.101*cos(angle),-2.743,23.124+.101*sin(angle),.043,"brass")

    m = city.model("SpanBrookSaddle")
    for s in SIDES:
        m.block("face_steel",(0,s*.57,0),(3.54,.09,.768),bevel=.032)
        m.block("face_zinc",(0,s*.57,.397),(3.52,.177,.087))
        for i in range(-4,5):
            m.tube("face_zinc",(i*.352,s*.61,.098),(i*.352,s*.661,.098),.07,6)
    for x in (-.85,0,.85):
        m.block("rust",(x,0,.398),(.164,1.24,.241))


def _steel_models(city):
    m = city.model("SpanGusset")
    # A through-pin joins the lattice diagonals at each change of chord.
    outline = [(-.613,-.315),(-.238,-.545),(.238,-.545),(.613,-.315),(.613,.292),
               (.335,.441),(-.335,.441),(-.613,.292)]
    for s in SIDES:
        _plate(m,"face_steel",outline,s*.262,.066)
        for x,z in ((-.453,-.218),(-.453,.19),(-.254,.317),(.254,.317),
                    (.453,.19),(.453,-.218),(0,-.408)):
            m.tube("face_zinc",(x,s*.293,z),(x,s*.331,z),.046,6)
    m.tube("rust",(0,-.324,0),(0,.324,0),.136,10)
    _bolt(m,0,-.322,0,.09)

    m = city.model("SpanLacing")
    # Unit X aligns with each diagonal of the web, on its road-facing skin.
    for d in SIDES:
        m.block("face_steel",(0,0,d*.127),(1,.059,.035))
    for i in range(10):
        h = .122 if i%2 else -.122
        m.beam("face_zinc",(-.5+.1*i,-.014,h),(-.4+.1*i,-.014,-h),.021,.04)

    m = city.model("SpanTowerShoe")
    m.block("face_steel",(0,0,.16),(2.96,2.704,.318),bevel=.043)
    m.block("dark",(0,0,.497),(2.674,2.36,.43))
    for d in SIDES:
        m.block("face_zinc",(d*1.09,-1.084,3.267),(.135,.212,3.516))
        for j in range(-3,4):
            m.tube("face_zinc",(d*1.397,j*.352,.313),(d*1.397,j*.352,.393),.061,6)
        m.beam("face_steel",(d*1.041,-1.083,1.783),(-d*1.041,-1.083,4.718),.093,.122)
        # Through plates face both approaches. Split the central web around
        # the old tower strap and turn a short angle round each outer arris.
        for side in SIDES:
            m.block("face_steel",(d*1.193,side*.899,3.213),(.105,.151,3.245))
            for z in (1.532,2.843,4.817):
                u = 1.362 if z<1.7 else 1.219
                m.block("face_steel",(d*u,side*.594,z),(.084,.799,.188))
                for y in (.29,.593,.895):
                    m.tube("face_zinc",(d*(u+.032),side*y,z),(d*(u+.076),side*y,z),.042,6)
            m.block("dark",(d*1.369,side*.756,.897),(.112,.634,.648),bevel=.028)
            for j in range(3):
                m.block("old_paint",(d*1.432,side*.756,.694+j*.206),(.024,.431,.086))
    m.block("dark",(0,-1.263,1.014),(1.576,.078,.699),bevel=.025)
    m.block("old_paint",(0,-1.308,1.264),(1.339,.036,.068))
    m.sign("enamel","LIFT  POINT",(0,-1.314,.997),.142)
    for z in (1.711,2.838,4.81):
        m.block("face_steel",(0,-1.14,z),(2.418,.148,.215))
        for i in range(-3,4):
            _bolt(m,i*.32,-1.212,z,.048)

    m = city.model("SpanGallery")
    m.block("face_steel",(0,0,0),(3.477,3.38,.19))
    for d in SIDES:
        for s in SIDES:
            m.beam("face_steel",(d*1.072,s*.876,-1.335),(d*1.66,s*1.626,-.079),.142)
        for z in (.607,1.016):
            m.block("face_zinc",(d*1.635,0,z),(.052,3.271,.051))
            m.block("face_zinc",(0,d*1.637,z),(3.231,.052,.053))
        for x in (-1.63,0,1.63):
            m.block("face_steel",(x,d*1.634,.514),(.079,.081,1.025))

    # Three metre maintenance bay. The cage runs outboard of both the
    # original cover plates and the new platforms. A splice strap and two
    # folded corner angles continue the vertical steelwork up the shaft.
    m = city.model("SpanLadder")
    for d in SIDES:
        m.block("face_zinc",(.751+d*.354,1.816,1.5),(.062,.082,3))
        m.block("face_steel",(d*1.071,1.012,1.5),(.168,.132,3))
        for z in (.637,2.112):
            m.block("face_steel",(.751+d*.354,1.388,z),(.091,.849,.082))
            m.beam("face_steel",(.751+d*.354,1.021,z-.351),
                   (.751+d*.354,1.646,z),.061)
    for i in range(10):
        z = .148+.3*i
        m.tube("face_zinc",(.386,1.819,z),(1.111,1.819,z),.031,6)
    for z in (.637,2.112):
        arc = [(.751+.492*cos(tau*i/16),1.811+.596*sin(tau*i/16),z) for i in range(9)]
        for a,b in zip(arc,arc[1:]):
            m.tube("old_paint",a,b,.031,6)
        m.block("face_steel",(.751,1.786,z),(1.045,.037,.053))
    for i in (2,4,6):
        x,y,_ = arc[i]
        m.block("face_steel",(x,y,1.5),(.038,.036,3))
    m.block("face_steel",(0,1.051,.655),(2.308,.127,.217))
    for i in range(-4,5):
        m.tube("face_zinc",(i*.231,1.103,.655),(i*.231,1.158,.655),.039,6)

    m = city.model("SpanCrosshead")
    for z in (0,-.748):
        m.block("face_steel",(0,0,z),(11.58,.311,.154))
    for i in range(-7,7):
        z = -.749 if i%2 else 0
        m.beam("rust",(i*.814,0,z),((i+1)*.814,0,-.749-z),.135)
    for d in SIDES:
        m.beam("face_steel",(d*5.778,0,-2.161),(d*3.684,0,-.713),.195)
        for i in (1,3,5):
            m.block("face_zinc",(d*i*.814,-.15,-.738),(.19,.082,.204))

    m = city.model("SpanMainRope")
    m.tube("face_steel",(-.5,0,0),(.5,0,0),.163,10)
    m = city.model("SpanDropper")
    m.tube("face_zinc",(-.5,0,0),(.5,0,0),.049,6)

    # Twin legs straddle the Williamsburg suspension plane. The pre-existing
    # load-bearing truss is left inboard and retains its original silhouette.
    m = city.model("SpanStanchion")
    for d in SIDES:
        m.beam("face_steel",(d*1.184,0,-.279),(d*.697,0,24.576),.401,.392)
    for i in range(8):
        z = 3.06*i
        width = 1.183-.061*i
        m.block("face_steel",(0,0,z),(2*width+.22,.428,.246))
        for d in SIDES:
            m.beam("rust",(d*width,0,z),(-d*(width-.061),0,z+3.06),.176)
            m.block("face_zinc",(d*width,0,z),(.453,.522,.443))
    m.block("face_steel",(0,0,25.132),(1.277,.616,.523),bevel=.086)

    # The narrower Harlem crossings share the riveted web, but not their
    # machinery. Macombs and University Heights have a central swing bearing.
    m = city.model("SpanTurntable")
    m.tube("face_concrete",(0,0,-10.503),(0,0,-3.359),4.107,20)
    for z,r,h,mat in ((-3.396,4.36,.31,"face_steel"),(-3.098,4.16,.496,"rust"),
                      (-2.608,4.36,.271,"face_steel"),(-2.348,4.57,.316,"face_zinc")):
        m.tube(mat,(0,0,z),(0,0,z+h),r,24)
    for i in range(36):
        a = tau*i/36
        m.block("face_steel",(4.17*cos(a),4.17*sin(a),-2.852),
                (.224,.192,.487),rot=(0,0,10*i))

    m = city.model("SpanWatch")
    # Operator's lookout with a red pyramidal cap.
    m.block("face_concrete",(0,0,-3.426),(2.46,2.46,13.303),bevel=.135)
    m.block("face_steel",(0,0,3.272),(2.792,2.792,.313))
    m.block("dark",(0,0,4.017),(2.198,2.198,1.328))
    for z in (-4.6,-2.71,-.72,.653,2.718):
        m.block("concrete_dark",(0,0,z),(2.606,2.606,.226),bevel=.044)
    for yaw in (0,90,180,270):
        a = tau*yaw/360
        def wall(x,y,z):
            return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z
        for d in SIDES:
            m.block("ceramic",wall(d*.91,-1.23,.879),(.215,.139,4.514),rot=(0,0,yaw))
        m.block("face_steel",wall(0,-1.227,1.76),(1.061,.113,1.229),rot=(0,0,yaw))
        m.block("dark",wall(0,-1.287,1.763),(.893,.085,.935),rot=(0,0,yaw))
        for i in range(5):
            m.block("face_zinc",wall(0,-1.371,1.451+.157*i),(.872,.168,.055),rot=(23,0,yaw))
        m.block("face_concrete",wall(0,-1.276,1.125),(1.275,.271,.149),rot=(0,0,yaw))
    for d in SIDES:
        for i in (-1,0,1):
            m.block("face_zinc",(i*1.084,d*1.095,4.017),(.082,.086,1.297))
        m.block("face_zinc",(d*1.102,0,4.017),(.079,.078,1.29))
    m.block("face_steel",(0,0,4.714),(2.733,2.733,.174))
    roof = [(-1.438,-1.438,4.788),(1.438,-1.438,4.788),
            (1.438,1.438,4.788),(-1.438,1.438,4.788),(0,0,6.137)]
    m.surface("oxblood",roof,[(i,(i+1)%4,4) for i in range(4)])
    for p in roof[:4]:
        m.beam("face_steel",p,roof[4],.067)
    m.tube("brass",(0,0,6.075),(0,0,6.577),.098)

    # Broadway carries the elevated 1 line above the roadway. Hoist sheaves
    # and the two uprights belong at the sides, outside its rolling envelope.
    m = city.model("SpanLift")
    for d in SIDES:
        m.block("face_steel",(d*.998,0,5.084),(.352,.514,10.305))
        m.tube("rubber",(d*.816,.335,1.119),(d*.816,.335,10.672),.062)
    for j in range(8):
        m.beam("rust",((-1)**j,0,1.21*j),((-1)**(j+1),0,1.21*(j+1)),.188)
    m.block("face_steel",(0,0,9.941),(2.82,1.144,.454))
    m.tube("face_steel",(0,-.327,10.684),(0,.411,10.684),.938,16)
    m.tube("old_paint",(0,-.354,10.684),(0,.446,10.684),.827,16)
    m.tube("dark",(0,-.389,10.684),(0,.476,10.684),.703,16)
    for i in range(4):
        a = tau*i/8
        m.beam("face_zinc",(-.704*cos(a),-.405,10.684-.704*sin(a)),
               (.704*cos(a),-.405,10.684+.704*sin(a)),.067)
    m.tube("rust",(0,-.512,10.684),(0,.52,10.684),.224,10)

    m = city.model("SpanGateway")
    m.block("face_concrete",(0,0,-5.28),(2.061,2.113,10.582))
    m.block("face_ashlar",(0,0,-.42),(2.517,2.48,.744),bevel=.069)
    m.block("face_concrete",(0,0,3.354),(1.612,1.766,6.739),bevel=.084)
    for z,w,h in ((.322,2.247,.657),(.772,2.056,.289),(5.449,1.883,.189),
                  (6.504,1.945,.192),(6.826,2.226,.342),(7.116,1.722,.242)):
        m.block("ceramic",(0,0,z),(w,w,h),bevel=.052)
    for d in SIDES:
        m.block("face_ashlar",(0,d*.891,3.207),(1.165,.072,3.988))
        for i in range(5):
            m.tube("ceramic",((i-2)*.221,d*.928,1.494),((i-2)*.221,d*.928,4.935),.084,8)
        m.block("brass",(0,d*.894,5.965),(.756,.068,.593))
    m.tube("face_steel",(0,0,7.222),(0,0,7.741),.262)
    m.tube("warm",(0,0,7.587),(0,0,8.106),.167)
    m.tube("face_steel",(0,0,8.079),(0,0,8.154),.28)


def _bore_models(city):
    m = city.model("BorePortal")
    # Frame the existing route name and the pair of working signal lenses.
    # Datum is the road at the bottom of the ramp. Soffit starts at +3.23.
    m.block("face_concrete",(0,-.13,4.95),(9.56,1.02,.32),bevel=.065)
    m.block("face_steel",(0,-.43,4.729),(9.22,.252,.11))
    # Allow for the rising ramp under the projecting front edge of the trim.
    m.block("face_zinc",(0,-.423,3.428),(8.81,.168,.103))
    for side in SIDES:
        m.block("face_concrete",(side*4.132,-.38,1.697),(.812,.786,3.469),bevel=.055)
        m.block("face_concrete",(side*4.187,-.484,4.002),(.694,.502,1.705),bevel=.046)
        for z in (.52,2.961,3.312,4.499):
            m.block("concrete_dark",(side*4.14,-.455,z),(.898,.735,.165))
        m.block("dark",(side*3.54,-.42,3.969),(.561,.065,.634))
        m.block("face_steel",(side*3.54,-.616,4.261),(.54,.463,.071))
        for d in SIDES:
            x = side*3.54+d*.232
            m.block("face_steel",(x,-.573,4.086),(.034,.373,.311))
            _bolt(m,x,-.455,3.739)
        x = side*4.11
        m.block("dark",(x,-.799,1.715),(.481,.077,2.138))
        for i in range(5):
            m.block("old_paint",(x,-.839,.875+.415*i),(.456,.019,.174),rot=(0,side*28,0))
        for i in range(1,8):
            m.block("face_zinc",(side*(i-.5)*.405,-.424,4.591),(.225,.076,.097))

    m = city.model("BoreDrain")
    # Origin at the wall centre line. The inside edge stays 11 cm beyond
    # the edge stripe. The same section follows both sloping approaches.
    m.block("concrete_dark",(0,-.485,.055),(1,.728,.129))
    m.block("face_steel",(0,-.718,.122),(.997,.219,.024))
    for i in range(14):
        m.block("rubber",((i-6.5)/14,-.718,.136),(.042,.156,.009))
    m.block("face_zinc",(0,-.367,1.031),(1,.074,.114))
    m.block("dark",(0,-.356,.926),(1,.055,.051))
    for i in (-.36,.36):
        _bolt(m,i,-.399,1.033,.032,"dark")

    m = city.model("BoreConduit")
    # Long feeder cables tuck above the existing light brackets.
    for y,r,mat in ((-.823,.065,"rubber"),(-.666,.055,"face_zinc"),(-.521,.075,"rust")):
        m.tube(mat,(-.5,y,3.57),(.5,y,3.57),r)
    for x in (-.426,-.162,.162,.426):
        m.block("face_steel",(x,-.694,3.467),(.012,.524,.068))
        for y in (-.931,-.454):
            m.block("face_zinc",(x,y,3.69),(.009,.04,.448))

    m = city.model("BoreBallast")
    # Cage fits the original 740 x 340 mm fittings. The light source and
    # lens still use the same switching circuit if the ballast fails.
    m.block("face_steel",(0,-.595,3.187),(.924,.567,.074),bevel=.021)
    for s in SIDES:
        m.block("face_steel",(s*.406,-.65,3.079),(.068,.411,.189))
        _bolt(m,s*.406,-.855,3.069,.023)
    for x in (-.269,0,.269):
        m.block("face_zinc",(x,-.837,3.069),(.017,.021,.181))
        m.block("face_zinc",(x,-.658,2.979),(.017,.38,.016))
    m.block("dark",(0,-.569,2.294),(.229,.081,.598))
    m.block("old_paint",(0,-.611,2.296),(.111,.018,.344))
    for z in (.315,1.364,2.789):
        m.block("face_steel",(0,-.55,z),(.415,.087,.132))
        for d in SIDES:
            _bolt(m,d*.146,-.591,z)

    m = city.model("BoreFan")
    # Silencer, actuator hub and pitched impeller at both ends of the drum.
    # The bottom of the assembly is 3.24 m above the bore floor.
    m.tube("face_steel",(-1.251,0,0),(1.251,0,0),.263,18)
    for d in SIDES:
        m.block("face_steel",(d*.716,0,.333),(.145,.875,.094))
        for s in SIDES:
            m.beam("face_zinc",(d*.716,s*.382,.328),(d*.716,s*.115,-.177),.055)
            m.tube("dark",(d*.712,s*.342,.259),(d*.712,s*.342,.31),.051,6)
        for x,r,mat in ((.716,.29,"face_zinc"),(1.135,.272,"old_paint"),
                        (1.252,.3,"face_zinc"),(1.322,.269,"dark")):
            m.tube(mat,(d*(x-.045),0,0),(d*(x+.045),0,0),r,18)
        for i in range(8):
            angle = tau*i/8
            m.block("face_zinc",(d*1.383,.158*cos(angle),.158*sin(angle)),
                    (.031,.177,.084),rot=(45*i+23,0,0))
        m.tube("face_steel",(d*1.341,0,0),(d*1.448,0,0),.087,10)
        m.tube("old_paint",(d*1.436,0,0),(d*1.477,0,0),.058,6)

    m = city.model("BoreTile")
    # Speckled ceramic wainscot. One metre repeats, with recessed joints.
    m.block("concrete_dark",(0,0,1.845),(.999,.033,2.746))
    for j in range(6):
        for i in range(4):
            mat = "ceramic" if (i,j)!=(2,2) else "face_concrete"
            m.block(mat,(-.375+i*.25,-.026,1.31+j*.25),(.245,.037,.244))
    m.block("face_steel",(0,-.024,2.739),(1,.049,.067))

    for tag,colour in (("Battery","jade"),("Midtown","old_paint")):
        m = city.model("Bore"+tag)
        m.block(colour,(0,0,2.896),(1,.042,.234))
        m.block("enamel",(0,-.006,3.06),(1,.046,.043))

    m = city.model("BoreCallBox")
    m.block("dark",(0,-.14,1.748),(.772,.231,1.126),bevel=.038)
    m.block("oxblood",(0,-.25,1.747),(.74,.087,1.068),bevel=.018)
    m.block("enamel",(0,-.3,2.085),(.617,.025,.211))
    m.sign("dark","SOS",(0,-.317,2.084),.139)
    m.block("dark",(-.07,-.289,1.604),(.376,.11,.551))
    for d in SIDES:
        m.block("rubber",(-.072,-.365,1.595+d*.172),(.17,.088,.112),bevel=.034)
        m.block("face_zinc",(-.357,-.277,1.75+d*.363),(.061,.07,.154))
    m.block("rubber",(-.072,-.395,1.594),(.086,.059,.361),bevel=.019)
    for j in range(6):
        m.block("dark",(.205,-.304,1.52+.043*j),(.153,.028,.017))
    m.tube("old_paint",(.206,-.293,1.859),(.206,-.345,1.859),.055)
    for d in SIDES:
        m.tube("face_steel",(d*.227,-.139,2.248),(d*.227,-.139,3.78),.032)
        m.tube("face_steel",(d*.227,-.139,3.75),(d*.227,-.512,3.75),.032)

    m = city.model("BoreRiser")
    m.tube("oxblood",(0,-.271,.08),(0,-.271,3.879),.083,12)
    for z in (.304,.816,1.276,2.527,3.312):
        m.block("face_steel",(0,-.134,z),(.179,.303,.077))
        m.tube("face_zinc",(0,-.271,z-.037),(0,-.271,z+.037),.111,10)
    m.tube("brass",(0,-.273,1.592),(0,-.525,1.592),.036)
    def spoke(a):
        return .211*cos(a),-.503,1.592+.211*sin(a)
    for i in range(12):
        p = spoke(tau*i/12)
        m.tube("oxblood",p,spoke(tau*(i+1)/12),.023,6)
        if i in (0,3):
            m.tube("oxblood",spoke(tau*(i+6)/12),p,.017,6)
    m.tube("brass",(0,-.278,1.993),(.281,-.278,1.993),.057)
    m.tube("dark",(.281,-.271,1.993),(.281,-.389,1.993),.133,12)
    m.tube("enamel",(.281,-.377,1.993),(.281,-.396,1.993),.107,12)
    m.beam("dark",(.258,-.405,1.979),(.331,-.405,2.058),.018)
    for i in range(6):
        a = tau*i/10
        _bolt(m,.281+.087*cos(a),-.397,1.993+.087*sin(a),.011,"dark")

    m = city.model("BoreIntake")
    m.block("face_concrete",(0,0,.219),(4.363,3.111,.456),bevel=.06)
    m.block("dark",(0,0,1.436),(3.786,2.582,2.186))
    m.block("face_steel",(0,0,2.558),(4.198,2.935,.218),bevel=.057)
    for d in SIDES:
        for j in range(11):
            z = .559+j*.175
            m.block("face_zinc",(0,d*1.329,z),(3.799,.177,.073),rot=(-d*33,0,0))
            m.block("face_zinc",(d*1.933,0,z),(.181,2.599,.07),rot=(0,d*33,0))
        for x in (-1.874,-.635,.635,1.874):
            m.block("face_steel",(x,d*1.375,1.43),(.123,.16,2.055))
    m.block("face_steel",(0,0,2.721),(2.39,1.54,.14))
    m.block("old_paint",(0,0,2.807),(.819,.902,.056))


class _Span:
    """Longitudinal, transverse and elevation coordinates from the first bank."""
    def __init__(self,city,a,b):
        self.city = city
        self.x,self.y = plan.metres(a)
        end,north = plan.metres(b)
        self.length = hypot(end-self.x,north-self.y)
        self.yaw = 90 if self.x==end else 0

    def p(self,s,t,z):
        return (self.x-t,self.y+s,z) if self.yaw else (self.x+s,self.y+t,z)

    def put(self,model,s,t,z,yaw=0,reach=75,scale=1):
        self.city.place(model,self.p(s,t,z),yaw=self.yaw+yaw,scale=scale,reach=reach)

    def run(self,model,a,b,side=1,reach=75):
        if side<0:
            a,b = b,a
        self.city.aligned(model,self.p(*a),self.p(*b),reach=reach)


def _deck(span,style):
    length = span.length
    gothic = style=="gothic"
    inset = length*.215
    # Never carry the new crash barrier through a steel tower pedestal.
    edges = [(6.2,length-6.2)]
    if style=="steel":
        edges = [(6.2,inset-1.49),(inset+1.49,length-inset-1.49),
                 (length-inset+1.49,length-6.2)]
    for side in SIDES:
        yaw = 0 if side>0 else 180
        for lo,hi in edges:
            count = max(1,round((hi-lo)/(2 if gothic else 3)))
            for i in range(count+1):
                s = lo+(hi-lo)*i/count
                span.put("SpanGuardPost",s,side*5.382,0,yaw,58)
                if i:
                    span.run("SpanGuard",(last,side*5.382,.77),(s,side*5.382,.77),side,92)
                last = s
        # Expose the edge of the web below the old deck, including stiffeners.
        bays = max(1,round((length-12)/4))
        for i in range(bays):
            s = 6+(length-12)*(i+.5)/bays
            span.put("SpanGirder",s,side*5.827,0,yaw,104,((length-12)/bays,1,1))
            if i%4==1 and all(abs(s-t)>4.7 for t in (inset,length-inset)):
                span.put("SpanScupper",s,side*5.069,0,yaw,55)
    for s in (8.56,length-8.56):
        span.put("SpanExpansion",s,0,0,reach=43)
    if length>=130 and not gothic:
        for s in (inset+3.224,length-inset-3.224):
            span.put("SpanExpansion",s,0,0,reach=43)


def _brooklyn(span):
    right = span.length-6
    towers = (32,span.length-32)
    for s in towers:
        for side in SIDES:
            for name in ("SpanBrookCornice","SpanBrookLintel"):
                span.put(name,s,0,0,side*90,139)
    # Stop the promenade on either side of the two expansion joints.
    for i in range(63):
        span.put("SpanPlanks",10+i*2,0,0,reach=62)
    for side in SIDES:
        yaw = 0 if side>0 else 180
        for width in (1.94,5.79):
            t = side*width
            for s in towers:
                span.put("SpanBrookSaddle",s,t,28.03,reach=138)
                for d in SIDES:
                    length = min(s-6 if d<0 else right-s,38)
                    for i in range(1,11):
                        toe = (s+d*length*(.27+.07*i),t,.64 if width<2 else 2.23)
                        ray = unit(sub((s+1.5*d,t,27.92),toe))
                        span.run("SpanSwage",toe,add(toe,mul(ray,.63)),reach=53)
            for start,end in ((6,towers[0]),towers,(towers[1],right)):
                n = round((end-start)/2)
                for j in range(1,n):
                    f = j/n
                    mid = (start,end)==towers
                    k = abs(2*f-1) if mid else (f if start==6 else 1-f)
                    z = 5.87 if mid else 1.62
                    z += (28.38-z)*(cosh(k)-1)/(cosh(1)-1)
                    s = start+f*(end-start)
                    # Keep the severed hangers severed, including the loose end.
                    if (j+side)%13==0:
                        continue
                    span.put("SpanCableBand",s,t,z,yaw,72)
                    if width<2:
                        span.put("SpanClevis",s,t,0,yaw,45)


def _suspension(span):
    length = span.length
    inset = length*.215
    high = 54 if length>220 else 34
    for s in (inset,length-inset):
        for side in SIDES:
            yaw = 0 if side>0 else 180
            span.put("SpanTowerShoe",s,side*5.85,0,yaw,82)
            for z in (.54*high,high-4):
                span.put("SpanGallery",s,side*5.85,z+.709,yaw,148)
            height = high-4+.709+1.062-1.62
            count = round(height/3)
            for j in range(count):
                span.put("SpanLadder",s,side*5.85,1.62+height*j/count,yaw,97,
                         (1,1,height/(3*count)))
            for i in range(3):
                lo,hi = 5+i*(high-9)/3,5+(i+1)*(high-9)/3
                for d in SIDES:
                    span.run("SpanLacing",(s+d*1.076,side*4.813,lo),
                             (s+d*1.076,side*4.813,hi),side,94)
    for side in SIDES:
        t = side*5.74
        yaw = 0 if side>0 else 180
        for index,(lo,hi) in enumerate(((6,inset),(inset,length-inset),(length-inset,length-6))):
            count = max(6,round((hi-lo)/4.5))
            for i in range(1,count):
                f = i/count
                v = (1-.74*4*f*(1-f)) if index==1 else (f if index==0 else 1-f)
                x = lo+(hi-lo)*f
                span.put("SpanCableBand",x,t,1+v*(high-1),yaw,91)
                span.put("SpanClevis",x,t,.589,yaw,51)


def _truss(span,name):
    length = span.length
    count = max(6,round(length/6))
    nodes = []
    for i in range(count+1):
        f = i/count
        s = 6+f*(length-12)
        z = 3+11*max(0,1-min(abs(f-.215),abs(f-.785))/.31)
        nodes.append((s,z))
        # Broad cross members are restricted to the high shoulders. The
        # upper 1 train on Broadway has its own uninterrupted clearance.
        if i%2==0 and z>9.5 and name!="Broadway":
            span.put("SpanCrosshead",s,0,z,90,139)
        for side in SIDES:
            yaw = 0 if side>0 else 180
            span.put("SpanGusset",s,side*5.74,z,yaw,89)
            span.put("SpanGusset",s,side*5.74,.596,yaw,66)
            if i:
                prev,h = nodes[i-1]
                t = side*5.543
                span.run("SpanLacing",(prev,t,0 if i%2==0 else h),
                         (s,t,z if i%2==0 else 0),side,86)
    if name in ("Macombs Dam","University Heights"):
        span.put("SpanTurntable",length/2,0,0,reach=138)
        for side in SIDES:
            span.put("SpanWatch",length*(.215 if side<0 else .785),side*7.82,0,reach=145)
    elif name=="Broadway":
        for s in (length*.215,length*.785):
            for side in SIDES:
                span.put("SpanLift",s,side*6.584,0,180 if side<0 else 0,137)
    elif name=="Williamsburg":
        # Retain the heavy stiffening web. Thread the suspension system on
        # its outer face, clear of both the original gussets and the L train.
        k = round(count*.215)
        for side in SIDES:
            t = side*6.287
            points = []
            for i,(s,h) in enumerate(nodes):
                if k<=i<=count-k:
                    z = 11.111+14.22*((2*i-count)/(count-2*k))**2
                else:
                    z = 1.43+23.901*min(i,count-i)/k
                points.append((s,t,z))
                if i:
                    span.run("SpanMainRope",points[-2],points[-1],reach=180)
                if i in (k,count-k):
                    span.put("SpanStanchion",s,t,0,reach=180)
                    span.put("SpanGallery",s,t,z-.76,reach=155)
                elif i in (0,count):
                    span.run("SpanMainRope",(s,t,-.68),(s,t,z),reach=140)
                    span.run("SpanMainRope",(s,side*5.75,-.61),(s,t,-.61),reach=140)
                else:
                    span.run("SpanDropper",(s,t,1.05),(s,t,z),reach=142)
                    span.put("SpanCableBand",s,t,z,reach=94)
                    span.run("SpanMainRope",(s,side*5.68,1.09),(s,t,1.09),reach=89)


def _tunnel(span,name):
    floor = -6.7
    left,right = 33,span.length-33
    for s,sign in ((left,-1),(right,1)):
        span.put("BorePortal",s,0,floor,sign*90,121)
    for side in SIDES:
        yaw = 0 if side>0 else 180
        t = side*4
        for start,end,a,b in ((6,left,0,floor),(left,right,floor,floor),(right,span.length-6,floor,0)):
            count = round((end-start)/1.5)
            delta = (end-start)/count
            for i in range(count):
                span.run("BoreDrain",(start+i*delta,t,a+(b-a)*i/count),
                         (start+(i+1)*delta,t,a+(b-a)*(i+1)/count),side,61)
        for i in range(int(left),int(right)):
            span.put("BoreTile",i+.5,side*3.72,floor,yaw,48)
        stripe = "BoreBattery" if name=="Battery" else "BoreMidtown"
        for j in range(int((right-left)/3)):
            span.put(stripe,left+j*3+1.5,side*3.676,floor,yaw,80,(3,1,1))
        for j in range(int((right-left)/6)):
            span.run("BoreConduit",(left+6*j,t,floor),(left+6*j+6,t,floor),side,90)
        for j,s in enumerate(range(34,int(right),9)):
            span.put("BoreBallast",s,t,floor,yaw,62)
            if s+1.95<right:
                kind = "BoreCallBox" if side==(-1)**(j+1) else "BoreRiser"
                span.put(kind,s+1.207,side*3.687,floor,yaw,53)
            if j%3==1 and s+8<right:
                span.put("BoreFan",s+5.697,side*2.05,floor+3.54,yaw,88)
    # Ventilation houses sit on the exposed tube, between transverse piers
    # of the elevated 4 service at Battery. No new footing in the dry bed.
    for s in (left+13,right-13):
        span.put("BoreIntake",s,0,-2.11,reach=144)


def build(city):
    _deck_models(city)
    _brooklyn_models(city)
    _steel_models(city)
    _bore_models(city)
    for name,(a,b,style) in plan.BRIDGES.items():
        span = _Span(city,a,b)
        _deck(span,style)
        if style=="gothic":
            _brooklyn(span)
        elif style=="steel":
            _suspension(span)
            if name=="Manhattan":
                for d in SIDES:
                    span.put("SpanGateway",7.31,d*6.898,0,-90,137)
        else:
            _truss(span,name)
    for name,(a,b) in plan.TUNNELS.items():
        _tunnel(_Span(city,a,b),name)
