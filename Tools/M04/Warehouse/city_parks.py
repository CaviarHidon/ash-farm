"""Park interiors. Replay each original lot before placing any furniture.

The park department fence, curved settees, retired drinking fountains and
dry basins stay inside the kerb furniture. Existing trees, salt flats,
axial and perimeter walks, camp access and observation ramps are retained.
"""
from math import cos, radians, sin, tau
from random import Random

import ny_plan as plan
import ny_services


SIDES = (-1,1)


class _Plot:
    """Small local survey of raised obstructions, using lost_city's seed."""
    def __init__(self,city,i,j,cols,rows,borough):
        self.city = city
        self.centre = plan.metres((i+cols/2,j+rows/2))
        w,h = plan.DX*cols-14,plan.DY*rows-14
        self.scale = min(1,w/36,h/28)
        self.w,self.h = w/self.scale,h/self.scale
        self.large = self.w*self.h>4600
        self.borough = borough
        self.blocked = []
        self.crates = []
        r = Random(7761+453*i+j)
        ny_services._park(ny_services._Lot(self,r,borough,0,0,1),self.w,self.h)

    def _bounds(self,x,y,w,h):
        self.blocked.append((x-w,y-h,x+w,y+h))

    def block(self,mat,p,size,rot=(0,0,0),bevel=0):
        x,y,z = p
        w,d,h = size
        if self.large and mat=="wood" and size==(2.4,1.24,1.26):
            # _Lot.at already added the street slab, which put reapplies.
            self.crates.append((x,y,z-.106,rot[2]))
        if z+h*.5<.38 or z-h*.5>6.6:
            return
        c,s = abs(cos(radians(rot[2]))),abs(sin(radians(rot[2])))
        self._bounds(x,y,.5*(w*c+d*s),.5*(w*s+d*c))

    def beam(self,mat,a,b,width,depth=None):
        if min(a[2],b[2])>6.6:
            return
        # Include the four low dirt spurs radiating from the camp.
        self._bounds((a[0]+b[0])*.5,(a[1]+b[1])*.5,
                     .5*(abs(b[0]-a[0])+width),.5*(abs(b[1]-a[1])+width))

    def tube(self,mat,a,b,radius,sides=8):
        self.beam(mat,a,b,radius*2)

    def surface(self,mat,verts,faces):
        xs,ys,zs = zip(*verts)
        if max(zs)>.41 and min(zs)<6.6:
            self.blocked.append((min(xs),min(ys),max(xs),max(ys)))

    def entry(self,kind,*path):
        for a,b in zip(path,path[1:]):
            self.beam(None,a,b,2.73)

    def sign(self,*args,**kwargs):
        pass

    def clear(self,x,y,a,b):
        axis = 2.475 if self.large else 1.496
        if (abs(x)-a<axis or abs(y)-b<axis or abs(x)+a>self.w*.5-.52 or
            abs(y)+b>self.h*.5-.52):
            return False
        if self.large and (abs(abs(x)-self.w*.382)<1.67+a or
                           abs(abs(y)-self.h*.36)<1.67+b):
            return False
        return not any(left<x+a and right>x-a and bottom<y+b and top>y-b
                       for left,bottom,right,top in self.blocked)

    def put(self,key,x,y,z=.029,yaw=0,reach=74,scale=1):
        # Sink feet into the shallow relief of ny_drylands.ground.
        k = self.scale
        u,v = self.centre
        self.city.place(key,(u+x*k,v+y*k,.106+z*k),yaw,scale*k,reach)

    def fit(self,key,sites,w,h,yaw=0,reach=74,scale=1):
        for x,y in sites:
            if self.clear(x,y,w,h):
                self._bounds(x,y,w+.173,h+.173)
                self.put(key,x,y,yaw=yaw,reach=reach,scale=scale)
                return True
        return False


def _lathe(m,mat,profile,n=12):
    """Revolve a turned section. The outline continues down inside a bowl."""
    rings = [[(r*cos(i*tau/n),r*sin(i*tau/n),z) for i in range(n)] for r,z in profile]
    verts = [p for ring in rings for p in ring]
    faces = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
             for j in range(len(rings)-1) for i in range(n)]
    m.surface(mat,verts,faces)


