"""Receiving and utility-room fit-out, in station-local centimetres."""
from math import cos, sin, pi, tau

from station_geometry import add, sub, unit, cross, mul


DOCK = "DockReadout"
AIR = "CompressorSkid"
SHOP = "MaintenanceBench"


def _tube(s, group, mat, points, radius, normal=(0, 1, 0), sides=7):
    """Sweep a section in a plane, with shared rings through each elbow."""
    vertices, faces = [], []
    for index, p in enumerate(points):
        if points[0] == points[-1] and index in (0,len(points)-1):
            tangent = unit(sub(points[1],points[-2]))
        else:
            tangent = unit(sub(points[min(index+1, len(points)-1)], points[max(index-1, 0)]))
        lateral = unit(cross(tangent, normal))
        for k in range(sides):
            a = k*tau/sides
            offset = add(mul(normal, radius*cos(a)), mul(lateral, radius*sin(a)))
            vertices.append(add(p, offset))
    for i in range(len(points)-1):
        for k in range(sides):
            a, b = sides*i+k, sides*i+(k+1)%sides
            faces.append((a,b,b+sides,a+sides))
    if points[0] != points[-1]:
        faces.append(tuple(reversed(range(sides))))
        faces.append(tuple(range(len(vertices)-sides, len(vertices))))
    s.prism(group, mat, vertices, faces)


def _arch(x,y,z,r,first,last,steps):
    return [(x+r*cos(a), y, z+r*sin(a))
            for a in (first+(last-first)*i/steps for i in range(steps+1))]


def _gantry(s):
    """Bridge on bolted feet. The trolley parks above the hold cage, off the cart path."""
    y = -223
    for x,sign in ((330,1),(858,-1)):
        s.box(DOCK,'steel',(x,y,2),(32,42,4),.7)
        for dx in (-11,11):
            for dy in (-14,14):
                s.cyl(DOCK,'zinc',(x+dx,y+dy,4),(x+dx,y+dy,6),2.2,6)
        s.box(DOCK,'patina',(x,y,165),(14,18,322),1)
        s.collider(DOCK,(x,y,166),(18,21,332))
        s.collider(DOCK,(x,y,3),(32,42,6))
        for h in (38,46,109,117):
            s.box(DOCK,'yellow',(x,y,h),(14.3,18.3,4))
        s.beam(DOCK,'patina',(x,y,262),(x+sign*60,y,328),9,10)
        for yy in (y-10,y+10):
            s.box(DOCK,'steel',(x,yy,302),(18,3,59),1)
            for h in (279,302,322):
                s.cyl(DOCK,'zinc',(x,yy-3,h),(x,yy+3,h),2.3,6)
    for z in (327,349):
        s.box(DOCK,'dark',(594,y,z),(560,23,4),.6)
    s.box(DOCK,'orange',(594,y,338),(558,5,18))
    s.box(DOCK,'ink',(511,y-4,338),(133,2,16))
    s.text(DOCK,'white','HOLD  /  02',(511,y-5.3,338),10)
    for x in (392,413,434,588,609,630):
        s.box(DOCK,'dark',(x,y-3,338),(10,.8,18),rot=(0,29,0))
    # Flexible travelling power feed folds up as the hoist returns to the right.
    for x0,x1,sag in ((353,455,32),(455,564,35),(564,678,37),(678,757,26)):
        s.box(DOCK,'steel',(x0,y+8,318),(8,9,16))
        line = [(x0+(x1-x0)*i/12,y+8,317-sag*sin(i*pi/12)) for i in range(13)]
        _tube(s,DOCK,'rubber',line,1.8)

    # Wheels bear on the lower flange. Twin falls lead to a pulley and hook.
    x = 778
    for dx in (-21,21):
        for side in (-1,1):
            s.cyl(DOCK,'steel',(x+dx,y+side*4,337),(x+dx,y+side*12,337),8,12)
            s.cyl(DOCK,'zinc',(x+dx,y+side*11,337),(x+dx,y+side*19,337),3.8,8)
    for side in (-1,1):
        s.box(DOCK,'oxblood',(x,y+side*15,325),(60,5,36),1.1)
    s.box(DOCK,'dark',(x,y,308),(65,35,11),2)
    s.cyl(DOCK,'oxblood',(x-31,y,294),(x+30,y,294),17,16)
    for dx in range(-27,8,5):
        s.cyl(DOCK,'steel',(x+dx,y,294),(x+dx+2,y,294),18,14)
    s.box(DOCK,'orange',(x,y-17,293),(38,7,26),2)
    s.text(DOCK,'ink','500 KG',(x,y-21,294),7)
    for side in (-1,1):
        s.cyl(DOCK,'rubber',(x+side*7,y,287),(x+side*7,y,226),1.3,7)
    s.cyl(DOCK,'steel',(x,y-6,226),(x,y+6,226),8.5,14)
    for side in (-1,1):
        s.box(DOCK,'orange',(x,y+side*6,222),(19,4,25),1.4)
        s.cyl(DOCK,'steel',(x,y+side*7,226),(x,y+side*9,226),3.4,8)
    s.cyl(DOCK,'brass',(x,y,208),(x,y,217),4,10)
    hook = [(x,y,211),(x,y,207)] + _arch(x,y,198,7,pi*.85,2.05*pi,10)
    _tube(s,DOCK,'steel',hook,2.6)
    s.beam(DOCK,'zinc',(x,y,207),(x+7,y,198),1.4)


