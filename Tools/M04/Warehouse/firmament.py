"""A modelled ringed planet, its debris, the basin's weathered rim and kinetic props."""
from math import sin, cos, tau, sqrt, hypot
from random import Random

from station_geometry import add, sub, mul, unit, dot, cross

PLANET = (-79500,115000,57400)
RADIUS = 28600
POLE = unit((-.32,-.31,.89))
AXIS = unit(cross((0.,1.,0.), POLE))
SIDE = cross(POLE, AXIS)
SUN = unit((-.89,-.15,.55))


def band_color(p):
    """Sunset terminator, the ring's shadow and wisps in a gas giant's zonal bands."""
    q = mul(sub(p,PLANET),1/RADIUS)
    r = sqrt(dot(q,q))
    n = mul(q,1/r)
    mu = max(0,dot(unit(mul(p,-1)),n))
    light = dot(n,SUN)
    if r>1.04:
        shadow = dot(q,SUN)<0 and dot(cross(q,SUN),cross(q,SUN))<.99
        grain = .47+.12*sin(136*r)+.08*cos(803*r)+.05*cos(501*r)
        if r<1.32 or 1.52<r<1.71:
            grain*=.43
        if shadow:
            grain*=.29
        return (.11+grain,.12+grain*.78,.21+grain*.61,1.)
    u,v,w = dot(n,AXIS),dot(n,SIDE),dot(n,POLE)
    t = w+.019*sin(16*u+8*v+sin(w*21))+.009*sin(42*u+sin(12*w)*2+v*8)
    a = .52+.21*cos(t*18)+.16*sin(t*49)+.09*sin(t*106)+.042*sin(t*235)
    # Narrow ring shadow on the day side of the lower hemisphere.
    split = -w/dot(POLE,SUN)
    if split>0 and 1.18<sqrt(dot(add(n,mul(SUN,split)),add(n,mul(SUN,split))))<1.85:
        a*=.58
    d = min(1.,max(0.,(light+.14)*1.16))**.65
    haze = (1-mu)**3
    return (min(.98,.033+d*(.18+.68*a)+haze*.40),
            min(.98,.046+d*(.10+.45*a)+haze*.61),
            min(.98,.105+d*(.16+.28*a)+haze*.84),1.)


def _orbit(s):
    # A closed UV sphere with shared longitudes and a separate inclined annulus.
    n, m = 192, 132
    def point(angle,r,h):
        spoke = add(mul(AXIS,cos(angle)),mul(SIDE,sin(angle)))
        return add(PLANET,mul(add(mul(spoke,r),mul(POLE,h)),RADIUS))
    verts = [point(0,0,-1)]
    for j in range(1,m):
        lat = (j/m-.5)*tau/2
        verts += [point(tau*i/n,cos(lat),sin(lat)) for i in range(n)]
    verts.append(point(0,0,1))
    faces=[]
    for i in range(n):
        a,b = i+1,(i+1)%n+1
        faces.append((0,b,a))
        for j in range(m-2):
            faces.append((a,b,b+n,a+n))
            a,b=a+n,b+n
        faces.append((a,b,len(verts)-1))
    s.prism('Meridian','sidereal',verts,faces)
    for inner,outer in [(1.165,1.18),(1.21,1.236),(1.24,1.31),(1.325,1.52),
                        (1.527,1.532),(1.556,1.65),(1.69,1.701),(1.744,1.778),(1.833,1.837)]:
        rows = int((outer-inner)*235)+2
        verts = [point(tau*i/n,inner+(outer-inner)*j/(rows-1),0) for j in range(rows) for i in range(n)]
        faces = []
        for i in range(n):
            for j in range(rows-1):
                a,b=i+j*n,(i+1)%n+j*n
                faces.append((a,b,b+n,a+n))
        s.prism('Meridian','sidereal',verts,faces)


def _shards(s,g,rng,count,lo,hi):
    for i in range(count):
        a = tau*(i+rng.random())/count
        r = rng.uniform(lo,hi)
        w = rng.uniform(9,57)*(1.85 if i%7==0 else 1)
        p = (r*cos(a),r*sin(a),rng.uniform(-295,300)+r*.14*cos(a))
        pts = [add(p,(w*cos(j*tau/5),w*.53*sin(j*tau/5),rng.uniform(-.6,.6)*w)) for j in range(5)]
        top = add(p,(.36*w,.63*w,1.95*w))
        base = add(p,(-.61*w,-.32*w,-1.3*w))
        for j in range(5):
            mat = 'lilac' if not j and i%3==0 else rng.choice(('geode','eclipse','jade','basalt'))
            s.prism(g,mat,[pts[j],pts[(j+1)%5],top,base],[(0,1,2),(1,0,3)])


def _rim(s,ground):
    # Close the world with a traversable foothill and a continuous sheer inner face.
    rng=Random(218)
    for a,b in [((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))]:
        verts,faces=[],[]
        for i in range(193):
            t=i/192
            dx,dy=a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])
            w = sin(t*tau*.5)**.55
            d = 42400+w*(845*sin(t*24)+310*sin(t*55)+rng.uniform(-229,226))
            z=ground(dx*d,dy*d)
            h = 3530+w*(959*cos(t*33)+425*sin(t*81)+rng.uniform(-242,267))
            for r,k in ((d-28,z-1370),(d+44,z+930),(d+261,z+h-485),
                        (d+800,z+h),(44800,z+h-1540),(45100,z-3800)):
                verts.append((r*dx,r*dy,k))
            if i:
                for j in range(5):
                    k=(i-1)*6+j
                    faces.extend([(k,k+7,k+6),(k,k+1,k+7)])
        s.prism('Caldera','shale',verts,faces)


def _trails(s):
    # Curved tails of hot fragments. The swarm follows a tilted orbit around the basin.
    rng=Random(11)
    for i in range(14):
        a=i*tau/14+rng.uniform(-.17,.17)
        r=rng.randrange(69000,94000)
        h=rng.randrange(-13200,15000)
        def pt(t):
            return (r*cos(t),h,r*sin(t))
        s.cyl("Meteors","bolide",pt(a-.0017),pt(a+.0017),rng.uniform(23,59),7)
        for j,mat in enumerate(('bolide','amber_arc','sunset')):
            w=(26,14,5)[j]
            s.cyl('Meteors',mat,pt(a+j*.021),pt(a+(j+1)*.021),w,6)


def build(s,ground):
    _orbit(s)
    _rim(s,ground)
    _shards(s,"Drift",Random(291),62,1480,1760)
    _shards(s,"Splinters",Random(119),39,1800,2030)
    _trails(s)
    return {
        "GateRotor": ((1200,16700,5150),(0,1,0),4.6,0,8),
        "TurbineRotor": ((18468,-980,ground(18840,-980)+4050),(1,0,0),15,0,8),
        "Drift": ((13140,-12840,1340),(0,0,1),7.5,69,9.4),
        "Splinters": ((13140,-12840,1340),(0,0,1),-4.6,97,6.3),
        "Meteors": ((0,0,0),(0,1,0),5.8,0,8),
    }
