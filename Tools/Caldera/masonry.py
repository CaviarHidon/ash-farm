"""Architectural skin in author centimetres. Never changes gameplay collision.

All fixtures are static. The powered door slab, valve, moving sun wheel and
boss telltales keep their complete motion envelopes.
"""
from math import atan2, cos, degrees, hypot, pi, sin, tau
from random import Random

from station_geometry import Station
from sanctum import solid, arc
import courts
import rim


class Fittings(Station):
    def __init__(self):
        super().__init__()
        self.rng = Random(6549)
        self.frame("Nave")

    def frame(self,name,x=0,y=0,z=0):
        self.name="Masonry"+name
        self.origin=(x,y,z)

    def prism(self,g,m,v,f):
        o=self.origin
        if self.name=="MasonryRelays":
            x,y,z=zip(*v)
            if min(x)<116 and max(x)>-116:
                if min(y)<-310 and max(y)>-370 and max(z)>1 and min(z)<600:
                    raise ValueError(("Sliding door travel",m,min(x),min(y),min(z)))
            if min(x)<51 and max(x)>-51 and min(y)<154 and max(y)>120 and max(z)>91:
                raise ValueError(("Handwheel clearance",m,min(x),min(y),min(z)))
        if self.name=="MasonryNave" and o==(0,0,0):
            x,y,z=zip(*v)
            if min(z)<1500 and max(z)>4 and min(x)<1430 and max(x)>-1430:
                raise ValueError("Nave flight corridor")
            if max(z)>4370 and min(y)<210 and max(y)>-210:
                raise ValueError("Sun wheel clearance")
        super().prism(self.name,m,[(x+o[0],y+o[1],z+o[2]) for x,y,z in v],f)

    def block(self,m,p,size,bevel=0,rot=(0,0,0)):
        self.box("",m,p,size,bevel,rot)

    def bar(self,m,a,b,w,d=None):
        self.beam("",m,a,b,w,d)

    def rod(self,m,a,b,r,n=8):
        self.cyl("",m,a,b,r,n)

    def pipe(self,m,points,r,n=8):
        for a,b in zip(points,points[1:]):
            self.rod(m,a,b,r,n)

    def wire(self,m,a,b,drop,w,n=10):
        last=a
        for i in range(1,n+1):
            t=i/n
            x,y,z=(u+(v-u)*t for u,v in zip(a,b))
            p=(x,y,z-drop*4*t*(1-t))
            self.bar(m,last,p,w)
            last=p


def gauge(s,x,z,needle):
    # Analogue service gauge, facing south. Use two differently worn stops.
    for y,r,d,m in ((160,16,7,"rust"),(156,14,4,"brass"),(153,12.4,2.5,"ceramic")):
        s.rod(m,(x,y+d,z),(x,y,z),r,24)
    for i in range(13):
        a=i*pi/9-pi/6
        s.bar("rust" if i==12 else "dark",(x+11.4*cos(a),152.7,z+11.4*sin(a)),
              (x+(7.5 if i%3==0 else 9)*cos(a),152.7,z+(7.5 if i%3==0 else 9)*sin(a)),.68)
    s.bar("rust",(x,152,z),(x+9.8*cos(needle),152,z+9.8*sin(needle)),1.4)
    s.rod("dark",(x,150,z),(x,154,z),1.7,10)


