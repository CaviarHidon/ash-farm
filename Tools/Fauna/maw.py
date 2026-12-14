"""Maw, a six-footed basalt grazer. Centimetres, +X rostral, +Y left.

The pyrite-coloured seams are exposed tissue under the lips of the scutes.
All moving plates are part of their supporting joint's rigid mesh.
"""
from fauna_geo import ball, loft, shard, tube
from station_geometry import Station, add, sub, mul, unit, cross


def scute(s, part, rows, normal=(0,0,1), base="eclipse", ridge="geode"):
    """A swept shell with a keel, two fluted bevels, and a closed underside.

    Each station supplies its centre, half span and the height above the bed.
    A constant facing vector keeps the keel on the outside of curved limbs.
    """
    section = ((1,0),(.83,.36),(.46,.63),(.14,.87),(-.09,1),
               (-.54,.61),(-.92,.35),(-1,0),(-.64,-.38),(.57,-.38))
    span = len(section)
    verts = []
    for j, row in enumerate(rows):
        p = row[:3]
        t = unit(sub(rows[min(j+1,len(rows)-1)][:3], rows[max(0,j-1)][:3]))
        right = unit(cross(normal,t))
        out = cross(t,right)
        for u, v in section:
            verts.append(add(p, add(mul(right,row[3]*u), mul(out,row[4]*v))))
    faces = [tuple(reversed(range(span)))]
    for j in range(len(rows)-1):
        k = j*span
        for i in range(span):
            a, b = k+i, k+(i+1)%span
            faces.append((a,b,b+span,a+span))
    k = (len(rows)-1)*span
    faces.append(tuple(range(k,k+span)))
    s.prism(part,base,verts,faces)
    g = s.groups[part]
    first = len(g.indices)-len(faces)+1
    if ridge not in g.slots:
        g.slots.append(ridge)
    for j in range(len(rows)-1):
        for i in ((1,3,5) if j==0 else (3,)):
            g.indices[first+j*span+i] = g.slots.index(ridge)


def core(s):
    s.pivot("Body",(0,0,0))
    s.pivot("Head",(148,0,212))
    s.pivot("Jaw",(216,0,180))
    s.pivot("Tail",(-183,0,212))
    b = "Body"
    loft(s,b,"rubber",[(-209,0,208,29,29),(-183,0,200,71,61),(-142,0,198,92,77),
                       (-89,0,194,95,86),(-37,0,190,93,79),(23,0,188,104,91),
                       (91,0,191,106,99),(135,0,197,91,87),(169,0,210,68,62),
                       (192,0,210,42,36)],18)
    # Ventral keel with room for the swinging upper legs.
    for i in range(7):
        x = 134-i*45
        h = (130,116,108,109,118,119,122)[i]
        scute(s,b,[(x+27,0,h+15,34,12),(x+10,0,h,58,22),
                   (x-24,0,h-2,49,17),(x-44,0,h-7,15,5)],(0,0,-1),"ink","eclipse")
    # High scapular hoods followed by progressively worn, flatter shields.
    for i,(x,z,w,height) in enumerate(((153,265,55,38),(111,283,68,74),(64,288,71,91),
                                       (15,281,64,60),(-30,267,58,44),(-76,273,59,37),
                                       (-119,271,57,33),(-161,258,53,26))):
        scute(s,b,[(x+34,0,z-31,w*.6,24),(x+12,0,z-5,w,38),
                   (x-18,0,z+13,w*.92,32),(x-61,0,z+height*.61,w*.46,20),
                   (x-91,0,z+height,5,4)])
        if i in (1,2,4):
            tube(s,b,"signal",[(x+17,2,z+29),(x-4,0,z+38),
                                (x-23,-2,z+44),(x-49,0,z+height*.64+19)],
                 [.5,2.1,1.7,.38],6)
    # Broad, mobile skull and dark oral roof. The dentaries are a separate mesh.
    h = "Head"
    loft(s,h,"ink",[(128,0,213,33,38),(158,0,215,63,55),(191,0,211,80,62),
                     (218,0,218,74,47),(258,0,212,59,34),(288,0,202,44,28),
                     (311,0,196,25,17)],16)
    loft(s,h,"rubber",[(194,0,184,37,18),(210,0,176,54,19),
                        (242,0,187,53,9),(286,0,182,44,8),(304,0,181,26,5)],12)
    loft(s,h,"bark",[(192,0,176,22,16),(205,0,171,39,24),(219,0,170,36,24),
                     (229,0,169,22,17)],10)
    # A dark throat with a thin ring of light behind the tongue.
    ball(s,h,"ink",(227,0,168),(8,25,16),n=14,rings=7)
    for d in (-1,1):
        tube(s,h,"signal",[(229,20*d,161),(232,15*d,157),(236,9*d,158),
                            (236,6*d,164),(235,8*d,171),(232,16*d,176)],
             [.7,2.5,3,2.6,1.9,.6],7)
        tube(s,h,"sunset",[(231,14*d,161),(235,15*d,166),(231,18*d,173)],
             [1,1.7,.2],6)
    # Split nasal crest between the two sweeping cheeks.
    scute(s,h,[(316,0,203,9,7),(291,0,221,20,15),(255,0,242,28,21),
               (214,0,254,33,25),(171,0,280,19,18),(130,0,308,2,3)])
    tube(s,h,"sunset",[(301,0,222),(281,1,241),(265,-3,251),(244,-3,267),
                       (232,-2,271)],[.3,1.5,1.7,2.3,.5],6)
    ball(s,h,"rubber",(296,0,197),(19,36,18),(0,16,0),13,7)
    # The tongue and throat overlap at the hinge throughout the opening arc.
    j = "Jaw"
    loft(s,j,"rubber",[(187,0,171,30,19),(208,0,165,53,21),(224,0,151,49,23),
                       (268,0,131,43,21),(292,0,125,35,16),(305,0,129,17,11)],14)
    loft(s,j,"bark",[(202,0,165,22,10),(227,0,162,41,13),
                     (268,0,145,35,11),(299,0,135,23,7)],12)
    tube(s,j,"carrot",[(219,0,168),(238,0,159),(262,0,154),(282,0,145)],
         [(17,10),(23,9),(18,6),(5,3)],10)
    tube(s,j,"signal",[(219,0,177),(235,0,169),(256,0,161),(270,0,154)],
         [2,2.8,1.4,.35],7)
    scute(s,j,[(215,0,148,33,12),(246,0,126,44,17),(280,0,116,37,19),
               (308,0,128,18,12),(317,0,142,4,3)],(0,0,-1))


