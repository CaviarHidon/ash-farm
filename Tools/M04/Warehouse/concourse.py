"""Drying bay, distribution aisle and the lighting schedule, in local centimetres."""
from math import sin, cos, tau
from random import Random


def _dryer(s):
    from interior import _front_ring, _dial
    g = "TurnoverRack"
    # Separate inlet and return cabinets leave a broad view through to live stock.
    for x in (-209, 209):
        s.collider(g, (x, 167, 109), (134, 108, 218))
        s.box(g, "rubber", (x, 176, 6), (116, 78, 12), 2)
        s.box(g, "patina", (x, 176, 111), (126, 86, 198), 3)
        s.box(g, "zinc", (x, 176, 211), (129, 88, 5), 1)
        s.box(g, "ink", (x, 132, 106), (118, 4, 176), 1)
        s.box(g, "enamel", (x, 129, 190), (115, 6, 25), 1)
        s.box(g, "dark", (x+26, 125, 190), (55, 2, 15), .45)
        for i in range(4):
            px = x + 8 + 12*i
            s.cyl(g, "rubber", (px,125,190), (px,122,190), 3.8)
            s.cyl(g, ("signal","grease","frost","oxblood")[i], (px,122,190), (px,121,190), 2.6)
        for i in range(8):
            s.box(g, "steel", (x+52, 166, 214+i*4), (13, 55, 1.6))
        for py in (139,193):
            s.box(g,"steel",(x+52,py,229),(2,3,32))
        for side in (-1,1):
            s.box(g, "dark", (x+side*63, 177, 134), (2, 63, 60), .6)
            for k in range(9):
                s.box(g, "zinc", (x+side*65, 177, 110+6*k), (4, 59, 2), rot=(0,28*side,0))
            s.box(g, "steel", (x+side*61, 133, 110), (3, 5, 182), .8)
        s.text(g, "ink", "D - 08" if x < 0 else "RH  /  42", (x-29,125.7,190), 9)
    s.marker("Drying", (-115, 54, 122))

    # Cloth-fronted bins above slotted drying trays. Tabs follow tray travel.
    rng = Random(1964)
    for i in range(10):
        z = 31+i*14.7
        y = 116 if i == 5 else rng.uniform(125,129)
        s.box(g, "steel", (-209, y+11, z), (110,24,11.8), .8)
        s.box(g, "olive" if i >= 6 else "grease", (-209,y-1.2,z), (106,1.2,8))
        s.box(g, "brass", (-243,y-2.4,z), (30,1.5,8.1), .4)
        s.box(g, "paper", (-243,y-3.3,z), (27,.5,6.2))
        s.text(g, "ink", "B  /  %02d" % (31+i), (-243,y-3.65,z), 4)
        for x in (-218,-200):
            s.cyl(g, "steel", (x,y-1,z), (x,y-6,z), 1.2, 8)
        s.cyl(g, "zinc", (-219,y-6,z), (-199,y-6,z), 1.45, 8)
        s.box(g, ("yellow","oxblood","paper")[i%3], (-165,y-2,z), (9,1,4))
        if i == 5:
            s.box(g, "olive", (-209,y+6,z+6), (100,11,.5))
            for _ in range(42):
                s.box(g, "canvas", (-209+rng.uniform(-48,48),y+rng.uniform(1,10),z+6.6),
                      (1.55,.8,.6), rot=(0,0,rng.randrange(180)))
    # Return air fan behind a concentric wire guard, belt housing and two analogue dials.
    for x in (178,240):
        _dial(s,g,x,128,149,17)
        s.text(g, "ink", "RH" if x==178 else "C", (x,124,141), 4)
    for r, mat, end in ((51,"steel",128),(47,"zinc",126),(44,"ink",124)):
        s.cyl(g, mat, (209,133,76), (209,end,76), r, 32)
    for i in range(7):
        a=tau*i/7
        s.box(g,"blue",(209+24*cos(a),122,76+24*sin(a)),(36,3.4,13),1.2,(0,16-i*360/7,0))
    s.cyl(g,"steel",(209,126,76),(209,115,76),11,16)
    for r in (12,21,30,39,47):
        _front_ring(s,g,"zinc",209,118,76,r,.8 if r < 47 else 1.6,24)
    for i in range(8):
        a=tau*i/8
        s.cyl(g,"steel",(209,117,76),(209+47*cos(a),117,76+47*sin(a)),.95,6)
    s.cyl(g,"brass",(209,117,76),(209,114,76),6,8)


