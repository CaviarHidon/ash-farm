"""Roof plant on Manhattan offices and the old three-shop street rows.

The crown and the lower service terrace have different footprints. Read
both from the original building stream, including the actual off-centre
shaft. Keep the failed roof slabs and the approaches to roof doors bare.
"""
from math import cos, radians, sin, tau
from random import Random

import city_houseworks as houses
import lost_city
import ny_plan


def _fan(m,x,z):
    """Open exhaust bell with a swept impeller, radial bars and a wire rim."""
    n = 16
    pts = [(x+r*cos(tau*i/n),r*sin(tau*i/n),t+z)
           for t,r in ((0,.942),(.276,.816),(.276,.746),(.072,.725)) for i in range(n)]
    m.surface("face_zinc",pts,[(j,k,k+n,j+n) for j in range(3*n)
                               for k in (j-n+1 if j%n==n-1 else j+1,)])
    m.tube("dark",(x,0,z-.015),(x,0,z+.08),.76,n)
    for i in range(7):
        a = i*tau/7
        blade = [(x+r*cos(a+b),r*sin(a+b),z+t) for r,b,t in
                 ((.092,-.11,.142),(.704,.136,.138),(.668,.694,.196),(.139,.584,.223))]
        m.surface("steel",blade+[(u,v,t-.018) for u,v,t in blade],
                  [(0,1,2,3),(7,6,5,4)]+[(j,j+4,(j+1)%4+4,(j+1)%4) for j in range(4)])
    m.tube("face_steel",(x,0,z+.077),(x,0,z+.306),.174,10)
    for i in range(10):
        a,b = i*tau/10,(i+1)*tau/10
        def p(t,r):
            return x+r*cos(t),r*sin(t),z+.286
        m.beam("grease",p(a,.11),p(a,.799),.033)
        m.beam("grease",p(a,.539),p(b,.539),.026)


def _louvres(m,x,y,z,w,h,n):
    m.block("dark",(x,y,z),(w,.104,h))
    for i in range(n):
        m.block("face_zinc",(x,y-.077,z+h*((i+.5)/n-.5)),(w,.173,.048),rot=(-28,0,0))
    for s in (-1,1):
        m.block("face_steel",(x+s*w/2,y-.047,z),(.081,.254,h+.094))


def _cooler(city):
    # Twin cells on exposed steel dunnage. A narrow service gallery on
    # the front has a break in the handrail opposite its access ladder.
    m = city.model("OfficeCells")
    for x in (-2.01,0,2.01):
        for y in (-.86,.86):
            m.block("face_concrete",(x,y,.127),(.515,.503,.286))
            m.block("rust",(x,y,.499),(.17,.166,.61))
        m.block("face_steel",(x,-.349,.759),(.201,3.864,.167))
        m.beam("rust",(x,-.86,.289),(x,-1.884,.759),.107)
    for y in (-.86,.86):
        for z in (.798,.977):
            m.block("rust",(0,y,z),(4.663,.286,.051))
        m.block("face_steel",(0,y,.887),(4.601,.092,.156))
    m.block("face_zinc",(0,0,1.995),(4.472,2.33,2.034),bevel=.069)
    m.block("face_steel",(0,0,3.018),(4.579,2.454,.134))
    for x in (-1.114,1.114):
        _fan(m,x,3.079)
        _louvres(m,x,-1.174,2.017,1.99,1.511,9)
        m.block("dark",(x,1.17,1.986),(1.956,.066,1.546))
        for j in range(7):
            m.block("face_steel",(x+(j-3)*.285,1.226,1.988),(.071,.105,1.518))
    for s in (-1,1):
        for j in range(6):
            m.block("face_steel",(s*2.237,(j-2.5)*.368,2.01),(.095,.078,1.961))
        m.block("painted",(s*2.271,.079,1.96),(.138,.902,.766))
        for z in (1.783,2.135):
            m.block("face_zinc",(s*2.353,.313,z),(.054,.24,.076))
    m.block("tread",(0,-1.806,.874),(4.616,.934,.101))
    for x in (-2.238,-1.171,.292,1.494,2.238):
        m.block("face_steel",(x,-2.223,1.409),(.061,.074,1.13))
    for z in (1.456,1.96):
        m.block("old_paint",(-.347,-2.223,z),(3.845,.071,.062))
        for s in (-1,1):
            m.block("face_steel",(s*2.238,-1.68,z),(.065,1.146,.067))
    for x in (1.527,2.235):
        m.block("face_steel",(x,-2.341,.48),(.072,.078,.971))
        m.block("rust",(x,-2.253,.875),(.113,.27,.124))
    for z in (.236,.495,.766):
        m.block("face_zinc",(1.88,-2.345,z),(.737,.067,.064))

    # Compact intake atop an existing lift overrun. The folded canopy
    # shields the upper edge of the two banks of angled slats.
    m = city.model("OfficeIntake")
    m.block("grease",(0,0,.093),(3.325,1.98,.205))
    m.block("face_steel",(0,0,.841),(3.168,1.794,1.367))
    m.block("face_zinc",(0,0,1.54),(3.488,2.237,.137),bevel=.031)
    for x in (-.757,.757):
        _louvres(m,x,-.907,.849,1.397,1.145,6)
    for j in range(6):
        m.block("steel",((j-2.5)*.594,0,1.622),(.051,2.166,.057))
    for s in (-1,1):
        m.block("rust",(s*1.59,0,.843),(.078,.916,.951))
        for z in (.584,1.136):
            m.block("dark",(s*1.635,-.244,z),(.043,.254,.067))


