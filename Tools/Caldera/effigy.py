"""The Astral Regent, basin-local centimetres. North (+Y) is the face of the statue.

The offering hand bears the fractured celestial body. The other hand is raised
in a gesture echoed in the twin spires of the hollow crown. The entry court and
its collision are authored separately. All named parts share a single mesh.
"""
from math import cos, sin, tau, pi, radians
from station_geometry import add, mul, sub, unit, cross, dot
from sanctum import arc
from warden import sweep, pod

GROUP = "AstralRegent"
GOLD = "brass"
IVORY = "ceramic"
STONE = "basalt"
NIGHT = "eclipse"
BLUE = "fault_cyan"
FIRE = "fault_amber"


def oval(s, mat, p, size, n=20):
    pod(s,GROUP,mat,p,size,n)


def flute(s, mat, points, radii, n=12, axis=(1,0,0)):
    sweep(s,GROUP,mat,points,radii,n,axis)


def turn(s, mat, rows, n=32, phase=0):
    """Horizontal ring courses (height, halfwidth, halfdepth, centre Y)."""
    vertices, faces = [],[]
    for k,(z,w,d,y) in enumerate(rows):
        for i in range(n):
            a = tau*(i+phase)/n
            vertices.append((w*sin(a), y-d*cos(a),z))
            if k:
                p,q = (k-1)*n+i,(k-1)*n+(i+1)%n
                faces.append((p,q,q+n,p+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(vertices)-n,len(vertices)))))
    s.prism(GROUP,mat,vertices,faces)


def relief(s, mat, outline, y, depth, peak=0, back=False):
    """A closed, raised casting with a folded ridge and stone side returns.
    The input profile is a convex polygon in the frontal X/Z plane.
    """
    pts = list(outline)
    area = sum(x*w-u*z for (x,z),(u,w) in zip(pts,pts[1:]+pts[:1]))
    if (area>0) != back:
        pts.reverse()
    n = len(pts)
    sign = -1 if back else 1
    verts = [(x,y+sign*t,z) for t in (0,-depth) for x,z in pts]
    faces = [tuple(reversed(range(n,2*n)))]
    for i in range(n):
        j = (i+1)%n
        faces.append((i,i+n,j+n,j))
    if peak:
        verts.append((sum(x for x,z in pts)/n,y+sign*peak,sum(z for x,z in pts)/n))
        faces.extend((i,(i+1)%n,2*n) for i in range(n))
    else:
        faces.append(tuple(range(n)))
    s.prism(GROUP,mat,verts,faces)


def bezel(s, centre, radius, depth, light, back=False):
    """Recessed gauge, cast bezel, floating accent. Axis is the meridian."""
    x,y,z = centre
    d = -1 if back else 1
    for mat,r,h in ((NIGHT,1,.41),(GOLD,.86,.61),("dark",.73,.63),(light,.24,.71)):
        s.cyl(GROUP,mat,(x,y-d*depth*.5,z),(x,y+d*depth*h,z),r*radius,24)
    arc(s,GROUP,GOLD,(x,y+d*depth*.71,z),radius*.41,radius*.46,depth*.23,count=24)


