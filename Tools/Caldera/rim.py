"""The drowned capital. Local modules use metres. The resulting Station is basin-local cm."""
from math import hypot, sin, cos, pi, tau, radians, degrees, asin
from random import Random
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"Tools"/p) for p in ("M04/Warehouse", "Fauna")]
from station_geometry import Station
from ranges import Survey
from ny_plan import BASIN_OFFSET
from expedition import PATHS, CAUSEWAYS


def keepouts():
    raw = (ROOT/"Source/AshFarm/Private/WildRanges.inl").read_text(encoding="utf-8")
    ranges = re.findall(r'RANGE\((1[0-5]\d), (\w+), "[^"]+", (-?\d+), (-?\d+)', raw)
    assert len(ranges) >= 50
    for key,kind,x,y in ranges:
        yield ((int(y)-BASIN_OFFSET[0])/100, (int(x)-BASIN_OFFSET[1])/100,
               {"Veil":42,"Kite":23,"Crane":23}.get(kind,8),key)
    for path in (*PATHS.values(), *CAUSEWAYS):
        for (x,y),(u,v) in zip(path,path[1:]):
            count = 1+int(hypot(x-u,y-v)/400)
            for i in range(count+1):
                yield (x+(u-x)*i/count)/100,(y+(v-y)*i/count)/100,9,"trail"
    yield -219,12,4,"west survey"
    yield 214,-66,4,"east survey"
    yield 186,-10,16,"windfarm"


class Block(Station):
    """Single local frame. Validate before combining the pieces into a UE sector."""
    def __init__(self, city, name, point, angle):
        super().__init__()
        self.city, self.name = city, name
        self.e, self.n = point
        self.c, self.s = cos(radians(angle)), sin(radians(angle))
        self.r = city.random

    def xy(self,x,y):
        return self.e+x*self.c-y*self.s, self.n+x*self.s+y*self.c

    def z(self,x,y):
        e,n = self.xy(x,y)
        return self.city.survey.ground(100*e,100*n)/100

    def high(self,w,d):
        return max(self.z(i*w/4,j*d/4) for i in range(-4,5) for j in range(-4,5))

    def prism(self,group,mat,verts,faces):
        mapped = [(e*100,n*100,z*100) for x,y,z in verts for e,n in [self.xy(x,y)]]
        # Bound whole elements, including long cable spans with no intermediate
        # vertices. Reserve the complete square swept by each flock.
        xs,ys,zs=zip(*mapped)
        x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
        for left,right,front,back,key in self.city.keepouts:
            if left<x1 and right>x0 and front<y1 and back>y0:
                raise ValueError((self.name,key,mat,(x0,x1,y0,y1)))
        for x,y,z in self.city.passage:
            if x0<x+55 and x1>x-55 and y0<y+55 and y1>y-55 and min(zs)<z+220:
                raise ValueError(("Blocked hall",self.name,mat,x,y))
        self.city.prism(self.name,mat,mapped,faces)

    def box(self,m,x,y,z,w,d,h,b=0,rot=(0,0,0)):
        super().box("",m,(x,y,z),(w,d,h),b,rot)

    def pipe(self,m,a,b,r,n=10):
        super().cyl("",m,a,b,r,n)

    def bar(self,m,a,b,w,d=None):
        super().beam("",m,a,b,w,d)

    def cone(self,m,x,y,z,end,r,R,k=8,lean=(0,0)):
        v = [(x+f*lean[0]+radius*cos(i*tau/k), y+f*lean[1]+radius*sin(i*tau/k),h)
             for f,radius,h in ((0,r,z),(1,R,end)) for i in range(k)]
        self.prism("",m,v,[tuple(reversed(range(k))),tuple(range(k,2*k))]+
                   [(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)])

    def ring(self,m,x,y,z,w,h,t,d,a=0,b=tau,k=24):
        # Individual wedge stones leave a hairline reveal between voussoirs.
        for i in range(k):
            v = [(x+(w+t*r)*cos(u),y+side*d/2,z+(h+t*r)*sin(u))
                 for side in (-1,1) for u,r in
                 [(a+(b-a)*(i+f)/k,r) for f,r in ((.004,0),(.004,1),(.996,1),(.996,0))]]
            self.prism("",m,v,[(0,1,2,3),(7,6,5,4)]+
                       [(j,j+4,4+(j+1)%4,(j+1)%4) for j in range(4)])

    def wire(self,start,end,sag,r=.08):
        a=start
        for i in range(1,13):
            u=i/12
            x,y,z=[p+(q-p)*u for p,q in zip(start,end)]
            b=x,y,z-4*sag*u*(1-u)
            self.pipe("dark",a,b,r,6)
            a=b

    def rubble(self,x,y,size,crystal=False):
        for i in range(8):
            u=x+self.r.uniform(-1,1)*size
            v=y+self.r.uniform(-1,1)*size
            r=size*self.r.uniform(.1,.38)
            z=self.z(u,v)-r*.86
            if crystal and i<4:
                h=size*self.r.uniform(1.1,3.2)
                dx=self.r.uniform(-.6,.6)*h
                self.cone("jade",u,v,z,z+h,r,r*.62,5,(dx,0))
                self.cone("fault_cyan" if i==1 else "patina",u+dx,v,z+h,z+h+r*1.5,r*.62,.012,5)
            else:
                self.box(self.r.choice(("ceramic","basalt","concrete_dark")),u,v,z+r*.76,
                         r*2,r*1.6,r*1.9,.07,(self.r.randrange(30),self.r.randrange(40),i*41))


