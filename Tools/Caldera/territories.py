"""Six public works around the three Caldera strongholds. Centimetres E/N/Z.

The floor datum and the unobstructed central bay are the gameplay contract.
The lectern, rotating emblem and local lights are placed at runtime.
"""
from math import cos, degrees, hypot, pi, sin, tau
from random import Random

from station_geometry import Station
from sanctum import arc, solid
import rim


# Title, floor centre, outward sign on north axis, ramp run from centre, terrain at toe.
SITES = (
    # Matching gatehouses sit behind the two sluices on the quarantine terrace.
    ("潮汐净水院", -14400, 19000, 1240, -1, 1000, 1180),
    ("回声钟楼", -10600, 19000, 1240, -1, 1000, 1180),
    # The two southern entrances flank the meridian of the Lens (E 91 m).
    ("折光仪室", 12500, 18100, 1750, -1, 1000, 1473),
    ("星潮哨台", 5700, 18100, 580, -1, 1000, 520),
    # Preserve the north approach and step down the ridge across the furnace.
    ("淬火锻坊", -17700, -15800, 2490, 1, 1000, 2359),
    ("灰烬风箱塔", -11300, -13200, 970, 1, 1400, 399),
)
SECTORS = ("TerritorySanctum","TerritoryLens","TerritoryForge")


def radial(r,a,z):
    return r*cos(a),r*sin(a),z