def _old_plant(city):
    # A riveted ventilating monitor with two pitches and a projecting ridge.
    m = city.model("OfficeMonitor")
    m.block("face_ashlar",(0,0,.206),(3.544,1.627,.44))
    m.block("face_steel",(0,0,.47),(3.634,1.713,.132))
    m.block("dark",(0,0,.957),(3.312,1.429,.932))
    for s in (-1,1):
        m.beam("patina",(0,0,1.87),(0,s*.993,1.39),3.819,.094)
        m.surface("rust",[(s*1.66,y,z) for y,z in ((-.811,1.326),(.811,1.326),(0,1.844))],
                  [(0,1,2) if s>0 else (2,1,0)])
        for i in range(5):
            m.block("rust",(0,s*.733,.619+.166*i),(3.559,.208,.046),rot=(26*s,0,0))
        for j in range(5):
            x = (j-2)*.858
            m.block("face_steel",(x,.775*s,.951),(.078,.174,.925))
            m.beam("face_zinc",(x,0,1.93),(x,s*.991,1.446),.056)
    m.block("face_zinc",(0,0,1.908),(3.873,.142,.105))

    # Two capped flues from an old boiler room and a low open return.
    m = city.model("OfficeRisers")
    m.block("face_concrete",(0,0,.116),(2.434,1.146,.258))
    m.block("rust",(0,0,.331),(2.263,.997,.242))
    for j in range(3):
        x = (j-1)*.723
        h = (2.19,2.694,1.628)[j]
        m.tube("face_zinc" if j!=1 else "rust",(x,0,.385),(x,0,h),.231,12)
        for z in (.49,.893,h-.156):
            m.tube("face_steel",(x,0,z),(x,0,z+.086),.268,10)
        m.tube("dark",(x,0,h-.013),(x,0,h+.016),.198,12)
        if j!=2:
            for dx in (-.209,.209):
                m.block("face_steel",(x+dx,0,h+.061),(.052,.061,.292))
            ring = [(x+.346*cos(tau*i/10),.346*sin(tau*i/10),h+.19) for i in range(10)]
            m.surface("rust",ring+[(x,0,h+.327)],
                      [(i,(i+1)%10,10) for i in range(10)]+[tuple(reversed(range(10)))])
    m.beam("steel",(-1.079,-.267,.94),(1.079,-.267,.94),.076)
    for s in (-1,1):
        m.beam("rust",(s*1.043,-.439,.421),(s*.891,-.257,.954),.066)

    # Kitchen exhaust fan and its horizontal motor. Keep the hood intake
    # open on the downwind side instead of modelling a solid box.
    m = city.model("OfficeBlower")
    m.block("face_ashlar",(0,0,.235),(1.989,1.239,.488))
    m.block("face_steel",(0,0,.507),(2.142,1.313,.118))
    m.block("rust",(-.325,0,.88),(.912,1.147,.688))
    m.tube("rust",(-.829,0,1.182),(.158,0,1.182),.576,14)
    m.tube("face_zinc",(.142,0,1.182),(.219,0,1.182),.501,14)
    m.tube("dark",(.204,0,1.182),(.458,0,1.182),.104)
    m.block("steel",(.647,0,.732),(.386,.36,.382))
    m.tube("painted",(.387,0,1.182),(.961,0,1.182),.294,10)
    for j in range(4):
        x = .447+.119*j
        m.tube("face_steel",(x,0,1.182),(x+.033,0,1.182),.324,10)
    m.block("face_zinc",(-.326,-.506,1.401),(.969,.846,.565))
    _louvres(m,-.326,-.931,1.401,.85,.448,3)

    # Narrow exhaust terminal for the divided roofs of the corner shops.
    m = city.model("OfficeTerminal")
    m.block("grease",(0,0,.093),(.841,.851,.212))
    m.tube("rust",(0,0,.158),(0,0,1.246),.238,10)
    for z in (.19,.586,1.203):
        m.tube("face_zinc",(0,0,z),(0,0,z+.063),.278,10)
    m.tube("dark",(0,0,1.234),(0,0,1.613),.219,10)
    for k in range(4):
        z = 1.308+.092*k
        m.tube("face_steel",(0,0,z),(0,0,z+.037),.311,10)
    m.tube("face_zinc",(0,0,1.607),(0,0,1.686),.402,10)

    # The existing mansard flue is an 86 by 118 cm rectangular shaft.
    # Wrap the old cap and put the weather hood above its outlet.
    m = city.model("OfficeStackHead")
    m.block("steel",(0,0,-.231),(.912,1.227,.081))
    m.block("face_zinc",(0,0,.015),(.992,1.31,.137))
    m.block("dark",(0,0,.238),(.784,1.106,.347))
    for s in (-1,1):
        for t in (-1,1):
            m.block("rust",(s*.414,t*.569,.247),(.064,.081,.419))
        for z0 in (.145,.248,.351):
            m.block("face_steel",(0,s*.571,z0),(.86,.116,.037),rot=(24*s,0,0))
            m.block("face_steel",(s*.407,0,z0),(.122,1.154,.037),rot=(0,-24*s,0))
        m.beam("face_zinc",(0,0,.566),(s*.544,0,.419),1.415,.072)
    m.block("rust",(0,0,.583),(.107,1.439,.068))


