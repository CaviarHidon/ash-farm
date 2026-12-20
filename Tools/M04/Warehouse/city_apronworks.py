"""Airport ground equipment and the surviving terminal envelope.

The original airside lot owns all vehicle and bridge centres. The apron
road, stair bays and full-width entrances stay at their current datums.
"""
from math import cos, sin, tau

import ny_plan as plan
from city_gridworks import _airport, _around, SIDES
from ny_services import _Lot


def _pipe(m,mat,r,*points):
    for a,b in zip(points,points[1:]):
        m.tube(mat,a,b,r,6)


def _gear(m,x,r,tug):
    # The original half-shafts meet inside the differential. Leave enough
    # clearance below the rockers for steering and the apron surface.
    m.tube("dark",(x,-.189,r),(x,.189,r),.57*r,10)
    for d in SIDES:
        for i in range(3):
            m.block("face_steel",(x,d*.408,r+.073+.032*i),
                    (.742-.112*i,.098,.026))
        m.block("dark",(x,d*.405,r+.125),(.103,.137,.127))
        m.tube("face_zinc",(x,d*.818,r),(x,d*.843,r),r*.138,8)
        for sign in SIDES:
            u = x+sign*.322
            m.tube("rust",(u,d*.349,r+.084),(u,d*.477,r+.084),.042,6)
            m.beam("face_steel",(u,d*.403,r+.084),(u-sign*.079,d*.403,r+.186),.067)
        if tug:
            # Individual blocks along the outside shoulder of the tyre.
            for i in range(18):
                a = tau*i/18
                m.block("rubber",(x+.337*cos(a),d*.752,r+.337*sin(a)),
                        (.046,.033,.085),rot=(0,-20*i,0))


def _tug(city):
    m = city.model("TugGear")
    for x in (-1.058,1.094):
        _gear(m,x,.367,True)
    m.tube("face_zinc",(-1.058,0,.367),(1.094,0,.367),.082)
    m.block("dark",(1.553,0,.937),(.053,.791,.271))
    for i in range(5):
        m.block("face_zinc",(1.585,0,.836+.048*i),(.024,.739,.016))
    m.block("face_steel",(1.056,0,1.111),(.973,1.402,.055),bevel=.017)
    m.block("old_paint",(.579,0,1.233),(.113,1.339,.402))
    m.block("ink",(.519,-.318,1.276),(.042,.522,.221))
    for i in range(3):
        y = -.479+i*.157
        m.tube("enamel",(.517,y,1.291),(.488,y,1.291),.059)
        m.beam("oxblood",(.481,y,1.291),(.481,y-.026+i*.022,1.334),.009)
    for i in range(3):
        a = tau*i/3
        m.beam("face_steel",(.141,-.34,1.345),(.141+.215*cos(a),-.34+.215*sin(a),1.345),.026)
    m.tube("dark",(.141,-.34,1.336),(.141,-.34,1.379),.051)
    m.block("tread",(-.043,0,.806),(1.068,1.337,.046))
    for d in SIDES:
        for x in (-1.058,1.094):
            m.block("face_steel",(x,d*.749,.789),(.906,.194,.058))
            m.block("rubber",(x-.44,d*.707,.596),(.051,.213,.374))
        m.block("old_paint",(.998,d*.719,.963),(.876,.055,.314))
        m.sign("ink","T 04",(.999,d*.762,.974),.181,"front" if d<0 else "back")
        m.block("dark",(-.099,d*.719,.624),(.869,.059,.157))
        m.block("tread",(-.092,d*.759,.453),(.907,.176,.079))
        for x in (-.468,.268):
            m.beam("face_zinc",(x,d*.68,.572),(x,d*.813,.452),.056)
        m.block("old_paint",(-.092,d*.851,.454),(.903,.017,.031))
        m.block("dark",(-.333,d*.338,.871),(.419,.355,.146))
        # Mirror on a short arm, roof visor and tubular boarding handle.
        m.beam("dark",(.514,d*.681,1.968),(.6,d*.854,1.869),.036)
        m.block("dark",(.602,d*.857,1.799),(.066,.126,.217),bevel=.024)
        m.block("face_zinc",(.567,d*.857,1.798),(.017,.099,.188))
        _pipe(m,"old_paint",.023, (.519,d*.7,1.148),(.435,d*.754,1.191),
              (.435,d*.754,1.539),(.519,d*.7,1.572))
        m.block("face_zinc",(-.089,d*.812,2.242),(1.656,.041,.131))
        for i in range(3):
            m.block("old_paint",(1.689,d*(.297+.172*i),.711),(.027,.087,.219),rot=(32*d,0,0))
        m.block("dark",(1.573,d*.521,.948),(.061,.241,.208))
        m.tube("enamel",(1.594,d*.521,.951),(1.625,d*.521,.951),.076,10)
        m.block("dark",(-1.59,d*.524,.875),(.064,.333,.19))
        m.block("oxblood",(-1.632,d*.583,.882),(.042,.135,.116))
        m.block("orange",(-1.632,d*.451,.882),(.042,.091,.116))
    m.block("dark",(.741,0,2.213),(.074,1.626,.196))
    m.sign("paper","RAMP",(.788,0,2.207),.126,"right")
    m.block("face_steel",(-1.608,0,.553),(.117,.582,.129))
    m.block("dark",(-1.334,0,1.142),(.309,1.164,.038))
    for i in range(6):
        m.block("face_zinc",(-1.463+.05*i,0,1.166),(.018,1.113,.018))


