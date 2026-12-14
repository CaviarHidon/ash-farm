"""Ruins of the orbital lift. District dimensions are centimetres above the salt plain."""
from math import cos, hypot, sin, tau
from random import Random

from station_geometry import add, mul, sub


X, Y = -16200, 19600


class _District:
    """Keep the district axes parallel to the common origin of the basin FBX."""
    def __init__(self,s,z):
        self.origin = (X,Y,z)
        self.s = s

    def block(self,mat,p,size,rot=(0,0,0),bevel=0):
        self.s.box("Starport",mat,add(self.origin,p),size,bevel,rot)

    def beam(self,mat,a,b,width,depth=None):
        self.s.beam("Starport",mat,add(self.origin,a),add(self.origin,b),width,depth)

    def tube(self,mat,a,b,radius,sides=8):
        self.s.cyl("Starport",mat,add(self.origin,a),add(self.origin,b),radius,sides)

    def surface(self,mat,verts,faces):
        self.s.prism("Starport",mat,[add(self.origin,p) for p in verts],faces)

    def sign(self,mat,text,p,height,face="front"):
        self.s.text("Starport",mat,text,add(self.origin,p),height,face)


def _slab(d,mat,x,y,z,w,h,dz,inset=0):
    # Chamfered, battered edges on the concrete caissons and floor plates.
    verts=[]
    for dw,t in ((0,z),(inset,z+dz)):
        a,b=w*.5-dw,h*.5-dw
        c=min(a,b)*.29
        verts.extend((x+u,y+v,t) for u,v in ((c-a,-b),(a-c,-b),(a,c-b),(a,b-c),
                                             (a-c,b),(c-a,b),(-a,b-c),(-a,c-b)))
    d.surface(mat,verts,[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
              +[tuple(reversed(range(8))),tuple(range(8,16))])


def _line(d,mat,pt,delta,drop,count,r):
    def at(i):
        u=i/count
        x,y,z=add(pt,mul(delta,u))
        return x,y,z-4*u*(1-u)*drop
    for j in range(count):
        d.beam(mat,at(j),at(j+1),r)


def _tower(d,rng,x,y,w,h,floors,frame,clad,drift):
    # A surviving service core inside hollow floor plates. Stripped upper
    # storeys expose the diagonals, columns and broken edges from all sides.
    step=425
    def datum(i):
        return x+drift*i/floors, y, 658+step*i
    _slab(d,"concrete_dark",x,y,-52,w+135,h+130,583,70)
    _slab(d,"shale",x,y,531,w+84,h+54,127)
    core=rng.choice(("eclipse","dark","concrete_dark"))
    a,b=datum(0),datum(floors-.2)
    d.beam(core,a,b,w*.44,h*.53)
    for i in range(floors):
        u,v,z=datum(i)
        xx,yy,zz=datum(i+1)
        broken=i>=floors-frame
        colour=clad if i%4==1 else "concrete_dark"
        _slab(d,colour,u,v,z,w,h,63)
        if not broken:
            _slab(d,"eclipse" if i%3 else "dark",(u+xx)/2,v,z+63,w-142,h-135,362)
            # Panels occur in banks, leaving open shadow reveals and missing panes.
            for sign in (-1,1):
                px=(u+xx)/2+sign*w*.18
                if rng.random()>.20:
                    d.block(clad,(px,v-h/2+50,z+149),(w*.321,73,149))
                if rng.random()>.65:
                    light=rng.choice(("blue","jade","amber_arc","aether","blue"))
                    d.block(light,(px,v-h/2+59,z+288),(w*.202,38,rng.uniform(10,32)))
                if rng.random()>.23:
                    d.block(clad,(u+sign*(w/2-52),y,z+147),(81,h*.63,152))
        for sx in (-1,1):
            for sy in (-1,1):
                p=(u+w*.346*sx,v+h*.417*sy,z+32)
                q=(xx+w*.346*sx,yy+h*.417*sy,zz+32)
                if broken and i==floors-1:
                    q=add(p,mul(sub(q,p),rng.uniform(.28,1.3)))
                d.beam("steel" if broken else clad,p,q,61 if broken else 85)
            if broken:
                if i%2:
                    d.beam("rust",(u+sx*w*.345,v-h*.38,z+42),
                           (xx+sx*w*.345,yy+h*.38,zz),28)
                elif i+1<floors:
                    d.beam("steel",(u-w*.345,v+sx*h*.405,z+54),
                           (xx+w*.345,yy+sx*h*.405,zz),31)
            elif i%3==1:
                d.block("zinc",(u+sx*(w/2-31),v,z+296),(43,.51*h,34))
    # Secondary exoskeleton, carrying the vertical tram guide rails.
    for sign in (-1,1):
        start=(x+sign*w*.25,y-h*.5-34,521)
        end=add(start,(drift*(floors-frame)/floors,0,(floors-frame)*step+111))
        d.beam(clad,start,end,99,137)
        if sign<0:
            d.beam("eclipse",add(start,(0,-64,24)),add(end,(0,-64,-54)),58,40)
            a=add(start,(0,-90,40))
            d.beam("aether" if clad=="ceramic" else "amber_arc",a,
                   add(a,mul(sub(end,start),.52)),19,19)
        else:
            d.beam("steel",(x+sign*w*.42,y-h*.5-99,99),
                   add(start,(0,0,861)),114)
    top=datum(floors-1)
    if frame<3:
        _slab(d,"dark",*top,w*.63,h*.67,446,84)
        for k in range(3):
            foot=add(top,((k-1)*w*.16,0,395))
            head=add(foot,(0,0,rng.uniform(339,987)))
            d.tube("steel",foot,head,20)
            d.tube("amber_arc",head,add(head,(0,0,36)),23)


def _terminal(d,rng):
    # Two unmatched shafts flank the remains of the magnetic lift. Its crown
    # and the oval launch aperture are visible even from below the viaduct.
    for side in (-1,1):
        _tower(d,rng,side*1150,5090,1220,1030,23 if side==-1 else 19,
               2 if side==-1 else 4,"ceramic" if side<0 else "painted",side*147)
        _slab(d,"eclipse",side*665,4810,-22,581,615,966,63)
        d.beam("rust",(side*695,4680,892),(side*951,4290,1876),175,201)
    for z in (1230,4650,7340):
        d.block("concrete_dark",(0,4780,z),(2120,552,192))
        d.block("brass",(0,4497,z-35),(1850,34,56))
        d.block("eclipse",(0,4680,z+177),(1730,347,163))
        for i in range(-3,4):
            d.beam("steel",(i*212-114,4500,z+97),(i*212+97,4500,z+254),36)
    for side in (-1,1):
        d.beam("steel",(side*930,4310,3370),(side*1224,4597,5220),110)
        d.beam("brass",(side*408,4310,4063),(side*882,4710,4590),78)
        d.beam("steel",(side*984,4350,2780),(side*810,4560,1255),98)
    for radius,y,mat,thickness in ((1220,4310,"eclipse",149),(1137,4229,"brass",72),
                                   (1069,4250,"ceramic",42),(895,4280,"jade",118)):
        def point(i,r=radius):
            a=tau*i/48
            return r*cos(a),y,3010+r*sin(a)
        for i in range(48):
            if (radius==895 and i in range(21,34)) or (radius==1069 and i in range(2,8)):
                continue
            d.beam(mat,point(i),point(i+1),thickness,thickness*1.25)
            if radius==1220 and not i%3:
                d.beam("steel",point(i,1014),point(i,1350),80,79)
            if radius==1137 and i%6!=0:
                d.beam("amber_arc",point(i,1083),point(i+1,1083),19)
    for side in (-1,1):
        d.block("dark",(side*720,4480,808),(571,124,262))
        for dz in range(-89,90,36):
            d.block("steel",(side*720,4405,808+dz),(519,38,11),rot=(16,0,0))
    d.block("ink",(0,4471,1226),(1364,76,231),bevel=14)
    d.sign("ceramic","ORBITAL   /   07",(0,4427,1230),109)
    # The splintered counterweight hangs crooked in the aperture.
    d.beam("dark",(-92,4350,4150),(122,4350,2610),183)
    d.beam("amber_arc",(-92,4248,4085),(114,4248,2750),29)
    for i in range(3):
        d.block("brass",(-59+i*26,4350,3830-165*i),(382,249,86),rot=(0,-8,0))
    _line(d,"dark",(-910,4520,7430),(1970,0,-780),724,14,22)
    _line(d,"steel",(-1045,4430,7205),(2090,0,0),998,13,17)

def _skyway(d):
    # The deck is built from actual annular sectors. Bottom flanges,
    # diaphragms and cut rails are visible from the street below.
    n=40
    r=2170
    def pt(i,dr,h):
        a=tau*i/n
        return (r+dr)*cos(a),(r+dr)*sin(a),h
    def deck(i,h,j,l):
        verts=[pt(k,offset,z+depth) for depth in (-130,0)
               for k,offset,z in ((i,-222,h),(i,222,h),(j,222,l),(j,-222,l))]
        d.surface("concrete_dark",verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                                         (2,3,7,6),(3,0,4,7)])
        for side in (-1,1):
            a,b=pt(i,side*223,h-60),pt(j,side*223,l-60)
            d.beam("painted",a,b,31,63)
            d.beam("steel",pt(i,side*144,h-148),pt(j,side*144,l-148),49,53)
            if i%7:
                d.beam("ceramic",pt(i,side*212,h+107),pt(j,side*212,l+107),15)
                d.beam("steel",pt(i,side*212,h),pt(i,side*212,h+109),19)
            if (i+side)%5==2:
                d.beam("aether" if side==1 else "amber_arc",
                       pt(i,side*244,h-60),pt(j,side*244,l-60),14)
        d.beam("steel",pt(i,-193,h-140),pt(i,193,h-140),34,51)
    for i in range(n):
        if 2<=i<6 or 25<=i<30:
            continue
        h = 1370
        if i in (23,24):
            h-=(i-23)*570
            deck(i,h,i+1,h-570)
        elif i==30:
            deck(i,1200,i+1,1370)
        else:
            deck(i,h,i+1,h)
        if i in (0,7,13,16,20,22,33,36):
            x,y,_ = pt(i,0,0)
            _slab(d,"concrete_dark",x,y,-55,351,351,160,63)
            d.beam("concrete",(x,y,87),(x,y,760),153)
            d.beam("painted",(x,y,167),(x,y,222),161)
            for off in (-.73,.73):
                d.beam("concrete",(x,y,682),pt(i+off,0,1251),113)
                d.beam("brass",pt(i+off,-130,1190),pt(i+off,130,1190),41)
    for i,j in ((2,6),(25,30)):
        for k,off in enumerate((-156,16,186)):
            a=pt(i,off,1250 if i==2 else 211)
            b=pt(j,off,1250 if j==6 else 1050)
            if i==25:
                # Severed tendons, leaving the boulevard free of low wires.
                d.beam("rust",a,add(a,(105,-128,-189)),18)
                d.beam("rust",b,add(b,(52,24,-286-k*72)),18)
            else:
                _line(d,"rust",a,sub(b,a),318+92*k,10,12)