def _services(city):
    # Dual insulated pipes on sleepers with flanged isolation valves.
    # Both pipes turn down into the roof under independent weather boots.
    m = city.model("OfficeValves")
    for x in (-1.207,1.207):
        m.block("face_concrete",(x,0,.088),(.286,1.112,.192))
        m.block("rust",(x,0,.237),(.153,1.046,.143))
    for s in (-1,1):
        y = s*.244
        m.tube("face_zinc",(-2.03,y,.414),(2.03,y,.414),.132)
        for t in (-1,1):
            x = t*1.944
            m.tube("face_zinc",(x,y,.07),(x,y,.496),.131)
            m.tube("grease",(x,y,-.014),(x,y,.183),.209)
            m.tube("rust",(x,y,.181),(x,y,.223),.154)
            u = s*.446+t*.223
            m.tube("rust",(u-.041,y,.414),(u+.041,y,.414),.212)
        x = s*.446
        m.tube("brass",(x,y,.494),(x,y,.723),.106)
        m.tube("steel",(x,y,.688),(x,y,.858),.053)
        def pt(i):
            return x+.19*cos(i*tau/8),y+.19*sin(i*tau/8),.841
        for j in range(8):
            m.beam("oxblood" if s<0 else "painted",pt(j),pt(j+1),.045)
        for j in (0,2):
            m.beam("steel",pt(j),pt(j+4),.023)

    m = city.model("OfficeCabinet")
    m.block("face_concrete",(0,0,.091),(2.249,1.076,.201))
    m.block("grease",(0,0,.267),(2.046,.884,.186))
    m.block("olive",(0,0,1.091),(1.984,.819,1.498))
    m.block("face_zinc",(0,0,1.855),(2.129,.982,.103),bevel=.018)
    for j in range(3):
        x = (j-1)*.646
        m.block("dark",(x,-.42,1.101),(.62,.072,1.386))
        m.block("face_steel",(x,-.465,1.101),(.581,.064,1.33))
        m.block("face_zinc",(x+.202,-.525,1.062),(.069,.084,.261))
        m.block("old_paint",(x,-.504,1.462),(.362,.027,.183))
        m.block("grease",(x,-.526,1.462),(.091,.032,.138),rot=(0,26,0))
        for k in range(3):
            m.block("dark",(x,-.502,.566+.072*k),(.376,.03,.037))
    for t in (-1,1):
        m.tube("rust",(t*.657,.462,.071),(t*.657,.462,1.331),.056)
        m.block("dark",(t*.657,.404,1.336),(.194,.246,.157))

    m = city.model("OfficeDuct")
    # Mitred corners of the box duct and the collars at panel joints.
    outline = [(-2.101,.101),(-1.391,.101),(-1.391,.544),
               (1.391,.544),(1.391,.101),(2.101,.101),(2.101,.945),
               (1.798,1.242),(-1.798,1.242),(-2.101,.945)]
    pts = [(x,y,z) for y in (-.391,.391) for x,z in outline]
    faces = [(0,1,2,9),(2,3,6,7,8,9),(3,4,5,6)]
    m.surface("face_zinc",pts,faces+[tuple(j+10 for j in reversed(face)) for face in faces]
              +[(j,j+10,(j+1)%10+10,(j+1)%10) for j in range(10)])
    for i in range(-2,3):
        m.block("steel",(i*.681,0,.894),(.057,.856,.766))
    for s in (-1,1):
        m.block("grease",(s*1.75,0,.097),(.996,1.102,.212))
        m.block("rust",(s*1.75,0,.261),(.83,.939,.129))
        m.block("steel",(s*.681,0,.261),(.14,.139,.526))
        m.block("face_concrete",(s*.681,0,.086),(.407,.488,.191))

    # Raised crossover with six open treads. Both utility runs disappear
    # through flashed penetrations, leaving the walking deck clear.
    m = city.model("OfficeCrossover")
    for s in (-1,1):
        x = s*.234
        m.tube("face_zinc",(x,-1.434,.306),(x,1.434,.306),.143)
        for t in (-1,1):
            m.tube("face_steel",(x,t*1.369,.052),(x,t*1.369,.387),.141)
            m.tube("grease",(x,t*1.369,-.009),(x,t*1.369,.153),.203)
        x = s*.738
        m.block("face_concrete",(x,0,.096),(.28,1.308,.209))
        for t in (-1,1):
            y = t*.567
            m.block("rust",(x,y,.839),(.099,.094,1.515))
            m.beam("steel",(x,y,.588),(s*1.671,y,.035),.088,.127)
            m.beam("old_paint",(x,y,1.574),(s*1.633,y,1.067),.068)
            m.block("rust",(s*1.633,y,.549),(.085,.089,1.098))
        for j in range(3):
            m.block("tread",(s*(1.518-j*.273),0,.117+j*.157),(.252,1.138,.072))
        for z in (1.105,1.561):
            m.block("face_zinc",(0,s*.567,z),(1.503,.068,.067))
    m.block("tread",(0,0,.568),(1.703,1.164,.098))

    # A shallow trunk run fits between the roof edge and a low first bay.
    # The two junction boxes sit on pedestals rather than on the membrane.
    m = city.model("OfficeConduit")
    for x in (-1.669,1.669):
        m.block("face_concrete",(x,0,.097),(.709,.952,.217))
        m.block("face_steel",(x,0,.446),(.566,.789,.511))
        m.block("face_zinc",(x,0,.706),(.651,.896,.102),bevel=.018)
        m.block("dark",(x,-.401,.463),(.436,.052,.328))
        m.block("old_paint",(x,-.442,.476),(.196,.058,.071))
    for x in (-.893,.893):
        m.block("grease",(x,0,.156),(.183,.816,.328))
        m.block("rust",(x,0,.353),(.198,.847,.089))
    for j in (-1,0,1):
        y = j*.199
        m.tube("face_zinc" if j else "rubber",(-1.419,y,.46),(1.419,y,.46),.079)
        for x in (-.893,.893):
            m.tube("steel",(x-.046,y,.46),(x+.046,y,.46),.097)


