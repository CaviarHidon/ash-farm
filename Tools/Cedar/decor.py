"""Cedar interior. Local metres above each finished floor, +Y towards the garden.

Two batches share the existing residential finishes. Only the main volumes go
in the permanent collision mesh. Most trim is square edged or open backed.
"""
from math import cos, sin, pi, tau


WHITE = "paint#f3efe8"
OAK = "wood#d5ad7e"
ASH = "wood#b2845d"
INK = "paint#323439"
STONE = "marble#e8e1d7"
ECRU = "linen#f7efe1"
GRAPHITE = "linen#484348"
GOLD = "brass#c6975c"
GLOW = "glow#ffcd87"


def _lathe(p, mat, x, y, z, profile, n=10):
    """Joined rings for tableware and shades, with just two end caps."""
    verts = [(x+r*cos(tau*i/n), y+r*sin(tau*i/n), z+h)
             for h,r in profile for i in range(n)]
    faces = [tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))]
    for k in range(0, len(verts)-n, n):
        for i in range(n):
            j = (i+1)%n
            faces.append((k+i,k+j,k+n+j,k+n+i))
    p.mesh(mat, verts, faces)


def _vase(p, x, y, z, h, mat=WHITE, stems=False):
    section = [(0,.21),(.13,.29),(.62,.31),(.88,.13),(1,.12)]
    _lathe(p, mat, x,y,z, [(a*h,b*h) for a,b in section])
    if stems:
        for i in range(7):
            u = tau*i/7
            a,b = .82*h*sin(u), .92*h*cos(u)
            c = h*(1.52+.31*sin(u*3))
            tip = (x+a,y+b,z+c)
            p.rod(ASH,(x,y,z+.94*h),tip,.005,.003,4)
            p.rod("linen#c6a16d",tip,(x+1.26*a,y+1.26*b,z+c+h*.47),.026,.004,5)


def _arc(p, mat, x, y, z, length, radius):
    """Gooseneck faucet, tap body to the left, outlet over the basin."""
    path = [(x,y,z)]
    for i in range(9):
        a = i*pi/8
        path.append((x+length*.5*(1-cos(a)),y,z+radius+length*.5*sin(a)))
    path.append((x+length,y,z+radius-.064))
    for a,b in zip(path,path[1:]):
        p.rod(mat,a,b,.017,n=6)


def _lights(p, x, y, top):
    # Black six-arm chandelier, tapered linen shades on brass sleeves.
    z = 2.88
    p.rod(INK,(x,y,top-.05),(x,y,top),.083)
    p.rod(INK,(x,y,z-.065),(x,y,top),.017)
    p.rod(GOLD,(x,y,z-.049),(x,y,z+.061),.057)
    for i in range(6):
        a,b = x+.57*cos(tau*i/6),y+.57*sin(tau*i/6)
        p.rod(INK,(x,y,z),(a,b,z),.013,n=6)
        p.rod(GOLD,(a,b,z-.038),(a,b,z+.148),.024,n=7)
        p.rod("glow#ffe2a9",(a,b,z+.12),(a,b,z+.338),.119,.076,12)


