"""Street hardware set out against actual sidewalk edges and station ramps.

M-2A mast proportions and diagonal pairing follow NYC's Street Design Manual.
The street plan is compressed to the game's station grid. Only signed through
routes use real names. The other blades point to existing boroughs or stops.
"""
from collections import defaultdict
from math import atan2, cos, degrees, dist, floor, hypot, pi, sin, tau
from random import Random

from city_pavement import frontages, warning_tiles
import ny_clearance
import ny_curve
import ny_lanes as lanes
import ny_plan as plan
import ny_transit


def turned(m,mat,section,n=12):
    """Lathe a vertical profile described by (elevation, radius) pairs."""
    verts=[(r*cos(tau*i/n),r*sin(tau*i/n),z) for z,r in section for i in range(n)]
    faces=[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+i+n)
           for k in range(0,len(verts)-n,n) for i in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    m.surface(mat,verts,faces)


def fireplug(city):
    m=city.model("CityHydrant")
    turned(m,"dark",[(0,.222),(.047,.219),(.064,.174),(.084,.168),
                     (.108,.147),(.56,.147),(.642,.152),(.73,.121)],16)
    for z,r in ((.085,.181),(.149,.159),(.599,.168),(.661,.183)):
        m.tube("face_steel",(0,0,z),(0,0,z+.034),r,16)
    turned(m,"face_zinc",[(.695,.179),(.714,.182),(.724,.159),(.783,.145),
                          (.824,.101),(.84,.061),(.872,.049)],16)
    m.tube("steel",(0,0,.857),(0,0,.911),.042,5)
    for i in range(8):
        c,s=cos(tau*i/8),sin(tau*i/8)
        m.tube("steel",(.157*c,.157*s,.708),(.157*c,.157*s,.737),.017,6)
        m.tube("dark",(.146*c,.146*s,.178),(.146*c,.146*s,.356),.013,5)
    for a,size in ((-pi/2,1),(.14,.73),(pi-.14,.73)):
        def at(r,z=0):
            return (r*cos(a),r*sin(a),.473+z)
        for mat,lo,hi,r in (("dark",.074,.19,.131),("face_steel",.17,.205,.129),
                            ("dark",.2,.255,.111),("face_zinc",.255,.264,.102),
                            ("steel",.263,.293,.042)):
            m.tube(mat,at(lo),at(hi),r*size,5 if r<.05 else 12)
        # Short retaining chain dropping from cap to casting.
        for k in range(7):
            def link(t):
                return at(.263-.095*t,-.056-.146*sin(pi*t)-.044*t)
            m.beam("steel" if k%2 else "face_steel",link(k/7),link((k+1)/7),.014)
    m.block("dark",(0,-.148,.273),(.136,.028,.092),bevel=.009)
    m.sign("zinc","NY",(0,-.166,.273),.054)


def signal_head(m,x,z,lit):
    # Three independent back plates, visors and rubber-set lenses. The amber
    # unit is either dark or on the same failing circuit as the old lamps.
    m.block("old_paint",(x,0,z),(.397,.247,1.107),bevel=.033)
    for i,mat in enumerate(("oxblood","fault_amber" if lit else "yellow","jade")):
        h=z+.354*(1-i)
        m.block("yellow",(x,-.133,h),(.364,.056,.342),bevel=.017)
        m.tube("ink",(x,-.146,h),(x,-.198,h),.15,16)
        m.tube(mat,(x,-.186,h),(x,-.201,h),.118,16)
        arc=[-.19+3.52*k/10 for k in range(11)]
        vs=[(x+.146*cos(a),-.192-t*(.093+.124*sin(a)),h+.146*sin(a)) for t in (0,1) for a in arc]
        m.surface("dark",vs,[(k,k+1,k+12,k+11) for k in range(10)])
        m.surface("old_paint",[(p+.004*cos(a),q,r+.004*sin(a)) for (p,q,r),a in zip(vs,arc*2)],
                  [(k,k+11,k+12,k+1) for k in range(10)])
        m.block("face_steel",(x+.203,-.09,h),(.028,.072,.11))
        m.block("face_steel",(x-.198,.071,h),(.036,.084,.105))


