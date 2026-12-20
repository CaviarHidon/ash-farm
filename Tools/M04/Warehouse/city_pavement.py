"""Curb stones, scored walks, drains and utility cuts. All distances in metres.

A curb runs counterclockwise around its parcel, with the sidewalk to the left.
Use the very same joins and trims as the residential paving mesh, including the
small outer triangle at a turn where two yards meet without a dividing street.
"""
from math import atan2, cos, degrees, dist, hypot, sin, tau
from random import Random

import ny_aprons
import ny_curve
import ny_housing
import ny_lanes as lanes
import ny_paving
import ny_plan as plan


def frontages():
    houses=ny_housing.inventory()[0]
    for lot,(w,h,kind) in sorted(plan.lots()[1].items()):
        if kind in ("farm","plaza"):
            continue
        if lot in houses:
            edges=lanes.rim(lot)
            widths=[lanes.width(*e) for e in edges]
            outer,corners=ny_paving._ring(edges,widths,0.)
            for i,width in enumerate(widths):
                if corners[i]:
                    yield lot,corners[i],True
                if width:
                    yield lot,outer[i],False
        else:
            for a,b in ny_aprons.outline(lot,w,h):
                yield lot,[a,b],False


def profile(m,mat,section,start=-.5,end=.5):
    # Section points go up the street face, then across the top to the yard.
    verts=[(x,y,z) for x in (start,end) for y,z in section]
    n=len(section)
    m.surface(mat,verts,[(k,k+n,k+n+1,k+1) for k in range(n-1)])


def edging(city):
    for name,mat,h in (("CurbCut","concrete",.123),("CurbOld","floor",.119),
                       ("CurbSettled","concrete_dark",.112),("CurbShoulder","floor",.119)):
        m=city.model(name)
        # Blue-grey granite with an eased front arris, caulk at the sidewalk
        # and bituminous bedding visible between individual stone sections.
        profile(m,"grease",[(-.014,.002),(-.014,.109),(.181,.109),(.205,.108)])
        profile(m,mat,[(-.031,.009),(-.031,h-.026),(-.024,h-.009),(-.011,h),
                       (.158,h-.002),(.17,h-.006),(.17,.107)],-.496,.496)
        for x,step in ((-.496,.004),(.496,-.004)):
            f=[(x,-.031,.01),(x,-.031,h-.026),(x,-.011,h),
               (x,.17,h-.004),(x,.17,.109),(x,-.012,.01)]
            m.surface(mat,f,[tuple(range(6)) if step>0 else tuple(reversed(range(6)))])
        # Concave channel. The sand and cracks in NY_Erosion remain above it.
        profile(m,"concrete_dark",[(-.281,.0014),(-.246,.003),(-.101,.003),(-.03,.014)])
        profile(m,"grease",[(-.316,.002),(-.28,.002)])
        # A saw joint never crosses the sloping approach on the adjacent side.
        if name=="CurbShoulder":
            continue
        m.strip("grease",(-.499,.176,.1085),(-.499,1.662,.1085),.011)
        m.strip("concrete",(-.484,.182,.11),(-.484,1.66,.11),.012)
    m=city.model("CurbReturn")
    profile(m,"floor",[(-.03,.004),(-.03,.094),(-.011,.12),(.136,.116),(.15,.106)])
    profile(m,"concrete_dark",[(-.24,.0025),(-.03,.007)])
    m=city.model("CurbScore")
    m.strip("grease",(-.49,.008,.109),(.49,.008,.109),.016)
    m.strip("concrete",(-.49,.026,.111),(.49,.026,.111),.019)


