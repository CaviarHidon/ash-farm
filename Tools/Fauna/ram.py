"""Rift ibex. A swept mineral crest grows from the shoulder shield to the spiral horns."""
from math import sin,cos,radians
from fauna_geo import ball, loft, shard, tube


def horns(s, sign):
    def point(d, shift=0):
        a = radians(d)
        t = (d-31)/352
        radius = 36 - t*23 + shift
        return (87 + radius*cos(a),sign*(15 + 31*sin(1.85*t)),156 + 1.05*radius*sin(a))

    def size(d):
        return 10.8 - 9.7*((d-31)/352)**1.21

    def ellipse(r):
        return r, .83*r

    # The helical sheath tapers off well outside the cheek.
    tube(s,"Head","eclipse",[(104,sign*10,160),(113,sign*14,166),
                              (117,sign*15,174),point(35)],
         [(11,12),(12,12),(11,10),(10,9)],12)
    tube(s,"Head","jade",[(113,sign*14,167),(116,sign*15,171),(117,sign*15,173)],
         [12,12.4,11.2],12)
    steps = list(range(31,384,8))
    tube(s,"Head","eclipse",[point(a) for a in steps],[ellipse(size(a)) for a in steps],12)
    for i in range(20):
        d = 41 + i*16
        r = size(d)
        angles = d-4,d-1,d+3
        color = "blue" if i % 4 else "jade"
        if i>=16:
            color = "bone"
        tube(s,"Head",color,[point(a) for a in angles],
             [ellipse(r*1.02),ellipse(r*1.15),ellipse(r*1.04)],10)
        if i in (2,6,12):
            tube(s,"Head","aether",[point(d-1),point(d+1)],
                 [ellipse(r*1.16),ellipse(r*1.12)],10)
    shard(s,"Head","bone",point(381),point(399),1.6,1.3,8)


def head(s):
    h = "Head"
    s.pivot(h,(80,0,138))
    loft(s,h,"bark",[(72,0,143,9,10),(85,0,149,19,18),(101,0,152,21,21),
                     (112,0,151,17,19),(124,0,141,12,14),(137,0,133,10,9),
                     (144,0,131,8,7)],14)
    # A pale muzzle, sculpted nostrils, chin and split beard.
    loft(s,h,"bone",[(104,0,139,10,9),(124,0,134,12,10),
                     (135,0,130,11,9),(144,0,128,8,6)],12)
    ball(s,h,"rubber",(144,0,133),(6.5,10.7,6),(0,19,0),12,5)
    loft(s,h,"ink",[(122,0,129,10,1),(139,0,126,10,1.2),(146,0,126,5,.65)],8)
    tube(s,h,"grease",[(118,0,130),(120,0,121),(115,0,108),(117,0,101)],
         [(10,10),(9,7),(5,4),(1,1)],10)
    tube(s,h,"blue",[(98,0,166),(109,0,166),(121,0,156),(132,0,145)],
         [(12,8),(11,7),(6,4),(2,2)],8)
    for sign in (-1,1):
        def p(x,y,z):
            return x,sign*y,z
        shard(s,h,"eclipse",p(117,5,124),p(111,7,102),4,5)
        ball(s,h,"ink",p(147,7,134),(3.7,2,1.8),(0,-19,sign*32),9,5)
        tube(s,h,"ochre",[p(91,11,140),p(101,16,143),p(116,13,137),p(130,9,130)],
             [6,6.8,4,.9],8)
        # Heavy orbital ledge shelters a bright eye and horizontal pupil.
        ball(s,h,"ink",p(111,16.1,154),(8,4.4,5),(0,-9,sign*-22),12,6)
        ball(s,h,"amber_arc",p(112.5,19.5,154),(4.2,1.4,2.2),(0,-8,sign*-22),12,6)
        ball(s,h,"rubber",p(113.2,20.8,154),(3.1,.64,.84),(0,-8,sign*-22),10,4)
        tube(s,h,"bone",[p(98,19,157),p(108,20,160),p(119,14,159),p(134,8,140)],
             [2.8,3.8,2.3,.75],8)
        tube(s,h,"eclipse",[p(107,18,150),p(111,18,146),p(120,14,139)],
             [2.7,2,1],7)
        tube(s,h,"ochre",[p(89,11,148),p(80,23,152),p(69,28,154),p(62,29,158)],
             [4,(5,7),(3,5),.8],8)
        tube(s,h,"ink",[p(88,15,150),p(78,26,153),p(64,30,157)],
             [2.4,(3,4),.3],7)
        horns(s,sign)