def _cart(city):
    m = city.model("TugHitch")
    for x in (-.846,.872):
        _gear(m,x,.221,False)
    # Turntable, brake rod and fork join the existing A-frame. At full
    # extension the pintle is 2.174 m in front of each cart centre.
    m.tube("face_steel",(.872,0,.272),(.872,0,.391),.321,12)
    m.tube("dark",(.872,0,.344),(.872,0,.372),.354,12)
    m.tube("rust",(.872,0,.218),(1.679,0,.39),.033)
    m.block("old_paint",(1.577,0,.418),(.086,.691,.089))
    m.tube("face_steel",(2.174,0,.289),(2.174,0,.321),.093,8)
    m.tube("old_paint",(2.174,0,.452),(2.174,0,.496),.096,8)
    _pipe(m,"face_steel",.014,(2.174,0,.49),(2.174,0,.578),(2.092,0,.578),(2.092,0,.491))
    for d in SIDES:
        m.block("face_zinc",(2.058,0,.391+d*.058),(.332,.192,.043))
        m.beam("old_paint",(1.287,d*.49,.432),(2.089,d*.056,.409),.091)
        _pipe(m,"dark",.016,(1.305,d*.332,.389),(1.506,d*.282,.229),
              (1.738,d*.202,.192),(1.924,d*.129,.239),(2.16,d*.062,.364))
        for end in SIDES:
            m.block("rubber",(1.253*end,d*.79,1.984),(.196,.183,.19),bevel=.031)
            m.block("face_steel",(end*1.229,d*.788,1.257),(.086,.073,1.409))
            m.block("old_paint",(end*1.301,d*.65,1.241),(.039,.079,1.32))
            for z in (.672,1.115,1.842):
                m.tube("dark",(end*1.312,d*.65,z),(end*1.331,d*.65,z),.025,6)
            m.block("orange",(end*1.332,d*.53,.619),(.08,.125,.094))
        m.block("face_steel",(0,d*.813,.562),(2.547,.092,.089))
        m.block("face_zinc",(0,d*.811,1.121),(2.522,.072,.062))
        m.block("dark",(0,d*.789,1.923),(2.587,.077,.075))
        m.block("face_steel",(0,d*.87,2.019),(2.542,.056,.141))
        m.tube("face_zinc",(-1.217,d*.853,1.896),(1.217,d*.853,1.896),.023)
        for i in range(8):
            x = (i-3.5)*.298
            m.block("oxblood" if i%2 else "enamel",(x,d*.862,.561),(.282,.013,.058))
        for x in (-1.037,-.527,.528,1.037):
            m.block("face_steel",(x,d*.793,.831),(.042,.044,.474))
            m.tube("face_zinc",(x-.067,d*.818,.623),(x+.067,d*.818,.623),.033,6)
        m.block("ink",(0,d*.791,.866),(.869,.034,.342))
        m.sign("paper","BAGS",(0,d*.819,.869),.191,"front" if d<0 else "back")
    for end in SIDES:
        for z in (.843,1.526,1.824):
            m.block("face_steel",(1.303*end,0,z),(.047,1.216,.081))
        m.block("dark",(end*1.299,0,1.193),(.051,.731,.329))
        m.sign("old_paint","GSE",(end*1.338,0,1.197),.202,"left" if end<0 else "right")
    for i in range(4):
        x = (i-1.5)*.538
        for d in SIDES:
            m.block("paper",(x,.615*d,1.335),(.17,.043,.194))
            for k in (-.044,0,.042):
                m.block("ink",(x+k,.64*d,1.364),(.024,.015,.087))
            m.block("face_zinc",(x+d*.086,0,1.507),(.028,.077,.093))
        m.block("dark",(x,0,1.552),(.214,.081,.049))
        m.block("canvas",(x,.281,1.482),(.196,.179,.031))

    # Folded webbing and a short, partly drawn rain curtain. The other
    # side of the same dolly is tied back for loading.
    for key,mat,width in (("TugTarp","painted",.891),("TugFold","olive",.267)):
        m = city.model(key)
        for d in SIDES:
            n = 11 if width>.5 else 6
            for i in range(n):
                x = d*(1.194-(i+.5)*width/n)
                y = -.825-.029*(i%2)
                m.block(mat,(x,y,1.524),(width/n+.014,.047,.761),
                        rot=(0,0,(-1 if i%2 else 1)*18*d))
                if not i%2:
                    m.tube("face_zinc",(x,-.846,1.865),(x,-.846,1.943),.018,6)
            x = d*(1.194-width)
            m.block("dark",(x,-.846,1.513),(.037,.079,.778))
            _pipe(m,"old_paint",.017,(x,-.873,1.597),(x-.051*d,-.878,1.577),
                  (x-.051*d,-.878,1.412),(x,-.873,1.389))
            if width<.5:
                m.block("canvas",(d*1.049,-.856,1.446),(.35,.083,.108))
            else:
                m.block("canvas",(d*.766,-.882,1.397),(.882,.02,.042))
                m.block("face_steel",(d*.803,-.89,1.398),(.086,.036,.081))


