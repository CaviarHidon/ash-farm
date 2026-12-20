"""Fittings for occupied street walls, alley elevations and surviving roofs.

The survey replays ny_blocks without making any meshes. All measurements,
including the corners of light wells and the positions of existing machinery,
are in the unturned building frame. Only the final placements follow the yaw.
"""
from dataclasses import dataclass, field
from math import cos, radians, sin, tau
from random import Random

import lost_city
import ny_access
import ny_architecture
import ny_frontage
import ny_plan


def _valve(m,x,y,z,r):
    # Bronze spindle and four spokes behind the cast rim.
    m.tube("brass",(x,y+.13,z),(x,y-.018,z),.022,8)
    ring=[(x+r*cos(i*tau/10),y,z+r*sin(i*tau/10)) for i in range(10)]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        m.beam("oxblood",a,b,.021)
    for a in ring[::2]:
        m.beam("oxblood",(x,y,z),a,.013)


def _street(city):
    # A double inlet on the solid end pier, with chained caps and local
    # shut-off. Keep the projecting assembly below the shop's spall scar.
    m=city.model("HouseSiamese")
    m.block("dark",(0,-.03,0),(.61,.08,.29),bevel=.025)
    m.tube("oxblood",(-.227,-.126,0),(.227,-.126,0),.086,10)
    for s in (-1,1):
        x=s*.17
        m.tube("oxblood",(x,-.064,0),(x,-.26,0),.085,12)
        m.tube("brass",(x,-.227,0),(x,-.274,0),.096,12)
        m.tube("rust",(x,-.274,0),(x,-.297,0),.068)
        m.block("brass",(x,-.307,0),(.054,.036,.054))
        for i in range(5):
            def link(t):
                return x+s*.07,-.274+.169*t,-.015-.182*sin(t*tau/2)
            m.beam("dark",link(i/5),link((i+1)/5),.014)
    _valve(m,0,-.217,.158,.077)
    m.tube("oxblood",(0,-.115,0),(0,-.115,.17),.04)
    m.block("oxblood",(0,-.047,.326),(.44,.084,.126))
    m.sign("enamel","F D",(0,-.093,.326),.088)

    # Round mechanical utility registers retain individual pipe unions
    # and handwritten tick marks on the enamel face.
    for gas in (True,False):
        m=city.model("HouseGasMeter" if gas else "HousePowerMeter")
        shell="face_steel" if gas else "painted"
        m.block(shell,(0,-.112,1.21),(.49,.226,.48),bevel=.034)
        m.block("dark",(0,-.235,1.25),(.405,.034,.294))
        m.tube("face_zinc",(0,-.24,1.25),(0,-.31,1.25),.137,14)
        m.tube("enamel",(0,-.302,1.25),(0,-.318,1.25),.112,14)
        for i in range(-3,4):
            a=i*.65
            def mark(t):
                return t*sin(a),-.321,1.25+t*cos(a)
            m.beam("dark",mark(.072),mark(.096),.01)
        m.beam("oxblood",mark(0),(-.056,-.323,1.299),.015)
        for s in (-1,1):
            x=.158*s
            m.tube("face_steel",(x,-.112,.045),(x,-.112,1.03),.043 if gas else .031)
            for z in (.16,.72,.91):
                m.tube("rust",(x,-.112,z),(x,-.112,z+.055),.057,6)
            m.block("face_zinc",(x,-.063,.18),(.093,.157,.047))
        if gas:
            _valve(m,-.158,-.225,.576,.104)
            m.block("old_paint",(0,-.237,1.029),(.238,.036,.06))
        else:
            m.block("dark",(0,-.09,1.681),(.229,.191,.273))
            for x in (-.067,.067):
                m.tube("rubber",(x,-.085,1.37),(x,-.085,1.61),.027)
                m.tube("face_steel",(x,-.085,1.80),(x,-.085,2.565),.032)
                m.beam("face_steel",(x,-.085,2.55),(x,.014,2.643),.068)
            for i in range(3):
                m.block("face_zinc",(0,-.194,1.612+.061*i),(.154,.02,.024))

    # Curved canopy brackets below the old fabric. The outer ends rise
    # to the sloping canvas while the central entrance stays entirely free.
    for timber in (True,False):
        m=city.model("HouseTimberKnee" if timber else "HouseScrollIron")
        metal="face_wood" if timber else "face_steel"
        m.block(metal,(0,-.053,-.106),(.116,.152,.651))
        m.beam(metal,(0,-.026,.117),(0,-1.047,.131),.091,.076)
        m.beam(metal,(0,-1.013,.13),(0,-1.013,.212),.08)
        m.beam(metal,(0,-1.027,.208),(0,-.021,.477),.069)
        m.beam(metal,(0,-.051,.14),(0,-.051,.466),.084)
        if timber:
            m.beam(metal,(0,-.087,-.37),(0,-.816,.11),.106)
            m.block("rust",(0,-.119,-.29),(.13,.114,.128))
        else:
            points=[(0,-.085-.89*(1-cos(i*tau/32)),-.39+.498*sin(i*tau/32))
                    for i in range(9)]
            for a,b in zip(points,points[1:]):
                m.beam("rust",a,b,.047)
            ring=[(0,-.27+.128*cos(i*tau/14),-.046+.128*sin(i*tau/14)) for i in range(14)]
            for a,b in zip(ring,ring[1:]+ring[:1]):
                m.beam(metal,a,b,.028)
        for z in (-.332,.104):
            m.tube("brass",(-.077,-.088,z),(.077,-.088,z),.028,6)