def torso(s):
    b = "Body"
    s.pivot(b,(0,0,0))
    loft(s,b,"ochre",[(-84,0,103,13,12),(-76,0,99,23,22),(-59,0,98,30,28),
                      (-39,0,97,28,25),(-23,0,92,26,28),(4,0,92,32,33),
                      (31,0,93,35,36),(51,0,96,36,35),(66,0,98,29,30),
                      (75,0,99,19,24),(82,0,103,10,13)],16)
    loft(s,b,"bone",[(-54,0,79,14,6),(-28,0,75,22,12),(1,0,73,28,16),
                     (31,0,73,29,18),(58,0,79,23,19),(69,0,88,13,10)],14)
    s.pivot("Neck",(52,0,105))
    tube(s,"Neck","grease",[(38,0,103),(50,0,113),(68,0,126),(82,0,141),(90,0,146)],
         [(31,29),(34,35),(27,28),(19,20),(15,12)],14)
    # Uneven mantle and sharp dewlap. Sweep shields backwards to shed grit.
    for sign in (-1,1):
        def p(x,y,z):
            return x,sign*y,z
        for i in range(4):
            x = 78-8*i
            shard(s,"Neck","bark" if i%2 else "grease",p(x,9,105+i*2),
                  p(x+9,12,69+i*4),9,10,7)
        for i in range(6):
            x = 66-i*12
            y = min(32,23+i*3.7)
            z = 137-i*4
            color = ("blue","jade","blue","eclipse","blue","eclipse")[i]
            plate = "Neck" if i<2 else b
            tube(s,plate,color,[p(x+5,y-4,z-3),p(x,y,z),p(x-12,y+2,z-6),p(x-25,y+4,z-17)],
                 [(6,9),(8,11),(6,9),.7],9)
            if i in (0,2,4):
                tube(s,plate,"aether",[p(x+2,y+7,z+3),p(x-4,y+8,z+1),p(x-15,y+7,z-7)],
                     [.4,.92,.38],6)
        # Ribs, flank stripes and haunch accents.
        for i in range(3):
            tube(s,b,"bark",[p(-6-10*i,26-2*i,109),p(-10-10*i,29-1.4*i,98),
                             p(-24-9*i,26-1.2*i,83)],
                 [(3,4),3,.7],7)
        ball(s,b,"bone",p(-68,19,105),(14,8,14),(0,-24,0),11,6)
        for i in range(5):
            x = 27-10*i
            y = 34-.41*i*i
            tube(s,b,"bark" if i%2==0 else "bone",
                 [p(x,y-3,99),p(x-4,y,92),p(x-11,y-1.5,80)],
                 [(2.2,4.4),(1.7,3.3),.5],6)
    for i in range(11):
        x = 67-12*i
        z = [146,143,137,132,127,125,123,121,119,119,120][i]
        h = [13,18,19,15,12,10,8,7,6,5,5][i]
        crest = "Neck" if i<2 else b
        tube(s,crest,"eclipse",[(x+8,0,z-8),(x,0,z),(x-13,0,z+h*.73),(x-21,0,z+h)],
             [(13,9),(12,9),(6,5),.5],8)
        if i<6:
            shard(s,crest,"jade",(x-5,0,z+6),(x-17,0,z+h+3),5,4,5)
    s.pivot("Tail",(-78,0,110))
    tube(s,"Tail","bark",[(-74,0,110),(-87,0,111),(-97,0,101),(-98,0,91)],
         [7,9,7,2],10)
    shard(s,"Tail","bone",(-94,0,102),(-100,0,85),7,5,8)


def limb(s, front, sign):
    y = 20*sign
    yy = 21*sign
    part = ("F" if front else "B")+("L" if sign==1 else "R")
    shin = part+"L"
    if front:
        top = (52,y,100)
        knee = (51,yy,53)
        s.pivot(part,top)
        tube(s,part,"bark",[(50,y,110),top,(47,y,82),(45,yy,71),knee],
             [(13,16),(17,21),(12,14),(8,9),6.3],12)
        ball(s,part,"grease",(52,y*1.37,100),(15,11,22),(0,19,0),10,6)
        ball(s,part,"bark",(50,y*1.24,78),(11,9,16),(0,15,0),10,6)
        tube(s,part,"ochre",[(56,y*1.68,103),(58,y*1.57,91),(53,y*1.31,74)],
             [4,5,.75],7)
    else:
        top = (-54,y,103)
        knee = (-72,yy,48)
        s.pivot(part,top)
        tube(s,part,"bark",[(-53,y,109),top,(-46,y,80),(-50,yy,71),knee],
             [13,(14,21),(12,16),11,5.8],12)
        ball(s,part,"ochre",(-54,y,96),(23,16,27),(0,-17,0),12,8)
        for i in range(3):
            x = -59+i*7
            tube(s,part,"bark",[ (x,sign*32,110), (x+1,sign*36,99),
                                 (x+8,sign*33,91-i*2)],
                 [(1.5,3.7),(1.46,2.4),.5],7)
        tube(s,part,"bone",[(-67,y*1.47,105),(-62,y*1.63,94),(-55,y*1.63,84),
                            (-45,y*1.34,79)],[4,6,5,.7],8)
    s.pivot(shin,knee)
    x = 52 if front else -59
    mid = (x-6,yy,23)
    ankle = (x,yy,11)
    ball(s,shin,"eclipse",knee,(7.4,6.6,8.4),n=10,rings=6)
    ball(s,shin,"ink",ankle,(5.9,5.4,6.9),n=9,rings=6)
    tube(s,shin,"rubber",[knee,mid,ankle],[5.5,4.2,5.8],9)
    tube(s,shin,"bone",[(knee[0],yy,knee[2]-5),mid,(x-5,yy,18)],
         [5.9,4.8,5.1],9)
    shard(s,shin,"eclipse",(x-6,yy,20),(x-12,yy,12),3,3)
    for side in (-1,1):
        toe = yy+3*side
        tube(s,shin,"ink",[(x,yy+side*2,12),(x+5,toe,6),(x+5,toe,0)],
             [(2.8,5),(3.1,7.3),(3.3,8.5)],9)


def build(s):
    torso(s)
    head(s)
    for sign in (-1,1):
        for front in (True,False):
            limb(s,front,sign)
