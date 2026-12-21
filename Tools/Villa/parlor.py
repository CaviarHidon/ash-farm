"""Music and fireside rooms. All heights measured from the finished oak floor."""
from math import cos, sin, radians, tau
from random import Random

from hearth import _cushion, _point, _spray, _print, _lamp, _volume, _mug

MAHOGANY = 'wood#723523'
CHERRY = 'wood#96482b'
EBONY = 'wood#231816'
GILT = 'metal#d5a852'
PEARL = 'linen#f1e5d3'
ROSE = 'linen#af4d44'
SAGE = 'linen#788666'


def _rug(g,x,y,w,h):
    """Faded madder rug, knotted fringe, foliate border and central sunburst."""
    ink,rose,gold,moss,silk,blue = ('rug#572832','rug#993932','rug#d49656',
                                    'rug#84805b','rug#e6ca96','rug#354955')
    # Lay the weaving in bands with a common top surface.
    top=.021
    def quad(m,x0,y0,x1,y1,z=top):
        g.mesh(m,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)])
    def star(m,cx,cy,sx,sy,z,n=6,r=.57):
        ring=[(cx+sx*cos(i*tau/(2*n))*(r if i%2 else 1),
               cy+sy*sin(i*tau/(2*n))*(r if i%2 else 1),z) for i in range(2*n)]
        g.mesh(m,[(cx,cy,z)]+ring,[(0,i+1,(i+1)%(2*n)+1) for i in range(2*n)])
    g.box('rug#b98059',(x,y,.01),(w,h,.018))
    a,b=w/2,h/2
    for width,m in ((.019,silk),(.019,ink),(.045,gold),(.018,rose),(.018,silk),
                    (.135,ink),(.014,blue),(.045,gold),(.012,rose),(.021,blue)):
        for s in (-1,1):
            quad(m,x-a,y+s*b-width*(s+1)/2,x+a,y+s*b+width*(1-s)/2)
            quad(m,x+s*a-width*(s+1)/2,y-b+width,x+s*a+width*(1-s)/2,y+b-width)
        a-=width
        b-=width
    quad('rug#d9b182',x-a,y-b,x+a,y+b)
    for s in (-1,1):
        for side in (0,1):
            span=(w if side else h)-.38
            k=round(span/.152)
            for i in range(k):
                t=span*(i/k-.5)
                xx,yy=(x+t,y+s*(h/2-.183)) if side else (x+s*(w/2-.183),y+t)
                star(silk if i%2 else rose,xx,yy,.071,.066,.0225,6,.62)
                x2,y2=(xx+.066,yy) if side else (xx,yy+.066)
                star(moss,x2,y2,.03,.03,.0232,4,.59)
                star(rose if i%2 else gold,xx,yy,.025,.025,.024,4)
        for i in range(int(w/.036)):
            xx=x-w/2+.015+i*.036
            yy=y+s*h/2
            g.mesh(silk,[(xx,yy,.016),(xx+.026,yy,.016),
                         (xx+.028,yy+s*.082,.012),(xx+.003,yy+s*.079,.012)],[(0,1,2,3)])
    # Repeated alternating florets in the central field.
    for i in range(-5,6):
        for j in range(-6,7):
            xx,yy=i*(a-.114)/5,j*(b-.117)/6
            d=(xx/a)**2+(yy/b)**2
            if d<.39: continue
            star((moss,rose,blue)[(abs(i)+abs(j))%3],x+xx,y+yy,.104,.102,.0225,4,.36)
            star(silk,x+xx,y+yy,.052,.051,.024,6,.57)
            star(rose,x+xx,y+yy,.028,.026,.026,6,.71)
            for s in (-1,1):
                star(gold if (i+j)%2 else moss,x+xx+s*.063,y+yy+.061,.036,.029,.023,4,.59)
    for i,(m,r,k) in enumerate(((ink,.643,.844),(rose,.625,.837),(silk,.573,.858),
                                (ink,.511,.773),(gold,.421,.772),(blue,.398,.77),
                                (rose,.289,.76),(silk,.264,.745),(ink,.182,.66),
                                (gold,.143,.59),(rose,.076,.87))):
        star(m,x,y,r*a,r*b,.022+i*.0008,16 if i<6 else 8,k)
    for i in range(16):
        t=tau*i/16
        star(gold,x+a*.374*cos(t),y+b*.374*sin(t),.052,.064,.029,4)
        for rad in (.491,.585):
            xx,yy=x+a*rad*cos(t),y+b*rad*sin(t)
            star(ink if rad>.51 else rose,xx,yy,.048,.048,.03,7,.64)
            star(gold,xx,yy,.024,.024,.031,5,.68)


