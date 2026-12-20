"""Street-scale architecture. Independent visual tiles, generated from real parcels.

All units here are metres. Existing district geometry owns traversal and collision.
Each texture rectangle is in source pixels, measured down from the top-left.
"""
from math import cos, floor, hypot, sin, tau
from random import Random

import lost_city
import ny_access
import ny_commercial
import ny_glazing
import ny_northstreet
import ny_plan


TILE = 288
HALLS = {"empire","chrysler","wtc","flatiron","times"}


def tile(x,y):
    i,j = floor(x/TILE),floor(y/TILE)
    return f"NY_Fit_{i:02}_{j+3:02}",ny_plan.world((i+.5)*TILE,(j+.5)*TILE)


def district(s,x,y):
    name,pivot = tile(x,y)
    s.pivot(name,pivot)
    return lost_city.District(s,name)


def mapped(d,mat,pts,uv):
    # Store only the non-planar projection overrides. Ordinary materials use
    # the original physical scale in build_station.make_part.
    if hasattr(d.s,"pivots") and hasattr(d.s,"groups"):
        g = d.s.groups[d.group]
        if not hasattr(g,"face_uvs"):
            g.face_uvs = {}
        g.face_uvs[len(g.faces)] = uv
    d.surface(mat,pts,[(0,1,2,3)])


def printed(d,pts,rect,mat="street_print"):
    x,y,w,h=rect
    u,v=(x+4)/2048,1-(y+h-4)/2048
    a,b=(x+w-4)/2048,1-(y+4)/2048
    mapped(d,mat,pts,[(u,v),(a,v),(a,b),(u,b)])


class _Elevation:
    def __init__(self,a,b):
        self.x,self.y=a
        dx,dy=b[0]-self.x,b[1]-self.y
        self.w=hypot(dx,dy)
        self.c,self.s=dx/self.w,dy/self.w

    def at(self,u,z,out):
        return (self.x+u*self.c+out*self.s,self.y+u*self.s-out*self.c,z)

    def rect(self,l,r,b,t,out):
        return [self.at(u,z,out) for u,z in ((l,b),(r,b),(r,t),(l,t))]


def _brick(d,wall,pts,width,height,u=0,v=0):
    # Eight stretchers and 32 courses per texture. Keep mortar joints at
    # the same height across returns, relief piers and patched party walls.
    tone = "kiln" if wall in ("rust","oxblood","shale","wood") else "limewash"
    if pts[0][2]<3 and min(width,height)>.18:
        ny_glazing.brickwork(d,pts,tone=="limewash")
    mapped(d,tone,pts,[((u+i)/1.76,(v+j)/2.4) for i,j in
                       ((0,0),(width,0),(width,height),(0,height))])


def _condenser(d,e,x,z,r):
    # Suspended split-system cooler with weathered louvers, fan cage,
    # compressor placard, triangular wall brackets and torn coolant line.
    def pt(u,h,v):
        return e.at(x+u,z+h,v)
    d.surface("painted" if r.random()<.48 else "steel",
              [pt(a,b,q) for q in (.11,.87) for a,b in
               ((-.96,-.57),(.96,-.57),(.96,.57),(-.96,.57))],
              [(4,5,6,7),(0,1,5,4),(7,6,2,3),(0,4,7,3),(1,2,6,5)])
    printed(d,e.rect(x+.28,x+.88,z-.49,z+.50,.879),(1600,1424,448,480))
    rim=[pt(-.31+.47*cos(i*tau/12),.47*sin(i*tau/12),.89) for i in range(12)]
    d.surface("rubber",rim,[tuple(range(12))])
    for i in range(6):
        a=i*tau/6
        verts=[pt(-.31+t*cos(a+off),t*sin(a+off),.904)
               for t,off in ((.08,0),(.44,.16),(.36,.85),(.11,.77))]
        d.surface("zinc",verts,[(0,1,2,3)])
    for q in (-.28,-.1,.1,.28):
        d.surface("steel",e.rect(x-.31+q,x-.28+q,z-.46,z+.46,.91),[(0,1,2,3)])
    for a in (-.74,.74):
        d.surface("rust",[pt(a,-.56,.13),pt(a,-.56,.81),pt(a,-.65,.81),pt(a,-1.15,.13)],
                  [(0,1,2,3),(3,2,1,0)])
    d.beam("rubber",pt(.84,-.31,.56),pt(1.32,-.67,.39),.071)
    d.beam("rubber",pt(1.32,-.67,.39),pt(1.26,-1.21,-.04),.071)