def _kitchen(p):
    # Cooking wall and oak return. The sink and the range sit below real openings.
    p.box(ASH,(-2.82,4.49,.46),(3.78,.60,.88))
    p.box(STONE,(-2.82,4.50,.915),(3.86,.64,.06))
    p.solid((-2.82,4.5,.47),(3.78,.64,.94))
    for i in range(6):
        x = -4.39+.627*i
        p.box(OAK,(x,4.80,.50),(.617,.031,.77))
        p.box(GOLD,(x,4.827,.79),(.18,.021,.017))
    p.box(STONE,(-2.77,4.205,1.91),(2.84,.04,1.93))
    p.box(WHITE,(-2.77,4.46,2.32),(1.17,.55,1.19))
    p.box("iron",(-2.77,4.51,1.721),(1.09,.36,.02))
    p.box(INK,(-2.77,4.52,.962),(1.05,.49,.044))
    for x in (-3.04,-2.50):
        for y in (4.40,4.63):
            p.rod("iron#525155",(x,y,.982),(x,y,.991),.106,n=12)
    p.box("steel",(-2.77,4.82,.51),(1.05,.047,.785))
    p.box(INK,(-2.77,4.85,.466),(.97,.022,.549))
    p.rod("steel",(-3.22,4.91,.72),(-2.32,4.91,.72),.028,n=7)
    for i in range(5):
        x = -3.17+.20*i
        p.rod("iron",(x,4.84,.818),(x,4.894,.818),.037,n=8)
    for x in (-3.97,-1.57):
        p.box(WHITE,(x,4.392,1.936),(.62,.4,1.96))
        for z in (1.45,2.4):
            p.box("paint#b7afa0",(x,4.599,z),(.511,.021,.876))
            p.box(GLOW,(x,4.614,z+.418),(.46,.012,.024))
            for s in (-1,0,1):
                p.box("paint#e4ded1",(x,4.62,z+.246*s),(.50,.04,.014))
    _vase(p,-1.96,4.54,.945,.255,stems=True)
    p.box(ASH,(-5.041,5.69,.464),(.61,2.99,.88))
    p.solid((-5.041,5.69,.47),(.61,2.99,.94))
    for i in range(5):
        p.box(OAK,(-4.733,4.49+.60*i,.49),(.034,.59,.79))
    p.box(STONE,(-5.027,5.69,.916),(.65,3.00,.064))
    p.box("steel",(-4.98,5.85,.952),(.443,.861,.015))
    p.box("iron",(-4.98,5.85,.96),(.398,.815,.008))
    _arc(p,INK,-5.238,5.85,.947,.227,.269)
    for s in (-1,1):
        p.rod(INK,(-5.229,5.85+.185*s,.948),(-5.229,5.85+.185*s,1.032),.025)
        y = 5.85+.98*s
        p.rod(GOLD,(-5.36,y,2.10),(-5.25,y,2.10),.048)
        p.rod(GOLD,(-5.246,y,1.876),(-5.246,y,2.14),.044)
        p.rod(GLOW,(-5.246,y,1.84),(-5.246,y,1.88),.038)
    # The deep overhang and recessed kickboard distinguish the island silhouette.
    p.box(INK,(-2.35,6.34,.472),(2.86,.768,.85))
    p.box("black",(-2.35,6.34,.051),(2.72,.69,.10))
    p.box(STONE,(-2.35,6.45,.934),(2.95,1.068,.074),.011)
    p.solid((-2.35,6.45,.485),(2.94,1.05,.97))
    for i in range(4):
        x = -3.41+i*.707
        for z in (.302,.688):
            p.box("paint#3d3a39",(x,5.95,z),(.696,.029,.369))
            p.box(GOLD,(x,5.92,z+.12),(.15,.034,.016))
    # Flutes are a folded surface, no hidden backs or end caps.
    verts = []
    for i in range(109):
        verts.extend([(-3.774+i*.0264,6.725+.016*(i%2),z) for z in (.064,.892)])
    p.mesh("paint#4c4b4a",verts,[(i,i+1,i+3,i+2) for i in range(0,216,2)])
    for x in (-3.30,-2.41,-1.52):
        y = 7.03
        p.rod(ASH,(x,y,.601),(x,y,.639),.193,n=12)
        _lathe(p,ECRU,x,y,.637,[(0,.186),(.044,.194),(.073,.17)],12)
        for s in (-1,1):
            for t in (-1,1):
                p.rod(OAK,(x+s*.143,y+t*.143,0),(x+s*.10,y+t*.10,.62),.024,.032,5)
            p.rod(OAK,(x-.128,y+s*.128,.226),(x+.128,y+s*.128,.226),.017,n=5)
        p.solid((x,y,.35),(.38,.38,.70))
    for x in (-4.03,-2.27,-1.16):
        p.rod(GLOW,(x,5.72,2.908),(x,5.72,2.94),.071)


