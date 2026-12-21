"""Rose Villa in metres. Front at Y=0, with the foyer to the west."""
from math import sin, cos, radians, degrees, atan2, hypot, pi
from random import Random
from house import partition, floorboards, casing
from ny_villa import WINDOWS, FLOORS, steps

F,U=FLOORS
WALL="plaster#f5e7be"
TRIM="paint#fff9e9"
EDGE="paint#dbd1b5"
TILE="shingle#643529"
CAP="wood#53312a"

# The main ridge is parallel with the street. Each dormer interrupts a
# separate strip of pitched roof, including the interior ceiling beneath.
FRONT=((-4.18,-.54),(1.79,5.21))
REAR=((-5.49,1.12),(1.79,5.21))
EAVE=4.34
PITCH=.833
TOP=U+3.10


def wall(g,face,level):
    f=FLOORS[level]
    side=face in ('left','right')
    front=face=='front'
    s=-1 if face in ('front','left') else 1
    limit=12 if side else 6
    start=.12 if side else -6
    end=11.88 if side else 6
    openings=list(WINDOWS[level][face])
    if not level and not side:
        x=-3.1 if front else .395
        openings.append((x-.79,x+.79,0.,2.47,0,0))
    def loc(t,d,z):
        if side:return (s*(6+d),t,z)
        return t,(0 if front else 12)+d*s,z
    def beam(m,t,d,h,w,r,k,b=0,solid=False):
        if min(w,r,k)<.0005:return
        p=loc(t,d,h)
        size=(r,w,k) if side else (w,r,k)
        g.box(m,p,size,b)
        if solid:g.solid(p,size)
    def panel(a,b,lo,hi):
        if b<=a or hi<=lo:return
        if level and side and hi==3.1 and lo==0:
            beam(WALL,(a+b)*.5,-.06,f+.34,b-a,.12,.70)
            g.solid(loc((a+b)*.5,-.06,f+1.55),(.12,b-a,3.10))
        else:
            beam(WALL,(a+b)*.5,-.06,f+(hi+lo)*.5,b-a,.12,hi-lo,solid=True)
        if lo==0 and not (face=="left" and level):
            beam(TRIM,(a+b)*.5,-.134,f+.082,b-a,.036,.164)
            beam(EDGE,(a+b)*.5,-.143,f+.15,b-a,.043,.02)
    regions=[(start,end,3.10)]
    if level and not side:
        regions=[]
        cursor=start
        for a,b in FRONT if front else REAR:
            regions.extend([(cursor,a,EAVE-U),(a,b,3.10)])
            cursor=b
        regions.append((cursor,end,EAVE-U))
    for st,en,high in regions:
        a=st
        for lo,hi,sill,head,cols,rows in sorted(openings):
            if lo<st or hi>en:continue
            panel(a,lo,0,high)
            panel(lo,hi,0,sill)
            panel(lo,hi,head,high)
            a=hi
            mid=(lo+hi)*.5
            h=(sill+head)*.5+f
            w=hi-lo
            for t in (lo-.047,hi+.047):
                beam(EDGE,t,-.033,h,.112,.25,head-sill,.005)
                beam(TRIM,t,.087,h,.098,.056,head-sill,.005)
            beam(EDGE,mid,-.036,head+f+.058,w+.244,.26,.131,.005)
            beam(TRIM,mid,-.036,head+f+.14,w+.345,.31,.056,.005)
            if not sill:
                beam("oak",mid,-.041,f+.01,w,.238,.022)
                for jamb in (lo+.012,hi-.012):
                    beam(CAP,jamb,-.026,h,.055,.225,head-sill,.006)
                    beam("wood#8b5034",jamb,.093,h,.077,.049,head-sill,.005)
                beam(CAP,mid,.086,head+f-.027,w+.094,.058,.073,.005)
                continue
            beam(TRIM,mid,-.005,f+sill-.034,w+.32,.354,.092,.007)
            beam(EDGE,mid,.026,f+sill-.113,w+.213,.131,.087)
            g.solid(loc(mid,-.064,f+sill+.16),(.10,w,.32) if side else (w,.10,.32))
            for j in range(cols+1):
                thick=.046 if j in (0,cols) else .068 if j%2==0 and cols>3 else .015
                beam(TRIM,lo+.042+j*(w-.084)/cols,-.05,h,thick,.091,head-sill)
            for j in range(rows+1):
                thick=.05 if j in (0,rows) else .065 if j==(rows-1 if level else 1) else .016
                beam(TRIM,mid,-.05,f+sill+.042+j*(head-sill-.084)/rows,w,.081,thick)
        panel(a,en,0,high)
        if high>=3.0 and not (face=="left" and not level) and not (side and level):
            beam(TRIM,(st+en)*.5,-.148,f+2.816,en-st,.081,.099)
            beam(TRIM,(st+en)*.5,-.169,f+2.849,en-st,.111,.038)