def _balcony(d,e,x,z,r):
    w=min(2.28,e.w*.19)
    for h,mat,out in ((0,"steel",1.28),(1.02,"rust",1.25),(.54,"steel",1.25)):
        d.surface(mat,e.rect(x-w,x+w,z+h-.08,z+h+.038,out),[(0,1,2,3)])
    pts=[e.at(x+u,z,v) for u,v in ((-w,.06),(-w,1.28),(w,1.28),(w,.06))]
    d.surface("dark",pts,[(0,1,2,3),(3,2,1,0)])
    for i in range(13):
        u=x-w+i*w/6
        lean = .25 if r.random()<.1 else 0
        pts = [e.at(u+t,z+h,1.24) for t,h in ((0,0),(.047,0),(.047+lean,1.02),(lean,1.02))]
        d.surface("rust",pts,[(0,1,2,3),(3,2,1,0)])
    for s in (-1,1):
        u=x+s*w
        d.beam("rust",e.at(u,z-.95,.08),e.at(u,z,1.22),.088)
        d.beam("steel",e.at(u,z+1,.07),e.at(u,z+1,1.28),.061)
    if r.random()<.64:
        # Torn curtain hanging over a rail, with alternating folds.
        pts=[]
        start=x+r.uniform(-w+.08,w-1.59)
        for j in range(9):
            u=start+.18*j
            pts += [e.at(u,z+h,v) for h,v in ((1.02,1.32),(.35,1.34+.096*(j%2)),
                                                (r.uniform(-.61,-.19),1.35+.12*(j%2)))]
        faces=[(i,i+1,i+4,i+3) for i in range(23) if i%3<2]
        d.surface(r.choice(("canvas","olive","oxblood")),pts,faces+[f[::-1] for f in faces])


