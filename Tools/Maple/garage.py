"""The detached coach house at the end of the narrow garden drive."""
from math import atan, atan2, cos, degrees, hypot, pi, sin, tau
from random import Random


X = 7.7
FRONT = 6.10
EAVE = 2.84
RISE = .465
SIDING = "wood#e2d3bb"
TRIM = "wood#f1e7d5"
FRAME = "wood#b0997c"
PANEL = "wood#977f65"
ENAMEL = "metal#365453"


def _rake(g, mat, x, y, z, dx, dz, depth, width):
    """Lengthwise rail in the XZ plane."""
    g.box(mat, (x,y,z), (hypot(dx,dz),depth,width), .003,
          (0,-degrees(atan2(dz,dx)),0))


def _shell(g):
    g.solid((X,9.05,1.43),(4,5.9,2.86))
    g.box("stone",(X,9.05,.134),(4.03,5.93,.268),.008)
    g.box("wood#7f6f5a",(X,9.05,1.52),(3.953,5.854,2.60))
    for side in (-1,1):
        x = X+1.988*side
        y = 9.05+2.938*side
        # Each board has a separate lap and a small nose in front of the one below.
        for i in range(16):
            z = .278+i*.165
            g.box(SIDING,(x,9.05,z),(.026,5.87,.168),.002,(0,-5*side,0))
            if side>0:
                g.box(SIDING,(X,y,z),(3.94,.026,.168),.002,(5*side,0,0))
            else:
                for s in (-1,1):
                    g.box(SIDING,(X+1.77*s,y,z),(.42,.026,.168),.002,(-5,0,0))
        # Cut the ends of the lap siding to the pitch. A full rectangular
        # course here would poke through the shingles at both corners.
        for j in range(6):
            low = EAVE-.012+j*.165
            high = min(low+.164,EAVE+2*RISE-.008)
            a = min(2,(EAVE+2*RISE-low)/RISE)
            b = (EAVE+2*RISE-high)/RISE
            verts = [(X+s*w,y+v+side*t,h)
                     for v in (-.015,.015)
                     for s,w,h,t in ((-1,a,low,.007),(1,a,low,.007),
                                     (1,b,high,-.007),(-1,b,high,-.007))]
            g.mesh(SIDING,verts,[(0,1,2,3),(7,6,5,4),(4,5,1,0),
                                 (5,6,2,1),(6,7,3,2),(7,4,0,3)])
        for end in (-1,1):
            g.box(TRIM,(X+end*1.969,y,1.536),(.131,.085,2.618),.005)
            g.box(TRIM,(x,9.05+2.877*end,1.536),(.085,.144,2.618),.005)
        g.box(TRIM,(x,9.05,2.748),(.145,5.924,.184),.006)
        g.box(TRIM,(X,y,2.744),(4.073,.097,.197),.006)
    # Louvered ridge vent.
    g.box("black",(X,6.06,3.169),(.44,.056,.401),.007)
    for s in (-1,1):
        g.box(TRIM,(X+s*.224,6.022,3.169),(.044,.068,.454),.004)
        g.box(TRIM,(X,6.023,3.169+s*.217),(.51,.068,.045),.004)
    for n in range(6):
        g.box(FRAME,(X,6.035,3.007+n*.062),(.406,.053,.037),.002,(26,0,0))


def _roof(g):
    ridge = EAVE+2*RISE
    run = 2.23
    k = hypot(1,RISE)
    rng = Random(50170)
    for side in (-1,1):
        a = degrees(atan(RISE))*side
        rot = (0,a,0)
        x = X+run*side/2
        z = ridge-run*RISE/2
        g.box("shingle",(x,9.05,z),(run*k,6.46,.118),.005,rot)
        # Stagger the tabs and vary each course within the same slate family.
        for row in range(14):
            u = (row+.5)*run/14
            pos = 5.818
            i = 0
            while pos < 12.27:
                w = min(.188 if not i and row%2 else .376,12.282-pos)
                mat = rng.choice(("shingle","shingle#534e4a","shingle#6b625a","shingle#5c5352"))
                g.box(mat,(X+side*u,pos+w*.5,ridge-u*RISE+.071),
                      (run*k/14+.002,w-.003,.024),0,(0,a+2*side,0))
                pos += w
                i += 1
        for y in (5.815,12.285):
            _rake(g,TRIM,x,y,z-.047,run,-side*run*RISE,.098,.173)
            _rake(g,"shingle",x,y,z+.057,run,-side*run*RISE,.111,.052)
        g.box(TRIM,(X+run*side,9.05,EAVE-.158),(.097,6.52,.194),.006)
        g.box("steel",(X+2.307*side,9.05,EAVE-.127),(.096,6.49,.107),.015)
        # End returns and downpipes.
        x = X+2.081*side
        for y in (6.26,11.84):
            g.rod("cream",(x,y,.193),(x,y,2.446),.041)
            g.rod("cream",(x,y,2.446),(X+2.31*side,y,2.689),.042)
            g.rod("cream",(x,y,.193),(X+side*2.237,y,.055),.041)
            for h in (.262,1.346,2.378):
                g.rod("steel",(x,y,h),(x,y,h+.037),.048)
    g.box("shingle#474241",(X,9.05,ridge+.073),(.135,6.60,.081),.033)


