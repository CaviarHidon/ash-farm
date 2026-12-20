"""Surface detail for the dry city's streets. All distances in local metres.

NY_Erosion is visual only. The roadway supplies the walking surface. Cracks
and sand interrupt the lane paint. Three-dimensional debris starts outside
the two-metre strip on each side of the street centreline.
"""
from math import copysign, cos, hypot, sin, tau
from random import Random

import ny_curve
import ny_plan as plan


class _Road:
    """A right-handed street frame with u along the road, v to the left."""
    def __init__(self,d,x,y,horizontal,length,rng):
        self.d,self.x,self.y = d,x,y
        self.horizontal,self.length,self.r = horizontal,length,rng
        self.line,self.half = None,5.

    @classmethod
    def along(cls,d,line,half,rng):
        road=cls(d,*line[0],True,ny_curve.length(line),rng)
        road.line,road.half=line,half
        return road

    def pavement(self,u,v,z):
        x,y,tx,ty=ny_curve.frame(self.line,u)
        # Only squeeze the shoulder of the 10 m template. Even on a lane
        # the broken asphalt and high drifts stay out of the central 4 m.
        if abs(v)>2:
            edge=abs(v)
            if edge>4.75:
                # Taper wide brush strokes into the curb without pinching
                # both sides of a ribbon to the same vertex.
                edge=5-.25/(1+4*(edge-4.75))
            v=copysign(2+(edge-2)*(self.half-2)/3,v)
        if z>.018:
            z=.018+(z-.018)*(self.half-2)/3
        return x-v*ty,y+v*tx,z

    def surface(self,mat,points,faces):
        if self.line is not None:
            pts=[self.pavement(*point) for point in points]
        elif self.horizontal:
            pts=[(self.x+u,self.y+v,z) for u,v,z in points]
        else:
            pts=[(self.x-v,self.y+u,z) for u,v,z in points]
        self.d.surface(mat,pts,faces)

    def windblown(self,points,faces,density):
        # Keep the coverage independent of UV0. A bank and the feathered
        # streak leaving it may lie in different projection planes.
        self.surface("road_sand",points,faces)
        groups=getattr(self.d.s,"groups",None)
        if groups and self.d.group in groups:
            g=groups[self.d.group]
            if not hasattr(g,"coverage"):
                g.coverage={}
            first=len(g.vertices)-len(points)
            g.coverage.update((first+i,v) for i,v in enumerate(density))

    def ribbon(self,mat,knots,z):
        """Monotone tapered strip. Displace both edges together at a bend."""
        u,v,_=knots[0]
        dx,dy,_=knots[-1]
        dx,dy=dx-u,dy-v
        scale=.5/hypot(dx,dy)
        if mat=="dune_sand":
            pts=[]
            weights=[]
            for i,(u,v,w) in enumerate(knots):
                core=(.61 if not i else .14 if i==len(knots)-1 else .81)
                for s in (-1,0,1):
                    pts.append((u-s*dy*w*scale,v+s*dx*w*scale,z))
                    weights.append(0. if s else core)
            self.windblown(pts,[(i,i+3,i+4,i+1) for i in range(len(pts)-3) if i%3!=2],weights)
            return
        pts=[(u-s*dy*w*scale,v+s*dx*w*scale,z) for u,v,w in knots for s in (-1,1)]
        self.surface(mat,pts,[(i,i+2,i+3,i+1) for i in range(0,len(pts)-2,2)])

    def fracture(self,a,b,width,count,branches):
        # Cracks die away into hairlines. The short secondary breaks share a
        # vertex with the parent fracture and depart in alternating directions.
        r=self.r
        dx,dy=b[0]-a[0],b[1]-a[1]
        scale=hypot(dx,dy)
        nx,ny=-dy/scale,dx/scale
        knots=[]
        for i in range(count+1):
            t=i/count
            bend=r.uniform(-.52,.52)*scale/count if 0<i<count else 0
            w=width*(.12+.88*sin(t*3.14159)**.6)*r.uniform(.5,1.25)
            knots.append((a[0]+dx*t+nx*bend,a[1]+dy*t+ny*bend,w))
        if width>.096:
            self.ribbon("soot",[(x,y,w*2.45) for x,y,w in knots],.006)
        self.ribbon("fissure",knots,.013 if branches else .016)
        for k in range(branches):
            u,v,_=knots[r.randrange(1,count)]
            step=r.uniform(.62,2.15)*(1 if k%2 else -1)
            creep=r.uniform(.03,.17)
            end=(u+step*nx+creep*dx,max(-4.5,min(4.5,v+step*ny+creep*dy)))
            if hypot(end[0]-u,end[1]-v)>.5:
                self.fracture((u,v),end,width*.53,r.randint(3,5),0)

    def grit(self,u,v,size):
        # A sheared fragment of roadstone with its cut face above the asphalt.
        r=self.r
        a=r.random()*tau
        corners=[(u+size*cos(a+k*1.571),v+size*.75*sin(a+k*1.571),-.014)
                 for k in range(4)]
        crest=(u+size*.23,v-size*.16,size*r.uniform(.34,.87))
        self.surface(r.choice(("basalt","shale","tarmac","sandstone")),corners+[crest],
                     [(i,(i+1)%4,4) for i in range(4)])

    def pothole(self,u,side):
        # Each broken lip rises toward the dark centre. Unequal rim heights,
        # gaps and slumped asphalt pieces give it a shadow at grazing angles.
        r=self.r
        v=side*r.uniform(3.31,3.65)
        size=r.uniform(1.05,2.28)
        depth=r.uniform(.57,1.06)
        n=r.randint(7,9)
        rings=[]
        for i in range(n):
            a=tau*(i+r.uniform(-.27,.27))/n
            t=r.uniform(.72,1.09)
            rings.append((size*cos(a)*t,depth*sin(a)*t,r.uniform(.46,.71)))
        floor=[(u,v,.008)]
        for x,y,t in rings:
            floor.append((u+x*.94,v+y*.94,.008))
        self.surface("fissure",floor,[(0,i+1,(i+1)%n+1) for i in range(n)])
        fill=[(u+x*t*.84,v+y*t*.8,.015) for x,y,t in rings]
        self.surface(r.choice(("soot","basalt","dune_sand")),fill+[(u,v,.015)],
                     [(n,i,(i+1)%n) for i in range(n)])
        for i,(x,y,t) in enumerate(rings):
            if r.random()<.16:
                continue
            a,b,k=rings[(i+1)%n]
            h=r.uniform(.046,.175)
            pts=[(u+x,v+y,-.018),(u+a,v+b,-.018),
                 (u+a*k,v+b*k,h*.61),(u+x*t,v+y*t,h),
                 (u+a*k,v+b*k,.006),(u+x*t,v+y*t,.006)]
            self.surface(r.choice(("basalt","tarmac","tarmac")),pts,
                         [(0,1,2),(0,2,3),(2,4,5,3),(0,3,5),(1,4,2)])
        for _ in range(r.randint(3,6)):
            self.grit(u+r.uniform(-1.54,1.54)*size,v+r.uniform(-1,1),r.uniform(.055,.207))
        direction=r.choice((-1,1))
        self.fracture((u+direction*.71*size,v),
                      (u+direction*r.uniform(2.6,5.4),v*.53),.061,6,1)

    def drift(self,u,side,half,high):
        # The nose divides into two long shallow horns. The steep face hugs
        # the curb, with a shallow apron falling towards the running lanes.
        r=self.r
        skew=r.uniform(-.22,.22)
        width=r.uniform(1.45,2.64)
        phase=r.random()*tau
        vertices=[]
        rows = 8 if high>.26 else 6
        for j in range(rows):
            t=2*j/(rows-1)-1
            foot=.58+.42*(1-t*t)
            peak=high*(1-abs(t)**1.7)*(.95+.11*sin(phase+t*6))
            for k,(a,f) in enumerate(((0,0),(.34,.20),(.59,.57),(.81,1),(1,0))):
                along=u+half*(t+skew*(a-.5))
                lateral=4.99-(1-a)*width*foot
                ripple=(.035+.1*(1-a))*sin(phase+7*t+3*a)
                vertices.append((along,side*(lateral+ripple),peak*f-.018))
        faces=[]
        for j in range(rows-1):
            for k in range(4):
                i=j*5+k
                f=(i,i+5,i+6,i+1)
                faces.append(f if side>0 else f[::-1])
        # At the foot of a bank allow coarse grains of asphalt to show through.
        # Hold the crest solid, even from a grazing first-person angle.
        self.windblown(vertices,faces,[min(1.,max(0.,(p[2]+.018)*11.2)) for p in vertices])
        # Long ribbons of grains mark where crosswinds pull sand off the crest.
        for k in range(r.randint(2,3)):
            x=u+half*r.uniform(-.82,.15)
            y=side*r.uniform(2.32,4.05)
            reach=r.uniform(2.1,4.7)
            drift=r.uniform(.8,2.92)*side
            w=r.uniform(.11,.42)
            knots=[]
            for i in range(5):
                t=i/4
                knots.append((x+t*reach,y-drift*t+.24*side*sin(t*5),
                              w*(.035+(1-t)**1.7)))
            self.ribbon("dune_sand" if k!=1 else "gravel",knots,.0075+.002*k)

    def weather(self,dust,wear,main,sensitive,focus):
        r,L=self.r,self.length
        side=1 if r.random()<.55 else -1
        # A skewed stress crack running across one or both wheel tracks.
        count=int(r.random()<wear)+int(r.random()<wear*.28)+int(focus)
        for k in range(count):
            u=r.uniform(8,L-8) if k==0 else (L*.72 if k==1 else L*.27)
            if k==0 and r.random()<.29:
                # Lengthwise joints open on the vehicle tracks, with staggered
                # neighbouring splits in the direction of the gutter.
                self.fracture((u-5,side*1.27),(u+5,side*r.uniform(.78,2.65)),
                              r.uniform(.055,.106),13,2)
            else:
                self.fracture((u,side*r.uniform(1.6,4.38)),
                              (u+r.uniform(-4,4),-side*r.uniform(.51,4.27)),
                              r.uniform(.053,.137),r.randint(7,11),r.randint(1,3))
            side*=-1
        if not sensitive and (r.random()<wear*.47 or focus):
            self.pothole(r.choice((r.uniform(10,14),L-r.uniform(10,14))),-side)
        if not sensitive and (r.random()<dust or focus):
            cross=main and r.random()<.62
            half=r.uniform(3.5,6.65)
            u=r.choice((10,L-10)) if cross else r.uniform(13,L-13)
            high=r.uniform(.21,.48) if abs(u-L*.5)>half+3 else r.uniform(.11,.19)
            self.drift(u,side,half,high)
        if focus and not sensitive:
            self.drift(L*.69,-side,5.28,.18)
        if r.random()<dust*.63 or focus:
            # Flat tongues crossing the ends of the paint at crosswalks.
            u=r.choice((7,L-7))
            extent=r.uniform(3.1,7.8)
            for k in range(3 if main or focus else 2):
                start=u+k*.43
                span=extent*(1-.21*k)
                w=r.uniform(.16,.61)
                self.ribbon("dune_sand",[(start,side*4.87,w),
                            (start+.35,side*(4.87-span*.34),w*.79),
                            (start+1.53,side*(4.87-span*.68),w*.36),
                            (start+2.28,side*(4.87-span),.013)],.008+.003*k)


