"""Sundial • an off-grid keeper's cabin. Local cm, front = -Y, finish floor = 0.

The raised ridge shelters a glass living bay. The shallower eastern slope
carries PV modules above the study and the screened berth. All geometry,
including the soft furnishings, is generated here without external meshes.
"""
from math import cos, sin, tau
from station_geometry import add

SHELL, GLASS, FIT, DETAIL = "HomeShell", "HomeGlass", "HomeFit", "HomeDetails"

# Lamp centres are below their shades so direct illumination can escape.
LIGHTS = [
    (0, -512, 235, 365, 3200, 325),
    (-246, -182, 222, 680, 3350, 415),
    (-252, 175, 223, 570, 3900, 358),
    (225, 323, 132, 128, 2870, 245),
    (323, -173, 219, 475, 3300, 330),
]


def _panel(s, group, mat, pts, y, depth):
    """Extrude a counter-clockwise XZ section, including both end caps."""
    n = len(pts)
    verts = [(x, py, z) for py in (y-depth/2, y+depth/2) for x, z in pts]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]
    faces.extend((j, i, i+n, j+n) for i in range(n) for j in [(i+1) % n])
    s.prism(group, mat, verts, faces)


def _turn(s, mat, x, y, base, profile, n=20):
    """Closed lathed profile (height, radius) from foot to lip."""
    verts = [(x+r*cos(tau*i/n), y+r*sin(tau*i/n), base+z) for z, r in profile for i in range(n)]
    faces = [tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))]
    for off in range(0, len(verts)-n, n):
        for i in range(n):
            a, b = off+i, off+(i+1) % n
            faces.append((a, b, b+n, a+n))
    s.prism(DETAIL, mat, verts, faces)


def _pot(s, x, y, z, size):
    _turn(s, "oxblood", x, y, z, [(a*size, b*size) for a, b in
        [(0,.65), (.13,.70), (1.04,.88), (1.08,.97), (1.25,.97), (1.30,.91)]], 14)
    z += 1.3*size
    s.cyl(DETAIL, "grease", (x,y,z), (x,y,z+.55), size*.8, 14)
    # Arching rosette. Each blade has a keel and its own thickness.
    for i in range(17):
        a = i*2.39996
        length = 1.87 - i*.078
        tip = (i % 5)*.13 + .57 + i*.087
        def point(r, h, w=0):
            return x+size*(cos(a)*r+sin(a)*w), y+size*(sin(a)*r-cos(a)*w), z+size*h
        v = [point(.06,0), point(.49*length,.78*tip,.19), point(.49*length,.78*tip,-.19),
             point(length, tip), point(.51*length,.91*tip), point(.51*length,.73*tip)]
        faces = [(0,1,4),(1,3,4),(3,2,4),(2,0,4),(1,0,5),(3,1,5),(2,3,5),(0,2,5)]
        s.prism(DETAIL, "leaf" if i%4 else "olive", v, faces)


RIDGE = -115
EDGE = 512


def _pitch(x):
    return 444 - 169*abs(x-RIDGE)/(EDGE-RIDGE if x >= RIDGE else EDGE+RIDGE)