def _chandelier(g,x,y):
    g.rod('iron',(x,y,2.895),(x,y,2.967),.051,.126,18)
    g.rod('brass',(x,y,2.523),(x,y,2.919),.016)
    g.ell('brass',(x,y,2.526),(.094,.094,.109))
    for i in range(6):
        dx,dy=cos(tau*i/6),sin(tau*i/6)
        def p(r,z):
            return x+dx*r,y+dy*r,z
        for k in range(9):
            def tip(j):
                return p(.064+.039*j,2.532-.107*sin(tau*j/18))
            g.rod('iron',tip(k),tip(k+1),.011,n=6)
        g.rod('brass',p(.415,2.52),p(.415,2.569),.028,.062)
        g.rod('ivory',p(.415,2.56),p(.415,2.669),.023)
        g.ell('glow',p(.415,2.696),(.031,.031,.063),n=8,rings=5)
        g.rod('glow',p(.415,2.635),p(.415,2.761),.099,.063,12)
    g.rod(GILT,(x,y,2.443),(x,y,2.37),.037,.009)


def _books(g):
    """Painted built-in joinery around the smaller of the front windows."""
    rng=Random(43)
    b=g.box
    for x in (-.753,-.553,.553,1.139):
        b('ivory',(x,.36,1.446),(.045,.369,2.803),.003)
    b('ivory',(.193,.374,2.854),(1.964,.407,.089),.012)
    b('cream',(.193,.371,.061),(1.936,.391,.118))
    b('cream',(.193,.363,.795),(1.936,.403,.049))
    b('cream',(.193,.363,.426),(1.936,.372,.036))
    g.solid((.194,.362,.407),(1.927,.356,.796))
    g.solid((.833,.362,1.812),(.628,.363,2.015))
    colors=('853e39','5a5133','d2ad80','be7051','343a40','ece2c3','57352d','485e67')
    def row(x,z,end,maxh):
        while x<end-.058:
            w=rng.uniform(.03,.064)
            h=rng.uniform(.7,1)*maxh
            y=rng.uniform(.38,.42)
            m='linen#'+rng.choice(colors)
            b(m,(x+w/2,y,z+h/2),(w-.002,.188,h))
            for off in (.045,h-.049):
                b(GILT,(x+w/2,y+.095,z+off),(w-.005,.003,.009))
            x+=w
    for z in (.125,.447):
        row(-.523,z,1.079,.299)
    for i in range(5):
        z=.819+i*.341
        b('ivory',(.84,.37,z),(.576,.328,.038))
        if i==1:
            _spray(g,.881,.435,z+.019,.518)
        else:
            row(.587,z+.02,1.075,.286)
    b('ivory',(.194,.349,2.558),(1.926,.373,.044))
    row(-.527,2.582,1.062,.213)
    # Gramophone and speakers.
    for s in (-1,1):
        b('walnut',(s*.361,.377,.933),(.122,.144,.226),.007)
        for z,r in ((.892,.047),(.988,.029)):
            g.rod('black',(s*.361,.446,z),(s*.361,.454,z),r,n=16)
    b('wood',(.005,.39,.851),(.465,.26,.066),.012)
    g.rod('black',(-.027,.398,.884),(-.027,.398,.902),.122,n=22)
    g.rod('rust',(-.027,.398,.902),(-.027,.398,.907),.034,n=14)
    g.rod('brass',(.174,.3,.924),(.049,.443,.92),.006)
    for x,w,n in ((0,.95,17),(3.65,2.544,12)):
        b('ivory',(x,.219,2.506),(w+.054,.085,.073),.005)
        for i in range(n):
            b('linen#e4d9c6',(x,.234,2.447-.044*i),(w,.042,.011),rot=(47,0,0))
        for s in (-1,1):
            g.rod('linen',(x+s*w*.383,.252,2.5),(x+s*w*.383,.252,2.455-.044*n),.004,n=5)
        b('ivory',(x,.231,2.475-.044*n),(w,.055,.034))
    for i in (0,1):
        _print(g,1.679,.136,1.675+.547*i,0,.431,.412,5+i)
    b('oak',(1.544,.461,.637),(.628,.521,.052),.011)
    for s in (-1,1):
        for t in (-1,1):
            b('oak',(1.544+s*.255,.461+t*.21,.311),(.044,.044,.622))
    _lamp(g,1.543,.448,.663)
    g.solid((1.544,.461,.329),(.608,.517,.658))


def _leg(g,x,y,z,scale=1):
    # French turned walnut legs with a brass foot.
    profile=((.0,.016),(.08,.021),(.19,.021),(.27,.033),(.32,.021),
             (.51,.042),(.68,.027),(.73,.042),(.8,.047),(.85,.034),(1.,.034))
    for i,((a,r),(b,s)) in enumerate(zip(profile,profile[1:])):
        g.rod(GILT if i in (0,7) else MAHOGANY,(x,y,z*a),(x,y,z*b),scale*r,scale*s,8)


