"""Built-up felt roofs, counterflashing, equipment pads and scuppers.

Work in the unrotated frame of the surveyed cap. The footprint can contain
a light well, a missing corner or a wing. Leave the original finish between
the laps, so the surface keeps its colour when close detail fades out.
"""
from math import atan2, cos, degrees, hypot, radians, sin
from random import Random

import city_houseworks as houses


_COURSES=(4,7,11,16)


def _flat(m,mat,l,b,r,t,z):
    m.surface(mat,[(l,b,z),(r,b,z),(r,t,z),(l,t,z)],[(0,1,2,3)])


def _felt(city):
    # Reuse a handful of full courses. The lap is a pitched fold with a
    # short vertical step, not a second coplanar sheet over the concrete.
    for n in _COURSES:
        m=city.model("FeltRolls"+str(n))
        r=Random(413+n)
        for i in range(n-1):
            y=i+1-n/2
            mat="basalt" if i%4 else "concrete_dark"
            profile=((y-.045,.012),(y+.014,.024),(y+.035,.011))
            v=[(x,u,h) for u,h in profile for x in (-.5,.5)]
            m.surface(mat,v,[(0,1,3,2),(2,3,5,4)])
        for i in range(n):
            y=i-n/2
            # Stagger butt joints. Old rolls overlap broad tar repairs.
            x=(-.267,.027,.239,-.091)[i%4]+r.uniform(-.064,.064)
            _flat(m,"basalt",x-.003,y+.039,x+.003,y+.953,.015)
            if n>=11 and abs(x)>.19:
                u=x-.426 if x>0 else x+.426
                _flat(m,"concrete_dark",u-.003,y+.039,u+.003,y+.953,.016)
            if i%5==1:
                _flat(m,"tarmac",x+.003,y+.043,x+.081,y+.947,.014)

    # Orthogonal and chamfered edges use the same return. The existing
    # parapet's inside face is exactly 200 mm from the cap outline.
    m=city.model("FeltReglet")
    profile=((.19,.269),(.226,.251),(.245,.163),(.389,.044),(.508,.022),(.518,-.003))
    v=[(x,u,h) for u,h in profile for x in (-.5,.5)]
    m.surface("basalt",v,[(j,j+1,j+3,j+2) for j in range(0,10,2)])
    m.block("face_zinc",(0,.232,.239),(1,.102,.058))
    for x in (-.284,.054,.331):
        m.block("face_steel",(x,.244,.239),(.006,.113,.072))

    # A torn strip patched with a narrower piece and hot bitumen.
    m=city.model("FeltRepair")
    outer=((-1.048,-.45),(-.68,-.601),(1.054,-.576),(1.12,.25),
           (.958,.528),(.181,.603),(-.964,.531))
    n=len(outer)
    ring=[(u*k,v*k,z) for k,z in ((1,-.005),(.972,.032)) for u,v in outer]
    m.surface("basalt",ring,[(i,j,j+n,i+n) for i in range(n) for j in ((i+1)%n,)]
              +[tuple(range(n,2*n))])
    _flat(m,"concrete_dark",-.866,-.486,.939,.423,.041)
    _flat(m,"grease",-.811,-.418,.921,-.362,.048)
    for x in (-.55,-.26,.38,.724):
        _flat(m,"basalt",x,-.426,x+.073,-.313,.054)

    m=city.model("FeltPlinth")
    # Thin protective layer extends beyond the machine feet and the curb.
    m.block("basalt",(0,0,.018),(1,1,.049))
    m.block("face_concrete",(0,0,.057),(.938,.937,.046))
    m=city.model("FeltCollar")
    m.block("rubber",(0,0,.017),(1,1,.049))
    m.block("face_steel",(0,0,.051),(.949,.953,.044))
    m=city.model("FeltWalk")
    m.block("basalt",(0,0,.016),(.908,1,.038))
    for i in range(5):
        m.block("floor" if i!=3 else "face_concrete",
                (0,(i-2)*.198,.061),(.863,.186,.061),bevel=.009)