def _gallery(s):
    g = "TurnoverRack"
    for x in (-274,274):
        for y in (120,560):
            s.box(g,"dark",(x,y,137),(12,15,274),1)
            s.collider(g,(x,y,137),(13,16,274))
            for z in (10,105,117,212):
                s.box(g,"orange" if z in (105,117) else "steel",(x,y,z),(14,17,7))
        s.box(g,"steel",(x,343,272),(14,458,19),.7)
        s.beam(g,"steel",(x,120,208),(x,225,270),9)
        s.beam(g,"steel",(x,557,208),(x,460,270),9)
    for y in range(120,570,88):
        s.box(g,"dark",(0,y,275),(552,12,15))
        s.box(g,"zinc",(0,y,267),(556,17,1.5))
    for x in range(-240,241,80):
        s.box(g,"hatch",(x,346,285),(79.4,460,5),.7)
    s.collider(g,(0,346,278),(560,460,19))
    s.box(g,"painted",(0,120,265),(548,15,47),2)
    s.box(g,"ink",(0,111,265),(352,5,36),1)
    s.box(g,"old_paint",(-151,107,265),(43,3,36),.7)
    s.text(g,"ink","02",(-151,105,265),23)
    s.text(g,"enamel","DRYING   /   STORES",(19,108,265),19)
    for x in (-213,213):
        for i in range(5):
            s.box(g,"canvas",(x-22+11*i,111,265),(5,2,22),rot=(0,-29 if x<0 else 29,0))
    # Handrail and the maintenance ladder along the return post.
    for x in (-274,-166,-58,50,158,218,276):
        s.cyl(g,"orange",(x,128,285),(x,128,382),2.6,8)
        s.box(g,"steel",(x,128,290),(11,11,8),1)
    for z in (335,382):
        s.cyl(g,"old_paint",(-274,128,z),(218,128,z),2.6,8)
        for x in (-274,276):
            s.cyl(g,"old_paint",(x,128,z),(x,569,z),2.6,8)
    for x in (-274,276):
        for y in (266,416,566):
            s.cyl(g,"steel",(x,y,286),(x,y,382),2.2,8)
    # Retracted lower ladder, locked above overhead clearance.
    for x,landing in ((225,218),(270,276)):
        s.box(g,"zinc",(x,94,308),(4,6,151),.8)
        s.beam(g,"zinc",(x,94,380),(landing,128,380),4)
        s.beam(g,"steel",(x,94,275),(x,114,275),5)
    for z in range(241,378,25):
        s.cyl(g,"steel",(225,93,z),(270,93,z),2,8)
    for x in (-196, -92, 57):
        y = 259 if x != 57 else 344
        s.box(g,"steel",(x,y,295),(92,86,15),.8)
        s.cyl(g,"patina" if x<0 else "zinc",(x,y,303),(x,y,410),38,16)
        for z in (305,330,382,409):
            s.cyl(g,"dark",(x,y,z),(x,y,z+3),40,16)
        s.cyl(g,"brass",(x,y,410),(x,y,429),11,10)
        s.cyl(g,"steel",(x,y,427),(x,581,427),8)
        s.cyl(g,"zinc",(x,574,427),(x,580,427),13)
        s.box(g,"paper",(x,y-38,355),(32,3,19))
        s.text(g,"ink","AIR",(x,y-40,355),11)
    s.box(g,"rubber",(175,355,289.25),(120,180,4),.6)
    s.box(g,"dark",(175,355,350),(124,185,118),2)
    for z in range(303,401,9):
        s.box(g,"zinc",(175,260,z),(112,9,3),rot=(15,0,0))
    # Shadow gap and recessed strip on each shelf. Nothing in a stock slot is static.
    for z in (111,207):
        for x in (-126,126):
            s.box(g,"steel",(x,473,z-10.5),(204,5,9.5),.5)
            s.box(g,"frost",(x,473,z-16),(196,3,1.2))

