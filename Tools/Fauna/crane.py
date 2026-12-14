"""Sail crane in level flight. X forward, Y left, wings in two articulating spans.

Coordinates are in cm. The tapered flight feathers have a cambered upper vane,
an underside and a swept shaft. The final primary tips separate in a fan.
"""
from math import hypot

from fauna_geo import ball, loft, shard, tube
from station_geometry import add, mul, sub


def _surface(s, part, rows, colour):
    """Closed ring strips with a choice of material per strip and side."""
    g = s.groups[part]
    m, n = len(rows), len(rows[0])
    start = len(g.vertices)
    g.vertices.extend(v for row in rows for v in row)

    def face(mat, ids):
        if mat not in g.slots:
            g.slots.append(mat)
        g.faces.append(tuple(start+v for v in ids))
        g.indices.append(g.slots.index(mat))

    for j in range(m-1):
        for i in range(n):
            a,b = n*j+i,n*j+(i+1)%n
            face(colour(j,i), (a,b,b+n,a+n))
    face(colour(0,0), reversed(range(n)))
    face(colour(m-2,0), range(n*(m-1),n*m))


def _feather(s, part, a, b, width, bow, palette, high=1.55, curl=0):
    """A broad inner web, a narrow outer one, and a fine tip bent by the air."""
    delta = sub(b,a)
    length = hypot(*delta[:2])
    side = (-delta[1]/length,delta[0]/length,0)
    # The same profile also gives full colour from below, the player's view.
    sections = ((.0,.32,.48), (.29,.96,.88), (.62,1,.71),
                (.83,.79,.55), (.95,.46,.3), (1,.066,.086))
    rows = []
    for t,w,h in sections:
        centre = add(add(a,mul(delta,t)),mul(side,bow*4*t*(1-t)))
        centre = add(centre,(0,0,high*4*t*(1-t)+curl*t*t*t))
        ring = []
        for v,z in ((1,0),(.13,.91),(-.12,1),(-1,-.14),(-.09,-.61),(.11,-.59)):
            ring.append(add(add(centre,mul(side,width*w*v)), (0,0,h*high*z)))
        rows.append(ring)

    def colour(j, i):
        root, middle, tip, shaft = palette
        if i in (1,4) and j in (1,2):
            return shaft
        return root if j==0 else middle if j==1 else tip
    _surface(s,part,rows,colour)


def _body(s):
    s.pivot("Body", (0,0,0))
    loft(s, "Body", "enamel", [(-39,0,2,2,2.5),(-34,0,1,6,5.8),(-25,0,-.6,9.6,8.6),
         (-14,0,-1,12,11.9),(0,0,-.5,14,13.6),(10,0,.8,13.7,13.1),(19,0,2.3,11.8,10.8),
         (25,0,3,8.7,7.1),(28,0,3,5.6,5)],n=16)
    loft(s, "Body", "white", [(-36,0,4,3,3.3),(-23,0,6.7,9.2,5.4),
         (-7,0,8,12.4,6.53),(9,0,9.8,10.5,5.1),(21,0,10,5.5,3.3)])
    for d in (-1,1):
        # Scapular lappets extend over the bases of both wings.
        for j in range(5):
            a = (16-j*3, d*(3.5+1.9*j), 12.3-j*1.01)
            b = (-30-j*3, d*(9+3.4*j), 8-j*.87)
            _feather(s,"Body",a,b,4.6,-d*3.3,("white","enamel","paper","white"),2.1)
        for j in range(3):
            _feather(s,"Body",(9-j*4,d*(6+1.7*j),-7.2+j*1.35),
                     (-24-j*4,d*(6.8+j*2.27),-8+j*2),3.23,d*1.46,
                     ("paper","enamel","white","paper"),1.03)
        # A crane trails its shins behind the tail; keep the tibiotarsus thick
        # where it leaves the body and the ankle and toes cleanly separated.
        tube(s,"Body","paper",[(-7,d*6,-5),(-15,d*6.5,-8),(-23,d*6.7,-8.4),
             (-31,d*6.35,-7.75)],[4.3,5.47,4.2,2.1])
        tube(s,"Body","ink",[(-27,d*6.53,-8),(-34,d*6.14,-7.68),(-54,d*5.8,-6.3),
             (-59,d*5.78,-5.75),(-66,d*5.8,-6.1),(-86,d*6.35,-7.3)],
             [2.12,1.54,1.08,1.43,1.13,.92],n=8)
        ball(s,"Body","jade",(-59,d*5.78,-5.78),(2.71,1.54,1.61),n=8,rings=4)
        ball(s,"Body","ink",(-86.4,d*6.4,-7.37),(2.63,1.74,1.15),n=8,rings=4)
        for j in (-1,0,1):
            x = -104+4.1*abs(j)
            y = 6.4+3.72*j
            tube(s,"Body","ink",[(-86,d*(6.4+j*.57),-7.51),(-92,d*(6.4+j*2.37),-7.59),
                (x+2.18,d*y,-7.7),(x,d*y,-8.9)],[.73,.59,.47,.09],n=6)
        shard(s,"Body","ink",(-85,d*6.12,-7.4),(-87,d*4.81,-10.6),.64,.69)