def seal(s,x,y,z,r):
    """Dry turbine with a stationary, off-centre set of blades."""
    s.ring("brass",x,y,z,r,r,r*.09,r*.24)
    s.ring("patina",x,y,z,r*.82,r*.82,r*.145,r*.17)
    s.pipe("dark",(x,y-.22*r,z),(x,y+.2*r,z),r*.27,12)
    s.pipe("fault_cyan",(x,y-.24*r,z),(x,y-.2*r,z),r*.115,8)
    for i in range(9):
        a=i*tau/9
        s.bar("brass",(x+.23*r*cos(a+.37),y,z+.23*r*sin(a+.37)),
              (x+.84*r*cos(a),y,z+.84*r*sin(a)),r*.08,r*.14)


def hall(s,western):
    # Processional passage with no floor plate. The original hill is the walkable bed.
    h=s.high(7,8)
    for x in (-5.4,5.4):
        for j,y in enumerate((-7,0,7)):
            b=s.z(x,y)-1.6
            top=h+5
            s.cone("basalt",x,y,b,h+.6,1.45,1.2)
            s.cone("ceramic",x,y,h+.5,top,1,.74)
            for z,r,m in ((h+.6,1.23,"rust"), (h+1,1.06,"brass"),(top-.4,1,"brass"),(top,1.27,"ceramic")):
                s.cone(m,x,y,z-.23,z+.19,r,r*.94)
            s.box("dark",x*.8,y-1,h+1.1,.32,.42,2.8,.05)
            s.box("fault_warm",x*.8,y-1.23,h+1.2,.15,.08,1.8)
            s.bar("rust",(x,y,h+1.9),(x*.8,y-1,h+1.9),.15)
        for y in (-3.5,3.5):
            # A collapsed parapet built from different height courses.
            for i in range(4):
                v=y+i*1.38-2.07
                if i==2 and y*x<0:continue
                z=s.z(x,v)-.9
                a=h+s.r.uniform(1,3.8)
                s.box("concrete_dark",x,v,(a+z)/2,.95,1.37,a-z,.05)
                s.box("ceramic",x,v,a,1.2,1.44,.25,.035,(s.r.randrange(-7,7),0,0))
        s.box("basalt",x,0,h+5.35,1.8,16,.85,.06)
        s.pipe("rust",(x,-8,h+6),(x,8,h+6),.58)
        for v in range(-7,8,2):
            s.pipe("brass",(x,v-.1,h+6),(x,v+.1,h+6),.66)
        s.rubble(x*1.36,-7.8,1.25,x<0)
    for y in (-7,0,7):
        complete = y==-7 or (y==0 and western)
        if complete:
            s.ring("ceramic",0,y,h+5,4.75,5.6,1.35,1.9,0,pi,15)
            s.ring("brass",0,y-1,h+5,4.8,5.68,.21,.18,0,pi,15)
            s.ring("fault_cyan",0,y-.87,h+5,4.68,5.53,.16,.12,0,pi,15)
            s.box("brass",0,y,h+11.5,1.3,2.25,1.75,.12)
        else:
            s.ring("ceramic",0,y,h+5,4.75,5.6,1.35,1.9,0,.84,4)
            s.ring("ceramic",0,y,h+5,4.75,5.6,1.35,1.9,2.72,pi,2)
    seal(s,0,-7,h+8.1,1.85)
    s.bar("brass",(0,-7,h+9.9),(0,-7,h+11.4),.4)
    for x in (-3,3):
        s.wire((x,-7,h+10),(x,0,h+(10 if western else 8.6)),3,.055)
    # Fragments of the ribbed roof, with openings onto the sky.
    for i in range(12):
        a=i*pi/12
        if i in (4,5,7) or (i>6 and not western):continue
        x=5.25*cos(a)
        z=h+5+6.2*sin(a)
        y=-7+s.r.uniform(2.8,4.1) if western else -5.9
        s.box("patina" if i%3==0 else "rust",x,y,z,1.55,2*(y+7)+.5,.21,.02,(0,degrees(a)-90,0))
    # Submerged edge blocks and terraced amber waylights mark both routes.
    for u in (-3.5,3.5):
        for j in range(11):
            v=-8-j*1.55
            if -18.8<v<-8.6:continue
            z=s.z(u,v)
            s.box("concrete_dark",u,v,z-.36,.78,1.52,1,.04)
            if j%3==0:s.box("fault_warm",u,v,z+.15,.18,.36,.045)


