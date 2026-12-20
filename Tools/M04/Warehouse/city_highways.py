"""Hardware on the 04, the dry crossings and the old basin highway.

Use the original grades, handrails and breaks. These are visual fittings:
no new collision, powered lamps, road connections or continuous barriers.
"""
from math import atan2, cos, degrees, dist, hypot, radians, sin

import basin
import causeway
import expedition
import ny_plan as plan


SIDES = (-1,1)


def _pin(m,x,y,z,r=.019):
    m.tube("face_zinc",(x,y+.005,z),(x,y-.012,z),r,6)


def _border(m,w,h,y,z,mat="enamel",size=.017):
    for s in SIDES:
        m.block(mat,(s*w/2,y,z),(size,.005,h))
        m.block(mat,(0,y,z+s*h/2),(w+size,.005,size))


def _terminals(city):
    # Cover the cut ends of SpanGuard, with the black/yellow slash falling
    # towards the lane. Local +Y runs from the bank into the bridge.
    for side,suffix in ((1,"R"),(-1,"L")):
        m = city.model("RoadTerminal"+suffix)
        m.block("face_steel",(0,.092,.749),(.323,.202,.652),bevel=.036)
        m.block("rubber",(0,-.015,.749),(.316,.051,.611),bevel=.017)
        m.block("old_paint",(0,-.043,.749),(.29,.011,.575))
        for i in (-1,0,1):
            m.block("ink",(0,-.052,.749+.166*i),(.278,.009,.082),(0,-side*33,0))
        for x in (-.109,.109):
            for z in (.506,.992):
                _pin(m,x,-.053,z,.013)
        for z in (.599,.941):
            m.block("face_zinc",(-side*.081,.284,z),(.109,.421,.042))
            m.block("face_steel",(-side*.129,.317,z),(.022,.304,.081))
            for y in (.208,.398):
                m.tube("dark",(-side*.134,y,z),(-side*.155,y,z),.021,6)
        m.beam("rust",(0,.113,.461),(-side*.071,.637,.059),.072,.097)
        m.block("face_steel",(-side*.066,.617,.037),(.16,.248,.073))

    # Raised road studs on the outside of the white edge lines. The lens is
    # recessed between the two cast ribs, with no fault-light material.
    m = city.model("RoadStud")
    m.block("grease",(0,0,.004),(.157,.179,.013),bevel=.006)
    m.block("face_steel",(0,0,.017),(.094,.167,.027),bevel=.009)
    for d in SIDES:
        m.block("enamel",(d*.049,0,.022),(.015,.096,.018),(0,d*29,0))
        m.block("face_zinc",(0,d*.068,.024),(.132,.025,.022),bevel=.006)

    for a,b,style in plan.BRIDGES.values():
        x,y = plan.metres(a)
        u,v = plan.metres(b)
        heading = 90 if u==x else 0
        for end,(e,n) in enumerate(((x,y),(u,v))):
            sign = 1 if not end else -1
            for s,suffix in ((1,"R"),(-1,"L")):
                dx,dy = sign*6.004,-s*sign*5.365
                p = (e-dy,n+dx,0) if heading else (e+dx,n+dy,0)
                city.place("RoadTerminal"+suffix,p,heading-90+180*end,reach=71)
        if style=="gothic":
            continue  # original promenade and evacuation queue
        length = dist((x,y),(u,v))
        inset = length*.215
        for i in range(12,int(length)-10,6):
            if min(abs(i-inset),abs(i-length+inset))<4:
                continue
            for s in SIDES:
                p = (x-s*3.99,y+i,0) if heading else (x+i,y+s*3.99,0)
                city.place("RoadStud",p,heading,reach=45)


