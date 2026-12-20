"""Transit and seating on wider public sidewalks.

The narrow canopy uses the 14 by 3.5 foot NYC shelter profile. All infill
glass goes through the window system. A shattered pane leaves its steel
channels and neoprene pads. The service has stopped in the dry valley.
"""
from math import cos, dist, pi, radians, sin, tau
from random import Random

from city_kit import City
from city_municipal import point
import city_municipal
import ny_curve
import ny_plan as plan


def bench(m,x=0,y=0):
    for s in (-1,1):
        u=x+.761*s
        m.block("face_steel",(u,y,.045),(.14,.431,.071),bevel=.017)
        for v in (-.161,.161):
            m.tube("zinc",(u,y+v,.079),(u,y+v,.098),.023,6)
        m.beam("face_zinc",(u,y-.123,.065),(u,y+.095,.388),.089,.137)
        m.block("steel",(u,y+.05,.391),(.082,.537,.09))
    for k in range(6):
        m.block("face_zinc",(x,y-.184+k*.078,.453),(1.924,.067,.041),bevel=.009)
    for k in range(3):
        m.block("face_zinc",(x,y+.251+k*.022,.588+k*.087),(1.937,.046,.071),(-14,0,0),.008)
    for k in (-1,0,1):
        u=x+.829*k
        m.beam("face_steel",(u,y+.218,.378),(u,y+.312,.805),.048)
        m.beam("steel",(u,y-.165,.441),(u,y-.151,.603),.034)
        m.beam("steel",(u,y-.151,.603),(u,y-.091,.651),.034)
        m.beam("steel",(u,y-.09,.651),(u,y+.265,.651),.034)


def shelter(city):
    m=city.model("ShelterLocal")
    bench(m,-.441,.104)
    for x in (-1.983,-.661,.661,1.983):
        m.block("face_zinc",(x,.431,1.224),(.065,.113,2.433),bevel=.009)
        m.block("dark",(x,.405,.119),(.102,.122,.237))
        m.block("face_steel",(x,.435,.037),(.199,.212,.067))
        for y in (.359,.509):
            m.tube("face_zinc",(x,y,.051),(x,y,.087),.019,6)
        m.block("face_zinc",(x,0,2.573),(.062,1.018,.111))
        m.beam("steel",(x,.423,2.202),(x,-.232,2.54),.047,.072)
        m.block("face_steel",(x,.431,2.44),(.091,.143,.257))
        for z in (.266,1.214,2.337):
            for side in (-1,1):
                m.block("rubber",(x+side*.044,.434,z),(.054,.03,.106))
                m.block("face_zinc",(x+side*.044,.401,z),(.042,.029,.091))
    for y in (-.492,.492):
        m.block("face_zinc",(0,y,2.572),(4.262,.093,.249),bevel=.018)
        m.block("face_steel",(0,y,2.701),(4.29,.132,.039),bevel=.009)
    for x in (-2.086,2.086):
        m.block("face_zinc",(x,0,2.572),(.089,1.009,.258))
    for z in (.198,2.406):
        m.block("face_steel",(0,.431,z),(4.029,.082,.066))
    for x in (-1.317,0,1.317):
        m.block("dark",(x,-.359,2.475),(1.277,.159,.057))
        m.block("ceramic",(x,-.359,2.44),(1.207,.087,.023))
    # Windward end, leaving the other end entirely open.
    m.block("face_steel",(-1.983,-.374,1.262),(.089,.11,2.507),bevel=.017)
    m.block("face_steel",(-1.983,.031,.207),(.071,.837,.06))
    m.block("face_zinc",(-1.983,.031,2.409),(.071,.837,.062))
    m.block("blue",(0,-.551,2.547),(4.193,.026,.203))
    m.sign("enamel","LOCAL       /       OUT OF SERVICE",(.077,-.573,2.551),.119)
    for x in (-1.879,1.879):
        m.block("old_paint",(x,-.573,2.55),(.153,.019,.103))

    m=city.model("ShelterSign")
    m.block("face_steel",(0,0,.048),(.295,.295,.089),bevel=.015)
    m.tube("face_zinc",(0,0,.049),(0,0,3.048),.047,10)
    for z in (.169,.879,1.897,2.473):
        m.tube("face_steel",(0,0,z),(0,0,z+.072),.061,10)
    m.tube("dark",(0,.099,2.867),(0,-.09,2.867),.361,28)
    m.tube("white",(0,-.091,2.867),(0,-.114,2.867),.354,28)
    m.tube("blue",(0,-.114,2.867),(0,-.122,2.867),.324,28)
    # Front bus pictogram in enamel.
    m.block("white",(0,-.134,2.879),(.389,.026,.389),bevel=.012)
    m.block("blue",(0,-.15,2.904),(.313,.018,.175))
    for x in (-.129,.129):
        m.block("white",(x,-.133,2.674),(.067,.033,.087))
        m.tube("blue",(x,-.144,2.748),(x,-.161,2.748),.033)
    m.block("blue",(0,-.15,3.035),(.161,.016,.036))
    m.block("face_steel",(0,-.098,1.626),(.443,.134,.728),bevel=.022)
    m.block("paper",(0,-.174,1.626),(.403,.025,.674))
    m.sign("ink","SHUTTLE",(0,-.19,1.877),.068)
    m.block("blue",(-.124,-.194,1.571),(.012,.016,.39))
    for i in range(5):
        h=1.753-.092*i
        m.tube("blue",(-.124,-.193,h),(-.124,-.209,h),.024)
        m.block("ink",(-.03,-.194,h),(.121,.011,.015))
        m.block("ink",(.104,-.194,h),(.077,.011,.015))
    m.block("old_paint",(0,-.199,1.432),(.391,.035,.122),(0,-8,0))
    m.sign("ink","CLOSED",(0,-.221,1.43),.049)
    m=city.model("StopPaint")
    for x in (-3.32,3.32):
        m.strip("spall_old_paint",(x,-1.01,.004),(x,.51,.004),.091)
    for x in (-2.71,-1.57,-.476,.476,1.57,2.71):
        m.strip("spall_old_paint",(x-.41,-1,.004),(x+.41,-1,.004),.087)
    m.sign("spall_paper","BUS    STOP",(0,-.172,.005),.472,"top")


