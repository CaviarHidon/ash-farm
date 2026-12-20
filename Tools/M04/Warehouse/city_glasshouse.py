"""Two-tier seedling benches at Farmstead::Hothouse.

Use the original centimetre datums for attachments. Neither the lower
concrete plinth, the nursery lamps nor the glazing needs to be replaced.
Reserve models are excluded from ClassicFarm with the rest of the estate.
"""
from math import cos, sin, tau

from city_farmstead import _Room


SIDES = (-1,1)


def _line(m,mat,r,*points):
    for a,b in zip(points,points[1:]):
        m.tube(mat,a,b,r,8)


def _gauge(m,x,y,z,angle):
    # Ticks on a recessed face, with the needle under a rolled brass lip.
    for mat,dy,r in (("face_steel",0,.142),("brass",-.052,.131),("enamel",-.07,.111)):
        m.tube(mat,(x,y+.05,z),(x,y+dy,z),r,16)
    for i in range(-5,6):
        a = i*.447
        def at(r):
            return x+r*sin(a),y-.077,z+r*cos(a)
        m.beam("ink" if i<4 else "oxblood",at(.076 if i%2 else .063),at(.099),.009)
    m.beam("oxblood",(x,y-.085,z),(x+.072*sin(angle),y-.085,z+.072*cos(angle)),.012)
    m.tube("dark",(x,y-.084,z),(x,y-.094,z),.016,6)
    m.sign("ink","BAR",(x,y-.079,z-.049),.029)


def _wheel(m,x,y,z):
    m.tube("brass",(x,y+.12,z),(x,y,z),.029)
    ring = [(x+.128*cos(i*tau/12),y,z+.128*sin(i*tau/12)) for i in range(12)]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        m.beam("oxblood",a,b,.026)
    for a in ring[::3]:
        m.beam("oxblood",a,(x,y,z),.021)
    m.tube("face_zinc",(x,y-.028,z),(x,y+.037,z),.037,6)


def _benches(city):
    # The two original 1.44 m timber decks have faces at z=1.265/1.415
    # and 2.155/2.305. Uprights run along the edges outside the two rows
    # of cabbage starts, with a saddle below the upper deck.
    m = city.model("ReserveBenchPost")
    m.block("face_steel",(0,0,2.128),(1.411,.099,.063))
    for s in SIDES:
        x = .677*s
        m.block("face_zinc",(x,0,1.765),(.065,.083,.738))
        m.block("face_steel",(x,0,1.422),(.086,.207,.051))
        for d in SIDES:
            m.beam("face_steel",(x,0,1.827),(x,d*.294,2.148),.041)
            m.block("face_zinc",(x,d*.272,2.135),(.068,.114,.047))
        m.block("dark",(s*.713,0,1.64),(.059,.097,.974))
        m.block("face_zinc",(s*.696,0,.673),(.052,.099,1.119))
        m.block("face_steel",(s*.695,0,.161),(.081,.143,.117))
        for h in (.286,1.103,1.354,2.051):
            m.tube("brass",(.718*s,0,h),(.759*s,0,h),.024,6)

    # Each 2.86 m span has a fresh-water rail, a return skirt and an
    # overhead feeder. Keep the lowest nozzle clear of the planted row.
    m = city.model("ReserveBenchBay")
    for h in (1.278,2.177):
        for s in SIDES:
            m.block("face_steel",(s*.717,0,h),(.039,2.761,.051))
    m.block("face_concrete",(-.676,0,.679),(.047,2.748,1.048))
    for j in range(2):
        y = (j-.5)*1.346
        m.block("face_steel",(-.704,y,.674),(.041,1.32,.927))
        m.block("face_zinc",(-.725,y,.674),(.013,1.249,.849))
        m.block("dark",(-.735,y,.763),(.025,.951,.279))
        for i in range(3):
            m.block("face_steel",(-.749,y,.683+i*.078),(.049,.882,.031),rot=(0,19,0))
        for d in SIDES:
            m.block("dark",(-.743,y+.577*d,.559),(.031,.066,.176))
    m.block("rubber",(-.697,0,.211),(.074,2.761,.107))
    m.tube("painted",(-.742,-1.435,1.048),(-.742,1.435,1.048),.036)
    m.tube("face_steel",(0,-1.436,2.055),(0,1.436,2.055),.032)
    for d in SIDES:
        y = d*.733
        m.block("dark",(-.723,y,1.051),(.109,.071,.112))
        m.tube("face_zinc",(-.742,y-.041,1.048),(-.742,y+.041,1.048),.046)
        m.block("face_steel",(0,y,2.131),(.829,.062,.051))
        m.tube("brass",(-.367,y,2.055),(.367,y,2.055),.024,6)
        for s in SIDES:
            m.block("dark",(s*.322,y,2.076),(.044,.05,.107))
            m.tube("brass",(s*.322,y,2.071),(s*.322,y,1.981),.033,6)
            m.tube("rubber",(s*.322,y,2.006),(s*.322,y,1.977),.04,6)

    # Short unions at every saddle and a separate solid elbow for the
    # inboard bend. The sleeves are centred on the old 4 cm overhang.
    m = city.model("ReserveBenchJoint")
    m.tube("face_steel",(0,-.086,1.048),(0,.086,1.048),.044)
    for y in (-.061,.061):
        m.tube("brass",(0,y-.012,1.048),(0,y+.012,1.048),.049,8)
    m.block("dark",(0,0,1.149),(.083,.078,.123))


