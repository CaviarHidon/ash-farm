"""A fractured meteor suspended over a basin of impact glass, in author cm."""
from math import cos, hypot, sin, tau
from random import Random

from station_geometry import add, cross, mul, sub, unit


GROUP = "Crater"
CX, CY = 12700, -12400
CORE = (CX+440, CY-440, 1340)


def _point(x, y, a, r):
    return x + cos(a)*r, y + sin(a)*r


def _mix(a, b, t):
    return add(mul(a, 1-t), mul(b, t))


def _segment(s, mat, a, b, r, taper):
    """Continuous vein with a triangular section."""
    axis = unit(sub(b,a))
    v = unit(cross(axis, (0,1,0) if abs(axis[2]) > .98 else (0,0,1)))
    w = cross(axis,v)
    verts = [add(p, add(mul(v,size*cos(t)), mul(w,size*sin(t))))
             for p,size in ((a,r),(b,taper)) for t in (0,tau/3,2*tau/3)]
    s.prism(GROUP,mat,verts,[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)])


def _cleft(x, y, z):
    # Shared cuts are displaced before the blocks separate, so opposing
    # faces interlock. Compress corners like a pillow, with an eroded crown.
    dx = .11*sin(5*y+2*z)+.035*cos(7*z+x*4)
    dy = .085*cos(3*z-6*x)+.05*sin(y-8*z)
    dz = .125*sin(3*x+2*y)+.041*cos(5*y-3*x)
    u = x*(1-.135*(y*y+z*z)-.11*abs(z))
    v = y*(1-.138*(x*x+z*z)-.09*abs(z))
    w = z*(1-.155*(x*x+y*y))
    return (760*(u+dx+.21*z), 720*(v+dy-.12*z), 960*(w+dz))


def _meteor(s, rng):
    """Twelve complete solids. Nested fissures remain visible from underneath."""
    steps = ((-1,.08,1),(-1,-.12,1),(-1,-.31,.35,1))
    for i in range(2):
        for j in range(2):
            for k in range(3):
                ijk = i,j,k
                offset = add(CORE,(125*(2*i-1)+43*(k-1),107*(2*j-1)-22*k,
                                   168*(k-1)+35*(j-i)))
                # The exterior is a dry, pitted crust. Fresh shears reveal
                # indigo interiors, with a narrow border of incandescent glass.
                skin = rng.choice(("basalt","eclipse","basalt"))
                for axis in range(3):
                    for sign in (-1,1):
                        side = ijk[axis]+int(sign > 0)
                        outer = side in (0,len(steps[axis])-1)
                        def vertex(u,v):
                            xyz = []
                            for p in range(3):
                                if axis == p:
                                    xyz.append(steps[p][side])
                                else:
                                    f = u if p==(axis+1)%3 else v
                                    low,high = steps[p][ijk[p]:ijk[p]+2]
                                    xyz.append(low+(high-low)*f)
                            return add(offset,_cleft(*xyz))
                        # Identical subdivisions on all edges, no T-junctions.
                        n = 4
                        grid = [vertex(u/n,v/n) for v in range(n+1) for u in range(n+1)]
                        patches = {}
                        for v in range(n):
                            for u in range(n):
                                a = (n+1)*v+u
                                b,c,d = a+1,a+n+2,a+n+1
                                faces = ((a,b,c),(c,d,a)) if (v+u+k)%2 else ((a,b,d),(d,b,c))
                                for face in faces:
                                    if outer:
                                        mat = rng.choice((skin,skin,skin,"basalt","eclipse","geode"))
                                    else:
                                        mat = rng.choice(("geode","geode","jade","eclipse"))
                                        if (u in (1,2) and v in (1,2)) and rng.random()<.52:
                                            mat = "lilac" if k != 0 else "aether"
                                    patches.setdefault(mat,[]).append(face if sign > 0 else face[::-1])
                        for mat,faces in patches.items():
                            s.prism(GROUP,mat,grid,faces)
                        if outer:
                            continue
                        # Thin light leaks along the broken lips, not a full
                        # outline. Shared endpoints meet the opposing facets.
                        for border in range(2):
                            p = (axis+1+border)%3
                            end = ijk[p] == len(steps[p])-2
                            if not (end or ijk[p]==0) or rng.random()<.32:
                                continue
                            edge = [grid[(n+1)*t+int(end)*n if not border
                                         else int(end)*n*(n+1)+t] for t in range(n+1)]
                            for q in range(n):
                                _segment(s,"aether" if k==0 else "lilac",edge[q],edge[q+1],
                                         5+9*sin(q*tau/8),5+9*sin((q+1)*tau/8))
    # A few weathered, gilded fragments of a broken gimbal.
    u = unit((1,.72,.1))
    v = unit(cross(unit((-.30,.24,.87)),u))
    def at(t,r):
        return add(CORE,add(mul(u,cos(t)*r),mul(v,sin(t)*r)))
    for i in range(72):
        if 5<=i<14 or 30<=i<43 or 58<=i<64:
            continue
        a,b = tau*i/72,tau*(i+1)/72
        s.beam(GROUP,"brass",at(a,1203),at(b,1203),19,29)
        if i%4:
            _segment(s,"amber_arc",at(a,1221),at(b,1221),4,4)
        if i%6==0:
            s.beam(GROUP,"eclipse",at(a,1155),at(a,1232),44,41)
            s.beam(GROUP,"brass",at(a,1230),at(a,1264),19,16)


