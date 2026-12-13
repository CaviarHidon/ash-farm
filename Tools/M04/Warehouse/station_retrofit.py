"""Post-evacuation additions, all in the parent station's centimetre frame.

These belong to the existing replaceable modules. Neither the sky-line details
nor the shallow relief on the walls claims additional gameplay floor space.
"""
from math import atan, cos, degrees, hypot, sin, tau


def _front_z(y):
    return 456 + 56*(y+637)/557


def _rear_z(y):
    return 515 - 59*(y-118)/516


def _wire(s, group, a, b, sag, radius, spans=8):
    """An insulated cable with a little slack between its two clamps."""
    last = a
    for j in range(1, spans+1):
        t = j/spans
        x,y,z = (u+t*(v-u) for u,v in zip(a,b))
        point = x,y,z-4*sag*t*(1-t)
        s.cyl(group, 'rubber', last, point, radius, 6)
        last = point


def _solar(s):
    # Two strings of six reclaimed modules. Feet clamp to existing standing
    # seams, with transverse rails, struts and a separate perimeter extrusion.
    g = 'Roof'
    tilt = atan(67/167)
    length = hypot(167,67)
    rotation = degrees(tilt),0,0
    c, d = cos(tilt), sin(tilt)
    for row, y0 in enumerate((-574,-363)):
        z0 = _front_z(y0) + 21

        def p(x, along, lift=0):
            return x, y0 + c*along - d*lift, z0 + d*along + c*lift

        for along in (24, length-24):
            s.box(g,'steel',p(458,along,-7),(842,8,9),rot=rotation)
        for x in range(98,819,144):
            for along in (24,length-24):
                _, y, h = p(x,along,-10)
                base = _front_z(y)
                s.box(g,'rubber',(x,y,base+2.5),(19,18,8),rot=(5.74,0,0))
                s.box(g,'zinc',(x,y,base+7),(18,16,3),rot=(5.74,0,0))
                s.box(g,'steel',(x,y,(h+base+8)/2),(6,6,h-base-8))
            s.beam(g,'zinc',p(x,24,-11),p(x,length-24,-11),4,5)
            s.beam(g,'dark',p(x,length-24,-10),(x,y-53,_front_z(y-53)+1),5)
        for i in range(6):
            x = 108 + 140*i
            s.box(g,'ink',p(x,length/2),(132,length,5),rot=rotation)
            s.box(g,'dark',p(x,length/2,2.7),(128,length-5,1),rot=rotation)
            for side in (-1,1):
                edge = x + 65*side
                s.box(g,'zinc',p(edge,length/2,1),(2.8,length,6.5),rot=rotation)
                s.box(g,'zinc',p(x,1.3 if side<0 else length-1.3,1),
                      (128,2.6,6.5),rot=rotation)
            # A few less-weathered replacement cells break up the dark rows.
            for col, cell in ((1,6),(3,1),(4,5)):
                if (i+col+row) % 4 == 0:
                    s.box(g,'painted',p(x+21*(col-2.5),3+(length-6)*(cell+.5)/8,3.2),
                          (20.7,(length-6)/8-.4,.24),rot=rotation)
            for u in (-42,-21,0,21,42):
                s.box(g,'steel',p(x+u,length/2,3.44),(.95,length-5,.33),rot=rotation)
            for v in range(1,8):
                s.box(g,'steel',p(x,3+(length-6)*v/8,3.46),(128,.85,.29),rot=rotation)
            if (i,row) in ((5,0),(1,1)):
                for a,b in ((-35,-6),(-6,-15),(-15,31)):
                    v = {-35:22,-6:54,-15:63,31:92}
                    s.beam(g,'rubber',p(x+a,v[a],3.8),p(x+b,v[b],3.8),1.5,.65)
                for v in (30,124):
                    s.box(g,'orange',p(x+65,v,4.6),(4,15,1.4),rot=rotation)
        _wire(s,g,p(878,24,-7),(887,y0+54,_front_z(y0+54)+7),7,1.7)
    s.beam(g,'steel',(887,-535,_front_z(-535)+4),(887,-205,_front_z(-205)+4),10,8)
    s.box(g,'painted',(887,-191,_front_z(-191)+8),(35,39,18),bevel=2,rot=(5.74,0,0))
    s.box(g,'yellow',(887,-191,_front_z(-191)+17.8),(19,14,1.6),rot=(5.74,0,0))


