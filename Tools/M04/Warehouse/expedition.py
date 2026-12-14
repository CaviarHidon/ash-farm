"""Author coordinates in cm. Trail centres also drive terrain paint and acceptance walks."""
from math import hypot, cos, sin, tau
from random import Random


# The 20 x 45 m farm, depot and apron retain their old datum. The four new
# sites have level foundations, tied into the surrounding alluvium by shoulders.
SITES = ((1200,16700,4700,520),(-15000,-5000,4300,95),
         (12700,-12400,4200,-320),(-16200,19600,6500,1180))
CAUSEWAYS = (((-17800,10840),(-11690,9642)),((17800,14900),(11600,12518)))

NORTH = [(340,1120),(-104,1690),(-104,2130),(650,2630),(650,3290),
         (-1430,6170),(-1430,9360),(1200,12650)]
SOUTH = [(-610,-925),(-725,-2060),(0,-4200),(2100,-7710),(3150,-12400)]
WEST = [(-2070,-501),(-4080,-501)]
ARK = [(-4110,-5000),(-8050,-5000),(-10850,-5000)]
CITY = [(-3820,3450),(-5630,3440),(-12010,3300),(-14450,5040),
        (-16200,7940),(-18800,9080),(-18970,10900),(-17920,12560),(-16200,13100)]
FIELDS = [(12700,-8000),(13400,-6900),(13500,-3290),(16210,-840),(18200,-980)]
CROSSING = [(13400,-6900),(12500,3100),(14900,5200),(15380,8260),
            (18300,12100),(18870,14600),(17800,14900)]
PATHS = {
    "RefractionGate": NORTH + [(1200,13500),(1200,14100),(1200,16700),(1200,19300),(1200,19900)],
    "Ark": ARK + [(-11700,-5000),(-12500,-5000),(-16100,-5000)],
    "Crater": SOUTH + [(8100,-12400),(12700,-12400),(12700,-8000)],
    "Starport": CITY + [(-16200,19200),(-16200,24000)],
    "WestRoad": WEST,
    "WaterTower": [(-5630,3440),(-6200,3930)],
    "GrainLift": [(-8960,3369),(-8890,4040)],
    "Cooling": [(0,-4200),(-1580,-7850),(-2400,-10350),(-2790,-12520)],
    "Reactor": [(3150,-12400),(2040,-13950),(1350,-15140)],
    "Windfarm": FIELDS,
    "EastPass": CROSSING,
    "WestPass": [(-18800,9080),(-18970,10900),(-17800,10840)],
    "Pylon": [(2100,-7710),(4260,-8060),(5080,-7190)],
}
TRACKS = (NORTH,WEST,ARK,CITY,SOUTH+[(8150,-12400)], FIELDS,CROSSING,
          PATHS['Cooling'],PATHS['Reactor'],PATHS['Pylon'])
