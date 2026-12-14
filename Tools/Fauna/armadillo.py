"""Saltback. Nine flexible courses of mineral scutes between two broad shields.

Centimetres, +X forward, +Y left. The pivot for each limb is inside its girdle.
"""
from math import sin, cos, radians

from fauna_geo import ball, tube, loft, shard
from station_geometry import add, mul


# Section through the shoulders, high lumbar arch and the broad pelvic cap.
# Each station gives x, equator height, half breadth, and rise to the crown.
PROFILE = [(-47, 27, 3, 4), (-45, 28, 10.6, 11.4), (-41, 28.8, 16, 15.8),
           (-34, 29, 20.8, 18.6), (-27, 29, 22.1, 20.7), (-20, 29, 22.5, 22.3),
           (-9, 29, 22.2, 23.5), (4, 29, 21.1, 21.9), (13, 29, 20.4, 19.9),
           (20, 29, 19.5, 18.7), (26, 29, 17.4, 16.7), (31, 28.5, 13.1, 12.9),
           (33, 28, 9, 9.2)]


def _back(x, angle, lift):
    """Map an offset in the scute lattice onto the actual elliptical back."""
    for a,b in zip(PROFILE, PROFILE[1:]):
        if x <= b[0]:
            t = (x-a[0])/(b[0]-a[0])
            z,w,h = (i+t*(j-i) for i,j in zip(a[1:], b[1:]))
            phi = radians(angle)
            return x, (w+lift)*sin(phi), z+(h+lift)*cos(phi)
    raise ValueError(x)


def _scute(s, x, span, angle, step, size, mineral, fluted):
    # Chamfered pentagonal trailing lip. Raised towards the rear, so consecutive
    # plates nest like shingles and the seam remains visible in grazing light.
    border = ((-.61, 0), (-.36, -.48), (.32, -.48), (.51, 0), (.32, .48), (-.36, .48))
    vertices = []
    for k, h in ((1, -.73), (1, .68), (.78, 1.16)):
        for u,v in border:
            vertices.append(_back(x+span*k*u, angle+step*k*v, (h-.93*u)*size))
    vertices.append(_back(x-span*.18, angle, 1.66*size))
    faces = [tuple(reversed(range(6)))]
    for j in (0, 6):
        for i in range(6):
            a,b = j+i, j+(i+1)%6
            faces.append((a,b,b+6,a+6))
    faces.extend((12+i,12+(i+1)%6,18) for i in range(6))
    g = s.groups["Body"]
    first = len(g.faces)
    s.prism("Body", "bone", vertices, faces)
    for i in range(6):
        rim = "paper" if i in (0,4,5) else "canvas"
        face = "white" if mineral and i in (0,1,5) else "paper"
        if fluted and i in (2,3):
            face = "canvas"
        for j, mat in ((7+i, rim), (13+i, face)):
            if mat not in g.slots:
                g.slots.append(mat)
            g.indices[first+j] = g.slots.index(mat)


def _shell(s):
    s.pivot("Body", (0,0,0))
    # Skin remains visible beneath the arched lip over the fore- and hindlegs.
    loft(s, "Body", "ochre", [(-46,0,25,3,4), (-42,0,25,12.7,11.2),
        (-34,0,25,18.7,14.8), (-21,0,24,20,14.2), (-4,0,23,18.4,13.1),
        (15,0,24.6,17.1,13.6), (27,0,25,14,12.3), (34,0,25,9,8)], n=16)
    # Joined curved backing stops the thin inter-band gaps reading as holes.
    rings = [[_back(x, (i-9)*12, -.24) for i in range(19)]+[(x, 0, z-5)]
             for x,z,_,_ in PROFILE]
    verts = [v for row in rings for v in row]
    faces = []
    for j in range(len(rings)-1):
        for i in range(20):
            a,b = 20*j+i, 20*j+(i+1)%20
            faces.append((a,a+20,b+20,b))
    faces.extend((tuple(range(20)),tuple(reversed(range(len(verts)-20,len(verts))))))
    s.prism("Body", "bark", verts, faces)
    # Rigid shoulder and pelvis shields have broader, offset tiles.
    panels = [(-43,5.2,7),(-36.5,8,9),(-28.25,8.6,10)]
    panels += [(-22+4.1*j, 4.1, 9) for j in range(9)]
    panels += [(14.6,7.2,10), (21.7,7.1,9), (28.7,6.8,8)]
    for j,(x,width,n) in enumerate(panels):
        span = 216 if 3 <= j <= 11 else 198
        step = span/n
        for k in range(n):
            a = step*(k-(n-1)*.5)
            _scute(s, x, width, a, step, 1.22 if j in (1,2,12,13) else 1.0,
                   (j+k)%3 == 1, j in (0,2,6,10,12,14) or k in (0,n-1))
    # Symmetrical, rearward swept salt inclusions where two growth plates meet.
    for d in (-1,1):
        for x, a, length in [(-35,44,6.2), (-27,48,4.5), (16,46,4.8), (22,43,5.8)]:
            root = _back(x,d*a,.68)
            tip = _back(x-length*.84,d*(a+3),length)
            shard(s, "Body", "white", root, tip, 1.85, 2.18)
            shard(s, "Body", "jade", add(root,(.3,d*.65,-.6)), add(tip,(1,d*.25,-1.3)), 1.4, 1.62)
        for x,a in ((-35,67.5),(-27,69.3),(14.6,69.3),(21.7,67.5)):
            p = _back(x,d*a,1.76)
            ball(s,"Body","jade",p,(1.92,.95,1.44),rot=(d*20,0,0),n=8,rings=4)
            ball(s,"Body","aether",add(p,(.1,d*.76,.34)),(.88,.45,.64),n=8,rings=4)


