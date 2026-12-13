"""The insulated seed room, in station centimetres. Static specimens never represent stock."""
from math import cos, sin, tau
from random import Random


ROOM = "SeedRoomEnvelope"
BENCH = "SeedSamplingBench"


def _tube(s, material, points, radius, group=ROOM):
    for a,b in zip(points,points[1:]):
        s.cyl(group, material, a, b, radius, 8)


def _sprout(s, rng, x, y, z, h):
    """Bent stem and tapering leaves. The raised rib and folded underside catch opposite light."""
    tilt = rng.uniform(-3.5, 3.5)
    def stem(t):
        return x+tilt*t*t, y+1.6*sin(t*3.4), z+t*h
    _tube(s, "leaf", [stem(t) for t in (0,.33,.65,1)], .43)
    angle = rng.random()*tau
    for i in range(7):
        angle += 2.4
        dx,dy = cos(angle),sin(angle)
        ax,ay,az = stem(.24+.122*i)
        length = rng.uniform(13,17)*(1-.075*i)
        lift = rng.uniform(5,9)+i*.7
        width = rng.uniform(2.9,4.6)*(1-.058*i)
        pts = [(ax,ay,az)]
        for t,w,rise in ((.28,.71,.61),(.60,1,1),(.83,.60,.96)):
            cx,cy,cz = ax+t*dx*length,ay+t*dy*length,az+rise*lift
            pts.extend([(cx-dy*width*w,cy+dx*width*w,cz-.65),
                        (cx,cy,cz+.46),
                        (cx+dy*width*w,cy-dx*width*w,cz-.94),
                        (cx,cy,cz-.33)])
        pts.append((ax+dx*length,ay+dy*length,az+lift*(.54+i*.074)))
        faces = []
        for j in range(4):
            p,q = 1+j,1+(j+1)%4
            faces.extend([(0,p,q),(p,p+4,q+4,q),(p+4,p+8,q+8,q+4),(q+8,p+8,13)])
        # Looking down the stem-to-tip axis, the upper surfaces point towards the lamps.
        s.prism(ROOM,"leaf",pts,[face[::-1] for face in faces])