def _cover(s):
    """Tensioned canvas follows the cage rails, hanging lower at the unlatched corner."""
    x,y = 778,-223
    path = []
    for a,b in (((-55,-56),(55,-56)),((55,-56),(55,56)),((55,56),(-55,56)),((-55,56),(-55,-56))):
        path.extend((a[0]+(b[0]-a[0])*i/12,a[1]+(b[1]-a[1])*i/12) for i in range(12))
    count = len(path)
    verts = []
    for row in range(6):
        for i,(u,v) in enumerate(path):
            drape = 107 + 8*sin(i*.41)+3*cos(i*1.7)-max(0, 22-abs(i-5)*6)
            fold = (2.7*sin(2.75*i)+cos(1.12*i)) * (.25+.75*sin(pi*(i%12)/12))
            scale = (1.092+fold/55,1.09+fold/55,1.068+fold/72,1.046, .985, .53)[row]
            h = (drape,drape+2.5,(drape+148)/2,145,148,146+cos(i*.25))[row]
            verts.append((x+scale*u,y+scale*v,h))
    # A narrow turned hem continues under the dark underside of the cloth.
    for row in range(5):
        faces = []
        for j in range(count):
            p,q = row*count+j,row*count+(j+1)%count
            faces.append((p,q,q+count,p+count))
        s.prism(DOCK,'canvas' if row==0 else 'olive',verts[row*count:(row+2)*count],
                [tuple(i-row*count for i in face) for face in faces])
    top = verts[5*count:] + [(x,y,145)]
    s.prism(DOCK,'olive',top,[(i,(i+1)%count,count) for i in range(count)])
    for i in (2,9,16,21,27,34,38,45):
        u,v,h = verts[i]
        a,b = (0,1 if v>y else -1) if abs(u-x)<abs(v-y) else (1 if u>x else -1,0)
        s.cyl(DOCK,'brass',(u-a*2,v-b*2,h+2),(u+a*1.8,v+b*1.8,h+2),2.1,8)
        s.cyl(DOCK,'rubber',(u+a,v+b,h+2),(x+(u-x)*.90,y+(v-y)*.90,24),.9,6)


def _hold(s):
    x,y = 778,-223
    s.marker('Quarantine',(664,-225,108))
    s.collider(DOCK,(x,y,77),(132,134,154))
    # Square cage carries two sealed drums. Its slotted runners accept the pallet jack.
    for dx in (-49,0,49):
        s.box(DOCK,'steel',(x+dx,y,7),(11,117,14),1)
    s.box(DOCK,'patina',(x,y,17),(115,116,6),1)
    for dx in (-26,26):
        s.cyl(DOCK,'oxblood' if dx>0 else 'painted',(x+dx,y,20),(x+dx,y,107),24,16)
        for z in (23,52,88,104):
            s.cyl(DOCK,'zinc',(x+dx,y,z),(x+dx,y,z+2),25,16)
        s.cyl(DOCK,'enamel',(x+dx,y,63),(x+dx,y,75),24.2,16)
    for side in (-1,1):
        for dx in (-54,54):
            s.box(DOCK,'zinc',(x+dx,y+side*54,79),(5,5,124))
        for z in (24,61,104,141):
            s.box(DOCK,'steel',(x+side*54,y,z),(3,109,4))
            s.box(DOCK,'steel',(x,y+side*54,z),(109,3,4))
        for off in range(-42,43,14):
            s.box(DOCK,'zinc',(x+side*52,y+off,81),(1.5,1.5,119))
            s.box(DOCK,'zinc',(x+off,y+side*52,81),(1.5,1.5,119))
        # The lifting slings stay slack until the hold tags are released.
        s.box(DOCK,'dark',(x+side*54,y,146),(7,11,14))
        s.beam(DOCK,'orange',(x+side*54,y,152),(x+side*25,y,172),5,3)
        s.beam(DOCK,'orange',(x+side*25,y,172),(x,y,193),5,3)
    _cover(s)
    s.box(DOCK,'yellow',(x,y-57,65),(69,2,24),1)
    s.text(DOCK,'ink','HOLD',(x,y-58.3,65),13)
    s.box(DOCK,'paper',(x-57,y,66),(2,46,31),1)
    s.text(DOCK,'oxblood','Q-16',(x-58.3,y,71),10,'left')
    for j in range(11):
        s.box(DOCK,'ink',(x-58.3,y-16+j*3,58),(.3,1+j%3*.4,6))


