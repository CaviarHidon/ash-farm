"""Street hardware, office elevations and timber tanks for the NY_Fit tiles.

All measurements come from the same parcel replay as the solid buildings.
Keep the detail RNG separate from the sequence that decides structural damage.
"""
from math import cos, sin, tau
from random import Random


def _face(d,mat,x,y,z,w,h):
    d.surface(mat,[(x+s*w/2,y,z+t*h/2) for s,t in
                   ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)])


def _flute(d,x,y,colour):
    """Folded iron pilaster with a wider foot and two projecting collars."""
    sections = ((.1,.22,.235),(.48,.22,.235),(.59,.139,.164),
                (2.26,.139,.164),(2.44,.228,.234),(2.58,.228,.234))
    pts=[(x+dx,y-depth,z) for z,w,v in sections
         for dx,depth in ((-w,0),(-w,v*.69),(-w*.66,v),(w*.66,v),(w,v*.69),(w,0))]
    d.surface(colour,pts,[(i,i+1,i+7,i+6) for i in range(30) if i%6!=5])
    for s in (-1,1):
        _face(d,"face_zinc",x+.065*s,y-.173,1.425,.021,1.57)
    for z in (.44,2.48):
        _face(d,"brass",x,y-.246,z,.33,.041)


def frontage(d,kind,style,x,y,w,h,roof,blown):
    """Leave shop notices, meter boxes and the entire central aisle clear."""
    front=y-h/2
    a=w/2
    pier=min(.3*a,2.45)
    trim=("painted","rust","face_steel","grease","oxblood")[style%5]
    for s in (-1,1):
        u=x+s*(a-.28)
        if kind=="house":
            # Timber cornerboards and a painted skirt on the detached houses.
            d.block("face_wood",(u,front-.066,1.49),(.2,.16,2.83))
            _face(d,"face_concrete",u,front-.153,1.52,.083,2.71)
        else:
            _flute(d,u,front,trim)
            d.block("face_steel",(x+s*(a-pier*.5),front-.142,2.655),(pier,.32,.17))
        # Recessed kick panels under the unbroken shop window. All hardware
        # remains within the sill and outside the poster pair on the other side.
        if s!=blown:
            width=a-pier-2.08
            count=max(1,round(width/1.16))
            for j in range(count):
                u=x+s*(1.96+(j+.5)*width/count)
                _face(d,trim,u,front-.098,.542,width/count-.04,.495)
                _face(d,"dark",u,front-.107,.548,width/count-.13,.346)
                _face(d,trim,u,front-.116,.527,width/count-.19,.285)
        # Drip caps on both side windows, aligned with the original shell.
        for t in (-1,1):
            d.block("concrete_dark",(x+s*(a+.063),y+t*.1945*h,2.633),
                    (.201,h*.167+.61,.167))
    if kind=="tenement":
        _escape(d,x,front,round((roof-3.85)/3.2))
    if kind!="house":
        # A worn shop threshold with two brass sliding tracks, flush to the floor.
        for v in (.2,.33):
            d.surface("brass",[(x+u,front-v+k,.151) for u,k in
                                ((-1.29,-.024),(1.29,-.024),(1.29,.024),(-1.29,.024))],
                      [(0,1,2,3)])


def _escape(d,x,y,levels):
    # Use the pitch and alternating landings of the existing iron stringer.
    for i in range(levels):
        z=4.12+3.2*i
        for s in (-1,1):
            u=x+s*2.25
            d.beam("face_steel",(u,y-.06,z+.95),(u,y-1.52,z+.95),.07)
            d.beam("rust",(u,y-.14,z-.87),(u,y-1.4,z-.076),.094)
        if not i:
            continue
        side=(-1)**i
        def p(t,h,v):
            return (x+side*(3.3*t-1.65),y-v,z+3.2*(t-1)+h)
        d.beam("rust",p(0,.82,1.28),p(1,.82,1.28),.071)
        for j in range(1,12):
            t=j/12
            d.block("face_steel",p(t,.09,.84),(.297,.88,.067))
            if j%3==0:
                d.beam("face_steel",p(t,.1,1.28),p(t,.82,1.28),.059)