class Building(Station):
    """Local positive Y always faces the exterior. Rotate 180 degrees at the first hall."""
    def __init__(self, district, index):
        super().__init__()
        self.district = district
        self.id = index
        self.label,self.e,self.n,self.z,self.side,self.end,self.low = SITES[index]
        self.g = SECTORS[index//2]
        self.metal = ("patina","steel","patina","patina","rust","rust")[index]
        self.lamp = "fault_cyan" if index in (0,2,3) else "fault_amber"
        self.rng = Random(5210+index)

    def world(self,x,y,z):
        return self.e+self.side*x,self.n+self.side*y,self.z+z

    def ground(self,x,y):
        u,v,_=self.world(x,y,0)
        return self.district.survey.ground(u,v)-self.z

    def prism(self,group,mat,verts,faces):
        x,y,z=zip(*verts)
        if max(z)>2 and min(z)<465 and min(x)<100 and max(x)>-100 and min(y)<100 and max(y)>-100:
            raise ValueError((self.label,mat,"occupied lectern"))
        if max(z)>2 and min(z)<240 and min(x)<106 and max(x)>-106 and max(y)>95:
            raise ValueError((self.label,mat,"blocked approach"))
        self.district.prism(self.g,mat,[self.world(*p) for p in verts],faces)

    def block(self,m,p,size,b=0,rot=(0,0,0)):
        self.box("",m,p,size,b,rot)

    def bar(self,m,a,b,w,d=None):
        self.beam("",m,a,b,w,d)

    def pipe(self,m,a,b,r,n=10):
        self.cyl("",m,a,b,r,n)

    def lead(self,m,a,b,sag,w=5):
        p=a
        for i in range(1,11):
            t=i/10
            x,y,z=(u+t*(v-u) for u,v in zip(a,b))
            q=x,y,z-sag*4*t*(1-t)
            self.bar(m,p,q,w)
            p=q

    def lathe(self,x,y,start,r,profile,n=16):
        for end,R,m in profile:
            solid(self,"",m,*[[(x+rad*cos(tau*i/n),y+rad*sin(tau*i/n),z)
                               for i in range(n)] for z,rad in ((start,r),(end,R))])
            start,r=end,R

    def band(self,m,z,r,w,h,count=36):
        arc(self,"",m,(0,0,z),r,r+w,h,count=count,floor=True)

    def wheel(self,x,y,z,r,light=True,teeth=10):
        for i,w,d,m in ((1,.11,.21,"brass"),(.79,.05,.1,self.lamp if light else "dark")):
            arc(self,"",m,(x,y,z),i*r,(i+w)*r,r*d,count=32)
        for k in range(teeth):
            t=tau*k/teeth
            self.bar("brass",(x+.22*r*cos(t),y,z+.22*r*sin(t)),
                     (x+r*cos(t+.28),y,z+r*sin(t+.28)),r*.082)
        for mat,rad,d in (("dark",.29,.21),("brass",.21,.26),(self.lamp if light else "dark",.12,.29)):
            self.pipe(mat,(x,y-d*r,z),(x,y+d*r,z),r*rad,12)


def approach(s):
    # Lock the walkable gradient to the sampled terrain, including the first
    # and last metre. Keep the centreline clear through the open portico.
    run=s.end-457
    dz=s.low-s.z
    count=max(3,round(run/157))
    def p(x,t,h=0):
        return x,457+run*t,dz*t+h
    def panel(x,u,h,thick,m):
        solid(s,"",m,*[[p(x,t,h),p(u,t,h),p(u,t,h-thick),p(x,t,h-thick)] for t in (0,1)])
    panel(-180,180,-.6,69,"basalt")
    panel(-130,130,0,6,"shop_floor" if s.id<4 else "steel")
    for j in (-1,1):
        panel(j*142,j*178,12,16,s.metal)
        panel(j*145,j*150,13,6,"brass")
        s.bar("dark",p(j*170,0,-66),p(j*170,1,-66),24)
        for i in range(1,count+1):
            t=i/count
            x,y,z=p(j*166,t,0)
            s.block("dark",(x,y,z+47),(27,27,105),3)
            s.block("brass",(x,y,z+91),(33,33,21),2)
            s.block(s.lamp,(x,y,z+103),(22,22,6),1)
            if i<count:
                s.bar("rust",p(j*167,t,77),p(j*167,t+1/count,77),9)
                s.lead("dark",p(j*165,t,51),p(j*165,t+1/count,51),23,3)
            bottom=min(z-88,s.ground(x,y)-76)
            s.block("basalt",(x,y,(z+bottom)/2),(58,54,z-bottom))
        for i in range(count*4):
            t=(i+.3)/(count*4)
            s.bar("brass",p(j*114,t,.45),p(j*136,t+9/run,.45),4,.72)
    for i in range(1,count):
        s.bar("dark",p(-137,i/count,.31),p(137,i/count,.31),6,.7)
    if abs(s.ground(0,s.end)-dz)>6 or abs(dz/run)>.65:
        raise ValueError((s.label,"ramp datum",dz,run))


def platform(s):
    bottom=min(s.ground(x,y) for x in range(-600,601,150) for y in range(-450,451,150))-128
    s.block("basalt",(0,0,(bottom-9)/2),(1134,912,-9-bottom),4)
    s.block("dark",(0,0,-9),(1156,920,17))
    for i in range(-4,5):
        s.block("shop_floor",(124*i,0,-3.6),(123,916,7.2),.9)
    # Inlaid socket. Silent rings so active targets can be read above them.
    for r,w,m in ((79,12,"brass"),(92,30,"dark"),(126,5,"brass"),(164,4,s.metal)):
        s.band(m,.26,r,w,.62)
    for i in range(24):
        a=i*tau/24
        s.block("brass",radial(108,a,.66),(24 if i%3==0 else 13,5,.64),0,(0,0,degrees(a)))
    for j in (-1,1):
        s.block("brass",(j*147,303,.24),(5,291,.56))
        for i in range(5):
            s.block(s.lamp,(j*158,194+i*52,.45),(4,21,.98))
        for y in (-373,0,373):
            x=493*j
            foot=s.ground(x,y)-265
            s.lathe(x,y,min(foot,-120),123,[(-47,105,"basalt"),(-24,111,"brass"),(44,91,"basalt"),
                    (88,76,"ceramic"),(483,63,"basalt"),(515,93,"brass"),(575,99,"ceramic")],8)
            for h in (123,420):
                s.pipe(s.metal,(x,y,h),(x,y,h+21),77,8)
            for k in (-1,1):
                s.pipe("brass",(x,y+53*k,76),(x,y+53*k,519),13,8)
            s.bar("ceramic",(x,y,357),(x*.59,y,551),68,38)
            s.bar("brass",(x,y,324),(x*.58,y,528),23)
        s.block("dark",(j*557,0,25),(31,888,52),2)
        s.bar("brass",(j*544,-431,495),(j*544,433,495),23)
    approach(s)


def portal(s,j):
    """Same structural opening, six different fittings recovered from the original plant."""
    x=j*327
    if s.id==0:
        # The second shallow, graduated line records the last water level.
        s.block("dark",(x,461,245),(119,36,356),5)
        for i in (-1,1):
            u=x+32*i
            s.pipe("patina",(u,494,55),(u,494,428),22,14)
            for h in (65,123,353,411):
                s.pipe("brass",(u,494,h),(u,494,h+10),27,14)
            s.pipe("fault_cyan",(u,516,139),(u,516,195+51*(i==j)),4,8)
        s.wheel(x,527,317,68,False,7)
        for i in range(13):
            s.block("brass",(x+54*j,521,138+i*15),(20 if i%4==0 else 8,6,3))
    elif s.id==1:
        # A stepped bank of organ pipes, resonant chamber, paired chain weights.
        for i in range(5):
            u=j*(247+40*i)
            h=425-32*i
            s.pipe("brass",(u,469,69),(u,469,h),18,10)
            s.pipe("dark",(u,469,h),(u,469,h+28),21,10)
            s.pipe("fault_amber",(u,469,h+20),(u,469,h+24),22,10)
            s.block("dark",(u,487,h-33),(18,7,32),1)
        s.bar("steel",(j*492,446,457),(j*202,604,510),23,32)
        s.pipe("dark",(j*296,553,239),(j*296,553,494),5,7)
        s.lathe(j*296,553,174,17,[(185,24,"brass"),(227,19,"steel"),(243,9,"brass")],10)
    elif s.id==2:
        # Side gimbals and an oblique, broken sun visor.
        s.block("dark",(x,458,256),(151,40,151),5,(0,45,0))
        s.wheel(x,496,256,106,True,12)
        s.pipe("patina",(x,508,256),(x,557,256),48,20)
        s.pipe(s.lamp,(x,558,256),(x,561,256),32,20)
        for k in range(3):
            s.bar("brass",(j*(191+108*k),449,553),(j*(148+111*k),680,456),14)
        for k in range(4):
            if k==1 and j>0:continue
            s.block("patina",(j*(72+133*k),559,520),(127,263,18),4,(-21,0,0))
    elif s.id==3:
        # Rangefinder fins repeat the slant of the roof aerials.
        for i in range(4):
            a=(j*(265+i*35),477+i*8,57)
            b=(j*(328+i*68),477+i*8,431+44*i)
            s.bar("patina",a,b,29,53)
            s.bar("fault_cyan",(a[0],a[1]+28,a[2]),(b[0],b[1]+28,b[2]),6)
        for k in (93,337):
            s.bar("brass",(j*196,546,k),(j*(439+k*.18),546,k),13,18)
    elif s.id==4:
        # Hot refractory aperture, thick cheek blocks and a soot-black smoke hood.
        s.block("dark",(x,472,216),(195,76,290),7)
        for i in range(8):
            s.block("fault_amber",(x,514,121+26*i),(127,7,9),1)
            s.block("rust",(x,527,134+26*i),(163,37,17),2,(14,0,0))
        for k in (-1,1):
            for i in range(5):
                s.block("basalt",(x+90*k,514,113+52*i),(32,76,49),3)
        s.block("dark",(x,508,410),(236,121,99),7,(-22,0,0))
        s.bar("rust",(j*483,450,47),(j*218,482,533),53,52)
    else:
        # Twin air intakes protected by bolt-on radial grilles.
        for h in (154,364):
            s.pipe("dark",(x,440,h),(x,517,h),103,16)
            s.wheel(x,525,h,93,False,8)
            for i in range(-2,3):
                s.block("steel",(x,555,h+i*24),(150-10*abs(i),11,7),1)
        s.pipe("rust",(j*483,475,73),(j*483,475,596),34,12)
        for h in (99,204,431,524):
            s.pipe("brass",(j*483,475,h),(j*483,475,h+17),42,12)


def service_bay(s):
    # Tall clerestory openings over sheltered service aisles.
    for j in (-1,1):
        for k in (-1,1):
            y=188*k
            x=j*523
            s.block("basalt",(x,y,74),(48,300,143),3)
            s.block("ceramic",(x,y,148),(63,319,19),2)
            s.block(s.metal,(x,y,474),(54,328,107),2)
            for i in range(-2,3):
                s.block("brass",(x,y+52*i,303),(17,11,308))
            s.bar("dark",(x,y-134,153),(x,y+134,423),21)
            if k!=j:
                s.bar("dark",(x,y+134,153),(x,y-134,423),16)
        x=392*j
        s.block("dark",(x,-186,88),(104,236,173),4)
        s.block(s.metal,(x,-186,177),(121,249,21),3)
        for i in range(7):
            s.block("brass",(x-54*j,-186,21+i*21),(9,199,5))
            s.block(s.lamp,(x-60*j,-100,21+i*21),(4,13,4))
        s.pipe("rust",(x,152,34),(x,152,305),62,14)
        for h in (33,96,260,307):
            s.pipe("brass",(x,152,h),(x,152,h+11),68,14)
        s.pipe(s.metal,(x,152,311),(x,152,427),21,12)
        s.pipe(s.metal,(x,-365,408),(x,173,408),28,12)
        for y in range(-326,162,94):
            s.pipe("brass",(x,y,408),(x,y+9,408),36,12)
        s.lead("dark",(x,-230,185),(x*.97,140,259),92,8)
        s.lead("brass",(x,-292,401),(x,106,409),54,5)
        # A thick, bevelled portal with a line of latch teeth down each jamb.
        s.block("ceramic",(j*321,412,259),(266,59,518),6)
        s.block("dark",(j*192,411,223),(39,81,446),4)
        s.block("brass",(j*194,459,201),(17,19,395),2)
        for h in range(45,345,50):
            s.block("rust",(j*197,468,h),(43,18,24),2)
            s.pipe("brass",(j*197,473,h),(j*197,487,h),8,6)
        portal(s,j)
        s.bar("basalt",(j*179,420,336),(j*57,420,508),61,38)
        s.bar("brass",(j*179,456,336),(j*57,456,508),15)
        s.block("basalt",(j*351,-404,278),(209,63,556),4)
        s.pipe(s.metal,(j*242,-369,31),(j*242,-369,454),27,10)
        for h in (68,357):
            s.pipe("brass",(j*242,-369,h),(j*242,-369,h+14),34,10)
        s.lead("dark",(j*465,-325,486),(j*202,-331,438),78)
    s.block("basalt",(0,409,508),(397,67,113),3)
    s.block("dark",(0,-414,276),(524,53,551),4)
    s.wheel(0,-360,245,183,True,8+s.id)
    s.wheel(0,460,514,61,True,6)
    s.block("basalt",(0,0,573),(1168,928,67),5)
    s.block("brass",(0,0,611),(1191,940,15))
    for j in (-1,1):
        s.block(s.metal,(0,j*450,644),(1217,61,77),3)
        s.bar("rust",(j*571,-450,640),(j*571,450,640),74)
        s.pipe("brass",(j*207,-419,520),(j*207,382,520),19)
        for y in (-286,0,286):
            s.block("dark",(j*205,y,523),(73,49,32),3)
            s.block(s.lamp,(j*205,y,503),(63,31,9),2)
    arc(s,"","brass",(0,0,517),184,210,29,count=36,floor=True)
    arc(s,"",s.lamp,(0,0,504),166,176,14,count=36,floor=True)


def cistern(s):
    # Two sediment drums, with a large water-wheel and a return siphon.
    for sign in (-1,1):
        x=sign*336
        top=1720+sign*176
        s.lathe(x,-57,617,197,[(890,137,"basalt"),(1050,222,"ceramic"),(1090,237,"brass"),
                (top,228,"patina"),(top+47,231,"rust"),(top+172,88,"patina"),(top+201,98,"brass"),
                (top+249,63,"dark")],20)
        for i in range(10):
            a=tau*i/10
            u,v=x+223*cos(a),-57+223*sin(a)
            s.pipe("dark",(u,v,1080),(u,v,top+36),16,8)
            if i%2:
                s.pipe("brass",(u,v,630),(u,v,1079),26)
        for h in range(1150,top,153):
            s.pipe("brass",(x,-57,h),(x,-57,h+27),244,20)
        s.pipe("rust",(x,196,636),(x,196,top-62),37)
        s.pipe("patina",(x,196,top-69),(x,111,top-69),36)
        for h in range(694,top-63,157):
            s.pipe("brass",(x,196,h),(x,196,h+23),48)
        s.lead("dark",(x,-57,top+216),(0,328,1241),183,10)
        s.bar("ceramic",(sign*177,316,619),(0,316,981),72)
    s.wheel(0,339,1001,304,True,16)
    for i in range(16):
        a=i*tau/16
        s.block("patina",(294*cos(a),337,1001+294*sin(a)),(68,114,34),0,(0,-degrees(a),0))
    for y,h in ((-218,1198),(-122,1415)):
        s.pipe("dark",(-369,y,h),(369,y,h),51,12)
        for x in range(-175,177,70):
            s.pipe("brass",(x,y,h),(x+18,y,h),59,12)


def belfry(s):
    for j in (-1,1):
        for k in (-1,1):
            x,y=j*291,k*251
            s.lathe(x,y,615,136,[(797,93,"ceramic"),(1433,71,"basalt"),(1480,88,"brass"),
                     (1760,62,"ceramic"),(2120,4,"steel")],8)
            s.bar("ceramic",(x,y,1280),(0,y,1662),89,61)
            s.bar("brass",(x,k*297,1190),(0,k*297,1628),27)
            s.bar("ceramic",(x,y,1181),(x,0,1534),66)
            s.bar("basalt",(j*578,k*352,616),(x,y,1076),76)
        s.lead("dark",(j*285,304,1380),(j*100,323,678),122,10)
    s.lathe(0,0,1587,391,[(1658,476,"basalt"),(1699,441,"brass"),(1836,311,"ceramic"),
                            (2310,74,"steel"),(2378,43,"brass"),(2601,4,"brass")],8)
    s.lathe(0,0,828,218,[(864,224,"brass"),(914,163,"rust"),(1114,109,"brass"),
                         (1208,71,"rust"),(1233,21,"brass"),(1560,13,"dark")],24)
    s.pipe("brass",(0,0,1490),(0,0,1666),55)
    s.pipe("dark",(0,0,790),(0,0,852),13)
    s.pipe("fault_amber",(0,0,773),(0,0,799),42)
    for h in (980,1015):
        s.pipe("fault_amber",(0,0,h),(0,0,h+9),164,24)
    for i in range(8):
        a=tau*i/8
        s.bar("brass",radial(329,a,1825),radial(27,a,2410),21)
        if i%2:
            s.pipe("brass",radial(403,a,697),radial(403,a,805),14)


def spectrograph(s):
    s.lathe(0,0,616,376,[(753,319,"basalt"),(810,344,"brass"),(857,326,"patina")],24)
    for i in range(12):
        a=tau*i/12
        if i not in (2,3,4):
            s.bar("ceramic",radial(344,a,791),radial(265,a,1266),41)
        s.bar("brass",radial(537,a,636),radial(321,a,805),29)
    for j in (-1,1):
        s.lathe(358*j,0,622,135,[(867,112,"ceramic"),(1250,98,"basalt"),(1324,125,"brass"),
                                 (1380,86,"patina")],10)
        s.pipe("brass",(j*90,0,1283),(j*513,0,1283),78)
        s.pipe(s.lamp,(j*508,0,1283),(j*534,0,1283),45)
    # A canted mirror made of nested paraboloid facets. A detached mirror
    # tile exposes the back truss. Feed tripod converges on a cut crystal.
    def p(i,r,d=0):
        a=i*tau/22
        u,v=r*cos(a),r*sin(a)
        w=r*r/1310+d
        return u,v*.534+w*.845,1310-v*.845+w*.534
    for i in range(22):
        for j in range(4):
            if (i,j) in ((10,3),(11,3),(18,2)):
                continue
            r=64+j*118
            solid(s,"","patina" if j%2==0 else "steel",
                  *[[p(i+.02,r,d),p(i+.98,r,d),p(i+.98,r+114,d),p(i+.02,r+114,d)] for d in (-19,0)])
        s.bar("brass",p(i,69),p(i,532),13)
        s.bar("ceramic",p(i,542),p(i+1,542),37)
        if i%2==0:
            s.bar("dark",p(i,531,-32),p(i+1,193,-119),26)
    for i in (0,7,15):
        s.bar("brass",p(i,515),p(0,0,615),16)
    s.pipe("dark",p(0,0,501),p(0,0,642),74,12)
    s.pipe("fault_cyan",p(0,0,639),p(0,0,682),52,16)


def skywatch(s):
    s.lathe(0,0,617,332,[(722,349,"brass"),(1020,153,"patina"),(1167,118,"basalt"),
            (1324,171,"ceramic"),(1498,137,"patina"),(1740,62,"brass"),(2324,9,"brass")],12)
    for i in range(3):
        s.band("brass",1490+i*123,170+i*43,24,34)
        s.band(s.lamp,1507+i*123,166+i*43,11,12)
    for i in range(6):
        a=i*tau/6
        s.bar("brass",radial(91,a,1400),radial(282,a,1814),19)
        s.bar("ceramic",radial(385,a,624),radial(168,a,1108),46)
    for j in (-1,1):
        # A feathered rangefinder echoes the mother ray's split wings.
        for k in range(6):
            x=j*(199+82*k)
            end=1230+133*k-(358 if j<0 and k==5 else 0)
            y=-83+23*k
            low=793+42*k
            s.lathe(x,y,low,24,[(low+119,65,"brass"),(end-39,32,"patina"),(end,35,"brass"),
                                 (end+139,2,"ceramic")],6)
            s.pipe(s.lamp,(x,y+41,low+118),(x,y+24,end-73),9)
            s.bar("dark",(0,0,low+53),(x,y,low+122),52)
        s.lead("brass",(0,0,2190),(498*j,22,1710),222,9)
        s.lead("dark",(j*178,67,1337),(j*317,241,627),144,8)
    s.wheel(0,193,1127,228,True,14)


def smithy(s):
    for i,x in enumerate((-343,0,343)):
        h=(1778,2251,1522)[i]
        y=(-67,-197,76)[i]
        s.lathe(x,y,616,192,[(872,144,"basalt"),(932,181,"brass"),(1115,144,"rust"),
                              (h-185,95,"basalt"),(h-139,125,"rust"),(h-55,100,"dark"),
                              (h-34,84,"brass"),(h,71,"fault_amber")],14)
        for j in range(8):
            a=j*tau/8
            u,v=cos(a),sin(a)
            s.bar("brass",(x+146*u,y+146*v,929),(x+96*u,y+96*v,h-139),19)
            s.bar("rust",(x+103*u,y+103*v,h-129),(x+157*u,y+157*v,h+73+53*cos(2*a)),27)
        for z in range(1098,h-185,184):
            r=148-46*(z-1098)/(h-1200)
            s.pipe("brass",(x,y,z),(x,y,z+22),r+11,16)
            s.pipe("fault_amber",(x,y,z-12),(x,y,z),r+3,16)
    for k in (-1,1):
        s.bar("rust",(k*338,0,1230),(0,-197,1524),61)
        s.lead("dark",(k*344,28,1442),(0,-197,1856),451,14)
        for j in range(4):
            x=k*(121+76*j)
            s.pipe("rust",(x,284,638),(x,284,1154-78*j),34)
            s.pipe("brass",(x,284,1126-78*j),(x,-2,1126-78*j),37)
    s.wheel(0,369,868,166,True,13)


def bellows(s):
    # A staggered heat recuperator with staggered vanes and twin impellers.
    for j in (-1,1):
        x=j*289
        for k in (-1,1):
            s.bar("dark",(j*518,k*362,623),(x,k*313,1406),71)
            s.bar("ceramic",(j*123,k*359,623),(x,k*313,936),48)
            s.pipe("dark",(x,0,1064),(x,k*369,1064),81)
            s.wheel(x,k*323,1064,244,True,15)
        for i in range(15):
            a=tau*i/15
            s.bar("rust",(x+197*cos(a),-289,1064+197*sin(a)),(x+197*cos(a+.42),289,1064+197*sin(a+.42)),46)
        s.block("basalt",(x,0,1390),(462,783,76),7)
        for i in range(7):
            h=1451+i*64
            s.block("rust",(x,0,h),(411-i*22,544-i*22,24),0,(0,0,4*j*i))
            s.block("dark",(x,0,h+26),(270-i*17,433-i*21,31))
        s.lathe(x,0,1835,91,[(1956,132,"brass"),(2089,75,"basalt"),(2115,81,"fault_amber")],10)
    s.lead("dark",(-291,0,2040),(289,0,2040),207,13)
    for x in (-64,64):
        s.pipe("brass",(x,0,627),(x,0,1534),35,12)
        s.pipe("dark",(x,0,1500),(x*4,0,1500),47,12)


def instruments(s):
    """Room-specific work behind the altar. Preserve a clear loop around it."""
    for j in (-1,1):
        x=j*277
        s.block("dark",(x,-313,78),(105,123,149),4)
        s.block("brass",(x,-313,157),(124,123,12),2)
        if s.id==0:
            s.pipe("patina",(x,-313,166),(x,-313,365),53,18)
            for h in (178,310,363):
                s.pipe("brass",(x,-313,h),(x,-313,h+13),58,18)
            s.wheel(x,-240,258,37,False,6)
            s.pipe("rust",(x,-313,222),(x,-262,222),12)
            s.pipe("fault_cyan",(x,-257,181),(x,-257,299),6)
        elif s.id==1:
            for i in range(5):
                u=x+20*(i-2)
                h=241+29*i
                s.pipe("brass",(u,-316,162),(u,-316,h),8)
                s.pipe("fault_amber",(u,-316,h),(u,-316,h+5),9)
                s.pipe("dark",(u,-316,h+5),(u,-316,h+28),9)
            s.lead("rust",(x,-330,204),(j*118,-280,491),131,4)
        elif s.id==2:
            s.pipe("brass",(x,-313,165),(x,-313,242),21)
            s.wheel(x,-313,313,72,True,7)
            s.pipe("dark",(x,-312,313),(x,-197,313),32,18)
            s.pipe("fault_cyan",(x,-196,313),(x,-185,313),26,18)
        elif s.id==3:
            s.pipe("dark",(x,-315,160),(x,-315,334),13)
            for i in range(4):
                a=i*.58
                s.bar("brass",(x-67*cos(a),-315-67*sin(a),301+18*i),
                      (x+67*cos(a),-315+67*sin(a),301+18*i),10)
            s.pipe("fault_cyan",(x,-315,203),(x,-315,286),21)
        elif s.id==4:
            s.lathe(x,-318,160,52,[(252,64,"rust"),(317,49,"basalt"),(329,56,"brass"),
                                   (341,41,"fault_amber"),(401,23,"dark")],10)
            for i in range(4):
                s.block("fault_amber",(x,-257,183+16*i),(62,8,7))
            s.pipe("rust",(x,-318,376),(x,-318,506),33)
        else:
            for i in range(8):
                s.block("rust",(x,-297,178+19*i),(111,86,11),0,(0,0,i*3))
                s.block("dark",(x,-297,188+19*i),(84,65,11))
            s.pipe("brass",(x,-303,317),(x,-303,398),31)
            s.pipe("rust",(x,-303,398),(j*390,-303,398),27)
        for i in range(3):
            s.block(s.metal,(x,-245,43+i*37),(92,9,27),2)
            s.block("brass",(x,-237,45+i*37),(34,8,6))
        # Six unique geometric door insignia, visible with or without power.
        for i in range(1+s.id%3):
            s.block("brass",(j*(101+31*i),453,516),(18,26,38+14*i),2)
        for i in range(7):
            s.pipe("brass",(j*335,466,83+i*54),(j*335,482,83+i*54),6,6)
        s.lead("dark",(j*407,472,661),(j*132,476,565),74)


def build():
    district=Station()
    district.survey=rim.Survey()
    reserved=list(rim.keepouts())
    district.stations=[]
    for i,roof in enumerate((cistern,belfry,spectrograph,skywatch,smithy,bellows)):
        s=Building(district,i)
        for x,y,r,label in reserved:
            if max(abs(x*100-s.e),abs(y*100-s.n)) < 100*r+830:
                raise ValueError((s.label,"reserve",label))
        if next(district.survey.obstacles(s.e,s.n,650),None) is not None:
            raise ValueError((s.label,"existing structure"))
        for v in range(500,s.end+1,25):
            x,y,_=s.world(0,v,0)
            if next(district.survey.obstacles(x,y,128),None) is not None:
                raise ValueError((s.label,"existing obstruction on ramp",v))
        platform(s)
        service_bay(s)
        instruments(s)
        roof(s)
        district.stations.append(dict(name=s.label,mesh=s.g,desk=s.world(0,0,0),
                                     player=s.world(0,190,0),toe=s.world(0,s.end,s.low-s.z),
                                     yaw=-90*s.side))
    return district