def _roof(s):
    # Timber-lined, standing seam roof. Each layer shares the same ridge.
    for a, b in ((-EDGE, RIDGE), (RIDGE, EDGE)):
        def slope(x0, x1, offset, height, y, depth, mat):
            low = [(x, _pitch(x)+offset) for x in (x0, x1)]
            high = [(x,z+height) for x,z in reversed(low)]
            _panel(s, SHELL, mat, low+high, y, depth)
        slope(a,b,0,7,-81,1034,"wood")
        slope(a,b,7,15,-81,1034,"dark")
        for y in range(-588,432,42):
            slope(a,b,22,3,y,2.3,"steel")
        for y in (-571,-417,-211,0,210,414):
            slope(a,b,-18,18,y,16,"wood")
        for y in (-599,436):
            slope(a,b,-10,33,y,8,"dark")
        slope(a,b,-5,3,-603.3,1,"brass")
        slope(a,b,-15,4,-580,2,"warm")
        # Roof collision follows the incline with several box sections.
        for i in range(6):
            x1, x2 = a+(b-a)*i/6, a+(b-a)*(i+1)/6
            z = min(_pitch(x1), _pitch(x2))
            s.collider(SHELL, ((x1+x2)/2,-80,z+15), (x2-x1,1034,30))
    s.box(SHELL, "steel", (RIDGE,-81,466), (23,1040,9), 1.7)
    s.box(SHELL, "wood", (RIDGE,-81,417), (24,1020,29), 2.5)
    for sgn in (-1,1):
        x = sgn*EDGE
        s.box(SHELL, "steel", (x,-81,272), (24,1036,19), 2)
        s.cyl(SHELL,"zinc",(x+sgn*9,-599,282),(x+sgn*9,436,282),5,12)
        for y in (-571,-417,-211,0,210,414):
            s.box(SHELL,"wood",(sgn*492,y,133),(17,17,266),1.2)
            s.box(SHELL,"dark",(sgn*492,y,17),(21,20,34),2)
            s.box(SHELL,"steel",(sgn*492,y,250),(21,20,24),2)
            if y == -571:
                s.collider(SHELL,(sgn*492,y,132),(20,20,264))
                s.beam(SHELL,"wood",(sgn*492,y,180),(sgn*382,y,_pitch(sgn*382)-17),13)
                for z in (10,24,246,254):
                    s.cyl(SHELL,"brass",(sgn*492,y-9,z),(sgn*492,y-12,z),2,8)
    # Paired solar strings raised on clamps above the water channels.
    for i in range(3):
        x = 14+136*i
        for j in range(4):
            y = -364+188*j
            for offset in (-61,61):
                slope(x,x+127,22,4,y+offset,4,"dark")
            slope(x,x+127,26,5,y,181,"zinc")
            slope(x+3,x+124,31,2,y,175,"ink")
            for off in (33,64,95):
                slope(x+off,x+off+1,33,.55,y,175,"blue")
            for off in (-58,-29,0,29,58):
                slope(x+3,x+124,33,.6,y+off,1,"blue")
    # Lantern glazing above the entrance and lined rear gable.
    for y, group, mat in ((-418,GLASS,"glass"),(416,SHELL,"wood")):
        _panel(s,group,mat,[(-499,268),(499,268),(499,_pitch(499)),(RIDGE,444),(-499,_pitch(-499))],y,4 if y<0 else 14)
        s.box(SHELL,"wood",(0,y,264),(999,23,18),1)
        for x in range(-415,460,100):
            h = _pitch(x)-275
            s.box(SHELL,"dark",(x,y,269+h/2),(7,14,h+2))
    for x in (-329,124):
        s.beam(SHELL,"wood",(x,-435,265),(RIDGE,-435,417),10,12)
    s.collider(SHELL,(0,-416,300),(996,17,90))