class _RoomWear(_Road):
    """Non-blocking wear. Positive u points into the doorway, v to the left."""
    def __init__(self,d,door,yaw,length):
        x,y,self.floor = door
        if yaw:
            # A separate frame turns both floor marks and overhead drop leads
            # without changing the shared road district for the next doorway.
            d = type(d)(d.s,d.group)
            d.orient(x,y,yaw)
        super().__init__(d,x,y,False,length,Random(round(x*100)*90001+round(y*100)))

    def surface(self,mat,points,faces):
        super().surface(mat,[(u,v,self.floor+z) for u,v,z in points],faces)

    def ration_sheet(self,u,v):
        # One dog-eared corner is lifted, the ink remains on the flat section.
        a = self.r.uniform(0,tau)
        def p(x,y,z=.008):
            return (u+x*cos(a)-y*sin(a),v+y*cos(a)+x*sin(a),z)
        self.surface("paper",[p(-.13,-.18),p(.13,-.18),p(.13,.06),p(.02,.18),
                              p(-.13,.18),p(.105,.155,.066)],[(0,1,2,3,4),(2,5,3)])
        for i in range(3):
            y = .063-.053*i
            w = .034 if not i else .012
            x = self.r.uniform(.013,.103)
            self.surface("rust" if not i else "grease",
                         [p(-.098,y-w,.011),p(x,y-w,.011),p(x,y,.011),p(-.098,y,.011)],
                         [(0,1,2,3)])

    def impact(self,u,v):
        r = self.r
        # A shrapnel strike has an exposed centre, a chipped edge and a
        # directional spray of grit. Leave gaps between the fractured tiles.
        size = r.uniform(.25,.54)
        rim = []
        for i in range(12):
            a = (i+r.uniform(-.3,.3))*tau/12
            k = size*r.uniform(.59,1.32)
            rim.append((k*cos(a),k*.76*sin(a)))
        for m,s,z in (("soot",1.59,.004),("concrete_dark",1,.009),("fissure",.67,.012)):
            self.surface(m,[(u+s*x,v+s*y,z) for x,y in rim]+[(u,v,z)],
                         [(12,i,(i+1)%12) for i in range(12)])
        for _ in range(12):
            du = r.uniform(-1,1)
            self.grit(u+du,v+r.uniform(-.84,.84),r.uniform(.04,.15)*(1-.43*abs(du)))
        self.fracture((u,v),(u+r.uniform(-1.3,1.75),-v*.92),.053,9,2)
        self.fracture((u,v),(u+1.73,v*1.27),.037,6,0)

    def drop_lead(self,side,u):
        # Twin feeds tied at one end. The sheared one curls away from the
        # conduit. Both remain well above a standing first-person camera.
        def p(v,z):
            return self.x+side*v,self.y+u-v*.23,z
        for n in range(7):
            v = -3.4+n*1.09
            a,b = p(v,3.21-.052*n*(7-n)),p(v+1.09,3.21-.052*(n+1)*(6-n))
            self.d.beam("rubber",a,b,.039)
        points = [p(v,z) for v,z in ((-3.4,3.2),(-2.74,2.84),(-2.55,2.41),(-2.25,2.32))]
        for a,b in zip(points,points[1:]):
            self.d.beam("rubber",a,b,.054)
        for i in (-1,1):
            self.d.beam("brass",points[-1],p(-2.12,2.29+.039*i),.018)

    def scatter(self,kind):
        r = self.r
        side = r.choice((-1,1))
        # Sand fingers taper from the jamb and curl back into the room.
        for j in range(3):
            v = side*(1.09-.32*j)
            u = r.uniform(2.3,4.1)-.42*j
            self.ribbon("dune_sand",[(.02,v,.35-j*.07),(.49,v*1.05,.28),
                        (u*.59,v*1.29,.16),(u*.84,v*1.37,.072),(u,v*1.28,.012)],.004+j*.002)
        short = kind in ("market","control_tower","quarantine")
        if short:
            self.fracture((1,-1.8),(2.51,1.8),.038,8,0)
            return
        ordinary = kind.startswith(("row_","tower_","tenement_","house_"))
        u = self.length*r.uniform(.59,.86) if ordinary else self.length+.48
        v = side*r.uniform(1.24,2.42)
        self.impact(u,v if kind!="empire" else 3.48)
        if ordinary:
            self.fracture((self.length,3),(self.length*1.51,-2.7),.045,11,2)
            for i in range(r.randrange(2,5)):
                self.ration_sheet(u+r.uniform(-1.2,1.73),-v*.74+r.uniform(-.86,.86))
            if r.random()<.76:
                self.drop_lead(side,self.length*r.uniform(.57,1.17))
        elif kind not in ("repairs","empire"):
            self.impact(u+3.45,-side*3.16)


