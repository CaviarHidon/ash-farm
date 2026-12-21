"""Cedar's yard in local metres, with the street to the south.

The driveway, fence faces and planting are surface geometry. Only the
perimeter, trunks, number wall and furniture need separate blocking shapes.
"""
from math import cos, sin, sqrt, hypot, tau
from random import Random


TIMBER = "wood#aa8260"
BRONZE = "metal#393b39"
ASH = "metal#a9aba7"
CANVAS = "linen#767269"
STONE = "stone#dcd8cc"
EARTH = "stone#926c50"
GRASS = "lawn#829844"
SPRIG = ("leaf#425930", "leaf#66803d", "leaf#809341", "leaf#99a955")


def _strip(p, mat, x0, x1, y0, y1, z):
    p.mesh(mat, [(x0,y0,z), (x1,y0,z), (x1,y1,z), (x0,y1,z)], [(0,1,2,3)])


def _clip(poly, axis, edge, sign):
    """Trim a paver against a straight border without a row of cut-off corners."""
    out = []
    a = poly[-1]
    inside = sign*(a[axis]-edge) >= 0
    for b in poly:
        keep = sign*(b[axis]-edge) >= 0
        if keep != inside:
            t = (edge-a[axis])/(b[axis]-a[axis])
            out.append(tuple(i+(j-i)*t for i,j in zip(a,b)))
        if keep:
            out.append(b)
        a, inside = b, keep
    return out


def _drive(p, far):
    # The same poured base serves as mortar beneath the herringbone pattern.
    x, y = -2.125, -4.375
    p.box("stone#c3bdb2" if far else "stone#776e60", (x,y,-.028), (6.75,5.75,.094))
    p.box(STONE, (3.22,-4.805,-.023), (2.20,4.89,.094))
    if far:
        return
    for s in (-1,1):
        p.box(STONE,(x+3.299*s,y,.018),(.152,5.75,.024))
        p.box(STONE,(x,y+2.799*s,.018),(6.448,.152,.024))
        p.box("stone#a7a396",(3.22+s*1.035,-4.805,.026),(.13,4.89,.022))
    for i in range(1,7):
        _strip(p,"stone#766d60",2.25,4.19,-7.25+i*.699,-7.24+i*.699,.027)
    palette = ("stone#c6bfb1","stone#c2bbae","stone#cfc8bc","stone#c5bfb6","stone#bbb6ae")
    rng = Random(2392)
    # Each diagonal of a square grid alternates between a pair of horizontal
    # cells and a pair of vertical cells. Rotate their axes 45 degrees.
    k = .183/sqrt(2)
    edge = ((0,-5.348,1),(0,1.098,-1),(1,-7.098,1),(1,-1.652,-1))
    for i in range(-25,25):
        for j in range(-25,25):
            d = (i-j)%4
            if d not in (0,3):
                continue
            w,h = (2,1) if d == 0 else (1,2)
            poly = [(x+(u-v)*k,y+(u+v)*k,.026)
                    for u,v in ((i+.014,j+.014),(i+w-.014,j+.014),
                                (i+w-.014,j+h-.014),(i+.014,j+h-.014))]
            for plane in edge:
                poly = _clip(poly,*plane)
                if len(poly)<3:
                    break
            if len(poly)>=3:
                p.mesh(rng.choice(palette),poly,[tuple(range(len(poly)))])


# Centre lines of the slender metal numerals, viewed from the street.
_TWO = ((0,.79),(.075,.922),(.19,.99),(.348,1),(.48,.951),(.56,.85),(.566,.73),
        (.53,.63),(.43,.50),(.005,.02),(.005,0),(.59,0))
_THREE = ((0,1),(.56,1),(.56,.98),(.242,.587),(.374,.588),(.48,.55),(.56,.466),
          (.589,.323),(.57,.18),(.492,.072),(.36,.007),(.2,0),(.074,.062),(-.006,.157))
_NINE = ((.535,.559),(.408,.452),(.228,.43),(.084,.493),(.002,.607),(.001,.798),
         (.087,.936),(.23,1),(.393,.987),(.516,.896),(.57,.765),(.542,.573),(.174,0))


