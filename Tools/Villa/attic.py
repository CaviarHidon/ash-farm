"""Villa upstairs millwork, hand-printed fabrics and the painter's collection.

The walls and stairs live in the house shell. All positions here are in house
metres with z measured above the finished floor, ready for separate streaming.
"""
from math import radians, sin, cos, pi, tau, copysign
from random import Random
from hearth import _cushion

ROSE = 'wood#753f31'
CHERRY = 'wood#8c4e37'
DARK = 'wood#452922'
GILT = 'metal#c3985a'
MILK = 'linen#f3e5d3'
VELVET = 'linen#744b69'
PEWTER = 'metal#624736'
CREAM = 'paint#efe5d3'


def _pin(g, m, p, r=.022):
    g.ell(m,p,(r,)*3,n=8,rings=4)


def _chain(g, m, points, radius=.008, n=6):
    for a,b in zip(points,points[1:]):
        g.rod(m,a,b,radius,n=n)


def _lathe(g, m, x, y, rings, n=10):
    """A turned post or vase, sharing vertices at continuous rings."""
    vs = [(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for z,r in rings for i in range(n)]
    faces = [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    for j in range(len(rings)-1):
        for i in range(n):
            a,b = j*n+i,j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    g.mesh(m,vs,faces)


def _vase(g,x,y,z,h,m='marble'):
    _lathe(g,m,x,y,[(z+h*t,h*r) for t,r in (
        (0,.245),(.08,.25),(.12,.19),(.39,.33),(.57,.34),(.72,.27),(.83,.13),(.98,.17),(1,.19))])
    g.rod(GILT,(x,y,z+h*.95),(x,y,z+h),h*.18,h*.2)


def _paper(g,x,side,y1,y2,dark=False):
    """Clip the flower repeat at the knee wall beneath the front eaves."""
    ground,stem,petal,bud=(
        ('linen#40252e','linen#936f47','linen#aa6049','linen#d6aa69') if dark else
        ('linen#e9d7bf','linen#8f8a67','linen#bb7e73','linen#e9ab8a'))
    top = lambda y:2.73 if dark else min(2.74,.59+.833*y)
    seam=1.84 if dark else 2.582
    g.mesh(ground,[(x,y1,.14),(x,y2,.14),(x,y2,top(y2)),(x,seam,top(seam)),(x,y1,top(y1))],
           [(0,1,2,3),(0,3,4)])
    b=g.box
    b(DARK if dark else CREAM,(x+.008*side,(y1+y2)/2,.137),(.03,y2-y1,.04))
    def mark(m,d,pts):
        g.mesh(m,[(x+side*d,u,v) for u,v in pts],[tuple(range(len(pts)))])
    # Alternate the flower heads between offset strips.
    for i in range(int((y2-y1)/.389)):
        y=y1+.2+.389*i
        for j in range(6):
            z=.37+.428*j+.214*(i%2)
            if z+.134>top(y-.149):
                continue
            s=1 if (i+j)%2 else -1
            mark(stem,.003,[(y-.118*s,z-.156),(y-.02*s,z-.064),(y+.074*s,z+.112),
                              (y-.029*s,z-.05)])
            for yy,zz,du,dv in ((-.055,-.09,-.074,.043),(.03,.044,-.062,.072)):
                u,v=y+yy*s,z+zz
                a,b0=du*s,dv
                mark(stem,.004,[(u,v),(u+.58*a-.18*b0,v+.58*b0+.18*a),
                                (u+a,v+b0),(u+.52*a+.18*b0,v+.52*b0-.18*a)])
            for dy,dz,r in (((.002,.001,.056),(.089,.093,.028)) if s>0 else ((.002,.001,.056),)):
                u,v=y+dy*s,z+dz
                g.mesh(petal,[(x+side*.005,u,v)]+[
                    (x+side*.005,u+r*cos(tau*k/10)*(1-.52*(k%2)),v+r*sin(tau*k/10)*(1-.52*(k%2)))
                    for k in range(10)],[(0,k+1,(k+1)%10+1) for k in range(10)])
                mark(bud,.006,[(u-.31*r,v),(u,v+.31*r),(u+.31*r,v),(u,v-.31*r)])


def _paint_oval(g,m,center,u,v):
    # Flat paint inside a raised frame. The two axes set the face direction.
    ring=[]
    for k in range(12):
        t=tau*k/12
        ring.append(tuple(c+a*cos(t)+b*sin(t) for c,a,b in zip(center,u,v)))
    g.mesh(m,ring,[tuple(range(12))])


def _picture(g,x,y,z,w,h,side=1,subject=0):
    """An original silhouette print facing east or west, with a moulded frame."""
    b=g.box
    for d,t,m in ((.0,1,DARK),(.013,.947,GILT),(.017,.924,ROSE),(.020,.895,CREAM),
                   (.024,.826,'paint#957a5c' if subject else 'paint#728381')):
        b(m,(x+side*d,y,z),(.01,w*t,h*t))
    def oval(d,u,v,rx,rz,m,tilt=0):
        a=radians(tilt)
        _paint_oval(g,m,(x+side*d,y+u*w,z+v*h),
                    (0,side*w*rx*cos(a),side*w*rx*sin(a)),(0,-h*rz*sin(a),h*rz*cos(a)))
    if subject:
        oval(.034,-.04,.157,.196,.18,DARK)
        oval(.042,.044,.137,.137,.147,'#e7b784')
        oval(.048,-.073,.211,.151,.136,'#39251f')
        oval(.049,-.207,.193,.082,.08,'#3e2d28')
        oval(.05,0,-.055,.085,.105,'#d7a174')
        oval(.054,-.065,-.203,.305,.158,'#513342',-8)
        oval(.06,.09,-.161,.127,.09,'#dfb584',-23)
        oval(.059,-.125,.152,.026,.019,GILT)
        oval(.053,.11,.162,.026,.012,DARK)
    else:
        oval(.033,.192,.209,.079,.067,'#e5c482')
        for i,m in enumerate(('#899081','#59675d','#394947')):
            zz=.09-i*.143
            for k in range(11):
                u=-.403+.073*k
                h1=zz+.086*sin(7*u+i)
                h2=zz+.086*sin(7*(u+.073)+i)
                g.mesh(m,[(x+side*(.035+.004*i),y+v*w,z+t*h) for v,t in
                          ((u,-.398),(u+.073,-.398),(u+.073,h2),(u,h1))],
                       [(0,1,2,3) if side>0 else (3,2,1,0)])


def _shade(g,x,y,z,h,amber=False):
    """Pleated porcelain lamp with a scalloped band of glass tesserae."""
    _lathe(g,PEWTER,x,y,[(z+h*t,r) for t,r in ((0,.112),(.05,.106),(.09,.047),
           (.25,.024),(.34,.051),(.41,.025),(.52,.014),(.96,.012),(1,.023))])
    _vase(g,x,y,z+.063*h,.382*h,'olive' if amber else 'marble')
    for i in range(24):
        a=tau*i/24
        b=tau*(i+1)/24
        def at(t,j):
            r=(.195,.186,.159,.098)[j]*(1+.022*cos(12*t))
            return (x+r*cos(t),y+r*sin(t),z+h*(.551-.019*cos(12*t),.612,.72,.94)[j])
        for k in range(3):
            mat=(('glow#ffac4b','glow#ff6e19','glow#fc8f2e')[(i+k)%3] if amber else
                 ('glow#ffdb96' if i%2 else 'glow#ffe8c1'))
            g.mesh(mat,[at(a,k),at(b,k),at(b,k+1),at(a,k+1)],[(0,1,2,3)])
        for k in (0,3):
            g.rod(GILT,at(a,k),at(b,k),.004,n=5)
        if amber and i%3==0:
            _chain(g,PEWTER,[at(a,k) for k in range(4)],.004,4)
    g.rod('glow',(x,y,z+h*.54),(x,y,z+h*.56),.191,.182,24)
    _pin(g,GILT,(x,y,z+h),.025)


def _ceiling(g,x,y):
    _lathe(g,PEWTER,x,y,[(2.68,.056),(2.71,.104),(2.78,.112),(2.829,.033),(2.849,.17),(2.863,.17)],16)
    _lathe(g,'glow',x,y,[(2.69,.09),(2.725,.191),(2.851,.191),(2.858,.099)],24)
    for z in (2.726,2.846):
        g.rod(GILT,(x,y,z),(x,y,z+.012),.196,n=24)


def _chest(g,x,y,z,w,d,h,side,count,mat=ROSE):
    """Brass pulls, inset veneer and stepped cove moulding. Front faces side * X."""
    b=g.box
    for a in (-1,1):
        for s in (-1,1):
            _lathe(g,mat,x+a*(d/2-.05),y+s*(w/2-.065),[(z,.026),(z+.027,.039),
                 (z+.068,.027),(z+.093,.042),(z+.134,.035)],8)
    b(DARK,(x,y,z+h/2+.028),(d,w,h-.139))
    for dz,extra in ((.126,.028),(h-.031,.038),(h-.078,.014)):
        b(mat,(x,y,z+dz),(d+extra,w+extra,.054),.007)
    for s in (-1,1):
        b(mat,(x,y+s*(w/2-.023),z+h*.52),(d+.019,.056,h-.196))
    dh=(h-.25)/count
    for i in range(count):
        mid=z+.15+(i+.5)*dh
        f=x+side*d/2
        b(mat,(f,y,mid),(.031,w-.13,dh-.012),.005)
        b(CHERRY if mat==ROSE else mat,(f+side*.019,y,mid),(.017,w-.205,dh*.68))
        for s in (-1,1) if w>.66 else (0,):
            v=y+s*w*.263
            g.rod(GILT,(f+side*.021,v,mid),(f+side*.036,v,mid),.021,n=8)
            g.rod(PEWTER,(f+side*.033,v,mid),(f+side*.052,v,mid),.009,n=7)
            _pin(g,GILT,(f+side*.054,v,mid),.017)
    g.solid((x,y,z+h/2),(d,w,h))


# Carpet inlays use flat coloured cloth motifs rather than thick layered boxes.
TEAL='rug#48676a'
OXBLOOD='rug#8c3833'
GOLD='rug#e6bd74'
FELT='rug#f4dbba'


def _rosette(g,x,y,z,r,m,k=8,inner=.56,a=0):
    v=[(x,y,z)]
    for i in range(k*2):
        t=a+pi*i/k
        d=r*(inner if i%2 else 1.)
        v.append((x+d*cos(t),y+d*sin(t),z))
    g.mesh(m,v,[(0,i+1,(i+1)%(2*k)+1) for i in range(2*k)])


def _runner(g,x,y,r,z):
    # Woven round rug with stepped kilim bands, individual tulips and knotted edge.
    n=48
    g.rod(FELT,(x,y,z-.014),(x,y,z),r,n=n)
    def p(i,d,dz):
        return (x+d*r*cos(tau*i/n),y+d*r*sin(tau*i/n),z+dz)
    for i in range(n):
        for lo,hi,m in ((.949,.995,OXBLOOD),(.923,.949,'rug#744538'),(.865,.923,GOLD),(.692,.865,TEAL),
                         (.679,.692,GOLD),(.648,.679,OXBLOOD),(.589,.648,FELT),(.30,.589,'rug#d1a867')):
            g.mesh(m,[p(i,lo,.003),p(i,hi,.003),p(i+1,hi,.003),p(i+1,lo,.003)],[(0,1,2,3)])
        if i%2==0:
            _rosette(g,*p(i,.892,.004),.025,FELT,4)
        if i%4==0:
            _rosette(g,*p(i,.782,.005),.067,OXBLOOD if i%8 else GOLD,6)
            _rosette(g,*p(i,.782,.007),.026,FELT,4)
            _rosette(g,*p(i,.506,.006),.057,TEAL if i%8 else OXBLOOD,4,.49,tau*i/n)
        for j in (0,.46):
            g.mesh(MILK,[p(i+j,.99,-.006),p(i+j,1.053,-.013),p(i+j+.34,1.05,-.013),p(i+j+.34,.99,-.006)],
                   [(0,1,2,3)])
    for i,(d,m) in enumerate(((.46,OXBLOOD),(.41,FELT),(.35,TEAL),(.273,GOLD),(.17,OXBLOOD),(.094,FELT))):
        _rosette(g,x,y,z+.007+i*.0016,d*r,m,12,.77)


def _wingchair(g,x,y):
    """Gingham checks wrap over bent cushions, arm rolls and the backrest."""
    a=radians(16)
    def p(u,v,w):
        return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),w)
    def check(center,dims,bevel,rake=0):
        widths=tuple(t*.5 for t in dims)
        mat=('linen#f0e7d9','linen#b7a899','linen#827061')
        lean=radians(rake)
        # Project every corner of a textile square onto the rounded box.
        def sample(i,j,k,u,v,sign):
            q=[0.]*3
            q[i],q[j],q[k]=u,v,sign*widths[k]
            pin=[max(-r+bevel,min(r-bevel,s)) for s,r in zip(q,widths)]
            delta=[s-t for s,t in zip(q,pin)]
            scale=bevel/sum(f*f for f in delta)**.5
            hu,hv,hw=[s+scale*d for s,d in zip(pin,delta)]
            return p(center[0]+hu,center[1]+hv*cos(lean)-hw*sin(lean),center[2]+hv*sin(lean)+hw*cos(lean))
        for k in range(3):
            i,j=(k+1)%3,(k+2)%3
            n,m=[max(3,round(dims[t]/.065)) for t in (i,j)]
            for sign in (-1,1):
                # Use quiet solid cloth on hidden faces.
                plain=(k==1 and sign==-1) or (k==2 and sign==-1)
                if plain:
                    verts=[sample(i,j,k,dims[i]*(s/n-.5),dims[j]*(t/m-.5),sign)
                           for s in range(n+1) for t in range(m+1)]
                    faces=[]
                for s in range(n):
                    for t in range(m):
                        if plain:
                            u=s*(m+1)+t
                            faces.append((u,u+m+1,u+m+2,u+1)[::sign])
                        else:
                            vs=[sample(i,j,k,dims[i]*((s+ds)/n-.5),dims[j]*((t+dt)/m-.5),sign)
                                for ds,dt in ((0,0),(1,0),(1,1),(0,1))]
                            g.mesh(mat[(s%2)+(t%2)],vs,[(0,1,2,3)[::sign]])
                if plain:
                    g.mesh(mat[1],verts,faces,smooth=True)
    check((0,-.328,.756),(.789,.146,.864),.071,8)
    check((0,.016,.281),(.807,.756,.22),.058)
    check((0,.097,.46),(.678,.623,.184),.079)
    check((0,-.128,.665),(.47,.207,.251),.099,17)
    for s in (-1,1):
        check((s*.382,.009,.506),(.155,.803,.398),.068)
        check((s*.35,-.209,.873),(.137,.31,.491),.066,9)
        for v in (-.268,.297):
            g.rod(DARK,p(s*.341,v,.023),p(s*.312,v,.22),.023,.044,n=8)
            _pin(g,GILT,p(s*.341,v,.04),.019)
    g.solid((x,y,.51),(.84,.845,1.008))