def _piano(g,y):
    b=g.box
    g.solid((5.482,y,.662),(.673,1.59,1.32))
    b(MAHOGANY,(5.63,y,.658),(.389,1.549,1.241),.017)
    b(EBONY,(5.559,y,.095),(.517,1.601,.105),.008)
    b(CHERRY,(5.563,y,1.314),(.485,1.647,.073),.012)
    b(GILT,(5.56,y,1.271),(.459,1.631,.011))
    b(MAHOGANY,(5.541,y,1.241),(.438,1.592,.059),.007)
    for s in (-1,1):
        yy=y+s*.747
        b(CHERRY,(5.401,yy,.657),(.175,.092,1.167),.013)
        b(MAHOGANY,(5.283,yy,.105),(.411,.107,.122),.011)
        b(MAHOGANY,(5.269,yy,.745),(.361,.094,.117),.009)
        _leg(g,5.157,yy,.669,1.39)
        for x in (5.128,5.638):
            g.rod(GILT,(x,yy,.014),(x,yy,.053),.031)
        for dy in (-.022,.022):
            b('walnut',(5.311,yy+dy,1.033),(.024,.014,.381))
        for z in (.864,1.193):
            b(GILT,(5.316,yy,z),(.039,.106,.014))
        for z,h in ((.391,.441),(1.038,.352)):
            for i,m in enumerate((EBONY,CHERRY,'wood#642b1d')):
                b(m,(5.43-.013*i,y+s*.34,z),(.017,.648-i*.059,h-i*.056),.004)
    b(EBONY,(5.303,y,.682),(.507,1.59,.079),.009)
    b(CHERRY,(5.291,y,.694),(.493,1.548,.037),.005)
    b(GILT,(5.043,y,.681),(.006,1.514,.006))
    b('linen#942433',(5.286,y,.764),(.052,1.402,.037))
    # A0..C8. Each ivory key has an individual gap and a rounded lip.
    step=1.374/52
    for i in range(52):
        yy=y+step*(i-25.5)
        b('ivory',(5.171,yy,.734),(.207,step-.0018,.046))
        if i<51 and i%7 not in (1,4):
            b('black',(5.218,yy+step*.5,.775),(.115,.014,.037))
    b(MAHOGANY,(5.373,y,.806),(.177,1.408,.077),.009)
    for i in (-1,0,1):
        b(GILT,(5.262,y+i*.079,.073),(.175,.034,.026),.009,rot=(9,0,0))
    # Slanted music rest, two facing pages and three staves on each.
    b(MAHOGANY,(5.342,y,1.028),(.028,.544,.367),.009,rot=(0,14,0))
    b('walnut',(5.271,y,.859),(.12,.601,.026),.005)
    def sheet(t):
        return 5.274+.246*t
    rng=Random(437)
    for s in (-1,1):
        yy=y+s*.116
        b('ivory',(sheet(.158),yy,1.031),(.01,.229,.322),rot=(0,14,0))
        for j in range(3):
            t=.073+j*.083
            for k in range(5):
                v=t+.008*(k-2)
                b('linen#826959',(sheet(v)-.0068,yy,.873+v),(.001,.193,.002))
            for k in range(7):
                z=t+rng.uniform(-.012,.012)
                b('black',(sheet(z)-.009,yy+(k-3)*.026,.873+z),(.003,.011,.008))
                b('black',(sheet(z+.011)-.009,yy+(k-3)*.026+.005,.884+z),
                  (.003,.002,.026),rot=(0,14,0))
    for s in (-1,1):
        x=5.517
        yy=y+s*.559
        g.rod(GILT,(x,yy,1.35),(x,yy,1.378),.068,.028)
        g.rod(GILT,(x,yy,1.378),(x,yy,1.519),.012)
        g.rod(GILT,(x,yy,1.506),(x,yy,1.535),.012,.05)
        g.rod(PEARL,(x,yy,1.534),(x,yy,1.694),.021)
        g.ell('glow',(x,yy,1.718),(.009,.011,.028),n=7,rings=4)
    # Upholstered music stool with a row of brass tacks.
    x=4.599
    y+=.093
    for s in (-1,1):
        for t in (-1,1):
            _leg(g,x+s*.133,y+t*.288,.438)
    b(CHERRY,(x,y,.416),(.377,.687,.079),.021)
    _cushion(g,'linen#b6835e',(x,y,.465),(.396,.713,.113))
    for s in (-1,1):
        for i in range(12):
            g.ell(GILT,(x+s*.182,y+.054*(i-5.5),.447),(.009,)*3,n=6,rings=4)
    g.solid((x,y,.259),(.364,.689,.518))