def _hatch(s):
    g = "Partitions"
    # Compression hatch on the blind end wall. Its rim and wheel sit inside the blocker.
    s.collider(g,(-866,-22,121),(28,158,242))
    s.box(g,"steel",(-877,-22,121),(6,158,242),1)
    s.box(g,"rubber",(-873,-22,114),(4,140,225),1)
    s.box(g,"patina",(-870,-22,115),(5,130,214),1.2)
    for y in (-80,36):
        for z in (38,118,196):
            s.box(g,"steel",(-865,y,z),(5,18,8),1)
            s.cyl(g,"zinc",(-863,y,z-8),(-863,y,z+8),2.1,8)
    for z in (27,53,189):
        s.box(g,"dark",(-867,-22,z),(2,98,5),.4)
    for mat,x,r in (("steel",-865,23),("rubber",-864,19),("ink",-863,16)):
        s.cyl(g,mat,(-868,-22,151),(x,-22,151),r,20)
    for i in range(24):
        a,b=tau*i/24,tau*(i+1)/24
        s.cyl(g,"oxblood",(-856,-22+20*cos(a),93+20*sin(a)),
              (-856,-22+20*cos(b),93+20*sin(b)),1.7,7)
        if i%4==0:
            s.cyl(g,"steel",(-857,-22,93),(-856,-22+20*cos(a),93+20*sin(a)),1.25,8)
        if i%3==0:
            y,z=-22+21*cos(a),151+21*sin(a)
            s.cyl(g,"zinc",(-865,y,z),(-863,y,z),1.55,6)
    s.cyl(g,"brass",(-868,-22,93),(-853,-22,93),5,10)
    s.text(g,"enamel","04   /   SEALED",(-867,-22,205),10,"right")
    s.box(g,"dark",(-872,-22,248),(16,87,11),1)
    s.box(g,"signal",(-863,-22,247),(3,75,6),.7)
    for y in (-119,74):
        s.cyl(g,"rust",(-870,y,15),(-870,y,379),6,12)
        for z in (48,200,344):
            s.cyl(g,"steel",(-870,y,z),(-870,y,z+6),7.7,12)
            s.box(g,"dark",(-875,y,z+3),(10,19,8))
        s.collider(g,(-872,y,119),(16,17,238))


