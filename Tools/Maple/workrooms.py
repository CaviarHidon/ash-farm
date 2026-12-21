"""Furniture in metres relative to the near left corner of each room."""
from math import cos, sin, pi
from random import Random


def _pipe(g, pts, radius, mat="brass", n=8):
    for a, b in zip(pts, pts[1:]):
        g.rod(mat, a, b, radius, n=n)


def _pot(g, x, y, z, size=.18, blooms=False, mat="ivory"):
    # Wheel-thrown foot, flared lip and individual arching sprigs.
    r = size * .52
    for h, v, a, b in [(0,.1,.57,.7),(.1,.53,.7,1),(.53,.87,1,.76),(.87,1,.76,.84)]:
        g.rod(mat,(x,y,z+size*h),(x,y,z+size*v),r*a,r*b,n=15)
    z += size
    g.rod("walnut",(x,y,z),(x,y,z+.002),.72*r)
    for i in range(13):
        ang = i*2.4
        reach = (.7+(.42 if i%3==0 else 0))*size
        dx,dy = cos(ang)*reach,sin(ang)*reach
        h = size*(.72+.27*(i%5)+.37*blooms)
        p = x+dx,y+dy,z+h
        g.rod("olive",(x,y,z),p,size*.016,n=5)
        for s in (.57,.84):
            g.ell(("leaf","olive","sage")[i%3], (x+dx*s,y+dy*s,z+h*s),
                  (size*.39,size*.138,size*.044), (15,-23,ang*180/pi), n=6,rings=4)
        if blooms:
            g.ell(("cream","ivory","linen")[i%3],p,(size*.22,size*.19,size*.175),n=7,rings=4)


def _blind(g, x, y, z, width, left=False):
    """Folded Roman shade raised over the glazing."""
    b = g.box
    def piece(mat, dx, dy, dz, w, d, h):
        center = (x+dy,y+dx,z+dz) if left else (x+dx,y-dy,z+dz)
        b(mat,center,(d,w,h) if left else (w,d,h),.009)
    piece("oak",0,.087,.094,width+.03,.084,.054)
    for i in range(5):
        piece("linen",0,.094-i*.012,.044-i*.046,width,.057,.074)
    for i in (-1,1):
        piece("linen#ac9678",i*(width*.5-.087),.138,-.041,.027,.012,.223)


def _mug(g,x,y,z):
    g.rod("cream",(x,y,z),(x,y,z+.099),.04,.047,n=16)
    g.rod("walnut",(x,y,z+.099),(x,y,z+.1),.041,n=16)
    _pipe(g,[(x+.042+.036*sin(i*pi/8),y,z+.05+.036*cos(i*pi/8)) for i in range(9)],.006,"cream")


def _tap(g,x,y,z,h=.345,left=False):
    def pos(u,v,w):
        return (x+v*h,y+u*h,z+w*h) if left else (x+u*h,y-v*h,z+w*h)
    _pipe(g,[pos(0,0,0)]+[pos(0,.29-.29*cos(i*pi/12),.71+.29*sin(i*pi/12)) for i in range(13)]
          +[pos(0,.58,.6)],.044*h)
    g.rod("brass",pos(0,.58,.66),pos(0,.58,.53),.068*h)
    for i in (-.49,0,.49):
        g.rod("brass",pos(i,0,0),pos(i,0,.06),.115*h,.09*h)
        if i:
            g.rod("brass",pos(i,0,.03),pos(i,0,.29),.07*h,.044*h)
            g.rod("brass",pos(i*.88,0,.3),pos(i*1.57,0,.3),h*.035,h*.05)


def _knob(g,x,y,z,left=False):
    p = (x+.033,y,z) if left else (x,y-.033,z)
    g.rod("brass",(x,y,z),p,.009,n=7)
    g.ell("brass",p,(.018,)*3,n=8,rings=4)


def _front(g,x,y,z,w,h,mat="cream",handle=0,left=False):
    # Raised frame around a recessed cabinet panel. Zero denotes a drawer.
    def panel(u,v,d,a,b,t):
        center = (x+d,y+u,z+v) if left else (x+u,y-d,z+v)
        g.box(mat,center,(t,a,b) if left else (a,t,b))
    rail = min(.061,.19*h)
    panel(0,0,0,w,h,.024)
    for i in (-1,1):
        panel(i*(w-rail)*.5,0,.019,rail,h,.016)
        panel(0,i*(h-rail)*.5,.019,w-rail*2,rail,.016)
    u = (w*.5-.05)*handle
    v = min(.62,h*.5-.09)*(-1 if z>1.5 else 1) if handle else 0
    if left:
        _knob(g,x+.025,y+u,z+v,True)
    else:
        _knob(g,x+u,y-.025,z+v)


