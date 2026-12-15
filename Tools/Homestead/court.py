"""The raised living terrace and the transfer apron. Basin coordinates in cm."""
from math import sin, cos, pi
from random import Random

from station_geometry import add, mul, sub

LIGHTS = [(720, 1320, 247, 251, 3050, 390), (1420, 886, 175, 155, 2980, 325),
          (-2692, 653, 270, 655, 3750, 427)]


def cable(s, g, a, b, sag, lamps=0):
    def point(t):
        return add(add(a,mul(sub(b,a),t)), (0,0,-4*t*(1-t)*sag))
    n = max(12,lamps*2)
    for i in range(n):
        s.cyl(g,"rubber",point(i/n),point((i+1)/n),1.15,8)
    for i in range(lamps):
        p=point((i+.5)/lamps)
        s.cyl(g,"dark",p,add(p,(0,0,-6)),2.5,10)
        s.cyl(g,"warm",add(p,(0,0,-6)),add(p,(0,0,-13)),3.1,12)


def courtyard(s):
    g="Terrace"
    def block(mat, xyz, size, bevel=0, hit=False):
        s.box(g,mat,xyz,size,bevel)
        if hit:
            s.collider(g,xyz,size)
    # The existing ground falls by 1.5m on the back corner of the lot.
    # A recessed shuttered plinth ties the deck frame into the slope.
    block("concrete_dark",(1550,1700,-104),(975,765,146),3,True)
    for y in range(1360,2071,140):
        for x in (1054,2046):
            block("concrete",(x,y,-101),(22,33,151),2)
    for x in range(1090,2040,137):
        block("concrete",(x,2090,-104),(131,23,148),2)
        block("dark",(x,2103,-59),(75,4,13),1)
        for i in range(-3,4):
            block("steel",(x+9*i,2106,-59),(2,2,14))
    # West-facing tea deck. Its north edge overlooks the basin.
    block("dark",(803,1418,-12),(461,722,34),3)
    s.collider(g,(803,1418,-10),(461,722,44))
    for i in range(30):
        y=1070+24*i
        block("wood",(803,y,8.5),(461,23.4,7),.7)
        for x in (585,1020):
            s.cyl(g,"dark",(x,y,12),(x,y,12.4),.99,8)
    for x in (601,980):
        for y in (1120,1420,1750):
            block("concrete_dark",(x,y,-74),(40,40,122),2)
            block("rust",(x,y,-22),(44,44,8),1)
    # A shallow approach kept outside the buildable floor.
    for i in range(13):
        x=630+i*110
        block("shop_floor",(x,1031,-2),(108,60,16),1.2)
        if i%2==0:
            block("brass",(x,1007,6),(85,2,1))
    s.collider(g,(1290,1031,-2),(1428,60,16))
    for x in (1320,1780):
        block("steel",(x,1045,35),(17,17,63),2,True)
        block("warm",(x,1045,66),(14,14,12),2)
        block("dark",(x,1045,73),(19,19,3),.6)
    # Edge seats with plank slats and a brass thermos.
    for x in (645,866):
        block("dark",(x,1697,28),(61,56,32),2)
    for j in range(5):
        block("wood",(764,1673+j*12,46),(313,11,6),1)
    for j in range(4):
        block("wood",(764,1734,57+j*11),(313,5,10),.7)
    for x in (625,765,905):
        block("dark",(x,1741,51),(7,9,82),1)
    s.collider(g,(764,1700,50),(311,85,78))
    for r,z,h,m in ((6,49,26,"patina"),(5,75,5,"brass"),(5.2,80,3,"rubber")):
        s.cyl(g,m,(867,1695,z),(867,1695,z+h),r,16)
    for x in (611,1001):
        for y in (1135,1750):
            top=337 if (x==611)==(y==1135) else 275
            block("dark",(x,y,top/2),(11,11,top),1,True)
            for z in (18,52,top-6):
                block("zinc",(x,y,z),(16,16,8),1)
            block("warm",(x,y,top+1),(9,9,8),1)
    # A twisted, tensioned shade with scalloped edges, stitched radial seams
    # and paired faces so the underside stays legible from a seated viewpoint.
    def sail(u,v):
        x=611+390*u+32*(1-2*u)*sin(pi*v)
        y=1135+615*v+44*(1-2*v)*sin(pi*u)
        z=301+31*(1-2*u)*(1-2*v)-30*sin(pi*u)*sin(pi*v)
        return (x,y,z)
    n=14
    vertices=[sail(i/n,j/n) for j in range(n+1) for i in range(n+1)]
    for j in range(n):
        for i in range(n):
            a=j*(n+1)+i
            q=(a,a+1,a+n+2,a+n+1)
            pts=[vertices[k] for k in q]
            s.prism(g,"olive" if i not in (2,3) else "canvas",pts+
                    [add(p,(0,0,-.65)) for p in pts],[(0,1,2,3),(7,6,5,4)])
            if i in (0,2,4,7,10,14-1):
                k=1 if i==n-1 else 0
                s.cyl(g,"old_paint",pts[k],pts[3-k],1.05,6)
    cable(s,g,(611,1135,288),(611,1750,264),28,8)
    cable(s,g,(611,1135,296),(1001,1135,265),29,6)
    # An irrigated strip of hardy succulent rosettes; no farm collision or crop IDs.
    rng=Random(171)
    for y in (1260,1500):
        block("patina",(620,y,34),(58,211,44),3,True)
        block("grease",(620,y,56),(52,204,4),1)
        for v in (y-93,y+93):
            block("brass",(620,v,39),(62,6,40),1)
        for j in range(5):
            for i in range(17):
                a=2.4*i+j
                r=rng.uniform(13,33)*(1-i*.032)
                h=rng.uniform(14,28)+i*1.75
                p=(620,y-78+39*j,56)
                d=(r*cos(a),r*sin(a),h)
                w=(-4*sin(a),4*cos(a),0)
                m=add(p,mul(d,.52))
                tip=add(p,d)
                s.prism(g,("leaf","olive","leaf","old_paint")[i%4],
                        [p,add(m,w),sub(m,w),tip,add(m,(0,0,5))],
                        [(0,4,1),(1,4,3),(3,4,2),(2,4,0),(0,1,3),(0,3,2)])
    # Protect the drop to the rocky hollow behind the benches.
    for z in (58,98):
        s.beam(g,"zinc",(611,1751,z),(1001,1751,z),4)
    s.collider(g,(805,1750,54),(385,6,98))
    for y in (1140,1560):
        s.beam(g,"dark",(611,y,17),(611,y,96),5)
    s.cyl(g,"zinc",(611,1135,95),(611,1750,95),3,12)
    s.collider(g,(611,1440,54),(7,615,98))