def drainage(city):
    m=city.model("CurbInlet")
    # Dark catch basin, raised rolled frame, two independent grates and a
    # narrow curb throat. The existing curb is visible between the uprights.
    m.block("ink",(0,-.36,.003),(1.248,.617,.018))
    m.block("face_steel",(0,-.046,.078),(1.244,.051,.157),bevel=.008)
    m.block("ink",(0,-.077,.072),(1.095,.024,.076))
    for i in range(-3,4):
        m.block("face_steel",(i*.164,-.09,.067),(.024,.022,.094))
    m.block("face_zinc",(0,.023,.153),(1.27,.244,.048),bevel=.009)
    for t in (-.661,-.1):
        m.block("face_steel",(0,t,.017),(1.256,.048,.021))
    for s in (-.608,0,.608):
        m.block("face_steel",(s,-.37,.021),(.044,.559,.016))
    for i in range(-8,9):
        if i:
            m.block("steel",(i*.066,-.38,.019),(.025,.51,.017))
    for t in (-.25,-.484):
        m.block("face_steel",(0,t,.021),(1.19,.018,.017))
    for s in (-.582,.582):
        m.tube("dark",(s,.048,.17),(s,.048,.183),.026,6)
    m.sign("ink","DUMP NO WASTE",(0,.04,.18),.052,"top")
    for name,legend in (("StreetSewer","SEWER"),("StreetElectric","ELECTRIC")):
        m=city.model(name)
        # Cast rings and a relief grid sit inside a dark tar repair. A pair of
        # lifting slots and the street department legend identify the cover.
        for r,z,mat in ((.454,.005,"grease"),(.407,.013,"rust"),(.386,.018,"steel"),
                        (.365,.019,"ink"),(.342,.022,"face_steel"),(.279,.024,"dark")):
            m.tube(mat,(0,0,-.011),(0,0,z),r,32)
        for side in (-1,1):
            m.block("ink",(side*.313,0,.024),(.027,.071,.006))
            for k in range(-2,3):
                for j in range(3):
                    u=.081*k
                    v=side*(.098+.065*j)
                    if hypot(u,v)<.242:
                        m.block("steel",(u,v,.026),(.065,.046,.009))
        m.sign("zinc",legend,(0,0,.029),.059,"top")
        m.sign("ink","N Y C",(0,-.314,.025),.032,"top")
    m=city.model("StreetValve")
    m.tube("grease",(0,0,-.01),(0,0,.005),.158,16)
    m.tube("face_steel",(0,0,.005),(0,0,.013),.137,16)
    m.tube("ink",(0,0,.013),(0,0,.015),.113,16)
    m.tube("steel",(0,0,.015),(0,0,.018),.094,8)
    m.block("dark",(0,0,.021),(.062,.062,.012))


def patchwork(city):
    # Saw-cut edges get a slightly irregular overband of sealant and a worn,
    # broken outline beyond the cut, with two screw-down steel access plates.
    for i in range(3):
        r=Random(442+i)
        m=city.model("PavementCut"+str(i))
        corners=[(-1.42,-.612),(1.42,-.612),(1.42,.612),(-1.42,.612)]
        rim=[]
        for a,b in zip(corners,corners[1:]+corners[:1]):
            w=int(dist(a,b)*6)
            for k in range(w):
                p,q=(u+(v-u)*k/w for u,v in zip(a,b))
                rim.append((p*(1+r.uniform(.006,.041)),q*(1+r.uniform(.014,.084)),.0016))
        m.surface("grease",rim+[(0,0,.0016)],[(len(rim),k,(k+1)%len(rim)) for k in range(len(rim))])
        m.surface("tarmac",[(x,y,.0032) for x,y in corners],[(0,1,2,3)])
        if i==1:
            for x in (-.55,.55):
                m.block("face_steel",(x,0,.009),(1.084,1.122,.024),bevel=.006)
                m.block("tread",(x,0,.018),(.955,.968,.011))
                for s in (-.472,.472):
                    for t in (-.493,.493):
                        m.tube("dark",(x+s,t,.022),(x+s,t,.028),.021,6)
        else:
            for j in range(r.randrange(2,6)):
                p=r.choice(corners)
                x,y=p[0]*r.uniform(-.94,.94),p[1]
                m.strip("grease",(x,y,.0048),(x+r.uniform(-.19,.16),y*r.uniform(.61,.92),.0048),.016)


