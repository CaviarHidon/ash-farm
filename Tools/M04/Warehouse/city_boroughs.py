"""Private street furniture of the four residential building families.

Use the surveyed doorstep, including independent turns on double lots.
Coordinates on the facade are local metres, with the public street at -Y.
"""
from math import cos, hypot, radians, sin, tau
from random import Random

import ny_courtyards
import ny_curve
import ny_frontage
import ny_housing
import ny_lanes
import ny_plan
import ny_verges


def _curl(m,mat,x,y,z,r,n=10):
    points = [(x+r*cos(i*tau/n),y,z+r*sin(i*tau/n)) for i in range(n)]
    for a,b in zip(points,points[1:]+points[:1]):
        m.beam(mat,a,b,.024)


def _spear(m,x,z):
    rim = [(x+.053*cos(i*tau/4),.043*sin(i*tau/4),z) for i in range(4)]
    m.surface("steel",rim+[(x,0,z+.126),(x,0,z-.04)],
              [(i,(i+1)%4,4) for i in range(4)]+[((i+1)%4,i,5) for i in range(4)])


def _brooklyn(city):
    # Low brownstone bases and iron areaway fences. The end post doubles
    # as a hinge for the leaf folded right back along the entrance walk.
    m = city.model("BoroughSpear")
    m.block("face_ashlar",(0,0,.106),(2.454,.243,.238))
    m.block("concrete_dark",(0,0,.238),(2.462,.264,.045))
    for s in (-1,1):
        x = s*1.126
        for w,h,z in ((.362,.25,.113),(.321,.095,.266),(.251,.513,.569),
                      (.292,.092,.864),(.348,.073,.938),(.221,.068,1.003)):
            m.block("face_ashlar" if h>.1 else "concrete",(x,0,z),(w,w,h),bevel=.014)
        m.block("steel",(x,-.133,.576),(.147,.041,.337))
        m.block("rust",(x,-.153,.576),(.095,.027,.274))
    for z in (.319,.835,.947):
        m.block("face_steel",(0,0,z),(2.118,.069,.042))
    for i in range(-5,6):
        x = .178*i
        if i==3:
            m.beam("rust",(x,0,.337),(x+.051,-.067,.716),.029)
            continue
        m.beam("dark",(x,0,.287),(x,0,1.023),.031)
        _spear(m,x,1.031)
    for i in range(-2,3):
        _curl(m,"rust" if i<0 else "steel",i*.356+.089,0,.556,.083,8)

    m = city.model("BoroughOpenGate")
    for z in (.228,.871,1.012):
        m.block("face_steel",(0,0,z),(1.121,.064,.052))
    for i in range(-3,4):
        x = .178*i
        m.beam("dark",(x,0,.202),(x,0,1.047),.042)
        if abs(i)<3:
            _spear(m,x,1.057)
    for z in (.296,.773):
        m.tube("rust",(-.552,0,z-.066),(-.552,0,z+.066),.047)
        m.block("face_steel",(-.602,0,z),(.101,.138,.068))
        m.tube("brass",(-.552,0,z+.059),(-.552,0,z+.084),.03)
    m.block("steel",(.476,0,.791),(.201,.112,.287))
    m.tube("brass",(.463,-.091,.804),(.463,.091,.804),.034)
    for s in (-1,1):
        m.beam("brass",(.304,s*.088,.773),(.473,s*.088,.804),.037)
    m.beam("rust",(-.471,0,.228),(.447,0,.868),.031)

    # Flush cast-iron coal chute in the yard surface, outside the paving.
    m = city.model("BoroughCoal")
    for r,z,h,mat in ((.349,.003,.032,"concrete_dark"),(.293,.025,.025,"steel"),
                      (.257,.039,.014,"dark"),(.085,.046,.019,"face_steel")):
        m.tube(mat,(0,0,z-h/2),(0,0,z+h/2),r,20)
    for j in range(16):
        a = j*tau/16
        m.beam("face_steel",(.069*cos(a),.069*sin(a),.049),
               (.249*cos(a),.249*sin(a),.049),.028,.015)


