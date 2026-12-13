"""The shift radio, intake desk and receiving-room clean side. Dimensions in cm."""
from math import cos, hypot, sin, tau


def _tube(s, g, mat, points, radius, sides=7):
    for a, b in zip(points, points[1:]):
        s.cyl(g, mat, a, b, radius, sides)


def _field_map(s,g):
    """Survey sheet in local centimetres. Project the ink onto the fan folds."""
    def page(u,v,layer=0):
        return (-853-.15*abs(u%40-20)+layer, -281+u, 158+v+.04*u)

    def fill(mat,poly,layer):
        s.prism(g,mat,[page(u,v,layer) for u,v in poly],[tuple(range(len(poly)))])

    def stroke(mat,width,path,layer):
        # Split at each crease so a long brush stroke cannot pierce the paper.
        points=[path[0]]
        for (u,v),(x,y) in zip(path,path[1:]):
            for k in ((20,40,60) if u<x else (60,40,20)):
                if min(u,x)<k<max(u,x):
                    points.append((k,v+(y-v)*(k-u)/(x-u)))
            points.append((x,y))
        verts=[]
        for i,(u,v) in enumerate(points):
            a,b=points[max(0,i-1)],points[min(len(points)-1,i+1)]
            dx,dy=b[0]-a[0],b[1]-a[1]
            r=width*.5/hypot(dx,dy)
            verts.extend([page(u+r*dy,v-r*dx,layer),page(u-r*dy,v+r*dx,layer)])
        s.prism(g,mat,verts,[(j,j+2,j+3,j+1) for j in range(0,len(verts)-2,2)])

    for left in range(0,80,20):
        fill('canvas',[(left,0),(left+20,0),(left+20,55),(left,55)],0)
    for u in (20,40,60):
        stroke('paper',.35,[(u,1),(u,54)],.07)
    # Irregular contour rings traced around the four ridges above the basin.
    for u,v,w,h,tilt in ((12,41,9,8,2),(52,44,12,7,-2),(28,10,8,6,-3),(64,11,12,7,2)):
        for j,scale in enumerate((1,.73,.43)):
            loop=[]
            for i in range(31):
                t=i*tau/30
                k=scale*(1+.13*sin(3*t+u)+.08*cos(7*t+scale))
                loop.append((u+k*w*cos(t), v+k*(h*sin(t)+tilt*cos(t))))
            stroke('concrete_dark' if j==1 else 'olive',.46,loop,.11)
    # Braided headwaters meet a reservoir north of the road bridge.
    river=[(24,54),(25,50),(29,47),(29,44),(33,40),(39,39),(45,36),
           (48,32),(47,27),(49,23),(46,19),(46,15),(43,12),(41,6),(43,1)]
    for path in ([(2,29),(9,28),(17,30),(23,26),(24,23),(29,20),(37,20),(43,18),(46,15)],
                 [(79,35),(72,34),(65,36),(61,32),(56,31),(52,27),(47,27)],
                 [(36,54),(35,50),(37,46),(33,40)]):
        stroke('blue',.85,path,.17)
    stroke('patina',2.25,river,.21)
    stroke('blue',1.2,river,.24)
    fill('patina',[(43,33),(47,29),(50,32),(48,37),(44,38)],.26)
    # Farm tracks and clusters of roofs, at different bearings on either bank.
    for road in ([(1,15),(10,16),(15,14),(23,6),(22,1)],
                 [(16,54),(18,49),(23,45),(22,39),(27,33),(34,32),(38,24),(40,18),(38,1)],
                 [(54,1),(53,9),(58,18),(60,25),(71,22),(79,14)],
                 [(36,32),(39,43),(36,48),(38,54)],
                 [(69,44),(73,40),(79,40)]):
        stroke('concrete_dark',.75,road,.32)
    for u,v,angle in ((8,21,.24),(29,37,-.4),(56,19,.51),(73,31,-.2),(65,48,-.4)):
        for x,y,w,h in ((0,0,2,1.2),(0,2,3.8,1),(3,-1,1.7,1.5)):
            fill('ink',[(u+i*cos(angle)-j*sin(angle),v+j*cos(angle)+i*sin(angle))
                        for i,j in ((x,y),(x+w,y),(x+w,y+h),(x,y+h))],.37)
    # A pencilled detour, a bridge and four hand-numbered cache locations.
    route=[(2,6),(7,10),(13,10),(15,14),(20,17),(19,21),(22,25),(26,26),
           (27,30),(31,30),(34,32),(39,31),(41,28),(45,27),(50,27),(56,24),
           (60,25),(64,28),(64,32),(68,35),(67,41),(69,44),(68,49),(60,53)]
    stroke('paper',2.3,route,.46)
    stroke('oxblood',1.25,route,.56)
    for v in (25.5,28.5):
        stroke('ink',.75,[(45,v),(49,v)],.64)
    numerals=[[(1.1,3.5),(1,0)],[(0,3),(1,3.5),(2,3),(1.8,2),(0,.2),(2.2,.2)],
              [(0,3.4),(2,3.4),(.8,2),(2,1.5),(1.8,.4),(.4,0),(0,.4)],
              [(1,3.5),(0,1),(2.6,1)],[(2,3.5),(2,0)]]
    for i,(u,v,x,y) in enumerate(((15,14,9,6),(34,32,31,25),(60,25,62,18),(69,44,61,39))):
        fill('paper',[(x,y),(x+7.3,y+.2),(x+7.6,y+5.7),(x,y+5.5)],.67)
        zero=[(1.2+cos(tau*k/10),1.75+1.73*sin(tau*k/10)) for k in range(11)]
        stroke('ink',.68,[(x+.7+a,y+.9+b) for a,b in zero],.74)
        if i==0:
            stroke('ink',.65,[(x+4.2,y+3.35),(x+5.3,y+4.55)],.74)
        for glyph in numerals[i:5 if i==3 else i+1]:
            stroke('ink',.7,[(x+4.2+a,y+1+b) for a,b in glyph],.74)
        loop=[(u+2.7*cos(tau*k/12),v+2.4*sin(tau*k/12)) for k in range(13)]
        stroke('oxblood',.72,loop,.69)
        s.cyl(g,'brass',page(u,v,-1),page(u,v,1.2),1.46,10)
        s.cyl(g,'oxblood',page(u,v,1.2),page(u,v,1.9),1.26,9)
    # North arrow and scale ticks.
    fill('ink',[(72,44),(74,45),(74,51)],.53)
    stroke('ink',.47,[(74,51),(76,44)],.55)
    stroke('ink',.47,[(76,44),(74,45)],.56)
    for i in range(5):
        x=5+2*i
        fill('ink' if i%2==0 else 'paper',[(x,50),(x+2,50),(x+2,51),(x,51)],.49)


