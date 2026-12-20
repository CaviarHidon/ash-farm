"""Surviving aerial distribution on low-rise streets in Queens and Brooklyn.

The primary, can, secondary and service drop order follows the Con Edison
pole illustration, p. 36 of the June 2021 Community Outreach Webinar.
All lengths are local metres. X follows the run, -Y faces the street.
"""
from dataclasses import dataclass
from math import atan2, cos, degrees, dist, floor, hypot, radians, sin, tau

import city_furniture
from city_kit import City
from city_municipal import point, turned
import city_municipal
import ny_curve
import ny_housing
import ny_lanes as lanes
import ny_plan as plan
import ny_transit


# Limit each circuit to one side of a group of adjacent residential blocks.
# Indices identify runs, not locations. Posts follow the actual curb curves.
RUNS = (
    ((16,22),(21,22),-1),
    ((20,10),(23,10),-1), ((25,10),(30,10),1),
    ((26,13),(30,13),1), ((20,8),(23,8),1),
    ((16,14),(19,14),-1), ((19,12),(23,12),-1),
    ((28,18),(28,22),1),
    ((11,6),(17,6),-1), ((18,-11),(22,-11),-1),
    ((20,-7),(23,-7),-1), ((9,-4),(13,-4),1),
    ((22,-6),(22,-3),-1),
)
SIDES = (-1,1)
PINS = ((.161,-1.204,-.132),(0,0,.316),(.161,.809,-.132))
SECONDARY = (0,-.343,-2.278)