def relay(s,west):
    s.frame("Relays",-1280 if west else 1280,1870,5 if west else 0)
    metal="patina" if west else "rust"
    # A notched brass quadrant belongs to the fixed stator on the back wall,
    # well behind the handwheel. The missing teeth face the broken pipe run.
    for j in range(36):
        if j in ((4,5,17) if west else (12,13,24,25)):
            continue
        a=tau*j/36
        s.block("brass" if j%3 else "ceramic",(140*cos(a),232,174+140*sin(a)),
                (13 if j%3 else 22,18,3.2),0,(0,-degrees(a),0))
    for sign in (-1,1):
        # Bronze oil cups on the guide shoes; stay outside the sliding leaf.
        for z in (97,213):
            x=sign*131
            s.rod("dark",(x,-394,z+12),(x,-394,z+23),5)
            s.rod(metal,(x,-394,z+20),(x,-394,z+25),7)
            s.rod("brass",(x,-394,z+25),(x,-394,z+27),8)
        for j in range(3):
            y=-152+j*150
            if west:
                # Sight tube tied to the tank at both ends, with a level scale.
                s.rod("dark",(sign*204,y-28,66),(sign*204,y-28,158),6)
                s.rod("ceramic",(sign*199,y-28,71),(sign*199,y-28,127),2.1)
                for z in (68,154):
                    s.rod("brass",(sign*196,y-28,z),(sign*219,y-28,z),7)
                for i in range(8):
                    s.block("brass",(sign*197,y-28,80+i*9),(2,11 if i%4 else 6,1.4))
            else:
                # Insulated terminal caps on the generator posts.
                for k in (-1,1):
                    for z in (234,251,268):
                        s.rod("ceramic",(sign*265,y+k*32,z),(sign*265,y+k*32,z+6),12)
                s.wire("dark",(sign*265,y-32,285),(sign*265,y+32,285),16,5,5)
    # Replace the blank console face with flanged pressure feeds or fuses.
    s.block("rust",(0,162,53),(146,4,89),.8)
    s.block("dark",(0,159.6,52),(131,2,76),.4)
    for sign in (-1,1):
        for x in (sign*66,sign*32):
            for h in (19,87):
                s.rod("brass",(x,156,h),(x,161,h),2.3,6)
        s.block("brass",(sign*70,158,54),(5,7,95),1)
        s.block("dark",(sign*47,157,51),(23,5,51),1)
        if west:
            for z in range(33,74,5):
                s.block("patina",(sign*47,154,z),(19,4,2.8),0,(-15,0,0))
            gauge(s,sign*17,61,1.3+sign*.69)
        else:
            for x in (sign*12,sign*27):
                s.block("ceramic",(x,156,55),(11,8,43),1.5)
                s.block("dark",(x,151,54),(7,4,30),.8)
                s.block("brass",(x,148,62),(8,5,7),.5)
                s.block("fault_amber",(x,148,43),(5,2,2))
            for z in range(30,75,9):
                s.rod("brass",(sign*47,151,z),(sign*47,155,z),3,8)
        s.block("brass",(sign*20,157,28),(32,3,4))
        # Pressure flanges on the reservoirs, braided cable loops on the generators.
        for i in range(3):
            y=-152+150*i
            if west:
                for x,r,mat in ((210,23,"dark"),(198,18,"brass"),(195,14,"patina")):
                    s.rod(mat,(x*sign,y,170),((x-8)*sign,y,170),r,16)
                s.pipe("rust",[(190*sign,y,170),(175*sign,y,170),(175*sign,y,35),(206*sign,y,35)],5)
                for h in (65,133):
                    s.rod("brass",(175*sign,y,h),(175*sign,y,h+7),7)
            else:
                for j in (-1,1):
                    x=sign*(223+j*11)
                    s.wire("dark",(x,y-43,283),(x,y+40,288),34,4)
                    s.block("rust",(sign*192,y+j*53,122),(6,5,197),1)
                s.rod("brass",(sign*265,y,226),(sign*259,y,306),12)
        # Pump chamber data cables stay behind the valve handle.
        for k in range(3):
            y=254+k*12
            x=sign*(164+15*k)
            s.pipe("brass" if not k else metal,[(sign*261,y,310),(x,y,309),
                  (x,y,36),(sign*135,212,36),(sign*67,212,36)],5)
            for h in (52,211,274):
                s.rod("dark",(x,y,h),(x,y,h+7),8)
        s.wire("dark",(sign*248,-251,320),(sign*266,191,309),66,4)
        # External sliding shoes sit outside the moving slab's envelope.
        for z in (33,97,213,275):
            s.block("rust",(sign*131,-389,z),(24,19,26),2)
            s.block("steel",(sign*131,-401,z),(19,7,14),1)
            for x in (126,136):
                s.rod("brass",(sign*x,-402,z),(sign*x,-408,z),3.5,6)
        for z in range(11,297,16):
            s.block("brass",(sign*119,-386,z),(5,8,4))
        s.block("dark",(sign*152,-383,146),(19,21,261),1)
        s.rod(metal,(sign*152,-397,26),(sign*152,-397,282),5,12)
        for z in (47,154,263):
            s.rod("brass",(sign*152,-397,z),(sign*152,-397,z+9),8)
        for y in (-392,-310):
            s.block("steel",(sign*367,y,35),(96,25,72),3)
        # Hoods, a drain and roofline cable trays.
        s.bar("rust",(sign*144,-418,322),(sign*304,-393,428),8)
        s.block("steel",(sign*354,-383,237),(18,21,410),1.5)
        s.pipe(metal,[(sign*354,-402,421),(sign*354,-402,60),(sign*354,-425,28)],9,12)
        for z in range(51,421,91):
            s.rod("brass",(sign*354,-402,z),(sign*354,-402,z+9),11)
        for z in (10,419):
            s.block("rust",(sign*277,-383,z),(186,12,12),1)
        s.wire("dark",(sign*394,-414,439),(sign*114,-408,407),42,3)
        s.block("dark",(sign*167,-406,36),(49,22,72),2)
        for k in range(5):
            s.block("brass",(sign*167,-418,11+k*12),(27,3,5),0,(0,sign*27,0))
    for h in (287,301):
        s.rod("dark",(-125,-388,h),(125,-388,h),6,12)
    for i in range(-5,6):
        x=i*21
        s.rod(metal,(x-8,-388,294),(x+8,-388,294),12,10)
    # Slotted drain, scuffed tread and small shear plates where carts turn.
    s.block("dark",(0,-413,1.15),(248,14,.8))
    for i in range(-13,14):
        s.block("steel",(i*9,-413,1.7),(4,14,.8))
    for y in (-378,-316,119):
        for x in (-80,0,80):
            s.block("rust",(x,y,1.28 if y==-378 else .45),(74,9,.65))
            for j in (-1,1):
                s.rod("brass",(x+28*j,y,0),(x+28*j,y,2 if y==-378 else 1),2.5,6)


