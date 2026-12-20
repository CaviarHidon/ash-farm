"""Retired street services on the furnishing strip, toward the pedestrian.
A tree guard has three sides. Leave the road side open for debris and grit.
"""
from math import cos, pi, sin, tau
from random import Random

from city_kit import City
from city_municipal import point, turned
from city_pavement import frontages
import ny_curve
import ny_plan as plan


def boxes(city):
    # Collection box with a rolled crown. Project the chute out of the
    # curved hood so it reads in profile, then tuck the slot under its lip.
    m=city.model("MailBox")
    for x in (-.231,.231):
        for y in (-.218,.218):
            m.block("painted",(x,y,.161),(.072,.083,.322),bevel=.011)
            m.block("face_steel",(x,y,.024),(.101,.104,.048))
            m.tube("zinc",(x,y,.226),(x,y*1.216,.226),.016)
    m.block("painted",(0,0,.585),(.564,.552,.793),bevel=.021)
    n=20
    arc=[(.278*cos(pi*i/n),.962+.278*sin(pi*i/n)) for i in range(n+1)]
    arc.append((-.278,.911))
    arc.append((.278,.911))
    def crown(x,w,mat):
        k=len(arc)
        v=[(x+t*w,y,z) for t in (-.5,.5) for y,z in arc]
        f=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
        f.extend([tuple(reversed(range(k))),tuple(range(k,k*2))])
        m.surface(mat,v,f)
    crown(0,.582,"painted")
    for x in (-1,1):
        crown(.292*x,.017,"blue")
        for i in range(5):
            y,z=arc[2+i*4]
            m.tube("steel",(.3*x,.9*y,z-.024),(.309*x,.9*y,z-.024),.012)
    m.block("blue",(0,-.246,1.026),(.512,.149,.189),(7,0,0),.024)
    m.block("ink",(0,-.325,1.04),(.451,.053,.101),(7,0,0))
    m.block("painted",(0,-.354,1.119),(.522,.106,.051),(12,0,0),.013)
    m.block("face_zinc",(0,-.347,1.014),(.409,.036,.037))
    m.block("dark",(0,-.274,.526),(.456,.031,.55))
    m.block("painted",(0,-.294,.526),(.44,.031,.526),bevel=.014)
    for z in (.316,.703):
        m.block("steel",(-.204,-.312,z),(.121,.029,.051))
        m.tube("face_zinc",(-.22,-.317,z-.044),(-.22,-.317,z+.044),.017)
    m.tube("brass",(.163,-.304,.524),(.163,-.33,.524),.032,12)
    m.block("dark",(.163,-.332,.524),(.012,.014,.029))
    m.sign("paper","POST",(0,-.287,.865),.078)
    m.block("paper",(-.022,-.314,.56),(.193,.011,.174))
    for i in range(4):
        m.block("blue" if not i else "ink",(-.02,-.321,.63-i*.031),(.153-.018*(i%2),.005,.012))

    # The ornate red head and finial sit on a fluted cast-iron plinth.
    m=city.model("CallBox")
    turned(m,"face_steel",[(0,.191),(.037,.191),(.048,.164),(.083,.158),
        (.103,.142),(.315,.127),(.344,.096),(.822,.082),(.889,.13),(.944,.131)],16)
    for i in range(12):
        a=tau*i/12
        m.tube("dark",(.096*cos(a),.096*sin(a),.342),(.083*cos(a),.083*sin(a),.845),.011,6)
    for z,r in ((.299,.144),(.343,.118),(.817,.104),(.884,.145)):
        m.tube("oxblood",(0,0,z),(0,0,z+.024),r,16)
    m.block("oxblood",(0,0,1.227),(.39,.325,.621),bevel=.038)
    for z in (.96,1.45,1.514):
        m.block("oxblood",(0,0,z),(.453,.376,.051),bevel=.014)
    turned(m,"oxblood",[(1.537,.228),(1.552,.218),(1.612,.156),(1.663,.085),
                         (1.716,.044),(1.736,.061),(1.779,.044),(1.811,.017)],16)
    m.block("dark",(0,-.17,1.201),(.29,.035,.364),bevel=.017)
    m.block("oxblood",(0,-.183,1.201),(.267,.022,.336))
    m.sign("paper","FIRE",(0,-.198,1.309),.063)
    m.block("brass",(0,-.205,1.153),(.172,.037,.132),bevel=.013)
    m.block("dark",(0,-.223,1.154),(.14,.026,.089))
    for s in (-1,1):
        m.block("steel",(.073*s,-.246,1.147),(.022,.061,.026))
        m.tube("brass",(.187*s,0,1.343),(.212*s,0,1.343),.072,14)
        m.tube("dark",(.202*s,0,1.343),(.216*s,0,1.343),.044,14)
    m.tube("brass",(-.104,-.271,1.146),(.104,-.271,1.146),.016,10)
    m.block("paper",(0,-.205,1.004),(.217,.019,.033),(0,6,0))
    m.block("old_paint",(0,-.205,1.063),(.252,.024,.03),(0,-9,0))


