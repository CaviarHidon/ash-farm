"""04 Basin approach, including the two disused quarantine cabins.

The existing Starport slab, lamps, radio racks and counters own their
locations. No collision, live signals or new gate signs are added here.
"""
from math import cos, radians, sin, tan

import ny_plan as plan


SIDES = (-1, 1)


def _wire(m, mat, *points, radius=.015):
    for a,b in zip(points,points[1:]):
        m.tube(mat,a,b,radius,6)


def _pin(m, x, y, z, r=.027, mat="face_zinc"):
    m.tube(mat,(x,y+.005,z),(x,y-r*.7,z),r,6)


def _road(city):
    # Unit-long sections. Local Y points out of the road. The rolled steel
    # lip bridges the gap between the old concrete curb and the top tube.
    m = city.model("CauseRail")
    for y,z,w,h,roll in ((-.028,.066,.091,.014,39),(-.028,-.066,.091,.014,-39),
                         (-.062,0,.017,.079,0),(.01,.121,.018,.066,0),
                         (.01,-.121,.018,.066,0)):
        m.block("face_zinc",(0,y,z),(1,w,h),rot=(roll,0,0))
    m.block("face_steel",(0,.061,0),(1,.042,.156))
    m.block("rust",(0,.046,-.142),(1,.08,.038))

    # Beacon and its original 19 x 20 cm lens remain visible from either end.
    # Here and on the lamp the local +X axis points out of the road.
    m = city.model("CausePost")
    m.block("dark",(0,0,1.082),(.249,.254,.064))
    m.block("face_steel",(0,0,1.246),(.243,.251,.05),bevel=.009)
    for s in SIDES:
        m.block("face_zinc",(s*.107,0,1.168),(.024,.061,.133))
    m.block("face_steel",(-.112,0,.62),(.29,.216,.213))
    m.block("face_steel",(-.257,0,.626),(.052,.277,.369),bevel=.012)
    m.block("face_steel",(-.059,0,.319),(.381,.316,.527))
    m.block("tread",(-.253,0,.324),(.03,.24,.494))
    for y in (-.074,.074):
        for z in (.138,.389,.626):
            m.tube("dark",(-.258,y,z),(-.299,y,z),.026,6)
    for i in range(2):
        m.block("old_paint",(-.272,0,.219+i*.084),(.012,.209,.048),rot=(-22,0,0))

    m = city.model("CauseLamp")
    for z in (1.45,2.42,4.94,6.74):
        m.block("face_steel",(0,0,z),(.232,.255,.121))
        _pin(m,0,-.126,z,.035,"dark")
    m.block("dark",(-.153,0,1.86),(.194,.305,.61),bevel=.021)
    m.block("face_steel",(-.261,0,1.86),(.04,.288,.58))
    for z in (1.697,1.753,1.809):
        m.block("face_zinc",(-.294,0,z),(.037,.201,.021),rot=(0,24,0))
    m.block("yellow",(-.284,0,2.025),(.013,.134,.049))
    _wire(m,"rubber",(-.155,0,2.08),(-.153,0,2.29),(-.104,0,2.42),
          (-.105,0,6.69),(-1.62,0,7.123),(-1.81,0,7.295),radius=.019)
    m.beam("face_steel",(0,0,4.94),(-1.29,0,7.15),.078,.092)
    m.block("face_steel",(-2,0,7.416),(1.168,.428,.179),bevel=.044)
    for s in SIDES:
        m.block("dark",(-2,s*.184,7.294),(1.095,.047,.143))
    for i in range(-3,4):
        m.block("face_zinc",(-2+i*.134,0,7.522),(.036,.337,.062))

    # A graded deck drain with an outlet beneath the side girder.
    m = city.model("CauseDrain")
    m.block("face_steel",(0,0,.011),(1,.49,.04),bevel=.011)
    m.block("rubber",(0,0,.029),(.928,.425,.015))
    for i in range(-7,8):
        m.block("tread",(i*.061,0,.04),(.022,.436,.012))
    for s in SIDES:
        m.block("face_zinc",(0,.159*s,.044),(.95,.029,.012))
    m.tube("face_steel",(0,.762,-.544),(0,1.145,-.544),.105,10)
    m.tube("face_steel",(0,1.145,-.544),(0,1.145,-2.28),.104,10)
    for z in (-.544,-1.05,-2.26):
        m.tube("face_zinc",(0,1.145,z-.035),(0,1.145,z+.036),.132,10)
    m.tube("rubber",(0,1.145,-2.296),(0,1.145,-2.305),.091,10)
    m.block("dark",(0,.947,-1.05),(.112,.391,.079))

    # Narrow compressible joint aligned with the grade at each support.
    m = city.model("CauseJoint")
    m.block("rubber",(0,0,.005),(.278,9.92,.019))
    for s in SIDES:
        m.block("face_steel",(s*.097,0,.013),(.097,9.92,.017))
        m.block("face_zinc",(s*.054,0,.022),(.014,9.92,.009))
        for i in range(-9,10):
            m.tube("dark",(s*.1,.52*i,.019),(s*.1,.52*i,.028),.024,6)

    m = city.model("CauseRib")
    for z in (-.93,-1.946):
        m.block("face_steel",(0,0,z),(1,.448,.134))
    m.block("rust",(0,0,-1.444),(1,.101,.972))
    for s in SIDES:
        m.beam("face_steel",(s*.494,.085,-.987),(0,.085,-1.894),.071,.083)
    m.block("face_steel",(0,.121,-1.465),(.017,.167,.93))
    for z in (-1.176,-1.748):
        m.block("face_zinc",(0,.12,z),(.049,.165,.122))
    m.block("dark",(0,.26,-.664),(.047,.193,.761))
    m.tube("face_zinc",(-.5,.344,-.455),(.5,.344,-.455),.068)
    m.tube("rust",(-.5,.344,-.704),(.5,.344,-.704),.087)

    m = city.model("CauseBearing")
    # Two cross beams running directly through the original paired piers.
    m.block("face_concrete",(0,0,-2.79),(10.91,1.374,.792),bevel=.077)
    for s in SIDES:
        m.beam("face_concrete",(3.36*s,0,-4.86),(5.01*s,0,-2.985),1.11,.58)
        m.block("face_concrete",(3.2*s,0,-4.688),(1.717,2.488,.371),bevel=.044)
        x = 5.178*s
        for z in (-2.364,-2.061):
            m.block("face_steel",(x,0,z),(.542,1.108,.107))
        m.block("rubber",(x,0,-2.199),(.411,.78,.231))
        for i in SIDES:
            for d in SIDES:
                y = i*.457
                m.tube("face_zinc",(x+.17*d,y,-2.35),(x+.17*d,y,-2.262),.048,6)
        for y in (-.56,.56):
            m.block("face_steel",(x,y,-1.475),(.347,.098,1.059))
            for z in (-1.882,-1.175):
                m.tube("face_zinc",(x,y,z),(x+s*.204,y,z),.048,6)