def _shard(s,rng,x,y,z,h,r,tilt,heading,stone):
    """Unequal prism faces, stepped refraction bands and an off-centre point."""
    n = 6 if h > 176 else 5
    a = rng.random()*tau
    rim = [(cos(a+i*tau/n)*r, sin(a+i*tau/n)*r*rng.uniform(.76,1.06),
            rng.uniform(-.067,.055)) for i in range(n)]
    drift = h*tilt
    def level(t,size):
        return [(x+dx*size+drift*t*cos(heading),
                 y+dy*size+drift*t*sin(heading), z+h*(t+dz)) for dx,dy,dz in rim]
    rings = [level(-.14,1.05),level(.76,.84),level(.88,.68)]
    light = "aether" if stone=="jade" else "lilac"
    tip = (*_point(x+r*.17,y-r*.11,heading,drift), z+h*1.07)
    s.prism(GROUP,"basalt",rings[0],[tuple(reversed(range(n)))])
    for i in range(n):
        j=(i+1)%n
        mat = rng.choice((stone,stone,stone,"eclipse","jade" if stone=="geode" else "geode"))
        for q,(bottom,top) in enumerate(zip(rings,rings[1:])):
            s.prism(GROUP,mat if not q else stone,[bottom[i],bottom[j],top[j],top[i]],
                    [(0,1,2),(0,2,3)])
        s.prism(GROUP,stone if i%3 else ("blue" if stone=="jade" else "patina"),
                [rings[2][i],rings[2][j],tip],[(0,1,2)])
    if h>175:
        for i in (0,3):
            p = _mix(rings[0][i],rings[1][i],rng.uniform(.15,.56))
            _segment(s,light,p,rings[1][i],1.3,r*.047)
            _segment(s,light,rings[1][i],rings[2][i],r*.047,r*.033)
            _segment(s,light,rings[2][i],tip,r*.033,.8)
        # A partial band tapers diagonally across adjacent prism faces.
        if h>390:
            for i in (1,2,3):
                def edge(j):
                    return _mix(rings[0][j],rings[1][j],.35+.112*j)
                _segment(s,light,edge(i),edge(i+1),r*.022,1.3)