def _numeral(p, points, x, y):
    # A bevel-free swept ribbon gives readable type without text textures.
    spans = []
    for (a,b),(c,d) in zip(points,points[1:]):
        scale = .0105/hypot(c-a,d-b)
        spans.append(((b-d)*scale,(c-a)*scale))
    verts, faces = [], []
    for i,(a,b) in enumerate(points):
        u,v = spans[max(i-1,0)]
        r,s = spans[min(i,len(spans)-1)]
        denom = max(.55,1+(u*r+v*s)/.0105**2)
        for yy,sign in ((y,-1),(y,1),(y+.024,1),(y+.024,-1)):
            verts.append((x+.27*a+sign*(u+r)/denom, yy, .85+.27*b+sign*(v+s)/denom))
        if i:
            for j in (0,1,3):
                m,n = i*4+j,i*4+(j+1)%4
                faces.append((m-4,m,n,n-4))
    k = len(verts)-4
    faces.extend([(0,1,2,3),(k+3,k+2,k+1,k)])
    p.mesh("metal#242627",verts,faces)


def _entry(p, far):
    centre, size = (5.87,-4.93,.673),(2.93,.226,1.394)
    p.box(STONE,centre,size,0 if far else .009)
    if far:
        return
    p.solid(centre,size)
    for i,digit in enumerate((_TWO,_THREE,_NINE,_TWO)):
        _numeral(p,digit,4.75+.238*i,-5.065)
    for x in (4.62,5.63,6.47,7.13):
        for z in (.46,1.205):
            p.rod("stone#8a8377",(x,-5.042,z),(x,-5.046,z),.015,n=6)
    # Indirect slits in dark rectangular bollards, without extra light actors.
    for x,y in ((1.69,-6.62),(1.69,-3.1),(4.67,-3.1)):
        p.box(BRONZE,(x,y,.24),(.102,.119,.47))
        p.box("glow#ffd598",(x,y,.491),(.091,.111,.044))
        p.box(BRONZE,(x,y,.527),(.142,.154,.035))


def _fence(p, far, origin, along, length, height):
    # The local inward normal is on the left of the run.
    x,y = origin
    dx,dy = along
    def pt(u,v,z):
        return x+u*dx-v*dy,y+u*dy+v*dx,z
    def size(a,b,c):
        return (a,b,c) if dx else (b,a,c)
    wall = pt(length/2,0,height/2-.02),size(length,.077,height+.04)
    p.box("wood#a5876a" if far else "wood#654f3f",*wall)
    if far:
        return
    p.solid(*wall)
    p.box("wood#bea387",pt(length/2,0,height+.01),size(length,.148,.053))
    rng = Random(round(length*10))
    spans = round(length/2.65)
    for j in range(spans+1):
        p.box(TIMBER,pt(j*length/spans,0,height/2),size(.117,.122,height+.04))
    count = spans*12
    w = length/count
    for j in range(count):
        a,b = j*w+.004,(j+1)*w-.004
        p.mesh(rng.choice(("wood#aa8c70","wood#a48267","wood#b19377","wood#ab9076")),
               [pt(a,.046,0),pt(a,.046,height),pt(b,.046,height),pt(b,.046,0)],
               [(0,1,2,3)])


def _ground(p, far):
    if not far:
        p.solid((0,6.34,-.0285),(14.8,27.18,.093))
    for x,w,y,d in ((-6.47,1.94,-4.375,5.75),(4.345,6.19,-3.625,7.25)):
        p.box(EARTH,(x,y,-.032),(w,d,.086))
    for x,w,y,d in ((-6.47,1.94,7.12,17.24),(6.47,1.94,7.87,15.74),(0,14.88,17.85,4.22)):
        p.box(GRASS,(x,y,-.029),(w,d,.092))
    if far:
        return
    # Light and dark mowing bands with a feathered transition across the turf.
    verts,faces = [],[]
    for i in range(19):
        for j in range(5):
            verts.append((-7.32+i*14.64/18,15.82+j*1.005,.019))
            if i and j:
                k = len(verts)-1
                faces.append((k-6,k-1,k,k-5))
    start = len(p.verts)
    p.mesh(GRASS,verts,faces)
    for i,(x,y,_) in enumerate(verts,start):
        factor = .91+.11*sin(3.87*x)+.064*cos(x*.69+y*2.5)
        p.colors[i] = tuple(v*factor for v in p.colors[i][:3])+(1.,)