def _hearth(p):
    y = 10.30
    p.solid((-5.15,y,1.38),(.42,4.32,2.76))
    p.box(WHITE,(-5.17,y,1.37),(.369,2.19,2.74))
    p.box("black",(-4.963,y,.405),(.06,1.93,.476))
    p.box(STONE,(-5.07,y,1.063),(.57,2.24,.071),.012)
    for i in range(31):
        p.box("paint#f6f2ea",(-4.955,y-1.024+.06825*i,.83),(.08,.049,.345))
    for s in (-1,1):
        p.box(WHITE,(-4.924,y+1.026*s,.392),(.15,.118,.774))
    p.box("glow#f97831",(-4.925,y,.247),(.021,1.819,.067))
    for i in range(21):
        p.ell("marble#d1c6b3",(-4.916,y-.856+.086*i,.23+.021*sin(2*i)),
              (.063,.066,.058+.02*cos(i)),n=6,rings=3)
    # Layered, matte print of the ash ridges. Flat inlays maintain a crisp edge.
    p.box("walnut",(-4.965,y,1.795),(.062,1.602,.972))
    p.box("paint#d9b486",(-4.932,y,1.795),(.015,1.548,.918))
    p.rod("paint#b95d38",(-4.924,y-.32,1.953),(-4.918,y-.32,1.953),.185,n=16)
    for j,m in enumerate(("paint#b98569","paint#755450","paint#404744","paint#293435")):
        x = -4.914+j*.004
        pts = []
        for i in range(17):
            h = 1.87-.139*j+.075*sin(i*.67+1.1*j)+.036*sin(i*1.78+j)
            pts.extend([(x,y-.77+i*.09625,z) for z in (1.338,h)])
        p.mesh(m,pts,[(i,i+2,i+3,i+1) for i in range(0,32,2)])
    for s in (-1,1):
        c = y+1.619*s
        p.box(ASH,(-5.316,c,1.375),(.05,1.07,2.75))
        p.box(OAK,(-5.145,c,.306),(.391,1.06,.612))
        for a in (-1,1):
            p.box(OAK,(-5.14,c+a*.512,1.66),(.4,.043,2.18))
            p.box(OAK,(-4.94,c+a*.262,.316),(.034,.513,.563))
        for i in range(5):
            z = .6+i*.528
            p.box(OAK,(-5.138,c,z),(.407,1.063,.052))
            if i == 0:
                continue
            p.rod(GLOW,(-5.08,c,z-.04),(-5.08,c,z-.023),.053)
            _vase(p,-5.115,c+.18*s*(-1)**i,z-.50,.214+.032*i,
                  ("paint#c7b494","paint#56443d",WHITE,ASH)[i-1])
            if i in (1,4):
                for k,m in enumerate((WHITE,"paint#d2b680",INK,"paint#997460",WHITE)):
                    h = .17+.082*abs(sin(k))
                    p.box(m,(-5.095,c-.22*s*(-1)**i+.051*(k-2),z-.50+h/2),
                          (.166,.045,h))


def _chair(p, x, y, angle):
    # Continuous curved upholstered arm and back, low at the two ends.
    verts,faces = [],[]
    for i in range(17):
        u = i/16
        a = pi*(1.29*u-.145)+angle
        h = .582+.236*sin(pi*u)**.72
        for r,z in ((.424,.078),(.439,h-.066),(.407,h),(.34,h-.004),(.303,h-.068),(.312,.185)):
            verts.append((x+r*cos(a),y+r*sin(a),z))
        k = 6*i
        if i:
            for j in range(6):
                l = (j+1)%6
                faces.append((k-6+j,k+j,k+l,k-6+l))
    faces.extend([tuple(range(6)),tuple(range(101,95,-1))])
    p.mesh(GRAPHITE,verts,faces,smooth=True)
    _lathe(p,"black",x,y,0,[(0,.283),(.11,.292)],14)
    a,b = x+.083*sin(angle),y-.083*cos(angle)
    _lathe(p,GRAPHITE,a,b,.07,[(0,.313),(.06,.354),(.30,.36),(.35,.33),(.365,.264)],16)
    p.solid((x,y,.368),(.765,.766,.736))


def _lounge(p):
    _hearth(p)
    _lights(p,-2.12,10.15,4.04)
    p.box("linen#8d837b",(-1.982,10.191,.009),(4.66,3.72,.018))
    p.box("linen#bdb1a2",(-1.982,10.191,.018),(4.47,3.52,.011))
    p.box("linen#aa9d91",(-1.982,10.191,.025),(4.412,3.46,.012))
    # A long bench cushion, feather back and two loose pillows.
    p.box(ASH,(.62,10.14,.116),(.768,2.53,.177))
    p.box(ECRU,(.62,10.14,.274),(.941,2.76,.248),.051)
    p.box(ECRU,(.512,10.14,.431),(.755,2.34,.178),.067)
    p.box(ECRU,(.96,10.14,.546),(.245,2.72,.69),.078)
    for s in (-1,1):
        p.box(ECRU,(.62,10.14+s*1.27,.491),(.914,.236,.469),.092)
        p.box(ECRU,(.79,10.14+s*.574,.705),(.214,1.144,.546),.094,(0,10,0))
        p.box("linen#dcc6ae",(.525,10.14+s*.849,.685),(.222,.512,.491),.109,(8*s,17,-16*s))
    p.solid((.62,10.14,.415),(.929,2.76,.83))
    for s in (-1,1):
        _chair(p,-2.162+s*.829,11.735,-s*.364)
        a = 10.063+s*.53
        p.box(OAK,(-2.12,a,.214),(.806,.095,.37),.018)
        b = 10.063+s*.339
        p.box(ECRU,(-3.456,b,.38),(.454,.547,.147),.064)
        for k in (-1,1):
            p.box(ASH,(-3.456,b+k*.189,.186),(.351,.041,.327))
        p.solid((-3.456,b,.226),(.45,.542,.452))
    p.box(OAK,(-2.12,10.063,.427),(1.045,1.73,.09),.04)
    p.solid((-2.12,10.063,.235),(1.044,1.73,.47))


def ground(p):
    _kitchen(p)
    _lounge(p)