def raiment(s):
    # The foot is a bundle of freestanding buttresses. Massive faces read from
    # the roads. Near the player, recessed joints separate the actual castings.
    turn(s,STONE,[(0,1176,1176,0),(88,1176,1176,0),(128,1120,1120,0),
                  (245,1110,1110,0),(315,1035,1035,0)],48)
    for z,r,h,mat in ((63,1178,14,GOLD),(89,1168,7,"dark"),(155,1123,39,"dark"),
                       (203,1117,8,GOLD),(248,1104,23,GOLD)):
        arc(s,GROUP,mat,(0,0,z),r-52,r,h,count=96,floor=True)
    # A fluted hem narrows to the waist. Each pleat has an independent bevel,
    # broken fillet and deep negative return. Concentrate detail at eye level.
    levels = [(245,1055,0),(361,1040,0),(729,986,.015),(1260,910,.039),
              (2000,845,.082),(2950,761,.1),(4050,622,.115),(5020,551,.095),
              (5650,532,.038),(6040,651,0)]
    turn(s,NIGHT,[(z,r*.93,r*.93,0) for z,r,_ in levels],48)
    def drape(i,j,t,rise,angle):
        z,r,twist = levels[j]
        h,v,offset = levels[j+1]
        a = (i+angle)*tau/16+twist+t*(offset-twist)
        width = r+(v-r)*t+rise
        return width*sin(a),width*cos(a),z+(h-z)*t
    def panel(i,j,mat,q,w,u,v,b,h):
        # The angle parameter runs clockwise, hence (up, across) faces forward.
        verts = [drape(i,j,t,r,a) for d in (0,-54)
                 for t,a,r in ((u,q,b+d),(v,q,b+d),(v,w,h+d),(u,w,h+d))]
        faces = [(0,1,2,3),(7,6,5,4)]+[(k,k+4,(k+1)%4+4,(k+1)%4) for k in range(4)]
        s.prism(GROUP,mat,verts,faces)
    for i in range(16):
        for j in range(len(levels)-1):
            main = IVORY if i in (0,1,7,8,9,15) else STONE if i%2 else "dark"
            # Every second bay is narrower. The crease rhythm continues around
            # the back, where the western approach sees the silhouette first.
            facets = ((-.48,-.29,-53,21,STONE),(-.29,-.091,21,71,main),
                      (-.091,.091,71,71,main),(.091,.29,71,21,main),
                      (.29,.48,21,-53,"dark"))
            for q,w,b,h,mat in facets:
                panel(i,j,mat,q,w,.008,.992,b,h)
            if i%2==0:
                panel(i,j,GOLD,-.035,.035,.01,.99,79,79)
            if j in (0,1,2):
                for f in (-.185,.185):
                    panel(i,j,GOLD,f-.033,f+.033,.033,.082,61,61)
            if i%4==0 and j in (1,2,5,6):
                panel(i,j,BLUE,-.013,.013,.21,.76,83,83)
        a = i*tau/16
        def radial(r,z):
            return r*sin(a),r*cos(a),z
        s.cyl(GROUP,"dark",radial(1085,166),radial(1138,166),32,12)
        s.cyl(GROUP,GOLD,radial(1134,166),radial(1148,166),23,12)
        s.cyl(GROUP,NIGHT,radial(1145,166),radial(1152,166),12,6)
        for d in (-1,1):
            b = a+d*.102
            s.cyl(GROUP,GOLD,(1110*sin(b),1110*cos(b),165),
                  (1135*sin(b),1135*cos(b),165),10,8)
    # The central stole hangs above the pleats. Its spine is keyed stone,
    # clipped at the tip, with a field of dark enamel on both faces.
    for sign in (-1,1):
        for mat,w,d in ((GOLD,320,0),(NIGHT,286,23)):
            relief(s,mat,[(-w,5600),(w,5600),(w*.71,3730),(0,2950),(-w*.71,3730)],
                   sign*(893+d),268,34,sign<0)
        for k in range(4):
            h = 3520+420*k
            relief(s,GOLD,[(-115,h+225),(0,h+360),(115,h+225),(0,h)],
                   sign*974,53,19,sign<0)
            relief(s,BLUE if k==1 else "dark",[(-65,h+208),(0,h+294),(65,h+208),(0,h+39)],
                   sign*1000,36,13,sign<0)
        for d in (-1,1):
            flute(s,"dark",[(d*447,sign*322,5710),(d*496,sign*556,4900),
                              (d*526,sign*636,3940),(d*519,sign*721,3310),
                              (d*446,sign*811,2590),(d*320,sign*929,1900)],
                  [(234,120),(183,106),(131,100),(102,71),(50,47),(8,8)],12)
            flute(s,GOLD,[(d*451,sign*439,5640),(d*493,sign*654,4900),
                          (d*518,sign*727,3940),(d*517,sign*783,3310),
                          (d*446,sign*845,2590),(d*320,sign*931,1902)],
                  [22,23,20,17,14,4],8)