def beacon(s,height):
    b=s.z(0,0)-6
    a=s.high(5,5)
    z=a+height
    s.cone("basalt",0,0,b,a+height*.32,7,4.9)
    s.cone("concrete_dark",0,0,a+height*.3,z,4.85,2.37)
    for i in range(8):
        t=tau*i/8
        x,y=cos(t),sin(t)
        h=(1 if i%2==0 else .73)*height
        s.cone("ceramic",5.6*x,5.6*y,b,a+h,1.65,1,5,(-2.6*x,-2.6*y))
        s.cone("brass",3*x,3*y,a+h-.12,a+h+1.2,1.13,.36,5)
        s.bar("rust",(x*6.1,y*6.1,a+height*.2),(x*3,y*3,a+h-1),.45)
        if i%2==0:
            s.bar("fault_cyan",(x*6.02,y*6.02,a+height*.6),(x*4.06,y*4.06,z-1.4),.17)
            s.bar("brass",(x*7,y*7,a+height*.35),(x*6,y*6,a+height*.61),.76)
            s.bar("brass",(x*6,y*6,a+height*.61),(x*4,y*4,z),.45)
    for f,r in ((.13,7.1),(.32,6),(.66,4.7),(.96,3.7)):
        h=a+height*f
        s.cone("rust",0,0,h-.94,h+.3,r-.4,r)
        s.cone("brass",0,0,h+.3,h+.55,r+.1,r+.1)
    s.cone("brass",0,0,z,z+3,3.3,.95)
    seal(s,0,0,z+10,7.3)
    s.ring("ceramic",0,0,z+10,8.45,8.45,.9,1.4,-.41,pi+.41,19)
    for side in (-1,1):
        s.bar("brass",(0,0,z-3),(9*side,0,z+9),1.15)
        s.cone("ceramic",9*side,0,z+8,z+21,.79,.07)
        s.wire((side*3,0,z-8),(side*9,0,z+10),4,.11)
    s.cone("brass",0,0,z+18.8,z+25,1.44,.025)


PITCH = 19
SPANS = 7
BREACH = SPANS//2

# Radius to piers, radius to homes, first bearing, direction of the water supply.
# Three chords, a breach and three chords. Preserve a wedge of empty sky behind
# each main silhouette and leave both the NE and SW radial approaches open.
ARCS = {
    "West":  (282, 299, 181.50,  1),
    "East":  (272, 289,  -6.32,  1),
    "South": (274, 301, -79.00, -1),
}


def end_tower(s,h):
    # A squat overflow chamber closes the pipe runs. Its level follows the
    # deck rather than adding another competing spire on high terrain.
    b=s.z(0,0)-4
    s.cone("basalt",0,0,b,h+9.8,4.6,3.25,12)
    for j in range(8):
        a=j*tau/8
        x,y=3.45*cos(a),3.45*sin(a)
        s.cone("ceramic",x,y,b,h+12,.95,.61,6)
        s.cone("brass",x,y,h+12,h+12.34,.69,.7)
        s.cone("rust",x,y,h+12.34,h+14,.44,.38)
    for z,r,m in ((h-.2,4.45,"ceramic"),(h+.42,4.32,"brass"),(h+10.36,4.47,"rust")):
        s.cone(m,0,0,z-.46,z+.25,r-.21,r,16)
    s.cone("concrete_dark",0,0,h+9.47,h+14,3.4,3.1,16)
    s.cone("brass",0,0,h+13.8,h+14.21,4.32,4.4,16)
    s.cone("patina",0,0,h+14.21,h+17.86,4.42,.88,16)
    s.cone("fault_warm",0,0,h+17.86,h+18.29,.86,.56)
    s.cone("brass",0,0,h+18.29,h+19.69,.53,.045)