def _chair(g,x,y,height=.44,facing=-1):
    # Seat faces away from the sign of 'facing', towards table.
    top = height+.38
    g.box("oak",(x,y,height-.036),(.422,.40,.052),.017)
    g.box("linen",(x,y,height+.002),(.412,.39,.052),.023)
    for a in (-1,1):
        for b in (-1,1):
            g.rod("wood",(x+.202*a,y+.201*b,.011),(x+.168*a,y+.15*b,height-.05),.016,.025,n=8)
        g.rod("oak",(x+.178*a,y+.156*facing,height-.05),
              (x+.197*a,y+.223*facing,top),.02,n=8)
        g.rod("wood",(x+.19*a,y-.18,height*.34),(x+.19*a,y+.18,height*.34),.015,n=8)
    for i in range(-2,3):
        g.rod("oak",(x+.065*i,y+.163*facing,height),(x+.065*i,y+.21*facing,top-.041),.011,n=7)
    g.rod("oak",(x-.19,y-.18*facing,height*.31),(x+.19,y-.18*facing,height*.31),.017)
    g.box("oak",(x,y+.218*facing,top-.03),(.434,.04,.093),.017)


def _cloth(g,x,y,z,mat="olive",width=.31):
    # Cloth follows a quarter turn over a rail then forms loose pleats.
    vertices,faces = [],[]
    profile = [(0,-.075),(.002,-.035),(.01,-.01),(.028,0),(.046,-.012),
               (.057,-.053),(.064,-.148),(.059,-.275),(.065,-.382),(.067,-.404)]
    for j,(v,h) in enumerate(profile):
        for i in range(21):
            u = i/20
            vertices.append((x+(u-.5)*width,y-v-.012*cos(u*24+h),
                             z+h+.012*sin(u*19)*(-h*2+.1)))
            if i*j:
                k = len(vertices)-1
                faces.append((k-22,k-1,k,k-21))
    count = len(vertices)
    edges = tuple(range(21)) + tuple(range(41,210,21)) + tuple(range(208,188,-1)) + tuple(range(168,0,-21))
    shell = [tuple(i+count for i in reversed(face)) for face in faces]
    shell.extend((a,b,b+count,a+count) for a,b in zip(edges,edges[1:]+edges[:1]))
    g.mesh(mat,vertices+[(u,v+.004,w-.002) for u,v,w in vertices],faces+shell)


def _bottle(g,x,y,z,mat,h=.17):
    g.rod(mat,(x,y,z),(x,y,z+h*.76),.029,.03)
    g.rod(mat,(x,y,z+h*.76),(x,y,z+h*.86),.03,.013)
    g.rod("brass",(x,y,z+h*.86),(x,y,z+h),.015)
    g.rod("linen",(x,y,z+h*.17),(x,y,z+h*.62),.031)