def _headers(city):
    # Front and rear manifolds occupy the blind ends of the original
    # solid benches, not the two walk-through doorways between them.
    for side in SIDES:
        m = city.model("ReserveBench"+("Left" if side<0 else "Right"))
        m.block("face_steel",(0,-.027,.687),(1.327,.091,1.109),bevel=.027)
        m.block("face_zinc",(0,-.078,.697),(1.206,.042,.985))
        for s in SIDES:
            m.block("dark",(s*.602,-.081,.681),(.054,.089,1.086))
            for z in (.302,1.093):
                m.tube("brass",(s*.605,-.164,z),(s*.605,-.116,z),.026,6)
        m.block("dark",(-.301,-.113,1.163),(.496,.059,.132))
        m.sign("paper","FILTER",(-.3,-.155,1.162),.089)
        # Twin shutoffs feed a replaceable sediment cartridge and dial.
        m.tube("face_steel",(-.56,-.179,.462),(.538,-.179,.462),.052)
        m.tube("painted",(-.531,-.177,.462),(-.531,.043,.462),.052)
        m.tube("brass",(-.362,-.178,.46),(-.362,-.178,.723),.049)
        m.tube("brass",(-.362,-.179,.742),(-.362,-.269,.742),.05)
        _gauge(m,-.362,-.268,.742,.412*side)
        m.tube("dark",(.034,-.2,.305),(.034,-.2,.873),.118,12)
        m.tube("painted",(.034,-.2,.34),(.034,-.2,.841),.124,12)
        for z in (.339,.414,.761,.845):
            m.tube("face_zinc",(.034,-.2,z-.021),(.034,-.2,z+.022),.14,10)
        m.tube("brass",(.034,-.2,.252),(.034,-.2,.341),.039,6)
        m.tube("face_steel",(.417,-.184,.391),(.417,-.184,.941),.046)
        m.tube("brass",(.417,-.185,.613),(.417,-.185,.767),.078,8)
        _wheel(m,.417,-.328,.68)
        _line(m,"painted",.036,(.417,-.184,.927),(.417,-.186,1.048),
              (-.742*side,-.186,1.048),(-.742*side,.341,1.048))
        # Riser terminates in the overhead emitter rail at z=2.055.
        _line(m,"face_zinc",.032,(.034,-.2,.851),(.034,-.2,1.198),
              (0,-.193,1.272),(0,-.193,1.988),(0,-.126,2.055),(0,.317,2.055))
        for z in (1.347,1.929):
            m.tube("brass",(0,-.193,z-.034),(0,-.193,z+.034),.047)
        m.block("face_steel",(0,-.119,1.351),(.071,.175,.054))