def _rain(city):
    # A dark, hooded throat on the roof side and a zinc conductor head
    # outside. The side returns and the grate straddle the existing parapet.
    m=city.model("FeltScupper")
    m.block("face_zinc",(0,.201,.139),(.411,.268,.249))
    m.block("rubber",(0,.353,.131),(.364,.071,.177))
    m.block("face_steel",(0,.256,.26),(.476,.34,.047))
    m.block("face_zinc",(0,.487,.062),(.474,.378,.055))
    m.block("dark",(0,.508,.09),(.392,.273,.029))
    for i in range(-2,3):
        x=i*.069
        m.beam("face_zinc",(x,.35,.24),(x,.616,.093),.029)
    m.block("face_steel",(0,-.139,.099),(.447,.422,.134))
    m.block("face_zinc",(0,-.239,-.011),(.396,.326,.254))
    m.block("face_steel",(0,-.232,.119),(.435,.386,.056))
    m.block("dark",(0,-.254,.15),(.341,.262,.022))
    m.tube("face_steel",(0,-.245,-.22),(0,-.245,-.121),.118)
    m=city.model("FeltDownpipe")
    m.tube("face_zinc",(0,-.245,0),(0,-.245,1),.069)
    for t in (.122,.481,.838):
        m.tube("face_steel",(0,-.245,t),(0,-.245,t+.008),.085)
        m.block("face_steel",(0,-.093,t+.004),(.067,.217,.008))
    m=city.model("FeltElbow")
    m.tube("face_steel",(-.5,0,0),(.5,0,0),.073)
    # The original leader's top is recessed under the lower slab at
    # z=-.128. Give the return a slotted sump and a face on the slab edge.
    m=city.model("FeltSump")
    m.block("face_steel",(0,-.117,-.05),(.366,.376,.191))
    m.block("face_zinc",(0,-.266,-.018),(.414,.106,.216))
    m.block("face_zinc",(0,-.053,.046),(.393,.474,.048))
    m.block("ink",(0,-.036,.073),(.303,.382,.022))
    for i in range(-2,3):
        m.block("face_steel",(i*.059,-.037,.091),(.026,.401,.023))


def _rectangles(plan):
    """Partition a wing or a courtyard slab along the inside corners.

    On a clipped corner keep only the full-width part of the field. The
    irregular remnants get individual flashings following the bevels.
    """
    xs,ys=zip(*plan)
    bottom,top=min(ys),max(ys)
    xs=sorted(set(xs))
    if len(plan)==4:
        return [(xs[0],bottom,xs[-1],top)]
    edges=list(zip(plan,plan[1:]+plan[:1]))
    if any(i!=x and j!=y for (x,y),(i,j) in edges):
        # The short side has two chamfers of unequal lengths.
        a,b=sorted(x for x,y in plan if y==bottom)
        c,d=sorted(x for x,y in plan if y==top)
        return [(max(a,c),bottom,min(b,d),top)]
    fields=[]
    for a,b in zip(xs,xs[1:]):
        mid=(a+b)/2
        cuts=sorted(y for (x,y),(i,j) in edges if (x<mid)!=(i<mid))
        fields.extend((a,v,b,t) for v,t in zip(cuts[::2],cuts[1::2]))
    return fields


