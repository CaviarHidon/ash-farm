"""Close-up hardware for the raised lines in ny_transit.

The walkable decks, signs, working lamps and wrecks stay in the base mesh.
All additions follow the same structural axes, in city metres. The striped
edge, enamel discs and fluted car sides reference the Brighton line at
Kings Hwy (nycsubway.org/perl/show?159019).
"""
from math import atan2, cos, degrees, dist, sin, tau

import ny_transit as rail


def _platform_parts(city):
    # A two-metre edge casting. The original 25 cm yellow strip is continuous
    # and remains legible well beyond the draw distance of the raised studs.
    m = city.model("RailCoping")
    m.block("dark",(0,1.555,-.047),(1.992,.105,.093))
    m.block("zinc",(0,1.538,-.018),(1.989,.086,.049))
    m.block("dark",(0,1.898,.003),(1.994,.028,.007))
    m.strip("grease",(-.994,1.918,.005),(-.994,4.17,.005),.012)
    m.strip("grease",(-.994,1.63,.031),(-.994,1.87,.031),.012)
    for x in (-.87,.87):
        m.tube("steel",(x,1.542,.005),(x,1.542,.011),.018,6)
    for x in range(24):
        for y in (-.08,0,.08):
            a = (x+.5)/12-1
            m.tube("yellow",(a,1.75+y,.027),(a,1.75+y,.037),.019,6)

    # The front of the seat stays behind v=3.675. Rear straps fold up into
    # the backrest instead of running into the wall behind it at v=4.185.
    m = city.model("RailBench")
    for x in (-.91,0,.91):
        m.block("steel",(x,3.934,.036),(.19,.345,.072))
        m.block("dark",(x,3.934,.224),(.101,.142,.35))
        m.block("steel",(x,3.934,.395),(.083,.429,.068))
        m.beam("dark",(x,4.096,.4),(x,4.16,.91),.049)
        m.tube("dark",(x,3.745,.459),(x,3.764,.641),.024)
        m.tube("dark",(x,3.764,.635),(x,4.116,.635),.025)
        for y in (3.811,4.057):
            m.tube("zinc",(x,y,.068),(x,y,.084),.022,6)
    for y in (3.764,3.87,3.976,4.082):
        m.block("wood",(0,y,.451),(2.02,.095,.056),bevel=.008)
    for i in range(3):
        m.block("wood",(0,4.068+i*.015,.609+.12*i),(2.02,.05,.105),(-7,0,0),.008)

    # Repeated bays clipped to the existing back wall. The open landing at
    # its uphill end is the transfer route between the incline and the train.
    m = city.model("RailGuard")
    m.block("steel",(0,4.25,.78),(.998,.152,.052))
    m.block("dark",(0,4.25,.114),(.998,.16,.052))
    m.block("steel",(0,4.25,.401),(.036,.187,.788))
    for z in (.19,.69):
        m.tube("zinc",(0,4.15,z),(0,4.35,z),.014,6)
    m.block("dark",(0,4.25,1.05),(1,.057,.056))
    m.block("steel",(0,4.25,.91),(.026,.05,.29))

    m = city.model("RailColumn")
    m.block("rust",(0,3.95,.088),(.434,.413,.176))
    m.block("steel",(0,3.95,.185),(.371,.341,.054))
    for side in (-1,1):
        x = side*.127
        m.block("dark",(x,3.95,1.551),(.036,.273,2.698))
        m.block("rust",(x,3.95,2.188),(.055,.343,.425))
        m.beam("steel",(x,3.95,2.3),(x,3.29,2.89),.043)
        m.beam("steel",(0,3.95,2.24),(side*.816,3.95,2.854),.086)
        for z in (2.07,2.21,2.333):
            m.tube("zinc",(x,3.817,z),(x,3.759,z),.019,6)
        for y in (3.801,4.099):
            m.tube("dark",(side*.155,y,.21),(side*.155,y,.24),.021,6)
    m.block("steel",(0,2.892,2.845),(.239,2.533,.098))
    m.block("dark",(0,3.95,2.79),(.487,.386,.137))
    m.tube("steel",(0,3.8,.22),(0,3.8,2.03),.024)
    m.block("dark",(0,3.776,1.52),(.205,.09,.308))
    m.block("steel",(0,3.724,1.52),(.17,.023,.254))
    for i in range(5):
        m.block("dark",(0,3.71,1.54+.017*i),(.112,.012,.007))
    m.tube("rust",(0,3.722,1.445),(0,3.681,1.445),.033,10)

    # Centred on the actual roof, one metre down-station of the platform
    # centre. A stepped upper roof is offset another 1.61 m in ny_transit.
    m = city.model("RailAwning")
    for y in (1.862,3.961):
        m.block("dark",(0,y,2.858),(15.635,.092,.157))
        m.block("steel",(0,y,2.778),(15.649,.137,.035))
    m.block("steel",(0,4.34,3.015),(15.742,.088,.222))
    m.tube("steel",(-7.821,3.642,2.862),(7.821,3.642,2.862),.031)
    for i in range(21):
        x = i*.765-7.65
        m.block("steel",(x,2.965,2.91),(.044,2.732,.057))
    for i in (-1,1):
        x = i*7.83
        m.block("dark",(x,2.95,2.982),(.074,2.834,.277))
        m.block("steel",(x,3.021,2.834),(.08,2.661,.037))

    # At the high end of the upper sheet, use a short span of ribs at
    # the lower elevation. Over the step itself, add a folded apron.
    m = city.model("RailRoofStep")
    m.block("zinc",(0,0,3.207),(.057,2.62,.19))
    for i in range(16):
        m.block("steel",(-.431-.765*i,0,3.28),(.049,2.581,.043))
    for i in range(4):
        m.block("steel",(.536+.765*i,0,3.118),(.049,2.587,.044))

    # Shell only. The fitted luminaire, where present, remains the sole
    # light source and still faults or goes dark with its own circuit.
    m = city.model("RailLightGuard")
    for side in (-1,1):
        m.block("steel",(side*.875,0,0),(.083,.245,.117))
        m.block("dark",(0,side*.09,.008),(1.741,.047,.094))
        m.tube("steel",(-.861,side*.069,-.063),(.861,side*.069,-.063),.009,6)
    for i in range(-2,3):
        m.tube("steel",(i*.34,-.102,-.062),(i*.34,.102,-.062),.008,6)
    m.block("dark",(0,0,.037),(1.699,.157,.021))