def _cello(g):
    """Curved spruce front, c-bouts, separate fingerboard, bridge and four strings."""
    def p(x,y,z):
        return _point((5.493,.866,0),x,y-.106*z,z,56)
    # The first half of the outline runs from bottom to top around the right side.
    side=[(0,.173),(.086,.186),(.163,.224),(.212,.295),(.223,.361),
          (.209,.428),(.172,.471),(.163,.507),(.177,.526),(.126,.539),
          (.108,.594),(.117,.641),(.161,.679),(.147,.705),(.177,.764),
          (.162,.831),(.126,.88),(.073,.914),(0,.929)]
    loop=side+[(-u,v) for u,v in side[-2:0:-1]]
    n=len(loop)
    verts=[]
    for s,d in ((1,-.068),(1,.067),(.879,.084),(.46,.111)):
        verts.extend(p(u*s,d,.561+s*(z-.561)) for u,z in loop)
    cap=len(verts)
    verts.extend([p(0,.115,.561),p(0,-.069,.561)])
    faces=[]
    for i in range(n):
        j=(i+1)%n
        for k in (0,n,2*n):
            faces.append((i+k,i+k+n,j+k+n,j+k))
        faces.extend([(i+3*n,cap,j+3*n),(i,j,cap+1)])
    g.mesh('wood#89391e',verts,faces,smooth=True)
    for i,(u,z) in enumerate(loop):
        uu,zz=loop[i-1]
        g.rod(EBONY,p(u,.068,z),p(uu,.068,zz),.004,n=5)
    g.rod(GILT,p(0,0,.018),p(0,0,.181),.006)
    g.rod('black',p(0,0,.001),p(0,0,.022),.026,.012)
    g.rod(MAHOGANY,p(0,.026,.875),p(0,.03,1.309),.036,.023)
    g.rod(EBONY,p(0,.128,.663),p(0,.063,1.271),.043,.024)
    g.rod('oak',p(-.064,.103,.497),p(.064,.103,.497),.039)
    g.rod(EBONY,p(0,.087,.195),p(0,.135,.364),.011,.047)
    for i in range(4):
        u=(i-1.5)*.014
        g.rod('steel',p(u,.144,.333),p(u,.153,.507),.0017,n=5)
        g.rod('steel',p(u,.153,.507),p(u*.541,.088,1.253),.0017,n=5)
        z=1.252+i*.037
        g.rod(EBONY,p(0,.032,z),p((-1)**i*.064,.032,z),.009)
        g.ell(EBONY,p((-1)**i*.071,.032,z),(.024,.017,.015),n=8,rings=4)
    for s in (-1,1):
        g.rod(EBONY,p(s*.093,.112,.589),p(s*.135,.101,.438),.007,n=6)
        for u,z in ((.085,.59),(.144,.434)):
            g.ell(EBONY,p(s*u,.111,z),(.012,.012,.016),n=8,rings=4)
        g.rod('iron',p(0,-.184,.229),p(s*.201,.072,.015),.013,n=6)
        g.rod('iron',p(s*.099,-.178,.281),p(s*.114,.096,.179),.012,n=6)
    g.rod(CHERRY,p(0,0,1.22),p(0,.04,1.396),.023,.038)
    g.rod(MAHOGANY,p(-.046,.044,1.391),p(.046,.044,1.391),.049,n=15)
    g.rod('iron',p(0,-.183,.015),p(0,-.181,1.073),.013)
    g.rod('iron',p(0,-.181,1.073),p(0,0,1.073),.011)
    g.solid((5.505,.866,.493),(.421,.488,.98))


