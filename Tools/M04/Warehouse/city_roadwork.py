"""Street repairs, vehicle detection loops and farm freight thresholds."""
from math import cos, pi, sin, tau
from random import Random

from city_kit import INSTANCE
from city_reserve import site
import ny_plan as plan


def bank(m,r,length):
    # Tapered windrows straddle both surfaces. Vary the density at the
    # edge, burying the centre of the apron seam and leaving wheel tracks.
    n=round(length*3)
    crest=r.uniform(.035,.069)
    points=[]
    weights=[]
    for k in range(n+1):
        x=length*(k/n-.5)
        y=.089*sin(5*pi*k/n)+.041*cos(8*pi*k/n)
        roll=sin(pi*k/n)**.51
        span=(.57+.147*cos(4*pi*k/n))*r.uniform(.89,1.19)*roll+.123
        h=crest*roll*r.uniform(.39,1.23)
        for t,z,w in ((-1,.004,0),(-.54,.009,.55),(-.24,h*.74,.96),
                      (0,h+.012,1),(.27,h*.703,.91),(.49,.009,.55),(1,.004,0)):
            points.append((x,y+t*span,z))
            weights.append(w*min(1.,roll*3))
    m.surface("road_sand",points,[(k,k+7,k+8,k+1) for k in range(len(points)-7) if k%7!=6])
    m.s.groups[m.group].coverage=dict(enumerate(weights))
    for k in range(round(length*13)):
        x,y=r.uniform(-length*.5,length*.5),r.uniform(-.612,.603)
        rad=r.uniform(.015,.078)
        verts=[(x+rad*cos(tau*i/5),y+.81*rad*sin(tau*i/5),-.014) for i in range(5)]
        verts.append((x+.32*rad,y+.18*rad,.018+r.uniform(.39,.98)*rad))
        m.surface(r.choice(("gravel","shale","sandstone","tarmac")),verts,
                  [(i,(i+1)%5,5) for i in range(5)])


def loading(city):
    # North is a service entrance. Its pedestrian opening is on the west
    # of the old gate centre and the screen now occupies the east half.
    m=city.model("ReserveUnloading")
    for k in range(3):
        for j in range(2):
            x,y=(k-1)*2.31,1.175+2.311*j
            m.block(("floor","face_concrete","concrete_dark","floor")[(k+j)%4],
                    (x,y,-.027),(2.293,2.286,.09),bevel=.017)
            for s in (-1,1):
                m.block("grease",(x+1.145*s,y,.006),(.025,2.29,.012))
    for x in (-3.414,3.414):
        m.block("face_zinc",(x,2.335,.024),(.104,4.606,.031),bevel=.006)
        for j in range(11):
            y=.198+j*.427
            m.tube("face_steel",(x,y,.035),(x,y,.048),.028,6)
        for j in range(7):
            m.strip("spall_old_paint",(x*.933,.22+j*.609,.021),
                    (x*.933,.617+j*.609,.021),.095)
    # Open channel across the entire width including two lifting points
    # in every removable panel. Bars cast a striped shadow at sunset.
    m.block("rubber",(0,4.787,.009),(6.95,.309,.032))
    for y in (4.628,4.949):
        m.block("face_steel",(0,y,.031),(6.948,.038,.033))
    for k in range(6):
        x=1.156*(k-2.5)
        for t in (-1,1):
            m.block("face_zinc",(x+t*.552,4.787,.032),(.039,.301,.024))
            m.block("steel",(x,4.787+t*.062,.031),(1.067,.016,.021))
        for j in range(-6,7):
            m.block("face_steel" if k!=4 else "rust",(x+j*.082,4.787,.04),(.033,.292,.018))
        for t in (-.491,.491):
            m.block("dark",(x+t,4.787,.049),(.038,.128,.012))
    for j in range(10):
        x=.376+.263*j
        m.strip("spall_old_paint",(x,2.61,.022),(x+.371,3.169,.022),.113)
    m.sign("spall_paper","KEEP   CLEAR",(1.713,3.593,.022),.292,"top",180)
    # Concrete spalled away at the expansion joint, with grit still in the
    # bottom and a few parallel, fading scuffs from the reversing wheels.
    r=Random(3317)
    for x in (-2.43,-1.048):
        for k in range(5):
            a=x+(k-2)*.034
            for j in range(11):
                if r.random()<.32:
                    continue
                y=.62+j*.351
                m.strip("grease",(a+.013*y**2,y,.023),
                        (a+.013*(y+.32)**2,y+r.uniform(.15,.335),.023),r.uniform(.006,.019))
    for k in range(12):
        x=r.uniform(-3.27,3.27)
        y=2.33
        for j in range(r.randint(2,5)):
            u,v=x+r.uniform(-.14,.141),y+(.112 if k%2 else -.114)
            m.strip("grease",(x,y,.021),(u,v,.021),.012-j*.002)
            x,y=u,v
    site(city,"Unloading",6.502,49.158,reach=72)

    for k in range(5):
        bank(city.model("ReserveDrift"+str(k)),Random(831*k),5)
    # The roadway stops 6 m inside the perimeter. Keep both crossings clear
    # and leave exposed gaps where the prevailing wind scoured the soil.
    r=Random(1784)
    def row(x,y,yaw,n):
        for i in range(n):
            t=5*i
            site(city,"Drift"+str(r.randrange(5)),x+(t if not yaw else 0),
                 y+(t if yaw else 0),yaw=yaw+r.choice((0,0,180)),
                 reach=43,scale=(1,r.uniform(.69,1.14),r.uniform(.68,1.02)))
    row(-39.5,54,0,9)
    row(12.57,54,0,6)
    for s in (-1,1):
        row(-39.5 if s<0 else 5.006,-94,0,7)
        row(42*s,-91.5,90,29)


