"""Slip-on streetlight equipment for existing New York street geometry.

NYC Street Design Manual, Octagonal (1st Street, Manhattan):
https://www.nycstreetdesign.info/index.php/lighting/octagonal
The galvanized pole, arm and cobra head are compressed to the existing
streets. The original bulb and amber beacon keep their fault circuits.
"""
from dataclasses import dataclass
from math import atan2, cos, degrees, pi, sin, tau

import lost_city
import ny_access
import ny_plan
import ny_transit


@dataclass
class _Fixture:
    base: tuple
    small: bool
    shaft: tuple = ()
    arm: tuple = ()
    head: tuple = ()
    light: str = ""
    beacon: tuple = ()


class _Survey(ny_access._Surveyor):
    """Read the actual retained poles. _streets runs _furniture on the
    original RNG stream and ny_verges.furnish where a road has been bent.
    Neither the pavement nor the lamps are regenerated into the output.
    """
    def __init__(self):
        super().__init__(None,"NY_Streets")
        self.posts = []
        self.current = None

    def block(self,mat,p,size,*args,**kwargs):
        if mat=="concrete_dark" and size in ((.51,.51,.84),(.42,.42,.71)):
            self.current = _Fixture(p,size[0]==.42)
            self.posts.append(self.current)
        elif self.current:
            if mat=="ink" and size in ((.5,.7,.18),(.52,.6,.18)):
                self.current.head = p
            elif size in ((.45,.66,.09),(.45,.53,.08)):
                self.current.light = mat
            elif size==(.71,.69,.31):
                self.current.beacon = p

    def beam(self,mat,a,b,width,*args,**kwargs):
        if self.current and not self.current.head:
            if mat=="rust" and width in (.16,.15):
                self.current.shaft = a,b
            elif mat=="steel" and width in (.11,.12):
                self.current.arm = a,b


def fixtures():
    survey = _Survey()
    stations = {s.index for s in ny_transit._stops()}
    lost_city._streets(survey,*ny_plan.network(),stations)
    for f in survey.posts:
        if not all((f.arm,f.shaft,f.head)) or f.arm[1][:2]!=f.head[:2]:
            raise ValueError(f"Incomplete streetlight at {f.base}")
        yield f


def _lerp(pair,t):
    return tuple(a+(b-a)*t for a,b in zip(*pair))


def _sleeve(m,stops,metal):
    """Eight-sided rings along a normalized X axis, with a tapered return."""
    verts = [(x,r*cos(pi/8+i*tau/8),r*sin(pi/8+i*tau/8))
             for x,r in stops for i in range(8)]
    faces = [(j+i,j+(i+1)%8,j+8+(i+1)%8,j+i+8)
             for j in range(0,len(verts)-8,8) for i in range(8)]
    faces.extend([tuple(reversed(range(8))),tuple(range(len(verts)-8,len(verts)))])
    m.surface(metal,verts,faces)


def _shell(m,rings,material,cap=True):
    """Form a folded sheet from clipped XY outlines, leaving the lens open."""
    verts = [(x,y,z) for a,b,c,z in rings for x,y in
             ((c-a,-b),(a-c,-b),(a,c-b),(a,b-c),(a-c,b),(c-a,b),(-a,b-c),(-a,c-b))]
    faces = [(i+j,i+(j+1)%8,i+8+(j+1)%8,i+j+8)
             for i in range(0,len(verts)-8,8) for j in range(8)]
    if cap:
        faces.append(tuple(range(len(verts)-8,len(verts))))
    m.surface(material,verts,faces)