def kitchen(g):
    b,r,e = g.box,g.rod,g.ell
    _blind(g,2.8,5.15,2.35,2.34)
    _blind(g,0,1.95,2.35,1.44,True)
    # L-shaped perimeter with apron sink, dishwasher and white shaker doors.
    for center,dims in [((2.19,4.854,.452),(4.31,.55,.79)),((.31,2.66,.452),(.55,3.9,.79))]:
        b("cream",center,dims)
        g.solid(center,(dims[0],dims[1],.904))
    b("oak",(2.19,4.875,.048),(4.31,.47,.097))
    b("oak",(.29,2.66,.048),(.46,3.84,.097))
    b("marble",(.35,2.61,.874),(.63,3.8,.055),.008)
    for x,w in ((1.227,2.384),(3.955,.99)):
        b("marble",(x,4.82,.874),(w,.63,.055),.008)
    b("marble",(2.94,5.04,.874),(1.05,.19,.055),.008)
    b("ivory",(2.94,4.73,.775),(1.06,.455,.186),.032)
    b("steel",(2.94,4.74,.87),(.96,.377,.008),.004)
    b("ivory",(2.94,4.74,.88),(.89,.318,.016),.007)
    _tap(g,2.94,5.024,.901)
    _cloth(g,2.64,4.48,.905,"linen",.245)
    for x in (.84,1.26,1.68,3.69,4.12):
        _front(g,x,4.556,.355,.409,.527,handle=1)
        _front(g,x,4.556,.725,.409,.19)
    for i in (-1,1):
        _front(g,2.94+i*.26,4.556,.38,.51,.57,handle=-i)
    b("steel",(2.154,4.55,.466),(.497,.08,.778),.012)
    b("iron",(2.154,4.505,.767),(.461,.013,.061),.005)
    b("steel",(2.154,4.474,.73),(.408,.062,.031),.01)
    for y in (.953,1.441,1.929,2.417,2.905,4.2):
        _front(g,.601,y,.352,.478,.517,handle=1,left=True)
        _front(g,.601,y,.727,.478,.2,left=True)
    for x,w in ((1.099,.879),(4.264,.536),(.35,.612)):
        b("cream",(x,4.945,2.095),(w,.37,1.165),.008)
        b("ivory",(x,4.93,2.686),(w+.025,.405,.065),.01)
        b("glow",(x,4.85,1.505),(w*.76,.027,.013))
        for i in (-1,1):
            _front(g,x+i*w*.25,4.74,2.096,w*.5-.01,1.149,handle=-i)
    # Cooker and chimney hood, burner caps, warming drawer, enamel stock pot.
    b("steel",(.371,3.55,.462),(.605,.785,.875),.018)
    b("black",(.677,3.55,.434),(.028,.71,.435),.012)
    b("iron",(.696,3.55,.419),(.018,.61,.317),.008)
    b("steel",(.716,3.55,.656),(.071,.69,.041),.017)
    b("iron",(.354,3.55,.909),(.632,.771,.032))
    for y in (3.31,3.47,3.63,3.79):
        r("iron",(.679,y,.774),(.719,y,.774),.04)
        b("ivory",(.721,y,.79),(.007,.007,.019))
    for x in (.22,.509):
        for y in (3.36,3.735):
            r("black",(x,y,.921),(x,y,.952),.105)
            for j in (-1,1):
                b("steel",(x+.066*j,y,.943),(.012,.25,.019))
    r("olive",(.481,3.68,.948),(.481,3.68,1.108),.118,.134,n=22)
    e("sage",(.481,3.68,1.111),(.141,.141,.034),n=18)
    r("iron",(.481,3.68,1.137),(.481,3.68,1.168),.024,.03)
    b("iron",(.481,3.68,1.059),(.053,.348,.028),.012)
    b("cream",(.207,3.55,2.313),(.372,.737,.739))
    b("cream",(.304,3.55,1.928),(.571,.874,.21),.025)
    b("oak",(.31,3.55,1.83),(.594,.89,.057),.013)
    b("glow",(.329,3.55,1.793),(.205,.52,.015))
    # Deep stainless fridge with split doors and little pinned photographs.
    b("iron",(4.91,4.81,1.047),(.952,.63,2.012),.025)
    g.solid((4.91,4.77,1.045),(.96,.741,2.09))
    for i in (-1,1):
        b("steel",(4.91+.237*i,4.466,1.321),(.465,.116,1.434),.029)
        b("steel",(4.91+.077*i,4.345,1.24),(.036,.053,.732),.016)
        for h in (.909,1.567):
            b("steel",(4.91+.077*i,4.388,h),(.033,.084,.033))
    b("steel",(4.91,4.47,.319),(.938,.116,.536),.027)
    b("steel",(4.91,4.373,.516),(.773,.087,.036),.016)
    b("cream",(4.914,4.802,2.373),(.964,.622,.601))
    for i in (-1,1):
        _front(g,4.914+.24*i,4.469,2.374,.468,.584,handle=-i)
    for i,(x,z,a) in enumerate(((5.14,1.77,-7),(5.242,1.546,9),(5.108,1.363,1))):
        b("ivory",(x,4.399,z),(.125,.01,.167),rot=(0,a,0))
        b(("leaf","rust","sage")[i],(x,4.392,z+.014),(.105,.006,.105),rot=(0,a,0))
        e("brass",(x,4.386,z+.069),(.014,.009,.014),n=8,rings=4)
    # Countertop accessories.
    _pot(g,1.869,4.835,.902,.196)
    _pot(g,3.795,4.919,.902,.147,True,"sage")
    _pot(g,.285,1.083,.902,.163)
    for i,mat in enumerate(("sage","rust","olive")):
        _bottle(g,2.18+i*.111,4.982,.902,mat,.132+i*.04)
    for i in range(2):
        b("oak",(.13+i*.087,2.835+.088*i,1.146),(.05,.303,.493-i*.115),.022,rot=(0,-8,0))
    r("ivory",(.425,2.873,.9),(.425,2.873,1.093),.068,.075)
    for i in range(6):
        q = (.433+.068*cos(i),2.875+.094*sin(i),1.225+i*.016)
        r("oak",(.425,2.875,1),q,.009)
        e("wood",q,(.019,.032,.057),n=8,rings=4)
    # Quarter-sawn kitchen island with inset end panel.
    b("wood",(2.67,2.599,.433),(2.147,.82,.86),.011)
    b("oak",(2.67,2.599,.061),(2.184,.852,.103),.012)
    b("marble",(2.67,2.49,.899),(2.274,1.118,.072),.012)
    g.solid((2.67,2.49,.467),(2.274,1.118,.934))
    for x in (1.646,2.67,3.693):
        b("oak",(x,2.156,.472),(.093,.069,.775),.008)
    for x in (1.586,3.756):
        for h in (.142,.809):
            b("oak",(x,2.599,h),(.035,.82,.084),.006)
        for y in (2.236,2.957):
            b("oak",(x,y,.475),(.035,.093,.607),.006)
    for x in (2.145,3.195):
        _chair(g,x,1.753,.627)
        r("brass",(x,2.49,2.109),(x,2.49,2.85),.009)
        r("brass",(x,2.49,2.813),(x,2.49,2.858),.051,.089,n=16)
        r("brass",(x,2.49,2.144),(x,2.49,2.229),.061,.031,n=14)
        e("glow",(x,2.49,2.092),(.156,.156,.097),n=20)
        r("glow",(x,2.49,2.017),(x,2.49,2.094),.161,.155,n=20)
        r("brass",(x,2.49,2.016),(x,2.49,2.026),.163,n=20)
    _cloth(g,2.155,1.574,1.026)
    _pot(g,1.918,2.614,.936,.222,True)
    r("sage",(2.49,2.539,.935),(2.49,2.539,1.022),.099,.196,n=20)
    for i in range(6):
        x,y,z = 2.49+.1*cos(i*1.26),2.539+.1*sin(i*1.26),1.039
        if i==5:
            x,y,z = 2.49,2.539,1.116
        e(("rust","olive","rust")[i%3],(x,y,z),(.061,.059,.055))
        r("walnut",(x,y,z+.05),(x+.006,y+.008,z+.072),.004,n=5)
    b("oak",(3.062,2.352,.953),(.681,.391,.035),.016,rot=-7)
    e("wood#b9753e",(3.005,2.394,.993),(.204,.126,.114),rot=-7,n=18)
    for i in range(3):
        e("linen#dbad71",(3.19+i*.034,2.354-i*.019,1.013),(.018,.117,.069),rot=(0,13,-7))
    _mug(g,3.554,2.594,.935)
    g.carpet((2.53,3.796,.009),(2.694,.7))

    # Coffee corner, pantry canisters, breakfast dishes and toe mouldings.
    b("iron",(.196,4.188,1.111),(.215,.249,.408),.033)
    for h in (.923,1.289):
        b("iron",(.335,4.188,h),(.397,.255,.06),.025)
    b("steel",(.539,4.188,1.287),(.018,.224,.051),.007)
    r("steel",(.426,4.188,1.218),(.426,4.188,1.293),.047)
    _mug(g,.421,4.188,.956)
    for i in range(3):
        x,y,h = .786+.17*i,4.932,1.172-i*.028
        r("sage",(x,y,.901),(x,y,h),.07,.071,n=14)
        r("oak",(x,y,h),(x,y,h+.019),.075,.074,n=14)
        r("brass",(x,y,h+.019),(x,y,h+.038),.013,.019)
    for i in range(4):
        h = .902+.018*i
        r("ivory",(.316,2.225,h),(.316,2.225,h+.019),.096,.128,n=18)
    b("cream",(2.186,5.089,.933),(4.28,.082,.067),.006)
    b("cream",(.055,2.615,.933),(.063,3.81,.067),.006)