def _drive(city, points):
    # Match lost_city.approach's post spacing, including the shortened
    # final reach. Keep the StationPortal feet clear at both ends.
    x = points[0][0]
    for n,((_,y,z),(_,v,t)) in enumerate(zip(points[1:],points[2:])):
        if n == len(points)-3:
            v -= 6
        grade = (t-z)/(v-y)
        count = max(1,round((v-y)/8))
        step = (v-y)/count

        def line(name, dx, a, b, dz, reach):
            pa = x+dx,a,z+grade*(a-y)+dz
            pb = x+dx,b,z+grade*(b-y)+dz
            city.aligned(name,*((pb,pa) if dx>0 else (pa,pb)),reach=reach)

        for i in range(count):
            j = y+step*i
            h = z+grade*(j-y)
            lamp = n and not i%3
            if lamp:
                city.place("CauseBearing",(x,j,h),reach=145)
                if i and j < -590:
                    line("CauseJoint",0,j-.5,j+.5,0,60)
            for s in SIDES:
                if min(abs(j+937),abs(j+584))>.76:
                    city.place("CausePost",(x+s*5.23,j,h),yaw=90*(1-s),reach=79)
                if lamp:
                    city.place("CauseLamp",(x+s*5.23,j,h),yaw=90*(1-s),reach=115)
                mid = j+step/2
                for a,b in ((j,mid),(mid,j+step)):
                    if n:
                        line("CauseRib",s*5.178,a,b,0,128)
                    for gate in (-937,-584):
                        if a < gate+.72 and b > gate-.72:
                            if a < gate-.72:
                                line("CauseRail",s*5.029,a,gate-.72,.629,93)
                            a = gate+.72
                    if b-a > .01:
                        line("CauseRail",s*5.029,a,b,.629,93)
                if i%2 == 0 and min(abs(mid+937),abs(mid+584))>1.25 and mid < -580:
                    line("CauseDrain",s*4.625,mid-.5,mid+.5,0,69)