def _culture_chamber(s):
    """Twin backlit specimen drawers on a tall enamelled refrigeration base."""
    g = ROOM
    rng = Random(82)
    s.collider(g,(-834,351,113),(82,190,226))
    s.marker("Observation",(-704,294,125))
    s.box(g,"rubber",(-836,351,6),(65,169,12),1)
    s.box(g,"patina",(-838,351,39),(74,185,56),2.1)
    for y in (307,395):
        s.box(g,"rubber",(-800,y,40),(3,84,48))
        s.box(g,"enamel",(-798,y,40),(3,83,46),.8)
        s.box(g,"dark",(-796,y,54),(2,28,5))
        s.box(g,"steel",(-794,y,55),(3,29,2))
    for y in range(279,340,6):
        s.box(g,"ink",(-796.2,y,31),(1.4,2.8,15))
    s.box(g,"enamel",(-872,351,138),(6,184,147))
    for y in (262,440):
        s.box(g,"enamel",(-837,y,140),(74,7,146))
        s.box(g,"steel",(-799,y,140),(4,8,146))
    for z in (68,138,208):
        s.box(g,"steel",(-836,351,z),(76,185,5),.8)
        s.box(g,"patina",(-798,351,z),(3,185,6))
    for level,z in enumerate((71,141)):
        for y in range(281,435,29):
            s.box(g,"zinc",(-868,y,z+34),(3,1.6,61))
        # Shrouded light, shallow service pan, intermittent tray numbers.
        s.box(g,"ink",(-837,351,z+62),(28,154,5))
        s.box(g,"frost",(-837,351,z+59),(22,149,1.5))
        s.box(g,"dark",(-836,351,z+2),(55,157,5),1)
        s.box(g,"zinc",(-808,351,z+4),(2,157,8))
        for j,py in enumerate((295,332,370,407)):
            px = -833+rng.uniform(-6,3)
            s.cyl(g,"patina",(px,py,z+4),(px,py,z+14),11,10)
            s.cyl(g,"enamel",(px,py,z+13),(px,py,z+16),12,10)
            s.cyl(g,"ink",(px,py,z+16),(px,py,z+16.4),10.3,10)
            _sprout(s,rng,px,py,z+16,rng.uniform(13,28))
            s.box(g,"paper",(px+11,py,z+10),(1,8,5))
            s.box(g,"orange" if j==2-level else "blue",(-806,py,z+5),(1,14,4))
        # Offset sliding panes with a thin metal lip and positive hold-downs.
        for py,px in ((310,-802),(392,-800.5)):
            s.box(g,"glass",(px,py,z+32),(1,89,65))
            s.box(g,"steel",(px+1,py+42,z+32),(2,2,65))
            for pz in (z+24,z+41):
                s.cyl(g,"steel",(px,py+36,pz),(-795,py+36,pz),1.3,8)
            s.cyl(g,"dark",(-795,py+36,z+24),(-795,py+36,z+41),1.3,8)
    s.box(g,"patina",(-837,351,217),(74,184,14),1.1)
    s.box(g,"rubber",(-800,351,217),(3,176,11))
    s.text(g,"enamel","V-03   /   OBSERVATION",(-798,351,217),6,"right")
    for y,mat in ((426,"frost"),(417,"signal"),(408,"dark")):
        s.cyl(g,mat,(-799,y,217),(-797,y,217),2.3,8)
    for y,mat,r in ((277,"steel",4),(297,"brass",2.8),(310,"rubber",2)):
        _tube(s,mat,[(-849,y,224),(-849,y,242),(-854,y,250),(-866,y,256),(-866,y,295)],r)
        for z in (228,238,275):
            x = -849 if z<250 else -866
            s.cyl(g,"zinc",(x,y,z-1.3),(x,y,z+1.3),r+1.2,8)


def _scope(s):
    """A worn binocular inspection stand with a gooseneck lamp and a movable specimen stage."""
    g = BENCH
    x,y = -836,204
    s.collider(g,(x,y,46),(78,97,92))
    for px in (x-30,x+30):
        for py in (y-38,y+38):
            s.box(g,"rubber",(px,py,2),(8,8,4))
            s.box(g,"steel",(px,py,46),(5,5,86))
        s.box(g,"dark",(px,y,23),(5,80,4))
    s.box(g,"patina",(x,y,80),(65,81,17),1)
    s.box(g,"enamel",(x,y,90),(78,97,4),1)
    s.box(g,"rubber",(x,y,93),(52,69,2))
    s.box(g,"enamel",(x,y,96),(35,34,4),1.4)
    s.cyl(g,"steel",(x-13,y,98),(x-13,y,138),2.5,10)
    s.box(g,"patina",(x-5,y,133),(20,9,8),1.1)
    for side in (-1,1):
        s.cyl(g,"dark",(x-12,y+side*3,133),(x-12,y+side*9,133),3.7,12)
        s.cyl(g,"brass",(x-12,y+side*9,133),(x-12,y+side*10,133),2.1,10)
        a,b = (x+2,y+side*3,135),(x+12,y+side*3.7,145)
        s.cyl(g,"ink",a,b,2.6,10)
        s.cyl(g,"rubber",b,(b[0]+2,b[1],147),3.1,10)
    s.cyl(g,"enamel",(x+2,y,123),(x+2,y,137),6.1,12)
    s.cyl(g,"dark",(x+2,y,121),(x+2,y,124),6.4,12)
    for dy in (-3,3):
        s.cyl(g,"brass",(x+2,y+dy,115),(x+2,y+dy,121),2.3,8)
    s.box(g,"steel",(x+2,y,102),(21,21,8))
    s.box(g,"ink",(x+2,y,107),(23,24,2))
    s.box(g,"glass",(x+2,y,108.4),(7,14,.8))
    s.cyl(g,"frost",(x+2,y,108),(x+2,y,108.45),1.9,8)
    for py in (y+25,y-24):
        s.cyl(g,"steel",(x+3,py,94),(x+3,py,95),8,12)
        s.cyl(g,"glass",(x+3,py,95),(x+3,py,99),8,12)
        for i in range(7):
            angle = tau*i/7
            u,v = x+3+4.6*cos(angle),py+4.6*sin(angle)
            s.cyl(g,"canvas",(u,v,95),(u,v,96.5),1.1,6)
    _tube(s,"rubber",[(x-24,y+25,94),(x-24,y+25,134),(x-20,y+21,145),
                       (x-13,y+16,150),(x-2,y+15,150)],1.5,g)
    s.box(g,"dark",(x-1,y+15,149),(19,9,4),1)
    s.box(g,"frost",(x-1,y+15,146.4),(15,7,1.2))