def altar(s):
    # The original votive wafer faces south. A second armillary ring spans
    # north-south, so its etched profile is also legible from the combat floor.
    s.frame("Nave",-375,590,4)
    # Short scales inlaid in the stationary armillary strip. Preserve the
    # projected centre of the light and the player's line to the altar.
    for i in range(48):
        a=tau*(i+.5)/48
        r=36 if i%4==0 else 39
        s.bar("ceramic" if i%4==0 else "dark",(2,41*cos(a),143+41*sin(a)),
              (2,r*cos(a),143+r*sin(a)),1.1)
    for r,w,x,m in ((40,3.5,0,"brass"),(30,1.5,0,"fault_cyan")):
        for i in range(40):
            a,b=i*tau/40,(i+1)*tau/40
            s.bar(m,(x,r*cos(a),143+r*sin(a)),(x,r*cos(b),143+r*sin(b)),w)
    for i in range(16):
        a=tau*i/16
        s.rod("brass",(-4,39*cos(a),143+39*sin(a)),(4,39*cos(a),143+39*sin(a)),2.6,6)
        for h in (19,87):
            s.block("dark",(47*cos(a),47*sin(a),h),(6,4,10),0,(0,0,degrees(a)))
        s.rod("brass",(52*cos(a),52*sin(a),18),(52*cos(a),52*sin(a),23),2.3,6)
        s.block("rust",(39*cos(a),39*sin(a),48),(4,9,34),.5,(0,0,degrees(a)))
    for i in range(4):
        a=i*pi/2+pi/4
        s.bar("brass",(0,8*cos(a),143+8*sin(a)),(0,30*cos(a+.2),143+30*sin(a+.2)),1.6)
    s.rod("dark",(-7,0,143),(7,0,143),13,10)
    s.rod("fault_cyan",(-9,0,143),(9,0,143),8,10)
    for h,r,w,m in ((26,39,4,"brass"),(51,40,3,"dark"),(69,39,4,"brass"),(79,39,3,"fault_cyan")):
        arc(s,"",m,(0,0,h),r,r+w,3,count=32,floor=True)