def _entries(city):
    # The side glazing, yellow datum, switch cabinet, sign stays and original
    # floodlight already occupy most of this 6.7 m prefab frontage.
    m = city.model("CheckEntry")
    for s in SIDES:
        x = 1.53+s*1.118
        m.block("face_steel",(x,-4.422,1.346),(.169,.392,2.54))
        m.block("tread",(x,-4.634,.543),(.194,.061,.93))
        m.block("face_zinc",(x,-4.629,1.973),(.072,.043,1.126))
        for z in (.179,.935,1.578,2.427):
            _pin(m,x,-4.663 if z<1 else -4.65,z)
        for z in (.786,1.997):
            m.tube("rust",(x,-4.232,z-.097),(x,-4.232,z+.097),.058)
        m.block("dark",(x,-4.423,.088),(.284,.569,.041))
        m.block("face_steel",(1.53+s*.812,-4.6,2.71),(.081,.121,.221))
        m.block("face_steel",(3.232*s,-4.536,1.493),(.147,.119,2.861))
        for z in (.342,1.941,2.757):
            _pin(m,s*3.232,-4.595,z)
    m.block("dark",(1.53,-4.541,2.574),(2.376,.171,.073))
    m.block("face_zinc",(1.53,-4.63,2.813),(2.432,.387,.047),rot=(6,0,0))
    for i in range(-4,5):
        m.block("face_steel",(1.53+.163*i,-4.627,2.708),(.016,.02,.131))

    # Surface-mounted intercom and the low kick rail protect the remaining
    # sliver of wall beside the doorway. Keep the painted floor route open.
    m.block("dark",(2.97,-4.566,1.814),(.337,.178,.649),bevel=.021)
    m.block("face_zinc",(2.97,-4.669,1.814),(.317,.051,.601))
    for i in range(6):
        m.block("ink",(2.97,-4.697,1.868+i*.033),(.227,.013,.016))
    _pin(m,2.97,-4.694,1.686,.074,"dark")
    _pin(m,2.97,-4.744,1.686,.048,"brass")
    m.block("face_steel",(2.97,-4.623,2.173),(.401,.296,.047))
    m.tube("steel",(2.97,-4.554,2.131),(2.97,-4.554,3.195),.028)
    m.block("face_steel",(-1.437,-4.569,.269),(3.725,.155,.188))
    for i in range(8):
        _pin(m,-2.977+.433*i,-4.644,.269)
    for x in (-2.934,-1.864,-.56,.09):
        m.block("face_zinc",(x,-4.52,.805),(.033,.044,1.454))

    for key,letter,role,mat in (("CheckIntake","A","INTAKE","painted"),
                                ("CheckDispatch","B","DISPATCH","oxblood")):
        m = city.model(key)
        m.block("face_steel",(-2.438,-4.538,1.882),(1.206,.089,.692))
        m.block(mat,(-2.438,-4.59,1.882),(1.145,.028,.629))
        m.sign("enamel",letter,(-2.438,-4.613,1.988),.305)
        m.sign("paper",role,(-2.438,-4.613,1.708),.135)
        for d in SIDES:
            for s in SIDES:
                _pin(m,-2.438+d*.519,-4.604,1.882+s*.262,.018)

    # Paired portable drums stand on the apron outside the marked entry.
    m = city.model("CheckDrum")
    m.block("rubber",(0,0,.045),(.592,.592,.093),bevel=.018)
    for i,(mat,r) in enumerate((("oxblood",.255),("enamel",.237),
                                 ("oxblood",.219),("enamel",.201),("oxblood",.183))):
        m.tube(mat,(0,0,.085+i*.157),(0,0,.242+i*.157),r,12)
    m.tube("dark",(0,0,.869),(0,0,.918),.18,12)
    for d in SIDES:
        m.block("dark",(d*.094,0,.952),(.041,.044,.112))
    m.block("dark",(0,0,1.013),(.224,.044,.037))


