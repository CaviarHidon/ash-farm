"""Exterior fittings on the public lots in ny_services.

The lot frame comes from the surviving threshold, including the offset of
the engine bay. Work outward from each masonry face, with local -Y out.
The entrances and the relief stations below the awnings are in marketworks.
"""
from math import cos, sin, tau

import ny_access
import ny_service_detail


_FLOORS = {"hospital":5, "police":4, "school":3, "shelter":2}
_PIERS = (-5, .3, 5.6, 10.9)
_BAYS = tuple((a+b)/2 for a,b in zip(_PIERS,_PIERS[1:]))


class _Wall(ny_service_detail._Set):
    def put(self,key,x,y,z,yaw=0,w=1,h=1,reach=92):
        self.d.place("Public"+key,self.at(x,y,z),yaw,(w*self.s,self.s,h*self.s),reach)


def _hood(m,x,z,width,mat):
    # Folded standing seam, drip nose and two knee brackets. The small
    # upwards pitch keeps the entire assembly above the glazing head.
    m.block(mat,(x,-.389,z+.062),(width,.786,.079),(7,0,0))
    m.block("face_steel",(x,-.771,z-.034),(width,.064,.118))
    for s in (-1,1):
        u=x+s*(width*.5-.252)
        m.block("face_steel",(u,-.31,z-.033),(.075,.63,.079),(7,0,0))
        m.beam("rust",(u,.016,z-.286),(u,-.49,z-.068),.062)


def _grille(m,x,z,w,h,count,mat="face_zinc",y=0):
    m.block("ink",(x,y-.062,z),(w,.154,h))
    for s in (-1,1):
        m.block("face_steel",(x+s*w/2,y-.114,z),(.071,.25,h+.1))
        m.block(mat,(x,y-.126,z+s*h/2),(w+.124,.294,.065))
    for i in range(count):
        m.block(mat,(x,y-.187,z+h*((i+.5)/count-.5)),
                (w-.043,.157,.052),(-27,0,0))
    if w>1.7:
        m.block("face_steel",(x,y-.236,z),(.048,.076,h))