def _crane(d):
    # An abandoned counter-jib above the western slip. The hoist line has
    # snapped; its hook hangs above the remains of the construction deck.
    x,y,z = -3610,1910,8560
    for side in (-1,1):
        for u in (-107,107):
            d.beam("rust",(x+u,y+side*119,z-1040),(x+u,y+side*119,z+348),31)
        for i in range(6):
            a = z-992+208*i
            dx=107*(-1)**i
            d.beam("orange",(x-dx,y+side*119,a),(x+dx,y+side*119,a+208),21)
        d.beam("steel",(x,y+side*112,z+271),(x,y,z+874),26)
        for rise in (0,181):
            d.beam("rust",(x-1080,y+side*94,z+rise),(x+2860,y+side*94,z+rise),33)
        for i in range(17):
            a=x-1080+i*230
            h=181*(i%2)
            d.beam("orange",(a,y+side*94,z+h),(a+230,y+side*94,z+181-h),26)
    for dx in (-995,1730,2840):
        d.beam("steel",(x,y,z+842),(x+dx,y,z+183),17)
    d.block("concrete_dark",(x-838,y,z-65),(490,318,222))
    d.block("ochre",(x+315,y-45,z-116),(284,222,232))
    d.block("eclipse",(x+315,y-153,z-97),(244,24,138))
    d.block("steel",(x+2210,y,z-11),(164,251,102))
    d.beam("steel",(x+2210,y,z-56),(x+2210,y,z-1420),12)
    d.block("orange",(x+2210,y,z-1433),(82,82,119))