def nave(s):
    s.frame("Nave")
    rng=s.rng
    for side in (-1,1):
        for k in (-1,1):
            x=1775*k
            y=side*698
            narrow=k==side==-1
            def deformed(v):
                return .68*v-316 if narrow else v
            def p(r,a,z):
                return x+r*cos(a),deformed(y+r*sin(a)),z
            # Bedding plates and loose fractured stone at the main column feet.
            for i in range(8):
                a=tau*i/8
                points=[p(r,a+t,0) for r,t in ((257,-.34),(337,-.24),(337,.24),(257,.34))]
                solid(s,"","concrete_dark",*[[(v,w,h) for v,w,_ in points] for h in (-11,22)])
                for off in (-.14,.14):
                    s.rod("rust",p(316,a+off,19),p(316,a+off,36),11,6)
                if abs(cos(a))>.9:
                    for _ in range(7):
                        t=a+rng.uniform(-.21,.21)
                        r=rng.uniform(303,325)
                        h=rng.uniform(3,11)
                        s.block("ceramic" if rng.random()<.23 else "basalt",p(r,t,20+h*.42),
                                (h*2,h*1.4,h),0,(12,8,rng.uniform(0,90)))
            # External vertical prosthesis and offset pier banding. Keep the
            # old WestRoad lane and the side entrances intact.
            for a in (0,pi):
                u,v,_=p(249,a,0)
                for j in (-1,1):
                    s.rod("rust",(u,v+j*52,250),(u,v+j*52,1660),21,9)
                    for h in (304,540,1150,1460):
                        s.rod("brass",(u,v+j*52,h),(u,v+j*52,h+39),29,8)
                s.bar("basalt",(u,v,249),(u,v,1709),78,55)
                for h in range(360,1600,201):
                    s.block("rust",(u,v,h),(82,205,27))
            for a in (pi/2,-pi/2):
                for h in (385,1350,1590):
                    s.bar("ceramic",p(255,a-.42,h),p(255,a+.42,h),33,24)
                # Paired inspection ladders start above the flood line, on
                # the outer face of the stone, clear of both side entrances.
                if sin(a)*side>0:
                    for da in (-.134,.134):
                        s.bar("rust",p(284,a+da,346),p(284,a+da,1385),9)
                        for h in (385,856,1350):
                            s.bar("brass",p(215,a+da,h),p(287,a+da,h),12)
                    for i in range(29):
                        if i in (4,5,13) and k*side<0:
                            continue
                        h=368+i*35
                        s.bar("brass",p(284,a-.134,h),p(284,a+.134,h),6)
            # Tapered gallery struts reach into the open lateral bays.
            for u,h,w in ((2150,1960,34),(2235,3410,42),(2100,4460,29)):
                y0=deformed(y)
                s.bar("basalt",(k*1820,y0,h-613),(k*(u+126),y0,h),158,114)
                s.bar("ceramic",(k*1820,y0,h-709),(k*(u+126),y0,h-94),173,35)
                s.block("rust",(k*u,y0,h),(509,326,58),6)
                for j in (-1,1):
                    for a in range(4):
                        height=rng.uniform(77,182) if a and k*side<0 else 151
                        s.bar("brass",(k*(u-155+a*116),y0+j*135,h),
                              (k*(u-155+a*116),y0+j*135,h+height),15)
                    if k*side>0:
                        s.bar("brass",(k*(u-155),y0+j*135,h+148),(k*(u+193),y0+j*135,h+148),18)
            # Half-collapsed arch spandrels. Preserve daylight through the rose.
            for i in range(7):
                if (k*side<0 and i in (2,3,5)) or (k==1 and i==0):
                    continue
                u=1375+36*i
                a=2195+.95*(u-1375)
                b=3031-2.31*(u-1375)
                if b-a<81:
                    continue
                for offset in (-1,1):
                    v=side*690+offset*67
                    s.block("basalt",(u*k,v,(a+b)/2),(33,77,b-a))
                    if i%2:
                        s.bar("ceramic",(u*k,v+offset*45,a-30),(u*k,v+offset*45,b+14),17)
            for i in range(6):
                x1,x2=591+i*143,729+i*143
                h1,h2=3940-i*141,3805-i*141
                if k*side<0 and i in (2,4,5):
                    s.rod("rust",(k*x1,side*738,h1),(k*x1+68*k,side*747,h1-299),9)
                    continue
                solid(s,"","concrete_dark",*[[(k*x1,v,h1),(k*x2,v,h2),
                       (k*(x2-41),v,h2-rng.uniform(137,262)),(k*(x1-36),v,h1-170)]
                       for v in (side*614,side*762)])
                s.bar("brass",(k*x1,side*781,h1),(k*(x1-49),side*781,h1-192),23)
            for i in range(4):
                s.wire("dark",(k*(2261+i*34),deformed(y)+71,3394),
                       (k*2794,deformed(y)+88,2199+i*87),136+i*108,10)
        # Inner rose tracery and a collar tying the ribs into the keystone.
        for i in range(12):
            if side<0 and i in (1,2,3):
                continue
            a=i*tau/12
            x,z=202*cos(a),3130+202*sin(a)
            arc(s,"","brass",(x,side*737,z),40,47,42,count=12)
            s.rod("rust",(x,side*682,z),(x,side*798,z),15,8)
            s.bar("brass",(x,side*720,z),(340*cos(a),side*720,3130+340*sin(a)),14)
        arc(s,"","brass",(0,side*695,3130),694,721,117,count=56)
        for i in range(24):
            a=i*tau/24
            s.bar("brass",(668*cos(a),side*695,3130+668*sin(a)),
                  (759*cos(a),side*695,3130+759*sin(a)),49,25)


