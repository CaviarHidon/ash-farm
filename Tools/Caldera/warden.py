"""Sculpt the crown, ribs and separate wing pairs in bind pose. Centimetres, X forward."""
from math import sin, cos, pi, tau
from random import Random

from station_geometry import add, sub, mul, dot, cross, unit


def sweep(s, group, material, points, radii, n=10, axis=(1, 0, 0)):
    """Parallel-transport elliptic sections along the spine of each shell."""
    vertices, faces = [], []
    for i, (p, r) in enumerate(zip(points, radii, strict=True)):
        tangent = unit(sub(points[min(i+1, len(points)-1)], points[max(i-1, 0)]))
        if abs(dot(axis, tangent)) > .99:
            axis = (0, 1, 0) if abs(tangent[1]) < .99 else (0, 0, 1)
        depth = unit(cross(tangent, axis))
        axis = cross(depth, tangent)
        a, b = r if isinstance(r, tuple) else (r, r)
        for j in range(n):
            t = tau*j/n
            vertices.append(add(p, add(mul(axis, a*cos(t)), mul(depth, b*sin(t)))))
            if i:
                l = (i-1)*n+j
                h = (i-1)*n+(j+1)%n
                faces.append((l, h, h+n, l+n))
    end = len(vertices)
    faces.extend([tuple(reversed(range(n))), tuple(range(end-n, end))])
    s.prism(group, material, vertices, faces)


