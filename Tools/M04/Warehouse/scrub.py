"""Eroded ledges, wind-pruned snags and dry bunchgrass. Coordinates in cm."""
from math import cos, hypot, sin, tau
from random import Random

from station_geometry import Station, add, cross, mul, sub, unit


def outside_yard(station, x, y, radius):
    # Draw each displaced clump into a disposable mesh. Keep the seed stream
    # identical for every other rock, blade and trail in the basin.
    for x0,x1,y0,y1 in ((-3540,-2660,415,2170),(540,2160,985,2170)):
        if x0-radius < x < x1+radius and y0-radius < y < y1+radius:
            return Station()
    return station


def _offset(x, y, bearing, distance):
    return x + distance*cos(bearing), y + distance*sin(bearing)


def _belt(n):
    return [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]


def _rock(s, rng, ground, x, y, radius, bearing, grade, mat, ledge):
    """A continuous, dipping caprock over softer, undercut strata."""
    n = rng.randint(6, 8) if ledge else 5
    s = outside_yard(s,x,y,radius*1.3)
    depth = radius * rng.uniform(.44, .82)
    height = radius * rng.uniform(.40, 1.15)
    origin = ground(x, y)
    ca, sa = cos(bearing), sin(bearing)
    outline = []
    for i in range(n):
        a = tau * (i + rng.uniform(-.26, .26)) / n
        u, v = radius*cos(a), depth*sin(a)
        outline.append((ca*u - sa*v, sa*u + ca*v, grade*u + height*rng.uniform(-.12,.12)))

    # Sink the foot past the lowest point on sloped faces.
    bottom = min(origin, min(ground(x+u, y+v) for u,v,_ in outline)) - height*.40
    foot = [(x+u, y+v, bottom) for u,v,_ in outline]
    previous = foot
    if ledge:
        layers = [(.86, .40, mat), (.76, .51, "shale"),
                  (.95, .64, mat), (.88, .91, mat), (.67, 1, mat)]
    else:
        layers = [(.63, .92, mat)]
    for index, (size, lift, material) in enumerate(layers):
        ring = [(x+u*size+radius*.16*lift, y+v*size, origin+height*lift+dz)
                for u,v,dz in outline]
        faces = _belt(n)
        if index == 0:
            faces.append(tuple(reversed(range(n))))
        if index == len(layers)-1:
            faces.append(tuple(range(n, n*2)))
        s.prism("Outcrops", material, previous+ring, faces)
        previous = ring


def _limb(s, points, widths, sides, bark):
    """Sweep a tapered branch, carrying the section frame across each elbow."""
    edges = [unit(sub(b,a)) for a,b in zip(points, points[1:])]
    axes = [edges[0]] + [unit(add(a,b)) for a,b in zip(edges,edges[1:])] + [edges[-1]]
    a = (1,0,0) if abs(axes[0][0]) < .9 else (0,1,0)
    vertices, faces = [], [tuple(reversed(range(sides)))]
    for k, (point, normal, r) in enumerate(zip(points, axes, widths)):
        b = unit(cross(normal, a))
        a = cross(b, normal)
        for i in range(sides):
            angle = tau*i/sides + .18*k
            vertices.append(add(point, add(mul(a, r*cos(angle)), mul(b, r*sin(angle)))))
        if k:
            faces.extend(tuple((k-1)*sides+j for j in f) for f in _belt(sides))
    s.prism("Snags", bark, vertices, faces)
    s.prism("Snags", "bone", vertices[-sides:], [tuple(range(sides))])