def reading(g):
    b=g.box
    _paper(g,-3.161,1,.146,4.49,True)
    _ceiling(g,-2.12,3.17)
    _runner(g,-2.051,2.086,.852,.022)
    _wingchair(g,-1.655,.882)
    _chest(g,-2.879,1.785,.0,.952,.491,1.477,1,7)
    _picture(g,-3.104,1.81,1.938,.647,.814,1,1)
    _vase(g,-2.884,2.123,1.476,.241,'paint#557470')
    # Petite antique side table with cabriole legs.
    x,y=-2.40,.68
    for s in (-1,1):
        for t in (-1,1):
            _chain(g,ROSE,[(x+s*u,y+t*v,h) for u,v,h in
                           ((.21,.186,.023),(.168,.145,.073),(.163,.143,.284),(.188,.174,.389))],.021)
    b(ROSE,(x,y,.453),(.441,.409,.203),.022)
    b('wood#b58452',(x,y+.21,.457),(.368,.023,.146),.005)
    _pin(g,GILT,(x,y+.236,.462))
    b(DARK,(x,y,.569),(.473,.471,.047),.014)
    g.solid((x,y,.28),(.426,.403,.55))
    _shade(g,x,y,.592,.48,True)
    # Roman shade and two small engravings above a shelf.
    for i in range(12):
        b('linen#ded3c1',(-2.316,.24,2.48-.029*i),(1.515,.038,.028),rot=(19,0,0))
    b('oak',(-1.098,3.321,1.118),(.292,1.169,.051),.007)
    for j in range(2):
        _picture(g,-.971,3.035+.58*j,1.763,.434,.545,-1,j)
        b(PEWTER,(-1.05,2.951+.73*j,1.015),(.117,.023,.192))
    _vase(g,-1.08,3.62,1.144,.212)
    for i in range(4):
        b((DARK,'olive','linen','rust')[i],(-1.111,3.061,1.164+.041*i),(.229,.311,.04),rot=i*4)
    b(ROSE,(-3.112,4.482,1.492),(.099,.06,2.807))
    _picture(g,-3.136,3.36,1.557,.733,.556,1,0)