def _sitting(g):
    b=g.box
    y=2.33
    # Long linen sofa facing the piano.
    for s in (-1,1):
        for t in (-1,1):
            _leg(g,.655+s*.367,y+t*1.063,.168)
    b(PEARL,(.64,y,.283),(1.057,2.517,.261),.097)
    b(PEARL,(.251,y,.621),(.307,2.42,.77),.118,rot=(0,-8,0))
    for j in (-1,0,1):
        _cushion(g,PEARL,(.723,y+j*.703,.443),(.892,.707,.204))
        _cushion(g,'linen#e6d4b9',(.403,y+j*.703,.802),(.253,.698,.663),lean=-15)
    for s in (-1,1):
        b(PEARL,(.636,y+s*1.143,.496),(1.049,.224,.466),.091)
        _cushion(g,ROSE if s<0 else SAGE,(.615,y+s*.881,.709),
                 (.203,.431,.401),lean=-24,yaw=s*24,roundness=.668)
    _cushion(g,SAGE,(.565,y-.529,.702),(.222,.462,.436),lean=-18,yaw=-11,roundness=.61)
    g.solid((.648,y,.462),(1.017,2.446,.867))
    # Pleated throw wrapped over the top of the backrest.
    sections=((.023,.483),(.044,.742),(.065,.941),(.091,1.005),(.158,1.027),
              (.252,1.046),(.303,1.102),(.349,1.143),(.409,1.125),(.456,1.058),(.52,.888),(.616,.71))
    verts=[]
    faces=[]
    n=22
    for j,(x,z) in enumerate(sections):
        for i in range(n):
            w=.009*sin(i*1.57+j*.23)+.007*sin(i*2.79)
            verts.append((x+w,y+.197+i*.027,z+w))
            if i and j:
                k=len(verts)-1
                faces.append((k-n-1,k-1,k,k-n))
    g.mesh('linen#b6a68d',verts,faces,smooth=True)
    for x,u,z in verts[:n]:
        g.rod('linen', (x,u,z),(x,u+.005,z-.062),.006,n=5)
    # Slender walnut console behind the sofa with a stack of folios.
    for s in (-1,1):
        for t in (-1,1):
            _leg(g,-.338+s*.125,y+t*1.07,.487)
    b(CHERRY,(-.338,y,.491),(.363,2.295,.047),.01)
    g.solid((-.338,y,.252),(.339,2.275,.48))
    _volume(g, -.386,y-.779,.515,'linen#67716d',71)
    _volume(g, -.364,y-.763,.551,'linen#633823',89)
    # Waterfall coffee table, golden edge inlay, small round tray.
    x,y=2.766,2.692
    b('wood#b57a4a',(x,y,.391),(.727,1.587,.062),.012)
    for s in (-1,1):
        b('wood#a26034',(x,y+s*.719,.193),(.715,.055,.36),.005)
        b(GILT,(x+s*.357,y,.394),(.018,1.522,.007))
    g.solid((x,y,.212),(.721,1.576,.421))
    _volume(g,x+.011,y+.347,.422,ROSE,27)
    _volume(g,x-.013,y+.341,.458,'linen#313f42',13)
    g.rod('walnut',(x,y-.339,.422),(x,y-.339,.442),.221,.232,24)
    _spray(g,x+.062,y-.403,.442,.53,True)
    _mug(g,x-.088,y-.286,.442)


def _score(g,y):
    # Three framed gramophone records with brass labels.
    for j in (-1,0,1):
        yy=y+j*.497
        z=2.058-.077*abs(j)
        g.box(MAHOGANY,(5.846,yy,z),(.038,.443,.559),.008)
        g.box(GILT,(5.821,yy,z),(.017,.409,.521))
        g.box(PEARL,(5.806,yy,z),(.017,.391,.504))
        g.box(('linen#5a645e','linen#673533','linen#876649')[j+1],
              (5.796,yy,z),(.013,.337,.451))
        for dx,r,m in ((.0,.155,EBONY),(.004,.131,'black'),(.008,.063,GILT),
                       (.012,.052,CHERRY),(.016,.009,'ivory')):
            g.rod(m,(5.786-dx,yy,z+.032),(5.793-dx,yy,z+.032),r,n=28)
        g.box(GILT,(5.784,yy,z-.159),(.014,.154,.022))


def music(g):
    _books(g)
    _rug(g,3.184,2.85,3.532,4.246)
    _chandelier(g,3.21,2.84)
    _piano(g,2.317)
    _score(g,2.317)
    _cello(g)
    _sitting(g)
    # A tall potted olive by the end of the keyboard.
    _spray(g,5.219,3.879,.001,2.547)
    g.solid((5.219,3.879,.285),(.424,.424,.569))
    # Long low cabinet and wall art facing the windows.
    b=g.box
    x=3.936
    for s in (-1,1):
        for t in (-1,1):
            _leg(g,x+s*1.072,5.412+t*.126,.179)
    b(MAHOGANY,(x,5.412,.457),(2.293,.392,.569),.014)
    b('oak',(x,5.412,.77),(2.341,.421,.063),.009)
    for j in range(4):
        u=x+(j-1.5)*.561
        b(CHERRY,(u,5.202,.454),(.546,.042,.519),.007)
        b('wood#783621',(u,5.18,.454),(.48,.017,.447),.005)
        g.ell(GILT,(u+.169*(-1)**j,5.159,.55),(.018,.021,.018),n=8,rings=5)
    g.solid((x,5.409,.398),(2.292,.391,.792))
    _spray(g,x+.79,5.402,.802,1.039,True)
    _volume(g,x-.735,5.37,.805,SAGE,8)
    _volume(g,x-.714,5.364,.841,ROSE,-5)
    _print(g,x,5.705,1.755,180,1.327,.896,48)
    for j in range(2):
        _print(g,-.799,1.663+j*1.155,1.717,-90,.771,.952,9+j)