def _drainage(city):
    # Local +Y is always the building side. The rolled edge stands proud
    # of the eave and the return lip tucks under the existing roof sheet.
    m=city.model("HouseGutter")
    for y,z,w,h in ((0,-.143,.194,.028),(-.088,-.066,.027,.158),
                    (.092,-.052,.024,.18),(-.092,.007,.041,.043)):
        m.block("face_zinc" if z>-.14 else "face_steel",(0,y,z),(1,w,h))
    m.block("dark",(0,0,-.123),(1,.158,.016))

    for aged in (True,False):
        mat="rust" if aged else "face_zinc"
        m=city.model("HouseLeaderIron" if aged else "HouseLeaderZinc")
        m.tube(mat,(0,-.141,0),(0,-.141,1),.072,10)
        for z in (.039,.504,.955):
            m.tube("face_steel",(0,-.141,z),(0,-.141,z+.008),.086,10)
            m.block("face_steel",(0,-.054,z+.004),(.19,.15,.006))
            for s in (-1,1):
                m.block("dark",(s*.104,-.061,z+.004),(.055,.131,.009))

    m=city.model("HouseLeaderHead")
    m.block("face_steel",(0,-.159,-.209),(.246,.343,.162))
    m.block("face_zinc",(0,-.169,-.154),(.283,.373,.052))
    m.beam("face_steel",(0,-.141,-.548),(0,-.141,-.402),.149)
    m.beam("face_steel",(0,-.14,-.437),(0,-.207,-.282),.148)
    m.block("face_zinc",(0,-.146,-.501),(.178,.181,.061))
    m=city.model("HouseLeaderShoe")
    m.tube("face_steel",(0,-.141,.206),(0,-.141,.404),.079,10)
    m.tube("face_steel",(0,-.139,.24),(0,-.304,.128),.078,10)
    m.tube("rust",(0,-.282,.142),(0,-.329,.11),.087,10)
    m.tube("dark",(0,-.32,.116),(0,-.334,.107),.066,10)