def mantle(s):
    b = "Body"
    # Flat-ended, offset volcanic fins form the broken rim of the carapace.
    for i,(x,y,z,rise,sweep) in enumerate(((146,50,251,56,55),(106,60,268,107,78),
                                            (62,65,271,128,83),(13,62,265,84,82),
                                            (-34,59,252,57,81),(-80,58,258,48,71),
                                            (-125,58,249,46,60),(-166,49,240,27,55))):
        tip_y = y+31+(i%3)*6
        scute(s,b,[(x+18,y-16,z-13,25,28),(x,y,z+4,40,28),
                   (x-sweep*.40,y+16,z+rise*.55,31,18),
                   (x-sweep*.82,tip_y,z+rise*.92,12,10),
                   (x-sweep,tip_y-2,z+rise,4,4)],(.62,.72,.38))
        if i in (1,2,3,5):
            # Hot seams at the bases lose light towards the tips.
            tube(s,b,"signal",[(x+9,y+16,z+8),(x-3,y+25,z+rise*.28),
                                (x-sweep*.29,y+34,z+rise*.58),
                                (x-sweep*.64,tip_y+5,z+rise*.82)],
                 [1.3,2.6,1.9,.37],6)
            shard(s,b,"geode",(x-24,y+11,z+rise*.40),
                  (x-sweep*.77,tip_y+30,z+rise*.81),11,8,5)
    # Downturned flank shields and recessed breathing folds.
    for i in range(8):
        x = 148-43*i
        y = (75,88,97,97,93,90,89,82)[i]
        z = (247,254,249,250,239,242,243,233)[i]
        scute(s,b,[(x+24,y-33,z+2,36,17),(x+7,y-12,z+4,42,28),
                   (x-17,y+11,z,38,22),(x-48,y+24,z-16,23,16),
                   (x-73,y+39,z-27,2,2)],(.35,1,.52))
        if i in (1,2,4,5):
            tube(s,b,"sunset",[(x+3,y+4,z-19),(x-17,y+20,z-33),
                                (x-30,y+29,z-37),(x-45,y+29,z-44)],
                 [.75,3.5,2.8,.37],6)
    for x in (55,-67):
        for j in range(3):
            cx = x+20-14*j
            tube(s,b,"bark",[(cx,88,218),(cx,103,188),(cx-10,98,154),(cx-22,79,132)],
                 [12,13,9,6],8)
            tube(s,b,"signal",[(cx+1,113,197),(cx+2,117,186),(cx-3,113,167),
                                (cx-8,108,158)],[.4,2.6,1.7,.3],6)
            shard(s,b,"eclipse",(cx,98,188),(cx-16,110,129),11,9,6)