def _pinboard(s, g):
    # The west window starts at 292. Both uprights are bolted through
    # the rear edge of the file table, clear of all three document trays.
    for y in (-300, -184):
        s.box(g, 'steel', (-865, y, 83.5), (9, 10, 3), .5)
        s.box(g, 'patina', (-866, y, 160), (5, 6, 155), .7)
        s.beam(g, 'steel', (-864, y, 87), (-823, y, 106), 3)
        s.beam(g, 'patina', (-865, y, 106), (-806, y, 106), 4)
    s.box(g, 'wood', (-834, -242, 110), (65, 124, 4), 1)
    s.box(g, 'dark', (-861, -242, 187), (5, 155, 87), 1)
    s.box(g, 'olive', (-858, -242, 187), (2, 148, 80))
    _field_map(s,g)
    for y,z in ((-279,211),(-203,214),(-277,161),(-205,164)):
        s.cyl(g,'orange',(-857.2,y,z),(-854,y,z),1.1,8)
    for i, (y,z,angle) in enumerate(((-297,194,9),(-185,178,-6),(-188,202,4))):
        s.box(g,'paper' if i!=2 else 'yellow',(-856.6,y,z),(.8,19,26),rot=(angle,0,0))
        s.cyl(g,'oxblood',(-857,y,z+10),(-854.5,y,z+10),1.15,7)
        for k in range(5):
            s.box(g,'concrete_dark',(-856,y,z+4-2.6*k),(.5,13-(k%2)*5,.5),rot=(angle,0,0))
    # Projecting lamp hood with a visible tube recessed behind the front lip.
    for y in (-279,-199):
        s.beam(g,'steel',(-861,y,226),(-798,y,226),3.5)
        s.beam(g,'zinc',(-859,y,221),(-828,y,226),1.8)
    s.box(g,'patina',(-800,-239,224),(19,96,5),1)
    s.box(g,'dark',(-791,-239,221),(2,96,7))
    for y in (-284,-194):
        s.box(g,'zinc',(-801,y,220),(14,4,6))
    s.cyl(g,'warm',(-802,-283,219),(-802,-195,219),2.1,10)