def _tunnels(city):
    # The drain and rail already follow the ramp. Extend the bore's coloured
    # datum into the cut, well above those fittings and below the wall cap.
    for name,colour in (("Battery","jade"),("Midtown","old_paint")):
        m = city.model("RoadBand"+name)
        m.block("concrete_dark",(0,0,0),(1,.052,.269))
        m.block(colour,(0,-.034,0),(.999,.023,.177))
        m.block("enamel",(0,-.036,.112),(.999,.022,.034))
        m.block("face_zinc",(0,-.043,.168),(1,.093,.043))
        m.block("rust",(0,-.032,-.161),(1,.045,.041))

    m = city.model("RoadWeep")
    # A round drain set into a stained wall, with bent grille rods.
    m.block("concrete_dark",(0,-.003,0),(.258,.033,.282),bevel=.012)
    m.tube("face_zinc",(0,-.018,0),(0,-.042,0),.105,12)
    m.tube("rubber",(0,-.042,0),(0,-.047,0),.085,12)
    for i in (-1,0,1):
        m.tube("rust",(.041*i,-.052,-.082),(.041*i,-.052,.082),.009,6)
    for s in SIDES:
        _pin(m,s*.099,-.019,.111,.013)

    m = city.model("RoadFin")
    # Two angled reflector faces on a channel anchored to the wall.
    m.block("face_steel",(0,-.034,0),(.159,.075,.32))
    for s in SIDES:
        _pin(m,0,-.072,s*.131)
        m.block("dark",(s*.036,-.119,0),(.023,.153,.203),(0,0,-s*22))
        m.block("yellow",(s*.048,-.123,0),(.012,.104,.137),(0,0,-s*22))

    m = city.model("RoadLow")
    m.block("face_steel",(.356,.053,0),(.043,.478,.572))
    for s in SIDES:
        m.block("face_zinc",(.157,.073,s*.165),(.395,.07,.051))
        m.beam("rust",(.338,.259,s*.182),(-.089,.067,s*.182),.034)
        for y in (-.11,.237):
            m.tube("dark",(.34,y,s*.207),(.316,y,s*.207),.026,6)
    m.block("ink",(0,0,0),(.466,.086,.466),(0,45,0),.011)
    m.block("yellow",(0,-.044,0),(.422,.013,.422),(0,45,0))
    m.sign("ink","3 m",(0,-.055,0),.108)
    for s in SIDES:
        m.block("ink",(0,-.055,.155*s),(.023,.009,.136))
        for d in SIDES:
            m.beam("ink",(0,-.055,.225*s),(d*.049,-.055,.167*s),.011,.021)

    for name,(a,b) in plan.TUNNELS.items():
        band = "RoadBand"+("Battery" if name=="Battery" else "Midtown")
        for end,at in enumerate((a,b)):
            x,y = plan.metres(at)
            direction = 1 if end==0 else -1
            for side in SIDES:
                def p(d,h):
                    return x+direction*(6+d),y+side*3.725,h-6.7*d/27
                # The old tunnel plate starts 33 m from the bank. Stay
                # clear of its portal, hazard panels and the working lenses.
                for j in range(6):
                    lo,hi = .87+4.15*j,4.999+4.15*j
                    a0,b0 = p(lo,2.907),p(hi,2.907)
                    city.aligned(band,*((a0,b0) if direction==side else (b0,a0)),reach=95)
                    city.place("RoadWeep",p(lo+.41,.517),0 if side>0 else 180,reach=46)
                    city.place("RoadFin",p(hi-.22,1.481),0 if side>0 else 180,reach=68)
            city.place("RoadLow",(x+direction*9.41,y-direction*3.367,2.11-6.7*3.41/27),
                       -90*direction,reach=92)