def polar(r,a,h):
    return (r*cos(a),r*sin(a),h)


def ramps(s,index,z,r,south,sz,back,bz):
    # The original tread and ramp collision stay unchanged. A box girder and
    # stay braces carry each lamp. Expansion strips follow the actual grade.
    for sign,distance,low in ((-1,south,sz),(1,back,bz)):
        bays=max(4,round((distance-r)/296))
        pitch=(distance-r)/bays
        def point(u,t,h):
            return u,sign*(r+t*pitch),z+(low-z)*t/bays+h
        for side in (-1,1):
            for h,w,d,mat in ((-51,18,54,"rust"),(-89,44,14,"brass")):
                s.bar(mat,point(side*203,0,h),point(side*203,bays,h),w,d)
            for i in range(bays):
                s.bar("dark",point(side*202,i,-40),point(side*202,i+.49,-241),19)
                s.bar("dark",point(side*202,i+.49,-241),point(side*202,i+1,-40),19)
                s.bar("rust",point(side*197,i,-232),point(side*197,i+1,-232),18)
                if i:
                    s.block("rust",point(side*191,i,53),(37,46,13),2)
                    s.bar("brass",point(side*211,i,5),point(side*211,i,84),7)
                    for h in (23,70):
                        s.rod("brass",point(side*201,i,h),point(side*213,i,h),5,6)
                for j in range(5):
                    t=i+.08+.2*j
                    s.bar("brass" if j==0 else "steel",point(side*129,t,1.5),
                          point(side*151,t+.034,1.5),3.6,1.3)
                if i+1<bays and i and not (i==3 and side*sign<0):
                    s.wire("dark",point(side*193,i,62),point(side*193,i+1,62),35,5,6)
        for i in range(1,bays):
            s.bar("dark",point(-144,i,1.25),point(144,i,1.25),11,.9)
            for u in (-118,-95,95,118):
                s.rod("brass",point(u,i,.5),point(u,i,2.2),3,6)
        for i in range(4):
            s.bar("steel",point(-115,.032*i,1.4),point(115,.032*i,1.4),4,1)
    for i in range(32):
        a=i*tau/32
        if abs(cos(a))<.24:
            continue
        s.block("rust",polar(r+14,a,z-127),(47,84,121),5,(0,0,degrees(a)))
        for h in (-97,-150):
            s.rod("brass",polar(r+35,a,z+h),polar(r+47,a,z+h),10,6)
        s.bar("dark",polar(r+9,a,z-184),polar(r+9,a,z-520),37)
        if i%2:
            s.bar("steel",polar(r+11,a,z-290),polar(r+11,a+tau/32,z-544),24)


