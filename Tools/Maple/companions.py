"""Maple House window seat, climbing tower, craft desk and dressing gallery."""
from math import cos, pi, sin
from random import Random

from hearth import (CLOUD, DUSK, FERN, GILT, SAND, TERRA, _chair, _cushion, _lamp,
                    _mug, _print, _spray, _volume)


def _dome(g,x,y):
    for z,h,r,s,mat in ((2.838,.018,.114,.114,GILT),(2.716,.122,.017,.017,'iron'),
                         (2.68,.036,.201,.201,GILT),(2.611,.069,.162,.195,'glow'),
                         (2.561,.05,.057,.162,'glow'),(2.54,.021,.03,.054,GILT)):
        g.rod(mat,(x,y,z),(x,y,z+h),r,s,24)


def _basket(g,x,y,z,w,d,h,side=0):
    g.box('wood',(x,y,z+h*.5),(w,d,h),.02)
    for j in range(1,8):
        g.box('oak',(x,y,z+h*j/8),(w+.007,d+.007,.01))
    g.box('oak',(x,y,z+h),(w+.013,d+.013,.023),.009)
    if side:
        g.box('leather',(x+side*w*.515,y,z+h*.68),(.015,.119,.044),.006)
    else:
        g.box('leather',(x,y-d*.515,z+h*.68),(.119,.015,.044),.006)


def _tabby(g,x,y,z):
    """Sleeping marmalade tabby, tail following the rump round to the paws."""
    coat = 'linen#d39854'
    stripe = 'linen#995732'
    pink = 'linen#bb8175'
    def p(a,b,c):
        return x+a,y+b,z+c
    g.ell(coat,p(-.005,-.024,.117),(.191,.228,.129),n=24,rings=13)
    g.ell(CLOUD,p(.028,.023,.082),(.166,.148,.087),n=18,rings=9)
    for i in range(4):
        a = -1.74+i*.39
        g.ell(stripe,p(.117*cos(a),-.024+.144*sin(a),.193),
              (.074,.018,.033),(0,24,a*180/pi),n=12,rings=6)
    for j in (-1,1):
        g.ell(CLOUD,p(.034+.064*j,.177,.047),(.044,.075,.036),j*14,n=12,rings=6)
    # A tapering tail with darker rings and a cream tip.
    pts = []
    for i in range(17):
        a = -.94-i*.232
        pts.append(p(.226*cos(a),-.005+.222*sin(a),.071-.012*sin(i*.29)))
    for i,(start,end) in enumerate(zip(pts,pts[1:])):
        r = .047-i*.00135
        mat = CLOUD if i>=14 else (stripe if i%4==2 else coat)
        g.rod(mat,start,end,r,r-.00135,11)
        g.ell(mat,end,(r-.00135,)*3,n=10,rings=5)
    g.ell(coat,p(.042,.131,.163),(.116,.099,.104),n=24,rings=13)
    for i in (-1,1):
        # Rounded cheeks, triangular ears and inset pink pinnae.
        g.ell(CLOUD,p(.042+i*.024,.218,.144),(.034,.015,.027),n=10,rings=5)
        u = .042+i*.069
        vs = [p(u-.044,.167,.211),p(u+.044,.167,.211),p(u+i*.032,.123,.309),p(u,.082,.214)]
        g.mesh(coat,vs,[(0,2,1),(0,1,3),(0,3,2),(1,2,3)])
        g.mesh(pink,[p(u-.025,.167,.225),p(u+i*.028,.135,.288),p(u+.025,.167,.225)],[(0,1,2)])
        a = p(.042+i*.025,.224,.183)
        b = p(.042+i*.049,.222,.175)
        c = p(.042+i*.071,.207,.188)
        g.rod('iron',a,b,.0035,n=6)
        g.rod('iron',b,c,.0035,n=6)
        for k in (-1,0,1):
            g.rod('ivory',p(.042+i*.044,.224,.149+k*.009),
                  p(.042+i*.132,.239,.145+k*.023),.0015,.0006,5)
        g.ell(stripe,p(.042+i*.023,.175,.246),(.008,.037,.012),(-35,0,0),8,5)
    g.ell(pink,p(.042,.236,.157),(.012,.007,.009),n=8,rings=5)