def _snag(s, rng, ground, x, y, height, near):
    """Twisted juniper silhouettes with a forked crown or a splintered stump."""
    z = ground(x,y)
    r = height*rng.uniform(.036, .064)
    heading = rng.uniform(0,tau)
    bark = "bark" if rng.random() < .80 else "bone"
    broken = rng.random() < .22

    def shoot(p, a, reach, rise):
        return add(p, (reach*height*cos(a), reach*height*sin(a), rise*height))

    bole = [(x,y,z-r*1.6), (x,y,z+r)]
    for turn, rise in ((0,.21), (2,.18), (-.6,.16), (1.7,.19), (.3,.17)):
        bole.append(shoot(bole[-1], heading+turn, rng.uniform(.035,.14), rise))
    if broken:
        bole = bole[:4]
    _limb(s, bole, [r*k for k in (1.55,1,.84,.66,.48,.27,.10)], 8 if near else 5, bark)
    if near:
        for i in range(4):
            a = heading+i*tau/4+rng.uniform(-.3,.3)
            run = r*rng.uniform(2.4,4.2)
            u,v = _offset(x,y,a,run)
            mx,my = _offset(x,y,a,.54*run)
            toe = (u,v,ground(u,v)-.33*r)
            knee = (mx,my,ground(mx,my)+.32*r)
            _limb(s,[bole[1],knee,toe], [r*.79, r*.48, r*.12],5,bark)
    if broken:
        for i in range(3):
            base = shoot(bole[-1],heading+2*i,.015,-.012)
            tip = shoot(base, heading+2*i, .022, rng.uniform(.04,.14))
            _limb(s, [base,tip], [.24*r,.045*r], 4, "bone")

    for i, base in enumerate(bole[2:-1]):
        a = heading+i*2.4+rng.uniform(-.5,.5)
        elbow = shoot(base, a, rng.uniform(.107,.23), rng.uniform(-.05,.13))
        crook = shoot(elbow, a+.65, rng.uniform(.04,.15), rng.uniform(.09,.21))
        end = shoot(crook, a-.54, .09, rng.uniform(.06,.17))
        t = r*(.57-.065*i)
        _limb(s, [base,elbow,crook,end], [t,.72*t,.40*t,.12*t], 5 if near else 3,bark)
        fork = shoot(elbow, a-1, .12, rng.uniform(.03,.12))
        tip = shoot(fork,a-.47,.08,rng.uniform(.05,.21))
        _limb(s,[elbow,fork,tip], [.55*t,.33*t,.10*t],4 if near else 3,bark)
        if near:
            spur = shoot(crook,a+1.42,.08,rng.uniform(.02,.12))
            _limb(s,[crook,spur,shoot(spur,a+1,.05,.05)], [.35*t,.22*t,.08*t],3,bark)
            _limb(s,[fork,shoot(fork,a-2,.09,.05)], [.25*t,.08*t],3,bark)


def _grass(s, rng, ground, x, y, height, near):
    s = outside_yard(s,x,y,height*1.4)
    # Each blade has a folded section instead of a camera-facing surface.
    z = ground(x,y) - height*.13
    count = rng.randint(8,12) if near else 6
    wind = height*rng.uniform(.14,.40)
    phase = rng.random()*tau
    for i in range(count):
        a = phase + i*2.4
        lean = rng.uniform(.16,.95)
        h = height*rng.uniform(.73,1.26)
        width = h*rng.uniform(.038,.080) if near else h*.11
        ca, sa = cos(a), sin(a)

        def blade(size, u, v, bend):
            px, py = _offset(x+wind*bend,y,a,h*u)
            pz = z + h*v
            w = size*width
            return [(px+sa*w,py-ca*w,pz), (px+.52*ca*w,py+.52*sa*w,pz), (px-sa*w,py+ca*w,pz)]

        vertices = blade(1, .18*lean, 0, 0)
        faces = []
        if near and i%3:
            vertices.extend(blade(.64, .46*lean, .55-.16*lean,.32))
            faces.extend(_belt(3))
        n = len(vertices)
        vertices.append((x+wind+h*ca*lean,y+h*sa*lean,z+h*(1-.46*lean)))
        faces.extend([(n-3,n-2,n), (n-2,n-1,n), (n-1,n-3,n)])
        material = "brush" if lean < .57 else "straw"
        s.prism("Scrub",material,vertices,faces)


def _seedheads(s,rng,x,y,z,h):
    s = outside_yard(s,x,y,h)
    """A few old seed spikes that catch the light above a close tussock."""
    for i in range(3):
        a = i*2.4+rng.random()
        height = h*rng.uniform(.98,1.55)
        dx,dy = .35+.29*cos(a),.29*sin(a)
        rings = []
        for t, r in ((-.1,.014),(.69,.009),(.73,.036),(.89,.029)):
            u,v = x+dx*height*t*t, y+dy*height*t*t
            rings.extend((u+cos(j*tau/3)*r*h,v+sin(j*tau/3)*r*h,z+t*height) for j in range(3))
        rings.append((x+dx*height,y+dy*height,z+height))
        faces = [tuple(k+i for i in f) for k in (0,3,6) for f in _belt(3)]
        s.prism("Scrub","straw",rings,faces+[(9,10,12),(10,11,12),(11,9,12)])