def office(d,area,x,y,w,h,base,u,v,a,b,z,floors,collapse):
    """Two period treatments using the actual five-bay office elevations."""
    r=Random(round(x*173+y*379))
    modern=r.random() < (.74 if area=="Midtown" else .23)
    trim=r.choice(("face_steel","grease","rust")) if modern else r.choice(("face_concrete","ceramic"))
    accent="face_zinc" if modern else "face_ashlar"
    # The storefront portal and faded shop fascia are centred on the podium,
    # while the shaft often stands several metres to one side.
    for s in (-1,1):
        for i in (1,2):
            # Center on the piers between bays, above the shop notices.
            c=x+s*w*(i-.5)/5
            d.block(trim,(c,y-h/2-.17,(base+3.3)/2),(.48,.42,base-3.3))
            d.block(accent,(c,y-h/2-.212,3.65),(.7,.5,.76))
            _face(d,"dark",c,y-h/2-.401,(base+3.85)/2,.135,base-4.32)
    pitch=(z-base)/floors
    for sx,sy,length,depth in ((1,0,a,b),(0,1,b,a),(-1,0,a,b),(0,-1,b,a)):
        def p(q,out,t):
            return u+sx*q+sy*(depth/2+out),v+sy*q-sx*(depth/2+out),t
        def strip(mat,lo,hi,t,end,out):
            d.surface(mat,[p(q,out,k) for q,k in ((lo,t),(hi,t),(hi,end),(lo,end))],
                      [(0,1,2,3)])
        # Close the returns of every projecting fin. Their recesses remain
        # legible at an oblique angle even in the shadow of the next tower.
        for j in range(6):
            q=length*(j/5-.5)
            if j in (0,5):
                q*=.96
            stop=z-.22 if collapse else z+.12
            width=.114 if modern else min(.57,length*.034)
            lip=.305 if modern else .375
            profile=[(-width,.03),(-width,lip),(width,lip),(width,.03)]
            pts=[p(q+off,out,t) for t in (base+.22,stop) for off,out in profile]
            d.surface(trim,pts,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(4,5,6,7),(3,2,1,0)])
            strip(accent,q-.045,q+.045,base+.4,stop-.06,lip+.022)
            if not modern:
                for k in range(2):
                    span=width*(1.35-.29*k)
                    strip("face_ashlar" if k else "concrete_dark",q-span,q+span,
                          stop-.43+k*.24,stop-.24+k*.24,lip+.047)
        if modern:
            for j in range(floors):
                t=base+pitch*j
                # Dark spandrels sit behind the fractures but above the
                # concrete. Narrow metal mullions frame each strip of glass.
                strip(trim,-length*.49,length*.49,t+.03,t+pitch*.199,.079)
                strip("dark",-length*.49,length*.49,t+pitch*.807,t+pitch-.03,.074)
                strip("zinc",-length*.49,length*.49,t+.07,t+.144,.141)
            for j in range(5):
                q=length*((j+.5)/5-.5)
                strip(trim,q-.061,q+.061,base+.3,z-.24,.096)
        else:
            for j in range(2,floors,3):
                t=base+j*pitch
                strip("concrete_dark",-length*.5,length*.5,t-.235,t+.085,.208)
                strip("ceramic",-length*.5,length*.5,t+.086,t+.233,.235)
        if collapse:
            # Cut flashing dangling from the edge of the last solid floor.
            for j in range(4):
                q=length*r.uniform(-.4,.4)
                d.surface("rust",[p(q,.03,z),p(q+.55,.03,z),p(q+.47,.89,z-.57),
                                  p(q+.15,.82,z-r.uniform(.88,1.94))],
                          [(0,3,2,1),(0,1,2,3)])


def tank(d,x,y,z):
    """New York timber staves, compression hoops, braces and access ladder."""
    # Match the ten-sided cylinder exactly so the crate-wood veneer cannot
    # disappear into the underlying tank at its corners.
    def ring(radius,height):
        return [(x+radius*cos(i*tau/10),y+radius*sin(i*tau/10),z+height) for i in range(10)]
    faces=[(i,(i+1)%10,(i+1)%10+10,i+10) for i in range(10)]
    d.surface("face_wood",ring(1.67,1.61)+ring(1.67,5.15),faces)
    for t in (1.65,1.96,2.46,3.12,3.95,4.99):
        d.surface("dark",ring(1.708,t)+ring(1.708,t+.076),faces)
    d.block("face_steel",(x,y,z+1.56),(3.32,3.32,.14))
    for s in (-1,1):
        for k in (-1,1):
            d.beam("rust",(x+1.37*s,y+1.37*k,z),(x+1.37*s,y+1.37*k,z+1.56),.113)
            d.beam("face_steel",(x+1.37*s,y+1.37*k,z+.07),(x-1.37*s,y+1.37*k,z+1.52),.079)
        d.beam("face_steel",(x+s*.35,y-1.748,z),(x+s*.35,y-1.748,z+5.37),.07)
    for j in range(14):
        d.beam("rust",(x-.35,y-1.748,z+.32+j*.37),(x+.35,y-1.748,z+.32+j*.37),.05)