def _bridges(city):
    # The cab is a solid 4.21 x 4.00 m box. Ears, bellows and wheel set
    # exist already. Build the drive, access hatch and service connections
    # against that box, ending short of the two adjacent mobile stairs.
    m = city.model("GateCab")
    m.block("face_steel",(0,1.49,7.229),(4.452,4.219,.161),bevel=.041)
    m.block("face_zinc",(0,1.49,7.355),(4.257,4.061,.101))
    m.block("rubber",(0,-.534,6.471),(3.947,.21,.133))
    m.block("face_zinc",(0,-.725,6.524),(4.149,.437,.101))
    for x in (-1.309,1.309):
        m.block("face_steel",(x,-.705,6.812),(.67,.379,.203))
        m.block("enamel",(x,-.902,6.809),(.486,.041,.113))
        m.block("dark",(x,-.651,1.054),(.567,.349,.291))
        m.block("orange",(x,-.839,1.065),(.368,.032,.113))
    for d in SIDES:
        m.block("face_steel",(d*2.025,-.531,4.064),(.207,.213,6.197))
        m.block("old_paint",(d*2.025,-.671,2.744),(.183,.084,3.683))
        for i in range(8):
            m.block("dark",(d*2.025,-.72,1.206+i*.431),(.22,.037,.214),rot=(0,27,0))
        m.block("dark",(d*1.989,-.682,5.553),(.137,.222,1.677))
        for i in range(7):
            m.block("face_zinc",(d*1.851,-.513,1.842+.418*i),(.218,.218,.085))
        # Hydraulic jack, mounting plate and external hub fasteners.
        m.block("face_steel",(d*1.947,1.341,.85),(.362,1.204,.294))
        m.tube("face_steel",(d*1.562,1.341,.516),(d*1.562,1.341,1.174),.094)
        m.tube("face_steel",(d*1.387,1.341,.502),(d*1.686,1.341,.502),.147)
        for y,z in _around(6,.176):
            m.tube("face_zinc",(d*1.473,1.341+y,.496+z),(d*1.527,1.341+y,.496+z),.024,6)
        m.block("face_steel",(d*2.131,1.51,1.032),(.151,3.798,.267))
        m.block("old_paint",(d*2.218,1.508,1.062),(.038,3.829,.093))
        for y in (-.346,1.076,3.39):
            m.block("face_steel",(d*2.126,y,4.111),(.136,.096,6.133))
        m.block("dark",(d*2.128,.332,4.002),(.098,1.106,3.772))
        m.block("face_zinc",(d*2.192,.332,3.931),(.109,.969,3.491))
        m.block("rubber",(d*2.264,.327,4.991),(.092,.724,.762),bevel=.042)
        m.block("steel",(d*2.313,.327,4.99),(.041,.564,.596))
        m.block("face_steel",(d*2.268,.596,3.353),(.131,.088,.439))
        for z in (3.154,3.576):
            m.block("face_zinc",(d*2.308,.604,z),(.083,.097,.062))
        for j in range(3):
            m.block("tread",(d*2.223,.324,1.352+.369*j),(.267,1.014,.064))
        # A flush access panel fits even beside the west boarding stairs.
        # Keep the air intake above the top guard rail (z = 4.03 m).
        m.block("face_steel",(d*2.151,2.238,5.261),(.174,1.907,2.114))
        m.block("dark",(d*2.105,2.238,3.128),(.012,1.901,2.157))
        m.block("face_zinc",(d*2.112,2.238,3.128),(.009,1.726,2.024))
        m.block("dark",(d*2.258,2.227,5.311),(.097,1.607,1.654))
        for i in range(8):
            m.block("face_zinc",(d*2.341,2.227,4.64+.191*i),(.184,1.536,.067),
                    rot=(0,24*d,0))
        m.block("face_steel",(d*2.136,1.492,6.643),(.114,3.95,.271))
        for i in range(9):
            m.tube("dark",(d*2.179,-.166+.41*i,6.643),(d*2.213,-.166+.41*i,6.643),.042,6)

    # Detachable control cabinet centred at the surface of the cab.
    m = city.model("GateHose")
    m.block("face_steel",(.046,0,3.122),(.174,1.907,2.136))
    m.block("face_zinc",(.164,-.006,3.258),(.085,1.679,1.942))
    m.block("dark",(.233,-.522,3.797),(.107,.487,.578))
    for i in range(3):
        m.tube(("oxblood","old_paint","jade")[i],(.262,-.522,3.609+i*.168),
               (.326,-.522,3.609+i*.168),.058)
    for y in (-.019,.34):
        m.tube("dark",(.192,y,3.57),(.385,y,3.57),.123)
    for k in range(3):
        radius = .326+.084*k
        path = [(.316,.182+y,3.188+z) for y,z in _around(13,radius)]
        _pipe(m,"rubber",.039,*path,path[0])
    _pipe(m,"rubber",.049,(.327,.658,3.245),(.301,.709,2.654),
          (.247,.632,2.351),(.252,.402,2.251))
    m.tube("brass",(.252,.472,2.263),(.252,.323,2.209),.077)

    m = city.model("GateSleeve")
    for d in SIDES:
        # Retain every window, including the glazing at each end of the
        # telescoping tube. Cables stay at or above the lower truss chord.
        for z in (4.166,5.292,6.879,7.268):
            m.block("face_zinc",(d*1.737,8.826,z),(.154,10.626,.097))
        for i in range(6):
            y = 4.55+i*1.78
            for a in (-.612,-.188,.234,.651):
                m.block("face_steel",(d*1.722,y+a,4.497),(.095,.058,.539))
            m.block("face_steel",(d*1.722,y,7.062),(.109,1.597,.22))
            if i:
                m.block("face_zinc",(d*1.759,y-.89,5.689),(.176,.104,3.117))
        for y in (3.597,8.11,13.86):
            m.block("face_steel",(d*1.763,y,4.179),(.249,.234,.462))
            m.block("old_paint",(d*1.889,y,4.232),(.047,.156,.179))
        m.tube("dark",(d*1.763,3.474,3.93),(d*1.763,14.126,3.93),.079)
        for i in range(8):
            m.block("face_zinc",(d*1.671,4.213+1.352*i,3.932),(.414,.085,.211))
    for i in range(7):
        m.block("face_zinc",(0,3.584+1.716*i,7.287),(3.653,.108,.111))