def _harlem(city):
    m = city.model("BoroughLyre")
    # Paired scrolls and brass bosses on a narrow railed stone curb.
    for s in (-1,1):
        x = 1.132*s
        for z,r,h in ((.113,.166,.251),(.251,.134,.07),(.597,.085,.683),
                      (.971,.133,.086),(1.079,.079,.201),(1.195,.105,.089)):
            m.tube("face_steel",(x,0,z-h/2),(x,0,z+h/2),r,8)
        m.tube("brass",(x,0,.927),(x,0,.951),.146,8)
        _spear(m,x,1.257)
    m.block("concrete",(0,0,.086),(2.372,.202,.19))
    for z in (.24,.796,1.004):
        m.block("steel",(0,0,z),(2.219,.068,.051))
    for j in range(-2,3):
        x = .41*j
        m.block("rust" if j==1 else "dark",(x,0,.617),(.047,.062,.778))
        _curl(m,"steel",x,0,.899,.096)
        for s in (-1,1):
            _curl(m,"face_steel",x+s*.094,0,.683,.093)
            m.beam("face_steel",(x+s*.174,0,.646),(x+s*.02,0,.293),.029)
        m.tube("brass",(x,-.056,.461),(x,.054,.461),.049,8)

    # Receding cap stones beside the walk, never on the walking surface.
    m = city.model("BoroughStoop")
    for i in range(4):
        y = -.522+.348*i
        h = .159+.093*i
        m.block("face_ashlar",(0,y,h/2-.012),(.291,.341,h))
        m.block("concrete",(0,y,h),(.321,.349,.048))
        m.tube("steel",(0,y,h),(0,y,h+.601),.031)
        m.tube("rust",(0,y,h),(0,y,h+.099),.074)
    m.beam("steel",(0,-.646,.736),(0,.644,1.081),.065)
    m.beam("rust",(0,-.599,.459),(0,.587,.776),.036)


def _queens(city):
    for worn in (False,True):
        m = city.model("BoroughSplitPicket" if worn else "BoroughPicket")
        for x in (-1.124,1.124):
            m.block("face_wood",(x,0,.567),(.147,.154,1.166))
            m.block("face_zinc",(x,0,1.152),(.178,.178,.073),bevel=.012)
        for h in (.253,.737):
            m.block("face_wood",(0,.018,h),(2.261,.093,.101))
        for i in range(-5,6):
            if worn and i in (-3,4):
                continue
            x = .183*i
            h = .773+.009*i*i
            skew = -.072 if worn and i==3 else .013*sin(i*5)
            outline = [(x-.073,.063),(x+.073,.063),(x+skew+.073,h),
                       (x+skew,h+.098),(x+skew-.073,h)]
            pts = [(u,y,z) for y in (-.082,-.023) for u,z in outline]
            m.surface("face_wood" if worn else "canvas",pts,[(0,1,2,3,4),(9,8,7,6,5)]
                      +[(j,j+5,(j+1)%5+5,(j+1)%5) for j in range(5)])
            if i%2:
                u = x+skew*.79
                m.block("rust",(u,-.086,.731),(.029,.019,.027))
        if worn:
            m.beam("rust",(-.891,-.101,.251),(-.179,-.101,.754),.046,.081)

    # Rural delivery box with an arched lid, open catch and a raised flag.
    m = city.model("BoroughMail")
    m.block("face_wood",(0,-.021,0),(.188,.608,.067))
    m.block("steel",(0,-.021,.104),(.296,.546,.171))
    pts = [(.148*cos(i*tau/16),y,.179+.143*sin(i*tau/16))
           for y in (-.295,.253) for i in range(9)]
    m.surface("painted",pts,[(j,j+9,j+10,j+1) for j in range(8)]
              +[tuple(range(9)),tuple(reversed(range(9,18)))])
    m.block("painted",(0,-.307,.111),(.292,.033,.149))
    m.block("face_zinc",(0,-.332,.209),(.097,.051,.048))
    m.block("dark",(0,-.328,.109),(.216,.016,.075))
    m.block("old_paint",(0,-.341,.109),(.143,.015,.052))
    for x in (-.093,.093):
        m.tube("brass",(x,-.333,.109),(x,-.345,.109),.009,6)
        m.tube("rust",(x-.031,-.321,.042),(x+.031,-.321,.042),.014)
    m.block("oxblood",(.163,.049,.284),(.028,.049,.331))
    m.block("oxblood",(.163,-.005,.436),(.031,.151,.079))
    m.tube("brass",(.136,.049,.157),(.191,.049,.157),.031)

    m = city.model("BoroughPorch")
    # Turned timber column under the surviving left canopy brace.
    for z,w,h in ((.148,.297,.331),(.329,.276,.109),(.532,.196,.376),
                  (.718,.238,.065),(2.097,.187,.087),(2.317,.226,.398),(2.573,.324,.152)):
        m.block("face_wood",(0,0,z),(w,w,h))
    for z,r,h in ((.724,.121,.194),(.914,.099,.063),(.966,.073,1.12),
                  (1.918,.113,.176),(1.873,.103,.048)):
        m.tube("canvas",(0,0,z),(0,0,z+h),r,10)
    # The canopy ends 20 cm to the left of the steel strut. The knee
    # brace carries a short header inwards, clear of the torn right hem.
    m.beam("face_wood",(0,0,2.081),(.686,0,2.614),.081)
    for x in (.034,.653):
        m.block("rust",(x,0,2.579),(.074,.188,.112))
    m.block("face_wood",(.322,0,2.617),(.996,.157,.097))
    m.block("steel",(0,0,2.655),(.163,.139,.069))

    # Shallow metal awnings on the side-window caps of ny_commercial.
    # Keep the entire glazed area open, including the top of each sash.
    for key,colour in (("Mint","patina"),("Ochre","rust")):
        m = city.model("Borough"+key)
        for j in range(6):
            y = -.093-.086*j
            m.block(colour if j%3 else "canvas",(0,y,.141+.263*y),
                    (1,.119,.036),rot=(15,0,0))
        m.block("steel",(0,-.556,-.031),(1.009,.048,.069))
        for s in (-1,1):
            x = .47*s
            m.beam("face_steel",(x,-.037,.119),(x,-.569,-.021),.03,.061)
            m.beam("face_zinc",(x,-.092,-.023),(x,-.553,-.023),.033)
            m.block("face_steel",(x,-.082,.046),(.035,.095,.183))