def _light(city):
    # The warm lens is part of the original installation. Both hangers
    # rise to the underside of the first arched chord at x = +/-0.688 m.
    m = city.model("ReserveGrowLight")
    m.block("face_zinc",(0,0,3.683),(1.899,.203,.092),bevel=.017)
    m.block("face_steel",(0,0,3.751),(.492,.181,.092))
    for s in SIDES:
        m.block("face_steel",(s*.924,0,3.612),(.068,.203,.123))
        m.block("face_steel",(0,s*.094,3.65),(1.814,.028,.076),rot=(s*19,0,0))
        x = s*.688
        m.block("face_steel",(x,0,6.223),(.169,.171,.093),rot=(0,s*7.5,0))
        m.tube("dark",(x,0,3.744),(x,0,6.223),.018,6)
        m.tube("brass",(x,0,6.09),(x,0,6.184),.036,6)
        m.tube("face_zinc",(x,0,3.714),(x,0,3.853),.037,6)
        m.block("old_paint",(x,-.104,3.684),(.144,.021,.05))
    _line(m,"rubber",.013,(.212,0,3.782),(.288,0,3.986),(.59,0,4.137),
          (.655,0,4.245),(.655,0,6.187))


def _supply(city):
    # Existing water channels run 76 cm above the ground. Clamp the
    # settling pot and service valves to their lower edge. No connection
    # crosses the walking strip between the runnel and the eastern house.
    m = city.model("ReserveSupply")
    m.block("face_steel",(0,-.034,.429),(1.487,.091,.603),bevel=.019)
    for d in SIDES:
        m.block("face_zinc",(d*.678,-.074,.524),(.088,.136,.776))
        m.beam("face_steel",(d*.679,-.082,.146),(d*.679,-.236,.327),.062)
        for z in (.209,.832):
            m.tube("dark",(d*.681,-.128,z),(d*.681,-.173,z),.039,6)
        m.block("dark",(d*.312,-.169,.299),(.078,.184,.066))
    m.block("face_zinc",(0,-.168,.313),(1.416,.216,.049))
    _line(m,"painted",.046,(-.576,.061,.417),(-.576,-.176,.417),
          (.556,-.176,.417),(.556,-.176,.761),(.556,-.041,.761))
    m.tube("brass",(-.429,-.168,.412),(-.429,-.168,.619),.048)
    m.tube("brass",(-.429,-.166,.629),(-.429,-.226,.629),.051)
    _gauge(m,-.429,-.204,.634,.233)
    m.tube("dark",(-.067,-.203,.344),(-.067,-.203,.701),.119,12)
    for z in (.349,.669):
        m.tube("face_zinc",(-.067,-.203,z-.021),(-.067,-.203,z+.029),.133,12)
    m.tube("brass",(.283,-.174,.391),(.283,-.174,.582),.067,8)
    _wheel(m,.283,-.309,.548)
    m.block("dark",(-.069,-.32,.509),(.208,.036,.134))
    m.sign("paper","IN",(-.069,-.346,.512),.076)

    m = city.model("ReserveWallClip")
    for d in SIDES:
        x = .143*d
        m.block("face_zinc",(x,-.014,.61),(.043,.083,.774))
        m.beam("face_steel",(x,-.031,.479),(x,-.121,.729),.045)
        m.block("dark",(x,-.058,.735),(.061,.134,.059))
        m.tube("brass",(x,-.043,.35),(x,-.087,.35),.028,6)
    m.block("face_steel",(0,-.053,.276),(.359,.116,.113))


def build(city):
    _benches(city)
    _headers(city)
    _light(city)
    _supply(city)
    for e,outside in ((-3420,-1),(-2560,1)):
        p = _Room(city,e,-4060)
        for side in SIDES:
            yaw = 0 if side>0 else 180
            for j in range(-6,7):
                y = j*286
                p.fit("BenchPost",side*199,y,0,yaw,44)
                p.fit("BenchJoint",side*124.8,y,0,yaw,28)
                if j<6:
                    p.fit("BenchBay",side*199,y+143,0,yaw,44)
            for end in SIDES:
                # The northern header is rotated, including the union
                # that connects to its aisle-side water rail.
                key = "BenchLeft" if end*side>0 else "BenchRight"
                p.fit(key,side*199,end*1745,0,90*(1+end),41)
        for j in range(-5,6):
            p.fit("GrowLight",0,j*305,0,reach=49)
            if j%2:
                p.fit("Supply" if abs(j)==5 else "WallClip",
                      outside*380,j*305,0,90*outside,42)