def _windsock(s):
    # Assessment of the wind is still possible without mains power. A braced
    # mast carries an open, wind-filled sleeve with a drooping frayed end.
    g = 'Roof'
    x,y = -694,-276
    base = _front_z(y)
    s.box(g,'steel',(x,y,base+5),(49,47,12),bevel=2,rot=(5.74,0,0))
    s.cyl(g,'rust',(x,y,base+10),(x,y,base+75),10,12)
    s.cyl(g,'zinc',(x,y,base+73),(x,y,778),6,12)
    for h, mat in ((base+16,'dark'),(base+70,'steel'),(638,'steel'),
                   (688,'orange'),(748,'dark'),(776,'zinc')):
        s.cyl(g,mat,(x,y,h),(x,y,h+9),11,10)
    for xx, yy in ((-838,-401),(-550,-345),(-694,-128)):
        h = _front_z(yy)
        s.box(g,'steel',(xx,yy,h+3),(22,25,9),rot=(5.74,0,0))
        s.beam(g,'zinc',(xx,yy,h+6),(x,y,base+73),6)
        _wire(s,g,(x,y,642),(xx,yy,h+6),2.2,1.1,4)
    s.cyl(g,'orange',(x,y,785),(x,y,797),8,12)
    s.cyl(g,'warm',(x,y,797),(x,y,801),7,12)
    s.cyl(g,'steel',(x,y,801),(x,y,804),10,12)

    def edge(i, j):
        angle = tau*j/10
        r = 29-3.4*i + 1.5*sin(3*angle+.6*i)
        t = i + (.18*sin(3*angle) if i==5 else 0)
        return (x-42-44*t, y-7*t+r*cos(angle),
                751-2*t*t+6*sin(1.8*t)+r*sin(angle))

    for j in range(10):
        a, b = edge(0,j), edge(0,j+1)
        s.cyl(g,'zinc',a,b,1.6,6)
        if j%2 == 0:
            s.cyl(g,'steel',(x,y,752),a,1.1,6)
    # Give the cuff and the body real thickness, without capping the mouth.
    for i in range(5):
        outer = [edge(k,j) for k in (i,i+1) for j in range(10)]
        inner = [(u,v-.75*cos(tau*j/10),w-.75*sin(tau*j/10))
                 for j,(u,v,w) in enumerate(outer)]
        faces = []
        for j in range(10):
            k = (j+1)%10
            faces += [(j,j+10,k+10,k),(20+k,30+k,30+j,20+j)]
            if i==0:
                faces.append((j,k,k+20,j+20))
            if i==4:
                faces.append((k+10,j+10,j+30,k+30))
        s.prism(g,'orange' if i%2==0 else 'white',outer+inner,faces)