def _approach(city):
    # Three-line small green reference plates, adapted for 04's metric signs.
    # https://www.dot.ny.gov/divisions/engineering/design/dqab/rmm
    m = city.model("RoadBracket")
    m.block("face_steel",(0,0,1.388),(.074,.061,1.884))
    for s in SIDES:
        m.block("face_zinc",(s*.039,-.022,1.382),(.016,.089,1.871))
        m.block("rust",(0,s*.056,.759),(.129,.054,.316))
        _pin(m,s*.039,-.089,.681)
    # Short cantilever off the inside of CauseRail. Keep the whole plate
    # clear of the Caldera growth even by the first two arches.
    m.block("face_steel",(.122,0,.599),(.284,.152,.086))
    m.block("rust",(.207,0,.617),(.044,.26,.233))
    m.beam("face_zinc",(.033,0,.876),(.187,0,.639),.046,.052)
    for s in SIDES:
        m.tube("dark",(.17,s*.092,.612),(.213,s*.092,.612),.017,6)
    for i in range(7):
        m.tube("dark",(0,-.029,1.088+i*.083),(0,-.037,1.088+i*.083),.011,6)
    for h in (1.746,2.188):
        m.block("face_zinc",(0,-.062,h),(.353,.049,.041))
        for s in SIDES:
            m.tube("dark",(s*.134,-.043,h),(s*.134,-.021,h),.019,6)
    m.block("face_steel",(0,-.099,1.966),(.462,.032,.719),bevel=.012)
    m.block("jade",(0,-.121,1.966),(.447,.018,.698),bevel=.007)
    _border(m,.412,.661,-.131,1.966,size=.01)
    for z in (1.864,2.045):
        m.block("enamel",(0,-.134,z),(.392,.006,.009))
    m.sign("enamel","04",(0,-.136,2.153),.151)
    for label in ("Gate","Basin","100","200","300"):
        m=city.model("RoadRef"+label)
        # A separate bolted name or distance slat keeps the folded steel
        # assembly shared, including its rear hardware.
        m.block("jade",(0,-.133,0),(.382,.012,.154))
        for s in SIDES:
            _pin(m,s*.178,-.14,0,.009)
        word = label.upper() if label.isalpha() else label+" m"
        m.sign("paper",word,(0,-.143,0),.078 if label.isalpha() else .085)

    x = plan.DX*plan.ENTRY[0]
    # Chainage follows the actual slope, measured from each end of the
    # guardrails. Keep the sign blade on the inner lip, away from the vines.
    (_,toe,base),(_,a,z),(_,b,h),(_,c,_) = [
        tuple(v/100-o for v,o in zip(row,plan.ORIGIN)) for row in plan.APPROACH[1:]]
    c -= 6
    grade = (h-z)/(b-a)
    incline = hypot(b-a,h-z)
    first = hypot(a-toe,z-base)
    for side,word in ((1,"Gate"),(-1,"Basin")):
        for metres in (100,200,300):
            if side>0:
                y = c-metres if metres<=c-b else b-(metres-c+b)/hypot(1,grade)
            else:
                d = metres-first
                y = a+d/hypot(1,grade) if d<incline else b+d-incline
            height = min(h,h+(y-b)*grade)
            for model,dz in (("RoadBracket",0),("RoadRef"+word,1.954),
                             ("RoadRef"+str(metres),1.756)):
                city.place(model,(x+side*4.755,y,height+dz),0 if side>0 else 180,reach=90)
    for k in range(2,30):
        y = a+(k+.26)*(b-a)/31
        for s in SIDES:
            u = x+s*3.759
            city.aligned("RoadStud",(u,y-.5,z+grade*(y-.5-a)),
                         (u,y+.5,z+grade*(y+.5-a)),reach=40)


def _basin(x,y,z):
    return tuple(v/100-o for v,o in zip(plan.basin_world(x,y,z),plan.ORIGIN))


class _RoadSurvey:
    """Reuse the actual triangulated ground and the surviving edge-post list."""
    def __init__(self):
        self.posts = []
        self.ground = basin.landscape(self)
        basin.highway(self,self.ground)

    def box(self,group,mat,p,size,*args,**kwargs):
        if mat=="ink" and size==(18,22,18):
            self.posts.append(p)

    def prism(self,*args):
        pass

    beam = text = prism