def _hall(city):
    # Door modules look out along -Y. The upper sign sits forward of the
    # nearest airside roof rib. The centre line stays open in both halls.
    for key,caption,mat in (("GateRamp","APRON   /   STAFF","old_paint"),
                            ("GateArrival","BAGGAGE   CLAIM","paper")):
        m = city.model(key)
        m.block("face_steel",(0,-.93,3.597),(6.939,1.425,.156))
        m.block("dark",(0,-1.682,3.883),(6.827,.17,.712))
        m.sign(mat,caption,(0,-1.781,3.876),.364)
        for s in SIDES:
            x = s*2.991
            m.block("face_steel",(x,-.476,1.783),(.543,.167,3.533))
            m.block("face_zinc",(x,-.568,2.269),(.336,.067,2.394))
            m.block("dark",(x,-.624,1.398),(.214,.074,.479))
            m.block("enamel",(x,-.675,1.508),(.144,.039,.123))
            m.block("old_paint",(x,-.676,1.359),(.136,.033,.051))
            m.beam("face_steel",(x,-.48,2.966),(x,-1.541,3.57),.113)
            m.block("face_concrete",(x,-.496,.374),(.574,.297,.741),bevel=.046)
            m.block("old_paint",(x,-.676,.636),(.528,.079,.115))
            m.block("face_zinc",(x,-1.789,3.879),(.369,.061,.271))
        for i in range(-3,4):
            m.block("face_zinc",(i*.782,-1.037,3.498),(.053,1.162,.082))
        for x in (-1.608,1.608):
            m.block("enamel",(x,-1.166,3.456),(1.126,.206,.064))

    m = city.model("GatePier")
    m.block("face_steel",(0,-.466,2.16),(.493,.094,4.248))
    m.block("face_zinc",(0,-.534,2.523),(.246,.097,3.649))
    m.block("face_concrete",(0,-.514,.438),(.604,.301,.873),bevel=.041)
    for z in (.748,1.246,3.206,4.341):
        m.block("dark",(0,-.551,z),(.539,.141,.096))
        for s in SIDES:
            m.tube("face_zinc",(.194*s,-.603,z),(.194*s,-.646,z),.027,6)

    m = city.model("GateSpandrel")
    m.block("face_steel",(0,-.324,3.601),(6.421,.123,.217))
    m.block("face_zinc",(0,-.361,4.594),(6.416,.195,.114))
    for i in range(5):
        x = (i-2)*1.263
        m.block("face_zinc",(x,-.302,4.12),(1.227,.105,.752))
        for d in SIDES:
            m.tube("dark",(x+.523*d,-.345,4.376),(x+.523*d,-.374,4.376),.024,6)
    # The original wall stops at z=1.06, below the lower glass lights.
    m.block("face_zinc",(0,-.376,.971),(6.399,.211,.103))
    m.block("dark",(0,-.306,.21),(6.392,.126,.206))
    for i in range(3):
        x = (i-1)*2.099
        m.block("face_concrete",(x,-.305,.614),(2.048,.124,.609))
        if i==1:
            m.block("dark",(x,-.393,.612),(1.151,.106,.412))
            for j in range(4):
                m.block("face_steel",(x,-.461,.449+j*.104),(1.104,.1,.034),rot=(21,0,0))

    m = city.model("GateRib")
    m.block("face_concrete",(0,-.074,-.068),(1.093,.26,5.793))
    for x in (-.404,.404):
        m.block("face_zinc",(x,-.184,-.137),(.074,.119,5.568))
    for z in (-2.751,-1.912,1.359,2.33):
        m.block("face_steel",(0,-.169,z),(1.214,.211,.154))
        for x in (-.391,.391):
            m.tube("dark",(x,-.262,z),(x,-.318,z),.044,6)
    m.block("dark",(0,-.204,.066),(.571,.133,2.268))
    for i in range(8):
        m.block("face_zinc",(0,-.287,-.868+i*.263),(.521,.161,.089),rot=(21,0,0))

    m = city.model("GateFreight")
    # Recessed shutter tracks dress a sealed end wall. No extra doorway
    # is cut, nor does the shutter extend into the upper window ribbon.
    m.block("dark",(0,-.037,1.938),(4.799,.187,3.809))
    for i in range(18):
        m.block("face_zinc",(0,-.162,.222+.195*i),(4.349,.114,.171),rot=(-9,0,0))
    for d in SIDES:
        m.block("face_steel",(d*2.29,-.167,1.983),(.276,.346,3.956))
        m.block("old_paint",(d*2.298,-.369,.927),(.188,.116,1.711))
        for i in range(4):
            m.block("dark",(d*2.299,-.44,.348+i*.397),(.191,.032,.138),rot=(0,31,0))
        m.block("rubber",(d*1.73,-.294,.354),(.316,.306,.583),bevel=.039)
        m.block("face_steel",(d*1.113,-.293,.606),(.37,.193,.107))
    m.block("face_steel",(0,-.144,3.977),(5.01,.508,.631),bevel=.036)
    m.block("dark",(0,-.414,3.972),(3.331,.069,.535))
    m.sign("paper","RAMP  SERVICE",(0,-.464,3.977),.284)
    m.block("face_zinc",(0,-.281,4.361),(5.388,.693,.179))
    m.block("dark",(2.786,-.059,1.431),(.472,.212,.786))
    for i,mat in enumerate(("oxblood","old_paint","enamel")):
        m.tube(mat,(2.788,-.114,1.209+.216*i),(2.788,-.221,1.209+.216*i),.071)
    _pipe(m,"face_steel",.043,(2.79,-.1,1.799),(2.79,-.1,3.996),(2.384,-.1,3.996))

    m = city.model("GateUtility")
    m.block("face_concrete",(0,-.279,.159),(3.422,.762,.323),bevel=.04)
    m.block("face_steel",(0,-.214,1.323),(2.872,.577,2.122))
    for d in SIDES:
        m.block("face_zinc",(d*.708,-.523,1.33),(1.37,.114,2.026))
        m.block("dark",(d*.71,-.599,1.749),(1.132,.088,.962))
        for i in range(6):
            m.block("face_steel",(d*.71,-.683,1.367+i*.152),(1.07,.141,.044),rot=(23,0,0))
        m.block("old_paint",(d*.698,-.59,.936),(.573,.067,.26))
        m.block("face_steel",(d*.151,-.619,.933),(.071,.124,.359))
        for i in range(3):
            x = d*(.882+i*.197)
            _pipe(m,"face_zinc",.054,(x,-.173,2.349),(x,-.173,3.383+i*.243),
                  (d*2.798,-.173,3.383+i*.243),(d*2.798,.012,3.383+i*.243))
    m.block("face_zinc",(0,-.255,2.416),(3.019,.679,.107))