def signals(city):
    for lit in (True,False):
        m=city.model("SignalAmber" if lit else "SignalDark")
        m.block("concrete_dark",(0,0,.036),(.477,.477,.126),bevel=.035)
        m.block("face_steel",(0,0,.108),(.416,.416,.055))
        for x in (-.162,.162):
            for y in (-.162,.162):
                m.tube("steel",(x,y,.123),(x,y,.17),.027,6)
        turned(m,"face_zinc",[(.133,.193),(.18,.188),(.259,.156),(.727,.156),(.816,.123),
                              (.864,.117),(5.859,.077),(5.983,.073)],8)
        m.block("steel",(0,-.141,.478),(.182,.045,.332),bevel=.012)
        m.block("face_zinc",(0,-.172,.478),(.149,.023,.286))
        m.tube("zinc",(0,0,5.98),(0,0,6.053),.093)
        for z in (1.08,1.31,2.042,2.66,3.7,4.35,5.37,5.68,5.855):
            m.tube("steel",(0,0,z),(0,0,z+.061),.136 if z<2 else .114)
        # Straight octagonal arm with lower diagonal stiffener and cable.
        m.tube("face_zinc",(.097,0,5.68),(-4.65,0,5.817),.083)
        m.tube("face_steel",(-.03,0,5.4),(-2.91,0,5.75),.039)
        m.tube("rubber",(-.03,0,5.91),(-2.02,0,5.887),.018,6)
        m.tube("rubber",(-2.02,0,5.887),(-4.394,0,5.98),.018,6)
        for x in (-1.23,-2.9,-4.15,-4.4):
            m.block("steel",(x,0,5.68-.03*x),(.091,.218,.213))
        m.tube("yellow",(-4.29,0,5.85),(-4.29,0,5.397),.059)
        signal_head(m,-4.29,4.916,lit)
        # Cast pedestrian signal and short projecting visor. The hand is
        # built up from individual angled strokes, never a picture plane.
        m.block("steel",(-.231,0,2.418),(.457,.106,.054))
        m.block("old_paint",(-.41,0,2.423),(.564,.285,.58),bevel=.025)
        m.block("ink",(-.41,-.148,2.423),(.515,.035,.523),bevel=.014)
        m.block("dark",(-.41,-.23,2.694),(.556,.213,.039))
        for side in (-1,1):
            m.block("dark",(-.41+.259*side,-.225,2.44),(.022,.177,.487))
        colour="signal" if lit else "grease"
        m.block(colour,(-.411,-.169,2.377),(.163,.014,.145),bevel=.006)
        for k,h in enumerate((.107,.15,.132,.086)):
            m.block(colour,(-.476+k*.043,-.17,2.446+h/2),(.028,.014,h),bevel=.005)
        m.beam(colour,(-.483,-.17,2.353),(-.567,-.17,2.47),.034,.022)
        m.block("old_paint",(0,-.143,1.216),(.213,.122,.356),bevel=.02)
        m.block("ink",(0,-.211,1.216),(.189,.019,.322))
        m.sign("white","PUSH",(0,-.222,1.311),.047)
        m.tube("face_zinc",(0,-.201,1.164),(0,-.253,1.164),.061,10)
    m=city.model("SignalControl")
    m.block("concrete_dark",(0,0,.054),(.708,.483,.146),bevel=.024)
    m.block("face_zinc",(0,0,.82),(.63,.387,1.408),bevel=.019)
    m.block("steel",(0,-.201,.82),(.585,.038,1.294))
    m.block("face_zinc",(0,-.224,.82),(.567,.023,1.272))
    for z in (.318,1.297):
        for i in range(4):
            m.block("dark",(0,-.242,z+.029*i),(.415,.029,.016),(-17,0,0))
    m.block("yellow",(0,-.24,1.082),(.341,.016,.112))
    m.sign("ink","CAUTION",(0,-.252,1.081),.051)
    m.tube("dark",(.206,-.252,.71),(.206,-.252,.86),.017)


def safety(city):
    m=city.model("TactilePlate")
    m.block("rust",(0,0,.005),(1.394,.549,.016),bevel=.005)
    warning_tiles(m,lambda x,y,z: (x,y,z+.015),1.34,.493,(.085,.090))

    m=city.model("StopBlade")
    m.block("face_steel",(0,0,.026),(.213,.213,.069))
    m.block("face_zinc",(0,0,1.349),(.079,.044,2.685))
    for k in range(13):
        m.block("dark",(0,-.025,.195+k*.136),(.024,.008,.023))
    for d,r,c in ((-.032,.426,"face_steel"),(-.046,.409,"white"),(-.061,.38,"oxblood")):
        m.tube(c,(0,d+.012,2.436),(0,d,2.436),r,8)
    m.sign("enamel","STOP",(0,-.066,2.432),.185)
    m.block("oxblood",(0,-.047,1.887),(.539,.038,.175))
    m.sign("paper","ALL WAY",(0,-.07,1.885),.076)
    for h in (2.18,2.68):
        m.tube("zinc",(0,-.058,h),(0,-.078,h),.018,6)

    m=city.model("LineStop")
    m.strip("spall_paper",(-.493,0,0),(.5,0,0),.265)
    m=city.model("LaneArrow")
    m.surface("spall_paper",[(-.099,-1.66,0),(.099,-1.66,0),(.099,.69,0),
                          (.39,.46,0),(0,1.68,0),(-.39,.46,0),(-.099,.69,0)],
                         [(0,1,2,6),(2,3,4),(2,4,6),(6,4,5)])