def _window_seat(g):
    x = 1.948
    g.box('cream',(x,.441,.247),(1.918,.57,.478),.012)
    g.box('oak',(x,.448,.493),(1.954,.627,.041),.008)
    for i in range(3):
        x1 = x+(i-1)*.617
        g.box('ivory',(x1,.732,.257),(.606,.034,.386),.007)
        g.box('cream',(x1,.756,.257),(.535,.022,.311),.005)
        g.ell(GILT,(x1,.784,.365),(.019,.018,.019),n=8,rings=5)
    _cushion(g,SAND,(x,.44,.576),(1.926,.59,.142),roundness=.29)
    _tabby(g,x,.436,.637)
    _spray(g,2.709,.438,.633,.58)
    _spray(g,1.243,.402,.628,.61,True)
    g.solid((x,.44,.316),(1.911,.586,.627))
    # Slatted roman shade, gathered at the lintel.
    g.box('oak',(x,.193,2.471),(1.607,.115,.068),.008)
    for i in range(6):
        g.box(SAND,(x,.199+.007*i,2.419-.048*i),(1.544,.056,.06),.019)
    g.rod('cream',(2.669,.238,2.432),(2.669,.238,1.676),.004)
    g.ell('walnut',(2.669,.238,1.66),(.012,.012,.024),n=8,rings=4)


def _tower(g):
    # A box den with an open arch; actual platforms and sisal wrapped posts above it.
    x,y = .812,2.829
    g.box('oak',(x,y,.059),(.632,.882,.076),.021)
    for side in (-1,1):
        g.box('wood',(x,y+side*.359,.304),(.513,.036,.431),.005)
        g.box('oak',(x+.237,y+side*.275,.304),(.038,.19,.424),.005)
    g.box('wood',(x-.231,y,.302),(.04,.712,.419),.005)
    # Upper spandrel split along the arch profile.
    for i in range(16):
        v = []
        for j in (i,i+1):
            a = pi*(1-j/16)
            u = y+.181*cos(a)
            v.extend([(x+.258,u,.28+.181*sin(a)),(x+.258,u,.513),
                      (x+.218,u,.28+.181*sin(a)),(x+.218,u,.513)])
        g.mesh('oak',v,[(0,4,5,1),(2,3,7,6),(0,2,6,4)])
    _cushion(g,CLOUD,(x,y,.155),(.479,.596,.102))
    for j,(h,v) in enumerate(((.524,0),(.967,.234),(1.352,-.176),(1.784,.13),(2.228,-.197))):
        g.box('oak',(x,y+v,h),(.544,.762,.054),.014)
        if j:
            g.box('wood',(.505,y+v,h-.087),(.063,.528,.147),.012)
        if j==3:
            _cushion(g,CLOUD,(x,y+v,h+.069),(.547,.674,.119),roundness=.352)
            _tabby(g,x+.035,y+.193,h+.119)
        if j<3:
            for k in range(2 if j==0 else 1):
                dx,dy = ((-.126,.159),(.076,-.146))[k]
                a,b = x+dx,y+dy
                z1 = (.967,1.352,1.784,2.228)[j]
                g.rod(SAND,(a,b,h),(a,b,z1),.064,n=16)
                for i in range(1,17):
                    c = h+(z1-h)*i/17
                    g.rod('linen#aa926c',(a,b,c),(a,b,c+.009),.0655,n=10)
    g.rod('cream',(1.026,2.427,1.338),(1.026,2.427,1.069),.004)
    g.ell(TERRA,(1.026,2.427,1.005),(.062,.062,.063))
    _spray(g,.82,2.582,2.256,.782)
    g.solid((.801,y,.899),(.546,.962,1.773))
    _print(g,.472,1.74,1.947,-90,.478,.639,33)
    _print(g,.472,1.74,1.389,-90,.287,.376,83)


