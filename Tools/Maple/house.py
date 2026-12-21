"""The structure is shared by all camera angles, including the real stairwell."""
from math import atan2, cos, sin, degrees, hypot, pi
from random import Random
from ny_maple import FLOORS, WINDOWS

TRIM="paint#f6edda"
COVE="paint#eee0c7"
SHUTTER="paint#264135"
SLATE="shingle#423c39"


def casing(g,ax,x,y,w,h,z):
    def beam(mat,t,d,v,l,e,k):
        p=(x+t,y+d,v) if ax==0 else (x+d,y+t,v)
        g.box(mat,p,(l,e,k) if ax==0 else (e,l,k),.005)
    for sign in (-1,1):
        beam(TRIM,sign*(w/2+.04),0,z+h/2,.095,.19,h)
    for dy,dz,length,depth,high in [(0,.039,.23,.20,.09),(0,.11,.28,.239,.055),(0,.15,.32,.256,.028)]:
        beam(TRIM,0,dy,z+h+dz,w+length,depth,high)


def wall(g,face):
    side=face in ("left","right")
    sign=1 if face in ("right","rear") else -1
    begin,end=(.12,11.88) if side else (-5,5)
    def pos(t,d,z):
        if side: return (sign*(5+d),t,z)
        return (t,(12 if sign>0 else 0)+sign*d,z)
    def beam(m,t,d,z,w,r,h,b=0,solid=False):
        if min(w,r,h)<.0001:return
        p=pos(t,d,z)
        size=(r,w,h) if side else (w,r,h)
        g.box(m,p,size,b)
        if solid: g.solid(p,size)
    for level,f in enumerate(FLOORS):
        openings=list(WINDOWS[level][face])
        if not level and not side: openings.append((.94,2.36,0))
        openings.sort()
        cursor=begin
        def panel(a,b,lo,hi):
            if hi<=lo or b<=a:return
            beam("plaster",(a+b)/2,-.06,f+(lo+hi)/2,b-a,.12,hi-lo,solid=True)
            # Feather-edged overlapping timber boards with a drip lip.
            for k in range(19):
                low,high=max(lo,k*3.10/19),min(hi,(k+1)*3.10/19)
                if high<=low:continue
                beam("paint",(a+b)/2,.015,f+(low+high)/2,b-a,.033,high-low-.003)
                if low==k*3.10/19:
                    beam("paint#dac9af",(a+b)/2,.035,f+low+.012,b-a,.012,.022,.002)
            if lo==0:
                # At the stair, the upper floor starts at the landing.
                start=max(a,5.14) if face=="right" and level else a
                beam(TRIM,(start+b)/2,-.132,f+.074,b-start,.029,.148)
                beam(COVE,(start+b)/2,-.142,f+.15,b-start,.046,.022,.005)
        for a,b,sill in openings:
            panel(cursor,a,0,3.10)
            panel(a,b,0,sill)
            panel(a,b,2.35,3.10)
            cursor=b
            mid=(a+b)/2
            w=b-a
            height=2.35-sill
            for t in (a-.042,b+.042):
                beam(TRIM,t,-.034,f+sill+height/2,.096,.225,height,.006)
                beam(COVE,t,.08,f+sill+height/2,.075,.03,height,.004)
            for dz,r,l,h in ((.04,.23,.22,.12),(.122,.285,.33,.047)):
                beam(TRIM,mid,-.043,f+2.35+dz,w+l,r,h,.005)
            if not sill:
                beam("oak",mid,-.04,f+.011,w,.264,.022)
                continue
            # A low collision rail closes the aperture to a walking capsule.
            g.solid(pos(mid,-.05,f+sill+.15),( .08,w,.30) if side else (w,.08,.30))
            beam(TRIM,mid,-.048,f+sill-.015,w+.3,.31,.071,.008)
            beam(COVE,mid,.038,f+sill-.088,w+.12,.075,.087)
            for h in (sill+.022,2.328):
                beam(TRIM,mid,-.03,f+h,w,.092,.044)
            cols=6 if w>2 else 3
            for k in range(cols+1):
                thick=.09 if k==3 and cols==6 else .043 if k in (0,cols) else .021
                t=a+.042+k*(w-.084)/cols
                beam(TRIM,t,-.03,f+sill+height/2,thick,.065,height)
            for k in (1,2,3):
                beam(TRIM,mid,-.032,f+sill+.042+k*(height-.084)/4,w,.062,.057 if k==2 else .02)
            if face=="front" and level:
                for s in (-1,1):
                    t=mid+s*(w/2+.395)
                    beam(SHUTTER,t,.057,f+1.51,.55,.07,1.735,.006)
                    for o in (-1,1):beam("iron",t+o*.236,.098,f+1.51,.06,.027,1.74)
                    for k in range(24):
                        beam("paint#374741",t,.104,f+.725+.068*k,.407,.033,.043,.005)
                    for z in (.7,1.5,2.31):
                        beam(SHUTTER,t,.124,f+z,.52,.03,.105)
        panel(cursor,end,0,3.10)
        for z,h,r in ((2.81,.093,.044),(2.849,.033,.095)):
            # The lower-storey cornice stops at the open stairwell.
            spans=((begin,.86),(5.14,end)) if face=="right" and not level else ((begin,end),)
            for a,b in spans:
                beam(TRIM,(a+b)/2,-.12-r/2,f+z,b-a,r,h)
        for t in (begin+.06,end-.06):
            beam(TRIM,t,.05,f+1.55,.139,.06,3.10)