def _post(m):
    # A breakaway U channel with a concrete shoe, punched holes, and the
    # back plates of two through bolts. The soil can slope under its foot.
    m.block("concrete_dark",(0,0,-.076),(.294,.336,.47),bevel=.029)
    m.block("face_steel",(0,0,.168),(.246,.269,.034))
    m.block("rust",(0,-.022,1.213),(.101,.032,2.104))
    for s in SIDES:
        m.block("face_steel",(s*.049,.017,1.213),(.017,.085,2.104))
        for d in SIDES:
            m.tube("rust",(s*.091,d*.096,.166),(s*.091,d*.096,.209),.021,6)
    for i in range(11):
        m.tube("ink",(0,-.037,.331+.093*i),(0,-.044,.331+.093*i),.016,6)
    for z in (1.56,2.134):
        m.block("face_zinc",(0,-.058,z),(1.307,.045,.055))
        m.block("face_steel",(0,.019,z),(.152,.127,.112))
        _pin(m,0,-.099,z,.025)
        for s in SIDES:
            m.tube("dark",(s*.53,-.069,z),(s*.53,-.015,z),.029,6)


def _junctions(city,ground):
    # Only the surviving, walkable spurs. Ark and the city trail both branch
    # west. Approaching them in opposite directions reverses the arrows.
    for word,code,side,turn in (("City","04",1,expedition.CITY[0]),
                               ("Ark","02",-1,expedition.ARK[0])):
        m=city.model("RoadTurn"+word)
        _post(m)
        m.block("face_zinc",(0,-.108,1.847),(1.541,.059,.91),bevel=.022)
        m.block("jade",(0,-.141,1.847),(1.51,.017,.883))
        _border(m,1.426,.805,-.151,1.847)
        m.sign("paper",word.upper(),(.255*side,-.159,2.018),.205)
        m.block("enamel",(-.402*side,-.158,2.02),(.39,.019,.272),bevel=.008)
        m.sign("ink",code,(-.402*side,-.172,2.02),.164)
        m.block("enamel",(0,-.161,1.675),(.958,.018,.073))
        for d in SIDES:
            m.beam("enamel",(-.476*side,-.161,1.675),(-.271*side,-.161,1.675+d*.134),.019,.063)
            for s in SIDES:
                _pin(m,s*.662,-.152,1.847+d*.337,.013)
        # A strip of the lower hem has curled away from the back.
        m.beam("rust",(.207,-.142,1.406),(.647,-.194,1.385),.023,.029)
        y = turn[1]-side*893
        x = basin.road(y)+side*449
        angle = degrees(atan2(basin.road(y-175)-basin.road(y+175),350))
        city.place(m.group,_basin(x,y,ground(x,y)),angle+(0 if side>0 else 180),reach=112)

    # The old direction board by the depot is still readable. Restore the
    # return flanges, horizontal stiffeners and four slotted corner plates.
    m = city.model("RoadDepot")
    for d in SIDES:
        m.block("face_steel",(d*.87,.022,2.468),(.166,.156,1.311))
        m.beam("rust",(d*.87,0,1.181),(d*.21,-.074,1.921),.079,.062)
        m.block("face_zinc",(0,-.113,2.47+d*.621),(2.794,.178,.037))
        m.block("face_steel",(0,-.018,2.47+d*.428),(2.662,.068,.077))
        for s in SIDES:
            m.block("face_steel",(s*1.297,-.224,2.47+d*.508),(.084,.036,.132))
            _pin(m,s*1.297,-.243,2.47+d*.508,.022)
    city.place("RoadDepot",_basin(-3330,-43,ground(-3330,-43)),reach=83)