def face(s):
    h = "Head"
    # Resonating crests sweep away from the heat-sensitive eyes.
    scute(s,h,[(249,45,228,20,11),(222,52,248,24,21),
               (190,66,264,35,23),(160,84,272,23,15),(107,111,290,3,3)],
          (.07,.59,1))
    scute(s,h,[(268,38,211,18,12),(237,58,219,26,19),
               (202,72,208,32,25),(177,91,203,18,14),(129,122,189,2,2)],(0,1,-.16))
    scute(s,h,[(229,63,202,11,10),(211,74,191,19,17),
               (176,85,179,20,15),(135,95,147,2,2)],(0,.9,-.36))
    tube(s,h,"ink",[(187,81,254),(215,77,242),(242,71,231),(264,59,215)],
         [12,17,13,4],9)
    ball(s,h,"rubber",(223,78,226),(24,14,13),(0,20,-17),10,6)
    # Four ocelli in a sloping pit. The leading one has a vertical aperture.
    for i,(x,y,z,r) in enumerate(((239,79,232,10),(219,86,242,7.8),
                                  (202,89,249,5.6),(224,90,225,4.6))):
        rot = (0,24,-19)
        ball(s,h,"rubber",(x,y,z),(r*1.52,r*.84,r*1.23),rot,10,6)
        ball(s,h,"amber_arc",(x+1.9,y+r*.53,z),(r,r*.53,r*.78),rot,12,6)
        if i<2:
            ball(s,h,"ink",(x+3.6,y+r*.96,z),(r*.22,r*.25,r*.68),(0,12,-20),8,5)
    tube(s,h,"geode",[(179,84,266),(206,93,261),(236,88,246),(259,69,222)],
         [4.8,6,5.6,1],8)
    tube(s,h,"sunset",[(191,90,267),(207,98,262),(219,96,256)],[.5,2.4,.37],6)
    # A fanned row of mineral whiskers behind each tympanum.
    for i in range(3):
        z = 228-18*i
        tube(s,h,"eclipse",[(180,74,z),(159,91,z+8),(129,111,z+2),
                             (98-i*14,125+i*6,z-2-i*12)],
             [13,13,7,.6],7)
    ball(s,h,"eclipse",(276,38,213),(33,19,18),(0,20,-13),13,7)
    ball(s,h,"rubber",(278,36,229),(8,11,8),(0,34,-10),10,6)
    ball(s,h,"amber_arc",(284,36,232),(4.2,6.5,4.2),(0,24,-10),10,6)
    ball(s,h,"ink",(288,35,232),(1.6,1.6,3.7),(0,19,-10),8,5)
    ball(s,h,"ink",(294,48,209),(15,6,8),(0,24,-20),10,6)
    tube(s,h,"sunset",[(286,55,212),(296,53,204),(303,50,203)],[.3,1.9,.3],6)
    scute(s,h,[(291,27,212,18,9),(266,34,230,17,16),
               (246,45,246,12,12),(217,49,271,1.4,2)],(.1,.58,.9))
    # Gum line and cheek folds are inset behind the external teeth.
    tube(s,h,"bark",[(195,51,182),(219,60,188),(259,52,188),
                      (286,41,181),(308,16,181)],[18,13,12,10,6],10)
    tube(s,h,"eclipse",[(193,56,195),(235,64,196),(267,56,193),
                         (292,45,190),(311,15,189)],[14,13,13,10,7],10)
    tube(s,h,"signal",[(213,66,182),(234,67,184),(255,62,182),(266,60,180)],
         [1.1,2.5,1.7,.4],6)
    upper = [(220,58,185,15),(233,58,183,23),(246,56,183,19),
             (256,53,182,27),(282,45,180,22),(292,36,180,24),
             (302,25,180,21),(305,13,180,18),(306,4,181,12)]
    for x,y,z,k in upper:
        tube(s,h,"bone",[(x,y,z),(x+1,y,z-8),(x-4,y+2,z-k)],
             [5.3,4.6,.4],7)
    tube(s,h,"bone",[(271,53,192),(271,56,169),(269,57,144),(256,55,120)],
         [(9.3,13),(8.2,9),(6,7),.62],9)
    tube(s,h,"white",[(269,57,143),(262,57,128),(255,55,119)],
         [6,3.8,.52],9)
    j = "Jaw"
    tube(s,j,"eclipse",[(193,47,175),(218,55,161),(242,52,141),
                         (271,42,126),(303,20,123)],[20,24,18,16,11],11)
    scute(s,j,[(258,44,128,10,9),(236,55,141,18,15),
               (209,62,156,20,18),(174,73,161,13,12),(142,87,122,1,2)],(.1,.94,-.24))
    tube(s,j,"sunset",[(252,57,134),(234,68,146),(220,78,151)],
         [.46,2.5,.38],7)
    tube(s,j,"bark",[(215,42,162),(243,43,153),(280,33,139),(300,11,137)],
         [11,11,9,6],10)
    lower = [(226,49,166,13),(239,46,157,15),(250,43,153,17),
             (260,40,148,16),(273,37,144,21),(284,32,140,24),
             (292,23,139,18),(298,14,138,16),(299,5,137,15)]
    for x,y,z,k in lower:
        shard(s,j,"bone",(x,y,z-3),(x+4,y+2,z+k),4.7,5,7)
    for i in range(3):
        scute(s,j,[(269-14*i,27+i*6,124+i*5,9,9),(257-14*i,34+i*6,111+i*4,10,9),
                   (237-19*i,41+i*6,87-i*4,1,1)],(0,1,-.4))