def partition(g,x1,y1,x2,y2,z,doors=()):
    ax=abs(x2-x1)<.001
    start,end=(y1,y2) if ax else (x1,x2)
    def segment(a,b,low,high):
        if b<=a:return
        t=(a+b)/2
        p=(x1,t,z+(low+high)/2) if ax else (t,y1,z+(low+high)/2)
        size=(.12,b-a,high-low) if ax else (b-a,.12,high-low)
        g.box("plaster",p,size)
        g.solid(p,size)
        for h,w,d in ((.07,.15,.14),(.146,.17,.021),(2.8,.17,.123),(2.848,.21,.036)):
            if h<low: continue
            g.box(TRIM,(p[0],p[1],z+h),(w,b-a,d) if ax else (b-a,w,d),.004)
    for a,b in doors:
        segment(start,a,0,2.86)
        segment(a,b,2.34,2.86)
        t=(a+b)/2
        casing(g,ax,x1 if ax else t,t if ax else y1,b-a,2.34,z)
        start=b
    segment(start,end,0,2.86)


def floorboards(g,lo,hi,a,b,z,tile=False):
    rng=Random(637)
    g.box("walnut",((lo+hi)/2,(a+b)/2,z-.017),(hi-lo,b-a,.017))
    n=round((hi-lo)/(.48 if tile else .182))
    w=(hi-lo)/n
    for i in range(n):
        y=a
        while y<b:
            h=min(b-y,.52 if tile else rng.uniform(.52,1.85) if y==a else rng.uniform(1.72,3.14))
            if h>.004:
                m="marble" if tile else "plank#"+rng.choice(("99714f","946c46","895e3b","956742","977250","a17b56","895e3f"))
                g.box(m,(lo+(i+.5)*w,y+h/2,z-.005),(w-.0015,h-.0017,.01))
            y+=h


def stairs(g):
    low,high=FLOORS
    x,y=4.06,1.0
    n=17
    step=(high-low)/n
    run=4.14/n
    for i in range(n):
        h=step*(i+1)
        t=y+run*(i+.5)
        g.box(TRIM,(x,t,low+h/2),(1.64,run,h))
        g.box("oak",(x,t-.015,low+h-.021),(1.647,run+.033,.042),.006)
        g.solid((x,t,low+h/2),(1.64,run,h))
        # Turned spindles under a continuous hardwood handrail.
        for j in (0,1):
            u=t+run*(j-.5)/2
            base=low+h
            z=base+.434+.5*(u-t)*step/run
            for level,r1,r2,length in ((0,.029,.029,.17),(.17,.034,.018,.192),(.362,.018,.034,.105),(.467,.034,.02,z*2-2*base-.467)):
                g.rod(TRIM,(3.315,u,base+level),(3.315,u,base+level+length),r1,r2,8)
        if i in (0,n-1):
            g.box(TRIM,(3.315,t,low+h+.47),(.147,.147,.94),.008)
            g.box("walnut",(3.315,t,low+h+.96),(.192,.192,.067),.009)
            g.ell("oak",(3.315,t,low+h+1.04),(.064,.064,.07))
    g.rod("walnut",(3.315,y,low+.96),(3.315,5.14,high+.96),.061,n=12)
    for i in range(n):
        g.solid((3.315,y+run*(i+.5),low+(i+1)*step+.42),(.08,run,.84))


