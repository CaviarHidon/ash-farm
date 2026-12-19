"""The tide turns north. Small ground filaments are visual only; the bridge and roots of the
large flowers have Pawn collision. Distances below use local east, north and up in cm.
"""
from math import sin, cos, pi, tau, hypot, dist, ceil
from random import Random
from station_geometry import Station, add, mul, unit, cross, dot, sub
from ranges import Survey
from rim import keepouts
import basin
import expedition

# Matches the three live nodes in EclipseBasin.cpp.
NODES = [(-15300,16000,1180), (7500,8000,212), (-13700,-9000,95)]
PULSES = ["BlightNorth", "BlightEast", "BlightSouth"]
CENTRE = "BlightCore"
BRIDGE = "BlightBridge"
ROOTS = "BlightRoots"
GROVE = "BlightGrove"
CURRENT = "current"


def tube(s, g, m, points, radii, n=6, squash=1.0):
    # Transport the local frame along the path to avoid kinks on near-vertical stalks.
    vertices, faces = [], []
    tangent = unit(sub(points[1], points[0]))
    u = unit(cross((0,0,1) if abs(tangent[2])<.95 else (1,0,0),tangent))
    for i,p in enumerate(points):
        d = unit(sub(points[min(i+1,len(points)-1)],points[max(i-1,0)]))
        if abs(dot(d,u))>.97:
            u=unit(cross(d,(0,0,1) if abs(d[2])<.95 else (1,0,0)))
        v=unit(cross(d,u))
        u=unit(cross(v,d))
        r=radii[i] if isinstance(radii,(tuple,list)) else radii
        for k in range(n):
            a=tau*k/n
            vertices.append(add(p,add(mul(u,r*cos(a)),mul(v,r*sin(a)*squash))))
            if i:
                j=i*n+k
                b=i*n+(k+1)%n
                faces.append((j-n,b-n,b,j))
    faces.extend([tuple(reversed(range(n))),tuple(range(len(vertices)-n,len(vertices)))])
    s.prism(g,m,vertices,faces)


def berry(s,g,m,p,r,h=None,n=8):
    h=h or r
    tube(s,g,m,[add(p,(0,0,h*z)) for z in (-1,-.5,.17,.77,1)],
         [r*.1,r*.84,r,r*.62,r*.09],n)


def petals(s,g,live,base,sz,count,twist=1):
    """Curled split sheaths around a glowing polyp. Exposed ribs form a fluted crown."""
    x,y,z=base
    for k in range(count):
        a=tau*k/count
        H=sz*(1+.23*cos(9*a))
        points=[]
        for i,r in enumerate((.08,.35,.49,.44,.26)):
            b=a+twist*.22*i
            points.append((x+H*r*cos(b),y+H*r*sin(b),z+i*.255*H))
        tube(s,g,"eclipse" if k%2 else "jade",points,[sz*f for f in (.21,.23,.17,.095,.005)],7,.55)
        vein=[add(p,(sz*.062*cos(a+i*.22*twist),sz*.062*sin(a+i*.22*twist),sz*.029)) for i,p in enumerate(points)]
        tube(s,live,CURRENT,vein,[sz*f for f in (.014,.03,.033,.021,.003)],5)
        if k%2==0:
            q=points[2]
            spine=[points[1],q,add(q,(sz*.24*cos(a),sz*.24*sin(a),sz*.42))]
            tube(s,g,"bone",spine,[sz*.087,sz*.067,sz*.003],6)
            berry(s,live,"lilac",points[3],sz*.043,sz*.075)
    berry(s,live,CURRENT,(x,y,z+.62*sz),sz*.23,sz*.36,15)
    berry(s,g,"geode",(x,y,z+.29*sz),sz*.27,sz*.36,13)


