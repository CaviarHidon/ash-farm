"""Small exterior fittings for the default estate in Farmstead.cpp.

Use FRoom positions in east, north and up centimetres for every attachment.
Only at placement do we cross into the city's metre frame. All meshes use
the Reserve prefix so ClassicFarm can omit the entire layer.
"""
from math import cos, radians, sin, tau

import ny_plan


class _Room:
    def __init__(self,city,e,n,h=0):
        self.city = city
        self.origin = e,n,h

    def fit(self,name,e,n,h,yaw=0,reach=62):
        at = tuple((base+delta)/100-offset for base,delta,offset in
                   zip(self.origin,(e,n,h),ny_plan.ORIGIN))
        self.city.place("Reserve"+name,at,yaw,reach=reach)


def _plate(m,word,mat,at,w,h,size):
    x,y,z = at
    m.block("steel",(x,y-.022,z),(w,.058,h),bevel=.013)
    m.block(mat,(x,y-.057,z),(w-.042,.029,h-.036))
    m.sign("paper",word,(x,y-.078,z),size)
    for s in (-1,1):
        m.tube("brass",(x+s*(w/2-.055),y-.064,z),(x+s*(w/2-.055),y-.092,z),.015,6)


def _shell(m,mat,x,y,profile,n=16):
    # Turn an open metal or ceramic section upwards around the vertical axis.
    points = [(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for r,z in profile for i in range(n)]
    faces = []
    for k in range(len(profile)-1):
        for i in range(n):
            a,b = n*k+i,n*k+(i+1)%n
            faces.append((a,b,b+n,a+n))
    m.surface(mat,points,faces)


def _ring(m,mat,x,y,z,r,w,n=24):
    points = [(x+r*cos(i*tau/n),y,z+r*sin(i*tau/n)) for i in range(n)]
    for a,b in zip(points,points[1:]+points[:1]):
        m.beam(mat,a,b,w)


def _herbs(m,x,y,s):
    _shell(m,"rust",x,y,[(.075,.031),(.102,.192),(.116,.198),(.116,.23),(.093,.23)],12)
    m.tube("grease",(x,y,.191),(x,y,.223),.095,12)
    for i in range(9):
        a = i*2.4+s
        r = .076+.009*i
        h = .431-.019*i
        def p(u,v,z):
            return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z
        pts = [p(0,0,.215),p(.52*r,.032,h),p(r,0,h-.021),
               p(.52*r,-.032,h),p(.58*r,0,h+.016),p(.58*r,0,h+.004)]
        faces = [(0,3,4),(3,2,4),(2,1,4),(1,0,4)]
        m.surface("olive" if i%3 else "leaf",pts,faces+[(b,a,5) for a,b,_ in faces])


def _lodges(city):
    # The narrow name board is attached to the original crossbar. It never
    # drops below the 2.60 m opening or conceals the warm lamp behind it.
    rooms = ((-2460,"Home","RESIDENCE","olive"),(-450,"Bunks","BUNKHOUSE","painted"),
             (-4540,"Clinic","CLINIC","oxblood"))
    for _,key,title,colour in rooms:
        m = city.model("Reserve"+key)
        _plate(m,title,colour,(0,0,0),1.917,.313,.167)
        for s in (-1,1):
            m.block("face_zinc",(s*.828,.051,0),(.081,.113,.281))

    # Bronze cage on the entry post. The socket is fed from the underside
    # of the porch beam. The light itself belongs to Farmstead::Lodge.
    m = city.model("ReserveSconce")
    m.block("face_steel",(0,0,.12),(.206,.118,.473),bevel=.023)
    m.beam("rust",(0,-.024,.291),(0,-.32,.291),.052)
    m.tube("dark",(0,-.268,.212),(0,-.268,.323),.045)
    m.tube("warm",(0,-.268,-.063),(0,-.268,.143),.065,10)
    _shell(m,"rust",0,-.268,[(.166,.117),(.171,.143),(.063,.219),(.039,.219)],12)
    for i in range(8):
        a = i*tau/8
        x,y = .099*cos(a),-.268+.099*sin(a)
        m.beam("brass",(x,y,-.099),(x,y,.14),.016)
    for z in (-.111,.122):
        m.tube("dark",(0,-.268,z),(0,-.268,z+.034),.126,12)
    m.tube("rubber",(0,.014,.31),(0,.014,.739),.016)

    # Slotted spark arrestor above the existing stove pipe, with a flashing
    # skirt following the 21-degree pitch on the uncovered east roof slope.
    m = city.model("ReserveChimney")
    slope = sin(radians(21))/cos(radians(21))
    vertices = [(r*cos(a),r*sin(a),z-r*cos(a)*pitch)
                for r,z,pitch in ((.459,4.504,slope),(.413,4.609,slope),(.274,4.853,0))
                for a in (i*tau/16 for i in range(16))]
    m.surface("face_steel",vertices,[(i,j,j+16,i+16) for i in range(32)
                                     for j in [(i+1 if i%16!=15 else i-15)]])
    for z in (4.823,5.473,6.015):
        m.tube("face_zinc",(0,0,z),(0,0,z+.068),.293,16)
        m.block("rust",(0,-.294,z+.031),(.098,.069,.097))
    for i in range(12):
        x,y = .303*cos(i*tau/12),.303*sin(i*tau/12)
        m.beam("steel",(x,y,6.126),(x,y,6.463),.042)
    _shell(m,"rust",0,0,[(.453,6.424),(.453,6.484),(.375,6.561),(.051,6.68)])
    m.tube("dark",(0,0,6.661),(0,0,6.698),.064,12)

    # A tray below the eastern sill leaves the west-hand crate and the
    # bedroom view free. Give each of the three lodges a distinct use.
    m = city.model("ReserveShelf")
    m.block("face_wood",(0,-.262,0),(1.339,.548,.077),bevel=.012)
    m.block("face_steel",(0,-.537,.031),(1.369,.038,.095))
    for s in (-1,1):
        u = s*.493
        m.block("face_steel",(u,-.026,-.131),(.085,.086,.388))
        m.beam("rust",(u,-.045,-.303),(u,-.485,-.036),.051)
        m.tube("brass",(u,-.052,-.216),(u,-.094,-.216),.022,6)
    m = city.model("ReserveHerbs")
    for i in range(4):
        _herbs(m,.305*(i-1.5),-.23-.066*(i%2),i*.421)
    m = city.model("ReserveMess")
    for j in range(4):
        x = .244*(j-1.5)
        for k in range(2 if j in (1,3) else 1):
            h = .132*k
            _shell(m,"enamel" if j%2 else "painted",x,-.278,
                   [(.08,h+.035),(.098,h+.189),(.086,h+.19),(.069,h+.052)],12)
            m.tube("steel",(x,-.278,h+.032),(x,-.278,h+.053),.081,12)
            _ring(m,"steel",x+.119,-.278,.12+h,.044,.014,10)
    m = city.model("ReserveKit")
    m.block("olive",(0,-.289,.207),(.809,.392,.336),bevel=.029)
    m.block("face_steel",(0,-.292,.357),(.815,.402,.048))
    for s in (-1,1):
        m.block("brass",(s*.275,-.493,.304),(.081,.037,.151))
        m.block("dark",(s*.103,-.268,.415),(.034,.037,.082))
    m.block("dark",(0,-.268,.449),(.241,.046,.034))
    for i,(w,h) in enumerate(((.194,.063),(.063,.194))):
        m.block("paper",(0,-.491-i*.004,.205),(w,.028,h))
    for (north,key,_,_),item in zip(rooms,("Herbs","Mess","Kit")):
        p = _Room(city,3070,north)
        p.fit(key,0,-682,279)
        p.fit("Chimney",233,233,0,reach=104)
        p.fit("Shelf",293,-478,67)
        p.fit(item,293,-478,67,reach=44)
        for e in (-223,223):
            p.fit("Sconce",e,-666,207)


def _workshop(city):
    p = _Room(city,-3030,-912)
    m = city.model("ReserveRoller")
    _plate(m,"SALVAGE   WORKS","ink",(0,0,0),3.511,.429,.253)
    for s in (-1,1):
        # Bolt-on bearing plates return around the original shutter box.
        x = 2.447*s
        m.block("face_steel",(x,.327,0),(.117,.716,.591))
        m.tube("steel",(x,.31,0),(2.592*s,.31,0),.252,12)
        for z in (-.188,.188):
            m.block("dark",(2.172*s,.264,z),(.099,.601,.219))
            m.tube("brass",(2.172*s,0,z),(2.172*s,-.067,z),.035,6)
        m.block("steel",(2.216*s,.342,-.878),(.089,.148,1.248))
        for i in range(10):
            z = -.26-.16*i
            m.block("face_steel",(2.123*s,.282,z),(.158,.075,.104))
            m.tube("brass",(2.122*s,.278,z),(2.122*s,.222,z),.021,6)
    m.block("steel",(0,.336,-1.79),(4.299,.161,.117))
    for j in range(-6,7):
        m.block("old_paint",(.298*j,.288,-1.785),(.151,.118,.036))
    p.fit("Roller",0,-1002.5,465,reach=81)

    # Manual pull chain on the west drum, well outside the 4.08 m lane.
    m = city.model("ReservePullChain")
    for u in (-.066,.069):
        m.tube("rust",(u-.034,0,0),(u+.034,0,0),.276,16)
    m.tube("steel",(-.074,0,0),(.148,0,0),.19,12)
    for s in (-1,1):
        m.tube("steel",(0,s*.226,0),(0,s*.077,-3.264),.022)
        for j in range(17):
            t = (j+.5)/17
            y = s*(.226-.149*t)
            m.block("brass",(0,y,-3.264*t),(.061,.062,.068))
    m.block("face_zinc",(0,.149,-3.298),(.256,.429,.185))
    m.block("rust",(0,-.054,-3.312),(.332,.087,.241))
    m.block("steel",(0,.33,-3.298),(.186,.171,.384))
    p.fit("PullChain",-260,-971.5,465,reach=56)

    # Button station and cable run flank the east jamb. The switch is
    # supported by the flat land between the jamb and the first pressed rib.
    m = city.model("ReserveShutterDrive")
    m.tube("dark",(-.093,0,4.65),(.007,0,4.65),.189,12)
    m.tube("face_steel",(0,0,4.65),(.645,0,4.65),.245,12)
    for i in range(6):
        u = .119+.074*i
        m.tube("zinc",(u,0,4.65),(u+.035,0,4.65),.272,12)
    m.block("face_steel",(.29,.121,4.381),(.744,.531,.102))
    m.beam("rust",(.379,.279,4.024),(.379,-.014,4.391),.078)
    m.tube("steel",(0,.252,1.669),(0,.252,4.371),.042)
    m.beam("steel",(0,.252,4.32),(0,.094,4.537),.078)
    for h in (2.022,2.853,3.997):
        m.block("face_zinc",(0,.274,h),(.188,.149,.069))
    m.block("old_paint",(0,.199,1.472),(.316,.281,.593),bevel=.024)
    m.block("ink",(0,.042,1.464),(.256,.051,.508))
    for h,mat in ((1.325,"oxblood"),(1.584,"olive")):
        m.tube("face_zinc",(0,.019,h),(0,-.039,h),.088,12)
        m.tube(mat,(0,-.037,h),(0,-.075,h),.069,12)
    p.fit("ShutterDrive",262,-971.5,0)

    # Industrial gooseneck lamps with metal guards above the intake grilles.
    m = city.model("ReserveTaskLamp")
    m.tube("face_zinc",(0,.087,0),(0,-.091,0),.166,12)
    arm = [(0,-.065,0),(0,-.168,.158),(0,-.439,.235),(0,-.68,.187),(0,-.72,.047)]
    for a,b in zip(arm,arm[1:]):
        m.tube("steel",a,b,.046)
    _shell(m,"face_steel",0,-.72,[(.329,-.208),(.331,-.139),(.139,-.013),(.082,.101),(.036,.101)])
    m.tube("warm",(0,-.72,-.222),(0,-.72,-.184),.238,12)
    for u in (-.166,0,.166):
        m.beam("steel",(u,-.974,-.207),(u,-.464,-.207),.017)
    for e in (-495,495):
        p.fit("TaskLamp",e,-945,476)


def _nursery(city):
    # A close-fitting safety guard bridges the seven existing fan bars.
    m = city.model("ReserveGuard")
    for r in (.226,.456,.702,.93,1.003):
        _ring(m,"face_zinc" if r>.9 else "steel",0,0,0,r,.044 if r>.9 else .032,32)
    for j in range(8):
        a = j*tau/8
        def at(r,v):
            return r*cos(a),v,r*sin(a)
        m.beam("steel",at(.196,0),at(1.003,0),.031)
        m.tube("face_steel",at(.968,.501),at(.968,-.043),.043,8)
        m.tube("brass",at(.968,-.058),at(.968,-.024),.059,6)
    m.tube("dark",(0,.078,0),(0,-.066,0),.198,16)
    m.tube("brass",(0,-.049,0),(0,-.086,0),.132,12)
    for j in range(4):
        m.tube("steel",(-.097,-.087,-.056+.037*j),(.097,-.087,-.056+.037*j),.009,6)
    for i,e in enumerate((-3420,-2560)):
        # Both temperatures are fixed markings on the old control housings.
        # Keep them inside the opaque part below the actual seedling windows.
        p = _Room(city,e,-5890)
        m = city.model("ReserveNursery"+str(i))
        m.block("steel",(0,.091,0),(1.316,.258,.648),bevel=.032)
        m.block("ink",(-.115,-.029,.042),(.83,.068,.363))
        m.sign("paper",("21 C","23 C")[i],(-.115,-.069,.068),.216)
        for j in range(10):
            m.block("patina" if j<7+i else "steel",(-.431+.069*j,-.07,-.076),(.056,.025,.041))
        for s in (-1,1):
            m.tube("face_zinc",(.468,.016,.069+s*.124),(.468,-.104,.069+s*.124),.089,10)
            m.tube("olive" if s>0 else "oxblood",(.468,-.117,.069+s*.124),
                   (.468,-.094,.069+s*.124),.066,10)
        _plate(m,"NURSERY  0"+str(i+2),"painted",(-.046,-.025,-.208),1.11,.213,.11)
        p.fit("Nursery"+str(i),-255,-49,151,reach=48)
        p.fit("Guard",0,-64,478,reach=86)

    # Segmented rolls of shade cloth resting on the existing steel ridge.
    # The brackets fall on the arched trusses, clear of the glazed chords.
    m = city.model("ReserveShade")
    m.tube("canvas",(0,-1.452,0),(0,1.452,0),.147,12)
    m.tube("steel",(0,-1.527,0),(0,1.527,0),.054)
    for s in (-1,1):
        m.tube("rust",(0,s*1.246,0),(0,s*1.343,0),.155,12)
        m.block("face_zinc",(0,s*1.49,-.063),(.126,.064,.296))
        m.block("steel",(0,s*1.49,-.188),(.151,.095,.056))
    for e in (-3420,-2560):
        p = _Room(city,e,-4060)
        for j in range(-6,6):
            p.fit("Shade",0,(j+.5)*305,661,reach=92)


def _archive(city):
    gallery = _Room(city,-620,3640)
    # The bas-relief above the gallery is paired with a bridge model visible
    # through the doorway. Fit a bronze frame around the original cables.
    m = city.model("ReserveGallery")
    _plate(m,"BROOKLYN   BRIDGE","ink",(0,0,-.633),3.384,.368,.195)
    for s in (-1,1):
        m.block("brass",(s*2.534,0,0),(.072,.112,1.851))
        m.block("brass",(0,0,s*.901),(5.122,.112,.065))
        for t in (-1,1):
            m.block("steel",(s*2.489,-.036,t*.843),(.216,.116,.206))
            m.tube("brass",(s*2.489,-.082,t*.843),(s*2.489,-.123,t*.843),.052,8)
        # Finish the anchorages outside the end towers.
        for j in range(1,7):
            u = 1.02+.18*j
            m.beam("face_zinc",(s*u,-.081,-.28),(s*u,-.081,.54-.18*j*.63),.029)
        m.block("brass",(s*2.271,-.117,-.28),(.212,.089,.152))
    gallery.fit("Gallery",0,-843,449,reach=69)

    # Architectural study panels under the west window hood. Stop before
    # the concrete pilaster at each end. The opposite facade is stair-side.
    for i,(title,h) in enumerate((("EMPIRE",.841),("CHRYSLER",.886),("FLATIRON",.689))):
        m = city.model("ReserveStudy"+str(i))
        m.block("face_wood",(0,0,0),(1.015,.127,1.227),bevel=.015)
        m.block("painted",(0,-.068,0),(.951,.042,1.164))
        for j in range(9):
            m.block("steel",(0,-.092,-.474+j*.119),(.881,.013,.009))
        m.sign("paper",title,(0,-.104,-.456),.094)
        for s in (-1,1):
            m.block("brass",(s*.435,-.101,0),(.015,.025,1.069))
            for j in (-1,1):
                m.tube("brass",(s*.448,-.092,j*.543),(s*.448,-.117,j*.543),.019,6)
        # Small skyline silhouettes, drawn as lines on a ruled plate.
        if i==0:
            for j in range(-3,4):
                m.block("paper",(.068*j,-.114,-.336+.47*h-.047*abs(j)),
                        (.048,.018,.94*h-.094*abs(j)))
            m.block("brass",(0,-.121,.456),(.025,.021,.146))
        elif i==1:
            for j in range(-2,3):
                m.block("paper",(.079*j,-.114,-.125),(.046,.018,.43))
            for j in range(4):
                for s in (-1,1):
                    m.beam("brass",(s*(.186-.037*j),-.114,.104+.081*j),
                           (0,-.114,.235+.081*j),.023)
        else:
            for s in (-1,1):
                m.beam("paper",(0,-.117,-.336),(s*.296,-.117,h-.306),.036)
                m.beam("paper",(s*.296,-.117,-.336),(s*.296,-.117,h-.306),.036)
            for j in range(6):
                m.block("paper",(0,-.109,-.299+.13*j),(.628,.027,.021))
        gallery.fit("Study"+str(i),-465-155*i,-844,247,reach=56)

    archive = _Room(city,-392,3680,604)
    # Name panel on the deep south apron, below the run of eight lights.
    m = city.model("ReserveArchive")
    _plate(m,"CIVIC   ARCHIVE","oxblood",(0,0,0),3.946,.568,.303)
    for s in (-1,1):
        m.block("brass",(s*3.051,-.027,0),(2.172,.061,.076))
    archive.fit("Archive",0,-612,51)
    m = city.model("ReserveEyebrow")
    for y in (-.142,.142):
        m.block("face_zinc",(0,y,0),(1.808,.098,.161))
    for u in (-.739,-.369,0,.369,.739):
        m.block("steel",(u,0,0),(.062,.478,.211))
        m.tube("brass",(u,-.221,0),(u,-.258,0),.033,6)
    for j in range(8):
        archive.fit("Eyebrow",(j-3.5)*184,-690,286)


def _dish(m):
    # A spun metal reflector with a shaded back, a feed at the focus and
    # an inclined elevation axis. All three legs seat on a common curb.
    m.block("face_steel",(0,.245,.067),(1.764,1.716,.156),bevel=.037)
    m.tube("dark",(0,.201,.122),(0,.201,.309),.431,16)
    m.tube("face_zinc",(0,.201,.287),(0,.201,1.824),.171,12)
    for s in (-1,1):
        m.beam("rust",(s*.663,.814,.112),(0,.201,1.442),.095)
        m.block("dark",(s*.662,.815,.156),(.231,.244,.154))
    m.tube("face_steel",(-.576,.164,1.897),(.576,.164,1.897),.186,12)
    for s in (-1,1):
        m.beam("steel",(s*.381,.149,1.895),(s*.549,-.02,2.218),.116)
        m.tube("brass",(.54*s,.164,1.897),(.617*s,.164,1.897),.107,10)
    c,s = cos(radians(26)),sin(radians(26))
    def pt(j,r,d=0):
        a = j*tau/24
        v = r*sin(a)
        return r*cos(a),v*s-d*c,1.97+v*c+d*s
    profile = [(.035,0),(.328,.031),(.642,.114),(.96,.256),(1.244,.429),
               (1.26,.359),(.96,.179),(.642,.037),(.328,-.047),(.035,-.079)]
    pts = [pt(i,r,d) for r,d in profile for i in range(24)]
    for j in range(len(profile)-1):
        k = 24*j
        m.surface("white" if j<4 else "face_steel",pts[k:k+48],
                  [(i,i+24,(i+1)%24+24,(i+1)%24) for i in range(24)])
    for i in range(24):
        m.beam("face_zinc",pt(i,1.237,.426),pt(i+1,1.237,.426),.064)
        if not i%8:
            m.beam("steel",pt(i,1.237,.426),pt(0,0,.889),.046)
        if not i%3:
            for (r,d),(t,b) in zip(profile[5:],profile[6:]):
                m.beam("face_zinc",pt(i,r,d-.021),pt(i,t,b-.021),.081)
    m.tube("steel",pt(0,0,-.271),pt(0,0,.079),.247,12)
    m.tube("brass",pt(0,0,.763),pt(0,0,1.017),.119,12)
    m.tube("dark",pt(0,0,.749),pt(0,0,.809),.182,12)


def _command(city):
    p = _Room(city,2210,3635,1534)
    # The southern rail starts 325 mm above the roof. Fit an inward-facing
    # base shoe and socket to all sixteen posts, just inside the fascia.
    m = city.model("ReserveRailShoe")
    m.block("face_steel",(0,.081,.018),(.184,.251,.051))
    m.block("steel",(0,0,.206),(.087,.087,.408))
    m.block("face_zinc",(0,.006,.371),(.109,.109,.079))
    m.beam("steel",(0,.169,.039),(0,.026,.251),.042)
    for x in (-.061,.061):
        m.tube("rust",(x,.137,.039),(x,.137,.067),.021,6)
    for i in range(16):
        p.fit("RailShoe",100*i-770,-575,453.5,reach=132)

    # MillTower's higher rear rail is 25 cm south of its roof slab. The
    # projecting deck laps that slab and spans the step to the command
    # building, where the last three bays need their own bearing frame.
    m = city.model("ReserveMillDeck")
    m.block("tread",(0,.332,-.033),(13.254,.914,.068))
    m.block("face_steel",(0,-.024,-.117),(13.246,.143,.124))
    m.block("rust",(0,-.103,-.169),(13.26,.044,.048))
    for x in range(14):
        m.block("face_zinc",(x-6.5,0,.013),(.152,.144,.039))
        if x<11:
            m.beam("steel",(x-6.5,.283,-.391),(x-6.5,-.014,-.116),.081)
    # Socket the eight short brass uprights on the older service landing.
    for i in range(8):
        x = -5.73+1.39*i
        m.block("face_steel",(x,-.2,-1.273),(.108,.129,.092))
        m.beam("brass",(x,-.2,-.346),(x,-.025,-.124),.056)
    m.block("face_steel",(5.036,.681,-.117),(3.138,.159,.124))
    for y in (0,.681):
        for x in (4.5,6.5):
            m.block("steel",(x,y,-.829),(.103,.113,1.419))
            m.block("face_zinc",(x,y,-1.584),(.214,.255,.106))
        m.beam("rust",(4.5,y,-1.472),(6.5,y,-.191),.077)
        m.beam("rust",(4.5,y,-.191),(6.5,y,-1.472),.077)
    p.fit("MillDeck",-1120,-405,616,reach=145)
    _dish(city.model("ReserveRadio"))
    p.fit("Radio",506,-242,453.5,22,reach=134)
    m = city.model("ReserveFeed")
    # Keep the cable tray on the roof, just south of the two mast stays.
    for x in (-.134,.134):
        m.block("face_steel",(x,0,.144),(.052,2.786,.122))
    for k in range(9):
        m.block("steel",(0,.328*(k-4),.091),(.336,.069,.063))
    for k in (-1,0,1):
        u = .066*k
        m.tube("rubber",(u,-1.43,.151),(u,1.412,.151),.03)
    for v in (-1.173,0,1.173):
        m.block("face_zinc",(0,v,.076),(.531,.138,.156))
        m.block("steel",(0,v,.196),(.337,.059,.044))
    p.fit("Feed",421,-72,453.5,26.565)
    m = city.model("ReserveDispatch")
    _plate(m,"DISPATCH","ink",(0,0,0),2.417,.376,.206)
    for x in (-.876,.499):
        m.block("face_steel",(x,.133,.043),(.112,.294,.137))
    p.fit("Dispatch",-170,-600,399,reach=95)
    m = city.model("ReserveBaffles")
    for j in range(4):
        m.block("face_zinc",(0,.137*j,0),(1.439,.139,.041),rot=(20,0,0))
    for s in (-1,1):
        m.block("face_steel",(s*.707,.211,0),(.042,.578,.11))
    for i in range(-5,5):
        p.fit("Baffles",144*i+72,-571,391)


def build(city):
    _lodges(city)
    _workshop(city)
    _nursery(city)
    _archive(city)
    _command(city)