class _Roof:
    def __init__(self,city,u):
        self.city,self.u=city,u
        self.z,self.plan=max(u.caps,key=lambda item:item[0])
        self.edges=list(zip(self.plan,self.plan[1:]+self.plan[:1]))
        # Mansards end with a separate 18 cm slab. Their roof sheet and
        # the offices have no upright parapet to receive counterflashing.
        self.parapet=u.kind!="tower" and not any(
            d==.18 and abs(b+d-self.z)<.001 for _,_,_,b,_,_,d in u.solids)
        self.leaders=[]
        self.outlets={}
        self.equipment=[]
        self.occupied=[]
        self.doors=[]
        self.r=Random(round(u.x*373+u.y*889))

    def put(self,name,x,y,z=0,turn=0,w=1,h=1,height=1,reach=64):
        self.city.place("Felt"+name,self.u.at(x,y,self.z+z),self.u.yaw+turn,
                        (w,h,height),reach)

    def place(self,name,p,yaw=0,scale=(1,1,1),reach=90):
        """Read House fittings in their actual positions without emitting them."""
        u=self.u
        x,y,z=p
        c,s=cos(radians(u.yaw)),sin(radians(u.yaw))
        a=u.x+(x-u.x)*c+(y-u.y)*s
        b=u.y-(x-u.x)*s+(y-u.y)*c
        if name=="HouseLeaderHead":
            self.leaders.append((a,b,z,1 if a>u.x else -1))
        if name in ("HouseBrickStairs","HouseTinStairs"):
            self.equipment.append(("Collar",a,b,3.09,3.86))
            self.doors.append((a,b-1.655))
        if name=="HouseRoofDoor":
            self.doors.append((a,b))
        if name=="HouseRoofLadder":
            self.occupied.append((a+.218,b,.54,.61))
        if name=="HouseCoolingBank":
            self.equipment.append(("Plinth",a,b,3.47,1.886))
            self.occupied.append((a,b,1.582,1.29))
        if name=="HouseCowl":
            self.equipment.append(("Collar",a,b,1.496,1.496))
        if name=="HouseClayFlue":
            self.equipment.append(("Collar",a,b,1.478,1.243))
        if name=="HouseAerial":
            self.occupied.append((a,b,1.29,1.15))

    def survey(self):
        u=self.u
        for mat,x,y,b,w,h,d in u.solids:
            if b+d<=self.z+.065:
                continue
            self.occupied.append((x,y,w/2,h/2))
            if mat=="tank":
                self.equipment.append(("Plinth",x,y,3.164,3.164))
            if (mat,d) in (("dark",1.4),("concrete_dark",3),("steel",1.12)):
                # The fan and overrun share a gap just 5% of the parent
                # roof width. Keep a dry joint even on the narrowest wing.
                extra=min(.44,w*{1.4:.24,3:.08,1.12:.12}[d])
                self.equipment.append(("Collar",x,y,w+extra,h+.424))
        replay=Random(round(u.x*493+u.y*1247))
        houses._street_wall(self,u,replay)
        houses._roof(self,u,replay)
        for name,x,y,w,h in self.equipment:
            self.occupied.append((x,y,w/2,h/2))
            if houses._fits(self.plan,x,y,w/2+.442,h/2+.442):
                self.put(name,x,y,w=w,h=h,reach=74)

    def finish(self):
        margin=.466 if self.parapet else .139
        for a,b,c,d in _rectangles(self.plan):
            w,h=c-a-2*margin,d-b-2*margin
            if min(w,h)<2.51:
                continue
            n=min(_COURSES,key=lambda k:abs(min(w,h)/1.08-k))
            angle=(90 if h>w else 0)+self.r.choice((0,180))
            self.put("Rolls"+str(n),(a+c)/2,(b+d)/2,turn=angle,w=max(w,h),
                     h=min(w,h)/n,reach=67)
        if self.parapet:
            for edge in self.edges:
                (x,y),(a,b)=edge
                total=hypot(a-x,b-y)
                start=end=.524
                if edge in self.outlets:
                    trim=self.outlets[edge]+.253
                    if b>y:
                        start=trim
                    else:
                        end=trim
                length=total-start-end
                if length>.49:
                    t=.5+.5*(start-end)/total
                    self.put("Reglet",x+(a-x)*t,y+(b-y)*t,turn=degrees(atan2(b-y,a-x)),
                             w=length,reach=78)

    def clear(self,x,y,a,b):
        return (houses._fits(self.plan,x,y,a+.553,b+.553) and
                not any(abs(x-i)<a+w+.045 and abs(y-j)<b+h+.045
                        for i,j,w,h in self.occupied))

    def service(self):
        # Officeworks places a second equipment pass on towers and historic
        # terraces. Keep their remaining floor space available for that pass.
        if self.u.kind!="row":
            return
        for x,y in self.doors:
            for length in (4.43,3.31,2.383):
                cy=y-.658-length/2
                if self.clear(x,cy,.463,length/2):
                    self.put("Walk",x,cy,h=length,reach=57)
                    self.occupied.append((x,cy,.463,length/2))
                    break
        fields=_rectangles(self.plan)
        self.r.shuffle(fields)
        for a,b,c,d in fields:
            for _ in range(8):
                x=self.r.uniform(a,c)
                y=self.r.uniform(b,d)
                if self.clear(x,y,1.29,.848):
                    self.put("Repair",x,y,turn=self.r.uniform(-9,9),reach=52)
                    break
            else:
                continue
            break

    def drain(self):
        u=self.u
        if u.kind!="row" or len(u.caps)!=1 or not self.parapet:
            return
        for x,y,eave,s in self.leaders:
            # Accept only a vertical side at the same street corner as
            # the leader, and stay wholly within its blank 6.5% return.
            for (a,b),(i,j) in self.edges:
                if abs(a-i)>.0001 or s*(j-b)<=0 or not 0<s*(x-a)<.46:
                    continue
                side=abs(j-b)
                # Keep the receiver clear of the front parapet. On short
                # returns the lower elbow takes up a small sideways offset.
                pipe_y=max(y,min(b,j)+.462)
                offset=pipe_y-min(b,j)
                if pipe_y-y>.156 or offset>=side*.065-.249:
                    continue
                self.outlets[(a,b),(i,j)]=offset
                z=eave-self.z
                self.put("Scupper",a,pipe_y,turn=90*s,reach=78)
                self.put("Downpipe",a,pipe_y,z+.39,90*s,height=-z-.56,reach=78)
                self.put("Sump",x,y,z,90*s,reach=78)
                self.city.aligned("FeltElbow",u.at(a+.245*s,pipe_y,eave+.432),
                                  u.at(x+.148*s,y,eave+.067),reach=78)
                break


def build(city):
    _felt(city)
    _rain(city)
    for u in houses._survey():
        if u.damaged or u.overhang or not u.caps:
            continue
        roof=_Roof(city,u)
        roof.survey()
        roof.drain()
        roof.finish()
        roof.service()