def _walls(s):
    # Concrete curb below a wood deck. Keep the entire central spine flush.
    s.box(SHELL,"concrete_dark",(0,-90,-33),(984,1020,54),4)
    s.box(SHELL,"dark",(0,-94,-9),(1016,1036,8),1)
    s.collider(SHELL,(0,-94,-25),(1016,1036,50))
    for i in range(37):
        s.box(SHELL,"wood",(0,-598+i*28,-2.55),(1016,27.45,5.1),.44)
    s.box(SHELL,"steel",(0,-612,-7),(1016,3,12),.5)
    for x in (-275,275):
        s.box(SHELL,"warm",(x,-614,-5),(347,1,2))
    # Left side opens onto the basin. The right study looks into the yard.
    for sign,lo,hi,sill in ((-1,-337,201,54),(1,-337,-29,88)):
        x = 492*sign
        s.collider(SHELL,(x,0,136),(20,846,272))
        for y0,y1,z0,z1 in ((-415,lo,0,264),(hi,416,0,264),(lo,hi,0,sill),(lo,hi,237,264)):
            c = (x,(y0+y1)/2,(z0+z1)/2)
            s.box(SHELL,"paper",c,(14,y1-y0,z1-z0))
            s.box(SHELL,"dark",(x+sign*8,c[1],c[2]),(4,y1-y0,z1-z0))
            for yy in range(y0+9,y1,19):
                s.box(SHELL,"steel",(x+sign*11,yy,c[2]),(4,3,z1-z0))
        s.box(GLASS,"glass",(x,(lo+hi)/2,(sill+237)/2),(2.4,hi-lo,237-sill))
        spans = 4 if sign == -1 else 2
        for i in range(spans+1):
            s.box(SHELL,"dark",(x,lo+i*(hi-lo)/spans,(sill+237)/2),(22,7,241-sill),.7)
        for z in (sill,237):
            s.box(SHELL,"wood",(x-sign*6,(lo+hi)/2,z),(32,hi-lo+12,8),.75)
        s.box(SHELL,"steel",(x,0,15),(26,846,28),1)
    s.box(SHELL,"paper",(0,417,132),(978,18,264))
    s.box(SHELL,"dark",(0,428,132),(982,5,264))
    for i in range(-480,488,27):
        s.box(SHELL,"steel",(i,432,132),(4,5,264))
    s.collider(SHELL,(0,417,132),(980,22,264))
    # Glazed living bay on one side of the door, ribbed storm shutters on the other.
    s.box(GLASS,"glass",(-294,-417,143),(390,3,224))
    for x in (-485,-354,-226,-97):
        s.box(SHELL,"dark",(x,-417,141),(8,19,229),.8)
    for z in (20,253):
        s.box(SHELL,"dark",(-294,-417,z),(393,20,40 if z==20 else 10),1)
    s.box(SHELL,"wood",(-294,-417,41),(395,32,8),1)
    s.box(SHELL,"wood",(293,-417,130),(391,18,260))
    for x in range(117,490,12):
        s.box(SHELL,"dark",(x,-430,130),(5,12,260),.66)
    for x in (-294,294):
        s.collider(SHELL,(x,-418,131),(405,23,262))
    # Recessed pocket door parked to the right, with stops and a rail above the opening.
    s.box(SHELL,"dark",(0,-417,253),(207,27,25),1)
    s.box(SHELL,"steel",(88,-438,243),(397,8,10),1)
    s.box(SHELL,"warm",(0,-437,251),(164,3,4))
    s.collider(SHELL,(0,-417,254),(180,26,26))
    for x in (-98,98):
        s.box(SHELL,"wood",(x,-417,121),(16,30,242),1)
        s.box(SHELL,"steel",(x,-433,118),(15,4,232),.75)
    s.box(SHELL,"tread",(0,-443,.5),(183,49,1))
    s.box(SHELL,"patina",(195,-442,120),(189,9,234),1.7)
    for x in (108,282):
        s.box(SHELL,"steel",(x,-448,120),(9,6,234),.7)
    for z in (28,155,228):
        s.box(SHELL,"dark",(195,-448,z),(181,4,4))
    s.box(SHELL,"dark",(195,-448,189),(139,4,52),.8)
    for i in range(6):
        s.box(SHELL,"steel",(195,-452,169+i*8),(126,9,3),rot=(-18,0,0))
    for z in (84,128):
        s.cyl(SHELL,"dark",(124,-445,z),(124,-461,z),2.8)
    s.cyl(SHELL,"brass",(124,-461,82),(124,-461,130),2.9,14)
    s.collider(SHELL,(196,-443,118),(189,16,236))
    # Cut metal house number, set into a backlit plaque.
    s.box(SHELL,"dark",(387,-437,168),(132,8,116),2)
    s.text(SHELL,"warm","01",(387,-441.5,183),57)
    s.text(SHELL,"paper","S U N D I A L",(387,-441.5,133),10)
    s.box(SHELL,"brass",(387,-442,146),(94,2,1.5))



def _porch(s):
    # Rain chain and a clamped collection barrel. Closed tap clears the walkway.
    x,y = -397,-512
    _turn(s,"patina",x,y,0,[(0,39),(5,45),(18,48),(121,48),(138,43),(145,25),(149,24)])
    _turn(s,"dark",x,y,149,[(0,26),(5,26),(6,18)])
    for z in (17,63,112):
        s.cyl(DETAIL,"steel",(x,y,z),(x,y,z+6),49.5,24)
    elbows = [(-518,y,274),(-518,y,223),(-443,y,169),(x,y,169),(x,y,151)]
    for a,b in zip(elbows, elbows[1:]):
        s.cyl(DETAIL,"zinc",a,b,9,16)
    for a,b in ((191,200),(245,253)):
        s.cyl(DETAIL,"steel",(-518,y,a),(-518,y,b),11,16)
    s.cyl(DETAIL,"brass",(x,y-44,37),(x,y-64,37),3)
    s.cyl(DETAIL,"brass",(x,y-62,39),(x,y-62,25),3)
    s.cyl(DETAIL,"dark",(x,y-55,37),(x,y-55,47),1.8)
    s.cyl(DETAIL,"oxblood",(x-7,y-55,47),(x+7,y-55,47),1.9)
    s.collider(FIT,(x,y,75),(93,93,150))
    # Planter, a warm seat for muddy boots, and a removable sitting pad.
    for px in (176,264):
        s.box(FIT,"dark",(px,-478,20),(9,43,40),1)
    s.box(FIT,"wood",(220,-478,41),(118,53,7),1.4)
    s.box(FIT,"olive",(218,-480,47),(95,43,6),1.35)
    s.collider(FIT,(220,-478,25),(118,53,50))
    s.box(FIT,"dark",(387,-479,21),(161,67,42),2.4)
    for z in (9,23,37):
        s.box(FIT,"wood",(387,-513,z),(162,5,12),.75)
    for px,r in ((333,16),(386,23),(439,17)):
        _pot(s,px,-481,35,r)
    s.collider(FIT,(387,-479,46),(161,67,92))