def _shoulders(city,survey):
    m = city.model("RoadSleeve")
    m.block("face_steel",(0,0,.107),(.205,.243,.046),bevel=.009)
    m.block("face_zinc",(0,0,-.104),(.202,.232,.029))
    m.block("dark",(0,0,-.323),(.187,.227,.128))
    for side in SIDES:
        # Leave the original amber lens exposed, including its south face.
        m.block("face_steel",(side*.077,0,0),(.021,.262,.163))
        _pin(m,side*.076,-.131,.031,.012)
        m.block("old_paint",(0,.116*side,-.323),(.119,.01,.051))
    m.block("oxblood",(0,.118,0),(.102,.021,.077))
    for p in survey.posts:
        city.place("RoadSleeve",_basin(*p),reach=48)

    m=city.model("RoadStake")
    m.block("rust",(0,0,.338),(.112,.116,1.18))
    m.block("face_steel",(0,0,.066),(.25,.213,.061))
    m.block("dark",(0,-.069,.678),(.181,.101,.342))
    for y in (-.048,.048):
        m.block("face_zinc",(0,y,.314),(.151,.028,.566))
    for d in SIDES:
        m.tube("face_zinc",(0,-.108,.687+d*.068),(0,-.221,.687+d*.068),.022,6)
        m.block("yellow",(d*.063,-.014,.887),(.014,.071,.066))

    # Buckled galvanised W sections. Leave open intervals where a lane or
    # edge is missing. A cut length can be read against the sky at each end.
    for tag,damage in (("Rail",0),("Kink",.12)):
        m=city.model("Road"+tag)
        profile = ((-.115,-.156),(-.119,-.126),(-.196,-.072),(-.196,-.048),
                   (-.146,0),(-.196,.048),(-.196,.072),(-.119,.126),(-.115,.156))
        rim = list(profile)+[(y+.012,z) for y,z in reversed(profile)]
        n = len(rim)
        sections = [(-.5,0),(.5,0)]
        if damage:
            sections[1:1] = [(-.18,.4*damage),(-.045,damage),(.15,.21*damage)]
        vertices = [(x,y-d,z-d*.79) for x,d in sections for y,z in rim]
        faces = [(k+i,k+i+n,k+(i+1)%n+n,k+(i+1)%n)
                 for k in range(0,len(vertices)-n,n) for i in range(n)]
        # End faces across the 12 mm folds, including both rolled lips.
        for i in range(len(profile)-1):
            face = (i,i+1,n-i-2,n-i-1)
            faces.extend((face,tuple(len(vertices)-n+j for j in face[::-1])))
        m.surface("face_zinc" if not damage else "rust",vertices,faces)

    # Stations in units of basin.highway's fractured 228 cm asphalt lifts.
    # Leave the junctions, the submerged section and the largest gaps open.
    for side,start,count in ((1,-45,6),(-1,-35,5),(1,-29,4),(-1,-17,5),
                             (1,-14,5),(-1,3,6),(-1,19,5),(1,21,8),
                             (-1,26,4),(1,37,4),(-1,43,5)):
        last=None
        for i in range(count+1):
            y=(start+i+.29)*228
            x=basin.road(y)+side*449
            if expedition.distance(x,y)<315:
                last=None
                continue
            p=_basin(x,y,survey.ground(x,y))
            yaw=degrees(atan2(182,basin.road(y+91)-basin.road(y-91)))
            city.place("RoadStake",p,yaw+(180 if side>0 else 0),reach=83)
            q=p[0],p[1],p[2]+.687
            if last:
                part="RoadKink" if (start+i)%5==1 else "RoadRail"
                city.aligned(part,*((q,last) if side>0 else (last,q)),reach=88)
            last=q