def _coach_doors(g):
    g.box("iron",(X,6.057,1.311),(3.184,.079,2.622),.003)
    for s in (-1,1):
        g.box(TRIM,(X+s*1.652,6.047,1.377),(.144,.161,2.716),.005)
        g.box(FRAME,(X+s*1.598,5.983,1.302),(.043,.056,2.593),.003)
    g.box(TRIM,(X,6.035,2.647),(3.455,.187,.157),.012)
    g.box(TRIM,(X,5.971,2.739),(3.59,.177,.061),.009)
    # A separate recessed top light, inset panel and crossed braces for
    # each quarter of the carriage door. Keep the central split legible.
    for k in range(4):
        x = X+.78*(k-1.5)
        g.box(PANEL,(x,6.006,1.288),(.772,.059,2.546),.005)
        for i in range(5):
            g.box("wood#9f8569",(x+.128*(i-2),5.975,1.031),
                  (.123,.016,1.843),.001)
        for s in (-1,1):
            g.box(FRAME,(x+.351*s,5.957,1.29),(.07,.051,2.556),.004)
            _rake(g,FRAME,x,5.95,.553,.632,s*.856,.035,.043)
        for h in (.082,1.023,2.038,2.494):
            g.box(FRAME,(x,5.951,h),(.673,.053,.117),.004)
        for i in range(3):
            for j in range(2):
                u,v = x+.205*(i-1),2.185+j*.159
                g.box("glow",(u,5.963,v),(.196,.012,.147))
                g.box("glass",(u,5.948,v),(.196,.006,.147))
        for s in (-1,1):
            g.box(FRAME,(x+.103*s,5.935,2.267),(.017,.032,.353),.001)
        g.box(FRAME,(x,5.933,2.265),(.646,.032,.018),.001)
    for s in (-1,1):
        for h in (.344,1.855):
            g.box("iron",(X+s*1.42,5.91,h),(.268,.034,.049),.004)
            g.box("iron",(X+s*1.297,5.909,h),(.062,.038,.062),.004,(0,45,0))
            for u in (1.297,1.364,1.47):
                g.rod("steel",(X+s*u,5.919,h),(X+s*u,5.884,h),.011,n=6)
        x = X+s*.092
        g.box("iron",(x,5.916,1.114),(.046,.024,.27),.006)
        g.rod("iron",(x,5.843,1.034),(x,5.843,1.194),.013,n=8)
        for h in (1.034,1.194):
            g.rod("iron",(x,5.84,h),(x,5.917,h),.016,n=8)


def _lantern(g,x):
    g.box("iron",(x,6.036,2.29),(.142,.062,.247),.01)
    g.box("iron",(x,5.952,2.425),(.041,.191,.029),.004)
    g.box("glow",(x,5.94,2.30),(.089,.089,.213),.014)
    for j in (-1,1):
        g.box("iron",(x,5.94,2.30+.118*j),(.169,.169,.037),.005)
        for k in (-1,1):
            g.box("iron",(x+.065*j,5.94+.065*k,2.30),(.012,.012,.231),.002)
    g.rod("iron",(x,5.94,2.434),(x,5.94,2.502),.133,.04,n=4)
    g.ell("brass",(x,5.94,2.513),(.021,.021,.033),n=8,rings=5)


def _ring(g,mat,x,y,z,r,s,n=32,m=7):
    """Tube swept in the vertical, wall-parallel plane."""
    points,faces = [],[]
    for i in range(n):
        a = tau*i/n
        for j in range(m):
            b = tau*j/m
            u = r+s*cos(b)
            points.append((x+s*sin(b),y+u*cos(a),z+u*sin(a)))
            f = i*m
            q = (i+1)%n*m
            k = (j+1)%m
            faces.append((f+j,q+j,q+k,f+k))
    g.mesh(mat,points,faces,smooth=True)