def conduit(s,index,sign,h0,h1):
    # Local +X always runs clockwise around the basin. The deck breaks only
    # at the lost middle span, exposing two independently graded water lines.
    for x,h in ((0,h0),(PITCH,h1)):
        if x==(0 if sign>0 else PITCH):
            continue  # The next span owns this pier. The final tower owns the last one.
        a=s.z(x,0)-3
        s.cone("basalt",x,0,a,h-1,3.18,1.72)
        s.box("ceramic",x,0,(a+h)/2,2.36,4.38,h-a,.15)
        s.box("brass",x,0,h,4.26,5.45,.7,.07)
        for side in (-1,1):
            s.box("rust",x,2.24*side,h-3,.84,.48,6)
            s.box("fault_warm",x,2.5*side,h-2,.21,.09,2.96)
        if index not in (0,BREACH,BREACH+1):
            s.bar("brass",(x,0,h),(x,0,h+11),1.64)
    mid=PITCH/2
    if index==BREACH:
        s.ring("ceramic",mid,0,h1,8,8.6,2.2,4.4,0,.83,4)
        s.ring("ceramic",mid,0,h0,8,8.6,2.2,4.4,2.68,pi,2)
        s.rubble(mid,2.6,2.2,True)
        s.wire((0,0,h0),(PITCH,0,h1),4,.12)
        return
    h=h0
    s.ring("ceramic",mid,0,h,8,8.6,2.2,4.4,0,pi,17)
    for side in (-1,1):
        s.ring("rust",mid,2.26*side,h,8.4,9,.75,.22,0,pi,17)
        s.bar("concrete_dark",(0,side*1.7,h),(mid,side*1.7,h+10),.83,1.65)
        s.bar("concrete_dark",(PITCH,side*1.7,h),(mid,side*1.7,h+10),.83,1.65)
        s.wire((0,side*2.45,h+11),(PITCH,side*2.45,h+11),4)
    # Shrouded joints bridge the small angle between successive chords.
    s.box("basalt",mid,0,h+11,PITCH+.24,5,1.12,.11)
    for y,m in ((-1.81,"rust"),(1.81,"patina")):
        s.pipe(m,(-.1,y,h+12.2),(PITCH+.1,y,h+12.2),.76)
        for j in range(5):
            u=j*3.8
            s.pipe("brass",(u-.23,y,h+12.2),(u+.23,y,h+12.2),.85)
    for j in range(4):
        u=2.375+j*4.75
        s.box("ceramic",u,0,h+11.63,4.74,2.38,.2,.03)
    if index in (1,5):
        seal(s,mid,-2,h+9.56,1.66)


def tenement(s):
    # Abandoned houses along the outside streets. A full doorway at the front,
    # firebreaks and split gable ends towards the inner court.
    h=s.high(4,4)
    for x in (-3.6,3.6):
        for y in (-3.6,0,3.6):
            b=s.z(x,y)-1.7
            z=h+s.r.uniform(3,8)
            s.box("concrete_dark",x,y,(z+b)/2,1,1,z-b,.08)
            s.box("ceramic",x,y,z,1.2,1.32,.48,.06,(0,s.r.uniform(-12,12),0))
        for i in range(5):
            y=-2.5+i*1.25
            if i==2 and x>0:continue
            b=s.z(x,y)-1.6
            z=h+s.r.uniform(.4,3.9)
            s.box("ceramic",x,y,(z+b)/2,.65,1.22,z-b,.05)
        s.bar("rust",(x,-3.6,h+3.12),(x,3.6,h+3.12),.38,.33)
    for y in (-3.6,3.6):
        s.ring("ceramic",0,y,h+2.8,3.1,3,.68,1,0,pi,9)
        s.ring("rust",0,y-.52,h+2.8,3.18,3.04,.22,.16,0,pi,9)
    for i in range(s.r.randint(2,6)):
        a=i*.38
        s.box("patina",3.36*cos(a),0,h+2.8+3.29*sin(a),1.33,7.3,.24,0,(0,degrees(a)-90,0))
    s.rubble(3,-5,1.64,s.r.random()<.32)
    s.wire((-3.6,-3.6,h+3),(3.6,-3.6,h+3),.68,.04)


def hall_paths(survey):
    # Swing north at the back of the east hall around the original talus.
    for path in (((-223,12),(-244,12)),
                 ((218,-66),(231,-66),(234,-63),(237.2,-63),(238,-61),(240,-61))):
        for (x,y),(u,v) in zip(path,path[1:]):
            steps=1+int(hypot(x-u,y-v)*3)
            for i in range(steps+1):
                a,b=100*(x+(u-x)*i/steps),100*(y+(v-y)*i/steps)
                if next(survey.obstacles(a,b,55),None) is not None:
                    raise ValueError(("Existing obstruction",a,b))
                yield a,b,survey.ground(a,b)