def stairs(g):
    n=17
    run=4.14/n
    rise=(U-F)/n
    for i in range(n):
        y=1.02+(i+.5)*run
        h=(i+1)*rise
        size=(1.66,run,h)
        p=(-4.98,y,F+h*.5)
        g.box(TRIM,p,size)
        g.solid(p,size)
        g.box("wood#844632",(-4.98,y-.019,F+h-.019),(1.69,run+.04,.04),.005)
        g.solid((-4.196,y,F+h+.411),(.098,run,.822))
        for j in (-.25,.25):
            t=y+j*run
            z=F+h
            top=F+1.013+(t-1.02)*(U-F)/4.14
            for a,b,c,d in ((z,z+.15,.028,.028),(z+.15,z+.24,.035,.017),
                             (z+.24,top-.2,.017,.024),(top-.2,top,.029,.029)):
                g.rod(TRIM,(-4.196,t,a),(-4.196,t,b),c,d,n=8)
    g.rod(CAP,(-4.196,1.02,F+1.013),(-4.196,5.16,U+1.013),.056,n=12)
    for y,z in ((1.073,F+.1),(5.104,U)):
        g.box("wood",(-4.196,y,z+.487),(.139,.139,1.053),.008)
        g.ell("oak",(-4.196,y,z+1.071),(.088,.088,.091))
    # Return rail across the short strip of flooring between steps and snug.
    for i in range(24):
        g.rod(TRIM,(-3.98,1.055+.174*i,U),(-3.98,1.055+.174*i,U+.94),.028,n=8)
    g.box(CAP,(-3.98,3.065,U+.94),(.105,4.21,.077),.01)
    g.solid((-3.98,3.065,U+.475),(.105,4.21,.95))


def ceiling(g):
    # The flat ceiling stops at the sloped lining except inside the dormers.
    for a,b,y,d in [(-6,6,6,6.24)]+[
            (a,b,y,2.88) for spans,y in ((FRONT,1.44),(REAR,10.56)) for a,b in spans]:
        g.box("ivory",((a+b)/2,y,TOP-.125),(b-a,d,.23))