def _tail(s):
    part = "Tail"
    s.pivot(part, (-41,0,23))
    def path(t):
        return (-41-63*t, 4.3*sin(4.3*t)-2.6*t, 23-17.2*sin(1.75*t))
    # Each annulus flares slightly over the smaller one behind it.
    tube(s, part, "bark", [path(i/16) for i in range(17)],
         [6.9*(1-i/16)**1.18+.46 for i in range(17)])
    for i in range(13):
        t = i/13
        r = (1-t)*6.74+1.03
        tube(s,part,"bone" if i%3 == 2 else "canvas",
             [path(t+u/13) for u in (.03,.29,.84,.95)], [r*.9,r*1.09,r,r*.82])
        p = path(t+.5/13)
        if i < 9:
            shard(s, part, "paper", add(p,(0,0,r*.72)),add(p,(-3.8,0,r+1.26)),r*.55,1.3)
    ball(s,part,"bark",path(1),(.95,.74,.75),n=8,rings=4)


def _ear(s,d):
    # Long, cupped pinna with a dark rolled edge and warm, recessed interior.
    loops = []
    for x,y,z,w,h in [(32,7.5,33,2,2),(32.2,8.6,36,2.75,2.35),(31.7,10.6,41,3.6,2.6),
                      (30.8,12,45,3.14,2),(29.8,12.7,47.5,1.71,1.23),(29,13,48,.53,.58)]:
        section = [(-.26,0),(.8,.72),(.84,.91),(-.2,1),(-.8,.69),(-1,0),
                   (-.8,-.69),(-.2,-1),(.84,-.91),(.8,-.72)]
        loops.append([(x+.85*h*a-d*.53*w*b, d*y+d*.53*h*a+.85*w*b,z) for a,b in section])
    faces = [(a,b,b+10,a+10) for j in range(5) for i in range(10)
             for a,b in [(j*10+i,j*10+(i+1)%10)]]
    faces.extend((tuple(reversed(range(10))),tuple(range(50,60))))
    g = s.groups["Head"]
    start = len(g.faces)
    s.prism("Head", "ochre", [p for ring in loops for p in ring],faces)
    for j in range(5):
        for i in (0,1,8,9):
            mat = "bark" if i in (1,8) or j==4 else "carrot"
            if mat not in g.slots:
                g.slots.append(mat)
            g.indices[start+j*10+i] = g.slots.index(mat)


