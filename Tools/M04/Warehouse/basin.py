"""Dry lake basin, authored in cm. In Main (x,y,z) becomes (y,x,z), independently of the depot."""
from bisect import bisect_right
from math import cos, sin, hypot, atan2, floor
from random import Random

import relics
import scrub
import expedition
import firmament
import refraction_gate
import ark_wreck
import crystal_garden
import lost_city
import causeway


def ramp(a, b, x):
    t = max(0., min(1., (x-a)/(b-a)))
    return t*t*(3-2*t)


def noise(x, y, wavelength):
    x, y = x/wavelength, y/wavelength
    i, j = floor(x), floor(y)
    u, v = ramp(0,1,x-i), ramp(0,1,y-j)
    def n(i, j):
        a = sin(i*127.1+j*311.7)*43758.5453
        return (a-floor(a))*2-1
    return ((n(i,j)*(1-u)+n(i+1,j)*u)*(1-v) + (n(i,j+1)*(1-u)+n(i+1,j+1)*u)*v)


def road(y):
    return -4000 + 132*sin(y/1450) + 880*ramp(4100,13300,abs(y))*sin(y/1840)


def margin(x, y):
    # Protect Floor_0's original 20 x 45 m construction zone and the complete relocated depot.
    return min(max(abs(x)-2250, abs(y)-1000),
               max(abs(x+1760)-1090, abs(y-1280)-1180))


def clear(x, y, r):
    if expedition.distance(x,y) < 260+r or any(hypot(x-u,y-v)<a+r for u,v,a,_ in expedition.SITES):
        return False
    if margin(x,y) < r+34 or abs(x-road(y)) < 405+r:
        return False
    if -4580-r < x < -840+r and -862-r < y < -115+r:
        return False
    if -11900-r < x < -5920+r and 3900-r < y < 6030+r:
        return False
    if any(hypot(x-u,y-v)<535+r for u,v in [(5190,1860),(5650,6980),(5400,-6640)]):
        return False
    # Revetments around the old seed station. Leave the gap onto the road open.
    return not any(abs(x-u)<l+r and abs(y-v)<w+r for u,v,l,w in PERIMETER)


def height(x, y):
    d = margin(x,y)
    if d <= 70:
        return -1.4
    r, theta = hypot(x,y), atan2(y,x)
    wind = noise(x+316,y*1.7,1050)
    gullies = noise(x+210*wind,y,560)
    # Abraded salt flats, crosswind sand drifts, then a broken rim of sedimentary cliffs.
    z = (185*noise(x,y,2650) + 49*wind + 18*gullies + 6*noise(x,y,209)
         + 12*sin(.013*y+.004*x+wind) - 14)
    z += ramp(3100,10700,r)*(210*noise(x,y,3870)+51)
    z *= ramp(65,940,d)
    z += ramp(9700,21900,r)*(570 + 845*noise(x,y,4110)+247*wind)
    rim = r + 2360*sin(4*theta)+1430*sin(9*theta)+1320*wind
    mesa = ramp(15000,22300,rim)*(1-ramp(23700,28000,rim))
    z += mesa*(1320+1280*noise(x+300,y,4580)+220*gullies)
    # Low passes and broad uplifts break the silhouette. Reserve the sharpest
    # changes in elevation for the foreland mesas, not every distant summit.
    z += ramp(22000,37700,rim)*(3720+1360*sin(theta*3+.48)+1910*noise(x,y,7900)+305*wind)
    # A graded highway bed and the dirt turn-off, both tucked under the scoured shoulders.
    blend = (1-ramp(390,880,abs(x-road(y))))*(1-ramp(11300,14500,abs(y)))
    z = z*(1-blend)+blend*(46*sin(y/1560)+23*sin(y/590)-28)
    if x < -2160 and -1450 < y < 420:
        z *= 1-(1-ramp(300,880,abs(y+480)))*ramp(-3850,-2720,x)
    return expedition.grade(x,y,z-1.4)


def paint(x,y):
    """Vertex R blends gravel over fine soil. G modulates sun bleaching and the old wheel ruts."""
    sandy = noise(x+700,y,775)
    streak = noise(x,y+900,202)
    grain = noise(x+200,y*1.7,90)
    gravel = .47+.39*sandy+.24*streak+.12*grain
    light = .71+.13*noise(x+45,y,421)+.12*streak+.07*grain
    # Worn track to the scale, entrance and the dry alleys. No separate coplanar decals.
    def rut(dist, width):
        return .22*(1-ramp(4,38,abs(abs(dist)-width)))+.085*(1-ramp(width,width+100,abs(dist)))
    # The cart turns along a quarter circle into receiving. Centre and tangent
    # line up at both ends, even where the dirt lane meets the broken highway.
    if x < -1680:
        arc = y+470+39*(1-cos((x+1680)/344))
    elif y<50:
        arc = hypot(x+1680,y-50)-520
    else:
        arc = x+1160
    lane = max(rut(arc,69)*ramp(-3720,-3330,x)*(1-ramp(303,422,y)),
               rut(x+2384+72*ramp(-95,-548,y),43)*(1-ramp(415,628,y))*ramp(-488,-170,y)*.48,
               rut(y-218+14*sin(x/188),47)*ramp(-1150,-765,x)*(1-ramp(1810,2270,x))*.7)
    lane *= .79+.26*streak+.21*grain
    light -= lane
    gravel += lane*.77
    if max(abs(x),abs(y))>1280 and margin(x,y)>15:
        d = expedition.distance(x,y)
        trail = (1-ramp(125,268,d+streak*32))
        light -= trail*(.21+.12*grain)
        gravel += trail*.6
    return (max(.02,min(.97,gravel)),max(.24,min(1,light)),0,1)