def _quilt(g,x,y):
    """A stitched eiderdown with returned hems at the foot and both sides."""
    n,m=30,36
    verts,faces=[],[]
    def edge(t):
        return min(1,max(0,(abs(t)-.82)/.18))
    for j in range(m+1):
        v=2*j/m-1
        sy=copysign(1,v)
        ky=edge(v)
        for i in range(n+1):
            u=2*i/n-1
            kx=edge(-u) if u<0 else 0.
            fx=(u if not kx else -.82-.137*sin(kx*pi/2))
            fy=(v if not ky else sy*(.82+.137*sin(ky*pi/2)))
            fold=.012*cos(37*u+sin(5*v))+.008*sin(47*v+2.6*u)
            stitch=.011*cos(pi*i/3)*cos(pi*j/3)
            fall=.37*(1-cos(ky*pi/2))+.31*(1-cos(kx*pi/2))
            z=.727+fold+stitch-.03*(v*v+u*u)-min(fall,.563)
            verts.append((x+fx+.021*kx*cos(v*42),y+1.033*fy+sy*.013*ky*sin(u*38),z))
            if i*j:
                k=len(verts)-1
                faces.append((k-n-2,k-n-1,k,k-1))
    g.mesh('linen#f0dfc6',verts,faces,smooth=True)
    # Double tuck in the sheet and two lines of satin cording.
    _cushion(g,MILK,(x+.656,y,.747),(.285,1.931,.119),lean=3)
    for u in (.602,.628):
        _chain(g,'linen#c6a378',[(x+u,y+v*.15,.806-.004*(v*1.5/7)**2) for v in range(-6,7)],.005)
    # A woollen runner, woven across the foot and overhanging the sides.
    across=((-1.036,.207),(-1.029,.43),(-1.017,.597),(-.977,.687),(-.902,.758),
            (-.666,.776),(-.358,.778),(0,.779),(.389,.78),(.661,.777),(.893,.755),(.986,.71),
            (1.018,.634),(1.027,.48),(1.039,.243))
    def profile(u,d,h):
        f=.009*sin(u*63+4*d)+.006*cos(u*27+d)
        return (x-.342+u,y+d+f,h+f)
    for i in range(20):
        a,b=-.236+.0236*i,-.236+.0236*(i+1)
        mat='linen#dea69d' if i in (1,3,16,18) else 'linen#d3b991'
        pts=[profile(u,d,h) for d,h in across for u in (a,b)]
        g.mesh(mat,pts,[(k,k+1,k+3,k+2) for k in range(0,len(pts)-2,2)],smooth=True)
        for d,h in (across[0],across[-1]):
            p=profile(a,d,h)
            g.rod(MILK,p,(p[0]+.008*sin(54*a),p[1],p[2]-.073),.005,n=4)