def _escape(city):
    # Open bar-grating, not a second balcony slab. Platform floor lies
    # in the solid apron between window courses. The braces are above
    # the ground-floor transom and the lowest ladder remains retracted.
    m=city.model("HouseLanding")
    for y in (-.1,-1.06):
        m.block("rust",(0,y,0),(4.04,.096,.136))
    for i in range(18):
        m.block("face_steel",((i-8.5)*.23,-.56,.032),(.128,1.075,.061))
    for s in (-1,1):
        x=s*1.977
        m.block("face_steel",(x,-.544,0),(.088,1.125,.146))
        # The back panes stand 147 mm proud of the masonry. Return the
        # rail to the grating, clear of the glass, instead of into the wall.
        m.block("face_steel",(x,-.665,1.012),(.06,.880,.064))
        for i in range(6):
            m.block("rust",(x,-.254-i*.16,.498),(.043,.042,1.033))
        m.beam("rust",(x,.021,-.811),(x,-1.033,-.047),.083)
        m.block("face_steel",(x,-.047,-.361),(.186,.159,1.112))
        for z in (-.84,-.13):
            m.tube("zinc",(x,-.086,z),(x,-.148,z),.037,6)
    for i in range(-10,11):
        if i not in (-7,4):
            x=.189*i
            m.beam("rust",(x,-1.064,.032),(x+(.103 if i==3 else 0),-1.064,1.012),.034)
    for z in (.302,1.012):
        m.block("face_steel",(0,-1.062,z),(4.049,.062,.062))
    for side in (-1,1):
        m=city.model("HouseFlightEast" if side>0 else "HouseFlightWest")
        def p(t,y,dz):
            return side*2.62*(t-.5),y,t*3.1+dz
        for y in (-.237,-.907):
            m.beam("rust",p(0,y,0),p(1,y,0),.085,.114)
        m.beam("face_steel",p(0,-.9,.928),p(1,-.9,.928),.049)
        for i in range(1,14):
            t=i/14
            m.block("face_steel",p(t,-.569,.052),(.214,.723,.047))
            if i%2:
                m.beam("rust",p(t,-.894,0),p(t,-.894,.928),.038)
    m=city.model("HouseRetracted")
    for x in (-.3,.3):
        m.block("rust",(x,-.138,-.135),(.068,.091,1.92))
        for z in (.027,.302):
            m.block("face_steel",(x,-.063,z),(.088,.188,.091))
        m.tube("face_zinc",(x,-.096,.641),(x,-.213,.641),.078)
    for j in range(7):
        m.block("face_steel",(0,-.135,.75-j*.29),(.606,.061,.05))


def _door(m,y=0):
    m.block("dark",(0,y-.035,1.117),(1.257,.112,2.258))
    m.block("oxblood",(0,y-.091,1.081),(1.086,.046,2.13))
    for x in (-.586,.586):
        m.block("face_zinc",(x,y-.124,1.104),(.063,.101,2.203))
    m.block("face_steel",(0,y-.176,2.254),(1.486,.402,.086))
    for z in (.21,.28,.35,.42):
        m.block("dark",(0,y-.132,z),(.742,.054,.033))
    m.block("face_steel",(-.412,y-.14,1.04),(.169,.078,.348))
    m.block("brass",(-.323,y-.198,1.057),(.226,.088,.044))
    for z in (.222,1.048,1.935):
        m.block("rust",(.556,y-.186,z),(.047,.069,.168))
    m.block("enamel",(0,y-.13,1.686),(.558,.053,.27))
    m.sign("dark","ROOF",(0,y-.161,1.686),.141)
    m.block("face_concrete",(0,y-.293,.048),(1.529,.631,.106))