def mantle(s):
    # Narrow pelvis, arc of the ribs and the weight of the segmented collar.
    turn(s,NIGHT,[(5270,613,562,0),(5730,748,572,0),(6130,689,501,0),
                 (6740,735,556,0),(7380,984,623,21),(7810,1255,676,42),
                 (8160,1336,609,0),(8500,1100,522,-55),(8710,463,408,-7),
                 (9390,327,317,76)],32)
    for z,w,d,h,mat in ((5410,756,627,226,STONE),(5480,772,648,43,GOLD),
                       (5650,800,651,227,"dark"),(5752,794,665,42,GOLD),
                       (5890,749,575,168,GOLD),(5920,759,588,44,NIGHT),
                       (8650,672,544,175,"dark"),(8770,598,502,70,GOLD),
                       (8920,414,398,235,STONE)):
        turn(s,mat,[(z-h/2,w*.97,d*.97,0),(z-h*.34,w,d,0),
                    (z+h*.34,w,d,0),(z+h/2,w*.97,d*.97,0)],24)
    for side in (-1,1):
        back = side<0
        for d in (-1,1):
            for i in range(4):
                z = 5970+i*373
                w = 709+i*106
                y = 538+i*58
                plate = [(d*73,z+99),(d*(w-88),z+205),(d*w,z+607),
                         (d*275,z+485),(d*44,z+263)]
                relief(s,STONE if i%2==0 else "dark",plate,side*y,399,113,back)
                relief(s,GOLD,[plate[0],plate[1],(d*(w-95),z+240),(d*75,z+133)],
                       side*(y+14),81,13,back)
            # Ivory mantle breaks around a dark central clasp. Shallow raised
            # channels lead the eye from the shoulders to the captive star.
            relief(s,IVORY,[(d*88,7460),(d*460,7240),(d*1030,7560),(d*1480,8470),
                         (d*676,8270),(d*197,8030)],side*685,579,221,back)
            flute(s,GOLD,[(d*93,side*704,7440),(d*440,side*719,7245),
                         (d*1004,side*711,7572),(d*1472,side*707,8462)],
                        [22,37,44,16],10)
            flute(s,GOLD,[(d*94,side*713,8005),(d*549,side*819,8079),
                         (d*975,side*778,8266),(d*1467,side*713,8505)],
                        [57,48,32,8],10)
            for i in range(3):
                x = 569+i*145
                flute(s,"dark",[(d*(x-98),side*(867-i*26),7650+i*82),
                              (d*x,side*(889-i*29),7790+i*88),
                              (d*(x+174),side*(842-i*32),8115+i*104)],
                      [13,24,7],8)
        bezel(s,(0,side*768,7744),349,183,BLUE,back)
        bezel(s,(0,side*735,5598),221,161,FIRE,back)
        for i in range(3):
            size = 136-i*17
            z = 6373+i*382
            relief(s,GOLD,[(-size,z),(0,z-294),(size,z),(0,z+166)],side*(682+i*35),175,30,back)
        for i in range(8):
            a = tau*i/8
            x,z = 410*sin(a),7744+410*cos(a)
            needle = [(x+v*sin(a)+u*cos(a),z+v*cos(a)-u*sin(a))
                      for u,v in ((-42,-81),(0,160),(42,-81))]
            relief(s,GOLD,needle,side*902,125,24,back)
    for d in (-1,1):
        # Floating pauldrons are clamped over a black shoulder bearing.
        oval(s,"dark",(d*1390,-21,8050),(607,659,708),24)
        for i in range(3):
            x = 1120+i*248
            z = 7980-i*234
            profile = [(d*(x-180),z+133),(d*(x+21),z+670),(d*(x+594),z+1230),
                       (d*(x+458),z+346),(d*(x+176),z-190)]
            relief(s,STONE if i==1 else IVORY,profile,447-57*i,951-51*i,156)
            flute(s,GOLD,[(d*(x+169),494-57*i,z-194),
                          (d*(x+462),475-57*i,z+352),(d*(x+594),457-57*i,z+1222)],
                  [37,29,5],9)
        bezel(s,(d*1450,553,8160),172,172,FIRE)