def shell(g):
    for face in WINDOWS[0]:wall(g,face)
    z,u=FLOORS
    for x,y,w,d,h,depth in ((0,6,10,12,z,.53),(-.88,6,8.24,12,u,.24),
                            (4.12,.43,1.76,.86,u,.24),(4.12,8.57,1.76,6.86,u,.24),(0,6,10,12,u+3.1,.24)):
        g.box("stone" if h==z else "ivory",(x,y,h-depth/2-.004),(w,d,depth-.008))
        g.solid((x,y,h-depth/2),(w,d,depth))
    floorboards(g,-4.89,4.89,.115,11.885,z)
    floorboards(g,-4.89,3.24,.115,5.14,u)
    floorboards(g,3.24,4.89,.115,.86,u)
    floorboards(g,-4.89,4.89,5.14,6.73,u)
    floorboards(g,-4.89,1.67,6.73,11.885,u)
    floorboards(g,1.67,4.89,6.73,11.885,u,True)
    partition(g,-4.88,5.11,3.24,5.11,z,[(-1.65,.25),(.8,2.69)])
    partition(g,-4.88,5.11,3.24,5.11,u,[(-1.32,-.1),(1.7,2.94)])
    partition(g,.41,.12,.41,5.05,u)
    partition(g,3.29,.12,3.29,5.05,u)
    partition(g,-4.88,6.67,4.88,6.67,u,[(-2.53,-1.31),(-.18,1.05),(2.77,3.99)])
    partition(g,-.79,6.73,-.79,11.88,u)
    partition(g,1.66,6.73,1.66,11.88,u)
    stairs(g)
    gallery(g)
    # Double-depth return at the entry. Doors are hung open, with brass pulls.
    for front in (True,False):
        y=0 if front else 12
        direction=1 if front else -1
        x=.975
        leaf=SHUTTER if front else TRIM
        for a,b in ((.038,1.389),(1.339,1.389),(.686,.124)):
            if a==.686 and not front:continue
            if a==.686:
                g.box(leaf,(x,y+direction*a,z+.837),(.075,1.29,1.67))
                for p in (.39,.974):
                    for h in (.48,1.21):
                        g.box("paint#32423b",(x+.049,y+direction*p,z+h),(.033,.46,.63),.012)
                        g.box("paint#243934",(x-.049,y+direction*p,z+h),(.033,.46,.63),.012)
            else:g.box(leaf,(x,y+direction*a,z+1.157),(.08,.12,2.314))
        for h in ([1.68,1.98,2.26] if front else [.1,.52,.96,1.4,1.84,2.26]):
            g.box(leaf,(x,y+direction*.692,z+h),(.081,1.34,.075))
        for t in (.49,.91):
            g.box(leaf,(x,y+direction*t,z+(1.98 if front else 1.15)),(.056,.038,.6 if front else 2.2))
        g.box("glass",(x,y+direction*.692,z+(1.98 if front else 1.15)),(.012,1.245,.6 if front else 2.2))
        g.solid((x,y+direction*.692,z+1.15),(.075,1.36,2.3))
        g.rod("brass",(x-.1,y+direction*1.24,z+.97),(x+.1,y+direction*1.24,z+.97),.029)
        for s in (-1,1):g.ell("brass",(x+s*.1,y+direction*1.24,z+.97),(.049,.049,.049))