def _rooftops(city):
    # Outfit the lift housing already present in many skyline meshes.
    _door(city.model("HouseRoofDoor"))
    m=city.model("HouseParapetFold")
    m.block("face_zinc",(0,-.058,-.03),(1,.244,.116))
    m.block("rust",(0,-.072,-.109),(1,.121,.077))
    for x in (-.32,0,.32):
        m.block("face_steel",(x,-.062,-.042),(.01,.271,.154))

    m=city.model("HouseFanApron")
    m.block("face_steel",(0,-.047,.682),(1,.126,1.309))
    for x in (-.342,0,.342):
        m.block("dark",(x,-.111,.678),(.272,.039,.904))
        for j in range(7):
            m.block("face_zinc",(x,-.145,.311+j*.12),(.263,.072,.032),rot=(-21,0,0))
    for z in (.11,1.258):
        m.block("rust",(0,-.117,z),(1,.069,.063))
    m=city.model("HouseRoofIsolator")
    m.block("face_steel",(0,-.124,1.504),(.47,.27,.63))
    m.block("old_paint",(0,-.268,1.622),(.36,.041,.223))
    m.block("dark",(0,-.298,1.619),(.051,.041,.166),rot=(0,33,0))
    for s in (-1,1):
        m.tube("rust",(s*.116,-.122,.062),(s*.116,-.122,1.246),.04)
        for z in (.24,1.017):
            m.block("face_zinc",(s*.116,-.088,z),(.126,.18,.054))
    m.tube("rubber",(0,-.124,1.815),(0,-.124,2.504),.042)
    m.tube("rubber",(0,-.124,2.49),(0,.026,2.568),.042)
    m=city.model("HouseRoofLadder")
    for x in (-.334,.334):
        m.block("rust",(x,-.245,1.825),(.061,.087,3.661))
        for z in (.495,1.659,2.794):
            m.block("face_steel",(x,-.108,z),(.094,.307,.091))
            m.block("dark",(x,-.026,z),(.193,.07,.184))
        m.beam("rust",(x,-.245,3.627),(x,.077,3.961),.066)
        m.beam("rust",(x,.071,3.944),(x,.41,3.944),.066)
        m.beam("rust",(x,.405,3.95),(x,.405,2.984),.066)
    for j in range(11):
        m.block("face_zinc",(0,-.241,.296+j*.298),(.661,.041,.053))
    m=city.model("HouseIntake")
    m.block("dark",(0,-.024,0),(1.452,.073,.823))
    for j in range(7):
        m.block("face_zinc",(0,-.095,(j-3)*.109),(1.419,.143,.035),rot=(-21,0,0))
    for s in (-1,1):
        m.block("rust",(s*.744,-.074,0),(.077,.188,.887))
        m.block("face_steel",(0,-.089,s*.437),(1.554,.21,.052))

    for masonry in (True,False):
        m=city.model("HouseBrickStairs" if masonry else "HouseTinStairs")
        wall="face_ashlar" if masonry else "face_steel"
        m.block(wall,(0,0,1.341),(2.57,3.31,2.69))
        m.block("face_concrete",(0,0,.113),(2.689,3.421,.24))
        m.block("face_zinc",(0,0,2.701),(2.87,3.579,.142))
        m.block("dark",(0,0,2.78),(2.716,3.416,.069))
        _door(m,-1.655)
        for s in (-1,1):
            if masonry:
                for z in (.257,2.377,2.557):
                    m.block("rust",(s*1.296,0,z),(.066,3.341,.116))
                for j in range(7):
                    m.block("face_concrete",(s*1.195,-1.617,.42+j*.33),(.263,.152,.184))
            else:
                for j in range(9):
                    m.block("rust" if j in (1,5) else wall,
                            (s*1.301,(j-4)*.355,1.4),(.092,.066,2.454))
            m.block("dark",(s*1.309,.621,1.728),(.119,1.247,.833))
            for j in range(6):
                m.block("face_zinc",(s*1.397,.621,1.432+j*.116),(.128,1.206,.042))
        m.tube("rust",(.8,1.078,2.8),(.8,1.078,3.472),.109)
        m.tube("face_zinc",(.8,1.078,3.451),(.8,1.078,3.513),.223)

    # Old boiler flues, with corbelled courses and paired open clay pots.
    m=city.model("HouseClayFlue")
    m.block("face_ashlar",(0,0,.925),(.914,.657,1.865))
    for j in range(1,14):
        m.block("shale",(0,0,j*.134),(.936,.669,.015))
        for s in (-1,1):
            for x in (-.31,.076):
                m.block("shale",(x+(j%2)*.166,s*.328,j*.134-.067),(.015,.008,.123))
    m.block("face_steel",(0,0,.122),(1.067,.841,.248))
    for j in range(3):
        m.block("rust",(0,0,1.677+j*.094),(.96+j*.078,.721+j*.069,.104))
    m.block("face_concrete",(0,0,1.973),(1.182,.937,.123))
    for x in (-.244,.244):
        z=2.435+x*.238
        m.tube("rust",(x,0,2.0),(x,0,z),.177,10)
        m.tube("face_ashlar",(x,0,z-.065),(x,0,z+.016),.201,10)
        m.tube("fissure",(x,0,z+.014),(x,0,z+.023),.138,10)

    m=city.model("HouseAerial")
    m.block("face_concrete",(0,0,.104),(.423,.423,.226))
    m.tube("rust",(0,0,.127),(0,0,3.308),.049)
    m.beam("face_zinc",(-1.184,0,3.243),(1.241,0,3.219),.052)
    for j in range(7):
        x=-1.1+j*.355
        w=.734-j*.069
        m.beam("face_zinc",(x,-w,3.243),(x,w,3.243),.038)
    for a in (0,tau/3,2*tau/3):
        x,y=1.1*cos(a),1.1*sin(a)
        m.block("face_steel",(x,y,.056),(.172,.172,.124))
        m.beam("dark",(x,y,.107),(0,0,2.245),.019)