def drum(s):
    # A paired sliding track guides the two halves of the retractable roof.
    for sign in (-1,1):
        x=sign*927
        for y in (-1,1):
            for i in range(14):
                t=i*.092
                u=(i+1)*.092
                for w,depth,m in ((0,78,"dark"),(51,26,"brass")):
                    s.bar(m,(x,y*(1810+w)*cos(t),6920+(1810+w)*sin(t)),
                          (x,y*(1810+w)*cos(u),6920+(1810+w)*sin(u)),108,depth)
        s.bar("rust",(x,-562,8660),(x,562,8660),117,76)
        s.bar("brass",(x,-562,8704),(x,562,8704),51,23)
        for z,r,l,m in ((7190,383,136,"dark"),(7190,311,168,"brass"),(7190,246,196,"rust")):
            s.rod(m,(sign*1974,0,z),(sign*(1974+l),0,z),r,24)
        for i in range(12):
            a=i*tau/12
            s.rod("brass",(sign*2115,271*cos(a),7190+271*sin(a)),
                  (sign*2189,271*cos(a),7190+271*sin(a)),31,6)
        # Buttresses support the telescope bearings clear of the gallery.
        for k in (-1,1):
            s.bar("ceramic",(sign*2070,0,7050),(sign*1845,k*714,6140),127)
            s.bar("brass",(sign*2132,0,7050),(sign*1915,k*714,6140),39)
    for z,r in ((2820,2380),(4380,2240),(5960,2380)):
        for i in range(12):
            a=(i+.5)*tau/12
            # Buttress-rib webs, cracked along the old service staircase.
            for side in (-1,1):
                if z==4380 and i in (5,6,8) and side<0:
                    s.wire("dark",polar(r,a,z-99),polar(r-219,a-.21,z-145),735,11)
                    continue
                path=[polar(1920+u,a+side*b,z-h) for u,b,h in
                      ((0,.0,734),(77,.036,523),(163,.075,346),(263,.136,220),(r-1930,.22,108))]
                for j in range(4):
                    s.bar("ceramic",path[j],path[j+1],54,69)
                s.bar("rust",polar(1915,a,z-516),polar(r,a,z-96),59,75)
            s.block("rust",polar(r,a,z-81),(89,161,138),0,(0,0,degrees(a)))
            for j in (-1,1):
                s.rod("brass",polar(r+29,a+j*.019,z-72),polar(r+61,a+j*.019,z-72),15,6)
    # Remaining segment of a maintenance apron, damaged handrail and torn ties.
    for j in range(13):
        a=-3.5+j*.119
        if j not in (5,6,10):
            arc(s,"","steel",(0,0,6144),2096,2614,34,degrees(a),degrees(.115),3,True)
            s.bar("dark",polar(2240,a,6010),polar(2560,a,6130),42)
            s.bar("brass",polar(2570,a,6144),polar(2570,a,6274),18)
            if j not in (4,9,12):
                s.bar("brass",polar(2570,a,6274),polar(2570,a+.119,6274),15)
        else:
            s.wire("dark",polar(2430,a-.1,6119),polar(2540,a+.245,6135),320+23*j,14)


def kiln(s):
    # Reinforce the remaining coil with flanged supply lines and exposed
    # reinforcement at the snapped throat of the second spiral.
    for i in range(4):
        a=pi/4+i*pi/2
        for z in (2530,2910,3370):
            s.block("rust",polar(1892,a,z),(210,422,76),0,(0,0,degrees(a)))
        for j in (-1,1):
            s.bar("basalt",polar(1700,a,2403),polar(2160,a+j*.38,3610),151)
            s.bar("brass",polar(1810,a,2414),polar(2220,a+j*.38,3610),37)
        s.rod("rust",polar(1911,a,3860),polar(1911,a,4880),121,12)
        for z in (3900,4170,4830):
            s.rod("brass",polar(1911,a,z),polar(1911,a,z+51),139,12)
        s.pipe("rust",[polar(1911,a,4850),polar(1843,a,5030),polar(1660,a,5095),polar(884,a,5095)],114)
        for z in (5520,8050,9680):
            b=a+.37
            s.bar("ceramic",polar(815,b,z-597),polar(1324,b,z-12),76)
            s.rod("dark",polar(920,b,z),polar(1458,b,z),87,10)
            s.rod("brass",polar(1340,b,z),polar(1390,b,z),121,10)
            for j in range(2):
                s.wire("dark",polar(1371,b,z),polar(1201,b+.45,z-386),245+j*136,10)
    for side in range(2):
        def p(t,d,h):
            angle=pi*side+.47+t*7.23+d
            radius=1910-783*t+269*sin(2*pi*t)+760*t**6
            return polar(radius+h,angle,3640+((13870 if side else 15580)-3640)*t)
        for k in range(38):
            if side and k in (29,30,37):
                continue
            a,b=k/38,(k+1)/38
            for j in (-1,1):
                u=.224*j
                s.rod("rust",p(a,u,-144),p(b,u,-144),62,8)
                if k%2==0:
                    s.rod("brass",p(a,u,-144),p(a+.004,u,-144),81,10)
            if k%3==1:
                s.bar("brass",p(a,-.23,-214),p(a,.23,-214),37,51)
        t=.97 if side else 1.
        for j in range(11):
            start=p(t,j*.036-.18,121*sin(2*j))
            end=(start[0]+146*cos(j),start[1]+169*sin(j),start[2]+167+203*sin(j*.82))
            s.rod("rust",start,end,13,6)