def polar(r,t):
    return r*cos(radians(t)),r*sin(radians(t))


def plan_entry(s,sector,kind,index,xy,a,w,d,builder,args,primary=False,**extra):
    """One frame drives the mesh, the map footprint, and the growth anchors."""
    frame=Block(s,"Rim"+sector,xy,a)
    geo=s.groups[frame.name]
    begin=len(geo.vertices)
    builder(frame,*args)
    s.plots.append((builder.__name__,xy,a,args))
    cx=PITCH/2 if kind=="span" else 0
    x,y=frame.xy(cx,0)
    assert 220<=hypot(x,y)<=320
    z=frame.z(cx,0)
    xs,ys,zs=zip(*geo.vertices[begin:])
    def coords(*values):
        return [round(v,3) for v in values]
    s.plan["features"].append(dict(
        id=f"{sector}.{kind}.{index+1:02}", sector=sector, kind=kind,primary=primary,
        center=coords(x,y,z),angle=round(a,5),size=coords(w,d,max(zs)/100-z),
        footprint=[coords(*frame.xy(cx+u*w/2,v*d/2)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
        bounds=[coords(f(xs)/100,f(ys)/100,f(zs)/100) for f in (min,max)],**extra))


def build_arc(s,sector,radius,row,bearing,sign):
    delta=sign*degrees(2*asin(PITCH/(2*radius)))
    angles=[bearing+i*delta for i in range(SPANS+1)]
    nodes=[polar(radius,a) for a in angles]
    ground=s.survey.ground
    def bed(xy):
        return ground(100*xy[0],100*xy[1])/100
    def verify_site(xy,r):
        highest=max(s.survey.obstacles(100*xy[0],100*xy[1],100*r),default=-1e6)
        if highest/100>bed(xy)+.8:
            raise ValueError(("Occupied",sector,xy))
    for node in nodes:
        verify_site(node,2.7)
    # The break allows a level change while each intact stretch remains flat.
    low=max(map(bed,nodes[:BREACH+1]))+8.4
    high=max(map(bed,nodes[BREACH+1:]))+8.4
    elevations=[low]*(BREACH+1)+[high]*(SPANS-BREACH)
    s.plan["arcs"][sector]=dict(radius=radius,houseRadius=row,pitch=PITCH,
                               bearings=[round(a,5) for a in angles])
    for i in range(SPANS):
        a=(angles[i]+angles[i+1])*.5-90
        p,q=(i+1,i) if sign>0 else (i,i+1)
        h0,h1=elevations[p],elevations[q]
        plan_entry(s,sector,"span",i,nodes[p],a,PITCH,5,conduit,(i,sign,h0,h1),
                   start=[round(v,3) for v in nodes[i]],
                   end=[round(v,3) for v in nodes[i+1]],broken=i==BREACH)
    plan_entry(s,sector,"beacon",int(sector=="South"),nodes[-1],angles[-1]-90,
               9.2,9.2,end_tower,(high,))
    # Door axes line up with the five middle arches. The end bays stay empty.
    for i in range(1,SPANS-1):
        t=(angles[i]+angles[i+1])*.5
        xy=polar(row,t)
        verify_site(xy,6.4)
        plan_entry(s,sector,"house",i-1,xy,t-90,8.2,8.2,tenement,(),bay=i+1)


def build():
    s=Station()
    s.survey=Survey()
    s.random=Random(91832)
    s.keepouts=[(100*(x-r),100*(x+r),100*(y-r),100*(y+r),key)
                for x,y,r,key in keepouts() if y-r<112 and hypot(x,y)>150]
    s.passage=list(hall_paths(s.survey))
    s.plots=[]
    s.plan=dict(units="m",axes="basin-local east, north, up. Center Z on terrain. Angle CCW from east.",
                arcs={},features=[])
    plan_entry(s,"West","hall",0,(-233,12),90,13.7,17.2,hall,(True,),primary=True)
    plan_entry(s,"East","hall",0,(228,-66),-90,13.7,17.2,hall,(False,),primary=True)
    plan_entry(s,"South","beacon",0,(83,-266),192,15,15,beacon,(67,),primary=True)
    for sector,layout in ARCS.items():
        build_arc(s,sector,*layout)
    for g in s.groups.values():
        x,y,_=zip(*g.vertices)
        # The existing east and west approach lamps extend into the forecourt.
        assert max(y)<11200 and min(hypot(u,v) for u,v in zip(x,y))>20000
    return s


if __name__=="__main__":
    print([(key,len(g.vertices)) for key,g in build().groups.items()])
