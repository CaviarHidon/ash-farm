"""Calibrated territorial patrols. All coordinates here are local E,N,Z cm."""
from bisect import bisect_right
from math import atan2, ceil, cos, degrees, dist, hypot, pi, radians, sin, tau
from random import Random
from unittest.mock import patch

import rim
import basin
import blight
import expedition
import territories
from ranges import Survey
from station_geometry import Station
from warden import sweep


# Centre (metres), ellipse radii (metres), counterclockwise bearing from east.
# The seal sentries cross both player approaches. The other four pass to
# either side of the observatory and forge, outside the two bosses' courts.
LOOPS = (
    (-109,228,21,11.8,0), (-77,215,18,9,0),
    (65,130,18,9,17), (95,238,24,13.8,0),
    (-193,-115,24,13.8,90), (-93,-93,18,12,90),
)
COUNT = 24


class Terrain(Survey):
    """Reuse the original triangle split, highway, relics and flight envelopes."""
    def __init__(self):
        super().__init__()
        # Reproduce the planted grove using the unmodified query grid. Index
        # its individual stems only after all tree positions are determined.
        stems=[]
        class Trees(Station):
            def prism(inner,group,mat,verts,faces):
                if group==blight.GROVE or group in blight.PULSES:
                    x,y,z=zip(*verts)
                    if max(y)<30000 and max(x)-min(x)<2600 and max(y)-min(y)<2600:
                        if max(z)>self.ground(x[0],y[0])+80:
                            stems.append((group,mat,verts,faces))

        with patch.object(blight,"Survey",lambda:self), patch.object(blight,"Station",Trees):
            blight.build()
        for elem in stems:
            self.prism(*elem)
        basin.perimeter(self,self.ground)
        for e,n,z in blight.NODES:
            self.mark(e,n,270,270,z+390)
        for e,n,w,d in ((329,291,1700,1700),(-12600,15000,3200,1070),(-12600,16850,1880,430),
                        (9100,17800,3300,3350),(-14500,-12500,3000,3060),
                        (-14500,-12500,305,4080)):
            self.mark(e,n,w,d,18000)
        for _,e,n,_z,_side,ramp,_foot in territories.SITES:
            self.mark(e,n,1500,max(1500,ramp+150),18000)
        self.wildlife=[(100*x,100*y,100*r) for x,y,r,key in rim.keepouts() if key!="trail"]


def route(terrain,params,index):
    """Equalise the actual 3D chords used for linear interpolation in UE."""
    x,y,a,b,angle=params
    c,d=cos(radians(angle)),sin(radians(angle))
    def xy(t):
        u,v=a*cos(t),b*sin(t)
        return 100*(x+u*c-v*d),100*(y+u*d+v*c)

    def point(t):
        e,n=xy(t)
        # Sample over the body length. Mild lift on the far side of the loop.
        g=(2*terrain.ground(e,n)+terrain.ground(*xy(t-.06))+terrain.ground(*xy(t+.06)))/4
        return e,n,g+457+28*cos(2*t+index)

    times=[tau*i/COUNT for i in range(COUNT+1)]
    for _ in range(24):
        pts=[point(t) for t in times]
        length=[0.]
        for p,q in zip(pts,pts[1:]):
            length.append(length[-1]+dist(p,q))
        updated=[0.]
        for i in range(1,COUNT):
            target=i*length[-1]/COUNT
            j=bisect_right(length,target)-1
            u=(target-length[j])/(length[j+1]-length[j])
            updated.append(times[j]+(times[j+1]-times[j])*u)
        times=updated+[tau]
    return [tuple(round(v) for v in point(t)) for t in times[:-1]]


def samples(points):
    for p,q in zip(points,points[1:]+points[:1]):
        count=ceil(dist(p,q)/16)
        for j in range(count):
            yield tuple(a+(b-a)*j/count for a,b in zip(p,q))


def validate(terrain,loops):
    records=[]
    assert len(loops)==6
    for i,points in enumerate(loops):
        assert len(set(points))==COUNT
        lengths=[dist(p,q) for p,q in zip(points,points[1:]+points[:1])]
        heights=[]
        gap=1e6
        for e,n,z in samples(points):
            h=z-terrain.ground(e,n)
            heights.append(h)
            # Padded 2.3 m sweep against solids, flags and every grove branch.
            top=max(terrain.obstacles(e,n,230),default=-1e5)
            if z-top<220 or not 320<=h<=565:
                raise RuntimeError(("Patrol clearance",i,round(e),round(n),round(h),round(z-top)))
            gap=min(gap,z-top)
        if max(lengths)/min(lengths)>1.012:
            raise RuntimeError(("Uneven patrol stations",i,min(lengths),max(lengths)))
        records.append(dict(length=round(sum(lengths)),pitch=round(sum(lengths)/COUNT,2),
                            minAGL=round(min(heights)),maxAGL=round(max(heights)),
                            minVerticalClearance=round(min(min(heights),gap))))
    return records

