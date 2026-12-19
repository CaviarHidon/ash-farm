"""Greyline 06 electric field truck. Centimetres, +X forward, +Y driver's left.

The body is supported by four independently animated 82 cm tyres. Physical
collision, wheel travel and steering are handled by the runtime actor.
"""
from math import cos, sin, radians, tau, pi
from station_geometry import add, sub, mul, unit, cross, outward

BODY = "Rover_Body"


def form(s, material, ends):
    """A sequence of convex cross-sections. The first and last loops are capped."""
    n = len(ends[0])
    verts = [v for loop in ends for v in loop]
    origin = tuple(sum(axis)/len(axis) for axis in zip(*verts))
    faces = [tuple(range(n)),tuple(range(len(verts)-n,len(verts)))]
    for j in range(len(ends)-1):
        for i in range(n):
            a,b = n*j+i,n*j+(i+1)%n
            faces.append((a,b,b+n,a+n))
    s.prism(BODY,material,verts,[outward(verts,f,origin) for f in faces])


def plate(s, material, contour, y, thickness):
    form(s,material,[[(x,v,z) for x,z in contour] for v in (y-thickness/2,y+thickness/2)])


def tube(s, material, route, radius, sides=10):
    """A continuous bent tube with a transported cross-section."""
    verts, faces = [], []
    tangent = unit(sub(route[1],route[0]))
    up = (0,0,1) if abs(tangent[2]) < .9 else (0,1,0)
    u = unit(cross(tangent,up))
    for i,p in enumerate(route):
        if i+1 < len(route):
            next_axis = unit(sub(route[i+1],p))
            tangent = unit(add(tangent,next_axis))
        v = unit(cross(tangent,u))
        u = cross(v,tangent)
        for j in range(sides):
            arc = tau*j/sides
            verts.append(add(p,add(mul(u,radius*cos(arc)),mul(v,radius*sin(arc)))))
        if i:
            for j in range(sides):
                a,b = (i-1)*sides+j,(i-1)*sides+(j+1)%sides
                faces.append((a,b,b+sides,a+sides))
        if i+1 < len(route):
            tangent = next_axis
    faces.extend([tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))])
    s.prism(BODY,material,verts,faces)


def wheel(s,side):
    name = "Rover_WheelL" if side==1 else "Rover_WheelR"
    center = (116,85*side,41)
    s.pivot(name,center)

    def polar(a,y,r):
        return add(center,(r*sin(a),side*y,r*cos(a)))

    def lathe(material,profile,n=32):
        verts = [polar(i*tau/n,offset,r) for offset,r in profile for i in range(n)]
        faces = []
        for row in range(len(profile)):
            for i in range(n):
                a,b = row*n+i,row*n+(i+1)%n
                f = (a,b,(b+n)%len(verts),(a+n)%len(verts))
                faces.append(f if side>0 else f[::-1])
        s.prism(name,material,verts,faces)

    # Soft sidewalls, chamfered shoulder and a hard bead around the barrel.
    lathe("rubber",[(-11,19),(-15,21),(-16.8,27),(-16,34),(-13,37.5),
                    (-10,38.8),(10,38.8),(13,37.5),(16,34),(16.8,27),(15,21),(11,19)])
    lathe("dark",[(-13.4,18),(-13.4,20.2),(12,20.2),(12,18)])
    lathe("steel",[(12,17),(12,20.6),(15,20.6),(15.7,20),(15.7,17)])
    lathe("old_paint",[(15.6,17.4),(15.6,19),(16,19),(16,17.4)])
    for r in (23,31):
        lathe("rubber",[(16.2,r-.6),(16.2,r+.6),(17.35,r+.1),(17.35,r-.25)])
    # Mirror the chevron pattern across both sides. Eight vertices per lug.
    for i in range(28):
        a = tau*i/28
        for d in (-1,1):
            path = [(a-.063,d*.3),(a+.053,d*.3),(a+.116,d*11.5),(a-.018,d*11.5)]
            verts = [polar(angle,offset,r) for r in (37.2,41.) for angle,offset in path]
            normal = polar(a,6*d,39.)
            faces = [(0,1,2,3),(4,5,6,7)]
            faces.extend((j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4))
            s.prism(name,"rubber",verts,[outward(verts,f,normal) for f in faces])
            # Short shoulder blocks wrap onto the sidewall.
            s.box(name,"rubber",polar(a+.086,d*14.1,35.8),(5.7,5.7,7.5),0,
                  (d*37*side, (a+.086)*360/tau, 0))

    s.cyl(name,"ink",polar(0,-10,0),polar(0,4,0),17.9,24)
    s.cyl(name,"steel",polar(0,4,0),polar(0,6,0),15.4,24)
    s.cyl(name,"dark",polar(0,6,0),polar(0,14,0),7.5,16)
    s.cyl(name,"old_paint",polar(0,14,0),polar(0,15,0),6.5,16)
    s.cyl(name,"ink",polar(0,15,0),polar(0,17.5,0),4.1,12)
    for i in range(8):
        a = tau*i/8
        s.beam(name,"dark",polar(a,12,5),polar(a+.22,14,18),4.5,4.8)
        s.cyl(name,"zinc",polar(a,15,5.3),polar(a,16.5,5.3),.82,6)
        s.cyl(name,"ink",polar(a,15,18.4),polar(a,16.6,18.4),.9,6)
    # The valve marker makes rotation visible even at walking speed.
    s.cyl(name,"orange",polar(.4,15,18),polar(.4,17.2,18),1,8)