def _cooling(city):
    # Open crown, swept blades and wire guard on the condenser.
    def fan(m,x,z):
        m.tube("face_zinc",(x,0,z-.029),(x,0,z+.077),.544,16)
        m.tube("dark",(x,0,z+.061),(x,0,z+.082),.495,16)
        for i in range(6):
            a=i*tau/6
            pts=[(x+r*cos(a+b),r*sin(a+b),z+t) for r,b,t in
                 ((.076,0,.103),(.464,.138,.102),(.404,.842,.136),(.095,.738,.11))]
            m.surface("face_steel",pts,[(0,1,2,3),(3,2,1,0)])
        m.tube("rust",(x,0,z+.08),(x,0,z+.148),.122,10)
        for j in range(-3,4):
            u=j*.135
            v=(.521**2-u*u)**.5
            m.beam("face_zinc",(x+u,-v,z+.163),(x+u,v,z+.163),.024)
        for y in (-.189,.189):
            m.beam("face_zinc",(x-.493,y,z+.161),(x+.493,y,z+.161),.027)
        for s in (-1,1):
            m.block("face_zinc",(x+s*.483,0,z+.11),(.061,.465,.106))
    fan(city.model("HouseFanTop"),0,0)
    m=city.model("HouseCoolingBank")
    for y in (-.541,.541):
        m.block("face_steel",(0,y,.136),(2.984,.181,.286))
    m.block("face_zinc",(0,0,.876),(2.813,1.426,1.234))
    m.block("face_steel",(0,0,1.486),(2.891,1.488,.078))
    for s in (-1,1):
        fan(m,s*.687,1.525)
        m.block("dark",(s*1.415,0,.879),(.061,1.206,.91))
        for k in range(-4,5):
            m.block("face_steel",(s*1.46,k*.129,.873),(.046,.048,.881))
        m.block("dark",(0,s*.733,.886),(2.477,.069,.879))
        for k in range(7):
            m.block("face_steel",(0,s*.797,.51+k*.123),(2.46,.141,.048),rot=(-23*s,0,0))
        m.block("face_zinc",(-.212,s*.815,.837),(.286,.14,1.082))
        m.block("old_paint",(-.221,s*.897,.984),(.228,.03,.119))
    for x in (-.67,-.41):
        m.beam("rust",(x,-.399,.332),(x,-.399,.142),.124)
        m.beam("rust",(x,-.414,.172),(x,-1.174,.172),.124)
        m.beam("rust",(x,-1.146,.184),(x,-1.146,-.022),.124)

    m=city.model("HouseCowl")
    m.block("face_steel",(0,0,.122),(1.041,1.041,.261))
    m.tube("dark",(0,0,.24),(0,0,.719),.372,12)
    for j in range(3):
        m.tube("face_zinc",(0,0,.342+.11*j),(0,0,.375+.11*j),.407,12)
    ring=[(r*cos(i*tau/12),r*sin(i*tau/12),z) for z,r in
          ((.637,.613),(.75,.612),(.928,.443),(1.003,.191)) for i in range(12)]
    faces=[(j,k,k+12,j+12) for j in range(36) for k in (j-11 if j%12==11 else j+1,)]
    m.surface("face_zinc",ring,faces+[tuple(range(36,48)),tuple(reversed(range(12)))])