def _signs(city):
    m = city.model("RailExit")
    m.block("ink",(0,0,0),(1.541,.093,.437),bevel=.016)
    for side in (-1,1):
        m.block("steel",(side*.583,0,.453),(.044,.055,.485))
        m.block("enamel",(0,side*.048,.179),(1.463,.009,.019))
        m.sign("enamel","Exit",(-.184,side*.057,-.017),.237,"front" if side<0 else "back")
        # Both faces point physically uphill, even on westbound platforms.
        for t in (-1,1):
            m.beam("enamel",(.472,side*.052,-.012),(.374,side*.052,-.012+t*.1),.017,.035)
        m.block("enamel",(.315,side*.052,-.012),(.311,.018,.032))
    for code,paint in rail._PAINT.items():
        m = city.model("RailBullet_"+code)
        m.block("ink",(0,0,0),(.658,.082,.637),bevel=.024)
        m.tube(paint,(0,-.052,0),(0,.052,0),.281,24)
        color = "ink" if code in ("Q","L","7","LIRR") else "enamel"
        for side,face in ((-1,"front"),(1,"back")):
            m.sign(color,code,(0,side*.061,.004),.338 if len(code)==1 else .544/len(code),face)

    m = city.model("RailSuspension")
    for x in (-.204,.204):
        m.block("steel",(x,0,.359),(.045,.061,.117))
    m.block("dark",(0,0,.414),(.611,.1,.039))