def _services(s):
    g = "Roof"
    for y in (-87,82):
        # Suspending trapezes attach to continuous purlins below the clerestory.
        s.box(g,"steel",(0,y,433),(1762,11,11))
        for x in range(-803,804,146):
            for dy in (-30,30):
                s.cyl(g,"zinc",(x,y+dy,338),(x,y+dy,433),1,6)
                s.beam(g,"steel",(x,y,433),(x,y+dy,433),4)
                s.box(g,"brass",(x,y+dy,340),(4,4,5))
            s.box(g,"steel",(x,y,343),(5,68,5))
        if y<0:
            for dy,r,m in ((-12,14,"oxblood"),(16,9,"patina")):
                z = 346+r
                s.cyl(g,m,(-880,y+dy,z),(880,y+dy,z),r,14)
                for x in range(-803,804,146):
                    s.cyl(g,"zinc",(x-2,y+dy,z),(x+2,y+dy,z),r+1.8,14)
                    s.cyl(g,"canvas",(x+6,y+dy,z),(x+10,y+dy,z),r+.45,14)
                for x in (-733,-285,488):
                    s.cyl(g,"steel",(x-6,y+dy,z),(x+6,y+dy,z),r+4,14)
                    s.cyl(g,"rust",(x-1,y+dy,z),(x+1,y+dy,z),r+4.4,14)
        else:
            for dy in (-23,23):
                s.box(g,"zinc",(0,y+dy,350),(1760,3,10))
            for x in range(-876,877,24):
                s.box(g,"steel",(x,y,347),(4,43,3))
            for dy in (-15,-6,3,12):
                s.cyl(g,"rubber",(-880,y+dy,352),(880,y+dy,352),4,8)
            for x,w,drop in ((-876,146,29),(-561,268,38),(327,386,40)):
                for j in range(3):
                    def pos(t):
                        return x+w*t, y-34-j*3, 354-(drop+7*j)*sin(t*3.14159)
                    for k in range(12):
                        s.cyl(g,"rubber",pos(k/12),pos((k+1)/12),1.4,7)
                    for t in (0,1):
                        s.beam(g,"rubber",pos(t),(x+w*t,y-11,357),2.5)
    # Return manifold, high on the receiving wall.
    for dy,m in ((-105,"oxblood"),(-70,"steel"),(41,"rust"),(76,"patina")):
        s.cyl(g,m,(866,dy,232),(866,dy,422),10)
        s.cyl(g,"steel",(866,dy,232),(880,dy,232),10)
        for z in (250,350,414):
            s.cyl(g,"zinc",(866,dy,z),(866,dy,z+5),12)
        s.box(g,"dark",(874,dy,420),(14,30,8))
    s.box(g,"dark",(878,-15,140),(4,210,160))
    for z in (81,188):
        s.box(g,"old_paint",(875,-15,z),(3,202,3))
    s.text(g,"canvas","G L   /   0 4",(875,-15,134),26,"left")


def _floor(s):
    g = "Shell"
    rng = Random(802)
    # Marks are thin one-sided surfaces. Chipped edges and breaks vary by traffic.
    def paint(x0,x1,y,width):
        while x0<x1-1:
            end = min(x1,x0+rng.uniform(12,82))
            back=y+width+rng.uniform(-.9,.65)
            verts=[(x0,y,.22),(end,y,.22),(end-.4,back,.22),
                   (x0+rng.uniform(.1,.7),y+width,.22)]
            s.prism(g,"old_paint",verts,[(0,1,2,3)])
            x0=end+rng.choice((.14,.2,.2,1.2,3.6))
    for y in (-119,73):
        for x0,x1 in ((-837,-723),(-507,-139),(139,462),(734,843)):
            paint(x0,x1,y,5)
        for x in (-640,-607,-53,-19,15,49,539,572,605,638):
            s.box(g,"canvas",(x,y+2,.12),(16,4,.18),rot=(0,0,-26))
    for x in (-744,-314,312,751):
        s.box(g,"grease",(x,-21,.09),(.74,235,.12))
    for x in (-789,794):
        s.box(g,"steel",(x,-20,.26),(69,152,.5))
        s.box(g,"ink",(x,-20,.55),(58,140,.28))
        for dx in (-17,0,17):
            s.box(g,"steel",(x+dx,-20,.72),(1.8,140,.24))
        for dy in range(-66,68,6):
            s.box(g,"zinc",(x,-20+dy,.87),(58,2,.32))
    for x in (-214,214):
        s.box(g,"grease",(x,94,.15),(123,19,.21))
        for dx in range(-52,55,14):
            s.box(g,"yellow",(x+dx,94,.33),(6.5,18,.2),rot=(0,0,-31))
    for x in (-111,111):
        for y in (178,205,232,259,286,313,340,367):
            s.box(g,"canvas",(x,y,.11),(4,15,.18))
    # Flush jamb plates, fixed outside the swing arc.
    for x,y in ((-625,-540),(-617,137)):
        s.box(g,"hatch",(x,y,.3),(150,34,.5))
        for dx in range(-68,69,34):
            for dy in (-12,12):
                s.cyl(g,"steel",(x+dx,y+dy,.52),(x+dx,y+dy,.86),1.5,6)