def _furnish(city):
    # Slatted settee with arched cast-iron feet, scrolled arm supports and
    # a surviving brass dedication plate. It faces the interior gravel path.
    m = city.model("ParkSettee")
    for i in range(5):
        y = (i-2)*.107
        m.block("face_wood",(0,y,.452+.754*y*y),(2.373,.093,.058),rot=(i*6-12,0,0))
    for i in range(4):
        m.block("face_wood",(0,.287+.029*i,.61+.118*i),(2.361,.058,.104),rot=(-13,0,0))
    m.block("brass",(0,.317,.851),(.384,.032,.081))
    for s in SIDES:
        x = s*.876
        for d in SIDES:
            m.block("dark",(x,d*.249,.042),(.183,.181,.089))
            m.beam("dark",(x,d*.249,.074),(x,d*.088,.392),.077)
            m.beam("face_steel",(x,d*.253,.472),(x,d*.033,.391),.057)
        m.beam("dark",(x,.176,.373),(x,.444,1.023),.063)
        rail = ((-.17,.452),(-.222,.579),(-.193,.689),(-.102,.732),(.253,.728),(.291,.677))
        for (a,b),(u,v) in zip(rail,rail[1:]):
            m.beam("dark",(x,a,b),(x,u,v),.061)
        for i in range(4):
            y,z = .293+.029*i,.609+.118*i
            m.tube("face_zinc",(x,y,z),(x,y-.052,z),.015,6)
    m.tube("face_steel",(-.881,0,.348),(.881,0,.348),.046)

    # Fluted standpipe. The drain, shut-off wheel, inlet and spout remain
    # exposed in the empty bowl. There is no water plane.
    m = city.model("ParkBubbler")
    m.block("face_concrete",(0,0,.033),(.98,1.218,.106),bevel=.026)
    _lathe(m,"dark",((.336,.067),(.336,.166),(.243,.235),(.218,.809),
                     (.319,.887),(.325,.966),(.274,.968)),12)
    for i in range(12):
        a = tau*i/12
        m.tube("face_steel",(.244*cos(a),.244*sin(a),.212),
               (.218*cos(a),.218*sin(a),.831),.019,6)
    _lathe(m,"face_zinc",((.229,.849),(.413,.947),(.425,1.018),(.384,1.037),
                          (.308,.972),(.109,.927)),16)
    m.tube("ink",(0,0,.897),(0,0,.93),.128,12)
    for x in (-.06,-.02,.02,.06):
        m.block("steel",(x,0,.937),(.014,.16,.011))
    m.tube("brass",(0,.29,.94),(0,.29,1.157),.059)
    m.tube("brass",(0,.296,1.141),(0,.153,1.112),.047)
    m.tube("dark",(0,.156,1.113),(0,.141,1.109),.027)
    m.tube("brass",(0,-.187,.589),(0,-.277,.589),.059)
    m.block("brass",(0,-.281,.596),(.247,.043,.056),rot=(0,14,0))
    m.block("face_steel",(0,-.345,.826),(.267,.038,.164))
    m.beam("face_steel",(0,-.21,.743),(0,-.34,.853),.036)
    m.sign("paper","DRY",(0,-.373,.827),.081)
    m.block("ink",(0,-.431,.087),(.467,.201,.022))
    for i in range(-4,5):
        m.block("face_zinc",(i*.048,-.431,.099),(.022,.207,.02))

    m = city.model("ParkLantern")
    _lathe(m,"dark",((.254,-.024),(.254,.169),(.174,.341),(.131,.91),
                     (.083,1.018),(.071,3.57),(.193,3.736),(.266,3.746)),8)
    for z,r in ((.274,.19),(.877,.162),(1.023,.119),(3.494,.101)):
        m.tube("face_steel",(0,0,z-.047),(0,0,z+.047),r)
    m.tube("dark",(0,0,3.723),(0,0,3.812),.292)
    _lathe(m,"canvas",((.194,3.806),(.267,4.292)),8)
    for i in range(8):
        a = tau*i/8
        m.beam("dark",(.193*cos(a),.193*sin(a),3.79),(.27*cos(a),.27*sin(a),4.308),.032)
    _lathe(m,"face_steel",((.284,4.272),(.346,4.333),(.112,4.482),(.036,4.581)),8)
    m.tube("brass",(0,0,4.528),(0,0,4.653),.047,6)
    m.block("dark",(0,-.086,2.124),(.292,.053,.122))
    for x in (-.092,-.027,.054,.097):
        m.block("old_paint",(x,-.121,2.131),(.022,.017,.058))

    m = city.model("ParkChess")
    m.block("face_concrete",(0,0,.404),(.524,.524,.843),bevel=.048)
    m.block("face_concrete",(0,0,.861),(1.29,1.017,.148),bevel=.034)
    m.block("ceramic",(0,0,.94),(.846,.846,.019))
    for j in range(8):
        for i in range(8):
            if (i+j)%2:
                x,y = (i-3.5)*.103,(j-3.5)*.103
                m.strip("dark",(x,y-.051,.955),(x,y+.051,.955),.102)
    for i,j,mat in ((2,5,"brass"),(5,4,"ink"),(6,5,"brass")):
        x,y = (i-3.5)*.103,(j-3.5)*.103
        m.tube(mat,(x,y,.954),(x,y,.98),.037)
        m.tube(mat,(x,y,.978),(x,y,1.029),.023)
        m.tube(mat,(x,y,1.017),(x,y,1.049),.031)
    for s in SIDES:
        m.block("face_concrete",(s*.968,0,.228),(.352,.391,.47),bevel=.038)
        m.block("face_ashlar",(s*.968,0,.486),(.496,.615,.104),bevel=.026)