def _field(city,p):
    def put(key,x,y,z=0,yaw=0,reach=91):
        city.place(key,p.at((x,y,z)),yaw,p.s,reach)

    def attach(name,x,y,z,yaw=0):
        if name=="AirTug":
            put("TugGear",x,y,z,yaw,72)
        elif name=="AirDolly":
            put("TugHitch",x,y,z,yaw,68)
            for d in SIDES:
                put("TugFold" if (x<19)==(d<0) else "TugTarp",x,y,z,yaw+90*(1+d),68)
        elif name=="AirGate":
            put("GateCab",x,y,z,reach=108)
            put("GateSleeve",x,y,z,reach=108)
            for d in SIDES:
                if x==-50 and d<0:
                    continue  # keep the top tread and handrail clear
                put("GateHose",x+d*2.105,y+2.238,z,90*(1-d),108)

    _airport(attach,p.y<400)
    for d in SIDES:
        y = 29+13.5*d
        angle = 90*(1+d)
        put("GateRamp" if d<0 else "GateArrival",0,y,0,angle)
        for s in SIDES:
            count = 6 if s>0 else 8
            for i in range(count):
                put("GateSpandrel",s*(6.5+i*7),y,0,angle)
                put("GatePier",s*(10+i*7),y,0,angle)
        x = -7+d*52
        for v in (21,37):
            put("GateFreight",x,v,0,d*90)
        put("GateUtility",x,29,0,d*90)
    for i in range(10):
        put("GateRib",-54+10.4*i,14.195,6.78)


def build(city):
    _tug(city)
    _cart(city)
    _bridges(city)
    _hall(city)
    cells,parcels = plan.lots()
    for (i,j),(w,h,kind) in sorted(parcels.items()):
        if kind=="airport":
            scale = min((plan.DX*w-14)/180,(plan.DY*h-14)/108)
            _field(city,_Lot(None,None,cells[i,j],*plan.metres((i+w/2,j+h/2)),scale))