def pave(city):
    shoulders=set()
    for (a,b),offsets in ny_aprons.landings().items():
        if offsets[0]<3:
            shoulders.add(a)
        if offsets[-1]>dist(a,b)-3:
            shoulders.add(b)
    for lot,path,turn in frontages():
        i,j=lot
        r=Random((137*i+7*j)*1024+int(path[0][0]*23+path[0][1]*49))
        length=ny_curve.length(path)
        cuts=ny_aprons.landings().get(tuple(path),()) if len(path)==2 else ()
        drain=length>19 and r.random()<.42
        if drain:
            s=r.choice((3.5,length-4.1,length-2.9))
            if any(abs(s-offset)<1.594 for offset in cuts):
                s=4.108 if s<length*.5 else length-4.108
            x,y,tx,ty=ny_curve.frame(path,s)
            city.place("CurbInlet",(x,y,0),degrees(atan2(ty,tx)),reach=44)
        for p,q in zip(path,path[1:]):
            run=dist(p,q)
            if run<.008:
                continue
            n=1 if turn else max(1,round(run/r.uniform(1.72,2.22)))
            def at(t):
                return (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,0)
            for k in range(n):
                u=r.random()
                name="CurbReturn" if turn else "CurbSettled" if u<.052 else "CurbCut" if u<.293 else "CurbOld"
                start,end=run*k/n,run*(k+1)/n
                if (p in shoulders and start<ny_aprons.DEPTH or
                    q in shoulders and start>run-ny_aprons.DEPTH):
                    name="CurbShoulder"
                for offset in cuts:
                    lo,hi=offset-ny_aprons.FLARE,offset+ny_aprons.FLARE
                    if lo<end and hi>start:
                        if lo-start>.104:
                            city.aligned(name,at(start/run),at(lo/run),reach=44)
                        start=max(start,hi)
                if end-start>.104 or not cuts:
                    city.aligned(name,at(start/run),at(end/run),reach=44)
            if not turn and run>1.7:
                u=ny_aprons.DEPTH if p in shoulders else 0
                v=ny_aprons.DEPTH if q in shoulders else 0
                if run-u-v>.32:
                    a=ny_aprons.point(p,q,u,1.59)
                    b=ny_aprons.point(p,q,run-v,1.59)
                    city.aligned("CurbScore",(*a,0),(*b,0),reach=31)


def utilities(city):
    for a,b in lanes.links():
        i,j=a
        horizontal=j==b[1]
        r=Random(1801+2079*i+31*j+horizontal)
        path=lanes.line(a,b)
        length=ny_curve.length(path)
        half=lanes.width(a,b)
        if length<22:
            continue
        side=r.choice((-1,1))
        def place(name,s,t,scale=1):
            x,y,tx,ty=ny_curve.frame(path,s)
            city.place(name,(x-ty*t,y+tx*t,0),degrees(atan2(ty,tx)),scale,reach=42)
        if r.random()<.68:
            place("StreetSewer" if r.random()<.72 else "StreetElectric",
                  r.uniform(9,length-9),side*r.uniform(.89,1.34))
        if r.random()<.29:
            place("StreetValve",r.uniform(9,length-9),side*(half-.92))
        if r.random()<.32:
            place("PavementCut"+str(r.choice((0,0,1,2,2))),r.uniform(11,length-11),-side*half*.47,
                  (r.uniform(.82,1.36),r.uniform(.63,1.25),1))


def build(city):
    ramps(city)
    edging(city)
    drainage(city)
    patchwork(city)
    pave(city)
    utilities(city)