class _Survey(houses._Survey):
    def office(self,area,x,y,w,h,base,u,v,a,b,z,floors,collapse):
        super().office(area,x,y,w,h,base,u,v,a,b,z,floors,collapse)
        self.current.shaft = u,v,a,b,z

    def beam(self,mat,a,b,width,depth=None):
        # Inclined aerial through the top of the existing concrete overrun.
        if self.current and mat=="rust" and width==.24 and abs((b[2]-a[2])-6)<.001:
            self.current.solids.append(("mast",(a[0]+b[0])/2,a[1],a[2],1.08,.45,6))


def _survey():
    cells,parcels = ny_plan.lots()
    lots = {p:v for p,v in parcels.items() if v[2]=="tenement" or
            (v[2]=="block" and cells[p] in ("Midtown","Downtown"))}
    result = []
    lost_city.buildings(result,cells,lots,_Survey)
    return result


def _sizes(station,names):
    # Conservative horizontal rectangles measured from every local vertex,
    # including the tips of rails, valve wheels, ducts and weather hoods.
    sizes = {}
    for name in names:
        coords = zip(*station.groups[name].vertices)
        sizes[name] = tuple(max(map(abs,values))*.01 for values in coords)
    return sizes


class _Deck:
    def __init__(self,city,sizes,z,plan):
        self.city,self.sizes,self.z,self.plan = city,sizes,z,plan
        self.busy = []

    def place(self,name,center,yaw=0,scale=(1,1,1),reach=90):
        """Intercept the House layer, without submitting a second instance."""
        if name not in self.sizes:
            return
        x,y,z = center
        a,b,_ = self.sizes[name]
        a,b = a*scale[0],b*scale[1]
        if yaw%180:
            a,b = b,a
        self.busy.append((x,y,a,b))
        if name in ("HouseRoofDoor","HouseBrickStairs","HouseTinStairs"):
            self.busy.append((x,y-b,.9,1.07))

    def seat(self,name,x,y,yaw,reach=148):
        a,b,_ = self.sizes[name]
        if yaw%180:
            a,b = b,a
        if any(abs(u-x)<a+w+.27 and abs(v-y)<b+h+.27 for u,v,w,h in self.busy):
            return False
        if not houses._fits(self.plan,x,y,a+.366,b+.366):
            return False
        self.city.place(name,(x,y,self.z),yaw,reach=reach)
        self.busy.append((x,y,a,b))
        return True