def _pillow(s, mat, pos, size, tilt=0):
    """Crowned linen cushions use rings of rounded superellipse sections."""
    verts = []
    n = 24
    a = tilt*tau/360
    for level, scale in [(-.50,.60),(-.40,.88),(-.17,.99),(0,1),(.17,.99),(.40,.88),(.5,.60)]:
        for i in range(n):
            def soften(v):
                return (1 if v >= 0 else -1) * abs(v)**.48
            x = size[0]*scale*.5*soften(cos(tau*i/n))
            y = size[1]*scale*.5*soften(sin(tau*i/n))
            z = size[2]*level
            verts.append(add(pos,(x*cos(a)+z*sin(a),y,z*cos(a)-x*sin(a))))
    faces = [tuple(reversed(range(n))), tuple(range(6*n,7*n))]
    for j in range(6):
        for i in range(n):
            a0,b = j*n+i, j*n+(i+1)%n
            faces.extend(((a0,b,b+n),(a0,b+n,a0+n)))
    s.prism(FIT,mat,verts,faces)


def _runner(s, x, y, z, length):
    # Panelling and border stitches continue over both edges of the quilt.
    path = [(-85,-16),(-85,-2),(-82,3),(-76,6)]+[(i,6+cos(i*.25)) for i in range(-70,77,7)]
    path += [(82,3),(85,-2),(85,-16)]
    for lo,hi,mat in ((0,.05,"brass"),(.05,.11,"paper"),(.11,.89,"olive"),(.89,.95,"paper"),(.95,1,"brass")):
        verts = [(x+px+offset*px/85, y+length*t, z+h+offset)
                 for offset in (0,-1.3) for t in (lo,hi) for px,h in path]
        n = len(path)
        faces = []
        for i in range(n-1):
            j=i+1
            faces.extend(((i,j,j+n,i+n),(j+2*n,i+2*n,i+3*n,j+3*n),
                          (i+2*n,j+2*n,j,i),(i+n,j+n,j+3*n,i+3*n)))
        faces.extend(((0,n,3*n,2*n),(2*n-1,n-1,3*n-1,4*n-1)))
        s.prism(FIT,mat,verts,faces)


def _berth(s):
    x,y = 362,281
    s.marker("Rest",(207,218,0))
    s.marker("Bedside",(225,327,87))
    # Under-bed drawers, recessed kick, padded headboard and paired reading lamps.
    s.box(FIT,"dark",(x,y,10),(145,196,20),1.5)
    s.box(FIT,"wood",(x,y,23),(176,217,26),2.3)
    s.box(FIT,"wood",(x,395,58),(204,13,116),2)
    for xx in (x-45,x+45):
        s.box(FIT,"olive",(xx,383,81),(88,13,65),3.7)
        s.box(FIT,"patina",(xx,171,24),(81,5,19),1)
        s.box(FIT,"brass",(xx,167,28),(23,3,3),.7)
    s.collider(FIT,(x,282,36),(177,220,72))
    _pillow(s,"paper",(x,y,46),(168,209,24))
    _pillow(s,"canvas",(x,252,59),(170,153,17))
    for px in (320,403):
        _pillow(s,"paper",(px,347,67),(81,49,26))
    _runner(s,x,202,64,53)
    # Bedside clock radio is the in-world interaction target.
    s.box(FIT,"wood",(225,358,31),(66,65,62),2)
    s.box(FIT,"dark",(225,325,38),(60,3,35),1)
    s.box(FIT,"brass",(225,322,41),(21,3,3),.4)
    s.collider(FIT,(225,358,43),(66,66,86))
    s.box(DETAIL,"patina",(225,345,78),(51,28,31),3)
    s.box(DETAIL,"ink",(225,330,80),(42,4,18),1)
    s.text(DETAIL,"warm","REST",(225,327.6,80),8.5)
    for px in (208,242):
        s.cyl(DETAIL,"brass",(px,343,92),(px,343,98),3.3,14)
    for px in (225,450):
        s.cyl(DETAIL,"brass",(px,407,171),(px,342,171),2)
        s.cyl(DETAIL,"dark",(px,342,173),(px,342,157),3)
        _turn(s,"paper",px,342,139,[(0,16),(3,16),(23,10)])
        s.cyl(DETAIL,"warm",(px,342,137),(px,342,139),15,20)
    # A see-through divider separates the bunk from the telescope.
    s.box(FIT,"wood",(378,37,24),(213,18,48),1)
    for xx in range(277,486,23):
        s.box(FIT,"wood",(xx,37,152),(7,14,215),.8)
    s.box(FIT,"dark",(378,37,261),(214,19,8),1)
    s.beam(FIT,"dark",(279,37,262),(279,37,_pitch(279)),6)
    s.collider(FIT,(378,37,132),(213,18,264))
    s.box(FIT,"olive",(207,214,.7),(111,175,1.4))
    for yy in (135,141,287,293):
        s.box(FIT,"old_paint",(207,yy,1.7),(110,3,.6))
    # Backlit wood battens on an insulated liner behind the bed.
    for xx in range(168,480,18):
        s.box(FIT,"wood",(xx,404,117),(6,8,234),1)
    s.box(FIT,"brass",(323,398,234),(323,14,8),1)
    s.box(FIT,"warm",(323,396,229),(317,8,2))