def _bed(g,x,y):
    b,r=g.box,g.rod
    b('wood#815235',(x,y,.231),(2.12,1.845,.141),.018)
    b(MILK,(x,y,.448),(2.12,1.842,.313),.092)
    g.solid((x,y,.329),(2.165,1.903,.657))
    for s in (-1,1):
        for u in (x-.98,x+.987):
            r(CREAM,(u,y+s*.86,.01),(u,y+s*.86,.26),.034)
    _quilt(g,x-.108,y)
    # Cast iron headboard with brass finials and nine bow-shaped ribs.
    u=x+1.075
    for s in (-1,1):
        t=y+.95*s
        r(CREAM,(u,t,.03),(u,t,1.283),.03,n=10)
        for h in (.291,.591,1.116,1.269):
            r(GILT,(u,t,h),(u,t,h+.026),.036)
        _pin(g,GILT,(u,t,1.347),.063)
    rail=lambda v:1.148+.241*cos(v*pi/1.9)
    _chain(g,CREAM,[(u,y+.095*k,rail(.095*k)) for k in range(-10,11)],.021)
    r(CREAM,(u,y-.95,.621),(u,y+.95,.621),.018)
    for i in range(-4,5):
        v=.19*i
        z=rail(v)
        r(CREAM,(u,y+v,.63),(u,y+v,z),.01,n=6)
        _pin(g,GILT,(u,y+v,z-.086),.022)
        for s in (-1,1):
            _chain(g,CREAM,[(u,y+v,.861),(u,y+v+.094*s,1.019),(u,y+v,z-.086)],.007,5)
    for s in (-1,1):
        _cushion(g,'linen#f3e7da',(x+.789,y+.456*s,.737),(.464,.84,.218),lean=-19,yaw=4*s)
        _cushion(g,'linen#eedab9',(x+.724,y+.452*s,.887),(.214,.673,.315),lean=13,yaw=6*s)
    # Tufted end bench with turned spindles and open armrests.
    v=x-1.524
    b(CHERRY,(v,y,.323),(.54,1.39,.087),.013)
    _cushion(g,'linen#d3b493',(v,y,.431),(.541,1.336,.16))
    g.solid((v,y,.244),(.55,1.479,.488))
    for s in (-1,1):
        d=y+s*.697
        for t in (-1,1):
            _lathe(g,ROSE,v+t*.246,d,[(0,.024),(.061,.03),(.084,.019),(.316,.039),(.391,.038),
                                     (.418,.029),(.791,.029),(.816,.039),(.847,.021)],8)
            _pin(g,GILT,(v+t*.246,d,.87),.042)
            b(ROSE,(v+t*.239,y,.251),(.037,1.436,.029))
        b(CHERRY,(v,d,.773),(.532,.049,.047),.01)
        for j in range(-1,2):
            _lathe(g,CHERRY,v+j*.14,d,[(.351,.014),(.465,.018),(.522,.013),(.618,.022),
                                        (.678,.011),(.76,.015)],7)
    for i in range(5):
        _pin(g,'linen#b79675',(v,y-.464+.232*i,.513),.012)