def _bands(city):
    # The upper lights are set back 74 cm. Each apron bridges precisely
    # the 4.59 m between piers, below the original sill at 1.595 m.
    for name,body,trim in (("Ward","ceramic","oxblood"),("Class","face_ashlar","ceramic"),
                           ("Court","concrete_dark","painted"),("Aid","face_concrete","olive")):
        m=city.model("Public"+name)
        for x in (-5.3,0,5.3):
            m.block("face_steel",(x,-.197,-.079),(4.608,.408,.128))
            m.block(trim,(x,-.351,-.051),(4.583,.147,.103))
            m.block("face_concrete",(x,-.121,1.467),(4.62,.309,.163))
            if name=="Class":
                # Grouped brick spandrels relieved by terra-cotta diamonds.
                m.block(body,(x,-.046,.802),(4.437,.121,1.087))
                for s in (-1,1):
                    m.block("rust",(x+s*1.388,-.122,.82),(1.426,.066,.813))
                    m.block(trim,(x+s*2.189,-.105,.785),(.143,.286,1.219))
                m.block("concrete_dark",(x,-.117,.814),(.685,.102,.685),(0,45,0))
                m.block(trim,(x,-.169,.814),(.502,.082,.502),(0,45,0))
                m.block("face_ashlar",(x,-.228,.814),(.29,.095,.29),(0,45,0))
            else:
                n=4 if name=="Ward" else 3
                for i in range(n):
                    u=x+4.464*((i+.5)/n-.5)
                    m.block(body,(u,-.049,.802),(4.464/n-.035,.15,1.09))
                m.block(trim,(x,-.133,1.25),(4.45,.067,.117))
                if name=="Court":
                    for dx in (-1.49,0,1.49):
                        m.block("face_steel",(x+dx,-.147,.758),(.93,.103,.597))
            if name=="Aid":
                _hood(m,x,.144,4.44,"olive")

    m=city.model("PublicPilaster")
    m.block("face_concrete",(0,.062,.5),(.576,.624,1))
    for x in (-.177,.177):
        m.block("ceramic",(x,-.254,.5),(.099,.09,1))
    m=city.model("PublicRiser")
    m.block("face_steel",(0,.041,.5),(.507,.596,1))
    for x,r in ((-.092,.089),(.122,.057)):
        m.tube("face_zinc" if x<0 else "rust",(x,-.325,0),(x,-.325,1),r,8)
        for t in (.11,.36,.61,.86):
            m.tube("face_steel",(x,-.325,t),(x,-.325,t+.01),r+.022,8)
            m.block("face_steel",(x,-.271,t+.005),(.104,.115,.007))
    m.block("face_steel",(0,-.126,.989),(.52,.684,.022))

    m=city.model("PublicCoping")
    m.block("concrete_dark",(0,-.077,.072),(1,.581,.161))
    m.block("face_zinc",(0,-.103,.184),(1,.66,.088))
    m.block("face_steel",(0,-.406,.116),(1,.056,.097))
    m=city.model("PublicCornice")
    m.block("ceramic",(0,-.151,.044),(1,.481,.14))
    m.block("face_concrete",(0,-.284,-.082),(1,.254,.131))
    m.block("patina",(0,-.284,.151),(1,.645,.082))
    for j in range(22):
        if j not in (4,16):
            m.block("ceramic",((j-10.5)/22,-.296,-.189),(.019,.184,.099))

    m=city.model("PublicApron")
    m.block("concrete_dark",(0,-.061,.432),(1,.168,.866))
    m.block("face_concrete",(0,-.129,.815),(1,.293,.142))
    for i in range(5):
        m.block("face_concrete",((i-2)*.2,-.151,.404),(.195,.117,.531))
    m=city.model("PublicLintel")
    m.block("face_concrete",(0,-.129,.019),(1,.476,.163))
    m.block("face_steel",(0,-.347,.076),(1,.147,.073))
    m.block("concrete_dark",(0,-.214,-.088),(.94,.245,.083))