def _radio(s):
    g = 'DispatchFiles'
    _pinboard(s,g)
    # Dual-band receiver with a painted metal case, bakelite knobs,
    # backlit tuning scale and a detachable hand microphone.
    for x in (-845,-819):
        for y in (-265,-204):
            s.box(g,'rubber',(x,y,113.6),(8,8,3.2),.6)
    s.box(g,'patina',(-833,-235,133),(39,83,36),2.6)
    s.box(g,'dark',(-813,-235,133),(3,78,32),.7)
    s.box(g,'ink',(-811,-253,133),(2,29,27),.5)
    for z in range(122,146,3):
        s.box(g,'steel',(-809.4,-253,z),(1.7,27,1.1))
    # A riveted maker's plate, temporarily repainted on the replacement grille.
    s.box(g,'patina',(-808.15,-257,140),(1,17,7),.55)
    s.text(g,'enamel','R-17',(-807.53,-257,140),3.65,face='right')
    for y in (-264,-250):
        s.cyl(g,'brass',(-807.8,y,140),(-807.3,y,140),.65,7)
    for y in (-268,-197):
        for z in (120,146):
            s.cyl(g,'brass',(-812,y,z),(-810,y,z),1,6)
    s.box(g,'brass',(-811,-218,141),(2,37,10))
    s.box(g,'signal',(-809.8,-218,141),(1,34,7))
    for k in range(17):
        s.box(g,'ink',(-809,-233+k*1.85,142),(.65,.38,4.6 if k%4==0 else 2.3))
    s.box(g,'oxblood',(-808.5,-223,141),(.6,.9,7))
    for y,r in ((-231,3.2),(-220,3.2),(-206,6.2)):
        s.cyl(g,'brass',(-812,y,126),(-810,y,126),r+1,16)
        s.cyl(g,'rubber',(-810,y,126),(-806,y,126),r,16)
        s.box(g,'enamel',(-805.7,y+.6,126+r*.5),(.75,.8,r*.76),rot=(-17,0,0))
        for k in range(9):
            t=tau*(.625-.09375*k)
            s.beam(g,'paper',(-811.44,y+(r+1.5)*cos(t),126+(r+1.5)*sin(t)),
                   (-811.44,y+(r+2.6)*cos(t),126+(r+2.6)*sin(t)),.39)
    for y in (-263,-207):
        s.box(g,'steel',(-833,y,153),(6,4,7),.6)
    s.cyl(g,'rubber',(-833,-263,156),(-833,-207,156),2,9)
    s.box(g,'painted',(-831,-286,114),(31,14,4),1)
    s.box(g,'dark',(-828,-286,123),(10,10,16),1)
    s.box(g,'rubber',(-819,-286,132),(11,16,24),3,rot=(0,-10,0))
    for z in (132,135,138):
        s.box(g,'steel',(-813.2-.175*(z-132),-286,z),(1.4,11,.9))
    s.box(g,'orange',(-818,-293.8,133),(4,1.3,8))
    coil = [(-816,-286,121),(-800,-286,116)]
    coil += [(-797+1.55*cos(i*tau/6),-285+1.55*sin(i*tau/6),113-i*.42)
             for i in range(49)]
    coil += [(-797,-281,86),(-796,-274,85),(-796,-268,90),
             (-797,-267,108),(-804,-268,117),(-812,-268,119)]
    _tube(s,g,'rubber',coil,.67,5)
    # Hand-written shift tags folded over the three in-trays. The lead runs
    # to the left of the first tag and the front edge of the table stays clear.
    for i,y in enumerate((-275,-245,-212)):
        s.box(g,'brass',(-801.35,y,88),(3.6,16,1.2))
        s.box(g,'dark',(-799.9,y,85.3),(1.7,16,7),.4)
        s.box(g,'paper',(-798.85,y,85.3),(.7,14,5))
        s.text(g,'ink',('AM','PM','NIGHT')[i],(-798.3,y,85.3),2.85,face='right')
    for i,y in enumerate((-202,-226,-250,-274)):
        # Different stacks in the open space below the desk.
        z = 26+i%3*3.5
        s.box(g,('olive','painted','wood','oxblood')[i],(-836,y,z),(42,21,2*z),1)
        s.box(g,'dark',(-836,y,z*2),(44,22,4),.7)
        s.box(g,'brass',(-814.9,y,z+6),(1,16,11),.3)
        s.box(g,'paper',(-814.6,y,z+6),(1,14,9))
        s.box(g,'dark',(-814.4,y,z-5),(1.5,8,3))
    s.collider(g,(-834,-242,150),(84,128,136))
    s.marker('RadioDesk',(-696,-226,106))