def _desk(g):
    x,y = 2.906,2.458
    for i in (-1,1):
        for j in (-1,1):
            g.box('cream',(x+i*.214,y+j*.829,.396),(.065,.065,.762),.007)
        g.box('cream',(x,y+i*.829,.69),(.481,.051,.164),.007)
    g.box('cream',(x,y,.714),(.49,1.608,.094),.006)
    g.box('oak',(x,y,.787),(.581,1.928,.063),.011)
    g.solid((x,y,.427),(.562,1.86,.807))
    # Compact chair, front toward desk.
    for i in (-1,1):
        for j in (-1,1):
            g.box('wood',(2.272+i*.176,2.347+j*.174,.233),(.035,.035,.438),.004)
        g.box('wood',(2.09,2.347+i*.172,.699),(.036,.039,.541),.004)
    g.box('wood',(2.253,2.347,.449),(.414,.433,.045),.009)
    _cushion(g,FERN,(2.259,2.347,.504),(.423,.429,.097))
    g.box('oak',(2.087,2.347,.891),(.047,.429,.147),.009)
    for i in range(4):
        g.box('oak',(2.089,2.222+i*.084,.637),(.028,.031,.383),.004)
    g.solid((2.241,2.347,.385),(.372,.417,.77))
    _lamp(g,2.922,2.92,.818)
    _volume(g,2.83,1.706,.82,'rust',10)
    _volume(g,2.844,1.703,.861,'olive',18)
    _mug(g,2.735,2.608,.82)
    _spray(g,3.013,3.282,.82,.685)
    g.box('olive',(2.856,2.29,.823),(.392,.491,.007),rot=-5)
    g.box('ivory',(2.837,2.284,.83),(.276,.224,.005),rot=14)
    g.rod('stone',(2.949,1.991,.818),(2.949,1.991,.944),.047,.054,14)
    for j in range(10):
        a = j*2.4
        p = (2.949+.079*cos(a),1.991+.079*sin(a),1.014+.053*cos(4*a))
        g.rod(('oak',GILT,'olive','rust','iron')[j%5],(2.949,1.991,.835),p,.007,n=6)
        g.rod('oak',p,(p[0],p[1],p[2]+.014),.007,.001,6)
    # Pinned samples and shelf of books and spools.
    g.box('oak',(3.211,2.398,1.549),(.037,1.298,.875),.008)
    g.box('leather',(3.186,2.398,1.549),(.021,1.237,.802),.007)
    r = Random(231)
    for j in range(3):
        for i in range(5):
            h = 1.304+.239*j+r.uniform(-.032,.032)
            y1 = 1.948+i*.222+r.uniform(-.02,.02)
            rot = (r.uniform(-16,16),0,0)
            g.box('ivory',(3.17,y1,h),(.006,.156,.197),rot=rot)
            g.box(r.choice((FERN,TERRA,DUSK,'sage','oak')),(3.164,y1,h),(.004,.118,.137),rot=rot)
            g.ell('rust',(3.157,y1,h+.071),(.008,.009,.009),n=6,rings=4)
    g.box('oak',(3.053,2.428,2.152),(.339,1.855,.045),.006)
    for i in range(16):
        c = 1.726+i*.039
        h = r.uniform(.174,.274)
        g.box(r.choice((FERN,DUSK,TERRA,'oak','sage','ivory')),(3.047,c,2.175+h/2),(.165,.036,h))
        g.box(GILT,(2.962,c,2.233),(.004,.03,.008))
    _spray(g,2.979,3.006,2.178,.88)
    _basket(g,3.018,2.631,2.18,.259,.38,.181,-1)


def pets(g):
    _dome(g,1.91,2.35)
    _window_seat(g)
    _lamp(g,.781,.558,0,True)
    _chair(g,1.085,1.369,-24)
    g.carpet((1.865,2.98,0),(2.246,2.992))
    _tower(g)
    _desk(g)
    # Plush round bed shell with a soft insert.
    x,y = 1.175,3.905
    g.rod(DUSK,(x,y,.018),(x,y,.132),.398,.428,28)
    _cushion(g,SAND,(x,y,.149),(.686,.667,.105),roundness=.673)
    for i in range(24):
        a,b = i*pi/12,(i+1)*pi/12
        g.rod(DUSK,(x+.375*cos(a),y+.375*sin(a),.186),
              (x+.375*cos(b),y+.375*sin(b),.186),.084,n=10)
    _basket(g,.777,4.638,.021,.404,.501,.324,1)
    for i in range(6):
        g.ell((FERN,TERRA,'cream')[i%3],(.811+.079*sin(i),4.63+.123*cos(i),.336),(.088,)*3,n=9,rings=6)
    for x,y,r,mat in ((1.775,3.246,.065,'sage'),(2.207,3.506,.057,'rust'),(1.575,2.781,.042,'brass')):
        g.ell(mat,(x,y,r+.016),(r,)*3)
    _spray(g,2.891,3.886,0,1.282)