def _entrance(city):
    m = city.model("ParkPier")
    for i in range(5):
        m.block("face_ashlar",(0,0,.269+.448*i),(1.063,1.064,.437),bevel=.024)
    m.block("face_concrete",(0,0,.194),(1.342,1.331,.413),bevel=.042)
    for z,w,h in ((.488,1.214,.121),(2.109,1.142,.097),(2.317,1.347,.181),(2.474,1.158,.139)):
        m.block("face_concrete",(0,0,z),(w,w,h),bevel=.028)
    m.tube("dark",(0,0,2.516),(0,0,2.667),.359,10)
    _lathe(m,"face_steel",((.145,2.629),(.27,2.834),(.237,2.974),(.068,3.151)),10)
    m.tube("brass",(0,0,3.101),(0,0,3.217),.074)
    m.block("dark",(0,-.554,1.373),(.819,.089,.685))
    m.block("brass",(0,-.61,1.372),(.74,.036,.607))
    m.block("dark",(0,-.636,1.374),(.688,.029,.557))
    m.sign("paper","NYC",(0,-.662,1.439),.19)
    m.sign("old_paint","PARKS",(0,-.662,1.219),.117)

    m = city.model("ParkPalisade")
    for z in (.256,1.013,1.147):
        m.block("dark",(0,0,z),(2.197,.061,.058))
    for i in range(-5,6):
        x = i*.197
        m.block("face_steel",(x,0,.709),(.038,.038,1.144))
        m.block("dark",(x,0,1.274),(.064,.068,.083),rot=(0,45,0))
    for s in SIDES:
        m.block("dark",(s*1.064,0,.68),(.071,.079,1.374))
        m.block("face_concrete",(s*1.064,0,.096),(.23,.27,.198))

    m = city.model("ParkTablet")
    for s in SIDES:
        m.block("face_steel",(s*4.059,-.012,0),(.121,.193,1.437))
        m.block("face_zinc",(0,0,s*.669),(8.176,.214,.089))
        for i in range(-4,5):
            m.tube("dark",(i*.943,-.104,s*.663),(i*.943,-.14,s*.663),.021,6)
        m.block("face_steel",(s*3.252,.124,-.672),(.146,.215,.466))

    for key,title in (("ParkCentral","CENTRAL"),("ParkProspect","PROSPECT"),("ParkBronx","BRONX")):
        m = city.model(key)
        m.block("dark",(0,0,1.694),(3.271,.218,.876))
        m.block("face_steel",(0,0,2.158),(3.49,.371,.092))
        for s in SIDES:
            m.block("dark",(s*1.331,0,.736),(.126,.148,1.549))
            m.block("face_concrete",(s*1.331,0,.124),(.359,.343,.279))
            m.tube("brass",(s*1.486,-.112,1.714),(s*1.486,-.143,1.714),.036,6)
        m.sign("paper",title,(0,-.124,1.797),.357)
        m.sign("old_paint","PARK",(0,-.124,1.444),.185)