def _masonry(g,x,y,lo,hi,bottom,top,rng):
    """Split hand-set fieldstones in a patch of mortar using convex cell clipping."""
    colors=('b1a18a','887363','997c6a','978778','bbae98','ab9381','807165')
    step=.196
    cols=max(1,round((hi-lo)/step))
    rows=max(1,round((top-bottom)/(step*.81)))
    def sites():
        for j in range(rows):
            for i in range(cols):
                yield lo+(i+rng.uniform(.15,.85))*(hi-lo)/cols,bottom+(j+rng.uniform(.1,.9))*(top-bottom)/rows
    points=list(sites())
    for u,v in points:
        poly=[(lo,bottom),(hi,bottom),(hi,top),(lo,top)]
        for a,b in points:
            du,dv=a-u,b-v
            if du*du+dv*dv>.26: continue
            def distance(point):
                return (point[0]-(a+u)/2)*du+(point[1]-(b+v)/2)*dv
            clipped=[]
            for i,p in enumerate(poly):
                q=poly[i-1]
                dp,dq=distance(p),distance(q)
                if (dp>0)!=(dq>0):
                    t=dq/(dq-dp)
                    clipped.append((q[0]+(p[0]-q[0])*t,q[1]+(p[1]-q[1])*t))
                if dp<=0: clipped.append(p)
            poly=clipped
        n=len(poly)
        d=rng.uniform(.036,.057)
        verts=[(x-offset,y+u+s*(a-u),v+s*(b-v))
               for offset,s in ((-.005,.976),(d-.014,.95),(d,.851)) for a,b in poly]
        faces=[tuple(range(n)),tuple(reversed(range(2*n,3*n)))]
        for k in (0,n):
            for i in range(n):
                j=(i+1)%n
                faces.append((k+i,k+n+i,k+n+j,k+j))
        g.mesh('stone#'+rng.choice(colors),verts,faces)


def _fire(g,y):
    rng=Random(148)
    b=g.box
    def p(u,d,z):
        return 5.858-d,y+u,z
    b('stone#76614f',p(0,.338,.083),(.677,2.1,.161),.019)
    b('stone#cfbaa0',p(0,.36,.171),(.728,2.142,.061),.014)
    b('black',p(0,.101,.721),(.202,1.522,1.039))
    g.solid(p(0,.249,.819),(.498,1.95,1.638))
    g.solid(p(0,.59,.103),(.225,2.081,.206))
    for a,c,lo,hi in ((-.946,-.593,.2,1.101),(.593,.946,.2,1.101),(-.946,.946,1.101,1.427)):
        b('stone#dbcebb',p((a+c)/2,.212,(lo+hi)/2),(.424,c-a,hi-lo))
        _masonry(g,5.434,y,a,c,lo,hi,rng)
    for s in (-1,1):
        b('iron',p(s*.552,.335,.651),(.283,.092,.903),.012)
        b('black',p(s*.509,.461,.651),(.051,.023,.809),.006)
    for z in (.242,1.052):
        b('iron',p(0,.34,z),(.291,1.112,.092),.009)
        b(GILT,p(0,.486,z),(.006,1.096,.008))
    for u in (-.47,.47):
        b('black',p(u,.481,.523),(.051,.034,.472),.007)
        g.ell('brass',p(u,.482,.775),(.036,.036,.052),n=8,rings=5)
    # Hollow firebox, charred logs, a bed of embers and two-tone flames.
    for j in range(8):
        u=.111*(j-3.5)
        g.rod('iron',p(u,.392,.297),p(u,.475,.416),.009,n=6)
        g.rod(EBONY,p(u,.256,.389),p(u+.039,.432,.336),.051,.043,8)
        g.ell('fire',p(u,.315,.401),(.075,.071,.043),n=8,rings=4)
        h=rng.uniform(.165,.402)
        for k,m in enumerate(('fire','glow')):
            base=.341+.058*k
            s=rng.uniform(-.066,.066)
            g.rod(m,p(u,base,.419),p(u+s*.48,base,.417+h*.36),.044-.009*k,.056-.024*k,8)
            g.rod(m,p(u+s*.48,base,.417+h*.36),p(u+s,base-.032,.417+h*(1-.32*k)),.056-.024*k,.003,8)
    for d,z,h,w,m in ((.535,1.421,.067,1.962,CHERRY),(.564,1.494,.099,2.031,MAHOGANY),
                      (.584,1.562,.049,2.123,'walnut')):
        b(m,p(0,d/2,z),(d,w,h),.011)
    # Bronze sun mirror and paired candlesticks.
    for d,r,m in ((.02,.512,MAHOGANY),(.043,.488,GILT),(.055,.462,EBONY),(.062,.443,'mirror#aba494')):
        g.rod(m,p(0,d,2.212),p(0,d+.016,2.212),r,n=44)
    for i in range(28):
        a=tau*i/28
        g.ell('brass',p(.482*cos(a),.062,2.212+.482*sin(a)),(.01,.013,.013),n=6,rings=4)
    _spray(g,*p(-.682,.281,1.588),1.149,True)
    for i in range(2):
        u=.641+i*.168
        z=1.762+.109*i
        g.rod('brass',p(u,.297,1.586),p(u,.297,1.632),.058,.019)
        g.rod('brass',p(u,.297,1.628),p(u,.297,z),.014,.011)
        g.rod('brass',p(u,.297,z),p(u,.297,z+.054),.021,.044)
        g.rod(PEARL,p(u,.297,z+.05),p(u,.297,z+.278),.022)