def _boulevard(d,rng):
    # Low chipped pavers and interrupted evacuation markings. Height above
    # the graded road never exceeds four centimetres inside the central walk.
    for i in range(26):
        y=-5850+394*i
        for side in (-1,1):
            d.block("tarmac",(side*306,y,0),(609,391,4))
            d.block("steel",(side*302,y,2.5),(10,392,1))
            d.block("concrete_dark",(side*682,y,4),(141,391,14))
            if i%3!=1:
                d.block("ochre",(side*416,y,3),(11,307,1))
        if i%4!=0:
            d.block("canvas",(0,y+83,3),(11,134,1.4))
    for side in (-1,1):
        for i in range(7):
            y=-4830+i*1327
            x=side*657
            d.block("concrete_dark",(x,y,55),(116,145,109),bevel=9)
            d.block("painted",(x,y,112),(86,116,24))
            d.block("amber_arc" if i%3==0 else "ink",(x,y-60,98),(68,8,35))
            if i%3==0:
                d.beam("dark",(x,y,116),(x+side*63,y,613),21)
                d.beam("rust",(x+side*63,y,581),(x-side*94,y,709),18)
                d.block("steel",(x-side*102,y,711),(151,65,24))
                d.block("aether",(x-side*102,y,695),(136,47,9))
            # Broken road shoulder cladding and salt drift.
            if y< -4000 or abs(y)<1220:
                for _ in range(7):
                    a=side*rng.uniform(839,1510)
                    p=y+rng.uniform(-360,360)
                    d.block(rng.choice(("shale","concrete_dark","tarmac")),
                            (a,p,22),(rng.uniform(34,142),rng.uniform(51,179),71),
                            rot=(rng.uniform(-21,21),12,rng.randrange(181)))
    # Upturned ends of the old guideway. The terminal apron stays level.
    for side in (-1,1):
        x=side*553
        d.block("rust",(x,4140,83),(76,97,154))
        d.beam("steel",(x,4060,4),(x,4140,118),27)
        d.block("orange",(x,4136,154),(96,108,36))