def _intake(s):
    g = 'RegistrationCounter'
    # A shift tally book, its folded corner and the pencil left across it.
    s.box(g,'oxblood',(-552,-341,92.75),(21,29,1.5),.35,rot=(0,0,-7))
    s.box(g,'paper',(-552,-341,93.98),(19,27,1.1),.26,rot=(0,0,-7))
    for i in range(7):
        s.box(g,'canvas',(-552,-335-2.5*i,94.6),(15,.23,.18),rot=(0,0,-7))
    s.box(g,'patina',(-551,-331,94.7),(13,2,.38),rot=(0,0,-7))
    s.prism(g,'paper',[(-561,-354,94.48),(-555,-354,94.48),(-561,-348,94.48),
                       (-557,-350,95.5)],[(0,2,1),(0,1,3),(0,3,2),(1,2,3)])
    s.cyl(g,'yellow',(-559,-345,95.15),(-546,-340,95.15),.55,6)
    s.cyl(g,'ink',(-546,-340,95.15),(-544,-339.2,95.15),.29,6)
    # Enamel mug beside the acknowledge button, with a handle turned out.
    x,y = -410,-353
    s.cyl(g,'enamel',(x,y,92),(x,y,102.8),4.2,16)
    s.cyl(g,'patina',(x,y,102.8),(x,y,103.4),4.45,16)
    s.cyl(g,'ink',(x,y,103.4),(x,y,103.55),3.8,16)
    _tube(s,g,'enamel',[(x+4,y,101),(x+8,y,101),(x+9,y,99),(x+9,y,96),
                        (x+8,y,95),(x+4,y,95)],.8)
    # Battery backup hangs from the terminal desk. The leads stay on the
    # operator's side of the supports, within the existing collision.
    for x in (-468,-430):
        s.box(g,'steel',(x,-327,59),(4,28,60),.7)
    s.box(g,'painted',(-449,-327,30),(47,33,4),.65)
    s.box(g,'dark',(-449,-327,47),(40,25,30),1.5)
    s.box(g,'patina',(-449,-327,61),(41,26,4),.9)
    for x,mat in ((-461,'oxblood'),(-438,'rubber')):
        s.cyl(g,'brass',(x,-328,63),(x,-328,67),2,7)
        _tube(s,g,mat,[(x,-328,66),(x-7,-320,70),(x-21,-310,66),
                       (x-33,-299,62),(x-31,-300,88)],1.1)
    for i in range(3):
        s.box(g,'yellow',(-450+5*i,-339.7,48),(2,1,8),rot=(0,24,0))