def fixtures(city):
    bench(city.model("WalkBench"))
    # Stainless hoop racks with anchored footplates. One ring, one bent
    # stretcher and two anchor bolts form the whole street-height assembly.
    m=city.model("WalkHoop")
    ring=[(.351*cos(i*pi/12),0,.52+.35*sin(i*pi/12)) for i in range(24)]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        m.tube("face_zinc",a,b,.038,8)
    m.tube("face_steel",(0,0,0),(0,0,.361),.054)
    m.block("face_steel",(0,0,.031),(.32,.159,.052),bevel=.013)
    for s in (-1,1):
        m.tube("steel",(s*.116,0,.058),(s*.116,0,.073),.024,6)
        m.beam("face_zinc",(0,0,.353),(s*.21,0,.246),.042)

    m=city.model("WalkBasket")
    m.tube("face_steel",(0,0,.017),(0,0,.121),.241,16)
    # Tapered wire basket. Leave the centre open and fold some discards
    # against its inside lip instead of putting a flat colour on the lid.
    for k in range(18):
        a=tau*k/18
        b=a+tau/18
        def on(t,z):
            r=.191+.142*z
            return r*cos(t),r*sin(t),z
        m.beam("dark",on(a,.103),on(a,.877),.023)
        for z in (.123,.344,.546,.753,.864):
            m.beam("face_steel",on(a,z),on(b,z),.033 if z>.84 else .018)
    m.block("rubber",(0,0,.364),(.295,.309,.636),bevel=.073)
    for k in range(4):
        m.block("paper" if k%3 else "canvas",(.052-k*.041,.081-k*.057,.642+.043*k),
                (.259,.117,.014),(-11+k*6,11-k*9,61*k))
    m.block("jade",(0,-.309,.739),(.317,.029,.17),bevel=.007)
    m.sign("white","KEEP",(0,-.327,.779),.047)
    m.sign("white","CLEAN",(0,-.327,.709),.049)