def _pole_parts(city):
    for worn in (False,True):
        m = city.model("LampSpliced" if worn else "LampGalvanized")
        _sleeve(m,[(-.5,.154),(-.458,.154),(-.437,.141),(.5,.124)],
                "rust" if worn else "face_zinc")
        for x in (-.442,-.324,.323,.46):
            m.tube("face_steel",(x-.004,0,0),(x+.004,0,0),.157)
        if worn:
            for x in (-.12,.018):
                m.tube("face_steel",(x,0,0),(x+.023,0,0),.148)
            m.block("face_steel",(-.036,0,.139),(.235,.081,.031))
        else:
            m.tube("face_steel",(-.5,.128,0),(.449,.128,0),.019)
        m.tube("dark",(.488,0,0),(.511,0,0),.149)
        m.tube("face_zinc",(.511,0,0),(.518,0,0),.11)

    m = city.model("LampMastArm")
    _sleeve(m,[(-.5,.112),(-.391,.112),(-.367,.103),(.5,.095)],"face_zinc")
    for x in (-.431,-.381,.209):
        m.tube("dark",(x-.01,0,0),(x+.01,0,0),.115)
    m.block("face_steel",(-.411,0,-.107),(.133,.135,.059))
    for sign in (-1,1):
        m.tube("face_steel",(-.41,sign*.087,0),(-.41,sign*.134,0),.034,6)

    m = city.model("LampStay")
    m.tube("face_steel",(-.5,0,0),(.5,0,0),.036)
    for x in (-.381,.428):
        m.tube("rust",(x-.03,0,0),(x+.03,0,0),.054)

    m = city.model("LampWire")
    m.tube("rubber",(-.5,0,0),(.5,0,0),.016,6)

    m = city.model("LampFoot")
    # Salvaged transformer cover seated on top of the existing plinth.
    _shell(m,[(.244,.244,.049,-.045),(.244,.244,.049,.038),
              (.216,.216,.064,.074),(.156,.156,.064,.15)],"face_steel")
    for x in (-.165,.165):
        for y in (-.165,.165):
            m.tube("dark",(x,y,.067),(x,y,.095),.031,6)
            m.tube("face_zinc",(x,y,.091),(x,y,.113),.017,6)
    m.block("dark",(0,-.257,-.323),(.339,.022,.455),bevel=.009)
    m.block("face_steel",(0,-.272,-.323),(.309,.021,.42),bevel=.008)
    for i in range(4):
        m.block("dark",(0,-.286,-.476+i*.039),(.238,.017,.015),(-14,0,0))
    m.block("ink",(0,-.285,-.193),(.201,.013,.085))
    m.sign("paper","NYC",(0,-.297,-.194),.047)
    for x in (-.122,.122):
        m.tube("face_zinc",(x,-.281,-.142),(x,-.302,-.142),.014,6)
        m.block("face_steel",(x,.237,-.394),(.031,.055,.624))