def roof(g):
    rng=Random(4881)
    def rake(x,y,z,half,rise,length,along_x=False,ends=True):
        """Two built-up eaves and a ridge with staggered individual shingle courses."""
        angle=degrees(atan2(rise,half))
        span=hypot(half,rise)
        def p(u,v,h):
            return (x+v,y+u,z+h) if along_x else (x+u,y+v,z+h)
        def block(m,u,v,h,w,d,t,rot=0):
            g.box(m,p(u,v,h),(d,w,t) if along_x else (w,d,t),rot=(rot,0,0) if along_x else (0,-rot,0))
        block(SLATE,0,length/2,rise+.12,.24,length+.11,.105)
        for s in (-1,1):
            block(SLATE,s*half/2,length/2,rise/2,span,length,.153,-s*angle)
            block("walnut",s*half,length/2,-.035,.155,length+.06,.216)
            block(TRIM,s*half,length/2,-.06,.167,length+.066,.177)
            block("stone",s*(half+.075),length/2,.014,.096,length+.098,.074)
            n=round(span/.177)
            palette=["shingle#534f4d","shingle#635b55","shingle#534c49","shingle#625850","shingle#514a45"]
            for i in range(n):
                t=(i+.5)/n
                v=0
                while v<length-.001:
                    d=min(length-v,rng.uniform(.33,.67))
                    if d>.01:
                        block(rng.choice(palette),s*(half*(1-t)+.036),v+d/2,rise*t+.098,
                              span/n-.006,d-.007,.037,-s*angle)
                    v+=d
            for v in (-.054,length+.054) if ends else (-.054,):
                block(TRIM,s*half/2,v,rise/2-.046,span+.21,.149,.24,-s*angle)
                block(COVE,s*half/2,v-.061 if v<0 else v+.061,rise/2+.027,span+.22,.079,.105,-s*angle)
                block(SLATE,s*half/2,v,rise/2+.111,span+.22,.208,.062,-s*angle)
    rake(-5.4,6,6.55,6.41,2.69,10.8,True)
    # Siding on the gable ends and the projecting double window bay.
    for s in (-1,1):
        for i in range(16):
            width=12*(1-i/16)
            g.box("paint",(s*4.935,6,6.68+.083+i*.158),(.16,width,.156))
    rake(-2.245,-.66,6.58,3.04,2.395,6.55,ends=False)
    for i in range(15):
        w=5.65*(1-i/15)
        g.box("paint",(-2.245,-.227,6.615+i*.156),(w,.554,.154))
    for x in (-4.962,.472):
        g.box(TRIM,(x,-.162,4.98),(.2,.419,3.21))
    for x in (-2.524,-1.966):g.box(TRIM,(x,-.528,7.585),(.057,.096,.73))
    for i in range(10):g.box("stone",(-2.245,-.555,7.28+.066*i),(.514,.056,.049),rot=(22,0,0))
    for s in (-1,1):g.box(TRIM,(-2.245,-.571,7.58+s*.36),(.64,.13,.068))
    # Lean-to roofs over the bay and back entry.
    for scale,x,y,w,h,d in ((1,-2.52,-.46,5.47,3.265,1.19),(-1,1.65,12.7,3.46,3.195,1.79)):
        angle=scale*22
        g.box(SLATE,(x,y,h),(w,d,.138),rot=(angle,0,0))
        g.box(TRIM,(x,y-scale*d*.463,h-d*.192),(w+.082,.13,.17))
        for i in range(7):
            for k in range(11):
                v=d*((i+.5)/7-.5)
                g.box(rng.choice(("shingle","shingle#48423d","shingle#534c4a")),
                      (x+w*((k+.5)/11-.5),y+.925*v,h+.084+.375*scale*v),(w/11-.008,d/7-.006,.04),rot=(angle,0,0))
    # Masonry stack with individual corner returns and cap flashing.
    g.box("stone",(4.12,5.62,8.61),(.79,.757,2.07))
    for i in range(14):
        for j in range(3):
            for s in (-1,1):
                m=rng.choice(("paint#96513b","paint#844735","paint#6b392c","paint#91553d"))
                g.box(m,(4.12+.28*(j-1),5.62+s*.384,8.14+i*.116),(.268,.042,.105))
                g.box(m,(4.12+s*.4,5.62+.25*(j-1),8.14+i*.116),(.04,.236,.105))
    for z,w,h,mat in ((9.695,.98,.12,"stone"),(9.824,.62,.18,"iron"),(9.94,.738,.066,"black")):
        g.box(mat,(4.12,5.62,z),(w,w,h),.012)
    # Portico pediment and structural returns.
    rake(2.043,-2.42,3.057,2.399,1.08,2.59,ends=False)
    for i in range(7):
        g.box("paint",(2.04,-2.157,3.027+i*.146),(4.52*(1-i/7),.221,.144))
    g.box(TRIM,(2.04,-1.159,2.949),(4.34,2.298,.138))
    g.box(COVE,(2.04,-2.181,2.858),(4.312,.249,.206),.007)
    for x in (.235,3.834):
        g.solid((x,-1.84,1.61),(.505,.505,2.287))
        for i in range(6):
            for j in (-1,1):
                g.box("stone#"+rng.choice(("ac9272","947e66","c4ab8c","bca58b")),
                      (x+.132*j,-1.84,.558+i*.125),(.256,.516,.119),.008)
        for z,w,h in ((1.245,.609,.09),(1.323,.456,.064),(2.716,.424,.108),(2.81,.522,.086)):
            g.box(TRIM,(x,-1.84,z),(w,w,h),.008)
        g.mesh(TRIM,[(x+s*w,-1.84+t*w,z) for z,w in ((1.35,.181),(2.73,.127))
                     for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],[(k,(k+1)%4,4+(k+1)%4,k+4) for k in range(4)])
    for x in (-4.829,4.85):
        for y,s in ((0,-1),(12,1)):
            g.rod(COVE,(x,y+s*.14,.2),(x,y+s*.14,6.074),.049)
            g.rod(COVE,(x,y+s*.14,6.074),(x,y+s*.42,6.47),.049)
            for z in (1.2,2.92,5.26):g.box("stone",(x,y+s*.125,z),(.121,.134,.046))