class _Street(rim.Block):
    """Reuse rim's metre-space projection, terrain, trails and flock exclusions."""
    aisle = None

    def prism(self,group,mat,verts,faces):
        if self.aisle:
            x0,x1,head=self.aisle
            xs,_,zs=zip(*verts)
            if min(xs)<x1 and max(xs)>x0 and min(zs)<head:
                raise ValueError(("Low lintel",self.e,self.n,mat,min(zs),head))
        super().prism(group,mat,verts,faces)


def _street_house(p,bay):
    # Borrow the actual spring line of both split gables. Nothing touches the
    # central three-metre route or fills in a missing section of roof.
    h=p.high(4,4)
    p.aisle=(-1.5,1.5,h+2.38)
    z=h+2.8
    trim=("patina","rust","brass","steel","rust")[bay-1]
    side=1 if bay%2 else -1
    for k in (-1,1):
        x=3.02*k
        bottom=p.z(x,-3.6)-.41
        p.box("basalt",x,-3.6,(bottom+z)/2,.28,1.01,z-bottom)
        for t in (-.36,.02):
            p.box("brass",x,-3.6,z+t,.54,1.18,.124)
        # Curved rib and a triangular header frame the original catenary.
        p.bar(trim,(x,-3.92,z),(x*.72,-3.92,z+1.3),.135)
        p.bar("brass",(x*.72,-3.92,z+1.3),(x*.89,-3.92,z+1.58),.124)
        p.box("dark",x,-3.64,z,.34,1.14,.32)
        # Surviving shelf and braces tied to the two actual wall piers.
        v=1.8*side*k
        top=max(p.z(x,0),p.z(x,v),p.z(x,2*v))+1.12
        p.box("rust",2.91*k,v,top,.74,3.54,.105)
        for dy in (-1.47,1.47):
            p.bar("dark",(3.21*k,v+dy,top-.67),(2.64*k,v+dy,top),.093)
        if k==side:
            for i in range(3):
                y=v+(i-1)*.74
                m=trim if i else "ceramic"
                p.pipe(m,(2.89*k,y,top+.04),(2.89*k,y,top+.54),.214,8)
                p.pipe("dark",(2.89*k,y,top+.51),(2.89*k,y,top+.59),.224,8)
        else:
            p.box("steel",2.9*k,v,top+.29,.48,1.44,.49)
            for i in (-1,1):
                p.box("brass",2.9*k,v+i*.48,top+.3,.52,.067,.54)
    # A salvageable fanlight, a shell of a louver, or a damaged sun grille.
    # The fan is set back from the growth on the outer arch.
    p.box("dark",0,-3.32,z,6.37,.23,.18)
    if bay in (1,5):
        for i in range(1,9):
            if (i==3 and bay==1) or (i in (6,7) and bay==5):
                continue
            a=i*pi/9
            p.bar(trim,(.55*cos(a),-3.32,z+.55*sin(a)),
                  (3.16*cos(a),-3.32,z+3.06*sin(a)),.105)
        p.ring("brass",0,-3.32,z,.49,.49,.14,.22,0,pi,9)
    elif bay in (2,4):
        for x in (-1.18,1.18):
            p.box("steel",x,-3.32,z+1.4,.11,.22,2.81)
        for j in range(5):
            if j==bay-2:
                continue
            p.box(trim,0,-3.36,z+.43+j*.42,2.44,.34,.112,0,(24,0,0))
    else:
        p.ring("brass",0,-3.32,z+1.53,.81,.81,.145,.21,k=16)
        for j in range(8):
            a=tau*j/8
            p.bar("rust",(.86*cos(a),-3.32,z+1.53+.86*sin(a)),
                  (1.56*cos(a),-3.32,z+1.53+1.56*sin(a)),.12)
    # Retain a broken service line along the rear columns.
    p.pipe(trim,(side*3.1,.1,z+.16),(side*3.1,3.6,z+.16),.117)
    p.pipe(trim,(side*3.1,3.6,z+.16),(side*3.1,3.6,z-1.83),.117)
    for y in (.34,1.78,3.18):
        p.pipe("brass",(side*3.1,y,z+.16),(side*3.1,y+.14,z+.16),.155)