def _viaduct(city,ground):
    # Both hill ramps stop at a lookout. Clip new hardware to the same
    # two stretches as causeway._approach, leaving the splice untouched.
    m=city.model("RoadShoe")
    m.block("face_steel",(0,0,.409),(.224,.218,.139))
    for side in SIDES:
        m.block("face_steel",(side*.071,0,.529),(.023,.194,.231))
        _pin(m,side*.074,-.104,.489,.021)
        for h in (.63,1.232):
            m.block("face_zinc",(0,side*.082,h),(.203,.052,.157))
            m.tube("dark",(.102*side,-.123,h),(.102*side,.123,h),.022,6)

    m=city.model("RoadInlet")
    m.block("rust",(0,0,.013),(.946,.224,.041),bevel=.01)
    m.block("grease",(0,0,.034),(.87,.167,.013))
    for i in range(11):
        m.block("tread",((i-5)*.077,0,.044),(.033,.192,.016))
    for d in SIDES:
        m.tube("dark",(d*.454,0,.03),(d*.454,0,.044),.014,6)

    m=city.model("RoadClosure")
    m.block("face_steel",(0,0,.484),(.092,.093,1.118))
    for s in SIDES:
        m.block("face_zinc",(0,-.067,.772+s*.229),(1.194,.061,.049))
        m.beam("rust",(0,0,.311),(s*.414,-.067,.552),.053)
    m.block("dark",(0,-.116,.772),(1.296,.065,.691),bevel=.014)
    m.block("old_paint",(0,-.154,.772),(1.246,.016,.646))
    _border(m,1.174,.572,-.164,.772,"ink")
    m.sign("ink","BRIDGE",(0,-.169,.897),.161)
    m.sign("ink","OUT",(0,-.169,.654),.182)
    for x in (-.544,.544):
        _pin(m,x,-.168,.772)

    for path in causeway.routes(ground).values():
        a,b=path[:2]
        count=round(abs(a[0]-b[0])/232)
        for side in SIDES:
            for i in range(count+1):
                t=(i+.2)/(count+.4)
                p=causeway._at(a,b,t,442*side)
                city.place("RoadShoe",_basin(*p),0 if side>0 else 180,reach=64)
                if i==5 and (b[0]-a[0])*side<0:
                    city.place("RoadClosure",_basin(*causeway._at(a,b,t,442*side,129)),
                               side*90,reach=131)
            for i in range(1,5):
                u,v=(_basin(*causeway._at(a,b,i/5+d*.0077,387*side)) for d in SIDES)
                city.aligned("RoadInlet",u,v,reach=64)

    # The west cantilever in relics._viaduct has two unlit, blank boards.
    # Add back rails following the existing tilted sheet. The detour plate
    # is hung from the western truss so approaching walkers can read it.
    m=city.model("RoadBridgeBack")
    for side in SIDES:
        m.block("face_zinc",(0,-.177,side*.958),(3.381,.073,.079))
        m.block("face_steel",(side*1.643,-.187,0),(.094,.061,1.962))
        for i in (-1,0,1):
            m.block("face_steel",(i*1.023,-.196,side*.455),(.071,.094,.899))
            _pin(m,i*1.023,-.246,side*.689,.031)
    m.block("rust",(0,-.181,0),(3.209,.081,.112))
    x=-5010
    y=causeway._axis(x)
    z=causeway._grade(ground)+.022*x+560
    for offset in (-209,175):
        # This board has an in-plane lean of nine degrees about world X.
        # Local X runs along +Y. Both skins are on the exposed eastern face.
        a=radians(9 if offset<0 else 0)
        p=_basin(x,y+offset,z)
        ends=[(p[0],p[1]+d*.5*cos(a),p[2]+d*.5*sin(a)) for d in SIDES]
        city.aligned("RoadBridgeBack",*ends,reach=103)

    m=city.model("RoadWestEnd")
    for d in SIDES:
        m.block("face_steel",(d*1.425,0,0),(.132,.112,1.576))
        for s in SIDES:
            m.block("face_zinc",(d*1.425,.094,s*.543),(.18,.32,.118))
        for h in (-.507,.507):
            m.block("face_steel",(d*1.21,-.061,h),(2.42,.128,.083))
    m.block("rust",(0,-.136,0),(4.989,.091,1.46),bevel=.023)
    m.block("ink",(0,-.19,0),(4.924,.024,1.392))
    _border(m,4.803,1.282,-.204,0,"old_paint",.033)
    m.sign("old_paint","SPAN CLOSED",(0,-.214,.192),.367)
    m.sign("paper","LOOKOUT ONLY",(0,-.214,-.288),.206)
    for d in SIDES:
        for i in range(3):
            m.block("old_paint",(d*2.093,-.212,.323*(i-1)),(.374,.014,.118),(0,-d*32,0))
    city.place("RoadWestEnd",_basin(-5171,causeway._axis(-5150),z+3),-90,reach=156)


def build(city):
    _terminals(city)
    _tunnels(city)
    _approach(city)
    survey = _RoadSurvey()
    _junctions(city,survey.ground)
    _shoulders(city,survey)
    _viaduct(city,survey.ground)