def mask(s):
    # The head is a hollow mask in front of an obsidian cranium. Each cheek
    # returns past the ear, giving the mask a profile from the two side roads.
    turn(s,NIGHT,[(8730,219,292,185),(9160,417,474,130),
                  (9620,529,559,97),(10060,538,499,59),(10422,426,435,-13),
                  (10618,302,307,-64),(10701,120,160,-92)],26)
    for d in (-1,1):
        relief(s,IVORY,[(d*27,8802),(d*196,8890),(d*430,9248),
                     (d*473,9637),(d*98,9491)],620,392,139)
        relief(s,GOLD,[(d*90,9459),(d*462,9572),(d*485,9628),
                      (d*87,9512)],693,114,12)
        relief(s,NIGHT,[(d*56,9507),(d*488,9610),(d*506,9952),
                      (d*77,9800)],680,236,48)
        relief(s,BLUE,[(d*92,9627),(d*457,9761),(d*237,9627),
                      (d*114,9604)],742,94,12)
        relief(s,IVORY,[(d*17,9791),(d*451,9820),(d*594,10156),
                     (d*397,10422),(d*22,10326)],631,502,128)
        relief(s,GOLD,[(d*18,9703),(d*492,9790),(d*591,10008),
                      (d*124,9865)],760,205,60)
        # Cheek fins, suspension pins and stepped crescent ear-pieces.
        relief(s,STONE,[(d*286,8910),(d*704,9349),(d*746,10251),
                       (d*491,9981)],347,656,156)
        relief(s,GOLD,[(d*440,8980),(d*686,9412),(d*729,10193),
                        (d*567,9617)],477,194,41)
        bezel(s,(d*621,544,9590),112,107,FIRE)
        s.cyl(GROUP,GOLD,(d*649,336,9420),(d*737,336,8575),19,9)
        relief(s,IVORY,[(d*738,8200),(d*805,8690),(d*715,8950),
                         (d*639,8662)],372,71,55)
        # A long slotted crown. Paired ribs meet only at their spear points.
        for j in range(3):
            x = 191+j*213
            tip = 12500-j*609
            mid = 10986-j*193
            outer = 391+j*361
            for y,material in ((178-j*174,IVORY),(-266-j*102,"dark")):
                flute(s,material,[(d*x,y,10057),(d*(x+78),y-42,10402),
                                  (d*outer,y-79,mid),(d*(outer+66),y-59,tip-509),
                                  (d*(outer+48),y,tip)],
                      [(147,143),(141,127),(97,111),(54,74),(6,11)],8)
                flute(s,GOLD,[(d*(x+122),y+91,10072),(d*(outer+104),y+39,mid),
                             (d*(outer+204),y+65,tip-476),(d*(outer+48),y,tip)],
                      [62,39,26,6],8)
            flute(s,GOLD,[(d*x,384-j*173,10152),(d*outer,246-j*154,mid),
                          (d*(outer+59),198-j*147,tip-496),(d*(outer+48),75,tip)],
                          [47,32,19,4],8)
        # A second enamel frame encloses the void around the brow stone.
        flute(s,GOLD,[(d*65,690,10091),(d*371,619,10505),(d*355,601,10992),
                      (d*78,564,11482)],[79,45,38,10])
        flute(s,"dark",[(d*33,-423,9210),(d*284,-529,9623),(d*326,-476,10205),
                         (d*84,-311,10684)],[113,119,104,43])
    relief(s,STONE,[(-94,9817),(0,8745),(94,9817),(0,10442)],764,244,126)
    relief(s,GOLD,[(-63,9812),(0,8910),(63,9812),(0,10297)],864,141,63)
    relief(s,NIGHT,[(-160,10629),(0,10247),(160,10629),(0,11146)],646,313,151)
    relief(s,BLUE,[(-44,10629),(0,10425),(44,10629),(0,10858)],788,172,31)
    bezel(s,(0,-533,9667),296,147,FIRE,True)