def _entry_parts(city):
    # The beam already bears each station's name and line colour. The old
    # green-and-white globes are enamel here, with no added emissive lights.
    m = city.model("RailGateway")
    for sign in (-1,1):
        x = 1.02*sign
        m.block("dark",(x,0,.152),(.218,.268,.304))
        m.block("steel",(x,0,.309),(.226,.279,.049))
        m.block("steel",(x,0,2.38),(.226,.261,.136))
        m.block("steel",(x,0,3.373),(.237,.237,.074))
        m.tube("dark",(x,0,3.39),(x,0,3.524),.079)
        for z,r,t,mat in ((3.528,.122,.081,"dark"),(3.596,.172,.104,"enamel"),
                          (3.682,.202,.087,"enamel"),(3.758,.201,.068,"patina"),
                          (3.813,.17,.055,"patina"),(3.854,.12,.031,"patina"),
                          (3.876,.066,.022,"dark")):
            m.tube(mat,(x,0,z-t/2),(x,0,z+t/2),r,12)
        for z in (1.04,1.94,2.31):
            m.block("steel",(x,0,z),(.197,.194,.061))
            m.tube("zinc",(x,-.094,z),(x,-.119,z),.021,6)
        m.block("dark",(0,sign*.107,2.423),(1.687,.049,.091))
        m.block("steel",(sign*1.318,0,2.895),(.048,.249,.91))
    for i in range(-3,4):
        m.tube("steel",(i*.22,-.113,2.381),(i*.22,.113,2.381),.009,6)

    # Centred along the original inclined walkway. A projecting grip rail is
    # set inside each stringer, keeping 1.80 m clear between the two grips.
    m = city.model("RailHandrails")
    for side in (-1,1):
        m.tube("zinc",(-.5,side*.932,0),(.5,side*.932,0),.025)
        m.block("dark",(0,side*1.071,-.374),(.999,.035,.073))
        # Set the bottom flange back: on the upper tier its inclined end
        # would otherwise project across the return at the top landing.
        m.block("steel",(-.006,side*1.07,-.798),(.987,.058,.095))

    m = city.model("RailClamp")
    for side in (-1,1):
        m.block("steel",(0,side*1.073,-.451),(.077,.041,.881))
        m.block("dark",(0,side*1.02,-.119),(.084,.162,.085))
        m.tube("dark",(0,side*.93,-.125),(0,side*.93,.011),.022)
        for z in (-.225,-.731):
            m.tube("zinc",(0,side*1.083,z),(0,side*1.109,z),.021,6)

    # Thin skid strips sit flush on top of the tilted metal plate.
    m = city.model("RailTreads")
    for n in range(6):
        x = (n+.5)/6-.5
        m.block("dark",(x,0,.002),(.018,1.832,.008))