def chassis(s):
    b,c = s.box,s.cyl
    b(BODY,"dark",(0,0,35),(317,76,17),3)
    b(BODY,"ink",(0,0,28),(215,82,8),2)
    b(BODY,"steel",(0,0,43),(149,144,8),1.6)
    b(BODY,"tread",(0,0,48),(119,131,3),.5)
    for d in (-1,1):
        y = 44*d
        b(BODY,"steel",(0,y,36),(332,7,9),1.2)
        # Lateral steps and non-slip recesses.
        tube(s,"dark",[(-64,d*52,36),(-54,d*79,34),(-49,d*83,34),(48,d*83,34),
                       (53,d*79,34),(65,d*52,36)],3.3)
        b(BODY,"tread",(0,d*72,37),(93,21,3),1)
        for x in (-39,-21,21,39):
            s.beam(BODY,"steel",(x,d*45,36),(x,d*82,33),4,5)
        for x in (-116,116):
            # CV joint, double A arms, strut cylinder, orange spring and upper mount.
            c(BODY,"dark",(x,d*39,41),(x,d*83,41),5.7)
            for z in (31,51):
                for off in (-17,17):
                    c(BODY,"steel",(x+off,d*37,z+5),(x,d*71,z),3.3,8)
            a = (x,52*d,58)
            end = (x,34*d,80)
            c(BODY,"zinc",(x,62*d,46),end,3,10)
            c(BODY,"dark",a,end,4,12)
            spring=[]
            for i in range(49):
                theta = tau*i/8
                point = add(a,mul(sub(end,a),i/48))
                spring.append(add(point,(5.8*cos(theta),4.5*d*sin(theta),3.7*sin(theta))))
            tube(s,"orange",spring,1.18,5)
            b(BODY,"steel",(x,34*d,77),(22,14,11),2)


def arches(s):
    for d in (-1,1):
        for x in (-116,116):
            # Folded plates leave space for steering at full lock.
            outline = [(x-49,66),(x-39,81),(x-22,90),(x+23,90),(x+42,81),(x+50,70)]
            for a,b in zip(outline,outline[1:]):
                for y,width,mat,z,t in ((78,50,"dark",-1,3.8),(79,46,"orange",2,2.6),
                                         (102,3,"steel",0,5.5)):
                    plate(s,mat,[(a[0],a[1]+z),(b[0],b[1]+z),(b[0],b[1]+z+t),
                                 (a[0],a[1]+z+t)],d*y,width)
            for u in (-15,15):
                s.cyl(BODY,"dark",(x+u,d*97,93),(x+u,d*97,95.5),1.3,6)
            if x<0:
                s.box(BODY,"rubber",(-165,d*86,45),(2.6,34,46),.6,(0,6,0))
                s.box(BODY,"steel",(-165,d*86,61),(3,35,5),.5)
            s.box(BODY,"ink",(x,d*103.2,92),(18,1,4),.38)
            s.box(BODY,"signal",(x,d*103.8,92),(13,.4,1.8),.16)