def tree(s,p,sz,phase,live,hero=False):
    """Siphon trunks bend toward the light. Sparse trees are arranged in small clonal patches."""
    x,y,z=p
    stem=[]
    for i in range(6):
        t=i*.2
        a=phase+t*3.2
        stem.append((x+sz*t*.16*cos(a),y+sz*t*.16*sin(a),z+(t-.19)*sz))
    tube(s,GROVE,"eclipse",stem,[sz*f for f in (.19,.13,.076,.06,.08,.14)],9)
    for i in range(5 if hero else 3):
        a=phase+i*2.4
        points=[(x+sz*.42*cos(a),y+sz*.42*sin(a),z-sz*.25)]
        for j,(q,r) in enumerate(zip(stem[1:],(.27,.108,.076,.091,.13))):
            b=a+.37*j
            points.append(add(q,(r*sz*cos(b),r*sz*sin(b),0)))
        tube(s,GROVE,"jade" if i%2 else "geode",points,[sz*f for f in (.08,.087,.05,.036,.042,.048)],6)
        tube(s,live,CURRENT,[(q[0]+sz*.04*cos(a+.37*(j-1)),q[1]+sz*.04*sin(a+.37*(j-1)),q[2])
                              for j,q in enumerate(points)],[sz*f for f in (.004,.014,.018,.009,.01,.005)],4)
        if hero:
            q=points[3]
            mid=add(q,(sz*.25*cos(a),sz*.25*sin(a),.22*sz))
            top=add(q,(sz*.42*cos(a),sz*.42*sin(a),.33*sz))
            tube(s,GROVE,"eclipse",[q,mid,top],[sz*.087,sz*.042,sz*.02])
            berry(s,live,"fault_amber",top,sz*.035,sz*.065)
            tube(s,GROVE,"geode",[top,add(top,(20,16,-sz*.145)),add(top,(0,0,-sz*.26))],
                 [sz*.013,sz*.008,sz*.003],4)
    if hero:
        petals(s,GROVE,live,stem[-1],sz*.53,8,1 if x<0 else -1)
    else:
        berry(s,live,CURRENT,stem[-1],sz*.12,sz*.21)
        for k in range(3):
            a=phase+k*tau/3
            q=add(stem[-1],(sz*.16*cos(a),sz*.16*sin(a),.09*sz))
            tube(s,GROVE,"jade",[stem[-2],q,add(q,(0,0,.21*sz))],[sz*.085,sz*.066,sz*.006],5)


def front(s):
    """The two strands cling to the outside of the 04 causeway and diminish toward Brooklyn."""
    def road(n):
        return 1191+9309*min(1,max(0,(n-18000)/25000))
    for side in (-1,1):
        for j in range(3):
            start=17700+135*j
            end=(54100 if side==1 else 51900)-j*2700
            pts,radii=[],[]
            for i in range(199):
                t=i/198
                n=start+(end-start)*t
                w=1-.89*t
                a=t*54+3*side+j*1.97
                e=-16200+side*(565+w*(22+78*cos(a)))
                z=road(n)+44+w*(59+111*sin(a))+12*sin(3*a)
                pts.append((e,n,z))
                radii.append(w*(68-j*12)*(1+.2*sin(i*.86)))
            tube(s,BRIDGE,("eclipse","jade","geode")[j],pts,radii,7)
            tube(s,PULSES[0],CURRENT,[(e-side*r*.49,n,z+r*.71) for (e,n,z),r in zip(pts,radii)],
                 [r*.26 for r in radii],5)
            for i in range(6+j*2,193,13):
                e,n,z=pts[i]
                r=radii[i]
                berry(s,PULSES[0],"lilac" if i%2 else CURRENT,(e,n,z+r),r*.65,r*1.15)
                # Capillary fingers crawling onto the shoulder, flush enough for a tyre.
                if j==1:
                    pts2=[]
                    for t in (0,.18,.38,.6,.8,1):
                        x=e-side*t*5*r
                        y=n+r*(t+sin(t*7))
                        pts2.append((x,y,road(y)+6+max(0,1-t*3)*(z-road(n))))
                    tube(s,PULSES[0],CURRENT,pts2,[r*.27,r*.14,6,4,3,1],5,.53)
        for k,n in enumerate((18900,21800,27500,29900,36400,40100,43500,46200,48550,51000)):
            h=(1-(n-17000)/40000)*676
            a=(-16200+side*558,n,road(n))
            q=add(a,(side*h*.38,66,h*.79))
            tube(s,BRIDGE,"eclipse",[add(a,(0,0,-185)),a,add(a,(side*h*.39,25,h*.38)),q],
                 [h*.11,h*.188,h*.101,h*.05],9)
            petals(s,BRIDGE,PULSES[0],q,h*.6,5,side)
    # Great ribs blown open above the viaduct. Min. clear span at 3 m is over 8 m.
    for idx,n in enumerate((19500,24900,33200)):
        for side in (-1,1):
            for j in range(3):
                pts=[]
                for i in range(10):
                    t=i/9
                    w=1-idx*.13
                    e=-16200+side*(560*(1-t**3)+sin(t*pi)*294*w)
                    y=n+side*sin(t*pi)*147+j*185
                    z=road(y)-151+sin(t*pi*.55)*w*(1680-160*j)
                    pts.append((e,y,z))
                r=[(1-.56*i/9)*(106-20*j) for i in range(10)]
                tube(s,BRIDGE,"eclipse" if j!=1 else "jade",pts,r,9)
                tube(s,PULSES[0],CURRENT,[(e-side*a*.83,y,z-a*.44) for (e,y,z),a in zip(pts,r)],
                     [a*.23 for a in r],6)
                for i in (3,5,7):
                    e,y,z=pts[i]
                    end=(e-side*128,y-86,z-87)
                    tube(s,BRIDGE,"bone",[(e,y,z),(e-side*78,y-39,z-58),end],[43,26,2],7)
                    berry(s,PULSES[0],"lilac",(e,y-69,z),26,42)
        berry(s,PULSES[0],CURRENT,(-16200,n+94,road(n+94)+1450-idx*220),92,128)