# Sampling density follows the player. Use exactly the same split triangles for all foundations.
_half = [*range(0,2880,36),*range(2880,5040,90),*range(5040,21552,160),
         *range(21552,28552,350),*range(28552,45600,730)]
GRID = [-v for v in _half[:0:-1]]+_half


def landscape(s):
    n = len(GRID)
    points = [(x,y,height(x,y)) for y in GRID for x in GRID]
    expedition.limit_slopes(points,n)
    # Keep the massive outer skirts out of the farm's nav bounds. Adjacent patches
    # share a complete row/column and the same global UV & vertex paint functions.
    cuts = (0,GRID.index(-3600),GRID.index(3600),n-1)
    for a,(x0,x1) in enumerate(zip(cuts,cuts[1:])):
        for b,(y0,y1) in enumerate(zip(cuts,cuts[1:])):
            w = x1-x0+1
            tile = [points[j*n+i] for j in range(y0,y1+1) for i in range(x0,x1+1)]
            faces = []
            for row in range(y1-y0):
                for i in range(row*w, row*w+w-1):
                    faces.extend(((i,i+1,i+w+1), (i,i+w+1,i+w)))
            name = 'Basin' if a==b==1 else f'Basin_{a}{b}'
            s.prism(name,'alluvium',tile,faces)
    def ground(x,y):
        i,j = bisect_right(GRID,x)-1,bisect_right(GRID,y)-1
        k = j*n+i
        a,b,c,d = [points[p][2] for p in (k,k+1,k+n,k+n+1)]
        u = (x-GRID[i])/(GRID[i+1]-GRID[i])
        v = (y-GRID[j])/(GRID[j+1]-GRID[j])
        return a*(1-max(u,v))+d*min(u,v)+b*max(0,u-v)+c*max(0,v-u)
    return ground


PERIMETER = [(-3130,1460,65,1090),(-1370,2840,1440,65),(1340,1945,1190,65),
             (2620,355,65,930),(1370,-1500,1270,65),(-2420,-1620,690,65)]


def build(s):
    ground = landscape(s)
    highway(s,ground)
    perimeter(s,ground)
    relics.build(s,ground)
    scrub.build(s,ground,clear)
    expedition.talus(s,ground,clear)
    refraction_gate.build(s,ground)
    ark_wreck.build(s,ground)
    crystal_garden.build(s,ground)
    lost_city.build(s,ground)
    causeway.build(s,ground)
    expedition.wayfinding(s,ground)
    return firmament.build(s,ground)