BINS = {}
for line in TRACKS:
    for (x,y),(u,v) in zip(line,line[1:]):
        for ix in range((min(x,u)-1800)//2000,(max(x,u)+1800)//2000+1):
            for iy in range((min(y,v)-1800)//2000,(max(y,v)+1800)//2000+1):
                BINS.setdefault((ix,iy),[]).append((x,y,u-x,v-y,1/((u-x)**2+(v-y)**2)))


def distance(x,y):
    best = 2500**2
    for a,b,dx,dy,scale in BINS.get((x//2000,y//2000),()):
        t = max(0,min(1,((x-a)*dx+(y-b)*dy)*scale))
        best = min(best,(x-a-t*dx)**2+(y-b-t*dy)**2)
    return best**.5


def grade(x,y,z):
    from basin import ramp
    if max(abs(x),abs(y)) < 3400:
        return z
    # The ramp approaches stay beneath the decks, including the hillside ends.
    for (a,b),(u,v) in CAUSEWAYS:
        if y < 6550 or abs(x-a)>9900:
            continue
        t = max(0,min(1, (x-a)/(u-a)))
        d = hypot(x-a-t*(u-a),y-b-t*(v-b))
        h = 900. if t<.22 else min(900.,z)
        z += (h-z)*(1-ramp(1460,4650,d))
    for cx,cy,r,h in SITES:
        d = hypot(x-cx,y-cy)
        if d<r+4050:
            z += (h-z)*(1-ramp(r+255,r+4050,d))
    return z


def limit_slopes(points,n):
    # Limit both axes to 0.49 (resulting triangle grade <= 35 degrees).
    # Take the lower envelope in two separable passes, retaining all gullies.
    for step in (1,n):
        for i in range(n):
            a = [i*n+j if step==1 else i+j*n for j in range(n)]
            for order in (a, a[::-1]):
                last = points[order[0]]
                for index in order[1:]:
                    x,y,z = points[index]
                    limit = last[2]+.49*(abs(x-last[0])+abs(y-last[1]))
                    if z>limit:
                        points[index] = (x,y,limit)
                    last = points[index]


def wayfinding(s,ground):
    rng = Random(455)
    group = "Waymarks"
    for line in TRACKS:
        for (ax,ay),(bx,by) in zip(line,line[1:]):
            dx,dy = bx-ax,by-ay
            span = hypot(dx,dy)
            for i in range(int(span/1090+.18)):
                d = 575+1090*i
                offset = (-1 if i%2 else 1)*rng.randrange(239,295)
                x,y = ax+(dx*d-dy*offset)/span,ay+(dy*d+dx*offset)/span
                if (max(abs(x),abs(y))<3170 or distance(x,y)<190
                        or any(hypot(x-u,y-v)<r-200 for u,v,r,_ in SITES)):
                    continue
                z=ground(x,y)
                s.box(group,'basalt',(x,y,z+4),(39,41,54),4)
                s.box(group,'rust',(x,y,z+55),(11,13,75),1.8)
                s.box(group,'amber_arc',(x,y,z+88),(15,16,16),2)
                s.box(group,'eclipse',(x,y,z+99),(19,20,6),1)
    for x,y,tag,word,face in (
            (1100,3400,"01","ARC GATE","front"),(-7570,-5420,"02","ARK","right"),
            (2950,-8480,"03","RIFT","back"),(-6770,3000,"04","PORT","right"),
            (-4670,2240,"04","PORT","front"),(-4020,-5990,"02","ARK","back")):
        z=ground(x,y)
        tall = face=="right"
        def panel(m,off,h,w,d,ht):
            k=1 if face!="front" else -1
            s.box(group,m,(x+off if tall else x,y if tall else y+k*off,z+h),
                  (d,w,ht) if tall else (w,d,ht),min(2,d*.2))
        panel('concrete_dark',0,8,75,70,75)
        panel('rust',0,140,22,18,230)
        panel('dark',0,220,275,25,87)
        panel('aether',13,253,245,3,3)
        panel('eclipse',13,214,266,3,61)
        s.text(group,'paper',tag+"   "+word,(x+16 if tall else x,y if tall else y+(-16 if face=='front' else 16),z+214),28,face)


def talus(s,ground,is_clear):
    """Eroded shoals and scrub pick out the trail margins at human scale."""
    import scrub
    # Keep both hillside landings clear, including the dogleg from the city trail.
    def clear(x,y,r):
        return is_clear(x,y,r) and all(hypot(x-a,y-b)>1450+r for (a,b),_ in CAUSEWAYS)
    rng=Random(9872)
    for i in range(225):
        a=rng.random()*tau
        r=rng.uniform(22900,39500)
        x,y=r*cos(a),r*sin(a)
        size=rng.uniform(310,1710)
        if clear(x,y,size*1.7):
            for k in range(4):
                u,v=x+rng.gauss(0,size*.28),y+rng.gauss(0,size*.52)
                if max(abs(u),abs(v))<41500 and clear(u,v,size*1.6):
                    scrub._rock(s,rng,ground,u,v,size*(1-.16*k),a+1.5,.15,
                                'basalt' if i%3==1 else 'shale',True)
    for line in TRACKS:
        for (ax,ay),(bx,by) in zip(line,line[1:]):
            dx,dy=bx-ax,by-ay
            span=hypot(dx,dy)
            for i in range(int(span/207)):
                t=rng.random()
                side=1 if i%2 else -1
                away=side*rng.uniform(324,1430)
                x,y=ax+t*dx+away*dy/span,ay+t*dy-away*dx/span
                if max(abs(x),abs(y))<4200 or abs(y-8700)<1170 or not clear(x,y,120):
                    continue
                mat = rng.choice(('sandstone','basalt','shale'))
                h=rng.uniform(45,214)
                if clear(x,y,1.7*h) and i%2:
                    scrub._rock(s,rng,ground,x,y,h,.47,.3,mat,True)
                for _ in range(4):
                    u,v=x+rng.gauss(0,101),y+rng.gauss(0,83)
                    size=rng.uniform(9,52)
                    if clear(u,v,size*1.6):
                        if rng.random()<.35:
                            scrub._grass(s,rng,ground,u,v,size,False)
                        else:
                            scrub._rock(s,rng,ground,u,v,size,.25,.14,mat,False)