class Survey(ny_access._Surveyor):
    """Replay parcel choices without baking any duplicate district surfaces."""
    def _detail(self,x,y):
        # Choose the tile from the actual facade position. The fitting itself
        # is still authored in the original frame and rotates about the home.
        if not self.yaw:
            return district(self.s,x,y)
        u,v,_ = self.point((x,y,0))
        d = district(self.s,u,v)
        d.orient(*self.center,self.yaw)
        return d

    def ruin_tile(self,x,y):
        return self._detail(x,y)

    def residential_tile(self,x,y):
        return self._detail(x,y)

    def rooftop_tank(self,x,y,z):
        ny_commercial.tank(self._detail(x,y),x,y,z)

    def office(self,area,x,y,w,h,base,u,v,a,b,z,floors,collapse):
        ny_commercial.office(self._detail(x,y),area,x,y,w,h,base,u,v,a,b,z,floors,collapse)

    def masonry(self,a,b,base,roof,wall,pitch,side,residential):
        e = _Elevation(a,b)
        low=max(base,3.18)
        if roof-low<.25:
            return
        d = self._detail(*a)
        # The replacement skin lies between the wall and the window strips.
        # Preserve raw structural concrete on office towers and their spines.
        if residential or (base in (0,3.6,3.85) and pitch<3.55):
            offset=(a[0]*.37+a[1]*.79)%1.76
            _brick(d,wall,e.rect(.002,e.w-.002,low,roof,.014),e.w,roof-low,offset,low)
            bays=max(1,round(e.w/4.6)) if residential else 4
            for i in range(1,bays):
                l,rgt=(i-.14)*e.w/bays,(i+.14)*e.w/bays
                _brick(d,wall,e.rect(l,rgt,low,roof,.113),rgt-l,roof-low,offset+l,low)
                if low<18:
                    ny_glazing.brickwork(d,e.rect(l,rgt,low,min(roof,18),.113),
                                         wall not in ("rust","oxblood","shale","wood"))
            if low<18:
                for i in range(min(6,round((roof-base)/pitch))):
                    z=base+i*pitch
                    for bottom,top in ((z,z+.2*pitch),(z+.80*pitch,z+pitch)):
                        if top>low+.15:
                            ny_glazing.brickwork(d,e.rect(0,e.w,max(bottom,low),top,.014),
                                                 wall not in ("rust","oxblood","shale","wood"))
        if base>4.1 or e.w<7:
            return
        for h,mat,k in ((low+.035,"concrete_dark",.15),(roof-.15,"grease",.13)):
            if h+.12<roof:
                d.surface(mat,e.rect(0,e.w,h,h+.11,k),[(0,1,2,3)])
        r=Random(round(a[0]*97+a[1]*47+side*349))
        # Outside the farm circuit retain street silhouettes, but leave
        # back courts without another row of fans and projecting balconies.
        if roof-low>2.95 and e.w>8 and (side==0 or ny_northstreet.local(self.lot)):
            if r.random()<(.58 if side==0 else .28):
                _condenser(d,e,e.w*r.choice((.21,.78)),low+1.6,r)
            if base==3.6 and r.random()<(.43 if side==0 else .19):
                u=e.w*r.uniform(.36,.64)
                for i in range(min(3,round((roof-base)/pitch))):
                    _balcony(d,e,u,base+.28+pitch*i,r)

    def window_row(self,a,b,z,pitch,bays,piers,side):
        e = _Elevation(a,b)
        d = self._detail(*a)
        r=Random(round(z*138+a[0]*19+a[1]*313))
        lo,hi=z+pitch*.206,z+pitch*.794
        # Match the existing masonry piers. A jamb hides the 1 cm overlap
        # at either end, leaving a complete frame visible within each bay.
        spans = bays if piers else 1
        for i in range(spans):
            l=(i+.14)*e.w/spans-.01 if i else .065*e.w
            end=(i+.86)*e.w/spans+.01 if i+1<spans else .935*e.w
            # The old district's dark recess and interior lights sit behind
            # individually framed, breakable panes. No window art on the wall.
            count=max(1,round((end-l)/1.38))
            # Two operating sashes in tall openings. The upper half and the
            # lower half have separate seals and can break independently.
            style = r.randrange(8)
            rows = 2 if hi-lo>1.62 and (pitch<3.55 or style in (1,4,6)) else 1
            ny_glazing.window(d,e.rect(l,end,lo,hi,.147),count,rows,32|style)
            if side==0 and z<(14 if ny_northstreet.local(self.lot) else 7) and end-l>1:
                # Returned jambs and a splayed header. Leave the glass,
                # surviving light panels and the fractured opening visible.
                for u,sign in ((l,1),(end,-1)):
                    pts=[e.at(u+du*sign,h,v) for h in (lo,hi) for du,v in
                         ((-.065,.105),(-.065,.19),(.043,.19),(.043,.067))]
                    faces=[(j,j+1,j+5,j+4) for j in range(3)]
                    d.surface("steel",pts,faces if sign>0 else [f[::-1] for f in faces])
                pts=[e.at(u,height,out) for u,height,out in
                     ((l-.09,hi,.203),(end+.09,hi,.203),(end+.19,hi+.19,.203),
                      (l-.19,hi+.19,.203),(l-.09,hi,.017),(end+.09,hi,.017))]
                d.surface("concrete" if pitch<3.5 else "zinc",pts,[(0,1,2,3),(4,5,1,0)])
        if z<17 and (side==0 or ny_northstreet.local(self.lot)):
            # Deep projecting sill and continuous drip edge.
            l,rgt=.058*e.w,.942*e.w
            d.surface("concrete_dark",e.rect(l,rgt,lo-.117,lo+.02,.239),[(0,1,2,3)])
            pts=[e.at(u,lo+.02,v) for u,v in ((l,0),(l,.24),(rgt,.24),(rgt,0))]
            d.surface("zinc",pts,[(0,1,2,3),(3,2,1,0)])

    def shopfront(self,kind,style,x,y,w,h,z,blown,old_sign,wall):
        d = self._detail(x,y)
        nearby = ny_northstreet.local(self.lot)
        _shop(d,kind,style,x,y,w,h,z,blown,old_sign,wall,nearby)
        if nearby or kind in ("tenement","tower"):
            ny_commercial.frontage(d,kind,style,x,y,w,h,z,blown)
        if nearby:
            ny_northstreet.shop(d,self.lot,kind,style,x,y-h/2,w,blown)
        return d