def _wash(s):
    # The wash trough is open, with a slotted floor, trap, mixing taps
    # and a separate draining board. Stand behind the curved cart route.
    g = 'SortingBench'
    for x in (124,251):
        for y,h in ((-569,232),(-501,91)):
            s.box(g,'dark',(x,y,h/2),(6,6,h),.75)
            s.box(g,'zinc',(x,y,2),(10,10,4))
        s.beam(g,'steel',(x,-569,22),(x,-501,22),4)
    s.box(g,'patina',(187.5,-569,145),(125,7,166),1.4)
    for z in (79,151,186):
        s.box(g,'steel',(187.5,-564.8,z),(124,2,3))
    s.box(g,'dark',(187.5,-568,233),(126,10,23),2)
    s.text(g,'white','03   /   WASH',(187.5,-562.6,233),10,face='back')
    for x in (133,243):
        s.box(g,'yellow',(x,-562.6,233),(5,1.5,19))
        s.beam(g,'steel',(x,-565,201),(x,-514,204),3.6)
    s.box(g,'painted',(188,-518,204),(120,19,6),1)
    for x in (134,242):
        s.box(g,'dark',(x,-518,199),(6,12,6))
    s.cyl(g,'cyan',(135,-518,198),(242,-518,198),2.1,9)
    # Trap and return pipe turn up above the base stretcher.
    _tube(s,g,'steel',[(210,-531,68),(210,-531,35),(210,-541,29),
                       (210,-553,35),(210,-553,52),(210,-570,52),(210,-570,0)],4.2,10)
    s.cyl(g,'brass',(210,-531,53),(210,-531,59),5.8,10)
    s.box(g,'steel',(187,-533,67),(136,68,4),1)
    s.box(g,'enamel',(187,-533,70),(134,66,2))
    for x in (121,166,253):
        s.box(g,'enamel',(x,-533,80),(4,67,24),1)
    for y in (-564,-501):
        s.box(g,'enamel',(187,y,80),(134,4,24),.6)
        s.box(g,'zinc',(187,y,92.5),(136,5,1.5),.4)
    for x in (121,166,253):
        s.box(g,'zinc',(x,-533,92.5),(5,58,1.5),.4)
    s.cyl(g,'dark',(210,-531,71),(210,-531,71.6),8,14)
    for dx in range(-5,6,3):
        s.box(g,'steel',(210+dx,-531,71.9),(1,13,1))
    s.box(g,'patina',(143.5,-533,89),(41,60,3))
    for i in range(6):
        s.cyl(g,'zinc',(128+6*i,-560,91),(128+6*i,-507,91),1.5,7)
    for x,mat in ((191,'blue'),(228,'oxblood')):
        s.cyl(g,'brass',(x,-566,114),(x,-549,114),4,9)
        s.cyl(g,mat,(x,-550,114),(x,-547,114),6.5,10)
        s.beam(g,'zinc',(x-5,-546,114),(x+5,-546,114),1.5,2)
    _tube(s,g,'zinc',[(209,-566,114),(209,-554,114),(209,-554,137),
                      (209,-548,144),(209,-536,144),(209,-530,137),
                      (209,-530,128)],2.4,10)
    s.cyl(g,'brass',(209,-530,125),(209,-530,133),3.5,9)
    # Soap reservoir, exposed gauge strip and pump.
    s.box(g,'enamel',(145,-556,134),(24,19,37),3)
    s.box(g,'blue',(145,-546,134),(5,2,27))
    s.box(g,'steel',(145,-550,114),(18,14,5),1)
    s.cyl(g,'brass',(145,-546,112),(145,-546,107),2,8)
    s.collider(g,(187.5,-535,48),(138,78,96))
    s.collider(g,(187.5,-551,121),(133,43,62))
    s.marker('WashStation',(191,-412,110))