def cauda(s):
    t = "Tail"
    tube(s,t,"ink",[(-166,0,207),(-206,0,211),(-248,3,195),
                    (-289,14,180),(-320,28,184),(-346,43,194)],
         [(52,43),(49,39),(33,27),(25,21),(18,13),4],12)
    for i,(x,y,z,w) in enumerate(((-186,0,231,45),(-222,0,220,40),(-253,4,205,30),
                                    (-282,12,195,24),(-308,22,193,18))):
        scute(s,t,[(x+18,y,z-12,w*.7,w*.42),(x,y,z,w*1.1,w*.64),
                   (x-21,y+5,z+6,w*.86,w*.43),(x-49,y+12,z+16,1,2)])
        for sign in (-1,1):
            offset = w*sign
            shard(s,t,"eclipse",(x,y+offset*.65,z-9),
                  (x-36,y+offset*1.59+11,z-17),w*.39,w*.44,6)
        if i in (1,3):
            tube(s,t,"sunset",[(x-12,y-w,z+2),(x,y-w-2,z-5),(x+5,y-w+4,z-18)],
                 [.4,2,.4],5)
    scute(s,t,[(-299,18,176,12,9),(-319,27,184,21,16),
               (-343,43,199,11,12),(-355,53,226,1,2)],(0,1,1))