def _shop(d,kind,style,x,y,w,h,z,blown,old_sign,wall,nearby):
    front=y-h/2
    e=_Elevation((x,front),(x+1,front))
    r=Random(round(x*7319+y*77))
    a=w/2
    pier=min(a*.3,2.45)
    house=kind=="house"
    def plate(mat,u,v,t,l,h):
        d.surface(mat,e.rect(u-l/2,u+l/2,t-h/2,t+h/2,v),[(0,1,2,3)])
    def box(mat,u,v,t,l,b,h):
        d.block(mat,(x+u,front-v,t),(l,b,h))
    def face(u,v,t,l,h,rect,mat="street_print"):
        printed(d,e.rect(u-l/2,u+l/2,t-h/2,t+h/2,v),rect,mat)
    if kind!="tenement" and not house:
        # Existing offset signs have brackets of their own. A shop with no
        # surviving board gets a stamped fascia centered on the doorway.
        u,b,t,l=(old_sign-x,1.655,3.13,4.31) if old_sign else (0,1.546,3.24,5.64)
        if old_sign is None:
            box("dark",u,b-.098,t,l+.16,.164,.842)
        if style<10:
            face(u,b,t,l,.745,(style%2*1024,style//2*144,1024,144))
        else:
            ny_northstreet.sign(d,style,x+u,front-b,t,l)
        for s in (-1,1):
            plate("brass",u,b+.014,t+.396*s,l+.14,.042)
            k=u+s*l*.421
            d.beam("steel",(x+k,front-.03,3.94),(x+k,front-b+.12,t+.17),.065)
        # An articulated picture light, directed down the sign.
        if not old_sign and nearby:
            for k in (-1.68,1.68):
                d.beam("rust",(x+k,front-1.46,3.58),(x+k,front-1.97,3.78),.058)
                box("ink",k,1.97,3.75,.64,.23,.122)
                plate("warm" if k>0 or style%3 else "zinc",k,2.089,3.709,.54,.034)
    # Split hardware and a deep sliding-door track. Never narrow the
    # original portal. The roller mechanism sits clear of head height.
    for s in (-1,1):
        u=s*1.44
        plate("zinc",u,.207,1.51,.062,2.07)
        for k in ((.66,1.9,2.34) if nearby else ()):
            plate("steel",u,.216,k,.217,.132)
            for i in (-1,1):
                plate("brass",u+i*.072,.229,k,.027,.044)
        box("rust",1.659*s,.126,1.48,.094,.18,2.4)
        # Stacked horizontal reveals, brick infill and fractured base trim.
        l,t=sorted((s*1.78,s*(a-pier+.02)))
        if t-l>.18:
            _brick(d,wall,e.rect(l,t,.148,.81,.046),t-l,.662)
            plate("grease",(l+t)/2,.079,.264,t-l,.16)
        l,t=sorted((s*(a-pier),s*a))
        _brick(d,wall,e.rect(l,t,.112,2.675,.007),t-l,2.563)
        plate("steel",(l+t)/2,.048,.218,t-l,.22)
        # Unbroken transoms over the surviving half-window.
        if s!=blown:
            span=a-pier-1.74
            if span>1:
                plate("steel",s*(1.74+span/2),.086,2.24,span,.086)
                for k in range(1,max(2,round(span/1.27))):
                    plate("zinc",s*(1.74+span*k/max(2,round(span/1.27))),.095,2.433,.045,.411)
            # Bolts fastening the cross boards.
            for k in (1.66,a-pier-.025):
                for height in (1.28,2.24):
                    plate("rust",s*k,.226,height,.086,.084)
    box("steel",0,.239,2.624,2.75,.19,.095)
    plate("grease",0,.35,2.62,2.57,.035)
    # Service address and call button. Brackets tie the unit to the jamb.
    u=-blown*1.71
    box("dark",u,.238,1.521,.415,.28,.685)
    face(u,.391,1.674,.388,.222,(r.randrange(8)*256,1904,256,144))
    face(u,.393,1.362,.227,.216,(1600,1424,448,480),"sash")
    plate("amber_arc",u,.397,1.505,.081,.034)
    # Fairly large broken emergency notices under the display windows.
    side=blown
    base=side*2.16
    for i in range(2):
        u=base+i*.469*side
        t=.49+i*.052
        v=.09+i*.013
        off=r.uniform(-.074,.074)
        rect=(320*((style+i)%4),1424,320,480)
        pts=[e.at(u+l+q*off,t+q*.265,v+k) for l,q,k in
             ((-.194,-1,.015),(.194,-1,0),(.194,1,0),(-.194,1,0))]
        printed(d,pts,rect)
        plate("canvas",u+off,v+.026,t+.23,.15,.047)
    if pier>1.45:
        u=-blown*(a-pier*.84)
        box("dark",u,.105,1.509,.45,.19,.78)
        face(u,.207,1.51,.415,.706,(1280,1424,320,480))
        d.beam("steel",e.at(u,1.13,.117),e.at(u,.108,.117),.048)
    # Soot-stained roll-up screen and right-angled trims at the lintel.
    for s in (-1,1):
        u=s*2.08
        face(u,.365,2.518,.68,.254,(1600,1664,448,216),"sash")
    if house and style>=10:
        box("wood",0,1.62,3.151,3.96,.14,.794)
        ny_northstreet.sign(d,style,x,front-1.702,3.151,3.82)
    elif house:
        box("wood",0,1.62,3.151,2.43,.14,.649)
        face(0,1.699,3.16,1.063,.55,(r.randrange(8)*256,1904,256,144))
    # Exposed alley plumbing also breaks up the blank rear and side walls.
    for s in (-1,1):
        ex=_Elevation((x+s*a,y-h/2*s),(x+s*a,y+h/2*s))
        for u,v in ((.24,h*.222-.24),(h*.389+.24,h*.611-.24),(h*.778+.24,h-.24)):
            _brick(d,wall,ex.rect(u,v,.115,2.611,.017),v-u,2.496)
        _brick(d,wall,ex.rect(.02,h-.02,.12,1.21,.021),h,1.09)
        if not nearby:
            continue
        for k in (.25,.75):
            u=k*h
            d.surface("steel",ex.rect(u-1.71,u+1.71,1.17,1.31,.109),[(0,1,2,3)])
        u=h*.5+s*.78
        d.beam("rust",ex.at(u,.16,.14),ex.at(u,min(8.46,z),.14),.156)
        d.beam("steel",ex.at(u,2.01,.147),ex.at(u+.89,2.5,.147),.084)
        d.beam("steel",ex.at(u+.89,2.5,.147),ex.at(u+.89,2.5,-.04),.101)
    rear=_Elevation((x+a,y+h/2),(x-a,y+h/2))
    _brick(d,wall,rear.rect(.02,w-.02,.13,1.74,.017),w,1.61)
    if not nearby:
        return
    for i in range(1,round(w/2.55)):
        k=w*i/round(w/2.55)
        d.surface("steel",rear.rect(k-.043,k+.043,1.74,2.66,.059),[(0,1,2,3)])


def build(scene):
    import ny_service_detail
    import ny_landmark_detail
    cells,parcels,_ = ny_plan.network()
    lost_city.buildings(scene,cells,parcels,Survey)
    ny_northstreet.salvage(scene,district)
    for name,points in ny_access.entrances()[0].items():
        kind=name.split()[-1]
        if kind.startswith(("row_","house_","tower_","tenement_")):
            continue
        x,y,z=points[-2]
        module=ny_landmark_detail if kind in HALLS else ny_service_detail
        module.build(district(scene,x,y),kind,x,y,z)