def _almanac(s):
    # A hand-painted horizon of the broken viaduct and its moon. Narrow
    # enamel strips in the timber frame echo the line of the hillside.
    s.box(DETAIL,"wood",(64,404,158),(142,8,102),1.3)
    s.box(DETAIL,"ink",(64,399,158),(132,3,92),1)
    s.cyl(DETAIL,"brass",(93,397,174),(93,396,174),21,36)
    for i in range(38):
        a,b=tau*i/38,tau*(i+1)/38
        def arc(t):
            return (93+34*cos(t),394,174+8*sin(t)+7*cos(t))
        s.beam(DETAIL,"canvas",arc(a),arc(b),1,1)
    for i in range(15):
        x=5+7*i
        z=180+13*cos(9*i)+6*sin(3*i)
        if 68<x<121: continue
        s.cyl(DETAIL,"enamel",(x,397,z),(x,396,z),.54+i%3*.21,7)
    for k,mat in enumerate(("patina","olive","painted")):
        for i in range(16):
            x=4+i*7.5
            def ridge(t):
                return 150-10*k+7*sin(.74*t+k*3)+4*cos(t*2)+.2*t
            y=395-k
            s.prism(DETAIL,mat,[(x,y,118),(x+7.5,y,118),(x+7.5,y,ridge(i+1)),(x,y,ridge(i))],
                    [(0,1,2,3)])
    for i in range(4):
        x=9+13*i
        s.box(DETAIL,"ink",(x,391,150),(2,1,27))
        s.box(DETAIL,"ink",(x,391,164),(13,1,3))
    s.text(DETAIL,"paper","B A S I N    /    07",(65,390,124),7.2)
    # Lower wainscot protects the walls from chair and tool scuffs.
    s.box(FIT,"wood",(60,405,44),(200,5,88))
    s.box(FIT,"brass",(60,401,88),(200,5,3),.65)
    for x in range(-38,160,18):
        s.box(FIT,"dark",(x,401,43),(1.6,3,86))
    for z in (98,195):
        s.box(FIT,"wood",(479,224,z),(7,354,6),1)
    for j in range(3):
        y=152+j*73
        s.box(DETAIL,"wood",(481,y,146),(7,54,62),1)
        s.box(DETAIL,"ink",(477,y,146),(1,47,55))
        s.cyl(DETAIL,("old_paint","patina","oxblood")[j],(476,y,149),(475,y,149),15,32)
        s.cyl(DETAIL,"ink",(474,y+7-j*7,154),(473,y+7-j*7,154),13,32)
        s.text(DETAIL,"paper","0"+str(j+1),(472,y,127),6,"left")


def _mug(s,x,y,z):
    _turn(s,"enamel",x,y,z,[(0,4.7),(1,5),(11,5.6)])
    s.cyl(DETAIL,"grease",(x,y,z+11),(x,y,z+11.3),4.65,16)
    arc = [(x+5+4.7*sin(i*tau/16),y,z+6+3.8*cos(i*tau/16)) for i in range(9)]
    for a,b in zip(arc,arc[1:]):
        s.cyl(DETAIL,"enamel",a,b,.95,8)