def _flower(g,cx,cy,cz,yaw,r):
    """Tiny cabbage rose applique, aligned to the local vertical face."""
    def p(u,v,z):
        return _point((cx,cy,cz),u,v,z,yaw)
    def shape(m,origin,points,k):
        ox,oz=origin
        verts=[p(ox+r*a,k,oz+r*b) for a,b in points]
        g.mesh(m,verts,[tuple(range(len(verts)))])
    for side in (-1,1):
        shape(SAGE,(0,0),[(side*.34,0),(side*1.6,.78),(side*1.22,-.08),
                          (side*.33,-.36)],.0008)
    for i in range(5):
        u,v=.474*cos(tau*i/5)*r,.474*sin(tau*i/5)*r
        ring=[(.46*cos(tau*j/6),.46*sin(tau*j/6)) for j in range(6)]
        shape('linen#bf6a5c' if i%2 else 'linen#e59086',(u,v),ring,.0014+.0002*i)
    shape('linen#a1483e',(0,0),[(.47*cos(tau*j/7),.47*sin(tau*j/7)) for j in range(7)],.0029)
    shape('linen#efc395',(0,0),[(.194*cos(tau*j/6),.194*sin(tau*j/6)) for j in range(6)],.0034)


def _wingchair(g,x,y,yaw,floral):
    m=PEARL if floral else 'leather#b95b36'
    def p(u,v,z):
        return _point((x,y,0),u,v,z,yaw)
    for s in (-1,1):
        for t in (-1,1):
            a,b,_=p(s*.394,t*.349,0)
            _leg(g,a,b,.207,1.15)
    g.box(m,p(0,0,.267),(.995,.93,.213),.073,yaw)
    _cushion(g,m,p(0,.05,.44),(.774,.861,.201),yaw=yaw)
    g.box(m,p(0,-.368,.715),(.932,.221,.852),.104,yaw)
    for s in (-1,1):
        g.box(m,p(s*.431,.05,.465),(.229,.851,.452),.092,yaw)
        g.rod(m,p(s*.436,-.343,.65),p(s*.436,.482,.642),.106,.115,16)
        g.ell(m,p(s*.435,.472,.642),(.116,.048,.113),yaw,n=12,rings=6)
        if floral:
            g.box(m,p(s*.389,-.225,.904),(.149,.293,.418),.071,yaw)
    if floral:
        # Flower clusters and a tucked skirt with pleated bottom edge.
        for i in range(5):
            for j in range(4):
                _flower(g,*p((i-2)*.133+(-1)**j*.019,-.256,.613+j*.131),yaw,.038)
        for j in range(3):
            for i in range(4):
                _flower(g,*p((i-1.5)*.133+(-1)**j*.019,-.256,.678+j*.131),yaw,.022)
        for s in (-1,1):
            for j in range(4):
                _flower(g,*p(s*.546,(j-1.5)*.15,.442),yaw-90*s,.042)
            for j in range(2):
                _flower(g,*p(s*.433,.521,.419+.225*j),yaw,.037)
        for i in range(16):
            u=(i-7.5)*.061
            v=.47+.011*sin(4*i)
            g.box(PEARL,p(u,v,.163),(.065,.024,.197),.005,yaw)
            if i%2:
                _flower(g,*p(u,v+.012,.158),yaw,.029)
    else:
        _cushion(g,'leather#c8693f',p(0,-.208,.81),(.739,.193,.756),yaw=yaw)
        _cushion(g,'linen#8b9183',p(.041,-.038,.629),(.57,.21,.258),lean=10,yaw=yaw-13)
        for s in (-1,1):
            for i in range(7):
                g.ell(GILT,p(s*.428,.479,.325+i*.035),(.009,)*3,n=6,rings=4)
        for i in (-1,0,1):
            g.ell('leather#91442d',p(.19*i,-.105,.928),(.017,.008,.017),yaw,n=8,rings=4)
    g.solid(p(0,0,.457),(.902,.949,.91))