def _terrace(city):
    # Turned bronze tiers above an exposed, empty stone basin. Missing
    # coping, dry outlets, a cracked floor and a broken finial show the age.
    m = city.model("ParkBasin")
    m.tube("face_ashlar",(0,0,-.021),(0,0,.294),4.239,24)
    m.tube("gravel",(0,0,.288),(0,0,.337),3.736,24)
    for i in range(24):
        a = tau*(i+.5)/24
        x,y = cos(a),sin(a)
        if i in (15,16):
            continue
        m.block("face_ashlar",(x*3.827,y*3.827,.465),(.421,.943,.469),rot=(0,0,15*i+7.5))
        if i in (7,13,22):
            continue
        m.block("face_concrete",(x*3.824,y*3.824,.766),(.557,.986,.143),
                rot=(0,0,15*i+7.5),bevel=.031)
        if i%3==1:
            m.strip("bark",(x*.746,y*.746,.341),(x*3.611,y*3.611,.341),.028)
            m.strip("bark",(x*2.373,y*2.373,.343),
                    (x*2.963-y*.468,y*2.963+x*.468,.343),.022)
    for x,y in ((-1,0),(0,-1),(1,0),(0,1)):
        m.tube("face_zinc",(x*2.944,y*2.944,.328),(x*2.944,y*2.944,.361),.211,10)
        for i in range(-2,3):
            m.block("dark",(x*2.944+i*.056,y*2.944,.362),(.026,.259,.013))
    m.tube("face_ashlar",(0,0,.314),(0,0,.65),1.111,12)
    _lathe(m,"face_steel",((.943,.565),(.886,.816),(.628,.953),(.548,1.438),
                           (.761,1.518),(.751,1.65),(.584,1.666)),16)
    for z,r in ((1.596,2.16),(2.999,1.181)):
        _lathe(m,"patina",((r*.221,z-.101),(r*.624,z+.127),(r*.934,z+.432),
                           (r,z+.608),(r,z+.668),(r*.956,z+.675),(r*.856,z+.431),
                           (r*.647,z+.273),(r*.219,z+.173)),24)
        for i in range(12):
            a = tau*i/12
            x,y = cos(a),sin(a)
            m.beam("face_steel",(x*r*.344,y*r*.344,z-.073),
                   (x*r*.926,y*r*.926,z+.421),.074)
            if i%3==0:
                m.tube("brass",(x*r*.939,y*r*.939,z+.55),
                       (x*(r+.11),y*(r+.11),z+.497),.084)
        m.tube("dark",(0,0,z-.082),(0,0,z+.196),r*.361,12)
        m.tube("face_steel",(0,0,z+.153),(0,0,z+1.442),r*.18,12)
        m.tube("brass",(0,0,z+1.206),(0,0,z+1.277),r*.236,12)
    for i in range(7):
        a = i*tau/8
        x,y = cos(a),sin(a)
        m.beam("patina",(.141*x,.141*y,4.161),(.607*x,.607*y,4.625),.141)
        m.beam("patina",(.607*x,.607*y,4.601),(.347*x,.347*y,5.024 if i<5 else 4.852),.098)
    m.tube("brass",(0,0,4.306),(0,0,4.847),.113)

    # Collars attach to the actual column heights. Enrich only the three
    # intact spans and keep the broken middle column open to the sky.
    m = city.model("ParkColumn")
    for z,r,h in ((.269,.941,.533),(.589,.823,.173),(5.436,.777,.142),(5.736,.883,.376)):
        m.tube("face_ashlar",(0,0,z-h*.5),(0,0,z+h*.5),r,12)
    for j in range(12):
        a = j*tau/12
        m.tube("face_concrete",(.668*cos(a),.668*sin(a),.692),
               (.668*cos(a),.668*sin(a),5.459),.054,6)
    m.block("face_ashlar",(0,0,5.959),(1.883,1.846,.164),bevel=.031)

    m = city.model("ParkArch")
    for i in range(13):
        a,b = tau*(i+.037)/26,tau*(i+.963)/26
        pts = [(r*cos(t),y,4.314+r*sin(t)) for y in (-.586,.586)
               for t,r in ((a,1.321),(a,1.719),(b,1.719),(b,1.321))]
        faces = [(0,1,2,3),(7,6,5,4)]+[(j,j+4,(j+1)%4+4,(j+1)%4) for j in range(4)]
        m.surface("ceramic" if i%3 else "face_ashlar",pts,faces)
    m.block("face_concrete",(0,0,6.917),(4.001,2.199,.211))
    m.block("face_ashlar",(0,0,6.155),(4.017,2.183,.127))
    for z in (7.115,7.873):
        m.block("face_steel",(0,-.775,z),(4,.118,.101))
    for i in range(8):
        x = (i-3.5)*.491
        m.tube("face_ashlar",(x,-.774,7.021),(x,-.774,7.836),.094)
        m.tube("face_concrete",(x,-.774,7.243),(x,-.774,7.541),.142)
    m = city.model("ParkBroken")
    for i in range(5):
        a = tau*i/5
        x,y = .441*cos(a),.441*sin(a)
        high = 2.62+.177*(i%4)
        m.block("face_concrete",(x,y,2.298),(.349,.337,.243),rot=(7,-21,72*i))
        m.tube("rust",(x,y,2.192),(x+.071,y,high),.048,6)
        m.tube("rust",(x+.071,y,high),(x-.17,y+.093,high+.264),.045,6)