def _gauge(s,group,x,y,z,r,angle):
    s.cyl(group,'dark',(x,y+8,z),(x,y,z),r+3,18)
    s.cyl(group,'brass',(x,y,z),(x,y-2,z),r+2,18)
    s.cyl(group,'enamel',(x,y-2,z),(x,y-2.4,z),r,18)
    for i in range(13):
        a = (i-2)*pi/8
        dx,dz = cos(a),sin(a)
        low = .62*r if not i%3 else .79*r
        s.beam(group,'oxblood' if i<3 else 'ink',
               (x+dx*low,y-2.7,z+dz*low),(x+dx*r*.91,y-2.7,z+dz*r*.91),.75)
    s.beam(group,'ink',(x,y-3,z),(x+cos(angle)*r*.79,y-3,z+sin(angle)*r*.79),1.4)
    s.cyl(group,'brass',(x,y-2.5,z),(x,y-4,z),2,8)


def _wheel(s,x,y,z,mat):
    # Varying the hand-wheel heights leaves space for the operator's fingers.
    s.cyl(SHOP,'brass',(x,y,z-13),(x,y,z+13),13,12)
    s.cyl(SHOP,'steel',(x,y,z),(x,y-24,z),6,10)
    s.cyl(SHOP,'brass',(x,y-24,z),(x,y-37,z),2.8,8)
    ring = _arch(x,y-33,z,17,0,tau,18)
    ring[-1] = ring[0]
    _tube(s,SHOP,mat,ring,2.4,sides=8)
    for i in range(4):
        a = i*pi*.5+.34
        s.beam(SHOP,mat,(x,y-33,z),(x+17*cos(a),y-33,z+17*sin(a)),3.5)
    s.cyl(SHOP,'zinc',(x,y-35,z),(x,y-38,z),4,6)


def _manifold(s):
    """Two pressure lines return over the workbench and drop into the pump bank."""
    s.marker("Manifold",(387,388,126))
    s.collider(SHOP,(380,509,123),(112,119,246))
    for xx in (475,655):
        s.box(SHOP,'steel',(xx,561,2),(18,17,4),.6)
        s.box(SHOP,'painted',(xx,561,147),(8,9,286),.6)
        s.collider(SHOP,(xx,561,145),(18,17,290))
        s.beam(SHOP,'steel',(xx,561,221),(xx,517,258),5)
    for i,(x,y,top,finish,colour) in enumerate(((350,520,286,'patina','oxblood'),
                                                (410,495,258,'oxblood','yellow'))):
        # Keep the drops to the left of the blower inlet and over the existing skid.
        end = 713-38*i
        pipe = [(x,y,0)]+_arch(x+24,y,top-24,24,pi,.5*pi,7)
        pipe += _arch(end-24,y,top-24,24,.5*pi,0,7)
        pipe.append((end,y,230))
        _tube(s,SHOP,finish,pipe,9,sides=12)
        _tube(s,SHOP,finish,[(end,y,230),(end,y-2,222),(end,y-8,216),
                             (end,y-16,214),(end,307,214),(end,297,211),
                             (end,290,204),(end,287,194),(end,287,177)],9,(1,0,0),12)
        s.cyl(SHOP,'steel',(end,287,177),(end,287,182),14,12)
        for xx in (475,655):
            s.cyl(SHOP,'zinc',(xx-3,y,top),(xx+3,y,top),10,12)
            s.box(SHOP,'steel',(xx,(568+y)/2,top),(6,568-y,5))
            s.box(SHOP,'dark',(xx,563,top),(15,13,15),1)
        for z in (7,65,165,201):
            s.cyl(SHOP,'steel',(x,y,z-6),(x,y,z+5),11,12)
            for h in (z-3,z+1):
                s.cyl(SHOP,'dark',(x,y,h),(x,y,h+2),15,14)
            for j in range(8):
                a = j*tau/8
                px,py = x+12.8*cos(a),y+12.8*sin(a)
                s.cyl(SHOP,'zinc',(px,py,z-5),(px,py,z+5),1.5,6)
        _wheel(s,x,y,107+19*i,colour)
        s.cyl(SHOP,'brass',(x,y,183),(x,y-23,183),4.5,8)
        _gauge(s,SHOP,x,y-29,183,12,1.26+i*.78)
        s.box(SHOP,'ink',(x,y-11,85),(35,5,12),.7)
        s.text(SHOP,'white',('FEED','PURGE')[i],(x,y-13.8,85),6)