def _pencil_cup(g,x,y,z):
    g.rod("cream",(x,y,z),(x,y,z+.115),.038,.046)
    for i in range(9):
        c = ("rust","sage","iron","oak")[i%4]
        dx,dy = .056*cos(2.4*i),.056*sin(2.4*i)
        h = z+.192+.019*(i%3)
        g.rod(c,(x+.26*dx,y+.26*dy,z+.066),(x+dx,y+dy,h),.005,n=6)
        g.rod("oak",(x+dx,y+dy,h),(x+1.06*dx,y+1.06*dy,h+.012),.005,.001,n=6)


def _basket(g,x,y,z,w=.442,d=.348,h=.304):
    g.box("wood",(x,y,z+h*.5),(w-.015,d-.015,h),.032)
    for i in range(10):
        g.box("linen#ac855c",(x,y,z+.017+i*(h-.028)/9),(w,d,.015),.007)
    for i in range(8):
        u=(i-3.5)*w*.118
        g.box("wood",(x+u,y,z+h*.5),(.016,d+.009,h-.019))
    g.box("walnut",(x,y-d*.5-.007,z+h*.72),(w*.271,.008,h*.12),.003)


def _books(g,x,y,z,count=3):
    for i in range(count):
        a = 7 if i%2 else -6
        g.box(("olive","rust","wood","sage")[i%4],(x,y,z+.019+i*.04),(.256,.194,.04),rot=a)
        g.box("ivory",(x+.002,y-.003,z+.019+i*.04),(.252,.195,.03),rot=a)


def _lamp(g,x,y,z):
    g.rod("brass",(x,y,z),(x,y,z+.036),.108,.067)
    g.rod("brass",(x,y,z+.034),(x,y,z+.479),.013)
    g.rod("glow",(x,y,z+.35),(x,y,z+.532),.138,.088,n=18)
    for h,r in ((.35,.14),(.53,.09)):
        g.rod("brass",(x,y,z+h),(x,y,z+h+.009),r,n=18)
    g.ell("brass",(x,y,z+.555),(.019,)*3)