def _court(city):
    # A hoop survives in some neighbourhood parks. Fit it to open ground at
    # the north rim of the salt crust, leaving the gravel cross untouched.
    m = city.model("ParkRim")
    m.block("face_concrete",(0,0,.228),(.746,.719,.494),bevel=.059)
    m.tube("dark",(0,0,.437),(0,0,3.656),.122,10)
    m.beam("face_steel",(0,0,2.761),(0,-.82,3.588),.136)
    m.block("face_steel",(0,-.432,3.651),(.176,.974,.21))
    m.block("face_steel",(0,-.918,3.604),(1.94,.122,1.277),bevel=.038)
    m.block("ceramic",(0,-.989,3.597),(1.802,.038,1.133))
    for s in SIDES:
        m.block("oxblood",(.337*s,-1.019,3.414),(.064,.026,.569))
        m.block("oxblood",(0,-1.02,3.414+.27*s),(.631,.021,.053))
        m.beam("dark",(0,0,3.311),(s*.818,-.89,3.655),.062)
    m.block("rust",(0,-1.074,3.144),(.281,.19,.128))
    for i in range(12):
        a,b = tau*i/12,tau*(i+1)/12
        p = .267*cos(a),-1.343+.267*sin(a),3.154
        q = .267*cos(b),-1.343+.267*sin(b),3.154
        m.tube("orange",p,q,.024,6)
        if i not in (7,8,9):
            u = .186*cos(b),-1.343+.186*sin(b),2.89
            m.tube("canvas",p,u,.011,5)
            m.tube("canvas",q,u,.011,5)
            if i not in (0,6):
                m.tube("canvas",u,(u[0]+.025,u[1]-.025,2.681),.011,5)


def _wall(city):
    # Recessed mortar, uneven courses, coping and repair straps. Cap joints
    # run between the joints of the face stones. The original thin panel
    # and title remain in front of this work.
    m = city.model("ParkCourse")
    for s in SIDES:
        for j,n in enumerate((4,3,4)):
            for i in range(n):
                x = (i+.5)/n-.5
                m.block("face_concrete" if (i+2*j)%4 else "concrete_dark",
                        (x,s*(.367+.007*((3*j+i)%4)),.221+j*.311),
                        (1/n-.007,.094,.291))
        m.block("concrete_dark",(0,s*.386,.087),(1,.127,.133))
    for i in range(3):
        m.block("face_concrete",((i-1)/3,0,1.086),(.328,.947,.158),bevel=.008)
    for x in (-.376,.197):
        m.block("rust",(x,.051,1.169),(.041,.639,.023))
        for y in (-.144,.243):
            m.block("dark",(x,y,1.184),(.014,.059,.017))

    m = city.model("ParkWallEnd")
    m.block("face_ashlar",(0,0,.716),(.831,1.049,1.356),bevel=.04)
    m.block("face_concrete",(0,0,.223),(.973,1.157,.37),bevel=.031)
    m.block("dark",(0,0,1.321),(.895,1.094,.089))
    m.block("face_concrete",(0,0,1.459),(1.036,1.269,.211),bevel=.038)
    m.block("face_concrete",(0,0,1.614),(.803,1.057,.112),bevel=.029)
    for s in SIDES:
        m.block("dark",(0,.535*s,.855),(.529,.074,.669))
        for i in range(-2,3):
            m.block("face_steel",(i*.096,s*.579,.823),(.039,.022,.396))
        m.block("brass",(0,s*.581,1.102),(.378,.036,.044))


def _walls(p):
    # End the new detail before the outer walk, even where an original end
    # block projects past the path edge. Four short walls in small parks.
    a = p.w*.11
    b = p.w*(.366 if p.large else .39)
    count = 7 if p.large else 2
    step = (b-a)/count
    for d in SIDES:
        y = p.h*.466*d
        for s in SIDES:
            for j in range(count):
                x = (a+step*(j+.5))*s
                p.city.place("ParkCourse",(p.centre[0]+x*p.scale,p.centre[1]+y*p.scale,.106),
                             scale=(step*p.scale,p.scale,p.scale),reach=63)
            if p.large:
                for u in (a+.51,.25*p.w-4.656,.25*p.w+4.656,b-.53):
                    p.put("ParkWallEnd",s*u,y,0)