_CLOTH = (CLOUD,SAND,'linen#b49980',FERN,'linen#383b3e',DUSK,'linen#8a6e5b','linen#6f8388')


def _garment(g,x,y,z,mat,length,r):
    # Brass hook and triangular hanger, shoulders falling onto fluted fabric.
    for j in range(6):
        a,b = pi*j/6,pi*(j+1)/6
        g.rod(GILT,(x+.043*cos(a),y,z+.043*sin(a)),(x+.043*cos(b),y,z+.043*sin(b)),.005,n=5)
    g.rod(GILT,(x+.043,y,z),(x,y,z-.089),.005,n=5)
    for i in (-1,1):
        g.rod('oak',(x,y,z-.089),(x+i*.182,y,z-.174),.013,n=6)
    g.rod('oak',(x-.18,y,z-.174),(x+.18,y,z-.174),.008,n=6)
    verts,faces = [],[]
    n = 16
    phase = r.uniform(0,2*pi)
    lean = r.uniform(-.022,.022)
    for j,(u,d,h) in enumerate(((.069,.024,.086),(.171,.044,.132),(.206,.039,.165),
                                (.19,.043,.256),(.173,.033,.422),(.17,.038,length*.756),(.192,.039,length))):
        for i in range(n):
            a = 2*pi*i/n
            k = 1+.096*sin(phase+7*a+j*.22)
            verts.append((x+u*cos(a)*k+lean*h,y+d*sin(a)*k,z-h+.01*sin(3*a+phase)))
            if j:
                v = j*n+i
                w = j*n+(i+1)%n
                faces.append((v,w,w-n,v-n))
    faces += [tuple(range(n)),tuple(reversed(range(len(verts)-n,len(verts))))]
    g.mesh(mat,verts,faces,smooth=True)
    for s in (-1,1):
        g.rod(mat,(x+s*.163,y,z-.161),(x+s*.186+lean*length,y,z-length*.77),.047,.031,9)


def _shoes(g,x,y,z,s,mat):
    for side in (-1,1):
        v = y+.055*side
        g.ell('iron',(x,v,z+.024),(.144,.051,.018),n=8,rings=5)
        g.ell(mat,(x+s*.019,v,z+.056),(.122,.049,.048),n=9,rings=5)
        g.ell(mat,(x-s*.072,v,z+.084),(.064,.053,.071),n=9,rings=5)
        g.ell('walnut',(x-s*.068,v,z+.137),(.046,.039,.021),n=8,rings=4)