def _lanterns(city):
    # Both d.block lamp housings were placed axis-aligned, even on bends.
    # Fit the housing to those axes and align only the arm with the street.
    for worn in (False,True):
        m = city.model("LampCobraStripped" if worn else "LampCobra")
        finish = "rust" if worn else "face_zinc"
        _shell(m,[(.298,.387,.074,-.097),(.318,.422,.114,-.056),
                  (.306,.405,.087,.076),(.284,.395,.101,.109),
                  (.226,.349,.107,.163),(.145,.213,.072,.19)],finish)
        _shell(m,[(.267,.387,.093,-.144),(.302,.404,.096,-.129),
                  (.315,.414,.081,-.078),(.305,.403,.08,-.06)],"face_steel",False)
        # Splayed reflector and a clamp at each end. Keep the 45 x 66 cm
        # working face clear on all four edges.
        for s in (-1,1):
            m.block("dark",(0,s*.405,-.068),(.156,.067,.108),bevel=.017)
            m.block("face_zinc",(0,s*.434,-.056),(.096,.033,.039))
            m.block("dark",(s*.282,0,-.075),(.056,.584,.057))
        if worn:
            # Dead fixtures keep a ballast, a broken end seal and the dark
            # metal socket. No added glass, light, or glowing fault colour.
            m.block("dark",(0,0,-.107),(.493,.668,.041))
            for y in (-.216,.186):
                m.tube("face_steel",(0,y,-.122),(0,y,-.174),.09,10)
                m.tube("rubber",(0,y,-.169),(0,y,-.18),.062)
            m.beam("rust",(-.228,-.287,-.143),(-.119,.18,-.236),.031)
            m.tube("rubber",(.18,-.272,-.122),(.208,.051,-.339),.012,6)
            m.tube("rubber",(.208,.051,-.339),(.163,.146,-.294),.012,6)
        else:
            m.tube("dark",(0,.169,.178),(0,.169,.22),.084)
            m.tube("face_zinc",(0,.169,.215),(0,.169,.257),.069)
            for i in range(-2,3):
                m.block("face_steel",(.054*i,-.109,.196),(.019,.193,.027))

    # Curved shoulder and removable wire guard over the burner. The signal
    # box remains on its own vertical axis, independent of the leaning pole.
    m = city.model("LampBeacon")
    _shell(m,[(.282,.284,.039,-1.224),(.364,.367,.044,-1.155),
              (.364,.367,.052,-1.081),(.337,.34,.029,-1.049)],"face_steel",False)
    m.block("dark",(0,0,-1.193),(.557,.557,.066),bevel=.014)
    _shell(m,[(.343,.346,.047,-.252),(.414,.404,.064,-.218),
              (.409,.398,.061,-.164)],"face_zinc",False)
    _shell(m,[(.451,.444,.071,.158),(.451,.444,.071,.211),
              (.368,.369,.056,.265),(.361,.363,.053,.386),
              (.312,.311,.067,.452),(.218,.22,.071,.469)],"face_steel")
    _shell(m,[(.457,.45,.073,.153),(.457,.45,.073,.18)],"face_zinc",False)
    for s in (-1,1):
        for x in (-.337,.337):
            m.block("face_steel",(x,s*.337,-.47),(.077,.075,1.471))
            m.tube("face_zinc",(x,s*.337,.236),(x,s*.337,.266),.035,6)
        m.block("dark",(0,s*.336,-.643),(.611,.064,.809))
        m.block("face_steel",(0,s*.368,-.654),(.517,.032,.756))
        m.block("ink",(0,s*.388,-.819),(.426,.018,.277))
        for i in range(4):
            m.block("face_zinc",(0,s*.402,-.912+i*.059),(.408,.041,.028),(s*24,0,0))
        m.block("old_paint",(0,s*.391,-.442),(.351,.025,.181))
        m.sign("ink","NYC",(0,s*.411,-.444),.102,"front" if s<0 else "back")
        m.block("rust",(s*.324,0,-.643),(.057,.581,.827))
        m.block("face_steel",(s*.36,0,-.641),(.032,.468,.689))
        for z in (-.91,-.65,-.39):
            for v in (-.176,.176):
                m.tube("dark",(s*.369,v,z),(s*.4,v,z),.022,6)
        # Slender transverse cage bars over the exposed amber band. The old
        # fluorescent material is visible between the bars from every side.
        for v in (-.212,0,.212):
            m.block("dark",(v,s*.372,.002),(.029,.029,.375))
            m.block("dark",(s*.38,v,.002),(.029,.029,.375))
        m.block("face_steel",(0,s*.374,-.101),(.716,.025,.029))
        m.block("face_steel",(s*.387,0,-.101),(.025,.716,.029))
    m.tube("rubber",(.386,-.134,-.851),(.451,-.136,-.933),.02)
    m.tube("rubber",(.451,-.136,-.933),(.416,-.15,-1.242),.02)
    m.tube("rubber",(.416,-.15,-1.242),(.19,-.15,-1.374),.02)
    m.tube("rubber",(.19,-.15,-1.374),(.185,-.152,-1.205),.02)


def build(city):
    _pole_parts(city)
    _lanterns(city)
    for f in fixtures():
        x,y,_ = f.base
        a,b = f.arm
        # The square original pedestal and the protective cover stay in
        # register even on streets with a continuously changing heading.
        face = 90*round((degrees(atan2(b[1]-a[1],b[0]-a[0]))+90)/90)
        size = .42/.51 if f.small else 1
        city.place("LampFoot",(x,y,.685 if f.small else .8),face,size,reach=42)
        wear = (round(x*137)+round(y*29))%11
        patched = wear<3 or (not f.light and wear<6)
        pole = "LampSpliced" if patched else "LampGalvanized"
        city.aligned(pole,*f.shaft,reach=95)
        city.aligned("LampMastArm",a,b,reach=95)
        city.place("LampCobra" if f.light else "LampCobraStripped",
                   f.head,scale=(1,.882 if f.small else 1,1),reach=95)
        if f.beacon:
            city.place("LampBeacon",f.beacon,reach=87)
        if wear not in (0,7):
            city.aligned("LampStay",_lerp(f.shaft,.851),_lerp(f.arm,.621),reach=65)
        if patched or wear==9:
            # One end is still clipped to the column. At a ripped-off head
            # the severed lead hangs free rather than meeting the lens.
            run = _lerp(f.shaft,.919),_lerp(f.arm,.747)
            start = run[0]
            fallen = wear==1 and not f.light
            for n in range(1,5):
                t = n/4
                u,v,z = _lerp(run,t)
                target = (u,v,z-(1.34*t if fallen else .37*4*t*(1-t)))
                city.aligned("LampWire",start,target,reach=48)
                start = target