def build(d,cells,parcels,edges,stations):
    """Stable per-block erosion. Exposed banks collect more sand than downtown."""
    import ny_lanes
    fx,fy,fw,fh=plan.FARM
    junctions={}
    for (i,j),(k,l) in edges:
        horizontal=i!=k
        a,b=(i,j),(k,l)
        line=ny_lanes.line(a,b)
        half=ny_lanes.width(a,b)
        junctions.setdefault(a,[]).append((line[1],half))
        junctions.setdefault(b,[]).append((line[-2],half))
        adjacent=((i,j),(i,j-1) if horizontal else (i-1,j))
        district=next(cells[key] for key in adjacent if key in cells)
        outer=any(key not in cells for key in adjacent)
        # Ground decals alone on crossings into the farm and station ramps.
        farm=fx<=i<=k<=fx+fw and fy<=j<=l<=fy+fh
        station=((i+k)*.5,(j+l)*.5) in stations
        broadway=4<=j<=20 and abs(i-6+(j-4)/4)<1.1
        quiet=farm or station or broadway
        main=(j in (-6,3,5,9,15,17,21,35) if horizontal else i in (2,5,6,14,20,24))
        # Exposed gateways, old tenements and public squares get extra detail.
        special=any(parcels.get(key,(1,1,""))[2] in ("depot","tenement","times","theatre")
                    for key in adjacent)
        focus=special or (11<=i<=15 and -14<=j<=-8)
        wind=.14*sin(i*.71+j*.53)+.12*cos(i*.97-j*.21)
        dust=(.84 if outer else .48 if district in ("Queens","Brooklyn") else .34)+wind
        wear=(.82 if district in ("Bronx","Harlem","Downtown") else .63)-wind
        r=Random(84153+i*7919+j*43+int(horizontal))
        road=_Road.along(d,line,half,r)
        road.weather(dust,wear,main,quiet,focus)
    # Turning traffic broke up a subset of the junctions. Draw each only once,
    # in plan, with a fresh seed so the adjoining blocks remain independent.
    for i,j in sorted(junctions):
        r=Random(18311+i*8191+j*103)
        if r.random()>.15 and not (11<=i<=15 and -14<=j<=-8):
            continue
        tangent,half=r.choice(junctions[i,j])
        corner=_Road.along(d,[ny_lanes.node((i,j)),tangent],half,r)
        reach=half*.6
        corner.fracture((r.uniform(-reach,reach),-3.1),(r.uniform(-reach,reach),3.1),
                        r.uniform(.054,.113),8,2)
    # The final, level stretch of the 04 causeway is still part of the city
    # arrival. Stay inside the guardrails and stop before the first junction.
    x,y=ny_lanes.node(plan.ENTRY)
    for n in range(3):
        _Road(d,x,y-126+40*n,False,40,Random(772+n)).weather(.96,1,True,False,True)
    # Reuse the actual floor heights, including the scaled civic foundations.
    # The airport's two entrances share one floor, so only use the south door.
    import ny_access
    for name,points in ny_access.entrances()[0].items():
        kind = name.split()[-1]
        if kind not in ("airport","camp","stadium","lookout"):
            door,inside = points[-2:]
            _RoomWear(d,door,*ny_access.door_frame(kind,door,inside)).scatter(kind)