def leg(s, row, hip, knee, foot):
    upper = row+"L"
    shin = upper+"L"
    s.pivot(upper,hip)
    s.pivot(shin,knee)
    x,y,z = hip
    a,b,c = knee
    fx,fy = foot
    lead = row=="F"
    pull = 1 if lead else -1
    mass = {"F":1.12,"M":.92,"B":1}[row]
    shoulder = (x,y,z)
    elbow = (a-29*pull,b-12,c+61)
    tube(s,upper,"ink",[shoulder,(x,y+30,z-3),elbow,(a-10*pull,b,c+20),knee],
         [49*mass,51*mass,38*mass,31*mass,24*mass],12)
    ball(s,upper,"rubber",elbow,(51*mass,37*mass,47*mass),(0,pull*22,0),12,7)
    scute(s,upper,[(x+43,y+26,z+4,31,26),(x+13,y+48,z+10,51,41),
                   (x-25,y+67,z+6,53,32),(x-77,y+99,z+17,3,4)],(.12,.95,.33))
    for i in range(2):
        k = 26*i
        scute(s,upper,[(x+20-k,y+49,z+20,18,13),(x+3-k,y+72,z+23,24,18),
                       (x-19-k,y+98,z+37,15,13),(x-46-k,y+111,z+58,1.2,2.1)],(.38,.57,1))
    tube(s,upper,"signal",[(x+19,y+78,z+13),(x+8,y+88,z+8),
                            (x-15,y+98,z+6),(x-39,y+96,z+9)],
         [.6,2.9,2,.3],7)
    ball(s,upper,"eclipse",(a-pull*17,b+10,c+44),(31,32,48),(0,-pull*23,0),11,7)
    for i in range(3):
        p = i*10
        tube(s,upper,"bark",[(x+pull*(33-p),y+27,z-3),
                             (a+pull*(10-p),b,c+51),(a+pull*(14-p),b,c+21)],
             [8,11,5],7)
    for i in range(2):
        q = 20*i
        scute(s,upper,[(a+23,b+8,c+71-q,13,12),(a+13,b+30,c+64-q,17,13),
                       (a-14,b+42,c+59-q,18,14),(a-55,b+48,c+48-q,2,2)],(0,1,0))
    if lead:
        scute(s,upper,[(a+6,b-37,c+78,18,12),(a+21,b-15,c+61,21,17),
                       (a+27,b+11,c+49,14,15),(a+35,b+27,c+25,1,2)],(1,.4,0))
    ball(s,shin,"rubber",knee,(29*mass,28*mass,30*mass),n=11,rings=7)
    ankle = (fx-19,fy,31)
    tube(s,shin,"ink",[knee,(a+6*pull,b+3,c-24),(fx-32,fy+5,48),ankle],
         [24*mass,29*mass,21*mass,23*mass],11)
    scute(s,shin,[(a,b+11,c+16,20,18),(a,b+24,c-4,32,24),
                  (a+7*pull,b+27,c-32,35,22),(fx-34,fy+23,48,24,19),
                  (fx-29,fy+24,21,5,4)],(0,1,0))
    scute(s,shin,[(a+21,b+29,c+1,15,13),(a,b+38,c+6,19,21),
                  (a-29,b+48,c+12,17,11),(a-55,b+56,c+25,2,2)],(.04,1,.28))
    tube(s,shin,"sunset",[(a+8,b+49,c-8),(a+4,b+50,c-20),
                            (a+6*pull,b+49,c-30),(fx-24,fy+39,52)],
         [.61,1.9,1.2,.38],6)
    ball(s,shin,"rubber",ankle,(30,27,25),(0,-17,0),11,6)
    ball(s,shin,"ink",(fx-4,fy,18),(33,32,18),n=12,rings=6)
    for i in (-1,0,1):
        tx,ty = fx-abs(i)*5,fy+19*i
        ball(s,shin,"eclipse",(tx+6,ty,17),(26,13,17),(0,0,i*12),10,6)
        scute(s,shin,[(tx+13,ty,19,10,8),(tx+23,ty+3*i,16,11,11),
                      (tx+35,ty+7*i,10,6,6),(tx+44,ty+10*i,1.5,1.6,1.2)],
              base="bone",ridge="white")
    shard(s,shin,"bone",(fx-31,fy+8,36),(fx-55,fy+10,16),7,10,7)


def build(s):
    core(s)
    cauda(s)
    # Reflect the left side as complete shells, preserving their winding.
    half = Station()
    mantle(half)
    face(half)
    leg(half,"F",(123,76,203),(153,147,111),(201,133))
    leg(half,"M",(-8,94,198),(-11,171,112),(-7,164))
    leg(half,"B",(-129,75,204),(-177,142,122),(-148,130))

    for sign in (1,-1):
        for name,g in half.groups.items():
            dest = name
            if name in half.pivots:
                if sign<0:
                    dest = name[0]+"R"+name[2:]
                x,y,z = half.pivots[name]
                s.pivot(dest,(x,y*sign,z))
            group = s.groups[dest]
            offset = len(group.vertices)
            group.vertices.extend((x,y*sign,z) for x,y,z in g.vertices)
            for f,idx in zip(g.faces,g.indices):
                mat = g.slots[idx]
                if mat not in group.slots:
                    group.slots.append(mat)
                group.faces.append(tuple(offset+j for j in f[::sign]))
                group.indices.append(group.slots.index(mat))