def cuff(s, a, b, radius):
    w = unit(sub(b,a))
    for f,span,r,material in ((0,159,1.08,"dark"),(126,176,.96,IVORY),
                              (246,72,1.03,GOLD),(304,96,.93,NIGHT),
                              (341,41,.99,GOLD),(379,38,.96,IVORY)):
        s.cyl(GROUP,material,add(a,mul(w,f-span/2)),add(a,mul(w,f+span/2)),r*radius,24)


def embrace(s):
    # Two distinct gestures. The subject's left palm is horizontal, with the
    # thumb towards the chest and the fingers cupped around the broken body.
    flute(s,STONE,[(1380,0,8090),(1570,89,7610),(1750,234,7010),(1920,442,6566)],
          [437,394,319,279],20)
    oval(s,NIGHT,(1922,414,6555),(327,334,337))
    flute(s,"dark",[(1883,428,6520),(2088,766,6620),(2331,988,6946),
                   (2458,1249,7392),(2510,1408,7561)],
          [252,395,349,224,206],20)
    cuff(s,(2359,1031,7046),(2510,1408,7561),291)
    oval(s,IVORY,(2491,1627,7631),(374,422,157),24)
    for d in (-1,1):
        flute(s,GOLD,[(1910+216*d,544,6352),(2074+308*d,901,6527),
                     (2319+219*d,1160,6854),(2407+178*d,1395,7330)],
              [47,32,32,35],9)
    for i in range(4):
        x = 2506+(i-1.5)*163
        t = i-1.5
        l = (523,629,611,497)[i]
        finger = [(x,1780,7633),(x+18*t,1947,7636),
                  (x+53*t,1939+l*.47,7726),(x+68*t,1939+l*.7,7891),
                  (x+62*t,1939+l*.83,8031),(x+59*t,1939+l*.81,8061)]
        flute(s,IVORY,finger,[96,94,77,63,46,16],12)
        s.cyl(GROUP,GOLD,add(finger[1],(0,51,14)),add(finger[1],(0,88,26)),92,12)
    flute(s,IVORY,[(2325,1544,7610),(2158,1576,7667),(2034,1690,7751),
                  (1970,1802,7890),(1965,1840,7979),(1968,1841,8005)],
          [133,129,114,89,47,19],12)
    # Opposite forearm crosses the chest. Emphasise the gesture with two long
    # raised digits, a folded pair and a dark recess between thumb and finger.
    flute(s,STONE,[(-1370,0,8090),(-1538,110,7537),(-1662,254,6932),
                   (-1631,495,6415),(-1495,659,6155)],
          [439,444,361,305,282],20)
    oval(s,NIGHT,(-1483,662,6152),(355,370,348))
    flute(s,"dark",[(-1521,641,6128),(-1303,895,6152),(-953,1213,6431),
                    (-677,1327,6774),(-653,1351,7054)],
           [269,347,314,230,167],20)
    cuff(s,(-844,1288,6519),(-653,1351,7054),264)
    oval(s,IVORY,(-654,1391,7279),(318,159,392),24)
    for i,x in enumerate((-860,-727,-579,-442)):
        if i<2:
            l = 8399 if i else 8270
            path = [(x,1390,7414),(x-25,1400,7652),(x-40,1367,7952),
                    (x-49,1328,l-168),(x-43,1293,l-30),(x-42,1284,l)]
        else:
            path = [(x,1385,7422),(x,1440,7625),(x,1565,7638),
                    (x,1665,7513),(x,1667,7357),(x,1655,7316)]
        flute(s,IVORY,path,[84,82,72,68,46,18],12)
        if i<2:
            s.cyl(GROUP,GOLD,(x-27,1397,7674),(x-30,1391,7721),89,12)
    flute(s,IVORY,[(-474,1398,7113),(-312,1471,7167),(-277,1602,7300),
                  (-341,1682,7386),(-387,1691,7397)], [119,116,95,74,26],12)
    # Mantle strips fall from the elbows, with opposed metal returns.
    for d,z in ((1,6540),(-1,6240)):
        for i in range(3):
            x = (1820 if d>0 else 1510) + i*67
            chain = [(d*x,161-i*104,z+326),(d*(x+73),38-i*123,z-287),
                     (d*(x-76),-93-i*141,z-973-i*101),(d*(x-356),-267-i*164,z-1717-i*154),
                     (d*(x-711),-335-i*181,z-2363-i*338)]
            flute(s,IVORY if i==0 else STONE,chain,
                  [(169,97),(203,142),(138,103),(93,58),(8,7)],10)
            flute(s,GOLD,[(x+d*w,y+22,z) for (x,y,z),w in zip(chain,(164,196,131,84,5))],
                  [21,24,19,16,6],7)