def _apron(s, x, h, mat, skew):
    """An empty apron on a rail. The hem hangs unevenly under its own weight."""
    g = 'SortingBench'
    rows = [(0,13),(28,15),(44,26),(59,28),(h,31)]
    n = 11
    def pt(row,i):
        dz,w = rows[row]
        k = (2*i/(n-1))-1
        ripple = sin(k*10+skew+.004*dz)+.39*cos(k*13-.008*dz)
        return (x+w*k+skew*dz*.025,
                -548+(1.1+dz*.029)*ripple+dz*.028, 172-dz+row*(ripple*.48+k*skew*.3))
    front = [pt(row,i) for row in range(len(rows)) for i in range(n)]
    m = len(front)
    verts = front+[(a,b-1.1,c) for a,b,c in front]
    faces = []
    for j in range(m-n):
        if (j+1)%n:
            faces.append((j,j+1,j+n+1,j+n))
            faces.append((j+m,j+m+n,j+m+n+1,j+m+1))
    edge = [*range(n),*range(n+n-1,m,n),*range(m-2,m-n-1,-1),*range(m-2*n,0,-n)]
    for a,b in zip(edge,edge[1:]+edge[:1]):
        faces.append((b,a,a+m,b+m))
    s.prism(g,mat,verts,faces)
    # Reflective piping follows the actual cloth folds instead of hanging
    # on a flat plane in front. The stained outbound apron has lost a strip.
    for row in (1,3) if mat=='olive' else (1,):
        def seam(i):
            a,b,c = pt(row,i)
            return a,b+.3,c
        for i in range(n-1):
            s.beam(g,'enamel' if row==1 else 'yellow',seam(i),seam(i+1),.7,1.35)
    # Cloth loop and a trailing waist tie.
    for side in (-1,1):
        s.beam(g,'canvas',pt(0,5+side*4),(x,-547,193),3,1.4)
    start = pt(2,0)
    s.beam(g,'canvas',start,(x-29,-542,105),2.8,1.2)
    s.beam(g,'canvas',(x-29,-542,105),(x-27,-541,80),2.8,1.2)


def _packing(s):
    g = 'SortingBench'
    # Free-standing clean/used rack. The folded fabric hangs clear of
    # the desk and the opening to the registration room.
    for x in (-279,-131):
        s.box(g,'steel',(x,-561,106),(5,5,212))
        s.box(g,'painted',(x,-552,3),(12,44,6),.7)
        s.beam(g,'zinc',(x,-561,190),(x,-546,190),3)
    s.cyl(g,'steel',(-282,-546,190),(-128,-546,190),3,9)
    s.box(g,'patina',(-205,-561,211),(153,6,19),1)
    for x,key,mat in ((-241,'CLEAN','cyan'),(-168,'USED','orange')):
        s.text(g,'white',key,(x,-557.6,212),7.2,face='back')
        s.box(g,mat,(x,-557.8,204),(61,1,2))
    _apron(s,-241,123,'olive',1.1)
    _apron(s,-168,115,'canvas',-1.4)
    s.collider(g,(-205,-552,101),(160,44,202))
    # Packaging roll supported by the two clamps on the rear splash guard.
    for x in (-134,-37):
        s.box(g,'dark',(x,-469,128),(6,10,63),.7)
        s.beam(g,'patina',(x,-469,157),(x,-442,168),5)
        s.beam(g,'steel',(x,-469,125),(x,-443,164),3)
        s.cyl(g,'brass',(x-5,-442,168),(x+5,-442,168),5,10)
    s.cyl(g,'steel',(-146,-442,168),(-25,-442,168),3,10)
    s.cyl(g,'canvas',(-127,-442,168),(-44,-442,168),15,16)
    for x in (-126,-45):
        s.cyl(g,'paper',(x-2,-442,168),(x+2,-442,168),14.5,16)
    for x in (-129,-42):
        s.cyl(g,'wood',(x-1.2,-442,168),(x+1.2,-442,168),6,10)
    # A partly drawn sheet curls up at the torn edge.
    strip = [(-427.6,171),(-426.8,157),(-426,146),(-422,139),(-419,138)]
    for j,(a,b) in enumerate(zip(strip,strip[1:])):
        last = j==len(strip)-2
        vs = [(x,y,z+(2.5 if last and x==-124 and i==1 else 0)) for i,(y,z) in enumerate((a,b))
              for x in (-124,-48)]
        s.prism(g,'paper',vs+[(x,y-.35,z) for x,y,z in vs],
                [(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(2,3,7,6)])
    # Former batch seals clipped to the bench end.
    for i,mat in enumerate(('oxblood','orange','patina')):
        y=-448+i*20
        s.box(g,'dark',(81,y,86),(4,14,5),.6)
        s.box(g,mat,(83.5,y,79),(2,11,17),.5)
        s.box(g,'paper',(84.8,y,79),(1,8,9))
    s.collider(g,(-85.5,-446,141),(122,58,88))


def build(s):
    _radio(s)
    _intake(s)
    _wash(s)
    _packing(s)