def nose(s):
    b,c = s.box,s.cyl
    # Lower motor enclosure, corrugated skid plate and the recessed radiator.
    b(BODY,"dark",(112,0,60),(105,84,47),5)
    b(BODY,"ink",(160,0,71),(9,86,38),2.4)
    b(BODY,"steel",(164,0,49),(22,99,13),2)
    b(BODY,"tread",(155,0,34),(30,71,5),.7,(0,-28,0))
    for z in (63,68,73,78,83):
        b(BODY,"steel",(164.7,0,z),(3,78,1.9),.4,(0,-9,0))
    for y in (-35,-20,0,20,35):
        b(BODY,"dark",(166.1,y,74),(1.6,1.7,27),.42)
    b(BODY,"orange",(168.1,0,75),(3,19,11),1.4)
    s.text(BODY,"ink","06",(169.7,0,75),7,"right")

    # Raked hood with a stepped centre ridge, air intakes and leading edge wear.
    def section(x,w,z):
        return [(x,-w+4,72),(x,-w,80),(x,-w,z-10),(x,-w+10,z-2),
                (x,-24,z),(x,24,z),(x,w-10,z-2),(x,w,z-10),(x,w,80),(x,w-4,72)]
    form(s,"orange",[section(61,66,112),section(102,58,111),section(157,48,102)])
    for d in (-1,1):
        tube(s,"steel",[(67,d*51,111),(101,d*45,110),(152,d*34,102)],1.4,8)
        b(BODY,"ink",(88,d*21,111.25),(32,21,2.4),1,(0,1.4,0))
        for i in range(5):
            b(BODY,"dark",(77+i*5,d*21,112.9-i*.12),(3.2,17,1.6),.41,(0,-12,0))
        b(BODY,"enamel",(129,d*18,106.9),(54.8,3.2,.65),.13,(0,9.3,0))
        b(BODY,"dark",(157,d*49,93),(14,39,15),2.6)
        b(BODY,"steel",(163,d*49,93),(4,36,12),1.6)
        b(BODY,"ink",(165,d*49,93),(2,34,10),.9)
        for i in (-9,0,9):
            b(BODY,"frost",(166.2,d*(47+i),94),(1.3,7,5),.55)
        b(BODY,"signal",(166.2,d*62.5,93),(1.2,3,8),.25)
        # Stabiliser crosses the fender plate above the tyre.
        tube(s,"dark",[(78,d*38,83),(73,d*63,84),(73,d*74,78)],2)
        b(BODY,"grease",(72,d*61,88),(7,7,27),1.4,(0,15,0))
        c(BODY,"zinc",(72,d*64,89),(72,d*66.5,89),2.2,8)
        # Recovery eyes and bumper braces.
        b(BODY,"dark",(171,d*39,46),(19,8,17),1.2,(0,15,0))
        eye = [(174,d*39+5*cos(tau*i/12),35+5*sin(tau*i/12)) for i in range(13)]
        tube(s,"orange",eye,1.8,7)
        tube(s,"dark",[(174,d*33,54),(174,d*38,58),(174,d*49,79),
                       (171,d*54,82),(152,d*68,85)],2.5)
    tube(s,"dark",[(153,-57,48),(174,-53,48),(178,-45,48),(178,45,48),
                   (174,53,48),(153,57,48)],3.6)
    # Electric cable spool, steel fairlead and a dangling safety loop.
    c(BODY,"ink",(171,-16,55),(171,16,55),6,16)
    for y in range(-11,12,2):
        c(BODY,"zinc",(171,y-.62,55),(171,y+.62,55),6.25,14)
    for y in (-14,14):
        c(BODY,"dark",(171,y-1.3,55),(171,y+1.3,55),8)
    b(BODY,"steel",(179,0,54),(4,25,7),1)
    b(BODY,"ink",(181,0,54),(1,18,3),.45)
    tube(s,"old_paint",[(181,5,54),(181,2,52),(181,-2,46),(181,-6,43)],1.05,7)