def sphere(s):
    # Each displaced crust plate has a curved exterior, inner surface and
    # exposed edge faces. Pale light escapes from the fault lines.
    hub = (2477,1787,8889)
    oval(s,NIGHT,hub,(609,609,609),32)
    oval(s,BLUE,hub,(627,627,627),28)
    def vector(longitude,latitude):
        return sin(longitude)*cos(latitude),cos(longitude)*cos(latitude),sin(latitude)

    for j in range(4):
        sectors = (5,8,7,5)[j]
        for k in range(sectors):
            # One large missing piece reveals a secondary, darker shell.
            low = -pi/2+j*pi/4+.018
            high = low+pi/4-.037
            a = tau*(k-.5+j*.29)/sectors+.013
            b = a+tau/sectors-.033
            offset = 186 if (j,k) in ((1,2),(3,4)) else 92 if (j,k) in ((2,0),(2,6)) else 0
            center = add(hub,mul(vector((a+b)*.5,(low+high)*.5),offset))
            verts,faces = [],[]
            for side,r in enumerate((758,654)):
                for t in range(6):
                    for u in range(7):
                        lat = low+(high-low)*t/5
                        lon = a+(b-a)*u/6+.19*sin(3*lat)+.36*lat
                        verts.append(add(center,mul(vector(lon,lat),r)))
                        if u and t:
                            p = len(verts)-1
                            face = (p,p-7,p-8,p-1)
                            faces.append(face if side==0 else face[::-1])
            for seq in (list(range(7)),list(range(6,42,7)),
                        list(range(41,34,-1)),list(range(35,-1,-7))):
                for i,h in zip(seq,seq[1:]):
                    faces.append((i,h,h+42,i+42))
            s.prism(GROUP,"jade" if (k+j)%4 else NIGHT,verts,faces)
    # Tilted orbital measuring scale and a small occluding satellite.
    for r,t,mat in ((956,26,GOLD),(1013,8,IVORY)):
        curve = [add(hub,(r*cos(a),r*sin(a)*.89,r*sin(a)*.37+r*cos(a)*.32))
                 for a in (i*tau/56 for i in range(57))]
        flute(s,mat,curve,[t]*57,8,(0,0,1))
    oval(s,GOLD,add(hub,(976,-90,242)),(94,94,94),16)