def grounds(g):
    from ny_maple import approach
    from hearth import _spray
    from workrooms import _chair
    rng=Random(64)
    for p,size in approach():
        g.solid(p,size)
        g.box("stone",p,size,.008)
        g.box("stone#c8b695",(*p[:2],p[2]*2-.021),(size[0]+.065,size[1]+.04,.052),.007)
    for i in range(3):
        x,y,h=1.65,12.175+i*.35,.48-.16*i
        g.box("stone",(x,y,h/2),(2.1,.35,h),.007)
        g.solid((x,y,h/2),(2.1,.35,h))
    for s in (-1,1):
        g.box(TRIM,(1.65+s*1.36,13.23,1.432),(.168,.17,2.89),.007)
        g.solid((1.65+s*1.36,13.23,1.432),(.168,.17,2.89))
    for x,y,d in ((.63,-.17,-1),(2.665,12.17,1)):
        g.box("iron",(x,y-.083*d,2.245),(.134,.133,.31))
        g.box("glow",(x,y+.064*d,2.23),(.144,.141,.251))
        for s in (-1,1):
            g.box("iron",(x,y+.064*d,2.23+s*.141),(.211,.211,.031))
            for b in (-1,1):g.box("black",(x+s*.079,y+.064*d+b*.079,2.23),(.016,.016,.259))
        g.rod("iron",(x,y+.064*d,2.384),(x,y+.064*d,2.48),.148,.027,8)
    g.box("linen#816343",(1.73,-.51,.505),(1.22,.68,.039),.008)
    g.offset.z+=.48
    _chair(g,3.178,-.788,.44,1)
    g.offset.z-=.48
    _spray(g,2.677,-.484,.492,1.43,True)
    _spray(g,3.612,-1.166,.492,1.31)
    # Raised irrigated turf ends before the street curb. The drive stays on the plot.
    g.box("lawn",(.67,7.22,-.036),(18.74,25.88,.072))
    g.solid((.67,7.22,-.036),(18.74,25.88,.072))
    for i in range(4):
        g.box("stone#c6b49b",(1.65,-3.231-i*.79,.006),(1.9,.781,.04),.007)
    for i in range(10):
        for j in (-1,1):
            g.box("stone#bda991",(7.55+.986*j,-5.65+i*1.237,.016),(1.956,1.228,.047),.005)
    # Weathered cedar garden fence with cap and two horizontal rails.
    for x,y,n,side in ((-8.57,1.5,99,True),(9.85,1.5,99,True),(-8.57,19.99,99,False)):
        def board(a,z,w,d,h,m):
            g.box(m,(x if side else x+a,y+a if side else y,z),(d,w,h) if side else (w,d,h))
        for i in range(n):
            board(.186*i,.815,.177,.048,1.624,"wood#"+rng.choice(("92755a","9c805f","846851","a18b70")))
        for i in range(10):board(2.02*i,.859,.121,.135,1.718,"wood")
        board(9.107,1.655,18.419,.15,.067,"oak")
        for z in (.44,1.32):board(9.107,z,18.35,.106,.117,"walnut")
        g.solid((x if side else x+9.11,y+9.11 if side else y,.81),
                (.092,18.4,1.62) if side else (18.4,.092,1.62))


