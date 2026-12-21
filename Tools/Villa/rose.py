"""White garden walls, stone and brick paths, roses and clipped boxwood.

Coordinates are in villa metres. Stems and the shaded cores of the principal
plantings stay with the boundary walls when the leaf detail streams out.
"""
from math import cos, sin, tau, sqrt, pi
from random import Random

CREAM = "plaster#f3e9ce"
CAP = "paint#f8f0dd"
BASE = "stone#b6a689"
FENCE = "wood#775042"
BRONZE = "metal#443831"
SOIL = "stone#5e4830"
BARK = "wood#5f4837"
LAUREL = ("leaf#273821", "leaf#394b28", "leaf#576636", "leaf#768a43", "leaf#97a652")
BOX = ("leaf#283e28", "leaf#3a5034", "leaf#536c39", "leaf#668442", "leaf#909c57")
LIME = ("leaf#6e7726", "leaf#949e39", "leaf#a9b93a", "leaf#c9ce4b", "leaf#dde16b")
SAGE = ("leaf#3d5441", "leaf#4f6748", "leaf#617858", "leaf#789674", "leaf#96af84")
ROSE = ("leaf#972f40", "leaf#bb3447", "leaf#e94760", "leaf#ff8a8b")
PEACH = ("leaf#ab574e", "leaf#d98377", "leaf#ffbfa0", "leaf#ffe1c6")
GOLDEN = 2.39996323
GATE = (-4.45, -1.75)


def _offset(p, a, r, z=0.):
    return p[0]+r*cos(a), p[1]+r*sin(a), p[2]+z


def _walls(g):
    """The iron gates stand open, clear of the two-way walking route."""
    for sign in (-1,1):
        x=7.91*sign
        g.box(CREAM,(x,2.77,.511),(.14,21.27,1.062))
        g.box(CAP,(x,2.77,1.047),(.176,21.27,.058))
        g.solid((x,2.77,.52),(.14,21.27,1.04))
        for i in range(1,8):
            g.box(CAP,(7.853*sign,-7.81+3.013*i,.54),(.2,.231,1.087))
    y=-7.81
    posts=(-7.81,-6.13,*GATE,1.44,4.62,7.81)
    for x in posts:
        h=1.065 if x in GATE else .804
        g.box(CREAM,(x,y,h*.5),(.267,.284,h))
        g.box(BASE,(x,y,.097),(.322,.326,.194))
        g.box(CAP,(x,y,h),(.32,.321,.065),.008)
        g.solid((x,y,h*.55),(.267,.284,1.1*h))
        if x==-6.13:
            continue
        # The diffuser and its dark rim keep the same silhouette beyond 30 m.
        g.box(BRONZE,(x,y,h+.058),(.193,.193,.052))
        g.box("glow#ffd586",(x,y,h+.147),(.159,.159,.135))
        g.box(BRONZE,(x,y,h+.221),(.204,.204,.032),.005)
        for dx in (-.078,.078):
            for dy in (-.078,.078):
                g.box(BRONZE,(x+dx,y+dy,h+.146),(.013,.013,.136))
    for a,b in zip(posts,posts[1:]):
        if (a,b)==GATE:
            continue
        x=(a+b)/2
        w=b-a-.264
        g.box(CREAM,(x,y,.204),(w,.16,.42))
        g.box(BASE,(x,y,.079),(w,.18,.147))
        g.box(CAP,(x,y,.398),(w,.192,.045))
        g.solid((x,y,.385),(w,.16,.77))
        for row in range(5):
            g.box(FENCE,(x,y,.461+.068*row),(w,.041,.049))
        g.box(BRONZE,(x,y+.037,.59),(.028,.032,.343))
    for k,x in enumerate(GATE):
        x+=.155*(-1)**k
        g.solid((x,-7.205,.462),(.044,1.183,.884))
        for y in (-7.77,-6.64):
            g.box(BRONZE,(x,y,.495),(.048,.056,.891))
        for z in (.129,.675):
            g.box(BRONZE,(x,-7.203,z),(.043,1.132,.043))
        for i in range(1,10):
            y=-7.77+.113*i
            g.box(BRONZE,(x,y,.526),(.017,.017,.799))
            g.rod("metal#b99860",(x,y,.919),(x,y,.989),.028,.003,5)
        prev=None
        for i in range(11):
            p=(x,-7.77+.113*i,.824+.078*sin(pi*i/10))
            if prev:
                g.rod(BRONZE,prev,p,.022,n=6)
            prev=p