# Author-space emitter centre, aim, lumens, Kelvin, falloff (cm), width, height.
# The final column is the height of the support for the suspended twin luminaires.
LIGHTS = (
    ("DayBook", (-644,-220,292), (-644,-178,53), 32, 3890, 379, 104,16, 485),
    ("Radio", (-796,-239,212), (-841,-239,127), 12, 3010, 165, 76,8, 0),
    ("Packing", (0,-341,305), (0,-463,88), 75, 3570, 431, 144,23, 473),
    ("Wash", (185,-512,191), (185,-552,99), 14, 9100, 150, 58,9, 0),
    ("Hoist", (686,-309,355), (686,-222,121), 106, 3890, 433, 130,24, 476),
    ("West", (-451,-16,296), (-451,62,95), 59, 10200, 405, 125,18, 414),
    ("Dryer", (0,-20,313), (0,139,114), 87, 3460, 473, 154,20, 414),
    ("East", (465,-21,308), (465,28,79), 55, 9550, 417, 116,18, 414),
    ("Hatch", (-849,-22,238), (-879,-22,119), 12, 2100, 251, 66,7, 0),
    ("Stores", (0,344,247), (0,502,83), 69, 6370, 340, 278,16, 284),
    ("Vault", (-499,273,268), (-499,252,110), 34, 7860, 284, 94,16, 0),
    ("TrayHigh", (-827,351,193), (-847,351,149), 6, 6280, 93, 90,10, 0),
    ("TrayLow", (-827,351,123), (-847,351,88), 5, 6280, 89, 90,10, 0),
    ("Microscope", (-837,219,143), (-836,204,98), 4, 5560, 88, 15,7, 0),
    ("Plant", (615,160,319), (615,268,84), 63, 8800, 409, 112,21, 495),
    ("Tools", (555,514,199), (555,544,108), 23, 3110, 229, 135,9, 0),
    ("Service", (393,364,292), (393,496,132), 36, 7370, 312, 84,13, 470),
)


def _pendant(s,x,y,z,w,d,top,kelvin):
    g = "Roof" if top>300 else "TurnoverRack"
    if top == 414:
        s.box(g,"steel",(x,0,top),(w+5,5,6))
        for dx in (-.36*w,.36*w):
            s.box(g,"dark",(x+dx,0,top),(5,180,6))
            for dy in (-87,82):
                s.box(g,"zinc",(x+dx,dy,425),(5,5,23))
    elif top>300:
        s.box(g,"steel",(x,y,top),(w+12,9,8))
        for dx in (-.36*w,.36*w):
            s.box(g,"steel",(x+dx,y,top+4),(6,8,8))
    for sign in (-1,1):
        s.cyl(g,"steel",(x+sign*.36*w,y,z+14),(x+sign*.36*w,y,top),1,8)
        s.box(g,"dark",(x+sign*(w/2+2),y,z+9),(5,d+4,10),.8)
        s.box(g,"enamel",(x+sign*.36*w,y,z+14),(8,6,5),.7)
        s.cyl(g,"warm" if kelvin<5000 else "frost",
              (x-w/2,y+sign*d*.24,z+6),(x+w/2,y+sign*d*.24,z+6),2.4,10)
        s.box(g,"zinc",(x,y+sign*(d/2+1),z+9),(w,2,8),.6,(sign*19,0,0))
    s.box(g,"dark",(x,y,z+12),(w+5,d+2,6),.85)
    s.box(g,"enamel",(x,y,z+9),(w,d-2,1))