def _wardrobe(g,x,s):
    # Two bays on each side, with a standing aisle over 1.2 m wide.
    r = Random(811+s)
    g.box('cream',(x,2.552,.067),(.465,4.14,.13))
    g.box('ivory',(x,2.552,2.604),(.507,4.172,.093),.009)
    g.solid((x,2.552,1.316),(.49,4.14,2.632))
    for y in (.495,2.548,4.599):
        g.box('cream',(x,y,1.317),(.47,.041,2.552),.005)
        g.box('ivory',(x+.224*s,y,1.322),(.048,.077,2.592),.005)
    for y,top in ((1.521,True),(3.574,False)):
        for z in ((.156,1.197,2.229) if top else (.156,.413,2.229)):
            g.box('ivory',(x,y,z),(.478,2.011,.047),.004)
        for i in range(4):
            _basket(g,x,y+(i-1.5)*.464,2.258,.403,.419,.233,s)
        for z in ((1.079,2.095) if top else (2.095,)):
            g.rod(GILT,(x,y-1.018,z),(x,y+1.018,z),.019,n=12)
            count = 12 if top else 14
            for i in range(count):
                u = y-.917+(i+.5)*1.834/count+r.uniform(-.015,.015)
                length = r.uniform(.618,.81) if top else r.uniform(.917,1.45)
                _garment(g,x,u,z,r.choice(_CLOTH),length,r)
        if not top:
            for i in range(7):
                _shoes(g,x,y+(i-3)*.268,.18,s,r.choice(('leather','cream','walnut','olive')))
            for i in range(2):
                _shoes(g,x,y+(i-2)*.314,.441,s,'ivory')
    # The end visible from the doorway holds a canvas tote.
    if s==1:
        g.rod(GILT,(x,.463,1.817),(x,.376,1.817),.009)
        g.ell(GILT,(x,.367,1.817),(.021,)*3,n=8,rings=5)
        for i in (-1,1):
            g.rod(CLOUD,(x,.388,1.817),(x+i*.117,.37,1.5),.011,n=7)
        g.box(SAND,(x,.363,1.332),(.348,.098,.378),.032)
        g.box(CLOUD,(x,.356,1.502),(.349,.111,.039),.009)
        g.box('leather',(x,.308,1.376),(.108,.018,.048),.004)
    else:
        g.box(GILT,(x,.458,1.396),(.388,.029,1.872),.013)
        g.box('mirror',(x,.438,1.396),(.351,.016,1.828),.007)


def closet(g):
    x = 1.165
    _dome(g,x,2.45)
    g.carpet((x,2.459,0),(.936,3.883))
    _wardrobe(g,.262,1)
    _wardrobe(g,2.068,-1)
    # Rear drawers, vanity tray, linen stacks and baskets.
    g.box('cream',(x,4.887,.413),(1.309,.456,.811),.009)
    g.solid((x,4.9,1.341),(1.302,.431,2.643))
    g.box('oak',(x,4.871,.844),(1.352,.509,.052),.008)
    for i in (-1,1):
        for j in range(3):
            u = x+i*.321
            h = .186+j*.247
            g.box('ivory',(u,4.637,h),(.627,.044,.231),.007)
            g.box('cream',(u,4.611,h),(.554,.017,.172),.005)
            for a in (-1,1):
                g.rod(GILT,(u+a*.069,4.611,h),(u+a*.069,4.569,h),.009,n=7)
            g.rod(GILT,(u-.076,4.569,h),(u+.076,4.569,h),.012,n=9)
    for j in range(5):
        g.box('cream',(x,4.914,1.392+.31*j),(1.342,.392,.036),.004)
    g.rod('glow',(.611,4.767,1.363),(1.713,4.767,1.363),.013)
    r = Random(738)
    for i in (-1,0,1):
        u = x+i*.418
        _basket(g,u,4.91,2.343,.377,.34,.213)
        for j in range(3):
            for k in range(3 if (i+j)%2 else 2):
                g.box(r.choice(_CLOTH),(u+r.uniform(-.014,.014),4.922,1.452+.31*j+.078*k),
                      (.364,.316,.081),.034,r.uniform(-3,3))
    _spray(g,.76,4.851,.872,.682)
    _print(g,1.574,5.099,1.063,180,.256,.328,47)
    g.box('walnut',(1.158,4.781,.896),(.418,.217,.046),.008)
    for i,mat in enumerate(('olive',GILT,'ivory','leather')):
        u = 1.019+i*.092
        h = 1.007+.062*cos(i*1.4)
        g.rod(mat,(u,4.781,.921),(u,4.781,h),.037,n=12)
        g.rod('brass',(u,4.781,h),(u,4.781,h+.045),.018,n=10)
    g.rod('walnut',(1.498,4.064,.021),(1.498,4.064,.103),.223,n=24)
    g.rod(DUSK,(1.498,4.064,.078),(1.498,4.064,.444),.249,.244,28)
    g.ell(SAND,(1.498,4.064,.451),(.246,.246,.064),n=22,rings=8)
    g.solid((1.498,4.064,.235),(.383,.383,.46))