def highway(s,ground):
    """Broken asphalt lifts, battered edge posts, pale paint worn down to narrow islands."""
    rng = Random(5474)
    group = "Road"
    def lane(dx,y,h=0):
        x = road(y)+dx
        return x,y,ground(x,y)+8+.014*(338-abs(dx))+h
    def shoulder(i,side):
        return 331+28*noise(i*80,side*264,184)+11*sin(1.8*i+side)
    for i in range(-52,52):
        if i in (-23,-22,14,32,33,34,35):
            continue
        y = 228*i
        for side in (-1,1):
            if (i,side) in [(-37,-1),(13,1),(15,1),(-19,-1)]:
                continue
            a = rng.uniform(3,13) if rng.random()<.17 else .15
            outer, end = shoulder(i,side), shoulder(i+1,side)
            bite = rng.uniform(28,103) if rng.random()<.18 else rng.uniform(-5,7)
            profile = [(.5,y+a),(outer,y+a),(outer+rng.uniform(-11,9),y+63),
                       ((outer+end)/2-bite,y+111),(end-rng.uniform(0,21),y+167),
                       (end,y+228),(.5,y+228)]
            verts = [lane(side*x,t,h) for h in (0,-40) for x,t in profile]
            n = len(profile)
            faces = [tuple(range(n)),tuple(reversed(range(n,n+n)))]
            faces += [(k,k+n,(k+1)%n+n,(k+1)%n) for k in range(n)]
            if side == -1:
                faces = [f[::-1] for f in faces]
            s.prism(group,"tarmac",verts,faces)
            if rng.random() < .91:
                dx = side*13
                for k in range(5):
                    if rng.random()<.14: continue
                    t = y+12+42*k
                    left,right = dx-rng.uniform(1,5),dx+rng.uniform(2,5)
                    stripe = [(left,t),(right,t+2),(right,t+40),(left,t+rng.uniform(25,41))]
                    s.prism(group,'ochre',[lane(x,v,1.4) for x,v in stripe],[(0,1,2,3)])
            # Crumbled tarmac and windblown gravel collecting on both shoulders.
            for k in range(rng.randint(2,7)):
                t = y+rng.uniform(0,228)
                x = road(t)+side*(outer+rng.uniform(-14,74))
                size = rng.uniform(5,22)
                s.box(group,rng.choice(('basalt','shale','tarmac')),(x,t,ground(x,t)+size*.1),
                      (size,size*1.42,size*.6),rot=(17,rng.uniform(-20,28),rng.uniform(-65,65)))
            if i%3 or -5<=i<=2 or rng.random()<.26 or (side==1 and i in (6,9)):
                continue
            x = road(y)+side*384
            z = ground(x,y)
            s.box(group,'concrete_dark',(x,y,z+30),(17,21,91),2)
            s.box(group,'ink',(x,y,z+66),(18,22,18))
            s.box(group,'orange',(x,y-11.5,z+66),(10,2,7))
    # Broken marker at the turnoff, alive with the same blue strip as the depot.
    x,y = -3330,-43
    z = ground(x,y)
    for u in [x-87,x+87]:
        s.box(group,'concrete_dark',(u,y,z+14),(42,52,57),4)
        s.box(group,'rust',(u,y,z+172),(12,13,301),1)
    s.box(group,'dark',(x,y-11,z+247),(274,13,122),4)
    s.box(group,'painted',(x,y-19,z+247),(265,5,114),1)
    s.box(group,'cyan',(x-3,y-22,z+296),(232,2,3))
    s.text(group,'white','GREYLINE',(x,y-22.5,z+264),31)
    s.text(group,'yellow','04   DEPOT',(x-27,y-22.5,z+216),20)
    for dz in (-1,1):
        s.beam(group,'white',(x+68,y-24,z+217+dz*15),(x+94,y-24,z+217),4,6)


def perimeter(s,ground):
    """Gaps in a windbreak of spliced steel posts, sagging wire and corrugated field repairs."""
    rng = Random(1005)
    g = 'Windbreak'
    # Keep the original scatter exclusion zones. The fence itself now runs
    # behind the buildings, with the north trail open between the two wings.
    fences = list(PERIMETER)
    fences[0] = (-3180,2530,337,65)
    fences[2] = (1710,2440,750,65)
    for row,(x,y,dx,dy) in enumerate(fences):
        vertical = dx<dy
        length = max(dx,dy)
        n = round(length/248)*2
        last = None
        for j in range(n+1):
            u = length*(j*2/n-1)
            offset = rng.uniform(-6,6)
            a,b = (x+offset,y+u) if vertical else (x+u,y+offset)
            z = ground(a,b)
            tilt = rng.uniform(-13,13)
            h = rng.uniform(125,169)
            if j == n//2 and row%2 == 1:
                h,tilt = 58,31
            p,q = (a+tilt,b) if vertical else (a,b+tilt)
            s.box(g,'concrete_dark',(a,b,z+7),(31,32,48),3)
            s.beam(g,'rust',(a,b,z-3),(p,q,z+h),10,10)
            s.beam(g,'ochre',(p,q,z+h),(p,q,z+h+13),11,11)
            if last and j != n//2:
                x0,y0,z0,h0 = last
                def pos(t,k,w=0):
                    return (x0+(p-x0)*t+(w if vertical else 0),
                            y0+(q-y0)*t+(0 if vertical else w),
                            z0+(z-z0)*t + k*(h0+(h-h0)*t)-36*t*(1-t))
                for k in (.26,.52,.79,.96):
                    for i in range(4):
                        s.cyl(g,'dark',pos(i/4,k),pos((i+1)/4,k),.98,5)
                if (row+j)%4 in (1,2) and min(h,h0)>115:
                    for k in (.25,.81):
                        s.beam(g,'steel',pos(0,k),pos(1,k),7,8)
                    # Folded, patched screens with irregular sheared tops.
                    mat = rng.choice(['painted','rust','steel'])
                    start = rng.uniform(.04,.25)
                    end = rng.uniform(.75,.94)
                    for i in range(16):
                        pa,pb = [start+(end-start)*v/16 for v in (i,i+1)]
                        def corner(t,k,w):
                            return pos(t,k,5+(w%2)*4)
                        high = .91+rng.uniform(-.042,.035)
                        pts = [corner(pa,.14,i),corner(pb,.14,i+1),
                               corner(pb,high,i+1),corner(pa,high,i)]
                        s.prism(g,mat,[tuple(p[k]+(d if k==int(not vertical) else 0)
                                          for k in range(3)) for d in (0,1.5) for p in pts],
                                [(0,1,2,3),(7,6,5,4),(3,2,6,7),(0,4,5,1)])
            last = p,q,z,h