def intersections(city):
    # Saw cuts are sealed over an induction loop on the approach to a light.
    # The feeder heads toward the sidewalk, never across the centre line.
    from math import atan2, degrees
    from city_kit import City
    from city_municipal import build as municipal
    if "LineStop" not in city.models:
        survey=City()
        municipal(survey)
    else:
        survey=city
    for k in (0,1):
        m=city.model("TrafficLoop"+str(k))
        r=Random(8137*k)
        def seal(a,b):
            u,v=a
            dx,dy=b[0]-u,b[1]-v
            m.strip("soot",(u,v,.0021),(u+dx,v+dy,.0021),.028)
            for j in range(5):
                if r.random()<.21:
                    continue
                t=j*.2
                m.strip("grease",(u+dx*t,v+dy*t,.0028),
                        (u+dx*(t+.19),v+dy*(t+.19),.0028),r.uniform(.011,.044))
        w=.872 if k else .935
        l=.916
        cut=.137
        for s in (-1,1):
            seal((-w+cut,l*s),(w-cut,l*s))
            seal((w*s,-l+cut),(w*s,l-cut))
            for t in (-1,1):
                seal((s*(w-cut),t*l),(s*w,t*(l-cut)))
        seal((w,.684),(2.446,.684))
        if k:
            # A dark, ragged resurfacing cut overlaps one edge of the loop.
            for j in range(9):
                x=-1.314+j*.271
                m.strip("grease",(x,-.647,.0034),(x+.304,-.645,.0034),r.uniform(.015,.075))
        else:
            for s in (-1,1):
                m.strip("soot",(.598,s*l,.0033),(.547,s*1.216,.0033),.014)
    r=Random(65341)
    for (name,_),data in list(survey.records.items()):
        if name!="LineStop":
            continue
        for row in INSTANCE.iter_unpack(data):
            if r.random()>.53:
                continue
            x=row[1]*.01-plan.ORIGIN[0]
            y=row[0]*.01-plan.ORIGIN[1]
            angle=atan2(row[3],row[4])
            n=r.uniform(1.6,2.37)
            city.place("TrafficLoop"+str(r.randrange(2)),(x+n*sin(angle),y-n*cos(angle),0),
                       degrees(angle),reach=36)


def build(city):
    loading(city)
    intersections(city)