def _cedar(p, far, x, y, height, radius):
    """Tapered, overlapping sprays around an irregular evergreen silhouette."""
    p.rod("wood#694731",(x,y,0),(x,y,.58*height),.117,.052,n=5)
    if not far:
        p.solid((x,y,1.12),(.201,.201,2.24))
    rng = Random(int(x*300+y*30))
    n = 5 if far else 10
    profile = ((.09,.41),(.21,1.),(.53,.82),(.79,.57),(.994,.06))
    hues = ("leaf#293e2c","leaf#405831","leaf#53703b","leaf#688342")
    prev = None
    for t,r in profile:
        ring = []
        for j in range(n):
            a = j*tau/n+t
            d = r*radius*rng.uniform(.87,1.06)
            ring.append((x+d*cos(a),y+d*sin(a),height*(t+r*rng.uniform(-.063,.04))))
        if prev:
            for j in range(n):
                a,b,c,d = prev[j-1],prev[j],ring[j],ring[j-1]
                p.mesh(hues[min(3,int(2.1*t+rng.random()*1.25))],[a,b,c,d],[(0,1,2),(0,2,3)])
        prev = ring
    if far:
        return
    for j in range(118):
        a = j*2.39996
        t = rng.uniform(.138,.96)
        r = radius*(1.09-t**2)*rng.uniform(.79,1.04)
        def point(d,w,h):
            return x+r*(d*cos(a)-w*sin(a)),y+r*(d*sin(a)+w*cos(a)),height*(t+h)
        # Forked tips break the contour without small branches or alpha cards.
        p.mesh(hues[rng.choice((1,2,3) if t>.55 else (0,1,2))],
               [point(.66,0,-.065),point(1.05,-.22,.029),point(1.12,0,.092),
                point(.995,.23,.054)],[(0,1,2),(0,2,3)])


def _boxwood(p, far, x, y, size):
    centre = (x,y,size*.9)
    p.ell(SPRIG[0],centre,(size*.91,size*.84,size*.93),n=5,rings=3)
    if far:
        return
    for j in range(21):
        t = (j+1)*1.48/21-.54
        a = j*2.39996+x+y
        r = sqrt(1-t*t)
        def bud(d,w,h):
            return (x+size*(r*d*cos(a)-w*sin(a)), y+size*(r*d*sin(a)+w*cos(a)),
                    centre[2]+size*(t+h))
        p.mesh(SPRIG[(j%3)+(1 if t>.21 else 0)],
               [bud(.71,0,-.17),bud(1.,-.24,-.04),bud(1.15,.06,.2),bud(.96,.235,.03)],
               [(0,1,2),(0,2,3)])


def _plant(p, far):
    # The entry stays open between the clipped hedges. A pair of taller
    # conifers give depth to the view from the living room into the back yard.
    for spec in ((-6.32,-4.10,5.95,.83),(6.22,-2.05,4.95,.90),
                 (-6.13,16.68,4.60,.95),(5.78,18.22,5.65,1.18)):
        _cedar(p,far,*spec)
    for i in range(6):
        _boxwood(p,far,4.64+i*.469,-5.355,.205+.009*cos(i*3))
    for i in range(5):
        _boxwood(p,far,1.68,-5.92+i*.557,.247)
    for spec in ((-6.29,-5.81,.60),(-6.91,-5.38,.32),(-5.98,-2.55,.42),
                 (5.6,-3.69,.54),(6.51,-3.81,.40),(-5.68,18.87,.824),
                 (6.47,16.83,.62),(4.49,19.12,.58)):
        _boxwood(p,far,*spec)