@dataclass
class _Building:
    lot: tuple
    area: str
    kind: str
    shop: int
    x: float
    y: float
    w: float
    h: float
    podium: float
    blown: int
    yaw: float
    caps: list=field(default_factory=list)
    solids: list=field(default_factory=list)
    overhang: float=0
    gutter: float=0
    damaged: bool=False
    obstructed: bool=False

    def at(self,x,y,z):
        c,s=cos(radians(self.yaw)),sin(radians(self.yaw))
        u,v=x-self.x,y-self.y
        return self.x+c*u-s*v,self.y+s*u+c*v,z


class _Survey(ny_access._Surveyor):
    """Read the constructed slabs, not guessed heights based on floor count."""
    current=None
    rear=False

    def orient(self,x,y,yaw):
        self.current=None  # a demolished unit will never call shopfront
        super().orient(x,y,yaw)

    def shopfront(self,kind,style,x,y,w,h,z,blown,old_sign,wall):
        self.current=_Building(self.lot,self.group[3:],kind,style,x,y,w,h,z,blown,self.yaw)
        self.s.append(self.current)

    def office(self,area,x,y,w,h,base,u,v,a,b,z,floors,collapse):
        self.current.damaged=collapse

    def rooftop_tank(self,x,y,z):
        # Includes the ladder, diagonal supports and conical roof.
        self.current.solids.append(("tank",x,y,z,4.23,4.23,6.25))

    def _detail(self,*args):
        return self

    def masonry(self,a,b,base,roof,wall,pitch,side,residential):
        # Measure rear balconies and projecting air conditioners from the
        # same detail pass. That pass has its own separate wear RNG.
        if self.current and self.current.kind=="row" and side==2 and base==3.6:
            self.rear=True
            ny_architecture.Survey.masonry(self,a,b,base,roof,wall,pitch,side,residential)
            self.rear=False

    def surface(self,mat,verts,faces):
        u=self.current
        if not u:
            return
        if self.rear:
            if max(y for x,y,z in verts)>u.y+u.h/2+.54:
                xs=[x-u.x for x,y,z in verts]
                if max(xs)>-2.32 and min(xs)<2.32:
                    u.obstructed=True
            return
        # _storeys closes each stepped roof with a 22 cm polygonal cap.
        n=len(verts)//2
        if n>=4 and len(verts)==2*n and len(faces)==n+2:
            top=verts[n][2]
            if top>u.podium and all(abs(z-top)<1e-6 for x,y,z in verts[n:]) and all(
                    abs(top-z-.22)<1e-6 for x,y,z in verts[:n]):
                u.caps.append((top,[(x,y) for x,y,z in verts[n:]]))

    def block(self,mat,p,size,rot=(0,0,0),**kwargs):
        u=self.current
        if not u or self.rear or p[2]<u.podium:
            return
        x,y,z=p
        w,h,d=size
        bottom=z-d/2
        if mat=="steel" and d==.22 and w>u.w and h>u.h:
            u.overhang=(w-u.w)/2
            u.gutter=h
        if (mat=="basalt" and bottom>u.podium) or (mat=="floor" and rot==(0,-5,0)):
            u.damaged=True
        if (u.kind=="tower" and d==.56) or (mat=="concrete_dark" and d==.18 and w>3 and h>3):
            u.caps.append((z+d/2,[(x+s*w/2,y+t*h/2) for s,t in
                                    ((-1,-1),(1,-1),(1,1),(-1,1))]))
        if bottom>u.podium:
            u.solids.append((mat,x,y,bottom,w,h,d))