def _bicycle(g):
    # A step-through frame, narrow tyres and a leather saddle. The handlebars
    # stop just short of the wall, leaving the drive clear beside the pedals.
    x = 5.329
    h = .349
    for y in (.871,1.968):
        _ring(g,"black",x,y,h,.324,.025,36,8)
        _ring(g,"steel",x,y,h,.297,.011,36,6)
        g.rod("steel",(x-.062,y,h),(x+.062,y,h),.027,n=10)
        for i in range(28):
            a = tau*i/28
            g.rod("steel",(x+(-1)**i*.021,y,h),
                  (x,y+.299*cos(a),h+.299*sin(a)),.0018,n=4)
    for y1,z1,y2,z2,r in ((1.52,.311,1.697,.862,.021),(.966,.691,1.026,.914,.027),
                           (1.018,.845,1.66,.736,.021),(.976,.704,1.52,.311,.025)):
        g.rod(ENAMEL,(x,y1,z1),(x,y2,z2),r,n=10)
    for side in (-1,1):
        d = x+.045*side
        g.rod(ENAMEL,(d,.871,h),(x,.972,.703),.011,.018,n=7)
        g.rod(ENAMEL,(d,1.968,h),(x,1.659,.757),.011,.016,n=7)
        g.rod(ENAMEL,(d,1.968,h),(x,1.52,.311),.014,n=7)
        g.rod("iron",(d,1.968,h),(d,1.968,.742),.007,n=6)
        g.rod("iron",(d,1.697,.786),(d,1.807,.742),.007,n=6)
    for i in range(5):
        g.rod("iron",(x+(i-2)*.022,1.793,.742),
              (x+(i-2)*.022,2.223,.742),.005,n=6)
    g.box("rust",(x,2.205,.704),(.084,.026,.064),.012)
    g.rod("steel",(x,1.69,.83),(x,1.725,.937),.016)
    g.ell("leather",(x,1.697,.944),(.103,.149,.042),n=12,rings=6)
    g.ell("leather",(x,1.568,.934),(.043,.106,.031),n=10,rings=5)
    # Headset, swept bars and cables.
    g.rod("steel",(x,1.02,.88),(x,1.065,1.022),.017,n=8)
    g.rod("steel",(x,1.022,1.007),(x,.923,1.04),.019,n=8)
    for side in (-1,1):
        p = (x+side*.157,.945,1.059)
        q = (x+side*.267,1.048,1.073)
        g.rod("steel",(x,.923,1.04),p,.016,n=9)
        g.rod("leather",p,q,.021,n=10)
        g.rod("iron",p,(q[0],q[1]-.071,q[2]-.037),.007,n=6)
        path = [p,(x+.12*side,.842,.988),(x+.06*side,.852,.797),(x,.973,.692)]
        for a,b in zip(path,path[1:]):
            g.rod("black",a,b,.004,n=5)
    g.rod("iron",(x,.923,1.04),(x,.923,1.102),.011,n=8)
    g.rod("steel",(x,.922,1.095),(x,.855,1.095),.027,.044,n=12)
    g.rod("ivory",(x,.855,1.095),(x,.844,1.095),.037,n=12)
    # Bottom bracket, chain, sprockets and pedals.
    _ring(g,"steel",x+.045,1.52,.311,.092,.009,n=18,m=5)
    g.rod("steel",(x-.09,1.52,.311),(x+.09,1.52,.311),.024,n=8)
    for side in (-1,1):
        d = x+.089*side
        p = (d,1.52+.107*side,.311+.101*side)
        g.rod("steel",(d,1.52,.311),p,.012,n=7)
        g.box("black",(p[0]+.039*side,p[1],p[2]),(.093,.067,.025),.005)
        g.rod("iron",(x+.045,1.52,.311+.09*side),(x+.045,1.968,h+.026*side),
              .006,n=5)
    g.rod("steel",(x,1.68,.324),(x+.136,1.766,0),.009,n=6)
    g.solid((x,1.418,.428),(.142,1.68,.856))


def _hose(g):
    green = "paint#3c5e4a"
    g.box("iron",(5.063,3.08,.78),(.066,.202,.246),.006)
    g.rod("steel",(5.077,3.08,.78),(5.298,3.08,.78),.047,n=8)
    for i in range(2):
        x = 5.104+i*.193
        g.rod(ENAMEL,(x,3.08,.78),(x+.017,3.08,.78),.248,n=22)
        _ring(g,"iron",x,3.08,.78,.244,.013,24,5)
    for i in range(6):
        _ring(g,green,5.13+i*.029,3.08,.78,.228,.015,26,6)
    g.rod("brass",(5.309,3.08,.78),(5.331,3.08,.78),.051,n=8)
    g.rod("iron",(5.331,3.08,.78),(5.331,3.227,.69),.011,n=8)
    g.rod("walnut",(5.331,3.227,.69),(5.4,3.227,.69),.016,n=8)
    path = [(5.223,3.291,.79),(5.223,3.34,.634),(5.197,3.396,.397),
            (5.165,3.468,.335),(5.162,3.599,.348),(5.161,3.689,.506),
            (5.16,3.71,.731)]
    for p,q in zip(path,path[1:]):
        g.rod(green,p,q,.017,n=7)
    g.rod("brass",(5.024,3.71,.774),(5.16,3.71,.774),.026)
    g.rod("brass",(5.16,3.71,.691),(5.16,3.71,.794),.024)
    g.rod("steel",(5.108,3.71,.771),(5.108,3.71,.834),.011)
    g.rod("rust",(5.045,3.71,.834),(5.171,3.71,.834),.012)


def garage(g):
    _shell(g)
    _roof(g)
    _coach_doors(g)
    for x in (5.95,9.45):
        _lantern(g,x)
    _bicycle(g)
    _hose(g)