def starwheel(s):
    # Eclipse calendar viewed from either road. An open gap above the mask
    # preserves the forked crown, torn courses leave the bright rail visible.
    center = (0,-1325,8320)
    def ring(r,w,h,mat,start=0,end=360,n=128,y=0):
        arc(s,GROUP,mat,add(center,(0,y,0)),r,r+w,h,start,end-start,n)
    for r,w,h,mat in ((3050,37,67,GOLD),(3173,136,135,"dark"),(3317,43,117,GOLD),
                      (3394,21,51,BLUE),(3438,54,112,GOLD)):
        ring(r,w,h,mat,105,435)
    def on(r,a,y=0):
        return r*cos(radians(a)),center[1]+y,center[2]+r*sin(radians(a))
    for j in range(22):
        a = 105+j*15
        if j in (2,7,17,18):
            ring(3180,98,173,"rust",a+.56,a+4,3)
            continue
        ring(3110,340,122,STONE,a+.28,a+14.72,7)
        ring(3155,230,174,IVORY,a+.66,a+14.34,7)
        ring(3184,17,195,GOLD,a+.86,a+14.14,7)
        ring(3343,13,195,GOLD,a+.86,a+14.14,7)
        for t in (a+.88,a+7.5):
            ring(3080,420,201,GOLD,t-.23,t+.23,2)
        for side in (-1,1):
            for i in (0,1,2,3,4):
                t = a+3+i*2.25
                flute(s,"dark",[on(3219,t,side*92),on(3291+33*(i%2),t,side*92)],
                      [13,13],6)
    for j in range(12):
        a = 105+j*30
        def piece(mat,coords,y,depth,peak):
            relief(s,mat,[(on(r,t)[0],on(r,t)[2]) for r,t in coords],y,depth,peak)
        length = 4002 if j in (0,11) else 3845 if j%2 else 3650
        piece(GOLD,[(3198,a-2.1),(length,a),(3198,a+2.1),(2880,a)],-1205,236,63)
        for d in (-1,1):
            bezel(s,on(3270,a,d*192),94,88,BLUE if j%2 else FIRE,d<0)
    # Smaller aperture appears through the crown and above the shoulders.
    arc(s,GROUP,GOLD,(0,-742,9630),1128,1172,103,count=80)
    arc(s,GROUP,FIRE,(0,-742,9630),1201,1214,36,count=80)
    for sign in (-1,1):
        flute(s,STONE,[(sign*353,-429,7401),(sign*1204,-926,7358),
                        (sign*2217,-1211,6902),(sign*2629,-1310,6481)],
              [268,205,127,81],16)
    # Layered sunken rose on the back of the torso, visible from the southern arc.
    for r,w,depth,mat in ((710,111,135,"dark"),(829,28,101,GOLD),
                         (951,13,94,FIRE),(988,52,136,GOLD)):
        arc(s,GROUP,mat,(0,-1090,7234),r,r+w,depth,count=64)
    bezel(s,(0,-1098,7234),500,419,BLUE,True)
    for i in range(8):
        t = i*tau/8
        flute(s,GOLD,[(r*cos(t),-1167,7234+r*sin(t)) for r in (391,730,1080)],
              [46,31,9],8)


def pinions(s):
    # A cantilevered fan of tapering stone vanes. Deep V-shaped negative spaces
    # keep the wing silhouette legible through haze from the city approach.
    for d in (-1,1):
        for i in range(5):
            x = 4850-542*i
            tip = 10461-i*1553
            root = 8029-i*227
            y = -672-i*134
            path = [(d*(833+i*88),-359,root),
                    (d*(1760+i*49),y,root+227-169*i),
                    (d*(2560-i*112),y-189,root+516-314*i),
                    (d*(x-372),y-368,tip-443+288*i),
                    (d*x,y-573,tip)]
            radii = [(274,173),(387,181),(322,129),(197,81),(11,6)]
            flute(s,"dark",path,radii,10,(0,0,1))
            for front in (-1,1):
                face = [(u,v+front*b*.93,h) for (u,v,h),(_a,b) in zip(path,radii)]
                flute(s,IVORY if i in (0,2,4) else STONE,face,
                      [(181,57),(292,82),(247,64),(159,35),(6,3)],10,(0,0,1))
                flute(s,GOLD,[(u,v+front*(b*.39+13),h) for (u,v,h),(_a,b) in zip(face,radii)],
                      [33,46,41,31,3],8,(0,0,1))
        # Structural collars and the two large wheels at the wing roots.
        for mat,r,h in ((NIGHT,432,150),(GOLD,351,172),(STONE,305,207)):
            s.cyl(GROUP,mat,(d*1718,-943-h,7510),(d*1718,-448+h,7510),r,28)
        bezel(s,(d*1718,-1140,7510),243,171,FIRE,True)


def build(s):
    raiment(s)
    mantle(s)
    mask(s)
    embrace(s)
    sphere(s)
    starwheel(s)
    pinions(s)