def _tail(s):
    s.pivot("Tail",(-23,0,2))
    for j in range(-5,6):
        a = (-23, j*1.22, 1.9-.31*abs(j))
        b = (-66+abs(j)*2.85, j*4.73, 5.35-abs(j)*.76)
        _feather(s,"Tail",a,b,4.67,.96*j,("white","enamel","jade" if abs(j)>3 else "paper","white"))
    for j in range(-3,4):
        _feather(s,"Tail",(-23,1.6*j,7),(-52+abs(j)*1.5,5.1*j,7.8-abs(j)*.47),
                 4.6,j*.72,("enamel","paper","white","enamel"))


def _head(s):
    p = "Head"
    s.pivot(p,(18,0,3.2))
    # Long extended neck. The gentle double curve keeps the throat and crop
    # continuous with the chest as the bird looks slightly down while gliding.
    neck = [(13,0,3.26),(22,0,3.6),(28,0,3.3),(35,0,3.1),(44,0,4.8),
            (54,0,7.6),(63,0,9.4),(71,0,10.1),(77,0,10)]
    tube(s,p,"enamel",neck,[(9.7,10.7),(8.5,9.7),(6.8,7.5),(5.3,6.3),(4.46,5.61),
                             (4.3,5.13),(4.3,4.72),(4.8,4.8),(5.1,4.55)],n=12)
    tube(s,p,"jade",[(27,0,7.85),(35,0,7.71),(46,0,9.59),(57,0,12.4),
                      (66,0,13.37),(75,0,13.6)],[2.76,2.07,1.88,1.92,2.17,3],n=8)
    loft(s,p,"enamel",[(68,0,10,3.76,4.54),(73,0,10.6,6.42,6.4),
        (78,0,10.5,7.08,6.8),(83,0,10.4,6.15,5.68),(87,0,9.1,3.72,3.28)],n=14)
    loft(s,p,"carrot",[(64,0,14.4,1,1.25),(71,0,15,4,2.66),(77,0,15.3,5.29,3.11),
                       (82,0,14.6,4.84,2.27),(86.2,0,12,2.84,1.56)])
    # Elongated lower mandible, thin separation and faceted upper bill.
    loft(s,p,"ink",[(83,0,9,4.32,2.45),(87,0,8,3.78,1.62),
                     (101,0,6.95,2.06,.68),(111,0,6.15,.16,.2)],n=8)
    loft(s,p,"ochre",[(84,0,8,3.83,1.38),(88,0,7.1,3.65,1.14),
                       (102,0,6.1,1.68,.65),(110,0,5.97,.31,.21)],n=8)
    loft(s,p,"old_paint",[(83,0,11.23,3.98,2.65),(87,0,10.59,3.99,2.23),
                           (96,0,9,2.88,1.4),(106,0,7.36,1.17,.76),(111.2,0,6.26,.14,.19)],n=8)
    for d in (-1,1):
        # Pendant cheek shield, mandible hinge, eye mask and two fine streamers.
        tube(s,p,"ink",[(68,d*3.26,12.8),(73,d*5.66,11.59),(79,d*6.28,11.18),
             (83,d*5.9,10.83),(87,d*3.53,10.4)],[.68,1.57,2.21,1.6,.39],n=8)
        ball(s,p,"old_paint",(80,d*7.31,11.69),(1.67,1.23,1.66),n=10,rings=5)
        ball(s,p,"ink",(80.33,d*8.04,11.82),(1.17,.89,1.29),n=9,rings=5)
        ball(s,p,"white",(80.78,d*8.68,12.39),(.35,.27,.33),n=7,rings=4)
        ball(s,p,"ink",(88.47,d*3.68,10.67),(1.31,.36,.43),rot=(0,10,-d*9),n=8,rings=4)
        tube(s,p,"carrot",[(83,d*4.51,13.89),(77,d*5.53,15.22),(70,d*5.47,15.86),
             (63,d*6.22,15.51),(54,d*7.75,14.8)],[1.03,1.55,1.58,1.09,.08],n=7)
        tube(s,p,"jade",[(75,d*5.29,9.5),(71,d*5.8,8.39),(64,d*6.03,7.94),
             (54,d*5.68,8.45)],[1.03,1.54,1.29,.1],n=7)
        for j in range(3):
            ball(s,p,"aether",(70-j*2.51,d*(7.15-j*.04),8.71-j*.21),
                 (.78-j*.14,.35,.44),n=7,rings=4)
        tube(s,p,"carrot",[(17,d*5.8,-5.2),(23,d*5.66,-3.63),(29,d*4.01,-3.34),
                            (41,d*2,-.43)],[2.4,2.03,1.65,.24],n=8)