def shell(g):
    for face in WINDOWS[0]:
        wall(g,face,0)
        wall(g,face,1)
    for x,y,w,d,z,t in ((0,6,12,12,F,.63),(.98,6,10.04,12,U,.24),(-5.02,.46,1.96,.92,U,.24),
                        (-5.02,8.58,1.96,6.84,U,.24)):
        g.box("stone" if z==F else "ivory",(x,y,z-t/2-.005),(w,d,t-.01))
        g.solid((x,y,z-t/2),(w,d,t))
    ceiling(g)
    g.solid((0,6,TOP-.12),(12,12,.24))
    floorboards(g,-5.88,5.88,.12,11.88,F)
    floorboards(g,-4.04,5.88,.12,5.16,U)
    floorboards(g,-5.88,5.88,5.16,6.75,U)
    floorboards(g,-5.88,-2.63,6.75,11.88,U,True)
    floorboards(g,-2.63,5.88,6.75,11.88,U)
    for z in (F,U):
        partition(g,-.88,.12,-.88,5.70,z,[(3.72,5.25)] if z==F else [])
        partition(g,-.88,5.70,5.88,5.70,z,[(.05,1.65)])
    partition(g,-3.24,.12,-3.24,5.70,U)
    partition(g,-3.24,5.70,-.88,5.70,U,[(-2.90,-1.53)])
    partition(g,-5.88,6.87,5.88,6.87,U,[(-4.92,-3.49),(-1.77,-.45),(1.35,2.8)])
    partition(g,-2.62,6.87,-2.62,11.88,U)
    partition(g,.84,6.87,.84,11.88,U)
    stairs(g)
    # A walnut entrance door fixed open, with recessed paired panels.
    for x,y,s in ((-2.36,0,1),(1.124,12,-1)):
        g.box("wood#864733",(x,y+.79*s,F+1.23),(.088,1.575,2.455),.009)
        for a in (-1,1):
            for k in (.43,1.154):
                for z,h in ((.53,.746),(1.686,1.337)):
                    g.box(CAP,(x+.047*a,y+k*s,F+z),(.013,.598,h),.006)
                    g.box("wood#965338",(x+.056*a,y+k*s,F+z),(.019,.516,h-.083),.007)
            g.rod("iron",(x+.113*a,y+1.444*s,F+.84),(x+.113*a,y+1.444*s,F+1.21),.023)
            for t in (.865,1.19):
                g.rod("iron",(x+.113*a,y+1.444*s,F+t),(x,y+1.444*s,F+t),.018)
        g.solid((x,y+.79*s,F+1.23),(.09,1.55,2.46))


def face_mesh(g,m,points):
    g.mesh(m,points,[tuple(range(len(points))),tuple(reversed(range(len(points))))])