def _equipment(city):
    m=city.model("PublicCompressor")
    # Plate mounted just beyond the ceramic panels. Pipe tails penetrate
    # the solid spandrel only, and return below the upper trim.
    for u in (-.649,.649):
        m.block("face_steel",(u,-.282,.428),(.094,.603,.079))
        m.beam("rust",(u,.018,.154),(u,-.517,.396),.063)
    m.block("face_zinc",(0,-.401,.822),(1.644,.481,.743),bevel=.031)
    x=-.344
    m.tube("ink",(x,-.63,.82),(x,-.658,.82),.328,18)
    for i in range(5):
        a=tau*i/5
        m.block("steel",(x+.157*cos(a),-.674,.82+.157*sin(a)),
                (.239,.039,.112),(0,-i*72-24,0))
    m.tube("face_steel",(x,-.651,.82),(x,-.712,.82),.085,8)
    for i in range(-4,5):
        w=(.32**2-(i*.066)**2)**.5*2
        m.block("face_zinc",(x,-.722,.82+i*.066),(w,.026,.018))
    for u in (x-.146,x+.146):
        m.block("face_zinc",(u,-.703,.82),(.027,.042,.604))
    for j in range(6):
        m.block("dark",(.401,-.651,.634+.07*j),(.504,.034,.031))
    m.block("oxblood",(.561,-.651,1.108),(.259,.032,.068))
    for i,mat in enumerate(("brass","rubber")):
        z=.666+.17*i
        u=.98+.152*i
        m.tube(mat,(.8,-.41,z),(u,-.41,z),.039)
        m.tube(mat,(u,-.41,z),(u,.008,z),.039)
        m.tube("rust",(u,-.205,z),(u,-.11,z),.076)

    m=city.model("PublicIntake")
    _grille(m,0,.759,2.31,.756,6)
    m=city.model("PublicDisconnect")
    _grille(m,0,2.728,1.64,.736,5)
    m.block("face_steel",(0,-.087,1.405),(1.467,.206,1.553))
    for s in (-1,1):
        x=.355*s
        m.block("face_zinc",(x,-.229,1.409),(.679,.139,1.466),bevel=.012)
        for z in (.836,2.014):
            m.block("rust",(s*.657,-.306,z),(.066,.047,.135))
        m.block("ink",(.109*s,-.313,1.406),(.069,.047,.271))
        for j in range(4):
            m.block("face_steel",(x,-.31,.849+.055*j),(.452,.041,.026))
        for i in range(2):
            u=s*(.333+.139*i)
            m.tube("rust" if i else "face_steel",(u,-.124,.661),(u,-.124,.26),.046)
            m.tube("face_steel",(u,-.124,.26),(u,.014,.26),.046)
        m.block("old_paint",(x,-.316,1.84),(.433,.042,.164))
        m.block("ink",(x,-.339,1.84),(.306,.021,.034))
    _hood(m,0,3.437,2.05,"face_zinc")

    m=city.model("PublicSunshade")
    _hood(m,0,3.344,4.524,"olive")
    for i in range(9):
        h=.16 if i!=2 else .082
        m.block("canvas" if i%2==0 else "olive",((i-4)*.492,-.776,3.264-h/2),
                (.485,.045,h))
    m=city.model("PublicRelief")
    m.block("olive",(0,-.091,.024),(3.279,.242,.969))
    m.block("old_paint",(0,-.216,.024),(3.12,.051,.804))
    m.block("ink",(0,-.255,.024),(2.997,.046,.713))
    m.sign("paper","AID",(-.348,-.29,.015),.469)
    for s in (-1,1):
        m.beam("old_paint",(.255,-.298,.017),(.505,-.298,.017+.187*s),.073)
        for z in (-.339,.394):
            m.tube("brass",(s*1.519,-.216,z),(s*1.519,-.279,z),.035,6)
    m.block("old_paint",(.553,-.298,.017),(.597,.068,.073))


def _public(p,kind):
    levels=_FLOORS[kind]
    roof=levels*3.8
    apron={"school":"Class","police":"Court","hospital":"Ward","shelter":"Aid"}[kind]
    for s in (-1,1):
        x,yaw=13.8*s,90*s
        for j,y in enumerate(_PIERS):
            key="Riser" if j==(0 if kind in ("shelter","hospital") else 2) else "Pilaster"
            p.put(key,x,y,.004,yaw,h=roof+.03,reach=116)
        for y in _BAYS:
            p.put("Apron",x,y,.027,yaw,w=4.676,reach=68)
            p.put("Sunshade" if kind=="shelter" else "Lintel",x,y,
                  0 if kind=="shelter" else 3.189,yaw,w=1 if kind=="shelter" else 4.55)
        for i in range(1,levels):
            z=3.8*i
            p.put(apron,x,2.95,z,yaw,reach=125)
            # Replacement units cluster near the ward riser. Variations
            # use the lot RNG without touching the main generator stream.
            if kind=="hospital":
                p.put("Compressor",x,_BAYS[0 if i==1 else p.r.choice((0,1,2))],z,yaw)
            if (i==1 and kind!="school") or (i==3 and kind=="police"):
                p.put("Intake",x+.117*s,_BAYS[2],z,yaw)
        p.put("Cornice" if kind=="school" else "Coping",x,2.5,roof+.051,yaw,w=19.459,reach=134)
        for i in range(1,levels):
            # Keep off the clock tower and the emergency elevator.
            if kind=="hospital" and s<0:
                continue
            for u in (6.998,10.999) if s<0 else (4.994,8.994):
                p.put("Lintel",s*u,-7.213,i*3.8+3.703,w=3.4)
    p.put("Disconnect",12.48,-7,0,reach=63)
    if kind=="shelter":
        p.put("Relief",9,-7,4.483)
    # Service return at the rear. The vertical runs ride the surviving
    # concrete piers and stop at the coping above the last row of lights.
    for x in (-9,7):
        p.put("Riser",x,12,.004,180,h=roof+.018)
    for x in (-11,-3,5):
        p.put("Intake",x,12,1.284,180)
    p.put("Coping",0,12,roof+.057,180,27.619)