def _bichon(g,x,y,z,yaw,coat):
    """A pair of toy dogs curled up together, with flopped ears and short muzzles."""
    def p(u,v,w):
        return _point((x,y,z),u,v,w,yaw)
    def puff(m,u,v,w,a,b,c,n=9):
        g.ell(m,p(u,v,w),(a,b,c),yaw,n=n,rings=6)
    cloud='linen#fff4e4'
    wool='linen#eadcc7'
    puff(cloud,0,-.027,.141,.15,.239,.117,14)
    if coat:
        puff('linen#cd5940',0,-.018,.156,.167,.206,.132,14)
        puff(PEARL,0,-.085,.279,.04,.046,.014)
    for s in (-1,1):
        puff(cloud,s*.104,-.128,.103,.093,.122,.088)
        puff(wool,s*.085,.096,.104,.052,.089,.071)
        puff(cloud,s*.084,.174,.071,.059,.125,.046)
    for i in range(7):
        puff(cloud,-.124-.082*sin(i*.55),-.146-.087*i/7,.104+i*.029,.042,.045,.042,7)
    puff(cloud,0,.147,.248,.134,.111,.134,14)
    rng=Random(94)
    for i in range(11):
        a=tau*i/11
        puff(cloud,.092*cos(a),.144,.247+.097*sin(a),.049,.071,.048,7)
    for s in (-1,1):
        puff(wool,s*.125,.135,.218,.066,.082,.091)
        for i in range(5):
            puff(wool,s*rng.uniform(.105,.165),rng.uniform(.126,.174),.149+.028*i,.034,.047,.035,7)
        if coat:
            for i in range(4):
                a=.16+.267*i
                g.rod(EBONY,p(s*(.027+a*.031),.251,.267-.01*sin(a*3)),
                      p(s*(.035+a*.031),.25,.267-.01*sin((a+.25)*3)),.003,n=5)
        else:
            puff(EBONY,s*.046,.248,.267,.014,.009,.015)
            puff('ivory',s*.046-.004,.256,.272,.005,.003,.004,6)
        puff(cloud,s*.019,.251,.212,.039,.043,.028)
    puff('black',0,.292,.229,.021,.013,.015)


def _footstool(g,x,y):
    for s in (-1,1):
        for t in (-1,1):
            _leg(g,x+s*.253,y+t*.323,.252)
    g.box('linen#c5b091',(x,y,.281),(.688,.874,.181),.064)
    # Flush checks on the upholstered cushion. Small corner piping sits above.
    w=.054
    h=.054
    for i in range(-5,6):
        for j in range(-7,8):
            m=('linen#f1e8d9','linen#c7b59f','linen#a18b73')[i%2+j%2]
            g.mesh(m,[(x+w*(i+a/2),y+h*(j+b/2),.372)
                      for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)])
    for s in (-1,1):
        g.rod('linen',(x+s*.294,y-.403,.367),(x+s*.294,y+.403,.367),.006,n=6)
        g.rod('linen',(x-.294,y+s*.399,.366),(x+.294,y+s*.399,.366),.006,n=6)
    g.solid((x,y,.184),(.654,.837,.368))


def hearth(g):
    from hearth import _bureau
    y=9.2
    _chandelier(g,3.97,y)
    _fire(g,y)
    g.carpet((3.654,y,.005),(2.841,3.859))
    _wingchair(g,4.12,10.685,146,True)
    _wingchair(g,4.092,7.736,38,False)
    _footstool(g,2.819,8.949)
    _bichon(g,4.391,9.429,.005,73,False)
    _bichon(g,2.802,8.943,.35,38,True)
    _bureau(g,5.57,10.792,1.04,.843,3,90)
    _lamp(g,5.561,10.818,.845)
    _volume(g,5.572,10.511,.844,SAGE,35)
    _bureau(g,5.57,7.59,.963,.795,3,90)
    _spray(g,5.569,7.691,.795,1.079,True)
    for j in range(2):
        _print(g,5.868,7.685,1.573+.49*j,90,.419,.385,3+j)
    _print(g,5.868,10.85,1.986,90,.637,.859,11)
    # Open linen side drapes and two brass tiebacks.
    g.rod('walnut',(1.922,11.714,2.653),(5.171,11.714,2.653),.018)
    for s in (-1,1):
        x=3.545+s*1.413
        g.ell(GILT,(x+s*.212,11.714,2.653),(.047,.035,.035))
        g.rod('brass',(x,11.714,2.653),(x,11.871,2.653),.017)
        verts=[]
        faces=[]
        n=31
        for j in range(13):
            u=j/12
            d=abs(u-.647)**.618
            for i in range(n):
                v=i/(n-1)
                verts.append((x-s*(.674*d+.113)*(v-.492),
                              11.718+(.024+.058*d)*cos(tau*5*v),
                              2.633-u*2.584+.013*sin(15*v)))
                if i and j:
                    k=len(verts)-1
                    faces.append((k-n-1,k-n,k,k-1))
        g.mesh('linen#d0aa96',verts,faces,smooth=True)
        g.rod(GILT,(x,11.717,.892),(x,11.717,.943),.109,n=16)
        for i in range(-2,3):
            dx=i*.113
            g.rod(GILT,(x+dx,11.715,2.674),(x+dx,11.717,2.589),.008,n=6)
    _spray(g,2.339,11.217,0,1.911)