def build(s):
    _dryer(s)
    _gallery(s)
    _hatch(s)
    _services(s)
    _floor(s)
    _cart_marks(s)
    _shift_wall(s)
    _weigh_wall(s)
    for name,loc,aim,lumens,kelvin,radius,width,height,top in LIGHTS:
        if top:
            _pendant(s,*loc,width,height,top,kelvin)


def _shift_wall(s):
    g = "SortingBench"
    # An analogue punch clock. The hands are fixed, separate from any game timer.
    for mat,y,r in (("dark",-574,30),("brass",-572,28),("ink",-571,26),("paper",-570,24)):
        s.cyl(g,mat,(26,-581,233),(26,y,233),r,36)
    for i in range(60):
        a = i*tau/60
        def clock(at,depth):
            return (26-at*sin(a),depth,233+at*cos(a))
        s.beam(g,"ink",clock(18 if i%5==0 else 21,-569.6),clock(23,-569.6),1.48 if i%5==0 else .49)
        if i in (7,47,31):
            s.beam(g,"oxblood" if i==31 else "dark",clock(-3,-569+i*.025),
                   clock({7:12,47:18,31:21}[i],-569+i*.025),.55 if i==31 else 1.55)
    s.cyl(g,"brass",(26,-570,233),(26,-566,233),2,10)
    s.text(g,"ink","GL",(26,-569.4,224),4,"back")

    # Shift records on individual brass clips. Empty pockets are intentional.
    s.box(g,"patina",(26,-577,150),(155,8,101),2)
    s.box(g,"ink",(26,-571,187),(145,4,19),.8)
    s.text(g,"paper","BATCH   /   INTAKE",(26,-568,187),11,"back")
    for i in range(6):
        px = 86 - 24*i
        for row in range(2):
            z = 121 + row*36
            s.box(g,"dark",(px,-572,z),(22,3,32),.4)
            if (row,i) not in ((0,4),(0,1),(1,3)):
                s.box(g,"paper" if i!=2 else "canvas",(px,-569,z),(18,3,26),.5)
                s.box(g,"oxblood" if i==2 else "patina",(px,-567,z+8),(16,1,3))
                for a in range(3):
                    s.box(g,"grease",(px,-566.9,z+3-2.6*a),(14-(a+i)%3*2,1,.65))
                s.box(g,"brass",(px,-566,z+13),(6,2,3),.5)
            s.box(g,"zinc",(px,-566,z-11),(22,6,9),.55)
            s.text(g,"ink","%02d"%(1+i+6*(1-row)),(px,-562.6,z-11),4.5,"back")
    for x in (-57,112):
        s.cyl(g,"zinc",(x,-575,0),(x,-575,297),2.4,9)
        for z in (55,148,266):
            s.box(g,"steel",(x,-577,z),(13,10,4),.6)
    s.cyl(g,"zinc",(-59,-575,297),(114,-575,297),2.5,9)
    s.box(g,"steel",(26,-574,297),(19,13,15),1.5)
    s.cyl(g,"rubber",(26,-574,266),(26,-574,293),1.4,7)
    s.collider(g,(26,-571,146),(155,20,108))

    # Spare sealing compounds above the roll.
    s.box(g,"wood",(-110,-564,228),(105,32,5),.65)
    for x in (-150,-69):
        s.beam(g,"steel",(x,-580,205),(x,-551,226),3)
        s.box(g,"dark",(x,-578,217),(5,6,27))
    for x,h in ((-139,20),(-116,22),(-92,14)):
        s.cyl(g,"enamel",(x,-563,230.5),(x,-563,230.5+h),9,12)
        s.cyl(g,"dark",(x,-563,230.5+h),(x,-563,233+h),9.7,12)
        s.cyl(g,"oxblood" if x==-139 else "patina",(x,-563,236),(x,-563,240),9.1,12)