def _air_handlers(s):
    # Intake on the shady roof pitch. The two removable covers have crossed
    # safety grilles and inset six-bladed impellers. Flashing follows the fall.
    g = 'Roof'
    y = 340
    h = _rear_z(y)
    s.box(g,'rubber',(204,y,h+3),(390,190,10),rot=(-6.52,0,0))
    s.box(g,'steel',(204,y,h+8),(384,184,6),rot=(-6.52,0,0))
    s.box(g,'painted',(204,y,527),(367,172,74),bevel=4)
    for x in (115,293):
        s.cyl(g,'zinc',(x,y,564),(x,y,579),75,20)
        s.cyl(g,'ink',(x,y,579),(x,y,580),69,20)
        for j in range(6):
            a = tau*j/6
            s.box(g,'steel',(x+35*cos(a),y+35*sin(a),582),(58,18,4),
                  rot=(0,0,degrees(a)+16))
        s.cyl(g,'zinc',(x,y,580),(x,y,587),13,12)
        for j in range(-5,6):
            length = 2*(71**2-(12*j)**2)**.5
            s.box(g,'dark',(x+12*j,y,589),(2,length,3))
        for dy in (-45,0,45):
            s.box(g,'steel',(x,y+dy,592),(2*(71**2-dy**2)**.5,3,3))
        for a in range(20):
            px,py = x+72*cos(tau*a/20), y+72*sin(tau*a/20)
            qx,qy = x+72*cos(tau*(a+1)/20), y+72*sin(tau*(a+1)/20)
            s.beam(g,'zinc',(px,py,590),(qx,qy,590),5,8)
            if a%2==0:
                s.cyl(g,'dark',(px,py,579),(px,py,590),2,6)
        for z in range(510,558,9):
            s.box(g,'ink',(x,427,z),(149,4,6))
            s.box(g,'zinc',(x,431,z+2),(149,10,2.5),rot=(-20,0,0))
    for x in (32,204,376):
        s.box(g,'steel',(x,427,532),(7,9,60))
    for depth in (309,355):
        s.cyl(g,'zinc',(388,depth,530),(503,depth,530),11,10)
        s.cyl(g,'zinc',(503,depth,530),(503,depth,482),11,10)
        s.cyl(g,'dark',(503,depth,499),(503,depth,504),15,10)
        for x in (396,474):
            s.cyl(g,'dark',(x,depth,530),(x+6,depth,530),14,10)


def _facade(s):
    g = 'Shell'
    # The new feed is strapped to the old wall where the two buildings meet.
    # The weight is picked up at the clips, leaving the span above the sign.
    clips = [(-403,401),(-166,415),(194,407),(364,405)]
    for x,h in clips:
        s.box(g,'rust',(x,-607,h),(18,12,25),bevel=1)
        s.cyl(g,'steel',(x,-609,h),(x,-630,h),5,8)
        s.cyl(g,'zinc',(x,-628,h),(x,-632,h),8,8)
    for (ax,az),(bx,bz) in zip(clips,clips[1:]):
        for off, slack in ((-3,24),(3,12)):
            _wire(s,g,(ax,-622,az+off),(bx,-622,bz+off),slack,1.7)
    for x in (-255,134):
        # Two lipped, downward-facing fluorescent hoods and a conduit to the box.
        for u in (x-40,x+40):
            s.beam(g,'steel',(u,-602,368),(u,-655,374),4)
            s.beam(g,'steel',(u,-613,368),(u,-602,349),4)
        s.box(g,'dark',(x,-648,374),(112,27,7),bevel=1.6,rot=(-8,0,0))
        s.box(g,'zinc',(x,-661,372),(113,3,12))
        s.cyl(g,'warm',(x-48,-646,368),(x+48,-646,368),2.7,8)
        for side in (-1,1):
            s.box(g,'steel',(x+50*side,-646,368),(5,15,11))
    for x in (-404,-391):
        s.cyl(g,'steel',(x,-611,211),(x,-611,400),3,8)
        s.cyl(g,'steel',(x,-611,211),(-361,-611,199+(x+404)*.3),3,8)
    for z in (231,319,382):
        s.box(g,'zinc',(-397,-608,z),(27,16,4))
    # A field-replaced sand filter below the main fascia. Safety orange is
    # kept on the clips and on the service datum, away from the stock labels.
    s.box(g,'dark',(-110,-611,177),(249,18,78),bevel=2)
    s.box(g,'ink',(-110,-621,177),(234,3,64))
    for i in range(6):
        s.box(g,'painted',(-110,-626,152+i*10),(232,14,3),rot=(-21,0,0))
    for x in (-226,-116,6):
        s.box(g,'zinc',(x,-633,177),(6,5,71))
        for h in (146,208):
            s.cyl(g,'steel',(x,-634,h),(x,-638,h),2.2,6)
    for side in (-1,1):
        s.box(g,'orange',(-110+side*72,-636,213),(53,6,7))
        s.box(g,'dark',(-110+side*72,-626,213),(43,15,6))

    # Two bolt-on folded guards bring the profile of the original poured
    # concrete forward. A few thin runs of corrosion under the fixings.
    for x,z in ((-822,103),(-477,132)):
        y = -747 + (x+850)*.055
        width = 70 if x < -700 else 17
        s.box(g,'dark',(x,y-4,z/2),(width,7,z),bevel=2,rot=(0,0,3.1))
        s.box(g,'rust',(x,y-9,z/2),(width-5,4,z-6),bevel=1,rot=(0,0,3.1))
        for u in (-width*.31,width*.31):
            for h in (12,z-12):
                s.cyl(g,'zinc',(x+u,y+u*.055-10,h),(x+u,y+u*.055-14,h),2.5,6)
        for h in (z-33,z-26):
            s.box(g,'orange',(x,y-11.7,h),(width-6,1.8,4),rot=(0,0,3.1))
    # The left concrete return meets the main drain in a patched elbow.
    s.beam(g,'steel',(-908,-610,95),(-873,-610,95),8)
    for dx in (-1,1):
        s.box(g,'rust',(-890+dx*5,-603,45),(4,8,61))