def _camp(city):
    # Registration is to the fabric, not a nominal triangular envelope.
    # t follows the old 5.23 m roof from the ridge down to the hem.
    c,s = cos(radians(62)),sin(radians(62))
    def sheet(x,d,t,lift=.091):
        return (x,d*(1.22+(t-.5)*5.23*c+lift*s),2.42-(t-.5)*5.23*s+lift*c)

    m = city.model("ParkCanvas")
    m.block("face_steel",(0,0,4.794),(6.727,.234,.079))
    # Sleeves under the fly anchor the three folding frames. Their high
    # ties clear both the doorway and the original bulb below the ridge.
    for x in (-2.259,.449,2.259):
        m.beam("face_steel",sheet(x,-1,.285,-.104),sheet(x,1,.285,-.104),.062)
        for d in SIDES:
            m.tube("face_zinc",sheet(x,d,.039,-.112),sheet(x,d,.99,-.112),.046)
            for t in (.287,.647,.963):
                m.tube("olive",sheet(x,d,t-.013,-.103),sheet(x,d,t+.013,-.103),.069)
    for d in SIDES:
        for t in (.342,.751):
            m.block("olive",sheet(0,d,t,-.086),(6.531,.064,.035),rot=(-d*62,0,0))
        for x in (-3.25,-1.996,-.734,.734,1.996,3.25):
            # Stitched gores and paired hold-down tapes on each flank.
            wide = abs(x)>3
            m.beam("olive" if wide else "canvas",sheet(x,d,.014),sheet(x,d,.993),
                   .124 if wide else .049,.046)
        for t in (.051,.811,.978):
            m.block("olive",sheet(0,d,t,.099),(6.586,.072,.029),rot=(-d*62,0,0))
        for i in range(-5,6):
            x = i*.569
            m.tube("dark",sheet(x,d,.934,.066),sheet(x,d,.934,.112),.046,8)
            m.tube("brass",sheet(x,d,.934,.11),sheet(x,d,.934,.122),.021,6)
        # Vent mesh, canvas storm hood and its two fastened roll ends.
        u = -1.324*d
        m.block("dark",sheet(u,d,.376,.112),(.986,.58,.038),rot=(-d*62,0,0))
        for j in range(6):
            m.block("steel",sheet(u,d,.334+j*.017,.141),(.946,.018,.021),rot=(-d*62,0,0))
        m.block("olive",sheet(u,d,.337,.183),(1.104,.24,.057),rot=(-d*29,0,0))
        m.tube("canvas",sheet(u-.548,d,.422,.145),sheet(u+.548,d,.422,.145),.081)
        for k in SIDES:
            v = u+k*.353
            m.tube("dark",sheet(v-.03,d,.422,.145),sheet(v+.03,d,.422,.145),.088)
            m.beam("olive",sheet(v,d,.337,.184),sheet(v,d,.306,.063),.035)
        # Faded repair square with sewn corners and an offset patch.
        u = 1.411*d
        m.block("canvas",sheet(u,d,.647),(.867,.666,.036),rot=(-d*62,0,0))
        m.block("olive",sheet(u+.083,d,.652,.122),(.504,.36,.023),rot=(-d*62,0,0))
        for v in (-.366,.366):
            for t in (.597,.697):
                m.tube("brass",sheet(u+v,d,t,.094),sheet(u+v,d,t,.151),.028,6)
        # Rolled end flaps define the opening without touching the centre.
        for end in SIDES:
            x = end*3.321
            m.tube("olive",(x,d*2.058,.178),(x,d*1.069,2.587),.132)
            for t in (.18,.761):
                m.tube("dark",(x,d*(2.058-.989*t),.178+2.409*t),
                       (x,d*(2.029-.989*t),.25+2.409*t),.143)
            m.beam("face_steel",(x,d*2.049,.126),(end*3.16,d*2.407,.14),.076)
            m.beam("canvas",(x,d*1.056,2.582),(end*3.194,d*1.01,2.844),.088)
        m.block("olive",(-.873,d*1.43,.613),(.794,.839,.178),bevel=.045)
        for x in (-1.117,-.681):
            m.block("dark",(x,d*1.43,.698),(.073,.833,.036))
        m.beam("face_steel",(-3.291,d*.53,3.48),(-3.003,d*.642,3.49),.048)
    m.block("olive",(-3.316,0,3.421),(.078,1.232,.474))
    m.sign("paper","AID",(-3.371,0,3.424),.277,yaw=-90)

    # The two ropes on the apron side end inside the original exclusion
    # around the tent. The crosswalk and the folding lookout ramp stay free.
    m = city.model("ParkTie")
    for d in SIDES:
        for end in SIDES:
            x = 2.828*end
            anchor = (x,d*2.636,.244)
            m.tube("face_steel",(x-.07*end,d*2.527,.012),anchor,.039)
            m.block("rust",anchor,(.124,.118,.082))
            m.tube("brass",anchor,(x,d*2.525,.57),.024,6)
            m.tube("canvas",(x,d*2.525,.57),sheet(3.096*end,d,.296,.123),.019,6)
            m.beam("face_steel",(3.012*end,0,4.715),(3.007*end,d*2.395,.111),.084)
            m.tube("dark",sheet(3.012*end,d,.305,.003),sheet(3.096*end,d,.296,.163),.055)
        m.block("face_steel",(d*3.034,0,4.725),(.217,.293,.19))
        m.beam("face_steel",(d*3.045,-.867,3.094),(d*3.045,.867,3.094),.089)

    m = city.model("ParkShreds")
    # Detached corners droop inwards. Fold a continuous fabric panel on
    # each side of a rip rather than splitting it into straight slats.
    def remnant(d,mat,left,right,edge):
        n = len(edge)
        pts,faces = [],[]
        for j,f in enumerate((0,.237,.56,.82,1)):
            for i,length in enumerate(edge):
                x = left+(right-left)*i/(n-1)
                t = .005+f*length
                a = sin(7.2*x+d)*.093 + cos(3.5*x)*.112
                sag = .041+max(-.442*t,f*(a-.383*f*length))
                pts.append(sheet(x+.071*f*f*sin(5*x),d,t,sag))
                if i and j:
                    k = j*n+i
                    faces.append((k-n-1,k-n,k,k-1))
        count = len(pts)
        pts += [(x,y-d*.019,z-.009) for x,y,z in pts]
        faces += [tuple(k+count for k in reversed(face)) for face in faces]
        rim = list(range(n))+[j*n-1 for j in (2,3,4)]+list(range(5*n-1,4*n-1,-1))+[3*n,2*n,n]
        faces += [(a,a+count,b+count,b) for a,b in zip(rim,rim[1:]+rim[:1])]
        m.surface(mat,pts,faces if d>0 else [f[::-1] for f in faces])

    remnant(1,"canvas",-3.239,-.953,(.642,.626,.573,.614,.447,.518,.519,.448,.192,.352))
    remnant(1,"olive",-.932,-.314,(.288,.173,.239,.142))
    remnant(1,"canvas",-.256,2.917,(.117,.13,.034,.078,.064,.091,.068,.179,.112,.21,.159))
    remnant(-1,"olive",-3.21,-2.413,(.568,.487,.311,.492,.36))
    remnant(-1,"canvas",-2.371,.131,(.143,.116,.182,.092,.041,.097,.119,.088,.042))
    remnant(-1,"canvas",.18,3.16,(.089,.142,.124,.281,.148,.421,.359,.613,.621,.494,.69,.724))
    for d in SIDES:
        m.beam("olive",sheet(3.028,d,.01),sheet(3.028,d,.761),.127)

    m = city.model("ParkCrate")
    # Adjacent chests can rotate 13 degrees towards one another. Terminate
    # the cleats just outside the straps, leaving those corners clear.
    for d in SIDES:
        m.block("face_wood",(0,.622*d,.12),(1.859,.036,.171))
        m.block("face_wood",(0,.622*d,1.154),(1.859,.036,.173))
        m.block("face_wood",(1.213*d,0,.636),(.065,1.159,1.266))
        for j in SIDES:
            m.block("face_steel",(.812*j,.629*d,.647),(.102,.037,1.271))
        m.block("face_zinc",(.812*d,0,1.277),(.092,1.287,.039))
        m.block("dark",(1.261*d,0,.806),(.067,.696,.221))
        m.tube("face_zinc",(1.306*d,-.293,.807),(1.306*d,.293,.807),.043,6)
    m.block("paper",(0,-.637,.741),(.676,.044,.361))
    m.sign("ink","SUPPLY",(0,-.672,.748),.141)

    m = city.model("ParkRations")
    m.block("wood",(0,0,-.016),(2.146,1.087,.038))
    for i,mat in enumerate(("olive","canvas","oxblood")):
        x = (i-1)*.649
        m.block(mat,(x,0,.268),(.609,1.013,.537),bevel=.062)
        m.block("paper",(x,-.508,.27),(.231,.022,.177))
        for j in SIDES:
            m.block("dark",(x+.169*j,0,.269),(.049,1.037,.553))
        m.block("face_steel",(x,0,.602),(.326,.062,.05))
        for j in SIDES:
            m.block("face_steel",(x+.125*j,0,.569),(.064,.062,.102))