def _reading_corner(g):
    b,e,r = g.box,g.ell,g.rod
    # Angled chair facing the reader, blanket, little round pedestal table.
    x,y = 3.492,3.735
    for i in (-1,1):
        for j in (-1,1):
            r("walnut",(x+.342*i,y+.325*j,.017),(x+.295*i,y+.296*j,.292),.027,.041)
    b("olive",(x,y,.326),(.854,.793,.191),.073)
    b("olive",(x,y+.312,.703),(.81,.223,.774),.107,rot=(-9,0,0))
    b("olive",(x,y-.058,.471),(.667,.645,.159),.076)
    for i in (-1,1):
        b("olive",(x+.359*i,y-.025,.532),(.164,.77,.43),.079)
    b("linen",(x+.055,y+.078,.739),(.429,.158,.408),.075,rot=(-14,6,-6))
    for i in range(-2,3):
        b("linen#ac9678",(x+.063+i*.068,y-.006,.732),(.009,.008,.347),rot=(-14,6,-6))
    _cloth(g,x+.342,y-.369,.767,"linen",.249)
    b("linen",(x+.342,y-.152,.753),(.252,.427,.034),.015)
    g.solid((x,y,.37),(.76,.734,.682))
    x,y = 3.683,2.827
    for dx,dy in ((.144,.127),(-.144,.127),(0,-.168)):
        r("oak",(x+dx,y+dy,.012),(x+dx*.8,y+dy*.8,.56),.014,.023)
    r("walnut",(x,y,.533),(x,y,.582),.235,.239,n=20)
    _mug(g,x-.116,y-.067,.584)
    _lamp(g,x+.051,y+.054,.582)
    # Curled-up spaniel on a piped linen cushion.
    x,y = 3.562,1.527
    e("linen#ac9678",(x,y,.093),(.416,.581,.094),n=22)
    e("linen",(x,y,.134),(.366,.533,.072),n=22)
    for i in range(20):
        a = i*pi/10
        r("linen#ac9678",(x+.36*cos(a),y+.521*sin(a),.157),
          (x+.36*cos(a+pi/10),y+.521*sin(a+pi/10),.157),.062,n=8)
    fur = "linen#a7693d"
    e(fur,(x+.079,y+.106,.283),(.22,.31,.162),n=18)
    for j in (-1,1):
        e("linen#dbad71",(x-.151+j*.102,y-.304,.241),(.067,.125,.046))
    e("linen#dbad71",(x-.145,y-.173,.338),(.172,.157,.146),n=16)
    e("linen",(x-.185,y-.294,.301),(.091,.094,.062))
    e("black",(x-.202,y-.367,.316),(.043,.029,.028))
    for j in (-1,1):
        e("leather",(x-.145+j*.139,y-.165,.323),(.058,.105,.12),rot=(6,22*j,4))
        e("walnut",(x-.178+.071*j,y-.302-.01*j,.371),(.027,.009,.007),n=8,rings=4)
    e("olive",(3.255,.943,.078),(.072,)*3)
    e("rust",(3.499,.789,.065),(.061,)*3)