def cage(s):
    b,c = s.box,s.cyl
    # Curved junctions, collar sleeves and two different shoulder handrails.
    for d in (-1,1):
        ys=lambda x,z,offset=0: (x,d*(69+offset),z)
        tube(s,"dark",[ys(-55,48),ys(-55,119),ys(-47,177),ys(-42,181),
                       ys(50,181),ys(57,178),ys(78,116),ys(78,94)],3.5,12)
        tube(s,"steel",[ys(-54,104),ys(-96,119),ys(-112,119),ys(-130,104)],2.4)
        tube(s,"dark",[ys(-53,149),ys(-77,121),ys(-117,95)],2.9)
        tube(s,"steel",[ys(76,102),ys(65,95),ys(57,68),ys(51,58),ys(-49,58)],2.7)
        tube(s,"old_paint",[ys(65,134,-1),ys(58,135,-1),ys(55,140,-1),ys(50,157,-1),
                            ys(51,161,-1),ys(60,164,-1)],1.45)
        tube(s,"old_paint",[ys(-51,150,0),ys(-39,149),ys(-36,142),ys(-36,120),
                            ys(-39,115),ys(-54,115)],1.45)
        for z in (78,104,119):
            c(BODY,"orange",ys(-55,z-2),ys(-55,z+2),4.1,10)
        # Two-piece door lower sill. The upper opening is clear for boarding.
        plate(s,"orange",[(-59,48),(55,48),(58,57),(-37,69),(-59,88)],d*69,6)
        plate(s,"dark",[(-59,74),(-37,61),(-5,58),(-4,62),(-51,90),(-59,94)],d*71,6)
        b(BODY,"ink",(-45,d*74,74),(21,1.25,13),.45)
        s.text(BODY,"enamel","06",(-45,d*74.8,74),8,"back" if d>0 else "front")
        # Asymmetric side mirror stems keep the glazing clear of the eyeline.
        tube(s,"dark",[ys(72,128),ys(70,131,9),ys(66,135,16)],1.35,8)
        b(BODY,"dark",ys(65,138,20),(6,15,19),2.2,(0,-7,d*17))
        b(BODY,"zinc",ys(62,138,19),(1.3,12.5,16),.45,(0,-7,d*17))

    c(BODY,"dark",(-55,-69,113),(-55,69,113),3.4)
    c(BODY,"dark",(54,-69,178),(54,69,178),3.2)
    c(BODY,"dark",(-44,-69,177),(-44,69,177),3)
    for d in (-1,1):
        c(BODY,"steel",(-54,0,113),(-44,68*d,176),2.2,12)
        c(BODY,"steel",(-46,26*d,180),(48,26*d,180),2.1,10)
    # Fabric roof stretched over a metal rim. Rear dust lip and stitched binding.
    b(BODY,"steel",(4,0,184),(123,152,4),1.6)
    b(BODY,"olive",(4,0,186),(120,151,4),1.8)
    for d in (-1,1):
        b(BODY,"orange",(5,d*75,185),(124,2.5,5.7),1.05)
        for x in (-43,-24,0,24,43):
            b(BODY,"ink",(x,d*74,188),(4,6,1.2),.22)
            c(BODY,"zinc",(x,d*74,188.4),(x,d*74,189.4),1,6)
        b(BODY,"dark",(11,d*51,191),(11,5,8),.75)
        b(BODY,"dark",(44,d*50,190),(5,6,6),.7)
        # Raised rain gutter doubles as a cargo lashing rail.
        tube(s,"dark",[(-38,63*d,188),(-35,63*d,193),(-30,63*d,194),
                       (38,63*d,194),(41,63*d,188)],1.6,8)
    b(BODY,"dark",(49,0,193),(14,116,10),2)
    b(BODY,"ink",(56,0,193),(1.5,111,8),.5)
    for i in range(-6,7):
        b(BODY,"frost",(57,8*i,193),(1.1,6,3.6),.25)
    # Amber beacon behind the work bar.
    c(BODY,"dark",(-37,47,187),(-37,47,192),7,12)
    c(BODY,"signal",(-37,47,192),(-37,47,200),5.6,12)
    c(BODY,"steel",(-37,47,200),(-37,47,201.7),5.5)
    for a in range(4):
        x,y = -37+6*cos(a*pi/2),47+6*sin(a*pi/2)
        c(BODY,"dark",(x,y,191),(x,y,201),.74,6)