def _rail_nodes():
    result=set()
    for line in ny_transit.LINES.values():
        for (x,y),(u,v) in zip(line,line[1:]):
            n=abs(u-x)+abs(v-y)
            result.update((x+(u-x)*j//n,y+(v-y)*j//n) for j in range(n+1))
    return result


@dataclass
class _Pole:
    p: tuple
    yaw: float
    path: tuple
    s: float
    offset: float
    height: float
    can_branch: bool=False

    def at(self,x,y,z):
        c,s=cos(radians(self.yaw)),sin(radians(self.yaw))
        return self.p[0]+x*c-y*s,self.p[1]+y*c+x*s,self.p[2]+self.height+z


class _Site:
    def __init__(self,city):
        # Use the same inventory standalone as in a complete street build.
        # Furniture retains the reserved doors, approach alternatives,
        # entire platform ramps, lights, car shells, signals and hydrants.
        if not hasattr(city,"curb_clearance") or "ShelterLocal" not in city.models:
            city=City()
            city_municipal.build(city)
            city_furniture.build(city)
        self.walks=city.curb_clearance
        self.rails=_rail_nodes()
        self.homes=ny_housing.inventory()[0]
        self.used=[]
        self.boxes={}
        for lot,units in self.homes.items():
            self.boxes[lot]=[(u.x,u.y,cos(radians(u.yaw)),sin(radians(u.yaw)),u.w/2,u.h/2)
                             for u in units]

    def room(self,p,extra):
        # Test rotated envelopes, including a porch/fire-escape allowance.
        # Treat missing floors as occupied so no span threads through ruins.
        x,y=p[:2]
        i,j=floor(x/plan.DX),floor(y/plan.DY)
        for a in range(i-1,i+2):
            for b in range(j-1,j+2):
                for e,n,c,s,w,h in self.boxes.get((a,b),()):
                    dx,dy=x-e,y-n
                    u,v=dx*c+dy*s,dy*c-dx*s
                    if abs(u)<w+extra and -h-extra-1.12<v<h+extra:
                        return False
        return True

    def seat(self,p,spacing=12):
        return (self.walks.open(p,.746) and self.room(p,1.33)
                and all(dist(u,p[:2])>spacing for u in self.used))

    def clear(self,a,b):
        length=dist(a.p,b.p)
        if not 11.5<length<37:
            return False
        # The outside conductor is nearest the buildings. Cover a corridor
        # wider than both the crossarm and the secondary, across the whole
        # chord (not the curved pavement beneath it).
        n=round(length/.8)
        return all(self.room((a.p[0]+(b.p[0]-a.p[0])*i/n,
                              a.p[1]+(b.p[1]-a.p[1])*i/n),2.37)
                   for i in range(n+1))

    def circuit(self,start,end,side,h):
        x,y=start
        across=int(start[0]!=end[0])
        count=sum(end)-sum(start)
        runs=[[]]
        for i in range(count):
            a=(x+across*i,y+(1-across)*i)
            b=(a[0]+across,a[1]+1-across)
            lot=(a[0],a[1]-int(side<0)) if across else (a[0]-int(side>0),a[1])
            if (a in self.rails or b in self.rails or not lanes.width(a,b)
                    or lot not in self.homes or lot in ny_housing.TOUR):
                runs.append([])
                continue
            path=lanes.line(a,b)
            length=ny_curve.length(path)
            offset=(lanes.width(a,b)+.508)*side
            # Only two residential parcels share the same curved curb.
            # A civic apron across the street keeps its original straight
            # edge, and a perimeter street may have no opposing bank at all.
            other=(a[0],a[1]-int(side>0)) if across else (a[0]-int(side<0),a[1])
            for fraction in (.277,.723):
                best=None
                for shift in (0,1.5,-1.5,3.,-3.,4.7,-4.7,6.2,-6.2):
                    s=length*fraction+shift
                    if not 8.62<s<length-8.62:
                        continue
                    p,yaw=point(path,s,offset)
                    if not self.seat(p):
                        continue
                    pole=_Pole((*p,.106),yaw+90*(1-side),path,s,offset,h,other in self.homes)
                    if not self.room(p,2.37):
                        continue
                    if best is None:
                        best=pole
                    if not runs[-1] or self.clear(runs[-1][-1],pole):
                        runs[-1].append(pole)
                        break
                else:
                    if best:
                        runs.append([best])
        # Never leave a single orphan or a speculative wire over a gap.
        longest=max(runs,key=len)
        if len(longest)<4:
            return []
        self.used.extend(p.p[:2] for p in longest)
        return longest if side>0 else longest[::-1]


def _lathe(m,mat,x,y,section,n=8):
    verts=[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z)
           for z,r in section for i in range(n)]
    faces=[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i)
           for k in range(0,len(verts)-n,n) for i in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    m.surface(mat,verts,faces)


def _porcelain(m,x,y,z,scale=1):
    # The tie is seated in the waist of the upper bead at exactly (x,y,z).
    _lathe(m,"ceramic",x,y,[(z+scale*t,scale*r) for t,r in (
        (-.216,.063),(-.205,.102),(-.171,.061),(-.129,.096),
        (-.112,.094),(-.079,.057),(-.041,.081),(-.012,.055),
        (.029,.052),(.056,.065),(.069,.042))])
    m.tube("dark",(x,y,z-.022*scale),(x,y,z+.014*scale),.064*scale,8)


def _lead(m,*path,r=.022):
    for a,b in zip(path,path[1:]):
        m.tube("rubber",a,b,r,5)


def _woodwork(city):
    for key,material in (("Cedar","face_wood"),("Creosote","wood")):
        m=city.model("Overhead"+key)
        turned(m,material,[(-.012,.179),(.128,.162),(.577,.134),(.998,.107),(1,.103)],10)

    m=city.model("OverheadFoot")
    turned(m,"concrete_dark",[(-.038,.264),(.073,.258),(.104,.217)],10)
    turned(m,"rust",[(.078,.211),(.127,.209),(.151,.187),(.367,.179)],10)
    for z in (.174,.337,1.114,1.634):
        m.tube("face_steel",(0,0,z-.026),(0,0,z+.026),.191 if z<1 else .171,10)
    # Bond wire in a split guard, mounting strap and porcelain ID tag.
    m.tube("face_zinc",(.157,.079,.015),(.154,.077,1.837),.029)
    for z in (.243,1.112,1.636):
        m.block("face_steel",(.176,.086,z),(.074,.083,.051))
    m.block("dark",(0,-.169,1.429),(.181,.049,.244),bevel=.013)
    m.block("old_paint",(0,-.196,1.433),(.151,.016,.21),bevel=.005)
    m.sign("ink","NY",(0,-.208,1.474),.059)
    m.sign("ink","9B",(0,-.208,1.394),.046)
    for y in (-.226,.226):
        m.tube("face_zinc",(0,y,.064),(0,y,.088),.021,6)

    m=city.model("OverheadRepair")
    for s in SIDES:
        m.block("face_steel",(s*.161,0,.956),(.047,.123,1.517))
        for i in range(4):
            m.tube("rust",(s*.169,0,.434+i*.359),(s*.213,0,.434+i*.359),.029,6)
    for z in (.426,.789,1.49):
        m.tube("face_zinc",(0,0,z-.018),(0,0,z+.018),.195,10)
    m.block("rust",(-.097,-.159,.711),(.082,.042,.486),(0,-12,20))

    for key,material in (("Timber","face_wood"),("Steel","face_steel")):
        m=city.model("Overhead"+key)
        m.block(material,(.161,-.203,-.519),(.137,2.39,.168))
        if key=="Steel":
            for z in (-.436,-.602):
                m.block("face_zinc",(.161,-.203,z),(.194,2.413,.032))
        for s in SIDES:
            m.beam("face_steel",(.116,0,-1.218),(.161,s*.798,-.565),.044,.064)
            m.block("rust",(.161,s*.798,-.611),(.172,.164,.046))
        for z in (-.519,-1.192):
            m.tube("face_zinc",(-.169,0,z),(.267,0,z),.031,6)
        for z in (-1.203,-.534,-.04,-2.315):
            m.tube("face_steel",(0,0,z-.041),(0,0,z+.041),.142,8)
        for x,y,z in PINS:
            m.tube("face_zinc",(x,y,z-.332),(x,y,z-.166),.034,6)
            _porcelain(m,x,y,z)
        x,y,z=SECONDARY
        m.block("face_steel",(0,-.184,z-.118),(.113,.409,.074))
        m.tube("steel",(0,y,z-.155),(0,y,z+.056),.025,6)
        _porcelain(m,0,y,z,.57)


def _wire_models(city):
    # One instance per span and conductor. Cross sections stay in YZ,
    # so length scaling cannot stretch a wire's round ends off the pins.
    for key,drop,r,n in (("Line",.55,.018,8),("Bundle",.717,.028,9),
                         ("Loose",1.404,.027,11),("Tap",.259,.021,7)):
        m=city.model("Overhead"+key)
        verts=[]
        for i in range(n+1):
            t=i/n
            for j in range(5):
                verts.append((t-.5,r*cos(tau*j/5),r*sin(tau*j/5)-4*drop*t*(1-t)))
        m.surface("rubber",verts,[(k+i,k+(i+1)%5,k+5+(i+1)%5,k+i+5)
                                  for k in range(0,5*n,5) for i in range(5)])


def _equipment(city):
    # A single can below the street-side phase. Keep bushings, leads and
    # secondary spool in this same local frame, regardless of shaft height.
    m=city.model("OverheadCan")
    y=-.569
    for z in (-1.194,-1.847):
        m.block("face_steel",(0,-.164,z),(.177,.335,.109))
        m.tube("face_steel",(0,0,z-.048),(0,0,z+.048),.142,10)
        for s in SIDES:
            m.block("rust",(s*.147,-.217,z),(.073,.247,.09),(0,0,28*s))
    _lathe(m,"face_zinc",0,y,[(-1.99,.301),(-1.962,.343),(-1.911,.336),
                                (-1.112,.336),(-1.092,.36),(-1.036,.36),(-1.026,.305)],14)
    for z in (-1.923,-1.119):
        m.tube("face_steel",(0,y,z-.021),(0,y,z+.021),.349,14)
    for s in SIDES:
        m.tube("rust",(s*.321,y,-1.096),(s*.321,y,-.981),.039,6)
        for i in range(5):
            m.block("steel",(s*.34,y-.172+.086*i,-1.54),(.111,.018,.611))
    m.block("ink",(0,-.917,-1.521),(.236,.038,.269))
    m.sign("paper","25",(0,-.941,-1.52),.13)
    m.block("old_paint",(0,-.918,-1.752),(.157,.027,.061))
    _porcelain(m,-.111,-.71,-.852,.811)
    _lead(m,PINS[0],(-.159,-1.207,-.215),(-.344,-1.09,-.461),
          (-.303,-.786,-.729),(-.111,-.71,-.852))
    _lead(m,(.211,-.783,-1.748),(.291,-.806,-2.044),
          (.258,-.601,-2.232),SECONDARY,r=.03)

    m=city.model("OverheadBreak")
    # Stripped branch. One severed end, with a porcelain fuse carrier and
    # a short exposed core, well above even the taller street lamps.
    m.beam("face_steel",(.184,.69,-.563),(.028,.755,-.836),.053)
    _porcelain(m,.028,.755,-.699,.652)
    _lead(m,PINS[2],(-.158,.85,-.281),(-.211,.836,-.594),(.028,.755,-.699),
          (-.228,.807,-1.264),(-.209,.789,-1.865),(-.067,.643,-2.254),
          (.142,.499,-2.297),(.291,.503,-2.207),r=.031)
    m.tube("brass",(.291,.503,-2.207),(.339,.53,-2.127),.016,6)
    m.block("rust",(.161,.998,-.55),(.193,.065,.231),(8,0,0))

    m=city.model("OverheadEnd")
    # Underground transition with three potheads. Loop the incoming phases
    # outside the crossarm, then into the termination rack behind the pole.
    m.block("face_steel",(-.319,.301,-1.399),(.125,1.169,.079))
    m.beam("face_steel",(0,0,-1.885),(-.319,.748,-1.397),.062)
    m.beam("face_steel",(0,0,-1.39),(-.319,0,-1.39),.086)
    for i,p in enumerate(PINS):
        y=-.141+.436*i
        q=(-.319,y,-1.178)
        _porcelain(m,*q)
        _lead(m,p,(-.375,p[1],p[2]-.128),(-.526,p[1]*.31+y*.69,-.811),q)
        m.tube("face_steel",(-.319,y,-1.392),(-.319,.236,-1.732),.041,6)
    m.block("dark",(-.319,.236,-1.795),(.243,.303,.257),bevel=.038)
    m.beam("face_steel",(-.319,.236,-1.899),(-.132,.118,-2.221),.098)

    m=city.model("OverheadRiser")
    m.tube("face_steel",(-.132,.118,0),(-.132,.118,1),.048)
    for z in (.094,.369,.621,.891):
        m.block("rust",(-.137,.106,z),(.139,.137,.008),(0,0,-41))

    # Shorter secondary-only service poles stand across a side street.
    m=city.model("OverheadSpool")
    m.tube("face_steel",(0,0,-.068),(0,0,.014),.147)
    m.block("face_steel",(0,-.139,-.117),(.135,.364,.066))
    _porcelain(m,0,-.269,0,.62)
    _lead(m,(0,-.269,0),(-.173,-.293,-.132),(-.238,-.149,-.453),(-.132,.118,-.687))
    m.block("face_steel",(-.132,.118,-.681),(.157,.113,.177))

    m=city.model("OverheadGuy")
    m.tube("steel",(-.5,0,0),(.5,0,0),.015,6)
    m.tube("old_paint",(.249,0,0),(.49,0,0),.034,7)
    for t in (.244,.479):
        m.tube("dark",(t-.005,0,0),(t+.005,0,0),.041,7)
    m=city.model("OverheadEye")
    m.tube("concrete_dark",(0,0,-.032),(0,0,.058),.135)
    m.tube("face_steel",(0,0,.022),(0,0,.172),.048)
    m.tube("rust",(0,-.067,.166),(0,.067,.166),.056,8)


def _distribute(city,site,run,index):
    for i,pole in enumerate(run):
        top=pole.at(0,0,0)
        variant=index*13+7*i
        pole_type="Creosote" if variant%4==2 else "Cedar"
        city.place("Overhead"+pole_type,pole.p,pole.yaw,(1,1,pole.height),reach=183)
        city.place("OverheadFoot",pole.p,pole.yaw,reach=73)
        if variant%5==1:
            city.place("OverheadRepair",pole.p,pole.yaw,reach=68)
        steel=variant%7==2 or index%4==3
        city.place("OverheadSteel" if steel else "OverheadTimber",top,pole.yaw,reach=183)
        if i:
            last=run[i-1]
            drop=max(.71,min(1.19,dist(last.p,pole.p)/24))
            for pin in PINS:
                city.aligned("OverheadLine",last.at(*pin),pole.at(*pin),scale_z=drop,reach=151)
            # Even a slack secondary passes above the tallest cobra lantern.
            loose=variant%4==2 and top[2]+SECONDARY[2]-1.404*drop>7.31
            wire="OverheadLoose" if loose else "OverheadBundle"
            city.aligned(wire,last.at(*SECONDARY),pole.at(*SECONDARY),scale_z=drop,reach=151)

        if i==0:
            city.place("OverheadEnd",top,pole.yaw,reach=127)
            city.place("OverheadRiser",pole.p,pole.yaw,(1,1,pole.height-2.2),reach=86)
        elif i==len(run)-1:
            city.place("OverheadBreak",top,pole.yaw,reach=126)
        elif i==1 or (len(run)>6 and i==len(run)-3):
            city.place("OverheadCan",top,pole.yaw,reach=162)

    # Anchor a handful of dead ends. The bright lower guard and its entire
    # projection follow a free length of paved curb outside the walks.
    end=run[-1]
    sign=1 if end.offset>0 else -1
    if index%2 and 6.8<end.s+sign*2.438<ny_curve.length(end.path)-6.8:
        anchor,yaw=point(end.path,end.s+sign*2.438,end.offset)
        test=[tuple(a+t*(b-a) for a,b in zip(end.p,anchor)) for t in (.23,.46,.75,1.)]
        if all(site.walks.open(q,.606) and site.room(q,1.482) for q in test):
            city.place("OverheadEye",(*anchor,.106),yaw,reach=68)
            city.aligned("OverheadGuy",end.at(.107,0,-1.214),(*anchor,.272),reach=68)

    # A single, gently sagging, bundled tap runs to an opposite-side riser.
    # Both insulator centres are explicit. No wire ends in a facade window.
    for i in range(2,len(run)-1):
        pole=run[i]
        if not pole.can_branch or (i==len(run)-3 and len(run)>6):
            continue
        p,_=point(pole.path,pole.s,-pole.offset)
        if not site.seat(p,6.1) or not site.room(p,2.353):
            continue
        h=pole.height+SECONDARY[2]
        dest=_Pole((*p,.106),pole.yaw+180,pole.path,pole.s,-pole.offset,h)
        city.place("OverheadCreosote",dest.p,dest.yaw,(1,1,h),reach=183)
        city.place("OverheadSpool",dest.at(0,0,0),dest.yaw,reach=179)
        city.place("OverheadFoot",dest.p,dest.yaw,reach=73)
        city.place("OverheadRiser",dest.p,dest.yaw,(1,1,h-.687),reach=89)
        city.aligned("OverheadTap",pole.at(*SECONDARY),dest.at(0,-.269,0),reach=154)
        site.used.append(p)
        break


def build(city):
    _woodwork(city)
    _wire_models(city)
    _equipment(city)
    site=_Site(city)
    for i,(a,b,side) in enumerate(RUNS):
        height=(10.783,11.167,10.511,10.345)[i%4]
        run=site.circuit(a,b,side,height)
        if run:
            _distribute(city,site,run,i)