def _paths(g):
    r=Random(501)
    stone=("stone#d3c3a6","stone#e0d0b8","stone#d9c9af","stone#e2d2bc")
    brick=("stone#905443","stone#a66a4c","stone#975a41","stone#a96850")
    g.box(BASE,(-3.10,-5.46,.007),(2.12,5.08,.032))
    for y in range(9):
        for x in range(4):
            g.box(r.choice(stone),(-3.895+.53*x,-8+(y+.5)*5.08/9,.024),(.524,5.08/9-.006,.023))
    # Running bond across the lawn and up the side of the house.
    def path(start,end,axis,vertical):
        def slab(mat,along,across,length,width,z):
            pt=(across,along,z) if vertical else (along,across,z)
            if mat in brick:
                # Brick ends sit in a recessed mortar bed.
                x,y,_=pt
                w,d=(width*.5,length*.5) if vertical else (length*.5,width*.5)
                g.mesh(mat,[(x+u*w,y+v*d,z+.008) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
                       [(0,1,2,3)])
            else:
                size=(width,length,.031) if vertical else (length,width,.031)
                g.box(mat,pt,size)
        slab(BASE,(start+end)/2,axis,end-start,.99,.004)
        for edge in (-1,1):
            slab("stone#c9b89b",(start+end)/2,axis+edge*.444,end-start,.092,.019)
        for row in range(5):
            p=start-.157*(row%2)
            while p<end:
                left=max(start,p)
                right=min(end,p+.309)
                if right-left>.01:
                    slab(r.choice(brick),(left+right)/2,axis+.157*(row-2),right-left,.151,.016)
                p+=.315
    path(-2.04,6.423,-4.79,False)
    path(-5.285,13.42,6.918,True)


def _lawn(g):
    # Patchy yellow-green tips follow broad swaths of greener grass.
    rng=Random(19)
    v=[]
    faces=[]
    for j in range(44):
        for i in range(33):
            x,y=i*.5-8,j*.5-8
            v.append((x,y,.008))
            if i and j:
                k=len(v)-1
                faces.append((k-34,k-33,k,k-1))
    start=len(g.verts)
    g.mesh("lawn#79994b",v,faces)
    for i,(x,y,_) in enumerate(v,start):
        shade=.72+.15*cos(x*1.22+y*.2)+.11*sin(y*2.31)+rng.uniform(-.16,.16)
        c=g.colors[i]
        g.colors[i]=tuple(t*shade for t in c[:3])+(1.,)


def _leaf(g,col,p,a,length,rise,wide=.29):
    """Fold the blade around its vein. The leaf finish renders both faces."""
    mid=_offset(p,a,.47*length,.59*rise+.12*length)
    tip=_offset(p,a,length,rise)
    g.mesh(col,[p,_offset(mid,a-pi/2,length*wide,-.12*length),tip,
                _offset(mid,a+pi/2,length*wide,.037*length)],[(0,1,2),(0,2,3)])


def _flower(g,rng,p,size,palette):
    """Interlaced, cupped rows of rose petals with a shaded inner whorl."""
    a=rng.random()*tau
    tilt=rng.uniform(.22,.88)
    ca,sa=cos(tilt),sin(tilt)
    roll=rng.uniform(-.87,.87)
    def petal(t,r,h):
        x,y,z=cos(t)*r,sin(t)*r,h
        v=y*ca-z*sa
        return (p[0]+size*(x*cos(roll)-v*sin(roll)),p[1]+size*(v*cos(roll)+x*sin(roll)),
                p[2]+size*(y*sa+z*ca))
    for j in range(9):
        a+=GOLDEN
        r,h,col=(1.,.29,palette[2+j%2]) if j<5 else (.54,.56,palette[1+j%2])
        g.mesh(col,[petal(a,.05,-.26),petal(a-.71,r*.69,h-.073),
                    petal(a-.31,r,h),petal(a+.28,r,h+.06),petal(a+.76,r*.69,h)],
               [(0,1,2),(0,2,3),(0,3,4)])
    g.mesh(palette[0],[petal(a+i*tau/5,.34,.419) for i in range(5)],[(0,1,2,3,4)])


def _foliage(g,detail,p,axes,buds,palette,seed,petal=None):
    """One clipped mound. Offset the rings to keep the silhouette organic."""
    x,y,z=p
    rx,ry,rz=axes
    rng=Random(seed)
    u=rng.uniform
    if not detail:
        g.ell(palette[0],p,(rx*.82,ry*.82,rz*.85),n=7,rings=4)
        for i in range(3):
            a=i*GOLDEN
            b=u(-.28,.49)
            c=(x+rx*.48*cos(a),y+ry*.48*sin(a),z+rz*b)
            g.ell(palette[1 if b>0 else 0],c,(rx*.41,ry*.41,rz*.5),n=5,rings=3)
        return
    for i in range(buds):
        a=i*GOLDEN+u(-.12,.12)
        h=(i+.5)*2/buds-1.
        reach=sqrt(max(0,1-h*h))
        b=(x+rx*reach*.72*cos(a),y+ry*reach*.72*sin(a),z+rz*h*.72)
        length=rx*u(.25,.51)
        hue=rng.randint(1,4) if h>-.35 else rng.randint(0,2)
        _leaf(g,palette[hue],b,a+u(-.37,.37),length*(.27+.81*reach),rz*(h*.37+u(-.135,.135)))
        if i%2==0:
            _leaf(g,palette[rng.randint(1,3)],b,a+u(.18,1.46),length*.71,rz*(h*.2+.23))
    if petal:
        for i in range(max(4,int(rx*22))):
            a=i*GOLDEN
            h=u(-.12,.94)
            radius=sqrt(1-h*h)
            b=(x+rx*radius*1.07*cos(a),y+ry*radius*1.07*sin(a),z+rz*h*1.12)
            g.rod(BOX[0],p,b,.005,n=3)
            _flower(g,rng,b,u(.042,.071),petal)


def _tree(g,detail,sign):
    """Two columnar hornbeams frame the porch and leave the gables clear."""
    x=-6.24 if sign<0 else 5.824
    y=-5.44 if sign<0 else -5.987
    p=(x,y,.031)
    scale=1.09 if sign<0 else .88
    rng=Random(513+sign)
    u=rng.uniform
    if not detail:
        g.rod(SOIL,(x,y,.008),(x,y,.024),.64,n=18)
        g.solid((x,y,1.36),(.32,.32,2.72))
        for j in range(6):
            a=j*GOLDEN
            g.rod(BARK,(x,y,.45),_offset(p,a,.438+.078*sin(7*j),0),.135,.023,n=5)
    last=p
    for i in range(7):
        apex=(x+u(-.14,.14),y+u(-.18,.18),scale*(1.62+i*.81))
        if not detail:
            g.rod(BARK,last,apex,.183-.023*i,.161-.023*i,n=8)
        last=apex
        for j in range(2):
            a=GOLDEN*i+j*pi
            # Narrower, higher crowns taper into the skyline.
            width=.95-.21*max(i-4,0)
            fork=(x+width*.54*cos(a),y+width*.58*sin(a),apex[2]+u(.42,.82))
            if not detail:
                g.rod(BARK,apex,fork,.092-i*.009,.039-i*.0044,n=6)
            for k in range(3):
                t=a+(k-1)*1.13
                tip=(fork[0]+width*.42*cos(t),fork[1]+width*.482*sin(t),
                     fork[2]+u(.24,1.05))
                if not detail:
                    g.rod(BARK,fork,tip,.043-i*.003,.009,n=5)
                r=u(.49,.67)*(.89 if i>4 else 1)
                _foliage(g,detail,tip,(r,r*.98,r*u(.86,1.34)),82,
                         LAUREL if j==1 or i<2 else BOX,5000+11*i+3*j+k)
    for j in range(5):
        p=_offset((x,y,.22),j*GOLDEN,.485,u(-.04,.09))
        _foliage(g,detail,p,(.279,.271,.21),65,BOX,j,PEACH if j%2 else None)


# Fields are centres, radii, foliage and bloom colours.
MOUNDS=(
    (-1.08,-3.37,.676,.56,BOX,None),
    (-.069,-3.37,.654,.608,LIME,None),
    (.961,-3.57,.424,.449,LAUREL,ROSE),
    (1.71,-2.886,.345,.31,BOX,None),
    (2.641,-2.725,.363,.428,SAGE,None),
    (3.93,-2.887,.253,.287,BOX,None),
    (4.77,-2.87,.335,.343,LAUREL,None),
    (5.519,-2.945,.406,.379,BOX,ROSE),
    (6.077,-2.858,.272,.258,LIME,None),
    (-5.685,-2.978,.699,.565,SAGE,None),
    (-5.047,-3.474,.429,.438,BOX,ROSE),
    (-6.187,-3.19,.341,.421,LIME,None),
    (-5.754,-3.853,.271,.315,BOX,PEACH),
    (6.193,-6.85,.485,.424,SAGE,None),
    (5.357,-7.073,.391,.451,BOX,PEACH),
    (4.539,-7.128,.286,.291,LIME,None),
    (3.793,-7.144,.231,.25,LAUREL,None),
    (-5.262,-7.054,.374,.418,LAUREL,PEACH),
)


def _borders(g,detail):
    for sign in (-1,1):
        _tree(g,detail,sign)
    for j,(x,y,h,r,palette,petals) in enumerate(MOUNDS):
        if not detail:
            g.rod(SOIL,(x,y,.007),(x,y,.019+j*.0002),r*.91,n=13)
            g.rod(BARK,(x,y,.01),(x,y,h),r*.105,r*.052,n=6)
            if h>.5:
                g.solid((x,y,h*.58),(r*.92,r*.92,h*1.16))
        _foliage(g,detail,(x,y,h),(r,r*.92,r*.98),int(390*r),palette,704+j,petals)


def _pot(g,p,r,h):
    x,y,z=p
    g.rod(BASE,p,(x,y,z+h*.06),r*.68,n=14)
    g.rod(CREAM,(x,y,z+h*.06),(x,y,z+h*.94),r*.669,r*.963,14)
    g.rod(CAP,(x,y,z+h*.892),(x,y,z+h),r,n=14)
    g.rod(SOIL,(x,y,z+h),(x,y,z+h+.006),r*.904,n=14)
    return (x,y,z+h)


def _ivy(g,start,end,drop,branches,seed,petal=None):
    """A climbing cane has alternate sprays of leaves and pendent shoots."""
    rng=Random(seed)
    u=rng.uniform
    prev=start
    for i in range(1,branches+1):
        t=i/branches
        q=[a+(b-a)*t for a,b in zip(start,end)]
        q[0]+=u(-.045,.045)
        q[1]+=u(-.031,.031)
        q[2]+=4*drop*t*(1-t)
        g.rod(BARK,prev,q,.012,.008,n=4)
        prev=q
        a=i*GOLDEN
        tip=_offset(q,a,u(.08,.245),u(-.138,.152))
        g.rod(LAUREL[1],q,tip,.006,.002,n=3)
        for k in range(5):
            p=[a+(b-a)*(k+.72)*.2 for a,b in zip(q,tip)]
            _leaf(g,rng.choice(BOX[1:]),p,a+(-1)**k*u(.49,1.24),
                  u(.072,.131),u(-.089,.053),.306)
        if petal and i%3==1:
            _flower(g,rng,tip,u(.038,.058),petal)


def _climbers(g):
    # At the porch rail, the trained rose winds around the second column
    # and fans out across the fascia without reaching through the window.
    root=(1.324,-2.41,.02)
    g.rod(BARK,root,(1.419,-2.407,.83),.043,.029,n=6)
    joint=(1.398,-2.072,3.22)
    for i,x in enumerate((1.29,1.438)):
        _ivy(g,(1.419,-2.407,.83),(x,-2.084,3.248),.04,17,10+i)
    for i,end in enumerate(((3.74,-2.1,3.18),(5.82,-2.16,3.29),
                            (4.097,-2.147,3.324),(.497,-2.111,2.76))):
        _ivy(g,joint,end,.095+.036*i,int(10*abs(end[0]-joint[0])),200+i,PEACH)
    for i in range(11):
        x=1.559+i*.376
        height=.27+.679*(.51+.49*sin(i*1.48))
        _ivy(g,(x,-2.086,3.234),(x+.133*cos(i*2.13),-2.202,3.234-height),
             .026,round(11*height),388+i,PEACH if i%3==2 else None)
    _ivy(g,(1.419,-2.407,.83),(.134,-2.251,1.67),.331,13,38)
    _ivy(g,(1.419,-2.407,.83),(2.716,-2.229,1.83),.312,11,51)
    root=_pot(g,(-4.29,-3.149,.019),.244,.374)
    g.rod(BARK,root,(-4.41,-3.205,1.198),.029,.017,n=6)
    for j in range(7):
        p=(-4.37,-3.196,.779+.067*j)
        _ivy(g,p,_offset(p,j*GOLDEN,.32,.17+.125*(j%4)),.111,4,100+j)
    p=_pot(g,(-4.744,-3.109,.009),.166,.269)
    _foliage(g,True,(p[0],p[1],.39),(.185,.172,.169),70,SAGE,668,PEACH)


def _light(g,x,y):
    for lo,hi,r,s in ((.009,.049,.101,.099),(.049,.112,.077,.039),
                      (.11,.539,.029,.019),(.52,.603,.034,.082),
                      (.594,.619,.098,.095),(.772,.803,.115,.121),(.803,.873,.128,.027)):
        g.rod(BRONZE,(x,y,lo),(x,y,hi),r,s,8)
    g.rod("glow#ffdc9f",(x,y,.621),(x,y,.781),.078,.089,6)
    for j in range(6):
        a=j*tau/6
        g.rod(BRONZE,_offset((x,y,.611),a,.078),_offset((x,y,.786),a,.091),.009,n=4)
    g.ell("metal#b89150",(x,y,.878),(.024,.024,.031),n=6,rings=4)


def _yucca(g,rng,x,y,size):
    for j in range(29):
        a=j*GOLDEN
        t=j/29
        r=(1.-t*.76)*rng.uniform(.74,1.13)*size
        h=(.64+t*.78)*size
        start=_offset((x,y,.012),a,r*.167)
        mid=_offset(start,a,r*.34,h*.59)
        g.mesh(rng.choice(SAGE[1:]),
               [start,_offset(mid,a-pi/2,size*.089),_offset(mid,a,0,-size*.073),
                _offset(mid,a+pi/2,size*.089),_offset(start,a,r,h)],
               [(0,1,2),(0,2,3),(2,1,4),(3,2,4)])


def _turf(g):
    rng=Random(430)
    u=rng.uniform
    for j in range(2200):
        x,y=u(-7.69,7.69),u(-7.639,-2.144)
        if -4.179<x<-2.016 or x>6.39 or x>-2.04 and -5.337<y<-4.214:
            continue
        # Small flocks of blades in the sun, with a few daisy heads.
        a=u(0,tau)
        h=u(.019,.071)
        for k in range(3):
            a+=GOLDEN
            p=_offset((x,y,.008),a,.012)
            g.mesh(rng.choice(("leaf#556730","leaf#849536","leaf#a4ad4e","leaf#698038")),
                   [_offset(p,a-pi/2,.012),_offset(p,a+pi/2,.012),_offset(p,a,h*.58,h)],
                   [(0,1,2)])
        if j%12==0:
            p=(x,y,.051)
            g.mesh(BOX[2],[(x-.003,y,.007),(x+.003,y,.007),p],[(0,1,2)])
            for i in range(5):
                a=i*tau/5
                g.mesh("leaf#fff3c7",[p,_offset(p,a-.28,.027,.014),_offset(p,a+.28,.027,.014)],
                       [(0,1,2)])
            g.mesh("leaf#e6ad37",[_offset(p,a*tau/5,.011,.007) for a in range(5)],[(0,1,2,3,4)])


def grounds(g):
    _lawn(g)
    _paths(g)
    _walls(g)
    _borders(g,False)


def garden(g):
    _borders(g,True)
    _climbers(g)
    for x in (-4.38,-1.82):
        _light(g,x,-4.16)
    rng=Random(99)
    for x,y,s in ((-1.517,-3.947,.31),(.583,-3.862,.236),(1.693,-3.688,.161),
                  (2.53,-3.245,.228),(4.176,-3.136,.217),(5.291,-3.455,.298),
                  (-4.961,-4.11,.24),(-5.96,-6.73,.28),(3.72,-6.83,.186)):
        _yucca(g,rng,x,y,s)
    _turf(g)