def pod(s, g, m, center, size, n=14):
    x,y,z = center
    a,b,c = size
    sectors = [pi*(i+.2)/(n//2+.4) for i in range(n//2+1)]
    sweep(s,g,m,[(x-a*cos(t),y,z) for t in sectors],
          [(b*sin(t),c*sin(t)) for t in sectors],n,(0,1,0))


def arc(s,g,m,x,z,r,width,start=0,end=tau,ratio=1):
    count = max(3,round((end-start)*9))
    sweep(s,g,m,[(x,r*cos(t)*ratio,z+r*sin(t)) for t in
                  [start+(end-start)*i/count for i in range(count+1)]],
          [width]*(count+1),8)


def skin(s,g,top,bottom,faces,front,back):
    """Close a membrane along the actual boundary, sharing the rim vertices."""
    boundary={}
    for f in faces:
        for a,b in zip(f,f[1:]+f[:1]):
            if (b,a) in boundary:
                del boundary[b,a]
            else:
                boundary[a,b]=True
    offset=len(top)
    inside=[tuple(i+offset for i in reversed(f)) for f in faces]
    rim=[(b,a,a+offset,b+offset) for a,b in boundary]
    geo=s.groups[g]
    s.prism(g,front,top+bottom,faces+inside+rim)
    if back not in geo.slots:
        geo.slots.append(back)
    count=len(inside)+len(rim)
    geo.indices[-count:]=[geo.slots.index(back)]*count


def carapace(s):
    g = 'Warden_Body'
    s.pivot(g,(0,0,0))
    # The segmented abdomen curls into a heavy stinger.
    pod(s,g,'eclipse',(1,0,0),(125,89,79),24)
    for i in range(7):
        x,z = -69-34*i, -2-1.6*i*i
        r = 77-8*i
        pod(s,g,'jade',(x-15,0,z-3),(33,r*.87,r*.76))
        sweep(s,g,'dark',[(x+20,0,z+2),(x+9,0,z+2),(x-22,0,z),(x-36,0,z-5)],
              [(r*.75,r*.69),(r,r*.91),(r*.91,r*.82),(r*.64,r*.65)],16,(0,1,0))
        sweep(s,g,'brass',[(x+8,0,z+2),(x+5,0,z+2),(x-2,0,z+1)],
              [(r,r*.91),(r+1,r*.91+1),(r-.4,r*.90)],16,(0,1,0))
        sweep(s,g,'bone',[(x,0,z+r*.76),(x-30,0,z+r+8),(x-61,0,z+r+16)],[12,8,.8],6)
        for side in [-1,1]:
            pod(s,g,'aether',(x,side*r*.96,z-9),(4,4,8-i*.6),10)
    sweep(s,g,'brass',[(-286,0,-60),(-309,0,-91),(-320,0,-118),(-319,0,-159)],
          [21,19,11,.7],8)
    # Mask with a recessed, independently animated iris and a split coronal ring.
    pod(s,g,'dark',(87,0,0),(54,74,63),24)
    for x,r,mat,b in [(123,50,'brass',8),(126,44,'eclipse',7),(132,40,'amber_arc',2)]:
        arc(s,g,mat,x,0,r,b)
    eye = 'Warden_Eye'
    s.pivot(eye,(130,0,0))
    pod(s,eye,'amber_arc',(130,0,0),(21,38,38),32)
    pod(s,eye,'fault_warm',(136,0,0),(18,26,32),24)
    pod(s,eye,'eclipse',(150,0,0),(6,9,31),20)
    pod(s,eye,'bolide',(155,0,6),(2,2,14),14)
    pod(s,eye,'bolide',(153,12,13),(3,4,5),12)
    for i in range(24):
        t = tau*i/24
        sweep(s,eye,'brass',[(144,25*cos(t),25*sin(t)),(142,35*cos(t),35*sin(t))],[1,2],5)
    # Interleaved iris vanes protect the outer edge of the photoreceptor.
    for i in range(15):
        a=tau*i/15
        sweep(s,g,'dark',[(x,r*cos(a+q),r*sin(a+q))
              for x,r,q in [(111,56,0),(130,52,.08),(140,46,.17),(137,35,.25)]],
              [(8,7),(9,5),(5,3),.6],6,(0,-sin(a),cos(a)))
        pod(s,g,'brass',(137,50*cos(a+.08),50*sin(a+.08)),(2,2,2.5),7)
    for i in range(12):
        t = i*tau/12
        arc(s,g,'brass',43,49,112,4,t+.018,t+.497)
        arc(s,g,'aether',46,49,105,1.1,t+.043,t+.462)
        sweep(s,g,'brass',[(44,r*cos(t),49+r*sin(t)) for r in (103,113,128 if i%3 else 145)],
              [3,7,.5],6)
    for k in (-1,1):
        # Temple flanges, sculpted cheek guards, hooked mandibles.
        for i in range(3):
            z = 47-i*26
            sweep(s,g,'bone' if i==0 else 'dark',
                  [(133,k*(10+i*21),z),(125,k*(47+i*10),z+18),(92,k*(77+i*7),z+19),
                   (47,k*(122-i*7),z+31-i*15)],
                  [5,(16,21),(13,17),.6],7,(0,0,1))
        sweep(s,g,'brass',[(132,k*42,-25),(136,k*30,-46),(139,k*22,-75),(146,k*5,-94)],
              [11,15,9,.7],7)
        sweep(s,g,'aether',[(144,k*48,-17),(147,k*31,-45),(149,k*23,-64)],
              [.7,3,.8],6)
        # Separate ivory tines grow out of a dark root.
        stem = [(89,42,40),(92,66,76),(85,72,103),(70,111,139),(54,124,183),
                (48,121,208),(41,111,240 if k>0 else 221)]
        sweep(s,g,'bone',[(x,k*y,z) for x,y,z in stem],
              [22,17,15,12,7,4.6,.6 if k>0 else 3.8],10)
        # Compression folds at the horn root and fluted canines.
        for j in range(4):
            q=.12+j*.185
            pts=[(92-7*t,k*(66+6*t),76+27*t) for t in (q,q+.05,q+.13)]
            r=17.-2*q
            sweep(s,g,'bone',pts,[r-.4,r+1.6,r+.2],9)
        for j in range(5):
            z=22-j*10
            sweep(s,g,'bone',[(110,k*49,z),(119,k*(66+j*2),z-8),
                  (118,k*(77+1.5*j),z-20),(117,k*(72+j),z-33)],
                  [5,6,3,.42],6)
        for limb in [[(82,72,99),(89,51,121),(91,42,158),(98,50,192)],
                     [(68,110,137),(58,147,150),(34,166,189),(31,170,218)],
                     [(54,123,174),(81,129,194),(89,140,213)],
                     [(58,146,150),(55,179,159),(53,208,183)]]:
            sweep(s,g,'bone',[(x,k*y,z) for x,y,z in limb],
                  [10,7,4,.5] if len(limb)==4 else [7,5,.5],7)
        sweep(s,g,'brass',[(90,k*59,62),(92,k*66,77),(89,k*68,85)],[21,19,18],9)
        sweep(s,g,'aether',[(107,k*64,78),(100,k*75,104),(88,k*95,123),
                            (80,k*120,149),(66,k*121,180)],[1,3,1,2,.5],5)
        for i in range(3):
            x = 33-47*i
            sweep(s,g,'dark',[(x,45*k,-22),(x-36,89*k,-81),(x-75,117*k,-83),
                              (x-97,132*k,-141),(x-91,125*k,-175+i*10)],
                  [12,11,12,5,.5],8)
            pod(s,g,'brass',(x-75,117*k,-83),(17,13,12))
            sweep(s,g,'bone',[(x-75,117*k,-83),(x-114,137*k,-71),(x-144,155*k,-47)],
                  [10,7,.5],6)


def claw(s,side,k):
    g = 'Warden_Claw'+side
    s.pivot(g,(64,k*56,-30))
    points = [(64,56,-30),(78,93,-49),(74,139,-55),(106,164,-107),
              (140,161,-137),(174,129,-168),(202,89,-180),(225,37,-165)]
    sweep(s,g,'dark',[(x,k*y,z) for x,y,z in points],[25,23,21,17,15,12,7,.7],9)
    pod(s,g,'brass',(79,k*139,-56),(24,24,24))
    pod(s,g,'aether',(100,k*142,-56),(6,12,12))
    sweep(s,g,'bone',[(91,k*150,-68),(117,k*173,-106),(150,k*169,-139),
                      (179,k*134,-167),(209,k*84,-180),(225,k*37,-165)],
          [10,18,15,12,7,.7],7)
    for x,y,z in points[3:7]:
        sweep(s,g,'brass',[(x,k*y,z),(x+7,k*(y-20),z+21),(x+13,k*(y-23),z+36)],[8,5,.5],6)
    sweep(s,g,'aether',[(x+17,k*y,z) for x,y,z in points[3:6]],[1,3,.6],5)
    # Small hooked barbs follow the inside of the closing pincer.
    for j in range(6):
        q=(j+.5)/6
        x,y,z=175+31*q,132-47*q,-167-12*q
        sweep(s,g,'bone',[(x+7,k*y,z),(x+9,k*(y-3),z+9),
              (x+5,k*(y-7),z+17+4*sin(j*1.71))],[4,3,.33],6)


def wing(s,side,k,hind):
    g = 'Warden_'+('Hind' if hind else 'Fore')+side
    rng = Random(67+k+int(hind)*19)
    hinge = (-42,65*k,-7) if hind else (26,65*k,18)
    s.pivot(g,hinge)
    # Span, chord and surface offset follow the same cambered sheet on both sides.
    def pos(t,u,d=0):
        f = sin(pi*t)
        if hind:
            x = -42-145*t-52*t*t+27*f
            y = 65+375*t-88*t**5
            z = -7-148*t*t+68*f
            chord = (28+129*f)*(1-t**6)
        else:
            x = 26+97*f-58*t*t
            y = 65+462*t
            z = 18+137*t+35*f
            chord = (36+181*f)*(1-t**4)
        return (x-.72*u*chord+d+14*f*sin(pi*u),k*(y-26*u*f),
                z-.82*u*chord-.61*d-14*f*sin(pi*u))
    slices, strips = 42, 8
    verts, back, faces = [], [], []
    for i in range(slices+1):
        t = i/(slices+1)
        for j in range(strips+1):
            u = j/strips
            u *= 1-.083*sin(pi*8*t)**2-.057*sin(pi*13*t+.4*k)**4
            verts.append(pos(t,u))
            back.append(pos(t,u,-1.1-2.2*(1-u)*(1-t)))
            if i*j:
                v = i*(strips+1)+j
                faces.append((v-strips-2,v-strips-1,v,v-1))
    skin(s,g,verts,back,faces if k>0 else [f[::-1] for f in faces],'eclipse','dark')
    sweep(s,g,'dark',[pos(t/20,0) for t in range(21)],
          [19-18.3*(t/20)**1.6 for t in range(21)],11)
    for i in range(8):
        start = .078+i*.107
        end = start+.22-i*.007
        lift = (1-i/9)
        sweep(s,g,'bone' if i in [2,5,7] else 'brass',
              [pos(v,u,4) for v,u in [(start,.025),(start+.05,-.026),(end-.081,-.12),(end,-.21)]],
              [11*lift+5,(13*lift+6,19*lift+5),8*lift+4,.6],6)
        # Segmented mineral pennons, dark root with a thinner bright vein.
        finish = min(.954,start+.235)
        path = [(start-.035,.07),(start+.047,.33),(finish-.049,.68),
                (finish,.98),(finish+.015,1.19+rng.random()*.26)]
        w = (15 if hind else 19)*(1-.60*(i/8)**3)
        sweep(s,g,'jade' if i%3 else 'dark',[pos(t,u,1.8) for t,u in path],
              [4,(w,7),(w*.84,5),(w*.59,4),.6],8,(0,1,0))
        sweep(s,g,'brass',[pos(t,u,5) for t,u in path],[2,4,3,1.5,.5],6)
        sweep(s,g,'aether',[pos(t,u,d) for (t,u),d in zip(path[1:],(6.5,6,5,5))],
              [1,1.5,1,.4],5)
        # Secondary veins branch irregularly, with dark keratin at the margins.
        for j in range(3):
            u=.34+.115*j
            t=start+.05+.024*j
            sweep(s,g,'jade' if j!=1 else 'dark',
                  [pos(t,u,2.3),pos(t-.018,u+.09,2),pos(t-.014,u+.17,1.2),
                   pos(t+.025,u+.29,.6)],[2.3,2,1.4,.4],5)
        for j in range(3):
            u = .19+j*.11
            sweep(s,g,'brass',[pos(start+.017+j*.02,u,4),
                               pos(start+.052+j*.02,u+.022,2.5),
                               pos(start+.087+j*.02,u+.032,1.7)],[2.4,1.8,.3],5)
    sweep(s,g,'aether',[pos(t/20,.063,8-3*t/20) for t in range(2,20)],
          [2]*18,6)
    if hind:
        # A swallowtail trailing filament curves back towards the abdomen.
        sweep(s,g,'brass',[pos(.88,.45),pos(.99,.2),(-283,k*323,-178),
                           (-336,k*284,-183),(-394,k*270,-161)],[8,7,6,4,.6],7)
        return
    # A domed ocellus follows the local wing curvature. Each iris band seats
    # against the cap instead of passing through a flat, world-aligned disc.
    def spot(a,r,d):
        return pos(.585+.106*r*cos(a),.425-.205*r*sin(a),d)
    loops=32
    cap=[spot(tau*j/loops,r,d) for r,d in ((1,-1),(1,8),(.8,14),(.46,18),(.18,20))
         for j in range(loops)]
    shell=[(i+j,i+(j+1)%loops,i+loops+(j+1)%loops,i+loops+j)
           for i in range(0,loops*4,loops) for j in range(loops)]
    shell.extend([tuple(reversed(range(loops))),tuple(range(4*loops,5*loops))])
    s.prism(g,'eclipse',cap,shell if k>0 else [f[::-1] for f in shell])
    for r,b,m,d in [(.95,2.8,'brass',10),(.75,2,'jade',15),(.56,1.6,'aether',17.5)]:
        for start in [0,pi]:
            sweep(s,g,m,[spot(a,r,d)
                         for a in [start+pi*(j+.5)/17 for j in range(17)]],[b]*17,7)
    sweep(s,g,'brass',[spot(-pi/2,.47,18),spot(0,0,20),spot(pi/2,.47,18)],[.5,8,.5],6)


def build(s):
    carapace(s)
    for side,k in [('L',1),('R',-1)]:
        wing(s,side,k,False)
        wing(s,side,k,True)
        claw(s,side,k)
    # Finely tapered aim line. The runtime stretches local X to the impact point.
    s.pivot('Warden_Ray',(0,0,0))
    sweep(s,'Warden_Ray','amber_arc',[(0,0,0),(8,0,0),(94,0,0),(100,0,0)],
          [1.8,.9,.5,.2],7)