def dining(g):
    from workrooms import _chair,_mug,_blind
    from hearth import _spray,_print
    g.carpet((3.29,8.994,.002),(2.787,3.06))
    g.box("walnut",(3.34,9,.738),(2.149,1.061,.085),.016)
    g.box("linen#c4ae8c",(3.34,9,.787),(2.09,.336,.013))
    g.solid((3.34,9,.392),(2.099,1,.784))
    for i in (-1,1):
        for j in (-1,1):
            x,y=3.34+i*.918,9+j*.397
            g.rod("wood",(x,y,.011),(x,y,.702),.04,.059,10)
            x,y=3.34+i*.591,9+j*.339
            _chair(g,x,9+j*.812,.47,j)
            g.rod("ivory",(x,y,.783),(x,y,.807),.131,.162,20)
            g.rod("cream",(x,y,.801),(x,y,.815),.105,.102,20)
            _mug(g,x+.232,y,.784)
            for a in (-1,1):g.box("steel",(x+a*.187,y,.79),(.016,.201,.012))
    _spray(g,3.34,9,.79,1.1,True)
    _blind(g,3.46,11.83,2.35,1.26)
    g.rod("brass",(3.34,9,2.834),(3.34,9,2.199),.014)
    g.rod("glow",(3.34,9,1.989),(3.34,9,2.266),.367,.298,24)
    for z,r in ((1.997,.37),(2.265,.3)):g.rod("brass",(3.34,9,z),(3.34,9,z+.013),r,n=24)
    for y in (5.97,6.84,10.768):_print(g,4.875,y,1.58,90,.642,.81,round(y*10))
    g.box("wood",(4.634,6.25,.397),(.436,1.876,.79),.013)
    g.solid((4.634,6.25,.397),(.436,1.876,.79))
    _spray(g,4.61,5.727,.795,1.3,True)
    for y in (5.63,6.25,6.87):
        g.box("oak",(4.395,y,.43),(.044,.58,.616),.007)
        g.ell("brass",(4.353,y,.564),(.026,.028,.028))
    # A second group of woodcuts brightens the upper landing.
    for x in (-4.03,-3.17,.56,1.24):
        _print(g,x,5.177,4.64,0,.59,.81,int(x*100))
    for x in (-2.51,2.27):g.rod("glow",(x,5.9,5.776),(x,5.9,5.925),.154,.226,16)


def gallery(g):
    """Stair gallery with a panelled spandrel and small landscape prints."""
    from hearth import _print
    for i in range(5):
        y=2.068+.657*i
        h=.684+.491*i
        g.box(COVE,(3.228,y,.48+h/2),(.028,.622,h),.006)
        g.box("plaster",(3.204,y,.48+h/2),(.026,.541,h-.093),.006)
    g.box(TRIM,(3.21,3.06,.547),(.055,4.085,.131))
    for j in range(4):
        _print(g,4.874,1.808+j*.793,2.508+j*.595,90,.545,.735,18+j)
    # A landing lantern sits clear of the path of the head on the stairs.
    for x,y in ((1.81,2.77),):
        g.rod("brass",(x,y,3.284),(x,y,3.331),.206,n=24)
        g.rod("glow",(x,y,3.162),(x,y,3.28),.141,.191,24)
        g.rod("iron",(x,y,3.143),(x,y,3.167),.1,n=24)