def warning_tiles(m,origin,width,depth,pitch):
    """Three separately cast plates. All rings follow the landing's slope."""
    dx,dy=pitch
    rng=Random(914 if width<1.3 else 739)
    def ring(x,y,z,r,n):
        return [origin(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)]
    def sides(material,bottom,top):
        n=len(top)
        m.surface(material,bottom+top,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    def cap(material,points):
        m.surface(material,points,[tuple(range(len(points)))])

    # The rim drops to the exposed metal backing at every seam. Keep the
    # bolt heads between the domes rather than burying them in a stud.
    for left,right in ((-width/2,-2.5*dx),(-2.5*dx,2.5*dx),(2.5*dx,width/2)):
        def rim(margin,z):
            a,b,d,c=left+margin,right-margin,depth/2-margin,.009
            return [origin(x,y,z) for x,y in ((a+c,-d),(b-c,-d),(b,-d+c),(b,d-c),
                                                (b-c,d),(a+c,d),(a,d-c),(a,-d+c))]
        top=rim(.006,0)
        sides("brass",rim(.002,-.002),top)
        cap("old_paint",top)
        for x in (left+.029,right-.029):
            for s in (-1,1):
                y=s*(depth/2-.025)
                cap("grease",ring(x,y,.0007,.016,10))
                head=ring(x,y,.003,.0115,8)
                sides("face_steel",ring(x,y,.0005,.013,8),head)
                cap("face_steel",head)
                t=rng.uniform(0,tau)
                u,v=.008*cos(t),.008*sin(t)
                m.strip("grease",origin(x-u,y-v,.0037),origin(x+u,y+v,.0037),.0034)
        # Short ribs pressed in the gaps between rows. Leave a channel
        # along each seam for water and fine sand.
        for row in (-1.5,-.5,.5,1.5):
            y=row*dy
            a,b=left+.024,right-.024
            cap("brass",[origin(a,y-.004,0),origin(b,y-.004,0),origin(b,y,.0018),origin(a,y,.0018)])
            cap("yellow",[origin(a,y,.0018),origin(b,y,.0018),origin(b,y+.004,0),origin(a,y+.004,0)])

    for col in range(-7,8):
        for row in range(-2,3):
            x,y=col*dx,row*dy
            # A worn path crosses the middle blocks. Paint is lost at the
            # contact surface first, leaving a narrow enamel skirt below.
            wear=rng.random()-.065*abs(col)
            z=.0098-.0023*max(0,wear)
            crown=ring(x,y,z,.015,8)
            sides("yellow",ring(x,y,0,.024,8),crown)
            cap("face_steel" if wear>.82 else "brass" if wear>.48 else "yellow",crown)


def ramps(city):
    """Fluted shoulders and a stippled metal plate follow the actual gradient."""
    m=city.model("CrossingApron")
    slope=(ny_aprons.TOP-ny_aprons.LOW)/ny_aprons.DEPTH
    def at(x,y,t=0):
        return x,y,ny_aprons.LOW+y*slope+t
    def rect(mat,x,y,w,d,t):
        m.surface(mat,[at(x+u*w,y+v*d,t) for u,v in
                       ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],[(0,1,2,3)])
    rect("grease",0,.416,1.319,.554,.003)
    rect("rust",0,.416,1.298,.54,.0045)
    warning_tiles(m,lambda x,y,z: at(x,y+.416,z+.0065),1.249,.501,(.081,.086))
    for s in (-1,1):
        rect("grease",.661*s,.517,.013,1.023,.002)
        # A sawn granite return sits on the folding wing only.
        u=s*ny_aprons.HALF
        v=s*ny_aprons.FLARE
        top=[(u,-.019,.019),(v,-.019,.117),(v,.161,.116),at(u,.161,.004)]
        lower=[(x,y,-.004) for x,y,_ in top]
        faces=[(0,1,2),(0,2,3),(4,5,1,0),(4,0,3,7),(5,6,2,1)]
        if s<0:
            faces=[face[::-1] for face in faces]
        m.surface("concrete_dark",top+lower,faces)
    for j in range(6):
        rect("concrete_dark",0,.753+.048*j,1.286,.012,.002)
    rect("concrete_dark",0,.076,1.339,.025,.002)
    # Clean expansion joints in the lower pavement in line with the slope.
    for j in (-1,1):
        m.strip("grease",(j*.669,-.035,.003),(j*.764,-.61,.003),.024)
    for (a,b),cuts in ny_aprons.landings().items():
        angle=degrees(atan2(b[1]-a[1],b[0]-a[0]))
        for s in cuts:
            city.place("CrossingApron",(*ny_aprons.point(a,b,s),0),angle,reach=36)