def _lounge(s):
    # Daybed under the west window, a woven runner and a turned pedestal table.
    s.box(FIT,"wood",(-427,-164,22),(91,221,27),2)
    for y in (-261,-67):
        s.box(FIT,"dark",(-427,y,5),(78,9,10),1)
        s.box(FIT,"wood",(-426,y,49),(94,10,36),1.3)
    for i in range(3):
        y = -229+i*65
        _pillow(s,"olive",(-423,y,42),(80,64,21))
        _pillow(s,"olive",(-454,y,77),(21,64,72),-12)
    _pillow(s,"oxblood",(-428,-83,73),(19,44,41),-24)
    _pillow(s,"paper",(-429,-232,72),(18,56,45),-25)
    s.collider(FIT,(-427,-164,37),(95,221,74))
    s.box(FIT,"olive",(-274,-161,.8),(226,280,1.6))
    for y in (-283,-39):
        for i,mat in enumerate(("paper","old_paint","paper")):
            s.box(FIT,mat,(-274,y+5*i,1.9),(225,3,.5))
    _turn(s,"brass",-277,-165,1.7,[(0,34),(4,35),(7,26),(9,16),(31,16),(39,30)],24)
    s.cyl(FIT,"wood",(-277,-165,40),(-277,-165,45),51,32)
    s.collider(FIT,(-277,-165,22),(90,90,44))
    for i,mat in enumerate(("oxblood","canvas","patina")):
        s.box(DETAIL,mat,(-287,-145,47+4*i),(33,21,4),.6,(0,0,-8+i*6))
    _mug(s,-251,-171,45)
    _pot(s,-294,-187,45,7)
    _pot(s,-430,-351,0,30)
    s.collider(FIT,(-430,-351,39),(52,52,78))
    # Curtains follow a sinusoidal pleat, pulled in at the tieback.
    s.cyl(DETAIL,"brass",(-483,-380,247),(-103,-380,247),1.8)
    for x,sign in ((-477,1),(-110,-1)):
        rows = [(8,68),(109,28),(148,37),(245,64)]
        n = 29
        vs = [(x+sign*w*j/(n-1), -379+5*sin(j*tau/5.6)+offset, z+cos(j*tau/6))
              for offset in (0,1.2) for z,w in rows for j in range(n)]
        faces = []
        for r in range(len(rows)-1):
            for j in range(n-1):
                a = n*r+j
                f = (a,a+1,a+1+n,a+n)
                faces.extend((f,tuple(i+4*n for i in reversed(f))))
                for start,end,edge in ((a,a+1,r==0),(a+1,a+1+n,j==n-2),
                                       (a+1+n,a+n,r==2),(a+n,a,j==0)):
                    if edge:
                        faces.append((end,start,start+4*n,end+4*n))
        if sign < 0:
            faces = [tuple(reversed(f)) for f in faces]
        s.prism(DETAIL,"canvas",vs,faces)
        s.box(DETAIL,"brass",(x+sign*14,-378,111),(31,14,5),1)