def _track_parts(city):
    # Four sleepers per instance. Their boots go around the existing zinc
    # rails at +/-722 mm. Keep everything below the running surface.
    m = city.model("RailSleepers")
    for i in range(4):
        x = (i+.5)/4-.5
        m.block("grease",(x,0,-.129),(.077,2.474,.075))
        for side in (-1,1):
            y = side*.722
            m.block("rust",(x,y,-.087),(.071,.399,.03))
            for s in (-1,1):
                m.block("dark",(x,y+.096*s,-.058),(.039,.079,.041))
                m.block("steel",(x,y+.147*s,-.064),(.022,.047,.037))

    m = city.model("RailStringer")
    for side in (-1,1):
        y = side*1.49
        for z in (-.585,-.954):
            m.block("steel",(0,y,z),(1,.421,.067))
        m.block("dark",(0,side*1.654,-.773),(.046,.031,.328))
        for i in (-1,1):
            m.block("rust",(i*.25,side*1.656,-.77),(.014,.067,.364))
            for z in (-.679,-.857):
                m.block("rust",(i*.011,side*1.679,z),(.009,.029,.039))
    m.block("dark",(0,0,-.723),(.037,2.815,.278))

    m = city.model("RailCap")
    for z in (-1.603,-.947):
        m.block("rust",(0,0,z),(1.424,7.738,.075))
    for side in (-1,1):
        for y in (-3.48,-1.49,1.49,3.48):
            m.block("steel",(side*.64,y,-1.279),(.048,.359,.607))
            for z in (-1.093,-1.47):
                for v in (-.094,.094):
                    m.tube("dark",(side*.657,y+v,z),(side*.702,y+v,z),.038,6)

    # Faces into the end of a line. Collar around the existing amber stop.
    m = city.model("RailBuffer")
    m.block("dark",(0,0,1.075),(.391,.405,.075))
    for side in (-1,1):
        y = side*.722
        m.beam("rust",(0,y,.841),(1.388,y,-.049),.16)
        m.block("dark",(.925,y,.049),(1.218,.223,.117))
        m.tube("dark",(.209,y,.605),(.469,y,.605),.148,12)
        m.tube("steel",(.46,y,.605),(.522,y,.605),.21,12)
        for i in range(3):
            m.block("dark",(-.268,side*(.192+.361*i),.476),(.019,.124,.991),(18,0,0))

    # Inactive three-aspect signal on the outside of the opposite rail.
    m = city.model("RailSignal")
    m.block("steel",(0,0,-.077),(.328,.432,.177))
    m.tube("dark",(0,0,0),(0,0,2.266),.065)
    m.block("steel",(0,0,.462),(.216,.239,.679))
    m.block("dark",(0,0,2.201),(.188,.373,1.071),bevel=.04)
    for i,paint in enumerate(("oxblood","grease","dark")):
        z = 1.877+.325*i
        m.tube("steel",(-.09,0,z),(-.14,0,z),.126,12)
        m.tube(paint,(-.136,0,z),(-.154,0,z),.094,12)
        m.block("dark",(-.192,0,z+.117),(.215,.25,.028),(0,-9,0))
    for z in (1.155,1.47):
        m.tube("steel",(-.24,0,z),(.242,0,z),.024)


def _bezel(m,y):
    # A real opening in each retaining ring. Two lenses use the two halves
    # of the existing 370 x 140 mm lamp, including the failed starboard one.
    count = 16
    verts = [(x,y+r*cos(tau*i/count),1.41+r*sin(tau*i/count))
             for x,r in ((-7.44,.089),(-7.476,.086),(-7.48,.065),(-7.443,.063))
             for i in range(count)]
    faces = []
    for j in range(3):
        for i in range(count):
            a,b = j*count+i,j*count+(i+1)%count
            faces.append((a,a+count,b+count,b))
    m.surface("zinc",verts,faces)