def _survey():
    cells,parcels=ny_plan.lots()
    lots={p:v for p,v in parcels.items() if v[2] in ("block","tenement")}
    result=[]
    lost_city.buildings(result,cells,lots,_Survey)
    return result


def _street_wall(city,u,r):
    x,y,a,b=u.x,u.y,u.w/2,u.h/2
    front=y-b
    def put(name,dx,dy,z,angle=0,scale=(1,1,1),reach=52):
        city.place(name,u.at(x+dx,front+dy,z),u.yaw+angle,scale,reach)

    if u.kind=="house" or r.random()<.65:
        knee="HouseTimberKnee" if u.kind=="house" else "HouseScrollIron"
        for s in (-1,1):
            put(knee,s*1.43,-.159,2.723)
    # The opposite pier already carries an emergency disconnect. Avoid
    # covering its notices, or the chipped edge of the missing lower lite.
    if u.kind!="house" and a>=4.14 and (u.kind in ("tower","tenement") or r.random()<.53):
        put("HouseSiamese",u.blown*(a-.877),0,.701)
    # The historic rows share 33 cm party-wall gaps. Keep all fittings
    # out of them, including pipes that would otherwise meet another wall.
    if u.kind=="tenement":
        return
    s=r.choice((-1,1))
    gas=u.shop in (0,4) or (u.kind=="house" and r.random()<.63)
    put("HouseGasMeter" if gas else "HousePowerMeter",s*a,1.374,0,90*s)

    # Downpipes follow the side wall's blank corner strip, before the first
    # upper window at 6.5% of the run. Use the surveyed overhang on gables.
    lip=u.overhang or (.34 if u.kind=="tower" else .205)
    eave=u.podium+(.325 if u.kind=="tower" else .27)
    yoff=.035*u.h
    for t in (-1,1):
        if u.overhang:
            put("HouseGutter",t*(a+lip+.068),b,eave+.029,90*t,(u.gutter,1,1),85)
        elif s!=t and r.random()<.54:
            continue
        aged=r.random()<(.77 if u.area in ("Harlem","Brooklyn") else .37)
        put("HouseLeaderIron" if aged else "HouseLeaderZinc",t*a,yoff,.38,
            90*t,(1,1,eave-.89),78)
        put("HouseLeaderHead",t*a,yoff,eave,90*t,(1,(lip+.055)/.30,1),78)
        put("HouseLeaderShoe",t*a,yoff,0,90*t)

    n=round((u.podium-3.6)/3.1)
    chance={"Bronx":.86,"Harlem":.95,"Brooklyn":.59,"Queens":.18}
    if (u.kind!="row" or n<2 or u.w<12 or u.obstructed or
            r.random()>=chance[u.area]):
        return
    # Test the outer edge of the folded ladder against the true street and
    # station-ramp reservations. The bottom rung clears the rear transom.
    for sign in (-1,1):
        i,j,_=u.at(x+sign*2.15,y+b+1.34,0)
        if any(nx*i+ny*j<k+.08 for nx,ny,k in ny_frontage.limits(u.lot)):
            return
    for i in range(n):
        z=3.844+i*3.1
        put("HouseLanding",0,u.h,z,180,reach=98)
        if i+1<n:
            put("HouseFlightEast" if i%2 else "HouseFlightWest",0,u.h,z,180,reach=98)
    put("HouseRetracted",-1.25,u.h+1.064,3.844,180,reach=98)