def _bronx(city):
    # Stepped brick shoulders and geometric ironwork below the Concourse
    # ribs. A contrasting inset follows the centreline of each upright.
    m = city.model("BoroughDeco")
    m.block("face_concrete",(0,0,.112),(2.494,.317,.246))
    for s in (-1,1):
        for i in range(3):
            h = 1.099-.17*i
            x = s*(1.121-.181*i)
            m.block("face_ashlar",(x,0,h/2),(.178,.273,h))
            m.block("ceramic",(x,0,h+.039),(.179,.306,.078))
            m.block("dark",(x,-.143,h*.549),(.086,.037,h*.642))
            m.block("brass",(x,-.169,h*.739),(.042,.031,h*.271))
    for z in (.318,.699):
        m.block("steel",(0,0,z),(1.649,.073,.069))
    for i in range(-1,2):
        u = i*.458
        for s in (-1,1):
            m.beam("steel",(u,0,.282),(u+s*.215,0,.509),.031)
            m.beam("steel",(u,0,.732),(u+s*.215,0,.509),.031)
        m.block("rust",(u,0,.502),(.025,.032,.41))

    # The condenser and its bent refrigerant lines already exist. Only
    # add the angle frame, grilles, straps and mounting feet around them.
    m = city.model("BoroughGuard")
    for s in (-1,1):
        for z in (-.599,.597):
            x = s*.981
            # Clamp to the casing. No tie to the wall through the 147 mm
            # glazing plane of the existing upper-storey ribbon.
            m.block("face_steel",(x,-.648,z),(.073,.751,.073))
            m.block("rust",(x,-.321,z),(.126,.102,.174))
        m.block("face_zinc",(0,-.959,s*.59),(2.056,.099,.071))
        m.block("face_steel",(s*.981,-.985,0),(.062,.116,1.234))
        for j in range(3):
            m.block("rust",(s*.981,-.627,.112+j*.153),(.032,.767,.026))
    for j in range(-3,4):
        m.beam("steel",(-.981,-.989,j*.143),(.294,-.989,j*.143),.023)
    m.block("face_steel",(.274,-.983,0),(.054,.068,1.176))
    for u in (-.915,.26,.916):
        for z in (-.59,.59):
            m.tube("brass",(u,-.985,z),(u,-1.038,z),.023,6)


class _Front:
    def __init__(self,city,home,lot,limits,obstacles):
        self.city = city
        self.x,self.y = ny_verges.doorstep(home)
        self.yaw = home.yaw
        self.c,self.s = cos(radians(self.yaw)),sin(radians(self.yaw))
        self.limits = limits
        self.obstacles = obstacles
        # The paving can meet the door obliquely on a bend. Measure the
        # margin from the real nearest point and width in ny_verges.courts.
        path = ny_lanes.line(*ny_lanes.rim(lot)[home.frontage])
        door = self.x,self.y
        x,y = ny_curve.frame(path,ny_verges.nearest(path,door))[:2]
        dx,dy = x-self.x,y-self.y
        r = hypot(dx,dy)
        self.walk = ((dx*self.s-dy*self.c)/r,(dx*self.c+dy*self.s)/r,
                     Random(home.seed*521).uniform(1.55,2.18)*.5)

    def at(self,u,v,t):
        return self.x+self.c*u-self.s*v,self.y+self.s*u+self.c*v,t

    def private(self,u,v,w,h):
        # Every corner of the rotated accessory must stay behind the
        # sidewalk and any station-ramp reservation. Yard props are checked
        # separately using the same bounding radii as ny_courtyards.
        a,b,half = self.walk
        if v<0 and abs(a*u+b*v)<half+.12+(abs(a)*w+abs(b)*h)*.5:
            return False
        x,y,_ = self.at(u,v,0)
        for a,b,k in self.limits:
            projection = (abs(a*self.c+b*self.s)*w+abs(b*self.c-a*self.s)*h)/2
            if a*x+b*y-projection<k:
                return False
        for tx,ty,r in self.obstacles:
            dx,dy = x-tx,y-ty
            l = abs(dx*self.c+dy*self.s)-w/2
            t = abs(dy*self.c-dx*self.s)-h/2
            if hypot(max(0,l),max(0,t))<r+.15:
                return False
        return True

    def put(self,key,u,v,z=.106,yaw=0,sx=1,reach=56):
        self.city.place("Borough"+key,self.at(u,v,z),self.yaw+yaw,(sx,1,1),reach)