def study(g):
    b,r,e = g.box,g.rod,g.ell
    rnd = Random(175)
    _blind(g,1.403,5.15,2.35,1.187)
    _blind(g,2.606,5.15,2.35,1.187)
    _blind(g,0,1.95,2.35,1.388,True)
    g.carpet((1.986,2.43,.009),(2.502,3.293))
    # Brass and frosted glass ceiling rose.
    r("brass",(2.05,2.56,2.777),(2.05,2.56,2.855),.04,.134,n=20)
    e("glow",(2.05,2.56,2.728),(.185,.185,.094),n=20)
    r("brass",(2.05,2.56,2.753),(2.05,2.56,2.773),.188,.178,n=20)
    e("brass",(2.05,2.56,2.633),(.033,.033,.021))
    # L-shaped worktop, drawer banks and the sewing machine.
    b("oak",(2.244,4.809,.753),(3.462,.614,.056),.01)
    b("oak",(.355,2.757,.753),(.625,3.483,.056),.01)
    b("cream",(2.244,4.548,.663),(3.44,.081,.136))
    for x in (.995,1.545,2.932,3.511):
        b("cream",(x,4.84,.386),(.536,.557,.688),.012)
        g.solid((x,4.84,.386),(.536,.557,.751))
        for i in range(4):
            _front(g,x,4.551,.153+i*.162,.504,.153)
    for y in (1.28,4.24):
        b("wood",(.334,y,.384),(.565,.476,.694))
        for i in range(3):
            _front(g,.63,y,.167+i*.224,.455,.213,"oak",left=True)
    g.solid((2.277,4.829,.398),(3.36,.62,.751))
    g.solid((.341,2.758,.398),(.61,3.455,.751))
    b("ivory",(2.293,4.788,.818),(.454,.207,.075),.032)
    b("ivory",(2.431,4.82,.969),(.168,.158,.279),.045)
    b("cream",(2.301,4.79,1.083),(.422,.153,.124),.046)
    b("cream",(2.133,4.79,1.011),(.097,.139,.166),.03)
    r("steel",(2.138,4.746,.925),(2.138,4.746,.862),.005)
    r("rust",(2.307,4.774,1.147),(2.307,4.774,1.217),.024)
    for i in range(3):
        r("brass",(2.44,4.712,.907+.057*i),(2.44,4.732,.907+.057*i),.019)
    _chair(g,2.241,4.187)
    _books(g,1.069,4.731,.783)
    _pencil_cup(g,1.771,4.82,.782)
    _pot(g,1.407,4.887,.783,.155)
    _pot(g,2.918,4.913,.783,.18,True)
    _lamp(g,3.689,4.82,.783)
    _books(g,3.292,4.71,.782,2)
    # Open book tower on the left of the rear window.
    b("walnut",(.367,5.092,1.343),(.622,.054,2.56))
    for x in (.084,.651):
        b("wood",(x,4.826,1.336),(.05,.544,2.572))
    for i in range(8):
        z = .089+i*.361
        b("oak",(.366,4.815,z),(.633,.564,.035))
        if i in (0,1):
            _basket(g,.364,4.796,z+.019)
        elif i in (3,6):
            _pot(g,.287,4.718,z+.019,.091)
            _books(g,.484,4.732,z+.019,2)
        elif i<7:
            x=.12
            while x<.578:
                w,h=rnd.uniform(.033,.076),rnd.uniform(.194,.307)
                col=rnd.choice(("sage","rust","linen","olive","leather","wood","iron"))
                b(col,(x+w*.5,4.724,z+.019+h*.5),(w-.002,.23,h))
                b("brass",(x+w*.5,4.607,z+.019+h*.75),(w*.83,.009,.009))
                x+=w
    _pot(g,.307,4.784,2.637,.053)
    # Cork inspiration boards with overlapping notes, photo prints and pins.
    for x,y,left in ((.045,3.566,True),(3.609,5.098,False),(3.969,2.894,False)):
        near_right = x>3.9
        def post(mat,u,v,z,w,d,h,a=0):
            if left or near_right:
                b(mat,(x+v*(1 if left else -1),y+u,z),(d,w,h),rot=(a,0,0))
            else:
                b(mat,(x+u,y-v,z),(w,d,h),rot=(0,a,0))
        width = 1.382 if left else 1.065 if near_right else .592
        post("walnut",0,0,1.783,width+.058,.055,.9)
        post("wood",0,.028,1.783,width,.012,.842)
        cols = int(width/.186)
        for i in range(cols):
            for j in range(3):
                u = width*((i+.5)/cols-.5)+rnd.uniform(-.03,.03)
                z = 1.78+(j-1)*.251+rnd.uniform(-.028,.028)
                a = rnd.uniform(-12,12)
                d = .04+.004*(i%2+j%2)
                post("ivory",u,d,z,.153,.004,.205,a)
                if (i+j)%3:
                    post(rnd.choice(("sage","olive","wood","rust","linen")),u,d+.004,z+.014,.134,.003,.136,a)
                else:
                    for t in range(4):
                        post("sage",u,d+.005,z+.032-t*.022,.087,.003,.007,a)
                post("brass",u,d+.009,z+.086,.018,.012,.016)
    # Monitor, keyboard, mouse, drop files and articulated desk lamp.
    b("iron",(.246,3.276,.799),(.282,.247,.032),.011)
    b("steel",(.197,3.276,.963),(.058,.081,.33))
    b("black",(.265,3.276,1.149),(.057,.722,.432),.018)
    b("mirror",(.295,3.276,1.149),(.006,.686,.386))
    b("black",(.543,3.254,.795),(.137,.432,.026),.01)
    for i in range(4):
        for j in range(12):
            b("iron",(.501+.028*i,3.072+.033*j,.811),(.023,.028,.006))
    e("iron",(.552,3.633,.803),(.054,.035,.022))
    _books(g,.318,1.335,.784)
    _pencil_cup(g,.333,2.053,.784)
    _pot(g,.301,3.982,.781,.165)
    _pipe(g,[(.226,2.527,.786),(.187,2.527,1.186),(.461,2.527,1.306)],.013)
    r("brass",(.226,2.527,.781),(.226,2.527,.808),.096)
    r("olive",(.461,2.527,1.322),(.512,2.527,1.202),.032,.115,n=18)
    e("glow",(.506,2.527,1.204),(.089,.089,.034),rot=(0,-21,0))
    # Central work bench with thread, fabric swatches and a cutting mat.
    x,y=1.768,2.369
    b("oak",(x,y,.753),(.966,1.617,.067),.011)
    b("wood",(x,y,.682),(.868,1.504,.079))
    b("oak",(x,y,.142),(.889,1.093,.047),.008)
    for i in (-1,1):
        for j in (-1,1):
            b("wood",(x+.409*i,y+.708*j,.376),(.079,.079,.712),.006)
    # Use the footprint of the legs so capsules clear the table overhang.
    g.solid((x,y,.414),(.883,1.493,.749))
    _basket(g,1.906,2.215,.168)
    _basket(g,1.557,2.642,.168,.32,.347,.239)
    _chair(g,x,1.297)
    _cloth(g,x-.07,1.13,.85,"olive")
    b("sage",(x,y-.314,.794),(.758,.684,.012),.004)
    for i in range(13):
        b("olive",(x,y-.614+.05*i,.801),(.721,.002,.002))
        b("olive",(x-.293+.05*i,y-.314,.801),(.002,.674,.002))
    _books(g,1.564,2.894,.788)
    _pot(g,2.014,2.987,.787,.16,True)
    _pencil_cup(g,1.45,2.538,.788)
    _mug(g,1.534,2.194,.805)
    for i,mat in enumerate(("linen","sage","olive","linen#ac9678")):
        b(mat,(2.017,2.567,.811+.037*i),(.388,.273,.04),.018,rot=i*2)
        r(mat,(1.456+.082*i,1.84,.801),(1.456+.082*i,1.84,.879),.027)
    _reading_corner(g)