def build(s, ground, clear):
    """Cluster gravel and downwind vegetation around the same stone outcrops."""
    rng = Random(71407)
    trunks, ledges = [], []

    def sites(low, high, count):
        for i in range(count):
            # Stratify by angle to keep detail on every side of the farm.
            a = (i + rng.random())*tau/count
            yield _offset(0,0,a,rng.uniform(low,high))

    def free(x,y,r):
        return clear(x,y,r) and all(hypot(x-u,y-v)>r+w for u,v,w in trunks+ledges)

    for near, locations in (
        (True, [(1860,-530),(-2790,950),(890,2830),(-2100,-2170)]),
        (True, sites(2350,4550,14)),
        (False, sites(5100,9900,28)),
    ):
        for x,y in locations:
            height = rng.uniform(245,515) if near else rng.uniform(305,705)
            # Leave the sightline from the roadside to the farm open.
            if y < 0 and y > -3800 and abs(x)<1500:
                continue
            if free(x,y,height):
                _snag(s,rng,ground,x,y,height,near)
                trunks.append((x,y,height*.36))

    patches = []
    for near, locations in ((True,sites(1400,4350,63)), (False,sites(4500,10400,59))):
        for x,y in locations:
            radius = rng.uniform(48,165) if near else rng.uniform(106,340)
            if not free(x,y,1.2*radius):
                continue
            a = rng.uniform(-.55,.89)
            grade = rng.uniform(-.14,.14)
            mat = rng.choice(("sandstone","sandstone","basalt","shale"))
            _rock(s,rng,ground,x,y,radius,a,grade,mat,True)
            ledges.append((x,y,radius))
            patches.append((x+1.26*radius,y,near))
            for i in range(11 if near else 4):
                bearing = a + i*tau/2 + rng.uniform(-1,1)
                u,v = _offset(x,y,bearing,radius*rng.uniform(.86,2.4))
                r = radius*(rng.uniform(.47,.75) if i<2 else rng.uniform(.06,.28))
                if clear(u,v,1.2*r):
                    _rock(s,rng,ground,u,v,r,a+rng.uniform(-.5,.5),grade,
                          mat if i < 2 else rng.choice((mat,"shale")),i<2)

    for near, locations in ((True,sites(1360,3450,53)), (False,sites(4150,7300,30))):
        patches.extend((x,y,near) for x,y in locations)
    for x,y,near in patches:
        h = rng.uniform(23,53) if near else rng.uniform(37,75)
        for i in range(rng.randint(4,8) if near else 4):
            u,v = x+rng.gauss(0,78), y+rng.gauss(0,47)
            size = h*rng.uniform(.55,1.15)
            if free(u,v,1.65*size):
                _grass(s,rng,ground,u,v,size,near)

    # Follow the playable perimeter rather than assuming a fixed farm footprint.
    # Keep some open stretches of bare dust between little drifts of gravel.
    for i in range(38):
        a = (i + rng.random())*tau/38
        for radius in range(1030,3600,90):
            x,y = _offset(0,0,a,radius+rng.uniform(0,82))
            if not free(x,y,78):
                continue
            h = rng.uniform(26,44)
            _grass(s,rng,ground,x,y,h,True)
            _seedheads(s,rng,x,y,ground(x,y),h)
            for _ in range(2):
                u,v = x+rng.uniform(-117,117), y+rng.uniform(-64,64)
                if free(u,v,53):
                    _grass(s,rng,ground,u,v,rng.uniform(13,31),True)
            for _ in range(5):
                u,v = x+rng.uniform(-154,154), y+rng.uniform(-80,80)
                if free(u,v,24):
                    _rock(s,rng,ground,u,v,rng.uniform(5,19),rng.uniform(0,tau),.12,
                          rng.choice(("shale","basalt","sandstone")),False)
            break
