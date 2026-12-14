"""Solid low-poly forms. Centimetres, right handed, +X forward and +Y left."""
from math import cos, sin, radians, tau, pi
from station_geometry import add, sub, dot, mul, cross, unit


def _skin(s, part, mat, loops, first=None, last=None):
    n = len(loops[0])
    verts = [v for ring in loops for v in ring]
    faces = []
    for j in range(len(loops)-1):
        for i in range(n):
            a, b = n*j+i, n*j+(i+1)%n
            faces.append((a, b, b+n, a+n))
    for k, start, pole in [(0, True, first), (n*(len(loops)-1), False, last)]:
        ids = list(range(k, k+n))
        if start:
            ids.reverse()
        if pole is None:
            faces.append(ids)
        else:
            faces.extend((v, ids[(i+1)%n], len(verts)) for i, v in enumerate(ids))
            verts.append(pole)
    s.prism(part, mat, verts, faces)


def ball(s, part, mat, center, radii, rot=(0,0,0), n=12, rings=7):
    """Ellipsoid with local XYZ rotation in degrees."""
    rx, ry, rz = radii
    ax, ay, az = map(radians, rot)
    sx, sy, sz, cx, cy, cz = sin(ax), sin(ay), sin(az), cos(ax), cos(ay), cos(az)

    def point(x,y,z):
        x, y, z = x*rx, y*ry, z*rz
        y, z = y*cx-z*sx, y*sx+z*cx
        x, z = x*cy+z*sy, z*cy-x*sy
        return add(center, (x*cz-y*sz, x*sz+y*cz, z))

    loops = []
    for j in range(1, rings):
        a = pi*(j/rings-.5)
        loops.append([point(cos(a)*cos(tau*i/n), cos(a)*sin(tau*i/n), sin(a)) for i in range(n)])
    _skin(s, part, mat, loops, point(0,0,-1), point(0,0,1))


def _axes(t, side):
    perp = sub(side, mul(t, dot(t, side)))
    if dot(perp, perp) < .00001:
        perp = cross(t, (0,0,1) if abs(t[2])<.95 else (1,0,0))
    a = unit(perp)
    return a, cross(t, a)


def tube(s, part, mat, points, radii, n=10):
    """Tapered sections following a curve, carrying the last frame without flips."""
    if len(points) != len(radii) or len(points)<2:
        raise ValueError((part, len(points), len(radii)))
    loops = []
    side = (0,1,0)
    for j, (p, r) in enumerate(zip(points, radii)):
        t = unit(sub(points[min(j+1,len(points)-1)], points[max(0,j-1)]))
        side, up = _axes(t, side)
        width, height = (r,r) if isinstance(r,(float,int)) else r
        if min(width,height)<=0:
            raise ValueError((part, p, r))
        loops.append([add(p,add(mul(side,width*cos(i*tau/n)),mul(up,height*sin(i*tau/n))))
                      for i in range(n)])
    _skin(s, part, mat, loops)


def loft(s, part, mat, rows, n=12):
    """Tapering body sections (x,y,z,half-width,half-height) in ascending X."""
    _skin(s, part, mat, [[(x, y+ry*cos(i*tau/n), z+rz*sin(i*tau/n))
                          for i in range(n)] for x,y,z,ry,rz in rows])


def shard(s, part, mat, start, end, width, depth=None, n=5):
    """A flake, a pointed horn or a blade. Width and depth are base radii."""
    a,b = _axes(unit(sub(end,start)), (0,1,0))
    base = [add(start, add(mul(a,width*cos(i*tau/n)),mul(b,(depth or width)*sin(i*tau/n))))
            for i in range(n)]
    _skin(s, part, mat, [base], last=end)