def build():
    s=Station()
    survey=Survey()
    floor=survey.ground
    rng=Random(34177)
    front(s)
    # A heart on an ossified open frame. Its contents contract when the player cauterises it.
    petals(s,"BlightFrame","BlightHeart",(0,0,4),325,7)
    for k in range(7):
        a=k*tau/7
        tube(s,"BlightFrame","eclipse",[(180*cos(a),180*sin(a),-95),(113*cos(a),113*sin(a),24),(0,0,79)],
             [19,39,55],7)
    # Keep a continuous skin at the source. The structural path of the original hall is unchanged.
    for side in (-1,1):
        for turn in (-1,1):
            for j in range(4):
                pts=[]
                for i in range(23):
                    t=i/22
                    a=j*1.65+t*(5.7 if side<0 else 8.1)
                    r=(338-90*t)*(1+.14*sin(t*17+j))
                    pts.append((side*(1775+r*cos(a)),turn*(772+r*.57*sin(a)),t*(3110-340*j)-32))
                radii=[(65-j*6)*(1-i*.044) for i in range(23)]
                tube(s,ROOTS,"eclipse" if j%2 else "geode",pts,radii,7)
                tube(s,CENTRE,CURRENT,[(x,y+turn*r*.88,z) for (x,y,z),r in zip(pts,radii)],[r*.24 for r in radii],5)
                for i in (5,8,13):
                    x,y,z=pts[i]
                    berry(s,CENTRE,"lilac",(x,y+turn*radii[i],z),21,41)
    regions=[
        # Each trunk forks along a former watercourse. Do not tile the biome uniformly.
        (0,[(-17,8),(-33,17),(-47,60),(-82,79),(-117,126),(-153,160),(-156,182)]),
        (0,[(-19,6),(-73,9),(-112,21),(-163,5),(-214,13)]),
        (0,[(-55,68),(-102,57),(-136,101),(-190,120)]),
        (0,[(-78,79),(-50,126),(-77,186),(-100,221)]),
        (1,[(18,8),(27,31),(61,47),(75,80),(96,127),(85,177)]),
        (1,[(16,8),(50,2),(78,13),(125,3),(185,-15),(216,-62)]),
        (1,[(22,6),(37,75),(16,117),(2,162)]),
        (1,[(68,49),(105,54),(131,99),(194,130)]),
        (1,[(124,6),(114,-42),(166,-75),(219,-115)]),
        (2,[(-16,-8),(-38,-35),(-84,-40),(-113,-59),(-137,-90),(-141,-120)]),
        (2,[(-22,-16),(-15,-55),(-43,-92),(-62,-127),(-124,-158),(-146,-208)]),
        (2,[(-89,-49),(-153,-32),(-191,-76),(-232,-102)]),
        (2,[(17,-8),(34,-37),(72,-62),(111,-99),(133,-131),(172,-185)]),
        (2,[(18,-7),(10,-67),(18,-98),(2,-163),(35,-195),(77,-250)]),
        (2,[(-30,-77),(-5,-115),(-65,-193),(-102,-245)])]
    reservations=[(u*100,v*100,r*100) for u,v,r,key in keepouts() if key!="trail"]
    reservations.extend((u,v,600) for u,v,_ in NODES)
    reservations.extend([(9100,17800,3240),(-14500,-12500,3030),(0,0,3730)])
    planted=[]
    def clear(x,y,r):
        if abs(y)>18500 or abs(x)>17800 or abs(x-basin.road(y))<510+r or expedition.distance(x,y)<385+r:
            return False
        if any(hypot(x-u,y-v)<rad+r for u,v,rad in reservations+planted):
            return False
        if any(hypot(x-u,y-v)<rad+r for u,v,rad,_ in expedition.SITES):
            return False
        if max(survey.obstacles(x,y,r),default=-100000)>floor(x,y)+68:
            return False
        return True
    def plant(x,y,h,live,major):
        clearance=h*.46
        if not clear(x,y,clearance):
            return False
        tree(s,(x,y,floor(x,y)),h,rng.random()*tau,live,major)
        planted.append((x,y,clearance))
        return True
    for section,route in regions:
        live=PULSES[section]
        for (x,y),(a,b) in zip(route,route[1:]):
            d=hypot(x-a,y-b)
            dx,dy=(x-a)/d,(y-b)/d
            wave=rng.uniform(-1,1)
            count=ceil(d/1.42)
            coords=[]
            for i in range(count+1):
                t=i/count
                sway=sin(t*pi)*(288*wave+125*sin(8*t)+56*cos(t*16))
                u=100*(x+(a-x)*t)+dy*sway
                v=100*(y+(b-y)*t)-dx*sway
                z=floor(u,v)
                w=min(1,max(.08, (expedition.distance(u,v)-175)/260),
                      max(.08,(abs(u-basin.road(v))-320)/260))
                if section==0 and v>12000 and abs(u+16200)<610:
                    w=.07
                r=w*(87+18*cos(t*14)+24*sin(t*9))*rng.uniform(.83,1.16)
                coords.append((u,v,z,r))
                if i%9==3:
                    # Fine capillaries are smaller on open road, broader at the margins.
                    sign=rng.choice([-1,1])
                    end=[]
                    reach=rng.uniform(590,1680)
                    for j in range(10):
                        f=j/9
                        h=reach*f
                        side=sign*(h*.76+108*sin(6*f))
                        px=u+dy*side-dx*h*.67
                        py=v-dx*side-dy*h*.67
                        end.append((px,py,floor(px,py)+r*.06))
                    tube(s,ROOTS,"eclipse",end,[r*(.52-.5*j/9) for j in range(10)],5,.41)
                    tube(s,live,CURRENT,[(p,q,h+r*.19*(1-j/10)) for j,(p,q,h) in enumerate(end)],
                         [max(1,r*.13*(1-j/10)) for j in range(10)],4)
                if i%15==1 and w>.72:
                    if i%30==1 and rng.random()<.6:
                        plant(u,v,rng.uniform(1050,2390),live,True)
                    for j in range(rng.randrange(2,6)):
                        plant(u+rng.uniform(-840,840),v+rng.uniform(-780,780),rng.uniform(175,724),live,False)
                if i%5==1 and w>.64:
                    berry(s,live,"lilac",(u+r*.82*dy,v-r*.82*dx,z+r*.18),r*.31,r*.55,6)
            tube(s,ROOTS,"eclipse",[(u,v,z-4) for u,v,z,r in coords],[r*2.7 for u,v,z,r in coords],8,.126)
            tube(s,ROOTS,"jade",[(u,v,z+1) for u,v,z,r in coords],[r for u,v,z,r in coords],7,.66)
            for side in (-1,1):
                conduit=[]
                for i,(u,v,z,r) in enumerate(coords):
                    step=side*(.56+sin(i*.74)*.21)
                    conduit.append((u+r*dy*step,v-r*dx*step,z+r*.49))
                tube(s,live,CURRENT if side>0 else "sunset",conduit,[max(2,r*.154) for u,v,z,r in coords],5)
    print("BLIGHT_GROVE",len(planted))
    return s