def _end_walls(s):
    g = 'Shell'
    # Keep the salvage ladder offset from the glazing and stop the catwalk
    # rail above the steel roof edge. The toe guard stays inside the plinth.
    for side in (-1,1):
        x = 900*side
        for a,b in ((-554,-154),(-135,131),(152,549)):
            s.box(g,'blue',(x+4*side,(a+b)/2,112),(6,b-a,14))
        # A broad steel panel and stencilled bay ID on either gable. Centre
        # the letter contours outside all material layers on the cheek.
        s.box(g,'dark',(x+6*side,-10,250),(8,212,196),bevel=2)
        s.box(g,'painted',(x+10*side,-10,250),(5,202,185))
        for sign in (-1,1):
            s.box(g,'orange',(x+13*side,-10+83*sign,250),(2,18,179))
            for z in (170,330):
                s.cyl(g,'steel',(x+12*side,-10+83*sign,z),
                      (x+16*side,-10+83*sign,z),3,6)
        face = 'right' if side>0 else 'left'
        s.text(g,'white','04',(x+13*side,-10,270),84,face=face)
        s.text(g,'white','GREYLINE',(x+13*side,-10,196),17,face=face)
        # Back of the loading room: different patches follow the bolt spacing.
        for at,span,mat in ((-488,115,'steel'),(-352,143,'painted'),(-216,117,'steel')):
            s.box(g,mat,(x+5*side,at,204),(7,span,138))
            s.box(g,'dark',(x+9*side,at,265),(4,span-12,7))
            for i in range(4):
                s.box(g,'zinc',(x+10*side,at,155+25*i),(8,span-18,4),rot=(0,side*24,0))
            for z in (142,268):
                for y in (at-span/2+6,at+span/2-6):
                    s.cyl(g,'rust',(x+7*side,y,z),(x+12*side,y,z),2.7,8)
        # Long scuffs and a reinforced kick strip on the damaged concrete.
        for a,b in ((-543,-170),(-123,120),(165,540)):
            s.box(g,'steel',(x+4*side,(a+b)/2,44),(8,b-a,21),bevel=1.2)
            s.box(g,'rubber',(x+9*side,(a+b)/2,44),(7,b-a-14,13),bevel=1)
    for y in (471,531):
        for z in (66,223,395):
            s.box(g,'steel',(911,y,z),(25,7,7))
            s.box(g,'rust',(902,y,z),(6,13,23))
        s.cyl(g,'zinc',(922,y,34),(922,y,435),3.4,8)
        s.beam(g,'zinc',(922,y,433),(934,y,478),6)
        s.cyl(g,'orange',(934,y,477),(934,y,551),3.4,8)
        s.beam(g,'orange',(934,y,551),(906,y,565),6)
        s.beam(g,'orange',(906,y,565),(886,y,550),6)
        s.cyl(g,'zinc',(886,y,550),(886,y,_rear_z(y)),3.4,8)
    for z in range(44,433,28):
        s.cyl(g,'steel',(922,471,z),(922,531,z),2.8,8)
    s.cyl(g,'orange',(931,471,463),(931,531,463),3,8)
    s.collider(g,(914,501,237),(28,67,440))


def build(s):
    _solar(s)
    _windsock(s)
    _air_handlers(s)
    _facade(s)
    _end_walls(s)