def _wing_base(s, part, d, controls):
    # Root to wrist airfoil. Rings have fullness near the leading edge, a
    # thinner, slightly drooping trailing edge and markings on both surfaces.
    outline = [(1,0),(.98,-.53),(.87,-.91),(.72,-.99),(.47,-.78),(.19,-.55),
               (0,-.48),(.10,.17),(.36,.7),(.67,1.05),(.87,.94),(.97,.51)]
    rings = [[(back+(front-back)*u, y*d, z+h*v) for u,v in outline]
             for y,front,back,z,h in controls]
    if d < 0:
        rings.reverse()

    def plumage(j,i):
        if i in (0,11):
            return "ink"
        if i in (1,10):
            return "carrot"
        if i in (2,9):
            return "paper"
        if i in (5,6):
            return "blue"
        return "enamel"
    _surface(s,part,rings,plumage)


def _wing(s, side, d):
    p,t = "Wing"+side,"Tip"+side
    s.pivot(p,(12,d*10,3))
    s.pivot(t,(19,d*96,10))
    # Proximal wing bends aft at the elbow and comes forward at the wrist.
    _wing_base(s,p,d,[(6,20,-22,3.6,7.27),(18,21,-29,4.13,6.86),
         (32,17,-34,5,6.42),(48,13,-35.6,6.73,5.34),(62,14.75,-32.6,7.89,4.87),
         (79,20.4,-27.44,9.1,4.2),(96,25.8,-21.26,10,3.18),(102,24,-19.3,10.3,2.46)])
    for j in range(15):
        f = j/14
        y = 12.7+81*f
        z = 3.6+6.4*f
        arc = 4*f*(1-f)
        x = 7.8-6.7*arc+5*f
        a = (x,d*y,z-.83)
        b = (-49-8.46*arc+5*f,d*(y+6.57),z-3.88+.14*j)
        _feather(s,p,a,b,6.81,1.75*d,("white","paper","jade" if j>=11 else "white","enamel"),
                 1.67,-.68)
        # Shingled secondaries and a light band of median coverts.
        a = (x+2,d*y,z+3.22-.1*f)
        b = (-32.4-9.26*arc+8.2*f,d*(y+8),z+2.32)
        _feather(s,p,a,b,6.38,d*1.55,("enamel","paper","enamel","white"),1.92)
        if j < 13:
            _feather(s,p,(x+5,d*y,z+3.61),(x-20.75,d*(y+12.72),z+4.57),
                     4.37,d*1.3,("white","carrot","old_paint","paper"),1.62)
    # A second airfoil hides the hinge over a practical range of wrist angles.
    _wing_base(s,t,d,[(89,21.4,-16,9.64,2.99),(98,26.76,-21.43,10.5,3.58),
        (109,29,-18.77,11.4,3.13),(123,30.12,-12.61,12.78,2.18),
        (135,28.1,1,13.87,1.45),(142,25,12,14.39,.93)])
    # Each primary has its own length, shaft direction, sweep and upturned
    # finger. A staggered fan opens clear slits between the tips on a downbeat.
    fan = [(-13,92,-45,105,8.6),(-11,94,-49,116,9.5),(-9,96,-49,129,10.4),
           (-6,99,-46,142,11.7),(-2,103,-41,155,13.1),(1,105,-33,168,14.86),
           (4,107,-23,179,16),(7,110,-11,187,17),(10,113,2,189.58,17.5),
           (13,114.5,14,186,17.5),(17,115,24,177,17.35),(21,114,30,163,16.31)]
    for j,(x,y,tx,ty,h) in enumerate(fan):
        base = (x,d*y,9.3+(y-90)*.081-j*.12)
        tip = (tx,d*ty,h)
        bow = d*(-3.4 if j<4 else -5.5)
        width = 7.21 if 2<=j<=9 else 6.23
        _feather(s,t,base,tip,width,bow,("white","jade","ink","blue"),1.78,2.72+.63*j)
        # Strong pattern on both sides of the primary coverts; the pronounced
        # dark distal field remains legible against a bright sky.
        mid = add(base,mul(sub(tip,base),.565))
        for k in (-1,1):
            offset = (0,0,k*2.13)
            a = add(base,offset)
            b = add(mid,(1.96, d*1.2, k*2.27+1.33))
            _feather(s,t,a,b,width*.87,bow*.51,("paper","enamel","blue","paper"),1.21)
    for j in range(5):
        a = (20-j*4.54, d*(93.5+j*2.3), 12.1)
        b = (24-j*5.79, d*(133-j*2.8), 15.69)
        _feather(s,t,a,b,4.57,-d*1.32,("paper","carrot","old_paint","paper"),1.11)
    for k in (-1,1):
        for j in range(3):
            point = (16-5.8*j,d*(101.5-2.8*j),10.86+k*3.6)
            ball(s,t,"jade",point,(2.93,4.37,1.48),rot=(0,0,-d*28),n=9,rings=4)
            ball(s,t,"aether",add(point,(0,0,k*1.19)),(1.35,2.58,.64),rot=(0,0,-d*28),n=8,rings=4)


def build(s):
    _body(s)
    _tail(s)
    _head(s)
    _wing(s, "L", 1)
    _wing(s, "R", -1)