def _controls(s):
    # Instrument bed behind the compressor motor. Two backstay feet sit
    # on the rear lip of the original skid so the inspection aisle stays open.
    s.collider(AIR,(534,288,177),(151,31,95))
    for x in (471,597):
        s.box(AIR,'steel',(x,298,11),(15,14,2))
        s.box(AIR,'patina',(x,298,112),(6,6,201),.6)
        for z in (157,208):
            s.cyl(AIR,'steel',(x,299,z),(x,289,z),3.7,7)
    s.box(AIR,'patina',(534,284,181),(151,18,79),2.4)
    s.box(AIR,'dark',(534,274,181),(144,3,72),1)
    s.box(AIR,'enamel',(534,272,183),(139,2,63),1)
    for i,x in enumerate((488,535)):
        _gauge(s,AIR,x,265,188,16,2.39-.91*i)
        s.text(AIR,'ink',('SUPPLY','RETURN')[i],(x,270.6,160),6)
    for i,mat in enumerate(('signal','rubber','rubber')):
        x = 567+13*i
        s.cyl(AIR,'steel',(x,272,200),(x,268,200),5.8,9)
        s.cyl(AIR,mat,(x,268,200),(x,265,200),4.2,9)
        s.box(AIR,'ink',(x,270,173),(9,2,23),.6)
        s.box(AIR,'oxblood' if i==0 else 'dark',(x,267,174),(7,6,14),1,
              rot=(18 if i==2 else -18,0,0))
    for x in (466,602):
        for z in (149,213):
            s.cyl(AIR,'zinc',(x,273,z),(x,270,z),1.7,6)
    # Caged amber alarm and slack service umbilical to the motor junction box.
    s.cyl(AIR,'dark',(578,284,220),(578,284,225),10,12)
    s.cyl(AIR,'signal',(578,284,225),(578,284,239),7,12)
    for dx in (-7,7):
        for dy in (-5,5):
            s.cyl(AIR,'steel',(578+dx,284+dy,224),(578+dx,284+dy,241),.8,6)
    s.cyl(AIR,'steel',(578,284,239),(578,284,242),10,12)
    _tube(s,AIR,'rubber',[(534,284,143),(534,284,133),(531,284,122),
                          (520,284,117),(512,284,120),(508,284,127)],2)
    s.cyl(AIR,'rubber',(508,284,127),(508,263,127),2,8)


def _spares(s):
    # Drip tray of spare seals, an oily filter cartridge and a partially open service book.
    s.box(SHOP,'dark',(543,477,93),(55,32,2),.5)
    for side in (-1,1):
        s.box(SHOP,'steel',(543,477+side*15,95),(55,2,5))
        s.box(SHOP,'steel',(543+side*27,477,95),(2,30,5))
    for x,y,r in ((528,478,8),(548,483,6),(555,470,4)):
        ring = [(x+r*cos(a*tau/14),y+r*sin(a*tau/14),95.4) for a in range(14)]
        _tube(s,SHOP,'brass',ring+[ring[0]],1.4,(0,0,1))
    s.cyl(SHOP,'steel',(539,511,92),(539,511,112),10,14)
    for j in range(18):
        a = j*tau/18
        s.box(SHOP,'canvas',(539+10*cos(a),511+10*sin(a),102),(3,2,17),
              rot=(0,0,j*20+19))
    for z in (92,111):
        s.cyl(SHOP,'zinc',(539,511,z),(539,511,z+2),12,14)
    s.cyl(SHOP,'ink',(539,511,113),(539,511,113.3),6,12)
    s.box(SHOP,'oxblood',(645,469,92.6),(35,21,1.2),.3,rot=(0,0,-14))
    for side in (-1,1):
        x,y = 645+side*8,469-side*2
        s.box(SHOP,'paper',(x,y,94.6),(16.5,19,1.9),.3,rot=(0,side*4,-14))
        for i in range(6):
            s.box(SHOP,'ink',(x+i*.6-1.6,y+i*2.5-6.25,95.62),
                  (12 if i!=0 else 8,.4,.08),rot=(0,side*4,-14))


def build(s):
    _gantry(s)
    _hold(s)
    _manifold(s)
    _controls(s)
    _spares(s)
