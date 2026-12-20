"""Close-range metalwork and fittings for the five Manhattan landmarks.

Generated into the uncollided detail mesh, in metres. All mount points are
relative to the south threshold, with y increasing into the room. Equipment
stays on its existing collision footprint in ny_grand_halls / ny_streetfront.
"""
from math import cos, pi, radians, sin, tau
from random import Random

import ny_landmark_exteriors


# Relief insets and stamped marks are single faces on top of a solid backing.
# Avoid putting the backs of hundreds of small plaques into the mesh.
def _plate(d,m,x,y,z,w,h):
    d.surface(m,[(x+i*w/2,y,z+j*h/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
              [(0,1,2,3)])


def _disk(d,m,x,y,z,r,n=10):
    d.surface(m,[(x+r*cos(i*tau/n),y,z+r*sin(i*tau/n)) for i in range(n)],
              [tuple(range(n))])


def _arc(d,m,x,y,z,w,thick,lo=0,span=tau,steps=24):
    points = []
    for i in range(steps+1):
        a = lo+span*i/steps
        points += [(x+(w+t)*cos(a),y,z+(w+t)*sin(a)) for t in (0,thick)]
    d.surface(m,points,[(j,j+1,j+3,j+2) for j in range(0,2*steps,2)])


def _flex(d,a,b,drop,r=.025,m="rubber",n=8):
    def at(k):
        t = k/n
        return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,
                a[2]+(b[2]-a[2])*t-4*drop*t*(1-t))
    for i in range(n):
        d.beam(m,at(i),at(i+1),r)


def _portico(d,kind,x,y):
    # Stepped canopies were bolted into the original limestone after the blast.
    flat = kind=="flatiron"
    half = {"empire":3.42,"chrysler":3.42,"wtc":3.95,"flatiron":2.104}[kind]
    trim = "zinc" if kind in ("chrysler","wtc") else "brass"
    v = y-1.67
    for z,h,out,m in ((3.11,.11,-.07,"ink"),(3.22,.08,.03,trim),(3.41,.082,.09,"rust")):
        d.block(m,(x,v-out,z),(half*2+.43,.23,h))
    for i in range(-9,10):
        u = x+half*i/9
        d.block(trim,(u,v-.08,3.31),(.085,.18,.109))
        if i%3==1:
            _disk(d,"ink",u,v-.175,3.31,.029,6)
    for side in (-1,1):
        u = x+side*(half-.25)
        d.beam("rust",(u,y-.24,4.64),(u,v,3.44),.073)
        d.beam(trim,(u,y-.32,2.66),(u,v+.057,3.17),.125)
        for t in (.32,.68):
            d.beam("dark",(u,y-t*1.57,2.56+.58*t),(u,y-t*1.57,3.28),.062)
        d.block("concrete_dark",(u,y-.42,.52),(.73,.48,.82))
        d.block(trim,(u,y-.42,.95),(.77,.51,.1))
        for j in range(3):
            _plate(d,"grease",u,y-.665,.39+.16*j,.58,.054)
        # Inward facing back plate over the exit, visible on the return walk.
        d.block(trim,(x+side*(1.32 if flat else 1.82),y+.303,1.68),(.159,.112,3.22))
    d.block("patina",(x,y+.328,3.74),(1.41,.126,.55))
    d.sign("paper","EXIT",(x,y+.408,3.75),.265,"back")
    d.block("warm",(x,y+.411,3.46),(1.11,.072,.04))
    # Heavy power feed, unclipped at the west corner.
    _flex(d,(x-half,y-.47,4.58),(x-half+.51,v,3.37),.87,.042)
    if flat:
        # A cast arch and keystone under the nose of the rounded bay.
        for i in range(15):
            def p(k):
                return x+1.87*cos(k*pi/15),v-.27,3.42+.19*k*(15-k)/56
            d.beam("sandstone" if i!=7 else "ceramic",p(i),p(i+1),.29,.145)
        for s in (-1,1):
            u = x+1.72*s
            d.block("sandstone",(u,v+.05,3.34),(.41,.66,.24))
            d.beam("concrete",(u,v-.23,3.41),(u,v+.05,3.2),.22)
            for j in range(3):
                _disk(d,"brass",u+s*(j-1)*.131,v-.286,3.33,.05,8)
    elif kind=="chrysler":
        # The stainless winged badge repeats the sunburst on the crown.
        d.block("dark",(x,v-.162,3.36),(.86,.18,.59))
        for s in (-1,1):
            for j in range(3):
                d.beam(trim,(x+s*.35,v-.21,3.24+j*.12),
                       (x+s*(1.81+.37*j),v-.21,3.36+j*.12),.081,.069)
        _disk(d,"zinc",x,v-.266,3.36,.286,16)
        _disk(d,"oxblood",x,v-.27,3.36,.21,16)
        _arc(d,"warm",x,v-.277,3.36,.223,.021)
    elif kind=="empire":
        for j in range(-5,6):
            h = .23+.064*(5-abs(j))
            d.block("brass",(x+.201*j,v-.143,3.12+h/2),(.158,.15,h))
            _plate(d,"ink",x+.201*j,v-.224,3.15+h/2,.062,h*.55)
    else:
        for i in range(-5,5):
            u = x+i*.74
            d.surface("steel" if i%3 else "zinc",
                      [(u,v-.133,3.21),(u+.74,v-.133,3.21),(u+.37,v-.5,3.52),
                       (u+.37,v+.15,3.52)],[(0,1,2),(0,2,3),(2,1,3)])
    # Curtains of spalled enamel and failed fasteners below the corner plates.
    rng = Random("canopy/"+kind)
    for side in (-1,1):
        u = x+side*(half-.25)
        for j in range(5):
            t,h = u+rng.uniform(-.27,.27),rng.uniform(.09,.39)
            d.surface("rust" if j%2 else "soot",[(t,y-.671,.86),(t-.051,y-.671,.86-h),
                                                  (t+.03,y-.671,.86)],[(0,1,2)])


def _coffers(d,kind,x,y):
    # Cross rails sit below the slab and above the surviving light trays.
    # The rear of the triangular newsroom widens to accept the last frame.
    finish = {"empire":"brass","chrysler":"rust","wtc":"steel","flatiron":"wood"}[kind]
    for j in range(-2,3):
        v = y+j*2.92
        w = 7.6+j*2.62 if kind=="flatiron" else 12.4
        d.block(finish,(x,v,4.84),(w,.18,.32))
        d.block("dark",(x,v,4.675),(w+.08,.235,.057))
        for side in (-1,1):
            u = x+side*(w*.5-.21)
            d.block("rust",(u,v,4.785),(.31,.47,.43))
            if j>-2:
                t = u-(side*1.31 if kind=="flatiron" else 0)
                d.beam(finish,(u,v,4.85),(t,v-2.92,4.85),.18,.29)
    if kind=="empire":
        for j in range(4):
            v = y-4.38+j*2.92
            for i in (-1,0,1):
                u = x+3.04*i
                d.block("concrete_dark",(u,v,4.97),(2.46,2.39,.118))
                for s in (-1,1):
                    d.block("brass",(u+1.06*s,v,4.89),(.064,2.13,.071))
                    d.block("brass",(u,v+1.06*s,4.89),(2.13,.064,.071))
                d.block("brass",(u,v,4.87),(1.31,1.31,.11),rot=(0,0,45))
                d.block("ink",(u,v,4.805),(1.12,1.12,.06),rot=(0,0,45))
                d.block("ceramic" if (i+j)%3 else "warm",(u,v,4.76),(.62,.62,.047),rot=(0,0,45))
    else:
        for s in (-1,1):
            u = x+s*(2.31 if kind!="flatiron" else 1.64)
            for i in range(2):
                t = u+s*.18*i
                d.tube("steel" if i else "rust",(t,y-2.94,4.68),(t,y+6.2,4.68),.066)
            for j in range(4):
                d.block(finish,(u+s*.09,y-2.92+j*2.92,4.61),(.56,.13,.19))
            _flex(d,(u,y-.11,4.65),(u+s*.18,y+3.06,4.65),.61 if s==1 else .34)


def _clock(d,x,y,z):
    d.tube("rust",(x,y+.12,z),(x,y-.078,z),.475,20)
    _disk(d,"paper",x,y-.085,z,.433,28)
    _arc(d,"brass",x,y-.09,z,.398,.022)
    for i in range(12):
        t = pi*i/6
        _disk(d,"ink",x+.333*cos(t),y-.095,z+.333*sin(t),.032 if i%3==0 else .019,6)
    for u,h in ((.21,.24),(-.19,.06)):
        d.beam("dark",(x,y-.12,z),(x+u,y-.12,z+h),.032)
    d.tube("rust",(x,y-.098,z),(x,y-.15,z),.056)


def _empire(d,x,y,z):
    # The stepped sunburst is framed by a weathered brass proscenium.
    v = y+7.49
    for side in (-1,1):
        for j in range(3):
            u = x+side*(3.88+.124*j)
            d.block("brass",(u,v-.39,2.49),(.089,.26,4.75-j*.16))
        for j in range(2):
            u = x+side*(5.69+j*3.82)
            _clock(d,u,v-.26,4.28)
            for k in (-1,1):
                _plate(d,"ink",u+.79*k,v-.457,1.73,.265,2.61)
                _plate(d,"brass",u+.79*k,v-.463,1.73,.06,2.42)
            d.block("brass",(u-side*1.56,v-.22,1.52),(.32,.24,.87))
            for k in range(2):
                _disk(d,"warm" if k==1 and j==0 else "ink",u-side*1.56,v-.35,1.33+k*.34,.096)
        for j in range(3):
            u,t = x+4.78*side,y-6.45+5.31*j
            for h,w in ((.27,1.46),(.78,1.47),(1.68,1.19),(3.51,1.19),(4.14,1.21)):
                d.block("brass" if h>.75 else "steel",(u,t,h),(w,w,.062))
            for k in (-1,1):
                d.block("brass",(u-side*.69,t+k*.132,2.59),(.092,.046,1.71))
            for k in (-3,-2,2,3):
                d.block("dark",(u-side*.681,t,2.59+.231*k),(.101,.368,.043))
            for k in range(-2,3):
                d.block("concrete_dark",(u+k*.285,t-.836,4.49),(.145,.12,.155))
        for j in range(3):
            u = x+side*(2.52+.169*j)
            d.block("brass",(u,y+4.08,.71),(.069,.131,1.12))
    for i in range(48):
        a = i*pi/24
        def xy(r):
            return x+r*cos(a),y+.45+r*sin(a),z+.012
        d.strip("ink",xy(2.435),xy(2.61 if i%3==0 else 2.52),.042)
    for j,letter in enumerate("ENWS"):
        a = j*pi/2
        d.sign("brass",letter,(x+2.81*cos(a),y+.45+2.81*sin(a),z+.017),.232,"floor")
    # A grille on the counter, stacks of numbered tickets and an old desk mic.
    for h in (.225,.342,1.22):
        d.block("brass",(x,y+4.086,h),(6.08,.12,.05))
    for h in (.524,1.077):
        d.block("brass",(x,y+4.031,h),(4.63,.046,.029))
    for j in range(5):
        u = x-2.36+j*.21
        d.block("rust",(u,y+4.89,1.746),(.167,.24,.72))
        for k in range(4):
            _plate(d,"canvas" if (j+k)%4 else "ink",u,y+4.76,1.574+k*.127,.139,.092)
    d.tube("brass",(x-.39,y+4.52,1.395),(x-.39,y+4.52,1.45),.162,12)
    d.beam("steel",(x-.39,y+4.52,1.45),(x-.5,y+4.68,1.91),.048)
    d.block("dark",(x-.5,y+4.68,1.94),(.25,.18,.37),bevel=.052)
    for i in range(6):
        _plate(d,"zinc",x-.5,y+4.58,1.82+.046*i,.157,.016)
    d.tube("dark",(x+2.17,y+4.375,1.56),(x+2.17,y+4.295,1.56),.077,12)
    _arc(d,"brass",x+2.17,y+4.29,1.56,.054,.017)
    _flex(d,(x+1.98,y+4.55,1.69),(x+1.16,y+4.59,1.406),.068,.017)

def _chrysler(d,x,y,z):
    # Paired tire beads, locknuts, a tread around the surviving tyre and the
    # rim resting on its jack. Keep the stripped rear wheel easy to recognise.
    v = y+1.36
    for j in (-1,1):
        u = x+j*1.77
        for r,w,m in ((.112,.013,"steel"),(.312,.03,"zinc"),(.181,.018,"ink")):
            _arc(d,m,u,v-1.124,.67,r,w)
        if j>0:
            _arc(d,"fissure",u,v-1.088,.67,.398,.048)
            for k in range(26):
                a = tau*k/26
                d.block("rubber" if k%7 else "grease",
                        (u+.512*cos(a),v-.949,.67+.512*sin(a)),(.062,.278,.085),
                        rot=(0,-360*k/26,0))
        for k in range(6):
            a = k*pi/3
            d.tube("brass",(u+.072*cos(a),v-1.11,.67+.072*sin(a)),
                   (u+.072*cos(a),v-1.145,.67+.072*sin(a)),.023,6)
    for side in (-1,1):
        t = v+side*.924
        d.beam("steel",(x-1.088,t,.83),(x+.74,t,.83),.049)
        d.beam("zinc",(x-1.088,t,1.27),(x+.74,t,1.27),.043)
        for u in (x-.99,x+.48):
            d.beam("ink",(u,t,.81),(u-.073,t,1.23),.026)
        d.tube("rust",(x+.47,t,1.23),(x+.59,t+side*.22,1.52),.037)
        d.block("steel",(x+.59,t+side*.22,1.54),(.104,.31,.17),bevel=.038)
        d.beam("steel",(x-1.91,t,1.23),(x-1.89,t,1.84),.044)
        # Exposed ceramic exhausts wrap over the cracked front wing.
        for i in range(5):
            u = x+1.17+.201*i
            d.tube("steel",(u,v+.31*side,1.49),(u,v+.86*side,1.49),.055)
            d.tube("rust",(u,v+.86*side,1.49),(u-.11,v+1.08*side,1.35),.055)
        d.tube("steel",(x+.91,v+1.08*side,1.34),(x+2.17,v+1.08*side,1.34),.079)
        d.tube("rust",(x+.91,v+1.08*side,1.34),(x+.69,v+1.08*side,.64),.079)
        d.tube("steel",(x+.69,v+1.08*side,.64),(x-1.12,v+1.08*side,.64),.075)
    # Unit markings, small-arms hits, a canted steering column and a roof rack.
    _plate(d,"oxblood",x-.24,v-.911,1.044,.631,.31)
    d.sign("paper","P  06",(x-.24,v-.917,1.044),.168)
    for i in range(4):
        u,h = x-.92+.078*i,1.22-.063*i
        _disk(d,"ink",u,v-.951,h,.032,7)
        _arc(d,"rust",u,v-.955,h,.033,.014,steps=7)
    d.beam("dark",(x+.32,v-.4,1.24),(x-.011,v-.4,1.58),.078)
    def wheel(i):
        a = i*tau/14
        return x+.13*cos(a),v-.4+.238*sin(a),1.59+.198*cos(a)
    for i in range(14):
        d.beam("rubber",wheel(i),wheel(i+1),.04)
        if i%5==0:
            d.beam("zinc",(x,v-.4,1.59),wheel(i),.032)
    for j in (-1,1):
        d.block("rust",(x-.61,v+.63*j,2.13),(1.79,.083,.092),rot=(0,-3,0))
    for i in range(4):
        d.block("steel",(x-1.27+.45*i,v,2.16+.022*i),(.069,1.56,.078))
    # Hoist hook, chain block side plates and chipped striped safety decals.
    for j in (-1,1):
        u = x+j*3.79
        for k in (-1,1):
            d.block("steel",(u+.202*k,y+.941,2.39),(.073,.088,3.72))
        for k in range(3):
            a = u-.239+.155*k
            d.surface("ink",[(a+dx,y+.914,h) for dx,h in
                              ((0,2.046),(.071,2.046),(.22,2.537),(.149,2.537))],[(0,1,2,3)])
        for k in range(7):
            _disk(d,"ink",u,y+.932,.89+k*.46,.036,6)
        for k in (-1,1):
            d.tube("rust",(u+k*.35,y+.81,.56),(u+k*.35,y+.81,.7),.068,6)
    for i in range(-11,12):
        _disk(d,"rust",x+.341*i,y+1.043,4.41,.047,6)
    u,t = x+1.87,y+1.202
    _arc(d,"zinc",u,t,2.45,.134,.032,steps=14)
    d.tube("brass",(u,t+.05,2.45),(u,t-.067,2.45),.06,8)
    d.beam("steel",(u,t+.081,2.43),(u-.088,t+.081,2.191),.073)
    def hook(i):
        a = pi+.32*i
        return u+.088*cos(a),t+.081,2.191+.088*sin(a)
    for i in range(11):
        d.beam("rust",hook(i),hook(i+1),.05)
    _flex(d,(x-3.72,y+.937,4.21),(x+1.72,y+.994,4.29),.63,.041)
    # Oil dragged onto the slab beneath the drained engine, with a few splashes.
    rng = Random(720)
    for i in range(12):
        u = x+rng.uniform(.88,1.96)
        t = v+rng.uniform(-1.86,-.57)
        r = rng.uniform(.032,.54 if i<3 else .11)
        d.surface("grease" if i<3 else "soot",[(u+cos(a*pi/4)*r,t+sin(a*pi/4)*r*.67,z+.003+.0006*i)
                                                  for a in range(8)],[tuple(range(8))])


def _monitor(d,u,t,side,channel):
    # Follow the inclined glass of the original console, including the
    # direction of tilt on the far side. All graphics are on the glass.
    c,s = cos(radians(19)),sin(radians(19))
    def pixel(v,h,depth):
        return u+side*(.289-c*depth+s*h), t+v, 1.61+s*depth+c*h
    def rect(m,v,h,w,b,depth=.029):
        points = [pixel(v+i*w/2,h+j*b/2,depth) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        d.surface(m,points,[(3,2,1,0) if side>0 else (0,1,2,3)])
    rect("patina",-.28,.283,1.56,.045)
    rect("steel",-.28,-.334,1.56,.02)
    for j in range(11):
        rect("steel",-.99+.14*j,-.052,.009,.481)
    for j in range(5):
        rect("steel",-.291,-.256+.107*j,1.51,.009,.032)
    for j in range(12):
        h = .063+abs(sin(j*.62-channel))*.31
        rect("brass" if j%5 else "frost",-.99+.127*j,-.258+h/2,.069,h,.036)
    for j in range(7):
        rect("frost" if j==channel else "old_paint",.637,.278-.091*j,.081,.037)
        rect("zinc",.87,.278-.091*j,.256-j*.015,.024)
    for i in range(6):
        v = t-1+i*.39
        for k in range(3):
            d.block("steel" if (i+k)%5 else "rust",(u+side*(-.16+k*.133),v,1.225),(.086,.229,.051))


def _trade(d,x,y,z):
    # Model city. Slim window bands and a two-tower, suspended crossing
    # distinguish real landmarks in the cluster of anonymous block masses.
    v = y+1.23
    rng = Random(1776)
    for i in range(-4,5):
        u = x+i*.39
        for j in range(-2,3):
            h = rng.uniform(.18,.6)
            if (j-i)%4==1:
                continue
            t = v+j*.4
            if i==j==0:
                h = 1.29
                for k in (-1,1):
                    d.beam("frost",(u+k*.108,t-.135,1.07),(u,t-.135,2.36),.014)
            else:
                d.block("steel",(u,t,1.074+h),(.244,.277,.036))
                d.block("dark",(u+.029,t+.036,1.114+h),(.094,.089,.061))
            for k in range(1,int(h/.093)):
                _plate(d,"steel" if k%4 else "paper",u,t-.134,1.06+.093*k,.194,.026)
    t = v-1.37
    d.block("steel",(x,t,1.17),(2.57,.24,.073))
    for i in (-1,1):
        for j in (-1,1):
            d.block("zinc",(x+i*.704,t+j*.097,1.39),(.078,.062,.63))
        d.block("zinc",(x+i*.704,t,1.68),(.095,.264,.077))
    for side in (-1,1):
        p = t+side*.097
        _flex(d,(x-.704,p,1.7),(x+.704,p,1.7),.36,.023)
        for i in (-1,1):
            d.beam("steel",(x+i*.704,p,1.7),(x+i*1.254,p,1.17),.022)
        for j in range(1,8):
            a = j/8
            d.beam("steel",(x-.704+1.408*a,p,1.21),(x-.704+1.408*a,p,1.7-1.44*a*(1-a)),.013)
    for j in range(8):
        a,b = j*pi/4,(j+1)*pi/4
        def at(s,r,h):
            return x+r*cos(s),v+r*sin(s),h
        # Suspended ring junctions, an extra inner race and cabling.
        d.block("painted",at(a,2.62,3.68),(.37,.349,.452),rot=(0,0,45*j))
        d.beam("steel",at(a,2.19,3.72),at(b,2.19,3.72),.077)
        d.beam("brass",at(a,2.21,3.72),at(a,2.62,3.72),.091)
        for h in (.36,.76):
            d.beam("steel",at(a,1.95,h),at(b,1.95,h),.083)
        for k in range(4):
            t = (k+.5)/4
            u,w = ((1-t)*f(a)+t*f(b) for f in (cos,sin))
            d.block("steel",(x+u*1.914,v+w*1.914,.555),(.109,.089,.35),rot=(0,0,45*j+22.5))
        d.strip("painted",at(a,2.91,z+.007),at(b,2.91,z+.007),.089)
    for side in (-1,1):
        for j in range(2):
            _monitor(d,x+5.2*side,y-2.11+3.13*j,side,2+j*2+side)
        for k in range(3):
            u = x+side*(4.97+k*1.53)
            for j in range(8):
                _plate(d,"steel",u+.05,y+7.148,.43+j*.38,.228,.03)
        _flex(d,(x+side*3.71,y+7.29,4.55),(x+side*6.41,y+7.3,3.41),.64,.05)
    for k in range(19):
        _plate(d,"zinc",x+(k-9)*.381,y+7.12,1.04,.018,.184 if k%3==0 else .087)

def _flatiron(d,x,y,z):
    # Running relief plate. A torn top sheet is still held between the two
    # sprocket strips. Split the old full-width lines into shorter columns.
    u,v = x+1.63,y+2.59
    t = v-1.546
    for h in (1.896,2.162):
        _plate(d,"ink",u,t,h,1.86,.016)
    for side in (-1,1):
        for k in range(10):
            _disk(d,"rust",u+side*.965,t,2.13-.122*k,.021,6)
        _plate(d,"grease",u+side*.499,t,1.394,.012,.898)
        for i in range(6):
            _plate(d,"paper",u+side*.499,t-.005,1.78-.15*i,.048,.062)
            _plate(d,"grease",u+side*.691,t,1.711-.15*i,.245+.053*(i%2),.013)
    _plate(d,"canvas",u-.273,t-.011,1.59,.391,.422)
    _plate(d,"ink",u-.27,t-.014,1.59,.352,.389)
    for k in range(7):
        h = .125+.197*(k==3)+.026*(k%3)
        _plate(d,"paper",u-.395+k*.043,t-.019,1.423+h/2,.031,h)
    # Cast lettering, maintenance gauges, the height screw and ink reservoir.
    for side in (-1,1):
        a = u+1.31*side
        d.block("dark",(a,v-1.568,1.28),(.284,.091,1.14))
        for i in range(2):
            h = 1.531-.258*i
            _disk(d,"paper",a,v-1.62,h,.097,12)
            _arc(d,"brass",a,v-1.627,h,.092,.017,steps=12)
            d.beam("ink",(a,v-1.642,h),(a+.047*side,v-1.642,h+.053),.017)
        for k in range(4):
            _plate(d,"rust" if k%3 else "brass",a,v-1.62,.84+.078*k,.211,.038)
        for k in (-1,1):
            _disk(d,"zinc",a+.093*k,v-1.544,.526,.033,6)
        d.tube("steel",(a,v-.73,2.13),(a,v-.73,2.78),.071)
        for i in range(6):
            h = 2.313+i*.048
            d.tube("rust",(a,v-.73,h),(a,v-.73,h+.019),.082)
        d.beam("dark",(a-.232,v-.73,2.78),(a+.232,v-.73,2.78),.055)
        d.block("patina",(a,v-.106,2.82),(.33,.29,.728))
        d.block("rust",(a,v-.106,2.3),(.126,.165,.392))
        _flex(d,(a,v-.11,3.17),(a,v+.76,5.01),.28,.093)
        _flex(d,(a,v+.22,2.03),(a,v-.22,2.97),.21,.04)
        for i in range(5):
            d.block("brass",(a+.031*side,v-1.69+.667*i,.34),(.075,.047,.14))
    for i in range(14):
        angle = i*pi/7
        d.block("steel",(u-1.69,v-.97+.611*cos(angle),1.16+.611*sin(angle)),
                (.131,.143,.076),rot=(i*180/7,0,0))
    d.tube("wood",(u-1.61,v-1.588,1.16),(u-1.993,v-1.588,1.16),.044,10)
    # A strip of waste copy falls out of the delivery tray onto the floor.
    path = [(v-2.49,.93),(v-2.83,.97),(v-2.98,.583),(v-3.34,.284),(v-3.85,.135)]
    corners = [(u+.442+.041*i+s,t,h) for i,(t,h) in enumerate(path) for s in (-.236,.236)]
    d.surface("canvas",corners,[(k+1,k,k+2,k+3) for k in range(0,8,2)])
    for i in range(5):
        d.beam("grease",(u+.351,v-2.882-i*.022,.892-.057*i),
               (u+.653,v-2.882-i*.022,.892-.057*i),.015)
    # Brass drawer pulls, paper indices and loose type below the copy board.
    for j in range(3):
        a,b = x-4.62-j*1.52,y+2+j*3.21
        for k in range(3):
            t = a-.89+.89*k
            for i in range(6):
                h = .37+.31*i
                r = b-.754-.088*((j*5+i*7+k*3)%5==1)
                _plate(d,"brass",t-.28,r,h,.193,.109)
                _plate(d,"paper",t-.28,r-.004,h,.162,.076)
                _plate(d,"ink",t-.28,r-.008,h,.131-.019*(i%3),.022)
                for s in (-1,1):
                    _disk(d,"dark",t+s*.103,r-.039,h,.021,6)
        for k in range(2):
            t = a+.533-k
            d.block("dark",(t,b,2.199),(.891,.689,.068))
            for i in range(6):
                d.block("steel" if (i+j)%3 else "brass",(t-.34+i*.137,b,2.278),
                        (.112,.605,.101),rot=(0,0,i%3-1))
    for j in range(18):
        t,h = x-3.53+(j%9)*.87,1.46+j//9*1.07
        _disk(d,"oxblood",t,y+8.49,h+.408,.041,8)
        if not j%3:
            _plate(d,"shale",t-.13,y+8.479,h-.047,.292,.378)
    for k in range(3):
        v = y+2.21*k
        for i in (-1,1):
            d.block("wood",(x+i*2.66,v,4.82),(.196,1.81,.36))
            d.block("brass",(x+i*2.66,v+.62,4.62),(.24,.18,.172))


def _camera(d,x,y):
    # Battery, viewfinder hood, screen raster, follow-focus, zoom grip and
    # the folded matte box on the stage side of the camera.
    d.block("steel",(x,y-.419,1.71),(.536,.053,.249))
    d.block("ink",(x,y-.458,1.715),(.321,.045,.213))
    _plate(d,"patina",x,y-.485,1.715,.271,.165)
    for i in range(5):
        _plate(d,"ink" if i!=1 else "paper",x,y-.491,1.66+i*.023,.18-.012*i,.009)
    for s in (-1,1):
        for j in range(3):
            _disk(d,"brass" if j!=1 else "rubber",x+s*.206,y-.451,1.65+j*.058,.022,8)
        d.block("rust",(x+s*.296,y,1.738),(.072,.535,.239))
        for j in range(6):
            d.block("ink",(x+s*.337,y-.191+.079*j,1.748),(.025,.036,.151))
        d.block("dark",(x+s*.254,y+.648,1.75),(.037,.317,.468),rot=(0,0,-s*15))
        d.block("steel",(x,y+.648,1.75+s*.238),(.526,.308,.025))
        d.beam("steel",(x+s*.189,y,1.941),(x+s*.189,y,2.095),.049)
    d.beam("rubber",(x-.189,y,2.095),(x+.189,y,2.095),.078)
    for k,m in enumerate(("steel","ink","rust")):
        d.tube(m,(x,y+.407+.072*k,1.75),(x,y+.462+.072*k,1.75),.189,12)
    d.tube("blue",(x,y+.65,1.75),(x,y+.677,1.75),.132,14)
    d.tube("ink",(x,y+.674,1.75),(x,y+.686,1.75),.076,10)
    d.tube("steel",(x,y,1.406),(x,y,1.57),.169,10)
    d.beam("dark",(x-.189,y,1.528),(x-.482,y-.533,1.344),.053)
    d.beam("rubber",(x-.478,y-.527,1.347),(x-.55,y-.711,1.263),.081)
    _flex(d,(x-.271,y-.317,1.733),(x-.55,y-.698,1.269),.18,.022)
    _flex(d,(x-.274,y+.252,1.72),(x-.389,y+.47,.148),.146,.037)
    for i in range(3):
        a = i*tau/3
        u,v = x+.58*cos(a),y+.58*sin(a)
        d.tube("rubber",(u,v,.141),(u,v,.211),.083)
        d.beam("steel",(x,y,.71),(x+.356*cos(a),y+.356*sin(a),.704),.039)
    d.tube("rust",(x,y,.634),(x,y,1.41),.039)


def _times(d,x,y,z):
    # Street marquee. A guard cage, drained junction boxes and patched
    # copper leads on both sides of the illuminated sign skeleton.
    a = y-8.58
    for s in (-1,1):
        u = x+2.224*s
        d.block("rust",(u,a-.236,1.48),(.265,.219,2.38))
        for h in (.45,1.42,2.37):
            d.block("steel",(u,a-.35,h),(.338,.122,.16))
            _disk(d,"rust",u,a-.418,h,.059,6)
        v = x+s*8.9216
        d.block("painted",(v,a-1.178,1.32),(.866,.364,1.44))
        _plate(d,"ink",v,a-1.367,1.32,.736,1.279)
        for i in range(7):
            _plate(d,"steel" if i!=4 else "rust",v,a-1.374,1.669-.121*i,.58,.071)
        d.tube("rust",(v,a-1.19,1.83),(v,a-1.19,2.94),.108)
        _flex(d,(v,a-1.186,2.44),(v-s*2.637,a-1.8,2.904),.571,.066)
        for h in (6,13,24):
            u = x+s*8.03
            for j in range(8):
                _plate(d,"ink",u,a-2.179,h-1.776+j*.489,.827,.245)
                for k in range(4):
                    _plate(d,"rust" if (j+k)%5 else "fault_amber",
                           u-.316+.21*k,a-2.185,h-1.776+j*.489,.108,.092)
            d.block("steel",(u+s*.71,a-2.252,h),(.183,.196,5.41))
    for j in range(-5,6):
        u = x+j*1.788
        d.beam("rust",(u,a+.032,3.61),(u,a-2.332,2.794),.111)
        d.beam("steel",(u,a-.053,2.711),(u,a-2.623,2.711),.114)
    # Suspended plate truss and independently hung studio lamps.
    for j in range(3):
        v = y+.63+2.6*j
        for k in (4.18,4.57):
            d.block("steel",(x,v,k),(14.21,.117,.122))
        for i in range(20):
            u = x-7.05+.705*i
            d.beam("zinc" if i%7 else "rust",(u,v,4.18+.39*(i%2)),
                   (u+.705,v,4.57-.39*(i%2)),.071)
        for s in (-1,1):
            u = x+s*(2.96+.87*j)
            d.beam("dark",(u,v,4.86),(u,v,3.81),.095)
            d.tube("dark",(u,v-.31,3.76),(u,v+.279,3.76),.289,10)
            d.tube("steel",(u,v-.35,3.76),(u,v-.27,3.76),.306,10)
            _disk(d,"warm" if (s+j)%3 else "ink",u,v-.357,3.76,.191,12)
            _arc(d,"brass",u,v-.36,3.76,.227,.023,steps=12)
            for k in (-1,1):
                d.block("ink",(u+.286*k,v-.396,3.76),(.041,.27,.443),rot=(0,0,26*k))
            _flex(d,(u,v+.12,3.88),(u+s*1.262,v,4.51),.576,.035)
    for u,v in ((x-2.62,y-1.3),(x+2.91,y-4.56)):
        _camera(d,u,v)
        s = 1 if u>x else -1
        for i in range(6):
            def point(k):
                return u-.389+s*k*.812,v+.47+.39*sin(k*2),z+.017
            d.beam("rubber",point(i),point(i+1),.031)
    # The surviving monitors carry test cards and intermittent sync bars.
    for i in range(-3,4):
        u = x+1.33*i
        for j in range(3):
            h = 1.05+1.02*j
            t = y+7.268
            _disk(d,"signal" if (i+j)%7==0 else "brass",u+.527,t,h-.416,.033)
            if (i+j*2)%5==0:
                for k,m in enumerate(("canvas","old_paint","patina","olive","oxblood","painted","ink")):
                    _plate(d,m,u-.441+k*.147,t-.005,h+.049,.147,.526)
                _plate(d,"frost",u-.29,t-.009,h-.264,.39,.036)
            elif (i+j)%3==0:
                for k in range(8):
                    _plate(d,"soot" if k%3 else "zinc",u,t-.005,h-.292+.085*k,.86,.023)
    for h in (.393,1.379):
        d.block("ink",(x,y+3.206,h),(5.511,.099,.09))
        _plate(d,"brass",x,y+3.147,h,5.38,.029)
    for side in (-1,1):
        for i in range(5):
            u = x+side*(2.06+i*.134)
            d.block("brass",(u,y+3.193,.873),(.068,.116,.734+i*.064))
        u = x+side*.65
        d.tube("dark",(u,y+3.7,1.55),(u,y+3.7,1.618),.155,12)
        d.tube("steel",(x+side,y+3.792,2),(x+side,y+3.672,2),.085,10)
        _disk(d,"ink",x+side,y+3.665,2,.066)
        for k in range(3):
            _plate(d,"zinc",x+side,y+3.662,1.965+.035*k,.085,.012)
    d.block("ink",(x,y+1.126,.21),(15.48,.064,.126))
    for j in range(-6,7):
        _plate(d,"brass" if abs(j)<5 else "warm",x+j*1.174,y+1.088,.207,.997,.034)


def build(d,kind,x,y,z):
    # Recover the same local centres as ny_grand_halls and _times. The hood
    # of the Flatiron entrance is inset behind the projected rounded prow.
    offsets = {"empire":9.5,"chrysler":9.5,"wtc":9.65,"flatiron":8.055,"times":8.58}
    mid = y+offsets[kind]
    ny_landmark_exteriors.build(d,kind,x,mid)
    if kind!="times":
        _portico(d,kind,x,y)
        _coffers(d,kind,x,mid)
    {"empire":_empire,"chrysler":_chrysler,"wtc":_trade,
     "flatiron":_flatiron,"times":_times}[kind](d,x,mid,z)