def _cooler(s):
    """Insulated ceiling panels, two circular return fans and the service manifold."""
    g = ROOM
    for x in (-781,-594,-407):
        for y in (235,455):
            s.box(g,"enamel",(x,y,294),(183,216,4))
    for x in (-835,-401):
        s.box(g,"dark",(x,232,290),(26,166,5))
        for y in range(157,310,7):
            s.box(g,"steel",(x,y,287),(24,3.1,3),rot=(26,0,0))
    for x in (-499,-696):
        s.box(g,"steel",(x,273,289),(32,127,6))
        s.box(g,"rubber",(x,273,285),(28,123,3))
        s.box(g,"frost",(x,273,283),(22,116,2))
        for y in (230,272,314):
            s.box(g,"steel",(x,y,281),(27,2.6,2.5))
    for x in (-743,-449):
        s.box(g,"patina",(x,539,256),(146,68,72),2.4)
        s.box(g,"enamel",(x,503,255),(145,6,65),1.4)
        for xx in (x-33,x+33):
            s.cyl(g,"rubber",(xx,501,255),(xx,498,255),28,20)
            for j in range(7):
                a = tau*j/7
                s.box(g,"steel",(xx+14.5*cos(a),496,255+14.5*sin(a)),(21,3,8),
                      rot=(0,-360*j/7-22,0))
            s.cyl(g,"zinc",(xx,499,255),(xx,493,255),7,12)
            for j in range(12):
                a = tau*j/12
                s.beam(g,"dark",(xx,491,255),(xx+28*cos(a),491,255+28*sin(a)),1.1,1.1)
            for r in (13,20,27.5):
                _tube(s,"dark",[(xx+r*cos(tau*i/16),490,255+r*sin(tau*i/16))
                                for i in range(17)],.65)
            for dx in (-15,15):
                for dz in (-23,23):
                    s.cyl(g,"dark",(xx+dx,500,255+dz),(xx+dx,491,255+dz),1.4,7)
    for z,mat in ((259,"brass"),(276,"steel")):
        s.cyl(g,mat,(-674,541,z),(-519,541,z),4,10)
        for x in (-663,-527):
            s.cyl(g,"dark",(x-3,541,z),(x+3,541,z),6,10)
    # Leave slots clear either side of the cabinet light's existing mounting feet.
    for x in (-743,-453):
        s.box(g,"patina",(x,535,196),(146,76,18),1)
        s.box(g,"dark",(x,496,196),(142,3,14))
        for i in range(-3,5):
            s.box(g,"steel",(x+i*6,493.5,196),(2,2,10))
        s.box(g,"paper",(x-43,494,196),(39,1.5,10))
        s.text(g,"ink","01-A" if x<-600 else "01-B",(x-43,492.9,196),6)
        for px,mat in ((x+48,"signal"),(x+57,"frost")):
            s.cyl(g,mat,(px,495,196),(px,492,196),2.4,8)


def build(s):
    _culture_chamber(s)
    _scope(s)
    _cooler(s)