def blade(city,label):
    name="Sign_"+label.replace(" ","_")
    if name not in city.models:
        m=city.model(name)
        w=max(.96,.172*len(label)+.34)
        m.block("face_steel",(0,-.133,3.941),(w,.076,.433),bevel=.022)
        for sign,y,face in ((-1,-.179,"front"),(1,-.082,"back")):
            m.block("enamel",(0,y,3.941),(w-.025,.016,.419))
            m.block("jade",(0,y+sign*.014,3.941),(w-.067,.016,.371))
            m.sign("white",label,(0,y+sign*.03,3.945),.193,face)
        for x in (-w/2+.078,w/2-.078):
            m.tube("steel",(x,-.202,3.932),(x,-.221,3.932),.018,6)
    return name


class Clearance:
    """2D exclusion zones for upright fittings. Reserve doorways, the full
    length of each access ramp, old poles, wrecks and other new hardware."""
    def __init__(self):
        self.cells=defaultdict(list)
        ny_clearance.routes(self)
        for a,b in zip(plan.BROADWAY,plan.BROADWAY[1:]):
            self.reserve_path(plan.metres(a),plan.metres(b),7.02)
        for a,b in lanes.links():
            line=lanes.line(a,b)
            if len(line)==2:
                for side in (-1,1):
                    self.mark(point(line,10,side*4.8)[0],.81)
            else:
                for side in (-1,1):
                    self.mark(point(line,.48*ny_curve.length(line),side*lanes.width(a,b))[0],.69)

    def route(self,category,name,points):
        # Reserve even the alternate walks across the curb, so a player
        # sidestepping an old column does not pass through a new hydrant.
        if category in ("streets","bridges","tunnels","approach","avenues"):
            return
        width={"entrances":1.4,"platforms":2.06}.get(category,.57)
        for a,b in zip(points,points[1:]):
            self.reserve_path(a,b,width)

    def mark(self,p,r):
        x,y=p[:2]
        for i in range(floor((x-r)/5),floor((x+r)/5)+1):
            for j in range(floor((y-r)/5),floor((y+r)/5)+1):
                self.cells[i,j].append((x,y,r))

    def reserve_path(self,a,b,r):
        n=max(1,round(dist(a[:2],b[:2])/.96))
        for k in range(n+1):
            self.mark(tuple(u+(v-u)*k/n for u,v in zip(a,b)),r)

    def open(self,p,r):
        x,y=p[:2]
        for i in range(floor((x-r)/5),floor((x+r)/5)+1):
            for j in range(floor((y-r)/5),floor((y+r)/5)+1):
                for a,b,u in self.cells.get((i,j),()):
                    if hypot(a-x,b-y)<r+u:
                        return False
        return True


def point(path,s,t):
    x,y,tx,ty=ny_curve.frame(path,s)
    return (x-t*ty,y+t*tx),degrees(atan2(ty,tx))


def label_at(i,j,borough):
    if borough in ("Downtown","Midtown","Harlem"):
        return {2:"7 AV",4:"5 AV",5:"MADISON AV",6:"PARK AV",7:"2 AV"}.get(i,"MANHATTAN")
    if borough=="Queens":
        return {15:"QUEENSBORO",19:"WOODSIDE",24:"FOREST HLS",27:"JAMAICA"}.get(i,"QUEENS")
    if borough=="Bronx":
        return "FORDHAM" if j>=37 else "BRONX"
    if i==14:
        return "SOUTH YARD" if j< -9 else "KINGS HWY" if j< -5 else "PROSPECT PK" if j<0 else "ATLANTIC AV"
    return {3:"HIGH ST",9:"BEDFORD AV",2:"ATLANTIC AV"}.get(j,"BROOKLYN")


