"""Hand-furnished Maple House sitting room and primary bedroom, in floor-local metres."""
from math import cos, sin, pi, radians, copysign
from random import Random

SAND = 'linen#cfb999'
CLOUD = 'linen#ede1cd'
FERN = 'linen#454f34'
TERRA = 'linen#9f5b40'
DUSK = 'linen#837562'
GILT = 'brass'


def _point(o, x, y, z, a):
    c, s = cos(radians(a)), sin(radians(a))
    return o[0]+x*c-y*s, o[1]+x*s+y*c, o[2]+z


def _cushion(g, mat, p, size, lean=0, yaw=0, roundness=.38):
    # A pinched pillow with a broad crown and slightly uneven side seams.
    a, b, h = [v*.5 for v in size]
    t = radians(lean)
    def shape(x):
        return copysign(abs(x)**roundness, x)
    def point(x, y, z):
        return _point(p, x*cos(t)+z*sin(t), y, z*cos(t)-x*sin(t), yaw)
    verts = [point(0,0,-h)]
    faces = []
    n = 20
    for j in range(1,10):
        v = pi*(j/10-.5)
        for i in range(n):
            u = 2*pi*i/n
            x = a*shape(cos(v)*cos(u))*(1-.026*cos(4*u)*sin(v)**2)
            y = b*shape(cos(v)*sin(u))
            z = h*shape(sin(v))*(1+.017*sin(6*u+.75)*cos(v))
            verts.append(point(x,y,z))
            k, l = 1+i+(j-1)*n, 1+(i+1)%n+(j-1)*n
            if j == 1:
                faces.append((0,l,k))
            else:
                faces.append((k-n,l-n,l,k))
            if j == 9:
                faces.append((k,l,1+9*n))
    verts.append(point(0,0,h))
    g.mesh(mat, verts, faces, smooth=True)
    if h>.13 and a<.22:
        # A welt follows the actual cushion perimeter, kept off the sleeve.
        seam=[]
        for i in range(45):
            u=2*pi*i/44
            seam.append(point(0,1.01*b*shape(cos(u)),1.01*h*shape(sin(u))))
        for r,s in zip(seam,seam[1:]):
            g.rod(mat,r,s,.004,n=5)