def _washstand(g):
    b,r,e = g.box,g.rod,g.ell
    # Two sinks are recessed into separate apertures in the stone top.
    b("walnut",(.299,1.98,.482),(.536,2.563,.716),.019)
    g.solid((.344,1.98,.463),(.616,2.607,.904))
    b("oak",(.288,1.98,.116),(.481,2.479,.094),.014)
    b("wood",(.302,1.98,.839),(.552,2.56,.072),.009)
    for x in (.114,.511):
        for y in (.766,3.194):
            b("wood",(x,y,.146),(.083,.084,.252),.012)
    for i in (-1,1):
        y=1.98+i*.647
        for j in (-1,1):
            _front(g,.575,y+j*.184,.417,.356,.524,"wood",-j,True)
        _front(g,.575,y,.761,.724,.139,"wood",left=True)
        for k in range(3):
            _front(g,.575,y+i*.494,.259+.231*k,.235,.216,"wood",left=True)
        # Basin, drain, levers, inset vanity mirrors and arched brass casing.
        b("ivory",(.357,y,.869),(.371,.493,.069),.031)
        b("marble",(.357,y,.898),(.312,.438,.019),.009)
        r("steel",(.329,y,.908),(.329,y,.913),.022,n=12)
        _tap(g,.114,y,.938,.243,True)
        b("walnut",(.051,y,1.656),(.078,.754,1.145),.037)
        b("brass",(.091,y,1.656),(.042,.739,1.132),.019)
        b("mirror",(.114,y,1.656),(.014,.708,1.101),.006)
        # Mirror and frame corner radii are visible at the vanity entrance.
        for sign in (-1,1):
            for upper in (-1,1):
                arc=[(.126,y+sign*(.303+.051*cos(a*pi/12)),1.656+upper*(.5+.051*sin(a*pi/12))) for a in range(7)]
                _pipe(g,arc,.009)
        for j in (-1,1):
            r("brass",(.126,y+.354*j,1.156),(.126,y+.354*j,2.156),.009)
            r("brass",(.126,y-.303,1.656+.551*j),(.126,y+.303,1.656+.551*j),.009)
    for k in range(3):
        _front(g,.577,1.98,.261+.227*k,.527,.21,"wood",left=True)
    for y,w in ((.897,.384),(1.98,.799),(3.063,.384)):
        b("marble",(.348,y,.904),(.637,w,.063),.007)
    for x,w in ((.104,.149),(.601,.132)):
        for y in (1.333,2.627):
            b("marble",(x,y,.904),(w,.512,.063),.007)
    b("ivory",(.058,1.98,.968),(.055,2.576,.113),.012)
    _pot(g,.325,1.978,.938,.211,True)
    b("oak",(.418,2.238,.955),(.275,.18,.034),.009)
    for i,mat in enumerate(("rust","cream","olive")):
        _bottle(g,.333+.08*i,2.234,.975,mat,.112+.028*i)
    _bottle(g,.204,1.641,.939,"sage")
    _bottle(g,.246,3.015,.939,"olive")
    for j in range(3):
        b("linen",(.417,.873,.959+j*.04),(.283,.215,.043),.021)
    for y in (.826,1.98,3.117):
        r("brass",(.032,y,2.029),(.172,y,2.029),.065,.022,n=14)
        r("brass",(.166,y,1.925),(.166,y,2.107),.016)
        r("brass",(.166,y,1.911),(.166,y,1.994),.058,.032,n=16)
        r("glow",(.166,y,1.779),(.166,y,1.934),.097,.057,n=16)
        e("glow",(.166,y,1.781),(.096,.096,.034),n=16)
        e("brass",(.166,y,2.103),(.022,)*3)