# The pole, pennant, braces and instrument all fit within their surveyed disc.
ALLOYS=("patina","painted","rust")
LAMPS=("fault_cyan","lilac","fault_amber")


class Relic(rim.Block):
    def prism(self,group,mat,verts,faces):
        if any(hypot(x,y)>self.radius for x,y,z in verts):
            raise ValueError(("Marker exceeds surveyed site",mat,self.radius))
        super().prism(group,mat,verts,faces)

    def disc(self,x,y,z,r,thickness,m):
        self.pipe(m,(x,y-thickness/2,z),(x,y+thickness/2,z),r,12)

    def cable(self,m,points,width,sides=6):
        sweep(self,"",m,points,[width]*len(points),sides)


def standard(s,k,z):
    cloth,light=ALLOYS[k],LAMPS[k]
    # The free edge is offset from the mast, even at the deepest fabric folds.
    s.cone("basalt",-.64,0,s.z(-.64,0)-.39,z+.26,.36,.28)
    s.pipe("dark",(-.64,0,z),(-.64,0,z+4.19),.071)
    s.pipe("brass",(-.86,0,z+3.83),(1.05,0,z+3.83),.049)
    s.bar("brass",(-.64,0,z+3.06),(.03,0,z+3.83),.072)
    s.cone("brass",-.64,0,z+4.02,z+4.49,.136,.013)
    for h in (.28,.4,3.04,3.78,4):
        s.cone("brass",-.64,0,z+h,z+h+.067,.111,.111)
    s.pipe("dark",(-.64,0,z+3.38),(-1.16,.52,s.z(-1.16,.52)),.016,5)
    s.cone("rust",-1.16,.52,s.z(-1.16,.52)-.2,s.z(-1.16,.52)+.18,.06,.044)
    for x in (-.34,.26,.88):
        s.pipe("dark",(x,-.06,z+3.66),(x,-.06,z+3.85),.028,6)
    def p(i,j,side):
        u,t=i/8,j/11
        hem=(.59*abs(u-.5),.67*(.55-abs(u-.5)),.19*sin(u*pi*3))[k]
        x=-.4+1.37*u+.11*t*t
        y=-.06-.065*t+.105*sin(8*u-2*t)*(.12+t)+.071*t*sin(9*t+2*u)
        return x,y+.008*side,z+3.68-t*(2.14+hem)
    # Fully backed, folded cloth. Chevrons and gold selvedges are woven
    # directly into the panels. The cut of the hem differs by faction.
    for j in range(11):
        for i in range(8):
            m=cloth
            if i in (0,7) or j in (0,8):m="brass"
            elif j in (2,3,4,5,6):
                a=min(i,7-i)
                if (k==0 and j==a+2) or (k==1 and abs(j-4)==a-1) or (k==2 and (j==2 or a==3)):
                    m="ceramic"
            if j==10 and (i+2*k)%5==2:continue
            v=[p(u,w,side) for side in (-1,1) for u,w in
               ((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
            s.prism("",m,v,[(0,1,2,3),(7,6,5,4)]+
                     [(a,a+4,(a+1)%4+4,(a+1)%4) for a in range(4)])
    s.disc(-.64,-.09,z+3.83,.148,.086,"brass")
    s.disc(-.64,-.145,z+3.83,.09,.033,light)


def instrument(s,k,z):
    m,light=ALLOYS[k],LAMPS[k]
    s.cone("basalt",0,0,z-.95,z,.67,.54)
    s.cone("ceramic",0,0,z,z+.43,.56,.4)
    s.cone("brass",0,0,z+.41,z+.48,.44,.44)
    if k==0:
        # Open water gauge and a hand wheel on a recovered manifold.
        s.cone(m,0,0,z+.48,z+1.17,.35,.34,12)
        for t in (0,.58,.7):
            s.cone("brass",0,0,z+.53+t,z+.63+t,.389,.39,12)
        for side in (-1,1):
            x=.81*side
            s.cable("dark",[(.24*side,0,z+1),(x*.87,0,z+.89),(x,0,z+.62),
                            (x,0,s.z(x,0)-.23)],.12)
            s.cone(m,x,0,z+.18,z+.29,.16,.16)
        s.disc(0,-.42,z+.91,.104,.29,"brass")
        s.ring("brass",0,-.54,z+.91,.31,.31,.055,.07,k=14)
        for i in range(5):
            s.bar("rust",(0,-.54,z+.91),(.34*cos(i*tau/5),-.54,z+.91+.34*sin(i*tau/5)),.047)
        s.cone(light,0,0,z+1.32,z+1.86,.13,.13)
        for dx in (-.19,.19):
            s.pipe("brass",(dx,0,z+1.28),(dx,0,z+1.91),.038,6)
        s.cone(m,0,0,z+1.84,z+2.01,.26,.136)
    elif k==1:
        # Inclined sighting rings and the levitating star.
        s.ring("brass",0,0,z+1.28,.78,.78,.067,.12,k=18)
        for a in (-.61,.71):
            s.cable(m,[(.67*cos(t),.67*sin(t)*sin(a),z+1.28+.67*sin(t)*cos(a))
                       for t in (tau*i/18 for i in range(19))],.051)
        s.cone(light,0,0,z+1,z+1.28,.012,.191,5)
        s.cone(light,0,0,z+1.28,z+1.58,.191,.012,5)
        s.pipe("brass",(-.94,0,z+1.28),(.94,0,z+1.28),.035)
        for x in (-.79,.79):
            s.disc(x,0,z+1.28,.131,.27,"brass")
            s.disc(x,-.151,z+1.28,.068,.052,light)
    else:
        # Cast-iron ribs around a hot throat, jaws broken at different heights.
        s.cone("dark",0,0,z+.47,z+1.14,.42,.49,8)
        for i in range(4):
            h=z+.53+i*.147
            s.cone(m,0,0,h,h+.092,.54,.52)
            s.cone(light,0,0,h+.086,h+.135,.484,.485)
        for i in range(6):
            a=i*tau/6
            c,d=cos(a),sin(a)
            s.bar("rust",(.54*c,.54*d,z+.43),(.55*c,.55*d,z+1.22),.112)
            s.bar("brass",(.55*c,.55*d,z+1.2),(.33*c,.33*d,z+1.56),.096)
        s.cone("brass",0,0,z+1.06,z+1.22,.55,.585)
        s.cone(m,0,0,z+1.22,z+1.76,.36,.19)
        s.cone(light,0,0,z+1.75,z+1.82,.17,.13)


def fragments(s,k,z):
    # Radial kerb and a run of broken face stones mark a worn ceremonial path.
    for i in range(4):
        u=-.78+.51*i
        v=s.r.uniform(-.11,.12)
        h=s.z(u,v)
        tilt=s.r.uniform(-13,13)
        s.box("basalt",u,v,h-.12,.51,.73,.75,.035)
        s.box("ceramic",u,v,h+.26,.485,.775,.152,.04,(tilt,0,0))
        if i==1:
            s.box(ALLOYS[k],u,v,h+.348,.168,.75,.043,0,(tilt,0,0))
    x=s.r.choice((-.53,.53))
    h=s.z(x,.46)
    s.cone(ALLOYS[k],x,.46,h-.34,h+.78,.18,.11,6)
    s.cone("brass",x,.46,h+.76,h+.87,.161,.161,6)
    s.cone(LAMPS[k],x,.46,h+.87,h+1,.094,.084,6)
    s.cone("dark",x,.46,h+1,h+1.12,.15,.035,6)


def inset(s,m,xy,height):
    """Sunken paving follows the actual triangle surface on both sides."""
    v=[(u,w,s.z(u,w)+h) for h in (-.16,height) for u,w in xy]
    n=len(xy)
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
    faces.extend((j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n))
    s.prism("",m,v,faces)


def foundation(s,k,flag):
    for i in range(22):
        a=i*tau/22
        if (i+k)%8==2:
            continue
        r=s.r.uniform(.78,.93)
        def q(r,f):
            return (r*cos(a+f*tau/22),r*sin(a+f*tau/22))
        inset(s,"ceramic" if i%4==0 else "basalt",
              [q(.43,.025),q(r,.025),q(r,.96),q(.43,.96)],.069)
        inset(s,"brass" if i%5 else ALLOYS[k],
              [q(.68,.02),q(.74,.02),q(.74,.97),q(.68,.97)],.085)
        if i%3==0:
            inset(s,"basalt",[q(r+.04,.05),q(1.09,.05),q(1.09,.73),q(r+.04,.73)],.042)
    if flag:
        for j in range(5):
            x=.14*j-.08
            inset(s,"ceramic",[(x,-.4),(x+.124,-.4),(x+.124,.37),(x,.37)],.066)


def guide(s,k):
    # Broken pair of chevrons, flush enough to walk over. Positive local X
    # points downstream along the patrol rather than towards the player.
    for j in (-1,0,1):
        x=j*.53
        inset(s,"basalt" if j else "ceramic",
              [(x-.254,-.46),(x+.25,-.46),(x+.25,.38),(x+.15,.46),(x-.254,.46)],.042)
    for x in (-.39,.24):
        for sign in (-1,1):
            pts=[(x-.19,.34*sign),(x+.09,0),(x+.27,0),(x-.01,.34*sign)]
            inset(s,ALLOYS[k] if x<0 else "brass",pts[::sign],.068)
    for y in (-.33,.33):
        inset(s,LAMPS[k],[(-.02,y-.022),(.12,y-.022),(.12,y+.022),(-.02,y+.022)],.076)


def available(terrain,e,n,r,air,chosen):
    if abs(n)<14500 and abs(e-basin.road(n))<r+582:
        return False
    if expedition.distance(e,n)<r+378:
        return False
    if any(hypot(e-x,n-y)<radius+r for x,y,radius,_z in expedition.SITES):
        return False
    if any(abs(e-x)<r+w and abs(n-y)<r+w for x,y,w in terrain.wildlife):
        return False
    if any(hypot(e-x,n-y)<r+w+385 for x,y,w in chosen):
        return False
    if max(terrain.obstacles(e,n,r+66),default=-1e5)>terrain.ground(e,n)+11:
        return False
    if any(hypot(e-x,n-y)<r+355 for x,y in air):
        return False
    return True


def sites(terrain,points,air,chosen):
    """Four stations alternating sides, with the largest marker kept outside the loop."""
    for fn,r,position in ((standard,148,0),(instrument,114,12),(fragments,125,6),(fragments,125,18)):
        for k in range(24):
            i=(position+(-1 if k%2 else 1)*((k+1)//2))%24
            a,b=points[i-1],points[(i+1)%24]
            angle=atan2(b[1]-a[1],b[0]-a[0])
            for offset in (585,820,1120,-586,-820,1420,-1040):
                e=round(points[i][0]+offset*sin(angle))
                n=round(points[i][1]-offset*cos(angle))
                if available(terrain,e,n,r,air,chosen):
                    chosen.append((e,n,r))
                    yield fn,e,n,degrees(angle) if offset<0 else degrees(angle)+180,r
                    break
            else:
                continue
            break


def trail_art(terrain,loops):
    station=Station()
    station.survey=terrain
    station.random=Random(81344)
    station.keepouts=[]
    station.passage=[]
    air=[(x,y) for points in loops for x,y,_z in list(samples(points))[::5]]
    chosen=[]
    for i,points in enumerate(loops):
        placed=[]
        for fn,e,n,bearing,r in sites(terrain,points,air,chosen):
            marker=Relic(station,"TerritoryTrails",(e/100,n/100),bearing)
            marker.radius=r/100
            z=marker.high(.61,.61)+.04
            if fn in (standard,instrument):
                foundation(marker,i//2,fn==standard)
            fn(marker,i//2,z)
            station.marker(f"{i}_{len(placed)}_{fn.__name__}",(e,n,round(z*100)))
            placed.append(fn)
            terrain.mark(e,n,r,r,100*z+460)
        print("PATROL_ART",i,[f.__name__ for f in placed])
        if standard not in placed or instrument not in placed:
            raise RuntimeError(("No ceremonial marker site",i))
        for j in range(0,COUNT,4):
            for shift in (0,-1,1,2):
                n=(j+shift)%COUNT
                e,y,z=points[n]
                if not available(terrain,e,y,96,(),chosen):
                    continue
                before,after=points[n-1],points[(n+1)%COUNT]
                angle=degrees(atan2(after[1]-before[1],after[0]-before[0]))
                marker=Relic(station,"TerritoryTrails",(e/100,y/100),angle)
                marker.radius=.96
                top=marker.high(.9,.6)*100+9
                if any(abs(u-e)<326 and abs(v-y)<326 and h<top+220
                       for u,v,h in samples(points)):
                    continue
                guide(marker,i//2)
                chosen.append((e,y,96))
                station.marker(f"{i}_{n}_guide",(e,y,round(terrain.ground(e,y))))
                terrain.mark(e,y,96,96,top)
                break
    return station