def wharf(s):
    g="FreightCourt"
    # The apron extends to y=656 at elevation 32. Two broad intermediate
    # landings double as a drain and carry the pedestrian route to bay B.
    for y,z,d in ((578,23,155),(452,12,96)):
        s.box(g,"concrete_dark",(-3110,y,z-23),(800,d,46),2)
        s.collider(g,(-3110,y,z-23),(800,d,46))
        for i in range(8):
            x=-3460+100*i
            s.box(g,"shop_floor",(x,y,z-1),(98,d-2,4),.75)
    for x in (-3410,-3050,-2930,-2795):
        for y,z in ((457,13.6),(549,24.6),(624,24.6)):
            s.box(g,"old_paint",(x,y,z),(6,56,.7))
    for x in (-3488,-2732):
        s.box(g,"dark",(x,477,63),(22,23,116),2)
        s.collider(g,(x,477,63),(22,23,116))
        for z in (75,100):
            s.box(g,"yellow",(x,477,z),(23,24,12),.7)
        s.box(g,"warm",(x,477,121),(18,17,6),1)
    # Overhead transfer between the original poured wall and the prefabricated wing.
    for x in (-2730,-2610):
        s.box(g,"dark",(x,1050,428),(47,138,51),3)
        for y in (1000,1100):
            s.box(g,"steel",(x,y,455),(55,12,69),1)
    for y in (1006,1050,1094):
        s.cyl(g,"zinc",(-2785,y,488),(-2550,y,488),10,24)
        for x in (-2760,-2668,-2575):
            s.cyl(g,"dark",(x-4,y,488),(x+4,y,488),13,20)
    # Covered pedestrian link and lit wayfinding. Stays clear of the two doors.
    for x in (-2721,-2570):
        s.box(g,"steel",(x,631,168),(13,17,316),1)
        s.collider(g,(x,631,166),(14,18,324))
        s.box(g,"concrete_dark",(x,631,28),(39,38,73),3)
        s.beam(g,"steel",(x,631,254),(x,731,330),9)
    for i in range(12):
        s.box(g,"painted",(-2895+i*40,725,338+(i%2)*3),(41,196,4),1)
    for y in (634,769):
        s.box(g,"dark",(-2684,y,328),(490,10,17),1)
    s.box(g,"ink",(-2664,621,294),(400,8,55),3)
    s.box(g,"yellow",(-2664,616,271),(382,1,4))
    s.text(g,"paper","03   /   DISPATCH     +     04   /   VAULT",(-2664,615,298),18)
    s.box(g,"warm",(-2680,634,317),(202,4,5),.5)
    for i in range(6):
        x=-2694+i*32
        s.box(g,"tread",(x,534,6),(30,258,12),1)
    s.collider(g,(-2614,534,6),(192,258,12))


def build(s):
    wharf(s)
    courtyard(s)
