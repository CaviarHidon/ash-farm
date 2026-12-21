"""Split silver layers, a high windswept crest and a bound temple braid."""
from math import cos, sin, pi, atan2
from random import Random

from mathutils import Vector as V
from mathutils.bvhtree import BVHTree


def crop(origin, points, patch):
    from portrait import build, form

    rng=Random(7792)
    rand=rng.uniform
    skull=[p-origin for p in points]
    surface=BVHTree.FromPolygons(skull,patch)
    centre=V((-7.47,0,1.3))
    vertices,faces,tones=[],[],[]

    def put(point,shade):
        # Lift the crown without moving the tapered hairline or ear fittings.
        high=min(1.,max(0.,(point.z-3.)*.12))
        point=V((point.x,point.y*(1.+.039*high),point.z+.84*high*high))
        vertices.append(origin+point)
        highlight=min(1.,shade)
        tones.append((shade*(.78+.65*highlight),shade*(.93+.37*highlight),shade*(1.08+.045*highlight)))

    def sheet(offset,rows,n):
        for j in range(rows-1):
            for k in range(n):
                a=offset+n*j+k
                b=offset+n*j+(k+1)%n
                faces.append((a,b,b+n,a+n))

    def line(a):
        # Higher at the corners of the forehead, short sideburns before the ears.
        arc=abs(atan2(sin(a),cos(a)))
        levels=[(0,5.84),(.36,6.06),(.72,5.48),(.96,3.93),(1.11,3.2),
                (1.18,.68),(1.31,-.04),(1.44,.81),(1.57,.18),
                (1.68,-1.52),(1.86,-2.91),(2.15,-3.69),(2.32,-4.38),(pi,-5.83)]
        for (u,p),(v,q) in zip(levels,levels[1:]):
            if arc<=v:
                z=p+(q-p)*(arc-u)/(v-u)+.14*sin(a*22)+.15*sin(a*11)
                return atan2(z-centre.z,9.84-2.63*sin(a)**2)
        return -.65

    def scalp(a,t):
        # The dense cap terminates on the actual source mesh.
        e=line(a)*(1-t)+t*1.566
        direction=V((cos(a)*cos(e),sin(a)*cos(e),sin(e)))
        p,n,_,_=surface.ray_cast(centre,direction)
        if p is None:
            p=centre+direction*8.5
        if -11.1<p.x<-4.7 and p.z<2.4 and abs(p.y)>7.25:
            p.y=7.25 if p.y>0 else -7.25
        return p,direction

    def comb(a,t,lift):
        p,d=scalp(a,t)
        return p+lift*d

    rings=14
    slices=64
    for j in range(rings):
        t=j/(rings-1)
        for i in range(slices):
            a=2*pi*i/slices
            lift=.082+(.63+.26*cos(a))*sin(t*1.88)+.055*cos(a*23+t*7)
            put(comb(a,t,lift),rand(.055,.11)+.11*t)
    sheet(0,rings,slices)
    faces.append(tuple(range((rings-1)*slices,rings*slices)))

    # Off-centre dorsal ridge, a second thin highlight and a slate underside.
    # The angular cross section catches a broad band of daylight on every turn.
    section=((-1,0,.49),(-.56,.65,.86),(-.22,.86,.92),(.17,1,1.26),
             (.30,.86,.79),(.78,.4,.69),(1,0,.44),(.22,-.86,.27),(-.72,-.43,.42))
    slim=((-1,0,.52),(-.24,.95,1.08),(.3,.88,.91),(1,0,.61),(0,-.86,.4))

    def blade(control,w,h,base=1.,rows=10,small=False,angle=None):
        p,q,r,s=map(V,control)
        start=len(vertices)
        profile=slim if small else section
        n=len(profile)
        roll=rand(-.31,.29) if angle is None else angle
        twist=rand(-.55,.52)
        last=None
        for j in range(rows):
            t=j/(rows-1)
            u=1-t
            pos=u**3*p+3*u*u*t*q+3*u*t*t*r+t**3*s
            if j==rows-1:
                put(pos,1.24*base)
                continue
            tangent=(u*u*(q-p)+2*t*u*(r-q)+t*t*(s-r)).normalized()
            across=tangent.cross(pos-centre).normalized()
            if last is not None:
                if last.dot(across)<0: across.negate()
                across=(across*.54+last*.46)
                across=(across-tangent*tangent.dot(across)).normalized()
            last=across
            out=across.cross(tangent)
            a=roll+twist*t
            sx=across*cos(a)+out*sin(a)
            sz=out*cos(a)-across*sin(a)
            size=(.54+.60*sin(pi*t**.83))*(1.-t**2.45)
            sheen=.07+1.09*min(1.,1.73*t)**1.12+.13*t*t
            for x,z,tone in profile:
                put(pos+(sx*(w*x)+sz*(h*z))*size,base*tone*sheen)
        faces.append(tuple(range(start,start+n)))
        for j in range(rows-2):
            for i in range(n):
                a=start+n*j+i
                b=start+n*j+(i+1)%n
                faces.append((b,a,a+n,b+n))
        end=start+n*(rows-1)
        for i in range(n):
            faces.append((end-n+(i+1)%n,end-n+i,end))

    def lock(p,q,r,s,w,base=1.,h=None,split=0,roll=None):
        p,q,r,s=map(V,(p,q,r,s))
        height=h if h is not None else w*.53
        interior=base<.8 and p.x<-3.
        blade((p,q,r,s),w,height,base,8 if interior else 10,small=interior,angle=roll)
        # Fork only some tips, never a uniform row of fine strips.
        for j in range(split):
            side=1 if j%2==0 else -1
            out=(r-centre).normalized()
            d=(s-r).normalized()
            arc=d.cross(out).normalized()*side
            distal=s+arc*rand(.38,.72)*w+d*rand(-1.33,.66)+out*rand(.08,.54)
            blade((p,q+arc*w*.55,r+arc*w*rand(.86,1.31)+out*.28,distal),
                  w*rand(.17,.32),height*.24,base*rand(.91,1.24),7,True)
            if j==0:
                blade((p,q+out*height*1.14,r+out*height*1.12+arc*w*.21,
                       s+out*.15+arc*.19),.088,.063,min(1.53,base*1.49),7,True)

    # Lower layer. The nape sweeps back into long staggered points. Additional
    # locks above the ear curve up before fanning away from the head.
    for sign in (-1,1):
        for tier,count in enumerate((13,14,12)):
            for i in range(count):
                a=sign*(1.2+1.99*(i+rand(-.22,.23))/count)
                b=a+sign*(.29+.065*tier+rand(-.05,.084))*sin(abs(a))+.09
                low=tier==0
                turn=rand(.72,1.53)+tier*.22
                p=comb(a,.42+tier*.25,.1)
                q=comb(a,.34+tier*.23,turn+1.)
                r=comb(b,.1+tier*.2,turn+1.22)
                s=comb(b,rand(-.12,-.012)+tier*.21,turn*.8)
                s.x-=rand(1.34,2.8)
                s.y+=sign*rand(.4,1.82)*sin(abs(a))
                s.z+=rand(-1.36,.81)
                if low and abs(b)>2.:
                    s.z-=rand(1.7,3.12)
                    s.x+=.34
                width=rand(.94,1.47)
                lock(p,q,r,s,width,rand(.47,.82)+tier*.079,split=1 if i%4==tier else 0)

    # Stepped, wind-split crown. The high part starts on the left.
    for i in range(23):
        a=1.32+3.53*(i+rand(-.5,.5))/22
        t=rand(.58,.81)
        q=comb(a-.21,.94,rand(2.82,4.57))
        r=comb(a,.77,rand(2.98,4.62))
        s=comb(a+.26,t-.16,rand(1.85,3.19))
        s.x-=rand(1.41,3.18)
        s.z+=rand(-.61,2.35)
        lock(comb(a,.996,.4),q,r,s,rand(.81,1.51),rand(.81,1.09),split=i%3==1)

    # Loose hooks at the nape cover the close crop behind the ears.
    for sign in (-1,1):
        for j in range(5):
            x=-9.17-.93*j
            a=(1.59+j*.17)*sign
            p=comb(a,.61,.32)
            q=V((x,sign*(8.01-.12*j),4.25))
            r=V((x-1.1,sign*(10.09-.26*j),.21-j*.64))
            s=V((x-rand(1.15,3.21),sign*(7.05-.14*j),-3.93-.81*j))
            lock(p,q,r,s,1.22,.65+.05*j,split=1)
            if j>1:
                lock(p,q,r+V((-1.07,sign*.62,0)),s+V((-3,sign*1.66,.25)),1.39,.72,split=1)
    # Sideburns drop clear of the eyes. Above them the wings of hair are
    # deliberately asymmetrical so the silhouette reads in profile too.
    for sign in (-1,1):
        def side(p,q,r,s,w,base=1.,split=1):
            def mirror(v): return V((v[0],v[1]*sign,v[2]))
            lock(*map(mirror,(p,q,r,s)),w,base,split=split)
        side((-6,4,7),(-3.7,8.8,5.5),(-3.2,8.54,.5),(-3.78,7.31,-3.91),1.31,.52)
        side((-5,4,9),(-3.4,8.87,6),(-2,8.51,-.65),(-.92,6.44,-4.27 if sign>0 else -3.24),1.32,.86)
        side((-4,3.2,9.2),(-2.1,8.92,6),(-.3,8.23,2.7),(.48,6.45,-1.94),1.29,.94,2)
        side((-3,2,9.6),(.42,6.34,8),(2.43,5.66,4.21),(1.77,5.74,-.44),1.08,1.04)
        side((-4,3.4,9.8),(-1,8.17,8),(-2.8,9.48,2.1),(-5.1,8.28,-1.54),1.4,.78)
        side((-6,3.2,10.2),(-3.4,8.55,9),(-4.61,10.29,4.3),(-9.72,9.14,3.58),1.79,.88,2)
        side((-7.25,2.7,10.2),(-5.4,8.45,10),(-7.44,10.78,6.1),(-13.58,10.04,5.47),1.45,.81)
        side((-6,3.1,9.95),(-2.05,7.38,9.54),(-4.11,10.22,6),(-7.16,10.74,5.61),1.38,1.,1)

    # Hand-placed fringe. A narrow opening over the left brow separates the
    # long central hook from the shorter locks framing the eye.
    lock((-6,-2,10),(-1,-4.8,11),(3.78,-1,6),(3.38,-3.65,3.32),2.08,.77,split=0)
    lock((-6,-2,10),(-1,-4.47,11),(3.2,-6.3,5.41),(2.81,-4.97,1.03),1.97,.91,split=1)
    lock((-6.6,-1.7,9.9),(-.2,-5.4,13.43),(3.15,-7.63,7.16),(2.65,-5.79,1.38),1.67,1.02,split=1)
    lock((-6,-2.6,10),(-.4,-6.44,12.99),(-1.1,-9.43,8.13),(-5,-10.25,7.44),1.37,.96,split=1)
    lock((-5,-2.8,10),(2.1,-7.29,11.47),(4.64,-3.66,6.31),(2.16,-7.15,4.47),1.65,1.01,split=1)
    lock((-4,-2,9.35),(3,-3.4,10.32),(4.28,.63,5.18),(3.46,-.67,1.98),2.21,.62,split=0)
    lock((-4,-2,9.35),(3,1.91,10.32),(4.26,2.99,5.47),(3.14,3.86,2.28),2.51,.69,split=0)
    lock((-7,0,10),(-1.44,.6,12),(3.6,5.68,6.75),(2.21,5.11,.76),1.83,.92,split=1)
    lock((-7,-2,10),(-2.6,4,13.55),(1,7,6.61),(.15,8.14,1.66),1.89,.87,split=2)
    lock((-6,-2,10),(-3.51,5.99,15.11),(-1.3,10.6,7.2),(-2.71,9.96,4.59),1.55,.98,split=1)
    lock((-6,-2,10),(1.9,-1.42,12.38),(4.24,4.97,6.12),(2.47,5.11,1.43),1.97,.83,split=1)
    lock((-7,-2.6,10),(-.5,-3.91,14.43),(3.6,6.41,8.3),(3.58,5.62,1.15),1.89,1.09,split=2)
    lock((-5.4,-2.4,9.59),(-1.6,-5.24,14.81),(5.32,.24,7.41),(3.79,.08,1.37),1.95,.94,split=0)
    lock((-6,-3.1,9.55),(-.48,-4.34,14.13),(5.96,2.01,6.62),(3.71,.39,-.08),1.94,1.08,split=1)
    lock((-6,-2.62,10),(-1.7,-4.55,16.02),(5.39,1.89,8.58),(4.32,3.97,2.54),1.71,1.13,split=2)
    lock((-7,-3.25,9.77),(-4,-4.54,15.64),(3.86,2.51,10.33),(3.17,6.35,6.62),1.45,.94,split=1)
    lock((-8,-2,10),(-5.9,1.93,15.68),(-.74,6.45,11.28),(-.57,9.14,6.16),1.45,.94,split=2)
    lock((-8,-2,10),(-1.9,-2,17.14),(1.54,2.44,11.27),(.36,7.23,10.24),1.52,1.,split=2)
    lock((-7,-3.5,9.81),(-6,-3.1,14.3),(-5,1.2,14.15),(-10,6.97,14.37),1.12,1.04,split=1)
    lock((-5,-2.1,10),(-5,-1.35,13.92),(-3.1,2,16.36),(-6.73,5.84,15.64),.48,1.1,split=0)
    # The close underlayer extends to the neck behind each ear. Separate
    # shorter hooks cover the temple while leaving the earring uncovered.
    for sign in (-1,1):
        for j in range(8):
            x=-6.42-j*.79
            y=sign*(7.49-.12*j)
            p=V((x,sign*4.68,7.3))
            q=V((x+.56,y+sign*.64,3.93))
            r=V((x-.39,y+sign*1.08,-1.03-j*.42))
            s=V((x-.45-.13*j,y-sign*.59,-3.58-j*.46+rand(-.91,.31)))
            lock(p,q,r,s,1.04,.51+j*.018,split=j%2)
        for j in range(5):
            k=j*.58
            p=V((-5.02-k,sign*4.34,8.3))
            q=V((-5.06-k,sign*8.3,5.61))
            r=V((-4.37-1.3*k,sign*9.06,2.1-k*.31))
            s=V((-6.05-1.25*k,sign*(7.9+k*.17),.46-k*.43+rand(-.33,.28)))
            lock(p,q,r,s,1.05,.73+j*.043,split=1)
        lock((-2.1,sign*4.7,6.91),(-1.14,sign*7.72,5.43),(-2.31,sign*8.09,-.65),
             (-3.83,sign*7.51,-3.89),1.19,.77,split=1)
        lock((-3.46,sign*3.6,7.92),(-2.26,sign*7.87,5.75),(-4.45,sign*9.04,.73),
             (-4.84,sign*8.14,-1.95),1.27,.84,split=1)
        lock((-4.72,sign*4.21,8.19),(-2.67,sign*8.04,6.96),(-4.14,sign*9.67,1.72),
             (-7.13,sign*9.06,1.27),1.15,1.,split=1)
    # Three plaited cords over the right temple. Compress the crossings at
    # the gilded cuff and flare the ends behind it, above the coat collar.
    def braid(t):
        return V((-4.84-5.9*t-1.81*sin(t*pi),8.43+.72*sin(t*pi),5.5-12.11*t))

    for j in range(3):
        rings=[]
        for i in range(43):
            t=i/42
            phase=j*2*pi/3+t*7*pi
            centreline=braid(t)
            tangent=(braid(t+.001)-braid(t-.001)).normalized()
            width=tangent.cross(V((0,1,0))).normalized()
            depth=width.cross(tangent)
            centreline+=width*cos(phase)*.29+depth*sin(2*phase)*.14
            rings.append([origin+centreline+.215*(width*cos(k*pi/3)+depth*sin(k*pi/3)) for k in range(6)])
        form('Temple braid',('Flick','Hair','Hair')[j],rings)
    for t,material,width,radius in ((1.,'DawnGold',.92,.52),(.968,'MoonGold',.17,.59),
                                     (1.035,'MoonGold',.2,.62),(.997,'Tourmaline',.19,.55)):
        p=braid(t)
        d=(braid(t+.001)-braid(t-.001)).normalized()
        u=d.cross(V((0,1,0))).normalized()
        v=u.cross(d)
        rings=[]
        for offset,r in ((-.5,.87),(-.33,1.),(.33,1.),(.5,.87)):
            rings.append([origin+p+offset*width*d+radius*r*(u*cos(k*pi/6)+v*sin(k*pi/6)) for k in range(12)])
        form('Coiled clasp',material,rings)
    for j in (-1,0,1):
        p=braid(1.025)
        blade((p,p+V((.2,.4,-1)),p+V((j*.69,.46,-2.3)),p+V((.69*j+.45,.08,-3.91+.56*j*j))),.43,.23,.96)
    build('Silver crest','Hair',vertices,faces,'head',tones)