def _cab(m,s):
    # The original dead-end dark band is the windscreen recess. Fold metal
    # around its perimeter, keeping the existing surface visible inside it.
    for side in (-1,1):
        for z in (2.118,3.022):
            m.block("rubber",(s*7.32,side*.932,z),(.043,.887,.076))
            m.block("zinc",(s*7.345,side*.932,z),(.018,.883,.023))
        for y in (.509,1.335):
            m.block("rubber",(s*7.321,side*y,2.57),(.051,.089,.857))
            m.block("zinc",(s*7.348,side*y,2.57),(.017,.021,.898))
        for z,dz in ((2.151,1),(2.989,-1)):
            for y,dy in ((.552,1),(1.289,-1)):
                m.beam("rubber",(s*7.324,side*(y+dy*.064),z),
                       (s*7.324,side*y,z+dz*.064),.037,.046)
        # Roof-hung wiper and a short clamped blade at the foot of each
        # recess. Set the wipers at different angles on the two cab sides.
        y = side*(.807 if side<0 else .987)
        m.tube("steel",(s*7.252,side*1.14,3.112),(s*7.389,side*1.14,3.112),.055,12)
        m.tube("dark",(s*7.385,side*1.14,3.112),(s*7.404,side*1.14,3.112),.031)
        m.beam("steel",(s*7.378,side*1.14,3.112),(s*7.372,y,2.466),.023,.029)
        m.beam("rubber",(s*7.35,y-side*.197,2.29),(s*7.35,y+side*.197,2.652),.023,.034)
        m.tube("zinc",(s*7.338,y,2.466),(s*7.392,y,2.466),.019)
        # Coloured marker in a recessed hood. Unlit, as on the wreck.
        m.tube("rubber",(s*7.263,side*1.189,3.271),(s*7.364,side*1.189,3.271),.101,14)
        m.tube("rust",(s*7.36,side*1.189,3.271),(s*7.371,side*1.189,3.271),.071,14)
        m.block("steel",(s*7.318,side*1.185,3.377),(.15,.237,.024))
        # The doorway projects 28.5 cm past the driver's windows.
        m.block("steel",(s*7.592,side*.444,1.998),(.071,.064,2.478))
        m.block("zinc",(s*7.633,side*.381,2.56),(.041,.058,.994))
        for z in (1.076,1.857,2.831):
            m.tube("zinc",(s*7.627,side*.45,z-.067),(s*7.627,side*.45,z+.067),.028)
        for z in (1.329,2.817):
            m.tube("steel",(s*7.248,side*.603,z),(s*7.427,side*.603,z),.029)
        m.tube("zinc",(s*7.421,side*.603,1.317),(s*7.421,side*.603,2.829),.026)
        for z in (1.061,1.154,1.925,2.012):
            m.block("zinc",(s*7.297,side*.944,z),(.052,.843,.031))
        m.tube("dark",(s*7.332,side*1.074,.914),(s*7.332,side*1.074,.684),.055)
        m.tube("rubber",(s*7.332,side*1.074,.685),(s*7.619,side*.584,.583),.042)
        m.tube("steel",(s*7.613,side*.584,.583),(s*7.67,side*.56,.577),.064)
    m.block("steel",(s*7.312,0,3.427),(.168,2.762,.067),bevel=.013)
    m.block("zinc",(s*7.211,0,3.52),(.128,2.537,.166),bevel=.034)
    m.block("dark",(s*7.207,0,3.616),(.099,2.471,.049))
    for z in (2.097,3.031):
        m.block("zinc",(s*7.622,0,z),(.053,.79,.059))
    m.block("steel",(s*7.59,0,1.337),(.05,.794,1.214),bevel=.018)
    for i in range(4):
        m.block("dark",(s*7.618,0,.972+i*.079),(.031,.514,.034))
    m.block("dark",(s*7.617,0,1.703),(.036,.548,.168))
    face = "left" if s<0 else "right"
    m.sign("paper","KEEP CLEAR",(s*7.642,0,1.707),.057,face)
    m.block("rubber",(s*7.629,-.288,1.467),(.047,.101,.154))
    m.tube("zinc",(s*7.65,-.288,1.465),(s*7.687,-.288,1.465),.029)
    m.tube("zinc",(s*7.682,-.288,1.465),(s*7.682,-.123,1.425),.019)
    m.block("steel",(s*7.301,0,.955),(.151,2.686,.121))
    m.block("rubber",(s*7.576,0,.658),(.429,.498,.257))
    m.block("steel",(s*7.26,0,.677),(.891,.32,.115))
    m.block("steel",(s*7.797,0,.656),(.091,.561,.294),bevel=.022)
    m.block("dark",(s*7.854,0,.658),(.036,.347,.191))
    m.tube("rust",(s*7.859,0,.658),(s*7.924,0,.658),.071,10)