def _carousel(g,x,y,z):
    """Painted tin toy with a striped roof and miniature horses."""
    _lathe(g,ROSE,x,y,[(z,.198),(z+.033,.207),(z+.067,.173),(z+.079,.187)],20)
    g.rod(GILT,(x,y,z+.077),(x,y,z+.334),.015)
    for i in range(16):
        a=tau*i/16
        b=tau*(i+1)/16
        r=.223
        g.mesh('rust#b54936' if i%2 else CREAM,[(x+r*cos(a),y+r*sin(a),z+.303),
                   (x+r*cos(b),y+r*sin(b),z+.303),(x,y,z+.441)],[(0,1,2)])
        _pin(g,GILT,(x+r*cos(a),y+r*sin(a),z+.294),.014)
        if i%4==0:
            u,v=x+.145*cos(a),y+.145*sin(a)
            g.rod(GILT,(u,v,z+.079),(u,v,z+.351),.006,n=5)
            g.ell('ivory',(u,v,z+.161),(.052,.022,.028),rot=90+i*22.5,n=8,rings=4)
            for t in (-1,1):
                g.rod('ivory',(u+t*.026*sin(a),v-t*.026*cos(a),z+.152),
                      (u+t*.04*sin(a),v-t*.04*cos(a),z+.118),.009,.005,5)
            _pin(g,CREAM,(u+.039*sin(a),v-.039*cos(a),z+.193),.021)
    _pin(g,GILT,(x,y,z+.445),.022)


def bedroom(g):
    b,r=g.box,g.rod
    _paper(g,5.862,-1,.145,5.675)
    _ceiling(g,2.32,2.97)
    b('rug#d4bc9c',(2.887,2.978,.014),(3.676,3.263,.017))
    for s in (-1,1):
        b('rug#c4a17d',(2.887,2.978+1.567*s,.023),(3.56,.046,.002))
        b('rug#c4a17d',(2.887+1.777*s,2.978,.023),(.046,3.18,.002))
        for i in range(18):
            b(MILK,(2.887+1.854*s,1.391+.186*i,.014),(.11,.072,.004),rot=i%5-2)
    _bed(g,4.641,2.96)
    _picture(g,5.834,2.96,1.936,.956,.68,-1)
    for i,y in enumerate((1.58,4.34)):
        _chest(g,5.506,y,.0,.635,.534,.642,-1,2,'wood#a6774f')
        _shade(g,5.444,y,.644,.638)
        b('linen#947963',(5.337,y-.211,.658),(.168,.121,.023),.003,rot=7)
        b('ivory',(5.342,y-.214,.672),(.156,.109,.013),rot=7)
    # Deep dormer seat and voile blinds. Keep the window opening clear of trim.
    b('cream',(3.492,.56,.214),(2.632,.712,.42),.012)
    g.solid((3.492,.56,.214),(2.632,.712,.42))
    for x in (2.633,3.492,4.351):
        b(CREAM,(x,.921,.217),(.799,.031,.364),.01)
        b('cream',(x,.944,.217),(.719,.016,.287))
        _pin(g,GILT,(x,.976,.286))
    _cushion(g,MILK,(3.491,.587,.497),(2.617,.669,.161))
    for x,m,a in ((2.577,'cream',-3),(3.318,'linen#ae8783',2),(4.323,'linen',4)):
        _cushion(g,m,(x,.449,.736),(.55,.234,.37),lean=a,yaw=3)
    for i in range(24):
        b('linen#e8dece',(3.496,.247,2.534-.033*i),(2.63,.055,.031),rot=(24,0,0))
    b(CREAM,(3.49,.254,2.571),(2.708,.102,.067))
    for x in (2.351,4.662):
        r(MILK,(x,.287,2.53),(x,.287,1.67),.004,n=5)
        _pin(g,'oak',(x,.287,1.675),.021)
    # Painted lemon tallboy and mannequin, both under the sloping ceiling.
    _chest(g,5.528,.683,0,.691,.533,.713,-1,4,'paint#c3a15e')
    _vase(g,5.45,.676,.713,.231,'paint#8d7a73')
    _lathe(g,DARK,5.26,5.244,[(.01,.22),(.073,.145),(.125,.043),(.845,.022)])
    _lathe(g,'linen#e1d0b7',5.26,5.244,[(.75,.209),(.942,.194),(1.053,.139),(1.264,.196),
            (1.397,.168),(1.472,.219),(1.496,.204),(1.545,.079),(1.652,.072)],16)
    _pin(g,DARK,(5.26,5.244,1.688),.074)
    # Bow-front dressing cabinet and an oval looking glass opposite the bed.
    _chest(g,-.47,2.892,0,1.76,.536,.825,1,4)
    g.ell(ROSE,(-.698,2.924,1.563),(.066,.446,.637),n=24,rings=12)
    g.ell(GILT,(-.667,2.924,1.563),(.05,.405,.602),n=24,rings=12)
    g.ell('mirror',(-.612,2.924,1.563),(.027,.376,.559),n=24,rings=12)
    _carousel(g,-.443,3.46,.827)
    for i,m in enumerate(('marble','metal#547269')):
        _vase(g,-.459+.048*sin(i*5),2.17+.136*i,.826,.142+.044*i,m)
    # Glass-fronted linen cupboard on the rear wall, clear of the entrance.
    b('cream',(2.689,5.407,.607),(1.119,.45,1.168),.012)
    g.solid((2.689,5.407,.607),(1.119,.45,1.168))
    for j in range(4):
        b(CREAM,(2.689,5.157,.183+.305*j),(1.13,.074,.027))
    for x in (2.429,2.948):
        b('mirror#88908d',(x,5.17,.64),(.475,.017,.916))
        b(CREAM,(x,5.13,.637),(.02,.025,.927))
    for x in (2.168,2.689,3.210):
        b(CREAM,(x,5.152,.643),(.066,.069,.951))