def _fits(plan,x,y,w,h):
    """Check an axis-aligned footprint against a possibly concave slab."""
    def inside(i,j):
        return sum((a[1]>j)!=(b[1]>j) and i<a[0]+(b[0]-a[0])*(j-a[1])/(b[1]-a[1])
                   for a,b in zip(plan,plan[1:]+plan[:1]))%2
    return (not any(abs(i-x)<=w and abs(j-y)<=h for i,j in plan)
            and all(inside(x+s*w,y+t*h) for s in (-1,1) for t in (-1,1)))


def _roof(city,u,r):
    if u.damaged or u.overhang or not u.caps:
        return
    z,plan=max(u.caps,key=lambda pair:pair[0])
    busy=[]
    def put(name,x,y,t=z,turn=0,reach=132,span=1):
        city.place(name,u.at(x,y,t),u.yaw+turn,(span,1,1),reach)
    stairs=False
    for mat,x,y,bottom,w,h,height in u.solids:
        if bottom+height<=z+.06:
            continue
        busy.append((x,y,w/2,h/2))
        # Identify the existing 3 m headhouse, rather than building over it.
        if mat=="concrete_dark" and height==3 and abs(bottom-z)<.01:
            stairs=True
            put("HouseRoofDoor",x,y-h/2)
            busy.append((x,y-h/2,.9,.8))
            if w>=3:
                put("HouseRoofIsolator",x+w*.341,y-h/2)
            for s in (-1,1):
                put("HouseParapetFold",x,y+s*h/2,z+3,90+90*s,span=w+.216)
                put("HouseParapetFold",x+s*w/2,y,z+3,90*s,span=h+.127)
            if h>2.25:
                put("HouseRoofLadder",x+w/2,y,z,90)
                busy.append((x+w/2,y,.43,.56))
                put("HouseIntake",x-w/2,y,z+1.68,-90)
        elif mat=="dark" and height==1.4 and min(w,h)>1.14:
            put("HouseFanTop",x,y,z+height)
            for s in (-1,1):
                put("HouseFanApron",x+s*w/2,y,z,90*s,span=h-.064)
            if w>1.62:
                put("HouseIntake",x,y-h/2,z+.705)
        elif mat=="steel" and height==1.12 and w>1.65:
            put("HouseIntake",x,y-h/2,z+.56)

    xs,ys=zip(*plan)
    points=[(min(xs)+a*(max(xs)-min(xs)),min(ys)+b*(max(ys)-min(ys)))
            for a in (.16,.28,.5,.72,.84) for b in (.2,.36,.5,.64,.8)]
    r.shuffle(points)
    def seat(name,w,h):
        # Reserve an extra 33 cm all round for coping, flashing and vibration
        # pads. Door swings, flue pots and guy ropes are part of the footprint.
        for x,y in points:
            if any(abs(i-x)<w+a+.33 and abs(j-y)<h+b+.33 for i,j,a,b in busy):
                continue
            if _fits(plan,x,y,w+.33,h+.33):
                busy.append((x,y,w,h))
                put(name,x,y)
                return True
        return False
    if not stairs and (u.kind=="tower" or r.random()<.69):
        seat("HouseBrickStairs" if u.area in ("Harlem","Brooklyn","Bronx") else
             "HouseTinStairs",1.48,2.39)
    if u.kind=="tower" or u.shop in (0,1,4,9) or r.random()<.27:
        seat("HouseCoolingBank",1.57,1.29)
    if u.area in ("Brooklyn","Harlem","Bronx") or r.random()<.28:
        seat("HouseClayFlue",.616,.508)
    if r.random()<.43:
        seat("HouseAerial",1.31,1.13)
    for i in range(1+int(u.kind=="tower")):
        seat("HouseCowl",.665,.665)


def build(city):
    _street(city)
    _drainage(city)
    _escape(city)
    _rooftops(city)
    _cooling(city)
    for u in _survey():
        r=Random(round(u.x*493+u.y*1247))
        _street_wall(city,u,r)
        _roof(city,u,r)