def roof(g,detail=True):
    rng=Random(7392)

    def field(p,width,length,step=.264):
        # Interlocking red tiles. Raised pans catch a narrow highlight,
        # with a projecting lower lip and a shadow seam along each course.
        if not detail:return
        cols=max(1,round(width/.273))
        rows=max(1,round(length/step))
        for j in range(rows):
            a=length*j/rows
            b=a+length/rows+.014
            vs=[]
            for i in range(cols):
                for k,z in ((0,.021),(.16,.045),(.47,.016),(.81,.014),(1,.021)):
                    u=(i+k)*width/cols
                    vs.extend([p(u,a,z+.032),p(u,b,z)])
            faces=[]
            for k in range(cols*5-1):
                if k%5!=4:
                    n=2*k
                    faces += [(n,n+2,n+3,n+1)]
            # Both pitches are authored with positive winding by p().
            g.mesh(rng.choice(("shingle#793f2f","shingle#743b2b","shingle#713b2e")),vs,faces)
            vs=[p(0,a,.052),p(width,a,.052),p(width,a,0),p(0,a,0)]
            face_mesh(g,CAP,vs)

    for side,dormers in ((-1,FRONT),(1,REAR)):
        def depth(v):
            return v if side<0 else 12-v
        angle=degrees(atan2(PITCH,1))
        hyp=hypot(1,PITCH)
        def plane(a,b,lo):
            if b<=a:return
            span=(6-lo)*hyp
            g.box(TILE,((a+b)*.5,depth((lo+6)*.5),EAVE+PITCH*(lo+6)*.5),
                  (b-a,span,.128),rot=(-side*angle,0,0))
            field(lambda u,v,h: (a+u if side<0 else b-u,depth(lo+v/hyp),EAVE+(lo+v/hyp)*PITCH+h+.076),
                  b-a,span,.32)
            if lo<0:
                g.box(TRIM,((a+b)/2,depth(lo),EAVE+PITCH*lo-.071),(b-a+.015,.18,.194))
                g.box(EDGE,((a+b)/2,depth(lo-.12),EAVE+PITCH*lo-.053),(b-a+.021,.145,.071))
                # White lining slopes with the roof at the eaves.
                g.box("cream",((a+b)/2,depth(1.45),EAVE+1.45*PITCH-.123),
                      (b-a,3.6*hyp,.113),rot=(-side*angle,0,0))
        last=-6.58
        for a,b in dormers:
            plane(last,a,-.69)
            start=2.99
            plane(a,b,start)
            mid=(a+b)/2
            for x in (a,b):
                pts=[(x,depth(v),z) for v,z in ((0,EAVE),(0,TOP),(start,TOP),(start,EAVE+PITCH*start))]
                face_mesh(g,WALL,pts[:3])
                face_mesh(g,"cream",[(x+(.01 if x==a else -.01),depth(v),z) for v,z in ((.01,EAVE-.29),(.01,TOP-.12),(3.23,TOP-.12))])
            if not (side<0 and a<0):
                for x in (a+.07,b-.07):
                    g.box(TRIM,(x,depth(-.067),5.471),(.153,.16,2.604),.006)
                g.box(EDGE,(mid,depth(-.078),TOP-.034),(b-a+.21,.265,.168),.007)
                width=b-a+.416
                g.box(TILE,(mid,depth(1.479),TOP+.227),(width,3.83,.127),rot=(-side*6.2,0,0))
                field(lambda u,v,h: (mid-side*(u-width/2),depth(v-.406),TOP+.102+v*.108+h),width,3.79)
                g.box(CAP,(mid,depth(-.395),TOP+.031),(width+.05,.086,.139),.006)
                g.box(TRIM,(mid,depth(-.306),TOP-.05),(width-.03,.153,.098),.005)
            last=b
        plane(last,6.58,-.69)
        for x in (-6.54,6.54):
            g.box(CAP,(x,depth(2.66),EAVE+2.66*PITCH),(.179,6.86*hyp,.217),rot=(-side*angle,0,0))
    for s in (-1,1):
        x=5.994*s
        # Split the end gables at the upper landing window.
        for a,b in (((0,3.1),(4.35,6.),(6.,12.)) if s<0 else ((0,6.),(6.,12.))):
            hh=lambda y:EAVE+PITCH*min(y,12-y)
            for xx in (x,5.885*s):
                face_mesh(g,WALL,[(xx,a,EAVE-.024),(xx,b,EAVE-.024),(xx,b,hh(b)),(xx,a,hh(a))])
        if s<0:
            face_mesh(g,WALL,[(x,3.1,TOP-.01),(x,4.35,TOP-.01),(x,4.35,EAVE+4.35*PITCH),(x,3.1,EAVE+3.1*PITCH)])
        # Omit upper wall corners above the rake in the side elevation.
        for y in (0,12):
            g.rod(TRIM,(6.05*s,y,.3),(6.05*s,y,3.57),.047)
            g.rod(TRIM,(6.05*s,y,3.57),(6.05*s,y+(.61 if y else -.61),3.72),.047)
    g.rod(CAP,(-6.66,6,9.43),(6.66,6,9.43),.148,n=12)

    def gable(x,y,base,rise,radius,end):
        if radius>3:
            # The stair-side attic window is a true opening in the cross gable.
            for h,t,v,u in ((base,4.305,0,0),(4.305,6.204,.909,.909),(6.204,base+rise,0,0)):
                for s in (-1,1):
                    a=radius*(1-(h-base)/rise)
                    b=radius*(1-(t-base)/rise)
                    face_mesh(g,WALL,[(x+s*v,y,h),(x+s*a,y,h),(x+s*b,y,t),(x+s*u,y,t)])
        else:
            face_mesh(g,WALL,[(x-radius,y,base),(x+radius,y,base),(x,y,base+rise)])
        span=hypot(radius,rise)
        for s in (-1,1):
            angle=s*degrees(atan2(rise,radius))
            for extra,dy,w,h,m in ((.02,-.182,.237,.194,CAP),(-.104,-.167,.21,.234,TRIM),(-.241,-.11,.182,.114,EDGE)):
                g.box(m,(x+s*radius*.5,y+dy,base+rise*.5+extra),(span+.141,w,h),
                      rot=(0,angle,0))
            # Stop the valleys just below the main tiles, so neither slope
            # extends into the dormer below its window head.
            n=24 if detail else 9
            for i in range(n):
                a=i/n
                b=(i+1)/n
                h=base+rise*a
                t=base+rise*b
                v=min(end,max(.12,(h-EAVE)/PITCH+.14))
                q=min(end,max(.12,(t-EAVE)/PITCH+.14))
                l=x+s*radius*(1-a)
                r=x+s*radius*(1-b)
                if radius<3 and s<0:
                    v,q=min(v,-.02),min(q,-.02)
                poly=[(l,y-.159,h),(l,v,h),(r,q,t),(r,y-.159,t)]
                face_mesh(g,TILE,poly)
                if detail:
                    g.rod(CAP,(l,y-.178,h+.016),(l,v,h+.015),.016,n=6)
        g.rod(CAP,(x,y-.324,base+rise+.049),(x,end,base+rise+.049),.083,n=10)
        if base+rise>9.34:
            half=radius*(1-(9.33-base)/rise)
            face_mesh(g,WALL,[(x-half,end,9.30),(x+half,end,9.30),(x,end,base+rise)])
    gable(-2.36,-.135,3.77,7.05,3.61,6.)
    gable(0,-.91,3.503,3.455,1.571,3.43)
    # Return walls beneath the central projecting peak and an attic light.
    g.box(WALL,(0,-.417,3.552),(3.062,.94,.27))
    for x in (-1.39,1.39):
        g.box(WALL,(x,-.39,3.604),(.16,.98,.315))
    for x,y,z,w,h,louver in ((-2.36,-.147,7.918,.589,1.063,False),(0,-.937,4.803,.55,.858,True)):
        g.box(EDGE,(x,y,z),(w+.137,.066,h+.124))
        g.box("paint#354446",(x,y-.054,z),(w,.062,h))
        for s in (-1,1):
            g.box(TRIM,(x+s*w/2,y-.113,z),(.065,.122,h+.097))
            g.box(TRIM,(x,y-.113,z+s*h/2),(w+.106,.162,.058))
        if louver:
            for j in range(11):
                g.box(EDGE,(x,y-.095,z+(j-5)*.069),(w-.04,.062,.042),rot=(25,0,0))
        else:
            g.box(TRIM,(x,y-.096,z),(.021,.029,h))
            for i in range(4):
                g.box(TRIM,(x,y-.096,z+(i-1.5)*.213),(w,.026,.017))
    # White chimney, stepped coping and open flue.
    for x,y in ((4.664,4.616),):
        g.box(WALL,(x,y,8.266),(.772,.861,2.191))
        for h,w,m in ((9.285,.94,EDGE),(9.415,.839,TRIM),(9.515,.995,CAP)):
            g.box(m,(x,y,h),(w,w+.083,.119),.016)