def _large(p):
    w,h = p.w,p.h
    park = {"Midtown":"ParkCentral","Brooklyn":"ParkProspect","Bronx":"ParkBronx"}[p.borough]
    cx,cy = -.21*w,-.19*h
    for i in (-1,0,1):
        for d in SIDES:
            u,v = cx+i*9.5,cy+d*4.75
            p.put("ParkTie",u,v,0,reach=91)
            p.put("ParkShreds" if i==1 and d==1 else "ParkCanvas",u,v,0,reach=89)
    for n,(u,v,z,yaw) in enumerate(p.crates):
        p.put("ParkCrate",u,v,z-.63,yaw,69)
        if n in (0,3,4,6):
            p.put("ParkRations",u,v,z+.668,yaw,68)
    # Find the largest unoccupied part of the original salt bed rather than
    # flattening a mound. The broken basin in Brooklyn is the smallest one.
    chosen = {"Midtown":(38,59,1),"Brooklyn":(39,9,.657),"Bronx":(16,31,.834)}
    x,y,k = chosen[p.borough]
    positions = [(x,y)]+[(i,j) for i in range(9,41) for j in range(9,int(h*.33))]
    for size in (k,.887*k,.78*k):
        if p.fit("ParkBasin",positions,4.32*size,4.32*size,reach=134,scale=size):
            break
    for d in SIDES:
        entrance = d*(h/2-2.682)
        for s in SIDES:
            p.fit("ParkPier",[(s*4.122,entrance)],.713,.713,90*(1+d),117)
            for i in range(4):
                p.fit("ParkPalisade",[(s*(6.123+2.407*i),entrance)],1.091,.143)
        # Columns frame the sightline to the old observation tower. Only
        # one park name panel is needed at the south walk.
        if d<0:
            p.fit(park,[(x,entrance+y) for x in (7.398,-7.398,11.118,-11.118)
                        for y in (1.321,-1.214,3.458)],1.777,.239,reach=102)

    for i in range(6):
        u = -.26*w+i*4
        p.put("ParkBroken" if i==2 else "ParkColumn",u,10,0,reach=107)
        if i in (0,3,4):
            p.put("ParkArch",u+2,10,0,reach=125)

    # Alternate cast lamps and small resting bays along the axial paths.
    # Keep every corner of the perimeter walk and every camp spur free.
    for d in SIDES:
        for s in SIDES:
            for j in range(round(h/42)):
                y = (7.44+20.397*j)*s
                p.fit("ParkLantern",[(d*3.522,y+s*t) for t in (0,2.34,-1.32)],
                      .418,.418,90*(-d),90)
                if not j%2:
                    p.fit("ParkSettee",[(d*3.294,y+s*t) for t in (3.884,6.378,9.992)],
                          .542,1.241,-90*d)
            for x in (14.212,36.295):
                p.fit("ParkLantern",[(s*(x+t),d*3.455) for t in (0,2.14,-2.41)],
                      .419,.419,90*(1-d),89)
            p.fit("ParkBubbler",[(s*(10.113+t),d*3.385) for t in (0,7.94,15.16)],
                  .56,.683,90*(1-d),57)
            for y in (10.29,h*.21,h*.311):
                p.fit("ParkLantern",[(d*(w*.382+2.257),s*(y+t)) for t in (0,1.62,4.63)],
                      .424,.437,-90*d,89)
            p.fit("ParkChess",[(s*x,d*(h*.36+2.996)) for x in (8.43,13.216,21.81,38.7)],
                  1.453,.783,reach=52)