def _radio_roof(city):
    # Face the low eave away from the road on both cabins. The roof's 2°
    # lean is a Y rotation about the original plate centre, not the edge.
    m = city.model("CheckRoof")
    for s in SIDES:
        m.block("face_zinc",(0,5.016*s,3.492),(7.72,.099,.127),rot=(0,2,0))
        m.block("face_steel",(0,5.014*s,3.188),(7.717,.097,.069),rot=(0,2,0))
        for i in range(-5,6):
            x = i*.731
            z = 3.492-x*tan(radians(2))
            m.tube("dark",(x,5.059*s,z),(x,5.082*s,z),.025,6)
    for i in range(-7,8):
        x = i*.502
        m.block("face_steel",(x,0,3.541-x*tan(radians(2))),(.037,9.989,.055),
                rot=(0,2,0))
    m.block("face_zinc",(3.891,0,3.277),(.199,10.043,.056))
    m.block("face_zinc",(3.982,0,3.339),(.039,10.043,.147))
    for i in range(-4,5):
        m.block("face_steel",(3.884,i*1.179,3.256),(.304,.057,.071))
    _wire(m,"face_zinc",(3.888,3.815,3.28),(3.888,3.815,3.024),
          (3.459,3.815,2.862),(3.459,3.815,.362),(3.694,3.815,.188),radius=.078)
    for h in (.547,1.248,2.866):
        m.block("face_steel",(3.401,3.815,h),(.298,.22,.066))
    # Sealed mast socket, lightning earth and two levels of cable clamps.
    m.tube("rubber",(0,0,3.475),(0,0,3.641),.519,12)
    m.tube("face_steel",(0,0,3.603),(0,0,4.031),.296,12)
    for z in (4.002,5.837,7.476,9.869):
        m.tube("face_zinc",(0,0,z-.063),(0,0,z+.063),.187,10)
    for d in SIDES:
        for s in SIDES:
            x,y = d*2.711,s*3.533
            z = 3.55-x*tan(radians(2))
            m.block("face_steel",(x,y,z),(.413,.488,.132))
            m.tube("brass",(x,y,z),(x*.947,y*.947,z+.246),.052)
            m.tube("steel",(x*.951,y*.951,z+.232),(0,0,7.467),.019,6)
    _wire(m,"rubber",(0,-.133,8.555),(0,-.132,4.121),(-.414,-.341,3.642),
          (-.956,-.444,3.611),(-1.224,-.465,3.416),radius=.032)
    # Yagi arrays share the mast but have different bearings.
    m = city.model("CheckAerial")
    m.block("face_steel",(0,0,8.514),(.489,.363,.26))
    m.tube("face_zinc",(-1.574,0,8.497),(1.719,0,8.497),.062)
    m.beam("face_steel",(0,0,7.485),(1.325,0,8.491),.063)
    for i in range(7):
        x,r = -1.463+i*.507,1.145-i*.079
        if i==3:
            continue
        m.block("dark",(x,0,8.55),(.104,.148,.11))
        m.tube("face_zinc",(x,-r,8.602),(x,r,8.602),.033)
    for s in SIDES:
        m.tube("face_steel",(0,0,5.844),(s*.947,0,5.844),.049)
        m.tube("face_zinc",(s*.93,0,5.497),(s*.93,0,6.993),.036)
        m.tube("rubber",(s*.93,0,5.63),(s*.93,0,6.019),.071)

    m = city.model("CheckIntakeFan")
    m.block("face_steel",(0,0,.24),(1.565,1.893,.557))
    m.block("dark",(0,0,.744),(1.366,1.679,.51))
    for i in range(6):
        m.block("face_zinc",(0,0,.539+i*.092),(1.534,1.881,.041))
    m.block("rust",(0,0,1.101),(1.731,2.014,.156),bevel=.026)
    for s in SIDES:
        for d in SIDES:
            m.block("face_steel",(.721*s,.859*d,.765),(.093,.113,.566))