def _drapes(g):
    y=11.594
    g.rod(PEWTER,(1.881,y,2.581),(5.112,y,2.581),.018)
    for s in (-1,1):
        x=3.493+s*1.254
        _pin(g,GILT,(3.493+s*1.598,y,2.581),.042)
        vs,faces=[],[]
        for j in range(10):
            t=j/9
            for i in range(29):
                u=i/28
                w=.36+.194*t+.016*sin(t*5)
                q=.044*sin(u*10*pi+t*.8)
                vs.append((x+(u-.5)*w+s*.086*sin(t*pi),y-q,2.562-2.51*t+.012*sin(i)))
                k=len(vs)-1
                if i*j:
                    faces.append((k-30,k-29,k,k-1))
                if j==0 and i%4==0:
                    g.rod(GILT,(x+(u-.5)*w,y,2.612),vs[k],.01,n=5)
        g.mesh(VELVET,vs,faces,smooth=True)
    # A narrow scalloped lace panel behind the velvet, still transparent between stems.
    for i in range(13):
        x=2.292+i*.199
        for j in range(7):
            z=2.484-.278*j
            g.mesh('linen#c6b3a0',[(x,11.674,z),(x+.009,11.674,z),(x+.009,11.674,z-.28),(x,11.674,z-.28)],
                   [(0,1,2,3)])
            if (i+j)%2==0:
                for t in (-1,1):
                    g.mesh('linen#ddcbb0',[(x,11.673,z-.173),(x+t*.023,11.673,z-.099),
                                            (x+t*.071,11.673,z-.066),(x+t*.035,11.673,z-.143)],[(0,1,2,3)])


def _lights(g,x,y):
    r,b=g.rod,g.box
    _lathe(g,PEWTER,x,y,[(2.147,.013),(2.202,.071),(2.245,.099),(2.284,.049),
           (2.395,.047),(2.461,.089),(2.487,.028),(2.803,.018),(2.816,.126),(2.864,.126)],12)
    _pin(g,GILT,(x,y,2.151),.034)
    def candle(a,c,h):
        _lathe(g,GILT,a,c,[(h,.032),(h+.036,.026),(h+.052,.065),(h+.073,.058)])
        r(CREAM,(a,c,h+.065),(a,c,h+.192),.023)
        r('glow',(a,c,h+.191),(a,c,h+.246),.028,.004)
        _pin(g,'glow',(a,c,h+.193),.026)
    for i in range(6):
        t=tau*i/6
        def arm(d,z):
            return (x+d*cos(t),y+d*sin(t),z)
        _chain(g,PEWTER,[arm(d,z) for d,z in ((0,2.41),(.136,2.407),(.214,2.293),(.31,2.212),
               (.407,2.218),(.454,2.269),(.451,2.304))],.013)
        _chain(g,GILT,[arm(d,z) for d,z in ((.017,2.232),(.134,2.232),(.234,2.268),(.298,2.378),
                                             (.346,2.395),(.36,2.366))],.009)
        _pin(g,GILT,arm(.36,2.366),.019)
        r(GILT,arm(.321,2.212),arm(.321,2.139),.003,n=5)
        g.ell('mirror',arm(.321,2.12),(.015,.015,.041),n=8,rings=4)
        candle(*arm(.451,2.304))
    for a in (7.53,10.14):
        g.ell(PEWTER,(.962,a,1.472),(.036,.087,.151))
        for s in (-1,1):
            _chain(g,PEWTER,[(.979,a,1.492),(1.054,a+.073*s,1.373),(1.13,a+.155*s,1.383),
                              (1.13,a+.185*s,1.445),(1.13,a+.184*s,1.526)],.011)
            candle(1.13,a+.184*s,1.511)