def _waterway(p,i,sign,h0,h1):
    mid=rim.PITCH/2
    p.aisle=(mid-2,mid+2,min(h0,h1))
    if i==rim.BREACH:
        # Extend only the ends of the actual, independently graded feeds.
        # The broken aperture is backed by a dark inset and a torn lip.
        for s,x,h in ((1,0,h0),(-1,rim.PITCH,h1)):
            for y,mat in ((-1.81,"rust"),(1.81,"patina")):
                z=h+12.2
                u=x+s*(1.77 if y*s>0 else 2.82)
                p.pipe(mat,(x-.35*s,y,z),(u,y,z),.76)
                p.pipe("brass",(u-.21*s,y,z),(u+.04*s,y,z),.85)
                p.pipe("dark",(u,y,z),(u+.065*s,y,z),.652)
                for j in range(8):
                    a=tau*j/8
                    v,t=y+.77*cos(a),z+.77*sin(a)
                    p.pipe("rust",(u,v,t),(u+.14*s,v,t),.059,6)
                for j in range(3):
                    v=y-.37+j*.36
                    p.bar(mat,(u,v,z-.61),(u+s*(.28+.22*j),v,z-1.23+.21*j),.12)
            p.wire((x,-1.85,h+11.5),(x+1.61*s,-1.95,h+11.7),3.5,.061)
        return
    # The waterway's ceramic seats align with the original stone course.
    # The surviving braces stop at the deck, below the two water mains.
    for x in (2.375,7.125,11.875,16.625):
        p.box("steel",x,-2.49,h0+11,.34,.32,1.19)
        p.box("brass",x,-2.69,h0+11,.52,.113,.62)
        for dy in (-.16,.16):
            p.pipe("dark",(x,-2.73,h0+11+dy),(x,-2.84,h0+11+dy),.095,6)
    for j in (2,4,6,11,13,15):
        a=pi*j/17
        p.bar("brass",(mid+8.02*cos(a),-2.282,h0+8.64*sin(a)),
              (mid+9.96*cos(a),-2.282,h0+10.56*sin(a)),.188,.32)
    x,h=(rim.PITCH,h1) if sign>0 else (0,h0)
    for dy in (-2.33,2.33):
        for dz in (-5.7,-3.76,-.51):
            p.box("brass",x,dy,h+dz,1.33,.53,.14)
    # A stepped inspection gallery, interrupted at the collapsed edge.
    for j in range(5):
        x=1.91+j*3.8
        if i in (2,4) and j>2:
            break
        p.box("steel",x,-.96,h0+12.41,.104,.105,1.54)
        if j and (i+j)%4:
            p.bar("brass",(x-3.8,-.96,h0+13.14),(x,-.96,h0+13.14),.106)


def _outer_streets(s):
    # Reuse the source generator's exact chord angles, slopes and pier
    # ownership. Write only new fittings into the existing non-colliding mesh.
    source=rim.build()
    target="MasonryCourts"
    source.groups[target]=s.groups[target]
    for (fn,xy,angle,args),plot in zip(source.plots,source.plan["features"],strict=True):
        p=_Street(source,target,xy,angle)
        if fn=="tenement":
            _street_house(p,plot["bay"]-1)
        elif fn=="conduit":
            _waterway(p,*args)
        elif fn=="end_tower":
            h,=args
            # Window slits and roof seams follow the existing polygonal cap.
            for i in range(8):
                a=(i+.5)*tau/8
                u,v=cos(a),sin(a)
                p.box("dark",3.21*u,3.21*v,h+12.13,.32,1.16,2.37,0,(0,0,degrees(a)))
                p.bar("brass",(4.43*u,4.43*v,h+14.22),(.89*u,.89*v,h+17.89),.103)
        elif fn=="hall":
            h=p.high(7,8)
            p.aisle=(-2,2,h+3.4)
            for k in (-1,1):
                for y in (-7,0,7):
                    for z in (h+1.44,h+4.41):
                        p.pipe("rust",(5.4*k,y,z),(5.4*k,y,z+.15),1.04)
                    p.bar("brass",(k*5.18,y,h+3.86),(k*4.42,y,h+6.98),.155)
            for i in range(1,15):
                a=pi*i/15
                p.bar("brass",(4.9*cos(a),-8.04,h+5+5.75*sin(a)),
                      (5.91*cos(a),-8.04,h+5+6.76*sin(a)),.126,.238)


def build():
    s=Fittings()
    relay(s,True)
    relay(s,False)
    altar(s)
    nave(s)
    for index,(x,y,*args) in enumerate(courts.SITES):
        s.frame("Courts",x,y)
        ramps(s,index,*args)
        if index:
            kiln(s)
        else:
            drum(s)
    _outer_streets(s)
    return s