def cabin(s):
    b,c = s.box,s.cyl
    for d in (-1,1):
        y=36*d
        # Lap belt and sculpted bucket seat with a separate head restraint.
        b(BODY,"dark",(-2,y,62),(46,51,24),1.8)
        b(BODY,"rubber",(-3,y,74),(49,54,11),4)
        b(BODY,"olive",(0,y,78),(43,44,8),3.5,(0,3,0))
        b(BODY,"dark",(-30,y,103),(10,53,61),3.1,(0,-9,0))
        b(BODY,"olive",(-24,y,104),(10,44,56),4,(0,-9,0))
        for sign in (-1,1):
            b(BODY,"rubber",(-22,y+sign*22,102),(16,10,58),4.4,(0,-9,0))
            b(BODY,"rubber",(-1,y+sign*22,81),(45,11,9),3.8,(0,-6,0))
            c(BODY,"steel",(-35,y+8*sign,129),(-35,y+8*sign,141),1.4)
        b(BODY,"rubber",(-35,y,144),(13,35,24),5.4)
        b(BODY,"olive",(-31,y,144),(8,29,18),3.2)
        for z in (94,103,112,121):
            b(BODY,"canvas",(-19-(z-104)*.158,y,z),(1,32,.88),0,(0,-9,0))
        b(BODY,"ink",(-25,y+17*d,120),(6,6,21),.7,(0,-8,0))
        b(BODY,"signal",(-10,y-25*d,85),(8,5,4),1)
        b(BODY,"dark",(58,d*37,80),(26,58,59),4)
        b(BODY,"dark",(45,d*37,100),(18,60,20),4,(0,-11,0))
        for side in (-1,1):
            b(BODY,"steel",(48,d*38+12*side,57),(17,7,3),1,(0,-38,0))
    b(BODY,"ink",(55,0,109.35),(27,136,9.7),2)
    # A segmented analog speedometer and smaller battery meter on the driver side.
    for y,r in ((35,8.5),(15,5.6)):
        c(BODY,"steel",(40,y,98),(34,y,98),r,24)
        c(BODY,"ink",(34.2,y,98),(33.2,y,98),r*.89,24)
        for i in range(11):
            a=radians(-125+25*i)
            b(BODY,"signal" if i>8 else "frost",(33.,y+r*.68*sin(a),98+r*.68*cos(a)),
              (.6,.48,r*.22),0,(-25*i+125,0,0))
        s.beam(BODY,"orange",(32.8,y,98),(32.8,y-r*.54,98+r*.27),.8)
    # Dashboard panel and tactile controls. Avoid reflective glazing over the road.
    b(BODY,"steel",(52,0,86),(17,32,44),1.1)
    b(BODY,"rubber",(42,-1,98),(9,28,22),2.1)
    b(BODY,"dark",(37,-1,99),(2,24,17),.5)
    for i in range(8):
        b(BODY,"cyan" if i<6 else "steel",(35.5,-8+i*2,101),(1,1.1,5.4))
    for i in range(3):
        b(BODY,"old_paint",(35.5,-2,95+i*1.1),(1,4+i*3,.48))
        c(BODY,"ink",(45,-8+i*8,82),(39,-8+i*8,82),2.9)
        c(BODY,"orange",(39,-8+i*8,82),(38.5,-8+i*8,82),1.9)
    b(BODY,"steel",(39,-36,102),(6,46,11),1)
    b(BODY,"orange",(35.5,-36,102),(2,44,9),.65)
    s.text(BODY,"ink","GREYLINE",(34.4,-36,102),4,"left")
    tube(s,"dark",[(41,-57,94),(28,-55,93),(28,-21,93),(41,-18,94)],2.3)
    b(BODY,"dark",(10,0,67),(47,15,29),3)
    c(BODY,"steel",(15,0,81),(11,0,94),1.3)
    b(BODY,"rubber",(11,0,95),(7,6,7),2.25)
    b(BODY,"old_paint",(11,0,98.7),(4,3,1),.25)
    # Flattened three-spoke wheel. Top rim at Z=118 cm, well below the sight line.
    hub=(19,36,102)
    c(BODY,"dark",(40,36,90),hub,4.1,16)
    def rim(a):
        z=max(-.82,cos(a))
        return add(hub,(8*z,17*sin(a),14.95*z))
    tube(s,"rubber",[rim(tau*i/32) for i in range(33)],1.65,8)
    for a in (1.33,pi,-1.33):
        s.beam(BODY,"steel",hub,rim(a),2.8,3)
    c(BODY,"ink",hub,(16,36,104),5.4,12)
    c(BODY,"orange",(16,36,104),(15.5,36,104.3),2.9,12)
    tube(s,"orange",[rim(-.095),rim(0),rim(.095)],1.76,9)