def _horse(g,x,y,z):
    """Carved rocking horse on the crest of the cabinet, facing towards the door."""
    for s in (-1,1):
        _chain(g,ROSE,[(x+s*.072,y+i*.042,z+.018+.0014*i*i) for i in range(-8,9)],.018)
        for t in (-1,1):
            _chain(g,'oak',[(x+s*.068,y+.103*t,z+.226),(x+s*.072,y+.141*t,z+.122),
                            (x+s*.072,y+.184*t,z+.048)],.023)
        g.rod(DARK,(x+s*.031,y-.209,z+.418),(x+s*.045,y-.182,z+.478),.021,.004,7)
    g.ell('oak',(x,y,z+.238),(.086,.172,.091))
    g.ell('rust',(x,y+.026,z+.29),(.099,.072,.058))
    g.rod('oak',(x,y-.114,z+.239),(x,y-.19,z+.399),.085,.049)
    g.ell('oak',(x,y-.232,z+.389),(.053,.107,.052),rot=(17,0,0))
    _pin(g,'black',(x+.052,y-.216,z+.411),.011)
    _chain(g,DARK,[(x,y+.132,z+.263),(x,y+.224,z+.249),(x,y+.246,z+.12)],.027)


def _curio(g):
    b,r=g.box,g.rod
    y=8.827
    _chest(g,1.273,y,0,2.083,.611,.731,1,3,DARK)
    b('wood#332121',(.99,y,1.393),(.074,2.0,1.316))
    b(DARK,(1.22,y,2.144),(.586,2.048,.214),.012)
    for z in (.739,1.171,1.611,2.044,2.249):
        b(ROSE,(1.226,y,z),(.541,2.045,.046),.004)
        b('wood#5a332b',(1.509,y,z),(.041,2.112,.057))
        if z>2.2:
            b(DARK,(1.226,y,z+.047),(.676,2.112,.059),.011)
    for j in range(4):
        v=y+(j-1.5)*.671
        b(DARK,(1.213,v,1.445),(.484,.063,1.474))
        _lathe(g,ROSE,1.498,v,[(.729,.051),(.833,.056),(.868,.039),(.932,.055),(1.18,.033),
               (1.22,.054),(1.254,.034),(1.868,.047),(1.921,.061),(1.957,.04),(2.03,.061)])
        for h in (.859,1.205,1.91):
            r(GILT,(1.498,v,h),(1.498,v,h+.024),.054)
    for j in range(3):
        v=y+(j-1)*.671
        for radius,m in ((.283,ROSE),(.244,'wood#b17d4d')):
            _chain(g,m,[(1.486,v+radius*cos(k*pi/8),1.868+radius*.645*sin(k*pi/8)) for k in range(9)],
                   .024 if m==ROSE else .009)
        for k in range(4):
            g.ell(ROSE,(1.524,v+.105*cos(k*pi/2),2.144+.037*sin(k*pi/2)),(.014,.102,.033),
                  rot=(27 if k%2 else -27,0,0),n=8,rings=4)
        _pin(g,GILT,(1.543,v,2.144),.027)
    # Hand-glazed urns, miniature oil painting, gilded books, crystal ball.
    for h,v,m,t in ((.767,-.69,'paint#597778',.304),(.767,-.199,'glow#c99557',.198),
                (1.198,.671,'paint#9f6a41',.287),
                (1.638,.631,'paint#7b9d95',.288),(1.638,-.738,'ivory',.263)):
        _vase(g,1.302,y+v,h,t,m)
    _picture(g,1.221,y,1.392,.331,.374,1,1)
    _picture(g,1.176,y+.691,.941,.415,.299)
    for i in range(5):
        h=1.229+.062*i
        b(('olive','rust',ROSE,VELVET,'leather')[i],(1.279,y-.659,h),(.269,.334,.06),rot=2*i)
        b('ivory',(1.278,y-.66,h),(.266,.343,.043),rot=2*i)
    _lathe(g,GILT,1.291,y,[(1.639,.106),(1.661,.099),(1.71,.044),(1.732,.087)])
    g.ell('mirror#98cfcc',(1.291,y,1.826),(.126,)*3)
    _horse(g,1.25,y,2.324)
    for t in (-1,1):
        _vase(g,1.247,y+.711*t,2.324,.309,'marble' if t>0 else 'paint#839796')
    g.solid((1.239,y,1.523),(.561,2.064,1.56))


def _drafts(g,x,y):
    """Tilting chevalet table with a brass pivot and loose canvas studies."""
    b,r=g.box,g.rod
    for s in (-1,1):
        u=x+s*.771
        b(ROSE,(u,y,.094),(.145,.78,.079),.014)
        b(DARK,(u,y,.498),(.12,.128,.788),.008)
        for t in (-1,1):
            b(ROSE,(u,y+t*.315,.05),(.126,.095,.082),.012)
            b('wood#5d3425',(u,y+t*.152,.316),(.062,.09,.478),.007,rot=(t*32,0,0))
        r(GILT,(u-.11,y,.835),(u+.11,y,.835),.065,n=16)
    b(ROSE,(x,y,.312),(1.609,.082,.088),.008)
    b(DARK,(x,y,.834),(1.589,.116,.076))
    angle=-19
    a=radians(angle)
    def point(u,d,h):
        return (x+u,y+d*cos(a)-h*sin(a),.918+h*cos(a)+d*sin(a))
    def board(mat,u,d,h,w,depth,t):
        b(mat,point(u,d,h),(w,depth,t),rot=(angle,0,0))
    board('wood#8a5537',0,0,0,1.942,1.006,.075)
    board(DARK,0,.469,.067,1.951,.048,.064)
    board('linen#d6c7ab',-.09,0,.041,1.355,.766,.006)
    for t in (-1,1):
        board(PEWTER,t*.65-.091,-.29,.051,.026,.175,.008)
        board('wood#532f26',t*.914,0,.057,.029,1.006,.048)
    for i in range(8):
        a0=i*tau/8
        r('paint#624a39',point(-.14+.29*cos(a0),.26*sin(a0),.047),
          point(-.14+.29*cos(a0+pi/4),.26*sin(a0+pi/4),.047),.004,n=4)
    for i in range(5):
        r(('oak',GILT,DARK,'rust','cream')[i],point(.689+i*.038,.017,.057),
          point(.7+i*.038,.418,.057),.009,n=6)
    g.solid((x,y,.493),(1.867,.919,.952))
    # Resting portraits at the base, facing the entrance, their edges gilt.
    for u,w,h,base in ((-.431,.368,.429,'#8b7563'),(.084,.564,.636,'#9d805f')):
        for i,(k,m) in enumerate(((1,DARK),(.933,GILT),(.889,ROSE),(.82,base))):
            b(m,(x+u,y-.394-i*.014,h/2+.024),(w*k,.027,h*k))
        for d,v,z,rx,rz,m in ((.451,.0,.618,.211,.173,'#332628'),(.461,.056,.61,.148,.131,'#d5a26e'),
              (.471,-.033,.682,.151,.097,'#34262a'),(.481,.039,.455,.072,.088,'#cb9869'),
              (.49,.012,.302,.303,.147,VELVET),(.495,.177,.383,.126,.062,'#d1a877')):
            _paint_oval(g,m,(x+u+w*v,y-d,z*h+.024),(rx*w,0,0),(0,0,rz*h))
    # Painter's perch on the working side.
    r('leather',(x,y+.813,.539),(x,y+.813,.621),.235,n=18)
    for i in range(4):
        u,v=cos(i*pi/2),sin(i*pi/2)
        r(DARK,(x+.218*u,y+.813+.218*v,.017),(x+.154*u,y+.813+.154*v,.555),.023,n=8)
    g.solid((x,y+.813,.309),(.413,.413,.612))