def _instruments(city):
    m = city.model("CheckReceiver")
    # One 245 mm module plugs into the front of each old 87 cm faceplate.
    # The amber level bar at (-.23,0,0) is the existing radio's indicator.
    for d in SIDES:
        _pin(m,d*.398,0,.085,.014,"dark")
        _pin(m,d*.398,0,-.085,.014,"dark")
        m.tube("face_zinc",(d*.4,-.042,-.091),(d*.4,-.042,.091),.011)
        for z in (-.088,.088):
            m.tube("face_zinc",(d*.4,0,z),(d*.4,-.051,z),.013)
        m.block("ink",(-.23,-.007,d*.049),(.241,.027,.019))
    m.block("ink",(.001,-.014,.038),(.196,.04,.098))
    m.block("paper",(.001,-.038,.041),(.158,.013,.067))
    for i in range(7):
        m.block("dark",((i-3)*.022,-.047,.062),(.006,.008,.016))
    m.block("oxblood",(-.021,-.051,.041),(.007,.009,.061),rot=(0,-32,0))
    for i in range(6):
        m.block("dark",(-.075+i*.03,-.016,-.065),(.013,.032,.056))
    for x,r in ((.179,.05),(.302,.062)):
        _pin(m,x,0,.021,r,"dark")
        _pin(m,x,-r*.66,.021,r*.763)
        m.block("ink",(x,-1.22*r,.021+r*.38),(.007,.011,r*.62))
    for x in (-.302,-.159):
        _pin(m,x,0,-.088,.016,"brass")

    m = city.model("CheckFrame")
    for s in SIDES:
        m.block("face_zinc",(.452*s,2.866,.962),(.043,.102,1.772))
    m.block("face_steel",(0,3.454,1.871),(.997,1.227,.063))
    for i in range(8):
        m.block("dark",((i-3.5)*.075,3.454,1.915),(.034,.911,.063))
    _wire(m,"rubber",(-.302,2.85,1.472),(-.302,2.678,1.468),(-.32,2.536,1.208),
          (-.272,2.591,.805),(-.196,2.716,.771),(-.159,2.854,.872),radius=.012)
    # Interlink the three sets below the old ISOLATION / 04 lettering.
    m.tube("face_steel",(-.53,4.088,1.979),(.53,4.088,1.979),.043)
    m.block("dark",(.304,4.088,1.945),(.148,.167,.163))
    for d in SIDES:
        m.tube("face_zinc",(.304+.094*d,4.088,1.979),(.304+.147*d,4.088,1.979),.057)

    m = city.model("CheckCounter")
    m.block("dark",(-1.05,-1.141,.229),(3.441,.058,.207))
    m.block("face_zinc",(-1.05,-1.152,1.058),(3.429,.078,.064))
    for x in (-2.651,-1.576,-.505,.556):
        m.block("face_steel",(x,-1.155,.669),(.052,.068,.655))
        for z in (.394,.927):
            _pin(m,x,-1.189,z,.018,"dark")
    for i in range(3):
        # Follow the slight rotation of each of the existing loose papers.
        angle = 17*i
        r = radians(angle)
        def rule(mat,x,y,w,d):
            m.block(mat,(-2+.6*i+x*cos(r)-y*sin(r),-.86+x*sin(r)+y*cos(r),1.305),
                    (w,d,.004),rot=(0,0,angle))
        rule("oxblood",-.101,.108,.123,.023)
        for j in range(5):
            rule("steel",-.017,.057-.038*j,.285 if j!=4 else .211,.009)

    # An intake tray, specimen vials and a rack of dog-eared case folders.
    m = city.model("CheckSamples")
    m.block("hatch",(.154,-.698,1.304),(.763,.459,.072),bevel=.014)
    for j in range(2):
        for i in range(5):
            x,y = -.109+.126*i,-.787+j*.181
            if (i,j) in ((1,0),(4,1)):
                m.tube("dark",(x,y,1.331),(x,y,1.346),.054)
                continue
            m.tube("paper",(x,y,1.323),(x,y,1.534),.043)
            m.tube("oxblood" if j else "painted",(x,y,1.517),(x,y,1.564),.049)
            m.tube("brass",(x,y,1.441),(x,y,1.473),.045)
    for z in (1.354,1.393):
        m.block("face_steel",(.154,-.898,z),(.744,.032,.018))
    for x in (-.21,.517):
        m.block("face_steel",(x,-.896,1.368),(.026,.036,.086))
    m.block("rust",(-2.46,-.573,1.383),(.485,.61,.227),bevel=.019)
    for i in range(7):
        h = .47+(i%3)*.026
        m.block(("canvas","paper","olive")[i%3],(-2.463,-.798+i*.072,1.291+h/2),
                (.401,.042,h),rot=(i-5,0,0))
        m.block("paper",(-2.572+(i%3)*.1,-.777+i*.066,1.293+h),(.123,.031,.045))
    m.block("paper",(-2.461,-.885,1.386),(.321,.024,.105))
    m.sign("ink","LOGS",(-2.461,-.901,1.388),.068)

    # Small dispatcher set with a docked microphone, ordinary insulated lead
    # and an aerial. The jack is physically connected to the counter back.
    m = city.model("CheckConsole")
    m.block("dark",(.081,-.672,1.543),(.805,.569,.535),bevel=.038)
    m.block("face_zinc",(.081,-.955,1.547),(.734,.061,.449))
    m.block("ink",(-.021,-.995,1.636),(.474,.033,.124))
    for i in range(16):
        m.block("enamel",(-.22+i*.026,-1.014,1.654),(.009,.009,.026 if i%5 else .051))
    m.block("oxblood",(.07,-1.023,1.634),(.009,.012,.121))
    for i in range(6):
        m.block("dark",(-.14,-.991,1.388+i*.022),(.193,.034,.014))
    for x,r in ((.058,.041),(.171,.041),(.318,.067)):
        _pin(m,x,-.984,1.447,r,"dark")
        _pin(m,x,-.984-r*.64,1.447,.73*r,"brass")
    m.tube("dark",(-.157,-.561,1.79),(-.157,-.561,1.892),.034)
    m.tube("face_zinc",(-.157,-.561,1.871),(-.306,-.487,2.492),.013)
    m.block("rubber",(.536,-.723,1.593),(.18,.197,.296),bevel=.034)
    for i in range(3):
        m.block("steel",(.537,-.826,1.604+i*.03),(.123,.017,.016))
    _wire(m,"rubber",(.54,-.732,1.488),(.564,-.781,1.329),(.501,-.936,1.302),
          (.44,-1.049,1.318),(.346,-1.079,1.337),(.316,-.971,1.361),radius=.013)