def _tub(g):
    b,r,e = g.box,g.rod,g.ell
    # Tub recess lined with offset subway tiles, no tiles crossing the window.
    b("cream",(.941,4.581,1.417),(.13,1.085,2.834))
    g.solid((.941,4.581,1.417),(.13,1.085,2.834))
    for row in range(17):
        z = .603+row*.124
        for i in range(9):
            x = 1.013+i*.269-.134*(row%2)
            a,c = max(x,1.015),min(x+.263,3.126)
            # Cut the end tiles flush to the jambs, including half-bond rows.
            if 1.0<z<2.45:
                if a<1.203:
                    c=min(c,1.203)
                else:
                    a=max(a,2.639)
            if c>a:
                b("ivory",((a+c)/2,5.12,z),(c-a,.034,.118))
        for side in (1.025,3.127):
            for i in range(5):
                y = 4.043+i*.269-.134*(row%2)
                a,c = max(y,4.043),min(y+.263,5.094)
                if c>a:
                    b("ivory",(side,(a+c)/2,z),(.036,c-a,.118))
    b("ivory",(2.066,4.589,.136),(2.058,.989,.267),.034)
    g.solid((2.066,4.59,.281),(2.086,.99,.55))
    for x in (1.11,3.033):
        b("ivory",(x,4.601,.378),(.112,.963,.356),.043)
    for y in (4.112,5.019):
        b("ivory",(2.073,y,.382),(2.099,.137,.374),.04)
    b("marble",(2.072,4.068,.184),(2.096,.088,.318),.017)
    b("glass",(1.478,4.135,1.349),(.883,.016,1.572))
    for x in (1.051,1.914):
        b("brass",(x,4.135,1.349),(.016,.023,1.572))
    b("brass",(1.479,4.135,.565),(.892,.026,.022))
    # Concealed shower valve, overhead rain rose, handheld on a riser.
    _pipe(g,[(1.033,4.583,2.23),(1.362,4.583,2.23),(1.362,4.583,2.161)],.014)
    r("brass",(1.362,4.583,2.184),(1.362,4.583,2.142),.029,.126,n=22)
    r("steel",(1.362,4.583,2.13),(1.362,4.583,2.143),.126,n=22)
    for h in (.774,1.138):
        r("brass",(1.036,4.58,h),(1.074,4.58,h),.081,.072,n=18)
        r("brass",(1.074,4.58,h),(1.155,4.58,h),.024)
    r("brass",(1.141,4.58,.768),(1.141,4.58,.726),.024)
    r("brass",(1.098,4.39,1.079),(1.098,4.39,1.758),.017)
    r("brass",(1.1,4.39,1.466),(1.156,4.39,1.754),.023)
    r("steel",(1.147,4.39,1.762),(1.182,4.39,1.744),.058,n=15)
    _pipe(g,[(1.115+.026*sin(i*pi/16),4.419+.125*sin(i*pi/16),1.466-.517*sin(i*pi/16)-.328*(i/16))
             for i in range(17)],.008,"steel")
    _cloth(g,2.194,4.045,.573,"olive",.374)
    _pot(g,2.906,4.287,.571,.125)
    for i,col in enumerate(("rust","olive","ivory")):
        _bottle(g,2.864+.081*i,4.95,.563,col,.158+i*.018)
    # Wall niche, modest shelf and concealed cistern at the side of the bath.
    b("sage",(.464,5.081,1.629),(.779,.068,2.272))
    b("oak",(.467,4.961,1.217),(.824,.293,.045))
    _pot(g,.45,4.951,1.242,.139)
    b("oak",(.45,5.006,1.994),(.475,.039,.606),.006)
    b("ivory",(.45,4.977,1.994),(.438,.018,.569))
    b("sage",(.45,4.963,1.994),(.339,.017,.469))
    e("cream",(.529,4.949,2.064),(.065,.012,.065))
    for j in range(3):
        e(("olive","leaf","wood")[j],(.386+j*.065,4.943-j*.004,1.895-j*.016),
          (.098,.009,.072),rot=(0,19-j*9,0))
    b("ivory",(.453,4.843,.638),(.532,.287,.588),.044)
    b("ivory",(.453,4.836,.939),(.548,.304,.044),.02)
    b("brass",(.453,4.836,.968),(.109,.069,.016),.007)
    e("ivory",(.452,4.451,.307),(.252,.371,.173),n=20)
    e("ivory",(.452,4.451,.458),(.258,.359,.044),n=20)
    r("ivory",(.452,4.499,.017),(.452,4.499,.331),.178,.19,n=16)
    g.solid((.452,4.523,.227),(.513,.737,.452))


def bath(g):
    b,r = g.box,g.rod
    _washstand(g)
    _tub(g)
    _blind(g,1.922,5.15,2.35,1.268)
    g.carpet((1.58,1.861,.009),(1.161,2.497))
    b("linen",(1.95,3.73,.019),(1.306,.532,.026),.012)
    # Recessed linen cupboard opposite the double vanity.
    c=(2.912,1.154,1.288)
    b("cream",(3.119,1.154,1.288),(.059,1.137,2.547))
    for y in (.614,1.694):
        b("cream",(2.912,y,1.288),(.429,.06,2.547))
    for i in range(7):
        h=.12+.407*i
        b("ivory",(2.903,1.154,h),(.446,1.135,.043),.008)
        for j in (-1,1):
            y=1.154+.253*j
            if i in (0,4) or (j==1 and i==3):
                _basket(g,2.904,y,h+.023,.353,.422,.299)
            elif j==-1 and i==5:
                _pot(g,2.867,y,h+.023,.098)
            elif i<6:
                for k in range(3):
                    b(("linen","olive","cream")[(k//2+i)%3],(2.891,y,h+.073+.089*k),
                      (.359,.415,.092),.042)
    g.solid(c,(.435,1.129,2.552))
    _basket(g,2.665,.316,.023,.492,.44,.581)
    b("linen",(2.657,.311,.637),(.43,.412,.144),.064,rot=(-8,5,1))
    # Walnut towel hooks, terry towels and a low teak stool.
    for y in (2.044,2.949):
        r("brass",(3.038,y,1.559),(3.134,y,1.559),.025,.046)
    r("brass",(3.038,2.017,1.559),(3.038,2.976,1.559),.014)
    for y,m in ((2.269,"olive"),(2.707,"linen")):
        b(m,(3.019,y,1.169),(.053,.361,.824),.023)
        for i in range(6):
            r(m,(2.982,y-.144+i*.056,.793),(2.982,y-.144+i*.056,1.549),.022)
        b("linen#ac9678",(2.959,y,.846),(.009,.343,.021))
    for i in range(3):
        a=i*2*pi/3
        r("wood",(2.788+.209*cos(a),3.563+.209*sin(a),.012),
          (2.788+.143*cos(a),3.563+.143*sin(a),.437),.019,.028)
    r("oak",(2.788,3.563,.422),(2.788,3.563,.468),.223,n=22)
    _pot(g,2.773,3.53,.472,.171)
    for y in (1.272,3.668):
        r("cream",(1.562,y,2.826),(1.562,y,2.856),.112,n=16)
        r("glow",(1.562,y,2.82),(1.562,y,2.827),.067,n=16)