def _stone(city):
    m=city.model("PublicBrow")
    m.block("face_concrete",(0,-.221,.016),(1,.484,.301))
    m.block("concrete_dark",(0,-.325,.179),(1.047,.298,.079))
    m.block("ceramic",(0,-.297,.266),(1.095,.632,.108))
    for s in (-1,1):
        m.block("ceramic",(.454*s,-.264,-.012),(.091,.57,.392))
        m.block("concrete_dark",(.163*s,-.46,.024),(.015,.036,.25),(0,s*12,0))
    m.block("ceramic",(0,-.336,.006),(.118,.666,.435))

    m=city.model("PublicGallery")
    m.block("face_concrete",(0,-.069,6.672),(.426,.188,6.687))
    for x in (-.129,0,.129):
        m.block("ceramic",(x,-.161,7.915),(.073,.096,3.22))
    for z in (6.091,9.817):
        m.block("face_concrete",(0,-.124,z),(.506,.293,.447))
        m.block("ceramic",(0,-.191,z),(.539,.273,.132))
    m.block("patina",(0,-.153,4.058),(.351,.228,1.27))
    m.block("brass",(0,-.327,4.041),(.282,.238,.846))
    for s in (-1,1):
        m.block("face_steel",(0,-.306,4.041+s*.459),(.443,.454,.107))
        m.block("patina",(.074*s,-.447,4.041),(.034,.031,.812))

    m=city.model("PublicBalustrade")
    m.block("ceramic",(0,-.039,.99),(16.98,.431,.214))
    m.block("face_concrete",(0,.006,.112),(17.04,.397,.235))
    for i in range(33):
        x=(i-16)*.519
        if i%8==0:
            m.block("face_concrete",(x,0,.55),(.379,.364,.78))
            m.block("ceramic",(x,0,.817),(.439,.426,.185))
        elif i not in (3,22):
            m.block("ceramic",(x,0,.566),(.164,.217,.721))
            m.block("face_concrete",(x,0,.442),(.246,.242,.207))
    m=city.model("PublicDome")
    # Match each ridge of the sixteen-sided copper cupola above the drum.
    rings=((4.55,17.7),(3.94,19.8),(2.05,21.8),(.75,22.4))
    for i in range(16):
        a=tau*i/16
        ridge=[(r*cos(a),r*sin(a),z) for r,z in rings]
        for j,(u,v) in enumerate(zip(ridge,ridge[1:])):
            m.beam("patina",u,v,.132,.164)
            if j==0:
                m.beam("face_steel",u,(u[0]*.983,u[1]*.983,17.486),.179)
        for r,z in (rings[0],rings[1],rings[3]):
            b=a+tau/16
            m.beam("brass" if z>22 else "patina",(r*cos(a),r*sin(a),z),
                   (r*cos(b),r*sin(b),z),.125)
    for r,z,h in ((.73,22.35,.175),(.539,22.51,.321),(.426,22.822,.168),(.322,25.431,.162)):
        m.tube("brass" if r<.5 else "patina",(0,0,z),(0,0,z+h),r,16)