def _cover(g, mat, sections, x, width, ripple=.012, fringe=False):
    # Section is a run of (y, z) across seat/bed, from the near hem to the far hem.
    verts, faces = [], []
    n = 37 if width>.10 else 5
    for j,(y,z) in enumerate(sections):
        for i in range(n):
            u = i/(n-1)
            w = ripple*(sin(u*32+.15*j)+.45*sin(78*u-j*.2)+.33*cos(41*u+j*.1))
            verts.append((x+width*(u-.5)+.012*sin(j*.94), y+w, z+w))
            if i*j:
                k = j*n+i
                faces.append((k-n-1,k-n,k,k-1))
    # Close both surfaces along the hem.
    m = len(verts)
    verts.extend((a,b-.006*(b-sections[len(sections)//2][0]),c-.012)
                 for a,b,c in verts[:])
    edges = list(range(n))+list(range(2*n-1,m,n))+list(range(m-2,m-n-1,-1))+list(range(m-2*n,0,-n))
    faces.extend(tuple(k+m for k in reversed(face)) for face in faces[:])
    for i,k in enumerate(edges):
        l = edges[i-1]
        faces.append((l,l+m,k+m,k))
    g.mesh(mat,verts,faces,smooth=True)
    if fringe:
        for v in verts[:n]+verts[m-n:m]:
            g.rod(mat,v,(v[0]+.008*sin(v[0]*42),v[1],v[2]-.08),.006,.004,5)


def _curtains(g):
    for x,y,a,span in ((-2.4,.267,0,1.53),(-4.735,3.28,-90,.76)):
        def p(u,v,h):
            return _point((x,y,0),u,v,h,a)
        g.rod('iron',p(-span-.13,0,2.58),p(span+.13,0,2.58),.016)
        for side in (-1,1):
            g.ell('iron',p(side*(span+.14),0,2.58),(.036,.03,.03),n=10,rings=5)
            g.rod('iron',p(side*span,-.16,2.58),p(side*span,0,2.58),.013)
            start = side*(span-.08)
            verts, faces = [], []
            n = 37
            for j in range(6):
                t = j/5
                for i in range(n):
                    u = i/(n-1)
                    s = start+(u-.5)*(.35+t*.12)+side*.024*sin(t*3)
                    d = .047*sin(u*12*pi+.5*t)+.011*cos(36*u-.8*t)
                    verts.append(p(s,d,2.567-t*2.53+.008*sin(25*u)))
                    if j*i:
                        k = j*n+i
                        faces.append((k-n-1,k-n,k,k-1))
                    if i%6==1 and not j:
                        g.rod('brass',p(s,0,2.603),p(s,d,2.532),.009,n=6)
            m = len(verts)
            verts.extend((xx-(.004 if a else 0),yy-(0 if a else .004),zz) for xx,yy,zz in verts[:])
            faces.extend(tuple(k+m for k in reversed(f)) for f in faces[:])
            g.mesh('linen',verts,faces,smooth=True)


def _lamp(g,x,y,z,floor=False):
    def section(a,b,r,s,mat):
        g.rod(mat,(x,y,z+a),(x,y,z+b),r,s,20)
    section(.005,.03,.12,.115,GILT)
    if floor:
        section(.03,1.26,.018,.016,GILT)
        z += .9
    else:
        section(.03,.19,.091,.119,'stone')
        section(.19,.263,.119,.053,'stone')
        section(.263,.32,.053,.041,'ivory')
    section(.30,.44,.03,.017,GILT)
    section(.358,.625,.207,.144,'glow')
    section(.354,.363,.211,.211,GILT)
    section(.622,.629,.146,.146,GILT)
    section(.625,.662,.012,.007,'iron')
    g.ell(GILT,(x,y,z+.662),(.017,.017,.016),n=8,rings=4)


def _pendant(g):
    p = (-2.75,2.55)
    for z,h,r,s,mat in ((2.838,.018,.114,.114,GILT),(2.716,.122,.017,.017,'iron'),
                         (2.68,.036,.235,.235,GILT),(2.611,.069,.19,.23,'glow'),
                         (2.561,.05,.079,.19,'glow'),(2.54,.021,.03,.066,GILT)):
        g.rod(mat,(*p,z),(*p,z+h),r,s,28)


def _spray(g,x,y,z,s=1.,flowers=False):
    def p(u,v,w):
        return x+u*s,y+v*s,z+w*s
    g.rod('stone',p(0,0,0),p(0,0,.147),.071*s,.103*s,16)
    g.rod('stone',p(0,0,.147),p(0,0,.229),.103*s,.063*s,16)
    g.rod('ivory',p(0,0,.226),p(0,0,.242),.071*s,.07*s,16)
    g.rod('walnut',p(0,0,.242),p(0,0,.245),.061*s,n=12)
    for i in range(10):
        a = i*2.4
        r = .10+.096*cos(i*.71)
        z1 = .63-r*.98+.04*sin(i*5)
        tx,ty = r*cos(a),r*sin(a)
        g.rod('olive',p(0,0,.229),p(tx,ty,z1),.0045*s,.002*s,5)
        for j in (0,1,2):
            b = a+(-1)**j
            t = .42+j*.26
            g.ell('leaf' if (i+j)%3 else 'olive',
                  p(tx*t+.043*cos(b),ty*t+.043*sin(b),.229+(z1-.229)*t+.019),
                  (.056*s,.023*s,.007*s),(0,-26,b*180/pi),6,4)
        if flowers:
            g.ell(('ivory','rust',SAND)[i%3],p(tx,ty,z1),(.038*s,.035*s,.034*s),n=7,rings=4)


def _print(g,x,y,z,a,w=.63,h=.82,seed=1):
    # Small, original mountain woodcuts with a cream mat, brass filet and oak frame.
    def p(u,v,t):
        return _point((x,y,z),u*w,v,t*h,a)
    for d,b,m in ((.015,1,'walnut'),(.029,.94,GILT),(.034,.915,'ivory'),(.038,.73,'#a2b5b1')):
        g.box(m,p(0,d,0),(w*b,.006,h*b),rot=a)
    g.rod('#f0d1a0',p(-.145,.04,.169),p(-.145,.043,.169),.067*w,n=20)
    r = Random(seed)
    for i,mat in enumerate(('#8d968d','#606d60','#b39169','#394c41')):
        row = []
        for j in range(16):
            u = .73*(j/15-.5)
            v = .045+i*.003
            row += [p(u,v,-.365),p(u,v,.14-.109*i+.07*sin(6*u+i*1.7)+r.uniform(-.048,.048))]
        g.mesh(mat,row,[(k,k+1,k+3,k+2) for k in range(0,30,2)])
    for u in (-.29,.12,.18,.23):
        base = -.28+r.uniform(0,.06)
        top = r.uniform(.05,.18)
        pts = [p(u-.043,.058,base),p(u,.058,top),p(u+.043,.058,base)]
        g.mesh('olive',pts,[(0,1,2)])


def _volume(g,x,y,z,mat,yaw=0):
    def p(t):
        return x,y,z+t
    g.box(mat,p(.018),(.233,.166,.036),.004,yaw)
    g.box('ivory',p(.018),(.236,.157,.026),rot=yaw)


def _mug(g,x,y,z):
    g.rod('ivory',(x,y,z),(x,y,z+.096),.038,.05,16)
    g.rod('walnut',(x,y,z+.096),(x,y,z+.098),.043,n=16)
    for i in range(7):
        a,b = pi*i/7,pi*(i+1)/7
        g.rod('ivory',(x+.04+.033*sin(a),y,z+.05+.03*cos(a)),
              (x+.04+.033*sin(b),y,z+.05+.03*cos(b)),.006,n=5)


def _chair(g,x,y,yaw):
    def p(u,v,z):
        return _point((x,y,0),u,v,z,yaw)
    for u in (-.34,.34):
        for v in (-.33,.33):
            g.rod('walnut',p(u,v,.016),p(.87*u,.84*v,.31),.023,.042,8)
    g.box(FERN,p(0,0,.288),(.88,.89,.19),.061,yaw)
    _cushion(g,FERN,p(0,0,.431),(.69,.84,.174),yaw=yaw)
    g.box(FERN,p(0,-.347,.65),(.842,.222,.768),.095,rot=(9,0,yaw))
    for side in (-1,1):
        g.box(FERN,p(side*.365,.035,.491),(.157,.855,.372),.066,yaw)
        g.rod(FERN,p(side*.365,-.361,.65),p(side*.365,.46,.637),.087,.092,14)
    _cushion(g,SAND,p(-.078,-.099,.694),(.42,.168,.394),-10,yaw+10,.65)
    g.solid(p(0,0,.416),(.768,.777,.78))


def _round_table(g,x,y):
    for h,r,t in ((.52,.29,.041),(.18,.23,.025),(.5,.27,.03)):
        g.rod('walnut',(x,y,h),(x,y,h+t),r,n=24)
    for i in range(4):
        a = pi*.5*i+.5
        g.rod('oak',(x+.22*cos(a),y+.22*sin(a),.02),(x+.18*cos(a),y+.18*sin(a),.51),.019,.029)
    _mug(g,x-.11,y+.093,.562)
    _spray(g,x+.065,y-.064,.562,.59,True)
    g.solid((x,y,.28),(.42,.42,.56))


def _fireplace(g):
    def p(u,d,z):
        return -4.88+d,1.55+u,z
    g.box('stone',p(0,.36,.092),(.72,2.15,.18),.016)
    g.box('marble',p(0,.366,.181),(.731,2.189,.038),.012)
    g.box('iron',p(0,.105,.833),(.208,1.788,1.303))
    g.solid(p(0,.251,.75),(.489,1.866,1.497))
    r = Random(147)
    for row in range(9):
        spans = [(-.9,-.536),(.536,.9)] if row < 6 else [(-.9,.9)]
        for left,right in spans:
            while left<right-.001:
                end = min(right,left+r.uniform(.143,.349))
                if end>right-.115:
                    end = right
                mat = r.choice(('stone','stone#bdab95','stone#9e9182','stone#d7cabe'))
                g.box(mat,p((left+end)/2,.307,.27+.14*row),
                      (r.uniform(.226,.28),end-left-.006,.135),.011)
                left = end
    for i in (-1,1):
        g.box('iron',p(i*.511,.324,.626),(.236,.049,.843),.009)
        g.box('iron',p(i*.461,.33,.324),(.218,.033,.242))
    for z in (.259,.971):
        g.box('iron',p(0,.308,z),(.26,1.063,.122),.013)
        for line in (-1,0,1):
            g.box('black',p(0,.442,z+line*.031),(.012,.934,.014))
    # Split logs, embers and pointed tongues in a recessed iron grate.
    for i in range(7):
        y = i*.121-.363
        g.rod('iron',p(y,.37,.331),p(y,.435,.466),.014,n=7)
        g.rod('walnut',p(y,.23,.35),p(y+.022,.397,.412+r.random()*.045),.058,.061,8)
        g.ell('fire',p(y,.311,.444),(.06,.084,.036),n=8,rings=4)
        for j in range(2):
            tip = r.uniform(.531,.85)
            g.rod(('fire','glow')[j],p(y,.29+j*.057,.452),p(y+r.uniform(-.087,.087),.295+j*.063,tip-j*.065),
                  (.063,.035)[j],.004,8)
    g.box('walnut',p(0,.261,1.503),(.515,2.009,.151),.012)
    g.box('oak',p(0,.248,1.419),(.48,1.964,.039),.008)
    _print(g,-4.872,1.57,2.057,-90,.812,.944,22)
    _spray(g,-4.582,.899,1.58,1.02)
    for i in (0,1):
        u = .604+i*.16
        h = 1.73+i*.106
        g.rod(GILT,p(u,.343,1.58),p(u,.343,1.611),.056,.033)
        g.rod(GILT,p(u,.343,1.611),p(u,.343,h),.014,.01)
        g.rod(GILT,p(u,.343,h),p(u,.343,h+.04),.042,.026)
        g.rod('ivory',p(u,.343,h+.04),p(u,.343,h+.262),.019,.017)
    for i in range(3):
        g.rod('iron',p(.872-i*.072,.576,.203),p(.872-i*.072,.576,.84),.011,n=6)
        g.ell(GILT,p(.872-i*.072,.576,.823),(.024,.025,.043),n=8,rings=4)
    g.box('iron',p(.797,.566,.224),(.173,.283,.05),.014)


def _sofa(g):
    for y in (1.521,3.822):
        for x in (-.764,-1.411):
            g.rod('walnut',(x,y,.019),(x,y,.214),.026,.049)
    for x in (-2.181,-2.382):
        g.rod('walnut',(x,1.531,.019),(x,1.531,.214),.026,.049)
    g.box(SAND,(-1.119,2.678,.222),(.981,2.643,.203),.068)
    g.box(SAND,(-1.979,1.87,.222),(1.021,1.023,.204),.068)
    g.box(SAND,(-.745,2.671,.57),(.243,2.587,.779),.095)
    g.box(SAND,(-1.673,1.484,.57),(1.543,.24,.779),.095)
    for i in range(3):
        y = 1.972+.728*i
        _cushion(g,CLOUD,(-1.214,y,.403),(.813,.748,.226),roundness=.285)
        _cushion(g,SAND,(-.959,y,.715),(.267,.78,.609),12,0,.451)
    _cushion(g,CLOUD,(-2.047,2.002,.403),(.888,.786,.223),roundness=.286)
    _cushion(g,SAND,(-2.013,1.664,.722),(.259,.928,.576),12,-90,.452)
    g.box(SAND,(-1.157,3.887,.457),(.927,.199,.544),.087)
    g.box(SAND,(-2.413,1.902,.457),(.188,.972,.544),.087)
    _cushion(g,FERN,(-1.229,1.971,.693),(.213,.513,.508),20,19,.654)
    _cushion(g,TERRA,(-1.33,2.298,.619),(.169,.411,.326),14,-17,.663)
    _cushion(g,DUSK,(-1.173,3.52,.683),(.24,.496,.478),14,-13,.615)
    _cushion(g,FERN,(-2.082,1.899,.653),(.212,.451,.432),18,-67,.637)
    _cover(g,'linen#b1977c',[(3.017,.518),(3.244,.518),(3.479,.523),(3.69,.548),
                              (3.81,.718),(3.893,.739),(3.977,.72),(4.021,.577),
                              (4.041,.319),(4.033,.205)],-1.389,.38,.009,True)
    g.solid((-1.115,2.67,.401),(.956,2.598,.756))
    g.solid((-2.014,1.846,.395),(.886,.964,.742))


def _coffee_table(g):
    x, y = -2.775,3.141
    for a in (-1,1):
        for b in (-1,1):
            g.box('walnut',(x+a*.312,y+b*.583,.247),(.076,.076,.46),.008)
    g.box('walnut',(x,y,.138),(.689,1.192,.045),.008)
    g.box('walnut',(x,y,.419),(.699,1.245,.077),.009)
    for i in (-1,0,1):
        g.box('oak',(x+i*.264,y,.486),(.263,1.338,.061),.005)
    for j in (-1,1):
        v = y+j*.248
        g.box('wood',(x,v,.259),(.547,.427,.192),.018)
        for i in range(6):
            g.box('oak',(x,v,.183+i*.031),(.558,.437,.012))
        for i in (-1,1):
            g.box('leather',(x+i*.281,v,.294),(.014,.128,.032))
    _spray(g,x-.073,y-.328,.517,.76,True)
    _volume(g,x+.157,y+.301,.519,'olive',107)
    _volume(g,x+.143,y+.287,.558,'rust',101)
    _mug(g,x-.129,y+.067,.519)
    g.rod('walnut',(x-.133,y+.399,.519),(x-.133,y+.399,.57),.069,.119,18)
    g.rod('brass',(x-.133,y+.399,.57),(x-.133,y+.399,.574),.119,n=18)
    g.rod('leather',(x-.133,y+.399,.574),(x-.133,y+.399,.577),.104,n=18)
    g.solid((x,y,.265),(.739,1.283,.493))


def _media(g):
    x = -3.11
    g.box('walnut',(x,4.785,.362),(2.274,.432,.517),.018)
    for i in (-1,1):
        for j in (-1,1):
            g.box('walnut',(x+i*1.047,4.79+j*.143,.064),(.084,.081,.129),.009)
    for i in (-1,0,1):
        u = x+i*.741
        g.box('oak',(u,4.55,.37),(.732,.052,.446),.007)
        g.box('walnut',(u,4.52,.37),(.656,.021,.362),.004)
        for j in range(15):
            g.box('oak',(u+(j-7)*.043,4.5,.37),(.019,.018,.32))
        g.rod(GILT,(u+.281,4.49,.437),(u+.281,4.465,.437),.015)
    g.box('oak',(x,4.766,.642),(2.341,.513,.052),.007)
    g.box('iron',(x,4.952,1.473),(1.678,.093,.974),.012)
    g.box('black',(x,4.901,1.473),(1.628,.013,.918),.004)
    g.box('iron',(x,4.699,.712),(1.109,.123,.087),.015)
    _volume(g,x+.895,4.769,.669,'iron',-4)
    _volume(g,x+.896,4.771,.707,'rust',11)
    _spray(g,x-.912,4.756,.667,1.053)
    g.solid((x,4.776,.343),(2.277,.501,.663))


def living(g):
    _curtains(g)
    _pendant(g)
    g.carpet((-2.545,2.727,0),(3.488,3.262))
    _fireplace(g)
    _sofa(g)
    _chair(g,-3.217,.885,-29)
    _round_table(g,-2.344,.862)
    _coffee_table(g)
    _media(g)
    _lamp(g,-.74,.85,0,True)
    _spray(g,-4.414,4.213,0,1.82)
    _print(g,-4.875,4.556,1.893,-90,.532,.698,35)


def _bureau(g,x,y,w,h,num_drawers,facing):
    # Front normal +Y, face frame, inset drawer fields, small brass escutcheons.
    def p(a,b,c):
        return _point((x,y,0),a,b,c,facing)
    for i in (-1,1):
        for j in (-1,1):
            g.box('walnut',p(i*(w*.5-.069),j*.178,.059),(.067,.066,.117),.007,facing)
    g.box('walnut',p(0,0,h*.5+.027),(w,.457,h-.134),.01,facing)
    g.box('oak',p(0,0,h-.024),(w+.062,.525,.048),.009,facing)
    g.box('oak',p(0,0,.103),(w+.028,.494,.036),.006,facing)
    count = 2 if w>1 else 1
    dx = (w-.078)/count
    dz = (h-.201)/num_drawers
    for i in range(count):
        for j in range(num_drawers):
            a,c = (i-.5*count+.5)*dx,.137+(j+.5)*dz
            g.box('oak',p(a,.242,c),(dx-.012,.043,dz-.011),.006,facing)
            g.box('wood',p(a,.267,c),(dx-.068,.013,dz-.056),.004,facing)
            for b in ((-.17,.17) if w>1 else (0,)):
                g.rod(GILT,p(a+b,.267,c),p(a+b,.304,c),.012,.017)
                g.ell(GILT,p(a+b,.309,c),(.023,.018,.018),facing,8,4)
    g.solid(p(0,0,h*.5),(.461,w-.024,h))


def _bed(g):
    y = 2.662
    # Upholstered platform, wrapped headboard and the little brass upholstery tacks.
    for a in (-.015,-2.047):
        for b in (y-.871,y+.871):
            g.rod('walnut',(a,b,.015),(a,b,.199),.042,.049)
    g.box(DUSK,(-1.008,y,.25),(2.296,1.992,.243),.067)
    g.box(SAND,(-1.008,y,.311),(2.316,2.012,.144),.034)
    g.box(SAND,(.177,y,.736),(.206,2.082,1.374),.089)
    g.box(DUSK,(.082,y,.868),(.111,1.914,.961),.045)
    _cushion(g,SAND,(.021,y,.88),(.144,1.909,.97),roundness=.26)
    for i in range(26):
        g.ell(GILT,(.099,y+(i-12.5)*.072,1.393),(.013,.011,.011),n=6,rings=4)
    for i in (-1,1):
        for j in range(12):
            g.ell(GILT,(.084,y+i*.993,1.308-.068*j),(.013,.011,.011),n=6,rings=4)
    g.box(CLOUD,(-1.045,y,.488),(2.136,1.942,.279),.093)
    _cushion(g,'ivory',(-1.128,y,.611),(2.042,1.963,.144),roundness=.328)
    # Thick lofted duvet draping over the foot and both long edges.
    rows = [(-2.204,.115),(-2.198,.24),(-2.182,.456),(-2.157,.638),(-2.126,.68),
            (-2.081,.694),(-1.921,.717),(-1.748,.713),(-1.572,.723),(-1.429,.734),
            (-1.221,.716),(-1.108,.707),(-.935,.705),(-.84,.719),(-.759,.751),
            (-.705,.778),(-.633,.742),(-.579,.697),(-.558,.616)]
    verts,faces = [],[]
    n = 57
    for j,(x,z) in enumerate(rows):
        for i in range(n):
            u = i/(n-1)*2-1
            f = max(0,(abs(u)-.725)/.275)
            w = u*1.3 if f==0 else copysign(.9425+.083*(1-(1-f)**5)+.05*f,u)
            ripple = .012*sin(61*u+1.06*j)+.014*cos(37*u-.6*j)+.005*sin(98*u)
            # Corners flare as the top surface turns down at the foot.
            offset = max(0,.71-z)
            verts.append((x+ripple*(offset+.35)-.061*f*f, y+w+f*ripple*1.47,
                          .118+(z-.118)*(1-.858*f**1.24)+ripple+.021*cos(8*u-j*.8)))
            if i*j:
                k = j*n+i
                faces.append((k-n-1,k-1,k,k-n))
    g.mesh(CLOUD,verts,faces,smooth=True)
    # Folded sheet, knitted throw and cascaded pillow shams.
    path = [(y-1.105,.314),(y-1.087,.528),(y-1.065,.687),(y-1.016,.735),
            (y-.921,.765),(y-.592,.77),(y-.417,.778),(y-.041,.761),
            (y+.218,.771),(y+.577,.781),(y+.814,.767),(y+.938,.753),
            (y+1.036,.732),(y+1.077,.669),(y+1.096,.498),(y+1.121,.354)]
    path=[(k,v+.027) for k,v in path]
    _cover(g,FERN,path,-1.801,.55,.011,True)
    _cover(g,'linen#b5a389',[(k,v+.028) for k,v in path],-1.632,.046,.006)
    _cover(g,'linen#b5a389',[(k,v+.028) for k,v in path],-1.683,.023,.006)
    for i in (-1,1):
        _cushion(g,CLOUD,(-.167,y+i*.448,.903),(.227,.876,.574),21,i*3,.542)
        _cushion(g,SAND,(-.345,y+i*.432,.862),(.222,.843,.482),19,-i*4,.512)
        _cushion(g,FERN,(-.514,y+i*.37,.84),(.215,.563,.426),16,-i*6,.607)
    _cushion(g,TERRA,(-.697,y,.856),(.181,.538,.283),18,0,.576)
    g.solid((-1.027,y,.35),(2.308,2.041,.679))


def _bench(g):
    x,y = -2.563,2.662
    for i in (-1,1):
        for j in (-1,1):
            g.box('walnut',(x+i*.159,y+j*.608,.187),(.053,.056,.357),.007)
        g.box('walnut',(x+i*.161,y,.139),(.037,1.256,.039),.005)
        g.box('oak',(x,y+i*.613,.147),(.37,.05,.049),.006)
    g.box('oak',(x,y,.361),(.447,1.411,.077),.013)
    _cushion(g,DUSK,(x,y,.452),(.461,1.416,.152),roundness=.26)
    _volume(g,x,y+.128,.527,'leather',-14)
    g.solid((x,y,.252),(.43,1.365,.49))


def bedroom(g):
    _pendant(g)
    _curtains(g)
    g.box('plaster#767e68',(.339,2.574,1.438),(.013,4.892,2.795))
    for i in (-1,1):
        _print(g,.326,2.665+i*.391,2.038,90,.562,.728,5+i)
    g.carpet((-1.978,2.649,0),(3.456,3.136))
    _bed(g)
    _bench(g)
    for y in (1.25,4.07):
        _bureau(g,-.014,y,.663,.646,2,90)
        _lamp(g,.011,y,.65)
    _volume(g,-.124,1.471,.65,'olive',11)
    _mug(g,-.122,4.292,.649)
    _bureau(g,-4.57,1.577,1.751,.91,3,-90)
    _spray(g,-4.49,1.154,.911,1.177,True)
    _volume(g,-4.546,2.128,.911,'leather',8)
    _volume(g,-4.532,2.117,.948,'olive',-4)
    _print(g,-4.749,1.797,1.069,-90,.231,.293,19)
    g.box(GILT,(-4.842,1.548,1.812),(.069,1.015,1.159),.03)
    g.box('mirror',(-4.799,1.548,1.812),(.023,.96,1.1),.011)
    _chair(g,-3.46,.953,-22)
    _round_table(g,-2.646,.875)
    _lamp(g,-2.174,.582,0,True)
    _spray(g,-.984,.691,0,1.847)
    _spray(g,-4.351,4.482,0,2.03)