def _small(p,i,j):
    seed = 31*i+13*j
    side = (-1,1)[seed%2]
    # Quieter parks retain a chess table. Others have a rusty hoop and
    # two short fence returns. Never move a tree to make a site fit.
    if seed%3==1:
        p.fit("ParkRim",[(x,10.699) for x in (8.131,11.611,5.714)],1.111,1.762,reach=77)
        for x in (4.251,11.963):
            p.fit("ParkPalisade",[(x,11.534)],1.025,.127)
    else:
        p.fit("ParkChess",[(x,y) for y in (10.912,11.774) for x in (5.262,9.631,13.393)],
              1.384,.743,reach=47)
    p.fit("ParkSettee",[(side*2.186,y) for y in (-6.782,-10.741,-4.122,7.313,10.164)],
          .519,1.246,-90*side,58)
    p.fit("ParkLantern",[(x,2.061*side) for x in (-6.128,8.538,-13.812,13.07)],
          .435,.432,90*(1-side))
    if seed%4:
        p.fit("ParkBubbler",[(x,-2.351) for x in (8.414,-7.367,13.214,-11.983)],
              .56,.663,180,48)


def build(city):
    _furnish(city)
    _entrance(city)
    _terrace(city)
    _court(city)
    _wall(city)
    _camp(city)
    cells,parcels = plan.lots()
    for (i,j),(cols,rows,kind) in sorted(parcels.items()):
        if kind!="park":
            continue
        p = _Plot(city,i,j,cols,rows,cells[i,j])
        _walls(p)
        # Register the old 8.07 m plaque and leave the lettering unobscured.
        p.put("ParkTablet",-.25*p.w,-.466*p.h-.587,.88,reach=66)
        if p.large:
            _large(p)
        else:
            _small(p,i,j)