def _assembly(p,kind):
    for s in (-1,1):
        yaw=s*90
        for z in (4.844,9.843):
            p.put("Brow",s*11.8,-5.2,z,w=5.254)
        for y in (-1,3.3,7.6):
            p.put("Gallery",15.377*s,y,0,yaw)
        for y,w in ((-2.663,2.766),(1.15,3.73),(5.45,3.73),(9.263,2.766)):
            p.put("Brow",15*s,y,9.715,yaw,w)
            p.put("Lintel",15*s,y,3.221,yaw,w)
        p.put("Cornice",15.329*s,3.3,10.511,yaw,17.766,reach=146)
        p.put("Coping",15.165*s,3.3,5.674,yaw,17.601)
        p.put("Balustrade",15.039*s,3.342,10.722,yaw,reach=151)
    p.put("Cornice",0,12.089,10.49,180,30.624)
    if kind=="cityhall":
        p.put("Dome",0,1,0,reach=164)


def _fire_models(city):
    m=city.model("PublicHose")
    # Tall, baffled air slots on the blank hose tower wall.
    for x in (-.696,.696):
        _grille(m,x,0,.966,2.49,13,"rust")
    m.block("face_concrete",(0,-.171,-1.393),(2.978,.424,.194))
    m.block("ceramic",(0,-.208,1.395),(2.826,.527,.201))
    for s in (-1,1):
        m.block("face_ashlar",(s*1.302,-.106,0),(.158,.247,2.618))
    m=city.model("PublicLadder")
    for s in (-1,1):
        u=.319*s
        m.block("face_steel",(u,-.736,11.117),(.063,.082,17.665))
        for z in (2.617,5.61,8.59,12.156,15.18,18.104):
            m.block("rust",(u,-.369,z),(.056,.782,.064))
            m.block("face_steel",(u,-.061,z),(.203,.143,.223))
        m.beam("face_steel",(u,-.736,19.93),(u,-.545,20.14),.073)
        m.block("face_steel",(u,.067,20.142),(.073,1.239,.073))
        m.block("face_steel",(u,.658,19.467),(.073,.073,1.369))
    for i in range(52):
        z=2.493+.319*i
        m.tube("rust" if i%7==2 else "face_zinc",(-.322,-.736,z),(.322,-.736,z),.026)
    m=city.model("PublicEngine")
    m.block("face_ashlar",(0,-.093,0),(4.226,.259,3.847))
    _grille(m,0,0,2.577,1.713,10,"face_steel",-.217)
    m.block("face_concrete",(0,-.242,-1.028),(3.266,.501,.244))
    for s in (-1,1):
        m.block("oxblood",(s*1.708,-.222,.066),(.378,.284,3.663))
        m.block("ceramic",(s*1.708,-.259,1.644),(.51,.47,.323))
    _hood(m,0,1.378,2.9,"rust")


def _fire(p):
    for y in (-4.34,.22,4.78,9.34):
        p.put("Engine",13.5,y,8.558,90)
        p.put("Apron",13.5,y,.028,90,4.247)
        p.put("Brow",13.5,y,3.295,90,4.131)
    for x in (-5,2,9):
        p.put("Brow",x,-7,10.161,w=5.2)
    for z in (5.396,12.095,18.017):
        p.put("Brow",-11.6,-7.9,z,w=3.718)
    for y in (-5.35,-1.512,2.324):
        for z in (3.426,10.109,16.06):
            p.put("Hose",-14.6,y,z,-90)
    p.put("Ladder",-14.6,5.206,0,-90,reach=96)
    p.put("Cornice",-14.656,-.4,18.623,-90,15.364)
    p.put("Cornice",13.767,2.5,10.918,90,19.559)
    p.put("Coping",0,12.18,11.067,180,27.634)
    for x in (-5,2,9):
        p.put("Engine",x,12,8.558,180)


def build(city):
    _bands(city)
    _equipment(city)
    _stone(city)
    _fire_models(city)
    for label,path in ny_access.entrances()[0].items():
        kind=label.split()[-1]
        if kind not in _FLOORS and kind not in ("fire","station","cityhall"):
            continue
        p=_Wall(city,kind,*path[-2])
        if kind=="fire":
            _fire(p)
        elif kind in ("station","cityhall"):
            _assembly(p,kind)
        else:
            _public(p,kind)