def street_space(city):
    import lost_city
    import ny_access
    import ny_transit

    if not hasattr(city,"curb_clearance"):
        city=City()
        city_municipal.build(city)
    clear=city.curb_clearance

    class Obstructions(ny_access._Surveyor):
        def block(self,mat,p,size,*args,**kwargs):
            # Avoid the base of each lamp, chunks of collapsed masonry and
            # the whole width of parked wrecks, including the bus lane.
            x,y,z=p
            if z<.08 or z>1.91 or max(size)>6:
                return
            if size[0]>.13 and size[1]>.13:
                clear.mark(p,.5*dist((0,0),size[:2]))

    lost_city._streets(Obstructions(None,"NY_Streets"),*plan.network(),
                       {s.index for s in ny_transit._stops()})
    return clear


def assemble(city,p,yaw,r):
    a=radians(yaw)
    c,s=cos(a),sin(a)
    def at(x,y,z):
        return (p[0]+c*x-s*y,p[1]+s*x+c*y,z+.105)
    city.place("ShelterLocal",at(0,0,0),yaw,reach=156)
    city.place("ShelterSign",at(2.646,-.403,0),yaw,reach=116)
    city.place("StopPaint",at(0,-2.295,-.105),yaw,reach=82)
    for x in (-1.322,0,1.322):
        u=(1.251*c,1.251*s,0)
        if x==0 or r.random()<.87:
            city.pane(at(x,.431,1.302),u,(0,0,2.136))
        if r.random()<.71:
            city.pane(at(x,0,2.59),u,(-.884*s,.884*c,0))
    if r.random()<.83:
        city.pane(at(-1.983,.033,1.306),(-.705*s,.705*c,0),(0,0,2.13))


def build(city):
    shelter(city)
    fixtures(city)
    clear=street_space(city)
    shelters=[]
    parcels=plan.lots()[1]
    eligible={"school","market","depot","theatre","station","hospital","shelter",
              "wtc","empire","chrysler","cityhall","stadium","park","police","fire"}
    for lot,path,corner in city_municipal.frontages():
        kind=parcels[lot][2]
        if kind not in eligible or corner or len(path)!=2:
            continue
        length=ny_curve.length(path)
        i,j=lot
        r=Random(i*3159+j*1711+int(path[0][0]*47+path[0][1]*11))
        # A narrow shelter needs the service strip and an unobstructed bay
        # on the approach. Alternate side streets share an existing stop.
        if r.random() < (.61 if kind in ("stadium","market","station","hospital") else .32):
            for along in (11.2,length-11.2,length/2,8.45,length-8.45):
                p,yaw=point(path,along,.912)
                if any(dist(p,t)<78 for t in shelters):
                    continue
                zone=[point(path,along+.6*k,t)[0]
                      for k in range(-6,7) for t in (.91,-.21,-1.25,-2.3)]
                if all(clear.open(q,.811) for q in zone):
                    assemble(city,p,yaw,r)
                    for q in zone:
                        clear.mark(q,1.23)
                    shelters.append(p)
                    break
        # Reserve the centre of the footway, service openings and curb
        # ramps. A bench in a park faces the lawn instead of the traffic.
        if r.random()<.38:
            continue
        choice=r.choice(["WalkBasket","WalkHoop","WalkBench" if kind=="park" else "WalkHoop"])
        if kind=="park" and r.random()<.66:
            choice="WalkBench"
        radius={"WalkBench":1.283,"WalkHoop":.762,"WalkBasket":.653}[choice]
        for along in (length-2.51,3.74,length*.25,length*.72):
            p,yaw=point(path,along,.766)
            if clear.open(p,radius):
                city.place(choice,(*p,.105),yaw+(180 if choice=="WalkBench" else 0),reach=54)
                clear.mark(p,radius+.43)
                break