def build(city):
    points = [tuple(a/100-b for a,b in zip(p,plan.ORIGIN)) for p in plan.APPROACH]
    x,start,z = points[0]
    _road(city)
    _entries(city)
    _radio_roof(city)
    _instruments(city)
    _drive(city,points)
    for s in SIDES:
        u,y = x+10*s,points[1][1]+6
        # Leave the northern blight node and the crossing to both doors clear.
        for i in range(3):
            city.place("CheckDrum",(x+s*(5.88-i*.292),start+6+i*7.296,z-.01),
                       yaw=13*i,reach=64)
        city.place("CheckDrum",(u-2.912,y-5.841,z+.075),yaw=s*16,reach=64)
        city.place("CheckEntry",(u,y,z),reach=72)
        city.place("CheckIntake" if s<0 else "CheckDispatch",(u,y,z),reach=61)
        city.place("CheckRoof",(u,y,z),yaw=90*(1-s),reach=112)
        city.place("CheckAerial",(u,y,z),yaw=26 if s>0 else 109,reach=146)
        city.place("CheckIntakeFan",(u+2.393*s,y+1.125*s,z+3.439),reach=86)
        city.place("CheckCounter",(u,y,z),reach=41)
        city.place("CheckSamples" if s<0 else "CheckConsole",(u,y,z),reach=37)
        for i in range(3):
            rack = u-1.68+1.06*i
            city.place("CheckFrame",(rack,y,z),reach=51)
            for j in range(5):
                city.place("CheckReceiver",(rack,y+2.8575,z+.36+j*.3),reach=35)