def crossroads(city,clear):
    import ny_housing
    homes=ny_housing.inventory()[0]
    cells,parcels,edges=plan.network()
    arms=defaultdict(list)
    for a,b in edges:
        for p,q in ((a,b),(b,a)):
            arms[p].append(q)
    low=set()
    for key,path in ny_transit.LINES.items():
        if ny_transit.HEIGHTS[key]>8:
            continue
        for (x,y),(u,v) in zip(path,path[1:]):
            n=abs(x-u)+abs(y-v)
            low.update((x+k*(u-x)//n,y+k*(v-y)//n) for k in range(n+1))
    for (i,j),neighbours in sorted(arms.items()):
        if len(neighbours)<3 or (11<=i<=14 and -12<=j<=-8):
            continue
        base=(i,j)
        axis=i in (2,5,6,14,20,24)
        across=j in (-6,3,5,9,15,17,21,35)
        x,y=lanes.node(base)
        if (x,y)!=plan.metres(base):
            continue
        r=Random(673+i*6571+j*179)
        # Broken signals remain dark in pairs. Use low signs instead where
        # the elevated tracks, low structures or an access ramp cross a mast.
        lit=r.random()<.24
        signal=(axis or across) and len(neighbours)==4 and base not in low and (
            (axis and across) or r.random()<.46 or (i,j) in ((14,-13),(15,-12),(14,-7)))
        precinct=cells.get(base,cells.get((i-1,j-1)))
        if not precinct:
            continue
        if signal:
            sign=1 if axis else -1
            mounts=[((x+sign*t*5.93,y+t*5.93),yaw+(0 if sign>0 else 90))
                    for t,yaw in ((1,0),(-1,180))]
            if all(clear.open(p,.7) for p,angle in mounts):
                for k,(p,angle) in enumerate(mounts):
                    clear.mark(p,.784)
                    pos=(*p,.1)
                    city.place("SignalAmber" if lit else "SignalDark",pos,angle,reach=119)
                    city.place(blade(city,label_at(i,j,precinct)),pos,angle,reach=88)
                    if k==1 and r.random()<.31:
                        q=(p[0]-.11*sign,p[1]-1.544)
                        if clear.open(q,.65):
                            city.place("SignalControl",(*q,.105),angle,reach=46)
                            clear.mark(q,.57)
        elif (axis or across) and len(neighbours)==4 and r.random()<.225:
            for t in (1,-1):
                p=(x+t*6.06,y-t*6.08)
                if clear.open(p,.61):
                    clear.mark(p,.66)
                    city.place("StopBlade",(*p,.105),0 if t>0 else 180,reach=66)
        for q in neighbours:
            if not (axis if q[0]==i else across):
                continue
            path=lanes.line(base,q)
            if len(path)>2:
                continue
            # Existing crosswalks are centred 6.91 or 7.12 metres from the
            # actual junction. Keep all the extra paint on the approach lane.
            s=6.91 if q>base else 7.12
            if signal or r.random()<.41:
                p,yaw=point(path,s+1.363,2.31)
                city.place("LineStop",(*p,.005),yaw+90,(3.997,1,1),reach=71)
                if signal and r.random()<.58:
                    p,yaw=point(path,s+6.3,2.14)
                    city.place("LaneArrow",(*p,.005),yaw+90,reach=66)
            if not signal:
                continue
            for t in (-1,1):
                p,yaw=point(path,s+.62,t*5.54)
                lot=(floor(p[0]/plan.DX),floor(p[1]/plan.DY))
                if lot in homes and clear.open(p,.79):
                    city.place("TactilePlate",(*p,.108),yaw,reach=31)


def build(city):
    fireplug(city)
    signals(city)
    safety(city)
    clear=Clearance()
    crossroads(city,clear)
    import ny_aprons
    for (a,b),ramps in ny_aprons.landings().items():
        for at in ramps:
            clear.mark(ny_aprons.point(a,b,at,.5),.939)
    for lot,path,corner in frontages():
        if corner or ny_curve.length(path)<19:
            continue
        i,j=lot
        seed=171*i+673*j+int(path[0][0]*31+path[0][1]*7)
        r=Random(seed)
        if r.random()>.246:
            continue
        length=ny_curve.length(path)
        for s in (length-4.11,5.73,length*.34):
            p,yaw=point(path,s,.442)
            if clear.open(p,.862):
                city.place("CityHydrant",(*p,.106),yaw,reach=56)
                clear.mark(p,.96)
                break
    city.curb_clearance=clear