def _refuge(d):
    # A derelict evacuation desk with a perforated canopy. The side towards
    # the main thoroughfare is open to the player along its entire length.
    x,y=-1380,-3490
    d.block("hatch",(x,y,1),(934,1418,5))
    for oy in (-656,0,656):
        d.block("steel",(x-408,y+oy,337),(36,42,683))
        d.beam("steel",(x-408,y+oy,430),(x-63,y+oy,609),21)
        d.beam("zinc",(x-448,y+oy,674),(x+488,y+oy,541),31)
    for i in range(8):
        if i==4:
            continue
        d.block("painted" if i%3 else "rust",(x,y-591+i*169,604),(952,167,24),
                rot=(0,8,0))
    d.block("steel",(x+461,y,540),(34,1387,51))
    for oy in (-335,335):
        d.block("dark",(x-423,y+oy,268),(14,629,538))
        for i in range(8):
            d.block("steel",(x-411,y+oy-277+i*79,261),(17,25,519))
    d.block("ceramic",(x-198,y-298,70),(236,439,131),bevel=6)
    d.block("steel",(x-198,y-298,147),(248,448,25))
    for sign in (-1,1):
        d.block("patina",(x-203,y-278+97*sign,184),(103,131,55))
        d.block("dark",(x-203,y-278+97*sign,215),(109,135,8))
        d.block("paper",(x-148,y-278+97*sign,185),(6,58,21))
    d.block("ink",(x-368,y+297,252),(99,354,333))
    d.block("patina",(x-311,y+297,256),(22,323,317))
    d.sign("ceramic","MED  /  03",(x-296,y+297,362),31,"right")
    for h in (178,223,268,313):
        d.block("dark",(x-296,y+297,h),(15,302,31))
        d.block("steel",(x-281,y+297,h),(16,46,13))
    # Two crossed light bars read at the street scale from either approach.
    for a,b in ((x+260,y-674),(x+260,y+674)):
        d.block("patina",(a,b,424),(201,32,224),bevel=4)
        d.block("steel",(a,b,556),(23,29,79))
        d.block("aether",(a,b,424),(135,39,39))
        d.block("aether",(a,b,424),(39,43,135))
    d.block("dark",(x+447,y,489),(39,815,88))
    d.sign("ceramic","EVACUATION",(x+469,y,490),57,"right")
    _line(d,"ink",(x+458,y-641,564),(0,1282,0),253,9,8)

    # A half-buried single-seat return pod, with a torn-away wall facing
    # the medical post. The bronze pressure hoop is still connected.
    x,y=1395,-3420
    _slab(d,"rust",x,y,-51,716,1158,181,70)
    _slab(d,"ceramic",x,y,130,650,1027,99,66)
    d.block("eclipse",(x+244,y,387),(111,803,377))
    d.block("ceramic",(x+261,y,509),(126,864,111))
    for side in (-1,1):
        p=y+side*372
        d.block("painted",(x,p,394),(439,124,384))
        d.block("orange",(x,p+side*72,430),(383,37,119))
        d.tube("steel",(x,p+side*57,352),(x,p+side*143,352),121,12)
        d.tube("ink",(x,p+side*124,352),(x,p+side*156,352),99,12)
        d.tube("rust",(x,p+side*144,352),(x,p+side*162,352),50,12)
        for i in range(8):
            def hoop(k):
                return x+274*cos(k*tau/16),p,404+264*sin(k*tau/16)
            d.beam("brass",hoop(i),hoop(i+1),36)
        d.beam("steel",(x-271,p,204),(x-271,p,409),35)
    d.block("rubber",(x+54,y,293),(196,192,128),bevel=16)
    d.block("ink",(x+126,y,412),(75,189,212),rot=(0,9,0),bevel=8)
    d.block("brass",(x+85,y,452),(16,155,33))
    d.block("dark",(x+85,y,526),(95,173,81),bevel=9)
    for offset in (-139,139):
        d.beam("steel",(x+81,y+offset,236),(x+81,y+offset,380),22)
        d.block("patina",(x,y+offset,371),(202,49,46))
    d.beam("steel",(x-222,y-193,201),(x-449,y-360,24),31)


def build(s,ground):
    d=_District(s,ground(X,Y))
    rng=Random(68112)
    _terminal(d,rng)
    for spec in ((-3530,1910,1370,1870,18,5,"painted",-83),
                 (3470,2010,1530,1910,15,3,"concrete",262),
                 (-4650,-426,1240,1500,7,2,"concrete_dark",72),
                 (4630,-581,1320,1480,10,3,"eclipse",-230),
                 (-3120,-3190,1580,1460,8,2,"concrete",199),
                 (3190,-3150,1250,1470,11,4,"ceramic",402)):
        _tower(d,rng,*spec)
    _crane(d)
    _skyway(d)
    _boulevard(d,rng)
    _refuge(d)