def _rect(x,y,w,h):
    return [(x+s*w/2,y+t*h/2) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]


def _terrace(city,sizes,u,r,modern):
    # The tower's lower podium is 65 cm thick. Its edge projects another
    # 34 cm, where the rainwater heads live. Stay on the inner roof slab.
    x,y,w,h,top = u.shaft
    z = u.podium+.325
    deck = _Deck(city,sizes,z,_rect(u.x,u.y,u.w,u.h))
    choices = []
    for angle in (0,90,180,270):
        c,s = round(cos(radians(angle))),round(sin(radians(angle)))
        run,depth = (u.h,u.w) if s else (u.w,u.h)
        open_width = depth/2+(y-u.y)*c-(x-u.x)*s-(w if s else h)/2
        choices.append((open_width,angle,c,s,run,depth))
    width,angle,c,s,run,depth = max(choices)
    # The low service racks stay at least two metres off the curtain
    # wall. Taller equipment requires additional room in front of a bay.
    used = set()
    def put(name,x):
        if name in used:
            return False
        _,b,height = sizes[name]
        if .65+2*b+(2.95 if height>1.36 else 2.04)>width or top-z<height+1:
            return False
        y = b+.65-depth/2
        if not deck.seat(name,u.x+c*x-s*y,u.y+s*x+c*y,angle,126):
            return False
        used.add(name)
        return True
    lead = r.choice(("OfficeCells","OfficeIntake")) if modern else "OfficeMonitor"
    if top<64:
        lead = "OfficeBlower" if not modern else "OfficeCabinet"
    offset = r.uniform(-.09,.09)*run
    for name in (lead,"OfficeBlower","OfficeDuct","OfficeValves"):
        if put(name,offset):
            break
    else:
        return
    for t in (-1,1):
        if r.random()<.18:
            continue
        x = offset+t*r.uniform(5.19,6.27)
        for name in (r.choice(("OfficeCrossover","OfficeCabinet","OfficeDuct")),
                     "OfficeValves","OfficeConduit"):
            if put(name,x):
                break