def porch(g):
    for p,size in steps():
        g.solid(p,size)
        g.box("stone#c7b8a0",p,size,.009)
        g.box("stone#eee0c9",(*p[:2],p[2]*2-.02),(size[0]+.034,size[1]+.052,.043),.006)
    # Front colonnade, side returns, and a smaller covered terrace behind.
    for sign,xx in ((-1,[-5.91,-1.32,1.33,5.92]),(1,[-2.22,2.32])):
        y=-1.83 if sign<0 else 13.83
        xm,w=(0,13.43) if sign<0 else (.05,5.55)
        g.box(TRIM,(xm,y-sign*.85,3.417),(w,2.472,.124))
        g.box(TILE,(xm,y-sign*.88,3.618),(w+.095,2.747,.114),rot=(-sign*7,0,0))
        for z,d,h,m in ((3.177,.235,.232,WALL),(3.326,.324,.073,TRIM),(3.414,.423,.07,EDGE),(3.498,.458,.06,CAP)):
            g.box(m,(xm,y+sign*.175,z),(w,d,h),.006)
        for x in xx:
            g.solid((x,y,1.842),(.325,.325,2.604))
            for z,wid,d,m in ((.61,.517,.14,EDGE),(.748,.417,.163,TRIM),(1.909,.319,2.186,WALL),
                               (2.968,.386,.074,TRIM),(3.048,.47,.095,EDGE),(3.137,.582,.098,TRIM)):
                g.box(m,(x,y,z),(wid,wid,d),.005)
        for x in (xx[0],xx[-1]):
            g.box(WALL,(x,y-sign*.88,3.209),(.331,1.833,.265))
            for end in (1,-1):
                # Curved brackets under the portico.
                pts=[]
                for j in range(9):
                    t=j*pi/16
                    pts.extend([(x,y-sign*(.91+end*.754*cos(t)),2.432+.696*sin(t)),
                                (x,y-sign*(.91+end*.754*cos(t)),3.2)])
                for j in range(8):
                    a=j*2
                    face_mesh(g,TRIM,[pts[k] for k in (a,a+1,a+3,a+2)])
        for a,b in (list(zip(xx[1:],xx[2:])) if sign<0 else [(-2.22,-1.19),(1.29,2.32)]):
            for z in (.646,1.402):
                g.box(TRIM,((a+b)/2,y,z),(b-a,.108,.078),.006)
            for k in range(1,round((b-a)/.153)):
                g.box(TRIM,(a+.153*k,y,1.024),(.036,.041,.711))
            g.solid(((a+b)/2,y,1.005),(b-a,.105,.927))
    # A swing bench on the back veranda.
    for x in (-1.992,-.827):
        for y in (12.744,13.307):
            g.rod("linen",(x,13.033,3.377),(x,y,.997),.017)
            g.ell("brass",(x,y,1.145),(.043,.043,.05))
    g.box("oak",(-1.41,13.02,.979),(1.362,.636,.093),.01)
    g.box("linen",(-1.41,13.01,1.08),(1.283,.613,.159),.061)
    g.box("ivory",(-1.41,12.754,1.321),(1.26,.11,.574),.025,rot=(9,0,0))
    g.solid((-1.41,13.03,.99),(1.384,.662,.55))
    for x,y in ((-3.10,-1.026),(.15,12.91)):
        g.rod("brass",(x,y,2.757),(x,y,3.377),.014)
        g.rod("glow",(x,y,2.63),(x,y,2.849),.083,.126,8)
        g.rod("iron",(x,y,2.852),(x,y,2.968),.163,.029,8)
        for j in range(6):
            t=j*pi/3
            g.rod("brass",(x+.09*cos(t),y+.09*sin(t),2.611),(x+.132*cos(t),y+.132*sin(t),2.855),.009)


def entry(g):
    from hearth import _print,_spray
    # Half-height panelling in the stair hall. The runner leads to the salon.
    for y in (1.12,2.39,4.97):
        _print(g,-5.868,y,1.83+.703*(y-1),-90,.74,.835,int(y*71))
    for y in (1.0,2.,3.):
        _print(g,-.948,y,1.67,90,.655,.89,int(y*41))
    g.carpet((-2.59,2.976,F+.002),(1.366,4.497))
    g.box("walnut",(-1.211,1.997,F+.883),(.502,2.16,.082),.02)
    for x in (-1.388,-1.067):
        for y in (1.062,2.937):
            g.rod("wood",(x,y,F+.02),(x,y,F+.875),.042,.063)
    g.solid((-1.211,1.997,F+.445),(.502,2.16,.89))
    _spray(g,-1.214,1.403,F+.924,.92,True)
    for z,x,y in ((F,-2.91,3.57),(U,.12,6.326),(F,-.136,7.519)):
        g.rod("brass",(x,y,z+2.71),(x,y,z+2.844),.112,.142,n=16)
        g.ell("glow",(x,y,z+2.641),(.187,.187,.129),n=16)