def _kitchen(s):
    # Keep a clear aisle between the island, cooler and bed.
    s.box(FIT,"dark",(-250,371,8),(422,58,16),1)
    s.box(FIT,"patina",(-212,371,48),(338,64,81),1)
    s.box(FIT,"enamel",(-212,371,91),(344,70,6),1.5)
    s.collider(FIT,(-212,371,47),(344,70,94))
    for j in range(5):
        x = -346+67*j
        for z,h in ((34,46),(72,25)):
            s.box(FIT,"wood",(x,336,z),(65,5,h),.92)
            s.box(DETAIL,"brass",(x,331,z+.28*h),(27,6,3),.5)
    x = -429
    s.box(FIT,"enamel",(x,364,102),(88,83,197),3.8)
    s.box(FIT,"dark",(x,321,101),(80,3,187),1)
    for z,h in ((41,61),(135,122)):
        s.box(FIT,"patina",(x,318,z),(81,8,h),1.7)
        s.box(FIT,"zinc",(x+32,311,z),(4,9,h*.75),.94)
    s.collider(FIT,(x,362,101),(88,94,202))
    # Seed packet and recipe on the fridge, held by magnetic clips.
    for j,mat in enumerate(("paper","canvas")):
        px = x-17+j*20
        s.box(DETAIL,mat,(px,313,118+j*29),(17,.7,23),rot=(0,(-1)**j*12,0))
        s.cyl(DETAIL,"oxblood",(px,313,126+j*29),(px,311,126+j*29),2,10)
    # Backsplash with warm strip lighting.
    for x in range(-363,-47,33):
        for z in (106,130,154):
            s.box(FIT,"enamel",(x,403,z),(32,7,23),.5)
    s.box(FIT,"wood",(-212,386,169),(340,42,6),.9)
    s.box(DETAIL,"warm",(-212,370,165),(319,3,2))
    for px in (-355,-230,-61):
        s.beam(FIT,"dark",(px,399,143),(px,375,166),4)
    # Inset metal sink, arched spout, induction range and a lidded kettle.
    s.box(FIT,"zinc",(-305,369,95),(101,49,3),.67)
    s.box(FIT,"dark",(-310,369,97),(68,39,1.5),.35)
    s.box(DETAIL,"steel",(-310,369,98),(62,32,1))
    s.cyl(DETAIL,"dark",(-304,369,98),(-304,369,99),4.5)
    for i in range(4):
        s.box(DETAIL,"steel",(-270+4*i,369,96.8),(1.6,36,.65))
    spout = [(-310,393,94),(-310,393,121)]
    spout.extend((-310,384+9*cos(tau*j/24),121+9*sin(tau*j/24)) for j in range(1,13))
    spout.append((-310,375,115))
    for a,b in zip(spout,spout[1:]):
        s.cyl(DETAIL,"brass",a,b,1.85,10)
    s.box(FIT,"ink",(-127,372,95),(108,51,3),.75)
    for px in (-155,-103):
        s.cyl(DETAIL,"steel",(px,372,96.5),(px,372,97.3),18,24)
        s.cyl(DETAIL,"ink",(px,372,97.3),(px,372,98),16.3,24)
    _turn(s,"oxblood",-103,372,98,[(0,11),(4,15),(14,14),(19,10)])
    _turn(s,"brass",-103,372,117,[(0,11),(2,10),(3,3),(6,3)])
    s.cyl(DETAIL,"brass",(-113,372,107),(-127,372,119),3.45)
    handle = [(-103,372+17*cos(i*tau/24),110+23*sin(i*tau/24)) for i in range(13)]
    for a,b in zip(handle,handle[1:]):
        s.cyl(DETAIL,"dark",a,b,1.8,8)
    _pot(s,-212,373,94,11)
    _pot(s,-332,384,172,14)
    for i in range(6):
        x = -268+30*i
        h = 21+7*(i%3)
        _turn(s,("oxblood","olive","paper")[i%3],x,384,172,[(0,10),(h-6,11),(h,9)])
        s.cyl(DETAIL,"brass",(x,384,172+h),(x,384,175+h),9.5,14)
        s.box(DETAIL,"paper",(x,373,182),(11,1.8,8))
    # Two-place dining table with splayed feet, bentwood chairs and ceramics.
    s.box(FIT,"wood",(-252,175,76),(163,88,6),1.3)
    s.collider(FIT,(-252,175,39),(163,88,78))
    for sign in (-1,1):
        px = -252+sign*99
        for side in (-1,1):
            s.beam(FIT,"dark",(-252+sign*58,175+side*26,73),(-252+sign*65,175+side*35,0),5)
            for k in (-1,1):
                s.beam(FIT,"wood",(px+k*14,175+side*16,40),(px+k*20,175+side*22,0),4)
            s.beam(FIT,"wood",(px+sign*19,175+side*19,37),(px+sign*25,175+side*19,88),3.7)
        _pillow(s,"olive",(px,175,43),(46,47,11))
        s.box(FIT,"wood",(px+sign*24,175,79),(6,47,23),1.25,(0,sign*7,0))
        s.collider(FIT,(px,175,45),(48,47,90))
        px = -252+sign*52
        _turn(s,"enamel",px,169,79,[(0,10),(2,15),(3,15)])
        _mug(s,px+10*sign,201,79)
    _turn(s,"brass",-252,175,79,[(0,11),(10,23),(12,23)])
    for i in range(5):
        x = -252+13*cos(i*tau/5)
        y = 175+13*sin(i*tau/5)
        _turn(s,("leaf","carrot","oxblood")[i%3],x,y,85,[(0,4),(5,7),(10,5),(12,2)],10)