def _crown(city,sizes,u,r,modern):
    if u.damaged or not u.caps:
        return
    z,plan = max(u.caps,key=lambda p:p[0])
    deck = _Deck(city,sizes,z,plan)
    for mat,x,y,bottom,w,h,height in u.solids:
        if bottom+height>z+.06:
            deck.busy.append((x,y,w/2,h/2))
            if mat=="rust" and (w,h,height)==(.86,1.18,2.46):
                city.place("OfficeStackHead",(x,y,bottom+height),reach=110)
                deck.busy.append((x,y,.574,.73))
    # Replay the same rolls made before House roof placement. This also
    # reserves the ladders and handrail returns on an existing headhouse.
    old = Random(round(u.x*493+u.y*1247))
    houses._street_wall(deck,u,old)
    houses._roof(deck,u,old)
    for mat,x,y,bottom,w,h,height in u.solids:
        if mat!="concrete_dark" or height!=3 or abs(bottom-z)>.001:
            continue
        upper = _Deck(city,sizes,z+3,_rect(x,y,w,h))
        upper.busy = [(a,b,c/2,d/2) for kind,a,b,_,c,d,_ in u.solids if kind=="mast"]
        upper.busy.append((x+w/2,y,.564,.731))
        for name in (("OfficeIntake" if modern else "OfficeMonitor"),"OfficeBlower"):
            if upper.seat(name,x+w*.075,y,0):
                break

    xs,ys = zip(*plan)
    points = [(min(xs)+a*(max(xs)-min(xs))/16,min(ys)+b*(max(ys)-min(ys))/16)
              for a in range(1,16) for b in range(1,16)]
    r.shuffle(points)
    def seat(name):
        for angle in (0,90):
            for x,y in points:
                if deck.seat(name,x,y,angle):
                    return True
        return False
    if u.kind=="tower":
        if not seat("OfficeCells" if modern or z>74 else "OfficeMonitor"):
            seat("OfficeIntake" if modern else "OfficeRisers")
        seat(r.choice(("OfficeCabinet","OfficeCrossover")))
        seat("OfficeDuct" if modern else "OfficeValves")
    else:
        # Laundry, grocery and pharmacy exhausts have different profiles.
        main = seat(("OfficeRisers","OfficeMonitor","OfficeBlower")[u.shop])
        extra = seat(r.choice(("OfficeDuct","OfficeValves","OfficeCabinet")))
        if not main and not extra:
            seat("OfficeTerminal")


def build(city):
    _cooler(city)
    _old_plant(city)
    _services(city)
    sizes = _sizes(city.station,[n for n in city.models if n.startswith("Office")])
    # Also support a standalone audit without loading the entire city.
    from city_kit import City
    previous = City()
    houses._rooftops(previous)
    houses._cooling(previous)
    sizes.update(_sizes(previous.station,previous.models))
    for u in _survey():
        r = Random(round(u.x*263+u.y*893))
        modern = False
        if u.kind=="tower":
            # Identical period split to ny_commercial.office.
            modern = Random(round(u.x*173+u.y*379)).random()<(.74 if u.area=="Midtown" else .23)
            _terrace(city,sizes,u,r,modern)
        _crown(city,sizes,u,r,modern)