def _outcrop(s,rng,x,y,z,r,h,angle,mat):
    n = 7 if r>135 else 5
    ring = []
    for i in range(n):
        a = tau*i/n
        u = r*rng.uniform(.85,1.06)*cos(a)
        v = r*rng.uniform(.49,.78)*sin(a)
        ring.append((u*cos(angle)-v*sin(angle), u*sin(angle)+v*cos(angle),
                     rng.uniform(-.13,.13)))
    def row(t,size):
        return [(x+u*size,y+v*size,z+h*(t+dz)) for u,v,dz in ring]
    base = row(-.38,1)
    shoulder = row(.55,.9)
    cap = row(.91,.57)
    belt = [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    s.prism(GROUP,"basalt" if r>135 else mat,base+shoulder,
            [tuple(reversed(range(n))),*belt])
    s.prism(GROUP,mat,shoulder+cap,belt)
    s.prism(GROUP,mat,cap+[(x,y,z+h*1.06)],[(i,(i+1)%n,n) for i in range(n)])


def _clear(x,y,d):
    # The entire two-legged approach is 5.2 m wide, including the elbow.
    dx,dy = x-CX,y-CY
    return (hypot(dx,dy)+d<4180 and
            (abs(dy)>270+d or dx>270+d) and
            (abs(dx)>270+d or dy< -270-d))


def _forest(s,rng,ground):
    # Leave framed views from the western trail, the northern ridge and the
    # diagonal towards the depot. The tallest clusters line the far wall.
    for a,d,h,r in ((.10,2960,2570,495),(.73,3140,1490,389),
                    (1.27,2860,1270,278),(1.92,3510,1570,341),
                    (2.30,2610,615,195),(2.87,2260,965,213),
                    (3.39,3110,1530,316),(3.77,2660,1080,270),
                    (4.31,3300,1985,420),(4.92,3090,2770,407),
                    (5.52,3210,1490,290),(5.84,2840,1640,333)):
        x,y = _point(CX,CY,a,d)
        z = ground(x,y)
        stone = rng.choice(("geode","geode","jade"))
        _shard(s,rng,x,y,z,h,r,.11,a+.53,stone)
        if _clear(x,y,r*1.35):
            _outcrop(s,rng,x,y,z,r*1.26,h*.19,a+1.66,"shale")
        for _ in range(12):
            b=rng.uniform(0,tau)
            u,v = _point(x,y,b,r*rng.uniform(.77,1.89))
            height = h*rng.uniform(.135,.66)
            width = height*rng.uniform(.13,.26)
            tilt = rng.uniform(.15,.49)
            if _clear(u,v,1.2*width+height*tilt):
                _shard(s,rng,u,v,ground(u,v),height,width,tilt,b,stone)
    # The inner slope bears a second generation of small cleaved nodules.
    for _ in range(112):
        a = rng.uniform(0,tau)
        d = rng.uniform(800,3810)
        x,y = _point(CX,CY,a,d)
        r = rng.uniform(47,272)
        if not _clear(x,y,r*1.2):
            continue
        _outcrop(s,rng,x,y,ground(x,y),r,r*rng.uniform(.40,1.16),
                 a+1.42, rng.choice(("shale","basalt","basalt","eclipse")))
        if rng.random() < .48:
            for k in range(3):
                u,v = _point(x,y,2.1*k+a,r*rng.uniform(.62,1.37))
                height = r*rng.uniform(.6,1.95)
                if _clear(u,v,height*.74):
                    _shard(s,rng,u,v,ground(u,v),height,height*.21,.41,a+2*k,
                           "jade" if a<tau/2 else "geode")
    for i in range(160):
        a = rng.uniform(0,tau)
        x,y = _point(CX,CY,a,rng.uniform(468,3950))
        r = rng.uniform(11,81)
        if _clear(x,y,r*1.24):
            _outcrop(s,rng,x,y,ground(x,y),r,r*.52,a,rng.choice(("basalt","eclipse","shale")))


def _impact(s,rng,z):
    # Low relief, four centimetres at most. The obsidian and mineral seams
    # follow the same impact rays, tapering before the edge of the scar.
    def point(a,r,h):
        return (*_point(CX,CY,a,r),z+h)
    n = 63
    for i in range(n):
        a,b = i*tau/n,(i+1)*tau/n
        if rng.random()<.22:
            continue
        inner = rng.uniform(142,340)
        end = rng.uniform(605,1350)
        outer = max(442,end*.69)
        s.prism(GROUP,"basalt",[point(a,inner,1),point(a+.016,outer,.8),point(a+.013,end,.8),
                                point(b-.018,outer*.66,1.1),point(b-.025,278,.9)],
                [(0,1,3),(1,2,3),(0,3,4)])
        if i%3==0:
            s.prism(GROUP,"lilac" if i%2 else "aether",
                    [point(a+.022,inner+36,1.8),point(a+.018,end*.72,1.7),
                     point(a+.043,inner+21,1.9)],[(0,1,2)])
    # Fragments of the same metalwork as the meteor are set into the glass.
    for r in (173,208,528):
        for i in range(n):
            if rng.random()<.15:
                continue
            a,b = i*tau/n,(i+.97)*tau/n
            mat = "brass" if i%7 or r==208 else "amber_arc"
            s.prism(GROUP,mat,[point(a,r,2.3),point(a,r+9,2.3),
                                point(b,r+9,2.3),point(b,r,2.3)],[(0,1,2,3)])


def _sensors(s,ground):
    # Salvaged survey instruments give the crystal spires a human scale.
    for i,(x,y) in enumerate(((CX-1970,CY-374),(CX+390,CY+1995))):
        z = ground(x,y)
        for leg in range(3):
            a = tau*leg/3+.41
            foot = (*_point(x,y,a,63),z)
            s.cyl(GROUP,"rubber",add(foot,(0,0,-5)),add(foot,(0,0,6)),11,8)
            s.beam(GROUP,"zinc",foot,(x,y,z+119),6)
            s.beam(GROUP,"orange",_mix(foot,(x,y,z+119),.44),(x,y,z+119),9)
        s.cyl(GROUP,"eclipse",(x,y,z+111),(x,y,z+128),22,10)
        s.cyl(GROUP,"steel",(x,y,z+125),(x,y,z+180),8,10)
        s.box(GROUP,"ceramic",(x,y,z+145),(45,44,28),3)
        s.cyl(GROUP,"ink",(x,y,z+168),(x,y,z+179),17,10)
        s.cyl(GROUP,"amber_arc",(x,y,z+179),(x,y,z+201),13,10)
        s.cyl(GROUP,"dark",(x,y,z+201),(x,y,z+206),15,10)
        for j in range(4):
            u,v = _point(x,y,tau*j/4,14)
            s.cyl(GROUP,"steel",(u,v,z+178),(u,v,z+202),2,5)
        s.cyl(GROUP,"zinc",(x+14,y+15,z+152),(x+14,y+15,z+252),1.25,6)
        s.box(GROUP,"dark",(x,y+23,z+146),(38,2,17))
        s.text(GROUP,"white","R - 0"+str(i+3),(x,y+24.5,z+146),7,"back")


def build(s,ground):
    rng = Random(77531)
    _meteor(s,rng)
    _forest(s,rng,ground)
    _impact(s,rng,ground(CX,CY))
    _sensors(s,ground)