def _rolling_stock(city):
    # Detail the eight existing shells. The doors still meet the deck at
    # 94 cm and the end headlights and temporary repairs remain exposed.
    m = city.model("RailCoach")
    for s in (-1,1):
        _cab(m,s)
        # Raised headlamp box around the actual light, open on the front.
        for z in (1.287,1.533):
            m.block("steel",(-7.356,s*1.03,z),(.201,.524,.093),bevel=.017)
        for y in (.813,1.247):
            m.block("steel",(-7.356,s*y,1.41),(.201,.082,.194))
        for y in (.938,1.122):
            _bezel(m,s*y)
        # Chamfered jacket at the corners and a drip strip under the roof.
        m.block("steel",(0,s*1.378,3.432),(14.599,.108,.106),bevel=.024)
        for i in (-1,1):
            m.block("zinc",(i*7.264,s*1.368,2.233),(.11,.113,2.365),(0,0,45))
            for z in (1.139,1.904,3.216):
                m.block("steel",(i*6.878,s*1.376,z),(.632,.061,.049))
            m.block("dark",(i*6.866,s*1.406,3.262),(.533,.032,.198))
            m.sign("paper","TRANSIT",(i*6.866,s*1.433,3.263),.078,"front" if s<0 else "back")
        for x in (-5.86,-2.23,2.23,5.86):
            w = 1.324 if abs(x)>3 else 2.97
            for z in (1.064,1.175,1.286,1.397,1.508,1.928,3.218,3.339):
                m.block("zinc",(x,s*1.392,z),(w,.041,.042))
            for z in (2.104,3.035):
                m.block("rubber",(x,s*1.409,z),(w,.05,.061))
                m.block("zinc",(x,s*1.432,z),(w,.024,.017))
        for x in (-4.46,0,4.46):
            m.block("dark",(x,s*1.469,3.328),(1.582,.082,.081))
            m.block("steel",(x,s*1.473,1.003),(1.444,.066,.094))
            for z in (2.136,2.964):
                m.block("rubber",(x,s*1.493,z),(1.145,.029,.052))
            for side in (-1,1):
                m.block("rubber",(x+side*.544,s*1.493,2.55),(.052,.029,.865))
                m.block("zinc",(x+side*.719,s*1.451,2.139),(.066,.086,2.367))
                m.block("steel",(x+side*.279,s*1.476,1.691),(.308,.021,.16))
        for x in (-6.46,-2.23,2.23,6.46):
            m.block("steel",(x,s*1.453,2.573),(.052,.032,.985))
        for x in (-4.68,4.68):
            for i in (-1,1):
                hub = x+i*.897
                m.tube("steel",(hub,s*1.016,.329),(hub,s*1.106,.329),.293,14)
                m.tube("dark",(hub,s*1.104,.329),(hub,s*1.159,.329),.148,10)
            m.block("rust",(x,s*1.172,.435),(2.426,.079,.127))
    for x in (-3.1,3.68):
        for i in range(-10,11):
            m.block("dark",(x+i*.127,0,3.913 if x<0 else 3.878),(.05,1.347,.025))
    # Separate, short-range lettering shared across the six sliding doors.
    m = city.model("RailDoorNotice")
    m.block("ink",(0,0,0),(.43,.013,.144))
    m.block("yellow",(0,-.007,.059),(.423,.007,.019))
    m.sign("enamel","Do not lean",(0,-.011,-.01),.045)