def guard(m,r,stump):
    # Back and returns, with a gap on the curb side. Use an open-wire
    # frame to keep sight lines across the crossing, even at crouch height.
    for x in (-.898,.898):
        for y in (-.607,.607):
            m.block("face_steel",(x,y,.291),(.043,.043,.576),bevel=.005)
            m.block("zinc",(x,y,.025),(.093,.093,.044))
        for z in (.064,.493):
            m.block("face_steel",(x,0,z),(.033,1.216,.038))
        for i in range(8):
            m.block("dark",(x,-.489+i*.14,.278),(.02,.02,.427))
    for z in (.064,.493):
        m.block("face_steel",(0,.607,z),(1.792,.033,.038))
    for i in range(11):
        m.block("dark",(-.75+i*.15,.607,.278),(.02,.02,.427))

    m.block("park_silt",(0,0,.012),(1.795,1.192,.026))
    for i in range(52):
        x,y=r.uniform(-.802,.802),r.uniform(-.521,.521)
        w,a=r.uniform(.022,.093),r.uniform(0,tau)
        verts=[(x+w*cos(a+k*tau/5),y+.69*w*sin(a+k*tau/5),.021)
               for k in range(5)]+[(x+w*.26,y-w*.19,.029+.43*w)]
        m.surface(r.choice(("gravel","park_bole","shale","basalt")),verts,
                  [(j,(j+1)%5,5) for j in range(5)])
    for i in range(13):
        x,y=r.uniform(-.666,.666),r.uniform(-.436,.436)
        a=r.uniform(0,tau)
        m.tube("face_wood",(x,y,.034),(x+.197*cos(a),y+.137*sin(a),.042),.011,5)
    for i in range(9):
        a=tau*(i+r.random()*.62)/9
        u,v=cos(a),sin(a)
        m.tube("face_wood",(u*.049,v*.043,.29),(.37*u,.29*v,.058),r.uniform(.037,.08),7)
        m.tube("park_bole",(.37*u,.29*v,.058),(.641*u,.482*v,.014),.039,6)
    def bough(p,q,radius,end):
        # Taper with a little radial variation and a lighter cut surface.
        n=9
        verts=[]
        for (x,y,z),w in ((p,radius),(q,end)):
            for i in range(n):
                a=i*tau/n
                k=w*r.uniform(.93,1.09)
                verts.append((x+k*cos(a),y+k*sin(a),z))
        m.surface("park_bole",verts,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
        m.surface("wood",verts[n:],[tuple(range(n))])
    if stump:
        bough((0,0,.02),(.036,0,.33),.205,.162)
        for i in range(7):
            a=tau*r.random()
            m.beam("face_wood",(.11*cos(a),.11*sin(a),.317),
                   (.128*cos(a),.128*sin(a),r.uniform(.391,.743)),.045,.023)
        return
    head=(r.uniform(-.112,.177),.046,r.uniform(1.86,2.34))
    bough((0,0,.013),(.023,.031,.598),.196,.137)
    bough((.023,.031,.561),head,.143,.109)
    for i in range(4):
        x,y,z=head
        a=tau*i/4+r.uniform(-.45,.45)
        dx,dy=cos(a),sin(a)
        elbow=(x+dx*.364,y+dy*.274,z+r.uniform(.39,.831))
        bough((x,y,z-.086),elbow,.098,.067)
        u,v,h=elbow
        if i==1:
            continue
        end=(u+dx*.441,v+dy*.512,h+r.uniform(.649,1.24))
        bough((u,v,h-.039),end,.073,.044)
        for j in (-1,1):
            x,y,z=end
            tip=(x+dx*.483-j*.492*dy,y+dy*.38+j*.448*dx,z+r.uniform(.35,1.342))
            m.tube("park_bole",end,tip,.034,7)
            for k in (-1,1):
                x,y,z=tip
                mid=tuple(.4*b+.6*c for b,c in zip(end,tip))
                m.tube("park_bole",mid,(x+k*.312*dy,y-k*.337*dx,z+r.uniform(.169,.771)),.017,6)


def build(city):
    boxes(city)
    for i in range(4):
        guard(city.model("TreeGuard"+str(i)),Random(771*i+341),i==3)
    # Always include the existing furniture in the clearance calculation,
    # even when the artist bakes a test containing just this layer.
    if "WalkBench" in city.models and hasattr(city,"curb_clearance"):
        clear=city.curb_clearance
    else:
        clear=City().load(["city_municipal","city_furniture"]).curb_clearance
    types=plan.lots()[1]
    for lot,path,corner in frontages():
        if corner or len(path)!=2:
            continue
        kind=types[lot][2]
        if kind not in ("depot","market","hospital","school","shelter","station","park","police",
                        "cityhall","empire","chrysler","theatre","fire","wtc","stadium","tower","office"):
            continue
        i,j=lot
        r=Random(i*219+j*157+int(path[0][0]*1523+path[0][1]*43))
        length=ny_curve.length(path)
        if r.random()<.225:
            name=r.choice(("CallBox","MailBox"))
            for d in (3.27,length-3.66,.21*length,.69*length):
                p,yaw=point(path,d,.661)
                if clear.open(p,.706):
                    city.place(name,(*p,.106),yaw+180,reach=61)
                    clear.mark(p,1.57)
                    break
        if kind=="depot" or r.random()>.534:
            continue
        for j in range(1,round(length/12)):
            p,yaw=point(path,j*12+r.uniform(-.68,.68),.872)
            if clear.open(p,1.379):
                tree=r.randrange(4)
                city.place("TreeGuard"+str(tree),(*p,.106),yaw,
                           scale=(1,1,r.uniform(.92,1.07)),reach=72 if tree==3 else 127)
                clear.mark(p,2.072)