def load_bed(s):
    b,c = s.box,s.cyl
    b(BODY,"dark",(-108,0,65),(124,93,42),3)
    b(BODY,"steel",(-111,0,89),(121,149,9),1.7)
    b(BODY,"tread",(-111,0,94),(113,139,3),.9)
    b(BODY,"ink",(-58,0,110),(5,136,32),1)
    # Slatted and pressed sides cap the loading platform.
    for d in (-1,1):
        b(BODY,"orange",(-111,72*d,110),(116,5,37),2)
        b(BODY,"dark",(-111,75*d,110),(111,1.8,30),.68)
        b(BODY,"orange",(-111,76*d,111),(108,2.3,23),.86)
        b(BODY,"steel",(-111,72*d,127),(119,7,4),1.6)
        for z in (104,117):
            b(BODY,"old_paint",(-112,77.25*d,z),(91,.7,1.65),.22)
        for x in (-162,-133,-91,-61):
            b(BODY,"dark",(x,78*d,110),(6,3.5,34),.8)
            for z in (97,123):
                c(BODY,"zinc",(x,78*d,z),(x,81*d,z),1.36,6)
        for x in (-141,-81):
            tube(s,"dark",[(x-10,d*72,129),(x-9,d*72,134),
                           (x+9,d*72,134),(x+10,d*72,129)],1.6,8)
        b(BODY,"orange",(-66,58*d,73),(10,25,41),2)
        # Lockable utility boxes ahead of the rear wheels.
        b(BODY,"dark",(-55,64*d,70),(13,18,40),1.2)
        for z in (68,74,80):
            b(BODY,"steel",(-59,76*d,z),(10,3.7,2.7),.43)
    for y in range(-50,51,20):
        b(BODY,"steel",(-110,y,95.6),(100,1.8,1.1),.25)
    # Hinged tailgate, safety catches and number stencils.
    b(BODY,"orange",(-169,0,109),(7,143,37),1.5)
    b(BODY,"dark",(-173,0,109),(2,138,31),.9)
    b(BODY,"orange",(-174,0,110),(2,126,22),.82)
    b(BODY,"steel",(-169,0,126),(9,152,4),1.4)
    b(BODY,"ink",(-175,0,109),(1.2,82,18),.44)
    s.text(BODY,"enamel","GREYLINE   /   06",(-175.72,0,109),7.5,"left")
    for d in (-1,1):
        c(BODY,"steel",(-173,28*d,93),(-173,53*d,93),3)
        b(BODY,"dark",(-176,59*d,116),(5,7,17),1.1)
        b(BODY,"old_paint",(-178,59*d,116),(2.7,9,4),.65)
        b(BODY,"dark",(-167,49*d,76),(18,39,20),2)
        for i in range(3):
            b(BODY,"sunset" if i<2 else "signal",(-176, d*(41+i*10),76),
              (2.1,7,9),.65)
        b(BODY,"ink",(-167,d*44,47),(14,22,20),1.5)
        b(BODY,"steel",(-175,d*44,52),(9,28,7),1.8)
        s.beam(BODY,"dark",(-151,d*40,39),(-174,d*54,52),5)
    tube(s,"dark",[(-159,-66,51),(-175,-61,51),(-177,-56,51),(-177,56,51),
                   (-175,61,51),(-159,66,51)],3.35)
    b(BODY,"steel",(-174,0,61),(7,58,7),1)
    for y in range(-23,24,9):
        b(BODY,"old_paint",(-178,y,61),(1,5,6),.28,(28,0,0))
    b(BODY,"ink",(-171,0,78),(8,45,15),1)
    s.text(BODY,"enamel","NY   04-06",(-175.1,0,78),6.1,"left")

    # A strapped sample case, two low jerrycans and a rolled dust tarp.
    b(BODY,"rubber",(-87,32,110),(47,61,29),2.7)
    b(BODY,"steel",(-87,32,125),(48,62,6),1.4)
    b(BODY,"olive",(-87,32,128),(42,54,4),1.3)
    for y in (11,53):
        b(BODY,"old_paint",(-87,y,130),(45,3,1.5),.4)
        b(BODY,"old_paint",(-111,y,113),(2.4,3,34),.36)
        b(BODY,"dark",(-112,y,116),(2.5,6,8),.85)
    for x in (-74,-99):
        b(BODY,"olive",(x,-42,115),(21,43,39),2.7)
        b(BODY,"dark",(x,-42,117),(22,45,6),1)
        c(BODY,"old_paint",(x,-55,134),(x,-55,140),4.9,10)
        tube(s,"steel",[(x,-45,133),(x,-44,139),(x,-27,139),(x,-26,133)],1.7,8)
    c(BODY,"canvas",(-129,8,108),(-129,62,108),12.2,14)
    for y in (14,54):
        c(BODY,"grease",(-129,y,108),(-129,y+4,108),12.8,14)


def build(s):
    s.pivot(BODY,(0,0,0))
    for side in (1,-1):
        wheel(s,side)
    chassis(s)
    nose(s)
    arches(s)
    cage(s)
    cabin(s)
    load_bed(s)