def _station(city,s,serial):
    # Orient asymmetric pieces with local Y across the platform. Where
    # +X needs to be uphill instead, choose its own basis without mirroring.
    out = (0 if s.horizontal else -90)+(180 if s.side<0 else 0)
    up = (0 if s.horizontal else 90)+(180 if s.along<0 else 0)
    h,e,p = s.floor,s.end,s.pos
    for i in range(int(e)):
        city.place("RailCoping",p(2*i-e+1,0,h),out,reach=24)
    length = 2*e-2.88
    n = round(length/1.78)
    for i in range(n):
        city.place("RailGuard",p((i+.5)*length/n-e,0,h),out,(length/n,1,1),55)
    city.place("RailBench",p(-2.65,0,h),out,reach=49)
    if s.horizontal:
        city.place("RailBench",p(7.38,0,h),out,reach=49)
    for x in (-6.8,5.2):
        city.place("RailColumn",p(x,0,h),out,reach=62)
    city.place("RailAwning",p(-1,0,h),out,reach=76)
    city.place("RailRoofStep",p(3.63,3.05,h),up,reach=60)
    if serial%4:
        city.place("RailLightGuard",p(-5.55,2.65,h+2.91),out,reach=32)
    for u in (-4.24,3.985):
        q = p(u,2.731,h+2.531)
        city.place("RailBullet_"+s.code,q,up-90,reach=73)
        city.place("RailSuspension",q,up-90,reach=73)
    # Keep the westward sightline to the farm clear at Kings Highway.
    exit_u = -7.885 if s.name=="KINGS HWY" else .689
    city.place("RailExit",p(exit_u,3.962,h+2.244),up,reach=63)
    city.place("RailGateway",p(-e,5.41,0),up-90,reach=65)
    city.place("RailSignal",p(e-1.34,-1.683,s.rail),up,reach=71)
    if s.name in ("SOUTH YARD","WOODLAWN","145 ST","BUSHWICK","VERNON","LIC","MELROSE","JFK"):
        city.place("RailCoach",p(0,0,s.rail),up,reach=67)
        city.place("RailBullet_"+s.code,p(-7.658,0,s.rail+2.57),up-90,.834,77)
        for u in (-4.46,0,4.46):
            for sign in (-1,1):
                city.place("RailDoorNotice",p(u+.328,sign*1.476,s.rail+1.948),
                           out+(180 if sign>0 else 0),reach=22)

    def ramp(t,z=0):
        return p(-e+(2*e-2.8)*t,5.41,.045+(h-.045)*t+z)
    city.aligned("RailHandrails",ramp(0,.897),ramp(1,.897),reach=48)
    n = round(dist(ramp(0),ramp(1))/1.79)
    for i in range(n):
        city.place("RailClamp",ramp((i+.5)/n,.897),up,reach=35)
        city.aligned("RailTreads",ramp(i/n),ramp((i+1)/n),reach=28)


def _line(city,code,path,roads,tunnels):
    def height(x,y):
        return rail.rail_height(code,(x/rail.DX,y/rail.DY))
    spine = list(rail._spine(path))
    if code=="A":
        spine.insert(1,(rail.DX,9*rail.DY,0,-1))
    for end,(x,y,u,v) in ((1,spine[0]),(-1,spine[-1])):
        city.place("RailBuffer",(x,y,height(x,y)),degrees(atan2(end*v,end*u)),reach=79)
    pts = [(x,y,height(x,y)) for x,y,u,v in spine]
    for a,b in zip(pts,pts[1:]):
        for model,length,reach in (("RailSleepers",3.2,49),("RailStringer",5.1,87)):
            count = round(dist(a,b)/length)
            start = a
            for i in range(count):
                end = tuple(x+(y-x)*(i+1)/count for x,y in zip(a,b))
                city.aligned(model,start,end,reach=reach)
                start = end
    for index,horizontal in rail._bays(path):
        if index in roads and index not in tunnels:
            x,y = rail.metres(index)
            city.place("RailCap",(x,y,height(x,y)),0 if horizontal else 90,reach=67)


def build(city):
    _platform_parts(city)
    _signs(city)
    _entry_parts(city)
    _track_parts(city)
    _rolling_stock(city)
    roads = {((a+c)/2,(b+d)/2) for (a,b),(c,d) in rail.network()[2]}
    roads.update(index for a,b,_ in rail.BRIDGES.values() for index,_ in rail._bays((a,b)))
    tunnels = {index for route in rail.TUNNELS.values() for index,_ in rail._bays(route)}
    for code,path in rail.LINES.items():
        _line(city,code,path,roads,tunnels)
    for serial,stop in enumerate(rail._stops()):
        _station(city,stop,serial)