def _furnish(p,area,h):
    # The same independent roll as ny_streetfront.ground_floor determines
    # the broken display side. Always reserve the breach and its rubble.
    shop = Random(round(h.x*100)*1000003+round(h.y*100))
    shop.randrange(10)
    sound = -shop.choice((-1,1))
    r = Random(h.seed*3823+353)
    a = h.w/2
    if area=="Bronx":
        # Replay the first two choices of the actual masonry detail pass.
        # Only the lowest uninterrupted street elevation has this origin.
        wear = Random(round((h.x-a)*97+(h.y-h.h/2)*47))
        if wear.random()<.58:
            u = h.w*(wear.choice((.21,.78))-.5)
            if p.private(u,-.536,2.088,1.075):
                p.put("Guard",u,0,5.2,reach=72)
    if area=="Queens":
        if h.detached and h.style!="sawtooth":
            u = .2-min(h.w*.39,4.4)
            if p.private(u+.322,-1.354,1.026,.34):
                p.put("Porch",u,-1.354,reach=67)
        if h.style in ("hip","gable","gambrel","mansard","corner") or r.random()<.33:
            s = r.choice((-1,1))
            colour = "Mint" if h.wall in ("sandstone","concrete","wood") else "Ochre"
            span = h.h*.167+.562
            for v in (.3055*h.h,.6945*h.h):
                if p.private(s*(a+.295),v,.618,span+.062):
                    p.put(colour,s*a,v,2.633,90*s,sx=span)

    # Small areaway enclosures occupy one or both wings of the private
    # frontage. A minimum setback keeps the broken jamb and rear of the
    # sagging canopy free. Even the turned-back gate clears the call box.
    gate = {"Brooklyn":"Spear","Queens":"Picket","Bronx":"Deco","Harlem":"Lyre"}[area]
    if gate=="Picket" and r.random()<.42:
        gate = "SplitPicket"
    if r.random()>(.88 if h.detached or area=="Harlem" else .63):
        return
    start = r.uniform(1.943,2.241)
    scale = min(r.uniform(.889,1.167),(a-.527-start)/2.65)
    if scale<.754:
        return
    u = start+1.13*scale
    y = -r.uniform(1.814,2.071)
    for s in (sound,-sound):
        if s!=sound and r.random()>(.71 if h.detached else .42):
            continue
        if not p.private(u*s,y,2.659*scale,.418):
            continue
        p.put(gate,u*s,y,sx=scale,reach=65)
        if area=="Brooklyn" and s==sound:
            if r.random()<.65:
                p.put("OpenGate",s*start,y+.721,yaw=90)
            if r.random()<.68:
                p.put("Coal",s*(start+.946),-.934,reach=35)
        if area=="Harlem" and s==sound:
            p.put("Stoop",s*start,y+.871)
        if h.detached and s==sound and p.private(start*s,y,.41,.762):
            p.put("Mail",start*s,y,1.302)


def build(city):
    _brooklyn(city)
    _harlem(city)
    _queens(city)
    _bronx(city)
    cells,_ = ny_plan.lots()
    for lot,units in ny_housing.inventory()[0].items():
        if lot in ny_housing.TOUR:
            continue
        limits = [(x,y,k+(2.12 if ny_lanes.width(*edge) else .26))
                  for (x,y,k),edge in zip(ny_frontage.limits(lot),ny_lanes.rim(lot))]
        obstacles = [(x,y,ny_courtyards.RADIUS[kind])
                     for x,y,_,kind in ny_courtyards.locations(lot,units)]
        for home in units:
            if not home.ruined:
                _furnish(_Front(city,home,lot,limits,obstacles),cells[lot],home)