def _head(s):
    p = "Head"
    s.pivot(p, (26,0,27.8))
    loft(s,p,"ochre",[(22,0,26.4,7,7), (27,0,26.6,10.1,10.3), (32,0,27.2,11,10.1),
                       (37,0,26.8,10.1,9), (42,0,25,7.7,7.1), (48,0,22.2,5,5.2),
                       (54,0,20.8,3.9,3.7), (57.4,0,20.3,3.4,3.3)], n=16)
    loft(s,p,"straw",[(33,0,20.5,7.3,3.6), (41,0,19.7,6.3,2.97),
                       (50,0,18.6,4.4,2.2), (56,0,18.7,2.83,1.33)])
    # Median head shield narrows into a keeled ridge over the nasal bridge.
    loft(s,p,"canvas",[(26,0,34,3.6,2.6),(30,0,35.7,6.2,3.1),(36,0,35,6.8,2.8),
                        (42,0,30.6,5.75,2.5),(48,0,26.2,3.6,1.85),(53,0,23.6,1.7,1.04)])
    for a,b in [((28,0,37.2),(35,0,38.7)),((34.6,0,38),(43,0,32.8)),((42,0,32.8),(49,0,27.6))]:
        tube(s,p,"paper",[a,add(mul(add(a,b),.5),(0,0,.38)),b],[1.35,1.78,.34],n=7)
    ball(s,p,"bark",(57.35,0,20.6),(2.55,3.95,3.13),rot=(0,-13,0))
    for d in (-1,1):
        _ear(s,d)
        r = (0,11,d*62)
        ball(s,p,"carrot",(37.7,d*8.36,28.3),(1.92,4.5,3.65),r)
        ball(s,p,"bark",(38.4,d*8.77,28.8),(1.66,3.15,2.43),r)
        ball(s,p,"old_paint",(38.73,d*9.34,28.95),(1.39,2.28,1.94),r)
        ball(s,p,"ink",(38.95,d*9.7,29.22),(1.23,1.94,1.74),r)
        ball(s,p,"white",(39.91,d*10.46,29.91),(.44,.47,.47),n=8,rings=4)
        tube(s,p,"paper",[(35.2,d*9.4,31.5),(37.8,d*9.1,32.1),
                           (40.5,d*7.9,31),(42.4,d*6.6,29.3)],[.64,1,.89,.2],n=7)
        tube(s,p,"bark",[(43,d*5.87,21.55),(48.6,d*4.69,20.07),
                          (54.1,d*3.85,19.63),(57.38,d*3.6,19.7)],[.08,.24,.18,.13],n=6)
        ball(s,p,"ink",(59.23,d*1.78,21.32),(.57,.94,.77),(0,-12,d*25),n=8,rings=5)
        for i in range(3):
            ball(s,p,"bone",(33.5-i*1.26,d*(10.69-i*.1),26.8-i*1.24),
                 (.63,.4,.53),n=6,rings=4)


def _leg(s, p, d, front):
    # Opposite elbow and hock flexion, low stance and heavy curved digging nails.
    x = 18.6 if front else -28.5
    y = 13.8
    s.pivot(p, (x,d*y,23.8))
    bend = -1 if front else 1
    tube(s,p,"ochre", [(x,d*y,26), (x+2*bend,d*15,20.5), (x+4*bend,d*16.3,14.7),
         (x-1*bend,d*16.9,9), (x-2*bend,d*16.4,4.1)],
         [(6,8),(6.45,8.45),(5.6,6),(4.2,4.8),(3.4,3.65)])
    foot = x-2*bend
    ball(s,p,"bark",(foot+2.8,d*16.35,3.7),(6.46,4.49,3.12),n=12,rings=6)
    for j in range(4 if front else 5):
        v = j-(1.5 if front else 2)
        y = 16.3+v*(2.35 if front else 1.91)
        x0 = foot+6.05-abs(v)*.82
        y1 = y+v*.96
        length = (7.4 if front else 4.7)-abs(v)*1.21
        ball(s,p,"ochre",(x0,d*y,3.39),(3,1.53,2.14),n=8,rings=4)
        tube(s,p,"paper" if front else "bone",[(x0+1,d*y,3.33), (x0+length*.55,d*y1,3.47),
             (x0+length,d*(y1+.24*v),2.07), (x0+length+.68,d*(y1+.44*v),.17)],
             [(1.22,1.5),(1.03,1.21),(.67,.7),(.135,.145)],n=7)
    for i in range(2):
        ball(s,p,"carrot",(x+(1-i*1.6)*bend,d*(21-i*.4),15-i*3.1),(3.6-i*.6,1.32,1.8),
             rot=(0,-bend*24,0),n=8,rings=4)
    g = s.groups[p]
    floor = min(z for x,y,z in g.vertices)
    g.vertices[:] = [(x,y,z-floor) for x,y,z in g.vertices]


def build(s):
    _shell(s)
    _head(s)
    _tail(s)
    for suffix, d in (("L",1), ("R",-1)):
        _leg(s, "F"+suffix, d, True)
        _leg(s, "B"+suffix, d, False)