def _weigh_wall(s):
    g = "DockReadout"
    # The quarantine corner has its own safety colour, cable feed and hose reel.
    s.box(g,"dark",(877,-330,224),(6,183,47),1.4)
    s.box(g,"old_paint",(873,-330,224),(3,178,41),.9)
    s.text(g,"ink","Q  /  ISOLATION",(871,-330,224),16,"left")
    for y in (-412,-248):
        for z in (210,238):
            s.cyl(g,"brass",(872,y,z),(870,y,z),1.3,6)
    for y in (-167,-424,-541):
        s.box(g,"steel",(877,y,179),(6,5,196))
        for z in (92,164,268):
            s.box(g,"dark",(874,y,z),(7,10,7))
    for z in (272,284):
        s.cyl(g,"steel",(871,-555,z),(871,-156,z),3,10)
        for y in (-536,-425,-305,-171):
            s.box(g,"zinc",(875,y,z),(15,6,10),.6)
    s.box(g,"painted",(867,-457,144),(27,62,70),1.6)
    s.box(g,"dark",(851,-457,144),(6,58,64),.7)
    for i in range(8):
        s.box(g,"steel",(847,-457,120+3.5*i),(3,47,1.6))
    s.box(g,"brass",(847,-459,161),(2,33,12))
    s.text(g,"ink","240 V",(845,-459,161),6,"left")
    for y in (-449,-462):
        s.cyl(g,"rubber",(870,y,174),(870,y,271),3.4,9)
        s.cyl(g,"zinc",(870,y,176),(870,y,184),5,8)
    s.collider(g,(862,-457,143),(36,64,72))
    # A conduit exits low at the wall and returns to the foot of the scale.
    for a,b in zip(((866,-452,110),(866,-452,5),(866,-358,5)),
                   ((866,-452,5),(866,-358,5),(838,-358,5))):
        s.cyl(g,"rubber",a,b,3,8)
    start = 880
    for dx,r,mat in ((6,29,"dark"),(9,26,"rust"),(17,24,"oxblood"),(22,26,"dark"),(24,11,"zinc")):
        s.cyl(g,mat,(start,-314,136),(880-dx,-314,136),r,24)
        start = 880-dx
    for i in range(6):
        a=tau*i/6
        s.beam(g,"orange",(855,-314,136),(855,-314+23*cos(a),136+23*sin(a)),3)
    for y in (-339,-334):
        s.cyl(g,"oxblood",(865,y,133),(865,y,69),2,8)
    s.box(g,"brass",(865,-336,68),(6,9,12),1)
    s.collider(g,(866,-314,119),(28,64,118))


def _cart_marks(s):
    # Short contact marks at the bends. They thin out on the straight.
    rng = Random(174)
    for cx,cy,r,offset in ((413,-219,181,0),(397,-239,183,.015),(152,135,157,.5)):
        for wheel in (-24,24):
            for lane in range(4):
                t = rng.uniform(.01,.21)
                while t < 1.47:
                    stop = min(1.48,t+rng.uniform(.032,.19))
                    rr = r+wheel+lane*1.35
                    def p(a,b):
                        return (cx+b*cos(a+tau*offset),cy+b*sin(a+tau*offset),.09+lane*.01)
                    band = rng.uniform(.3,1.21)
                    s.prism("Shell","grease" if lane%2 else "concrete_dark",
                            [p(t,rr),p(t,rr+band),p(stop,rr+band*.44),p(stop,rr)],[(0,1,2,3)])
                    t=stop+rng.uniform(.015,.16)
    for x,y in ((-232,64),(194,55),(510,-151),(53,-338),(681,-236),(-521,-375)):
        for _ in range(17):
            dx,dy = x+rng.gauss(0,17),y+rng.gauss(0,8)
            s.box("Shell","grease",(dx,dy,.11),(rng.uniform(.5,3.3),rng.uniform(.35,1.2),.12),
                  rot=(0,0,rng.randrange(-27,27)))