def _study(s):
    # A brass spotting scope on a short equatorial mount, aligned with the side window.
    s.box(FIT,"wood",(441,-189,77),(77,278,7),1.2)
    for y in (-311,-68):
        s.box(FIT,"dark",(440,y,39),(60,12,75),1)
    s.collider(FIT,(440,-189,40),(78,278,80))
    x,y = 430,-204
    _turn(s,"dark",x,y,80.5,[(0,22),(5,22),(10,9),(35,7)])
    s.cyl(DETAIL,"brass",(x,y-16,115),(x,y+16,115),10,16)
    for j in (-1,1):
        s.cyl(DETAIL,"ink",(x,y+16*j,115),(x,y+19*j,115),7,14)
    def tube(t):
        return (x+.86*t, y, 125+.50*t)
    for a,b,r,mat in ((-64,-48,4,"ink"),(-48,-27,6,"brass"),(-27,33,10,"enamel"),
                      (33,47,12,"brass"),(47,49,10,"ink"),(-21,-17,11,"dark"),(24,29,11,"dark")):
        s.cyl(DETAIL,mat,tube(a),tube(b),r,20)
    s.collider(FIT,(424,y,115),(76,29,70))
    for i in range(4):
        s.box(DETAIL,("oxblood","patina","paper","olive")[i],(440,-101,83+5*i),
              (34,44,5),.5,(0,0,7*i-12))
    _pot(s,440,-300,80.5,15)
    _turn(s,"dark",336,-204,0,[(0,26),(5,26),(9,8),(42,7),(44,23)])
    _pillow(s,"olive",(336,-204,49),(57,57,14))
    s.collider(FIT,(336,-204,28),(49,49,56))
    # Relief map of the ring over the folded emergency blankets.
    s.box(FIT,"wood",(288,-359,36),(241,87,72),2)
    s.collider(FIT,(288,-359,36),(241,87,72))
    for px in (210,288,366):
        s.box(FIT,"patina",(px,-313,37),(75,6,58),1)
        s.box(FIT,"brass",(px,-309,51),(21,4,5),1)
    for j in range(3):
        _pillow(s,("olive","canvas","olive")[j],(222,-359,78+10*j),(77,61,12))
    s.box(FIT,"brass",(288,-404,167),(202,7,131),.7)
    s.box(FIT,"ink",(288,-400,167),(194,3,123),.5)
    s.cyl(DETAIL,"old_paint",(288,-399,176),(288,-397,176),34,40)
    s.cyl(DETAIL,"oxblood",(294,-397,180),(294,-396,180),28,40)
    for j in range(32):
        px = 201+(j*137)%176
        pz = 128+(j*83)%94
        if (px-288)**2+(pz-176)**2>1500:
            s.cyl(DETAIL,"paper",(px,-399,pz),(px,-398,pz),.6+(j%4)*.22,7)
    def orbit(i):
        a = tau*i/48
        return (288+78*cos(a),-395,176+15*sin(a)+22*cos(a))
    for i in range(48):
        s.beam(DETAIL,"paper",orbit(i),orbit(i+1),1.6)
    s.text(DETAIL,"paper","A R C   /   07",(288,-397.5,118),7.5,"back")


def _pendants(s):
    for x,y,z,*_ in LIGHTS:
        # Reading lamps are mounted on the headboard.
        if y == 323:
            continue
        top = _pitch(x)
        if y == -512:
            # Twin cable hangers rather than a column over the main route.
            for px in (-64,64):
                s.cyl(DETAIL,"steel",(px,y,_pitch(px)),(px,y,262),1.1,8)
            s.box(DETAIL,"brass",(0,y,259),(154,12,7),1)
            s.box(DETAIL,"warm",(0,y,254),(145,9,4),1)
        else:
            s.cyl(DETAIL,"dark",(x,y,top+2),(x,y,z+31),1.4,10)
            _turn(s,"brass",x,y,z+29,[(0,7),(5,7),(10,3)])
            _turn(s,"patina",x,y,z+8,[(0,27),(5,27),(19,12),(22,7)])
            s.cyl(DETAIL,"brass",(x,y,z+7),(x,y,z+9),27,24)
            s.cyl(DETAIL,"warm",(x,y,z+5),(x,y,z+7),24,24)


def build(s):
    _walls(s)
    _roof(s)
    _porch(s)
    _berth(s)
    _almanac(s)
    _lounge(s)
    _kitchen(s)
    _study(s)
    _pendants(s)