def _studio_rug(g,x,y):
    # Shiraz-style red field and triple contrasting guards.
    b=g.box
    b('rug#974639',(x,y,.012),(2.82,2.381,.016))
    for s in (-1,1):
        for k,(d,w,m) in enumerate(((0,.028,GOLD),(.039,.046,OXBLOOD),(.114,.112,TEAL),
                                     (.188,.022,GOLD),(.246,.071,'rug#713336'))):
            z=.021+.0007*k
            b(m,(x+s*(1.392-d),y,z),(w,2.36-2*d,.002))
            b(m,(x,y+s*(1.168-d),z),(2.78-2*d,w,.002))
        for i in range(17):
            _rosette(g,x+.147*(i-8),y+s*1.052,.027,.056,GOLD if i%2 else FELT,4,.49)
        for i in range(13):
            _rosette(g,x+s*1.275,y+.149*(i-6),.027,.056,FELT if i%2 else GOLD,4,.49)
    for i in range(-4,5):
        for j in range(-3,4):
            if abs(i)+abs(j)>2:
                _rosette(g,x+i*.254,y+j*.245,.024,.083,TEAL if (i+j)%2 else 'rug#ca7c57',6)
                _rosette(g,x+i*.254,y+j*.245,.026,.029,GOLD,4)
    for i,(s,m) in enumerate(((.446,FELT),(.383,TEAL),(.253,GOLD),(.16,OXBLOOD))):
        _rosette(g,x,y,.026+i*.002,s,m,8,.75)


def gallery(g):
    b,r=g.box,g.rod
    _curio(g)
    _lights(g,3.49,9.32)
    _drafts(g,3.445,9.34)
    _studio_rug(g,3.391,9.383)
    _drapes(g)
    _picture(g,5.818,8.878,1.694,1.263,1.664,-1,1)
    _picture(g,5.817,7.691,1.564,.547,.627,-1,0)
    # Mixing bench with pigment pots, brushes and rag.
    b(ROSE,(5.565,8.729,.739),(.467,1.622,.065),.007)
    g.solid((5.57,8.739,.375),(.458,1.598,.75))
    for s in (-1,1):
        for t in (-1,1):
            _lathe(g,ROSE,5.569+s*.179,8.729+t*.717,[(.016,.033),(.069,.043),(.126,.024),
                   (.535,.041),(.576,.021),(.616,.04),(.715,.035)],8)
    rng=Random(37)
    for j,m in enumerate(('olive','rust','ivory',VELVET)):
        u=5.439+.101*(j%2)
        y=8.159+.156*j
        r(m,(u,y,.773),(u,y,.847),.071,.064)
        r(GILT,(u,y,.846),(u,y,.869),.067)
    _vase(g,5.498,9.241,.773,.187,'paint#748378')
    for i in range(4):
        h=rng.uniform(1.104,1.264)
        u,y=5.50+rng.uniform(-.106,.106),9.24+rng.uniform(-.145,.145)
        r('oak',(5.497,9.241,.89),(u,y,h),.007,n=5)
        r('metal#9a8e77',(u,y,h-.018),(u,y,h+.014),.011,n=6)
        r(DARK,(u,y,h+.013),(u,y,h+.056),.015,.006,6)
    # Low rolled prints and a painter's box fit underneath the far roof slope.
    b(ROSE,(1.413,11.246,.271),(.683,.938,.478),.016)
    b(CHERRY,(1.413,11.246,.518),(.72,.981,.072),.01)
    for y in (10.994,11.489):
        b(PEWTER,(1.413,y,.563),(.726,.038,.012))
        b(GILT,(1.758,y,.397),(.017,.034,.201))
    for k in range(5):
        r(MILK,(1.311+.124*(k%3),10.937,.604+.085*(k//3)),
          (1.311+.124*(k%3),11.543,.604+.085*(k//3)),.053,n=10)
    g.solid((1.413,11.246,.263),(.721,.955,.526))
