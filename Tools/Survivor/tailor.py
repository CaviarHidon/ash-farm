"""Equinox. A doublet with a folded half-cape and split, independently skinned tails.

Authoring centimetres, +X forward, +Y to the wearer's right. Except for the
shoes, panels use the same projected skin weights as their supporting layer.
"""

from math import pi, sin, cos, exp, copysign
import bpy
from mathutils import Vector as V

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
TAU = 2*pi


def _rounded(x, power):
    return copysign(abs(x)**power, x)


def _ring(p, u, v, a, b, n=24, power=1.0):
    return [p+u*(a*_rounded(cos(TAU*i/n), power)) +
            v*(b*_rounded(sin(TAU*i/n), power)) for i in range(n)]


def _ease(tab, h):
    """Piecewise profile lookup. Ring spacing controls edge tightness."""
    for a, b in zip(tab, tab[1:]):
        if h <= b[0]:
            t = max(0.0, (h-a[0])/(b[0]-a[0]))
            return [x + t*(y-x) for x, y in zip(a[1:], b[1:])]
    return tab[-1][1:]


def _crease(a, h, folds):
    # Support a raised bias fold with an adjacent shadow valley.
    amount = 0.0
    for z, phase, slope, amp, width in folds:
        d = (h-z-slope*sin(a+phase)-.42*sin(3*a-phase))/width
        if abs(d) < 4:
            amount += amp*(.62+.38*sin(2*a+phase))*(
                exp(-d*d)-.58*exp(-.82*(d+1.35)**2))
    return amount


class _Cut:
    """One mesh for a flexible piece or a rigid assembly on one bone."""
    def __init__(self, name, joint=None):
        self.name, self.joint = name, joint
        self.v, self.f, self.uv, self.mats = [], [], [], []

    def loft(self, rows, material, closed=True):
        n = len(rows[0])
        first = len(self.v)
        length = 0
        for j, ring in enumerate(rows):
            assert len(ring) == n
            base = len(self.v)
            self.v.extend(ring)
            if not j:
                continue
            along = length + sum((p-q).length for p, q in zip(rows[j-1], ring))/n
            width = 0.0
            for i in range(n):
                k = (i+1) % n
                edge = width + (ring[k]-ring[i]).length
                self.f.append((base-n+i, base-n+k, base+k, base+i))
                self.uv.extend(((width,length), (edge,length), (edge,along), (width,along)))
                self.mats.append((material[j-1] if isinstance(material, list) else material, True))
                width = edge
            length = along
        if closed:
            for loc, reverse in ((first, True), (base, False)):
                indices = list(range(loc, loc+n))
                if reverse:
                    indices.reverse()
                u = (self.v[loc]-self.v[loc+n//2]).normalized()
                v = (self.v[loc+n//4]-self.v[loc+3*n//4]).normalized()
                self.f.append(indices)
                self.uv.extend((self.v[i].dot(u), self.v[i].dot(v)) for i in indices)
                self.mats.append((material[0 if reverse else -1] if isinstance(material, list) else material, False))

    def piping(self, path, r, mat, n=6):
        path = list(path)
        loop = (path[0]-path[-1]).length < .0001
        rows = []
        for idx, p in enumerate(path):
            prev = path[idx-1] if idx else (path[-2] if loop else p)
            post = path[idx+1] if idx < len(path)-1 else (path[1] if loop else p)
            axis = (post-prev).normalized()
            u = axis.orthogonal().normalized() if not idx else (u-u.dot(axis)*axis).normalized()
            rows.append(_ring(p, u, axis.cross(u), r, r, n))
        self.loft(rows, mat, not loop)

    def pad(self, p, normal, up, size, mat, bevel=.18):
        """Rounded rectangular gusset in the local tangent plane."""
        right = up.cross(normal).normalized()
        up = normal.cross(right)
        a, b, d = [l*.5 for l in size]
        e = min(bevel, .85*min(a, b, d))
        rows = []
        for x, inset in ((-d,e),(-d+e,0),(d-e,0),(d,e)):
            rows.append(_ring(p+normal*x, right, up, a-inset, b-inset, 12, .34))
        self.loft(rows, mat)

    def stud(self, p, normal, r, mat):
        u = normal.orthogonal().normalized()
        v = normal.cross(u)
        self.loft([_ring(p+normal*(r*f), u, v, r*s, r*s, 8)
                   for f, s in ((-.45,.8),(.14,1),(.53,.74))], mat)

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        slots = list(dict.fromkeys(m for m, _ in self.mats))
        for name in slots:
            me.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
        for face, (mat, smooth) in zip(me.polygons, self.mats):
            face.material_index = slots.index(mat)
            face.use_smooth = smooth
        layer = me.uv_layers.new(name="Cloth")
        layer.data.foreach_set('uv', [c/64 for uv in self.uv for c in uv])
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        bpy.context.collection.objects.link(obj)
        if self.joint:
            obj['joint'] = self.joint


def _silk(c, point, columns, rows, outer, inside='Storm', thickness=.28):
    """Lined cloth with a real cut edge. u spans -1..1, v runs 0..1."""
    base = len(c.v)
    stride = columns+1
    layer = stride*(rows+1)
    for d in (0,-thickness):
        for j in range(rows+1):
            for i in range(columns+1):
                c.v.append(point(2*i/columns-1,j/rows,d))

    def face(indices, name):
        c.f.append(tuple(base+i for i in indices))
        c.uv.extend(((0,0),(1,0),(1,1),(0,1)))
        c.mats.append((name,True))

    for j in range(rows):
        for i in range(columns):
            a = j*stride+i
            quad = (a,a+stride,a+stride+1,a+1)
            face(quad,outer)
            face([k+layer for k in reversed(quad)],inside)
            for side, border in enumerate((not i,j==rows-1,i==columns-1,not j)):
                if border:
                    p,q = quad[side],quad[(side+1)%4]
                    face((q,p,p+layer,q+layer),inside)


def _edge(c, fn, count=20, r=.17, dye='MoonGold'):
    c.piping([fn(t/count) for t in range(count+1)],r,dye,6)


def _sprig(c, face, colour='MoonGold'):
    """Three paired leaves over a tapering spindle, repeated in the brocade."""
    _edge(c,lambda t:face(0,-.87+t*1.81,.16),12,.14,colour)
    for k in range(3):
        for side in (-1,1):
            def leaf(u,v,d):
                spread = (.9-.21*k)*v+.148*u*(.086+sin(pi*v)**.68)
                rise = .66*v-.19*sin(pi*v)-.74+k*.43-.073*u
                return face(side*spread,rise,.18+.12*(1-abs(u))+d)
            _silk(c,leaf,2,7,colour,'DawnGold',.13)


def _jewel(c, origin, normal, up, size=1):
    """A kite-cut stone nested in a four-point compass. Flat planes catch glints."""
    n = normal.normalized()
    right = up.cross(n).normalized()
    up = n.cross(right)
    def bezel(points, profile, colours):
        rows = [[origin+size*(n*d+(right*x+up*y)*r) for x,y in points] for d,r in profile]
        c.loft(rows,colours)
        for i in range(len(c.mats)-(len(rows)-1)*len(points)-2,len(c.mats)):
            mat,_ = c.mats[i]
            c.mats[i]=(mat,False)
    bezel([(4.7,0),(1.38,1.69),(0,6),(-1.38,1.69),(-4.7,0),(-1.4,-1.7),(0,-6.8),(1.4,-1.7)],
          [(-.68,.96),(.01,1),(.43,.72)],['DawnGold','MoonGold'])
    diamond = [(2.48,0),(0,3.8),(-2.48,0),(0,-4.08)]
    bezel(diamond,[(.15,1.18),(.55,1.08),(.71,.95)],['Storm','DawnGold'])
    bezel(diamond,[(.69,.93),(1.11,.79),(1.83,.31)],'Tourmaline')


def _boot(bones, suf):
    foot = bones['foot'+suf]
    toe = bones['ball'+suf]
    forward = (toe-foot).to_2d().normalized().to_3d()
    side = Z.cross(forward)
    origin = V((foot.x,foot.y,0))
    end = max(19.7, min((toe-foot).xy.length+5.3, 22.4))
    c = _Cut('Equinox_Boot'+suf, 'foot'+suf)

    def at(x,y,z):
        return origin + x*forward + y*side + z*Z

    # Laced rider's last. Ball flares out at the forefoot. The toe box and
    # rubber rand rise together, with a hard wearing separate heel block.
    def sole(z, width, length):
        row = []
        for i in range(24):
            a = TAU*i/24
            t = _rounded(cos(a),.8)
            row.append(at((end-8)*.5+length*(end+8)*.5*t,
                          _rounded(sin(a),.84)*.93*width*(.95+.09*sin(3.8*t-.18)),
                          z+1.4*max(0,t-.43)**2))
        return row
    c.loft([sole(*s) for s in ((.9,5.95,.965),(1.18,6.45,1),(3.5,6.62,1.01),
                                (3.78,6.4,1),(4.22,6.46,1.005),(4.65,6.05,.975))],
           ['Rubber','Rubber','Wax','DawnGold','Rubber'])
    for x,w in [(-6,7),(-3.6,10.6),(-1.2,10.2),(5,10),(7.5,11.6),(10,12.4),
                (12.5,12.8),(15,11.5),(17.5,8.7)]:
        c.pad(at(x,0,.83), -Z, forward, (w,1.86,1.43), 'Rubber', .25)
    c.loft([sole(4.28,6,.95), sole(5.1,6.11,.964), sole(6.54,5.76,.96),
            sole(7.48,5.45,.93), sole(8.48,4.8,.85), sole(8.83,3.88,.72)],
           ['Rubber','Wax','Wax','Wax','Wax'])
    # Swept toe cap and boot vamp.
    for sign in (-1,1):
        c.piping([at(x,sign*y,z) for x,y,z in
                  ((15.4,4.27,5.16),(15.2,3.76,7.72),(13.3,2.15,8.63),(12,0,8.93))],.21,'DawnGold')
    c.loft([_ring(at(x,0,z),forward,side,rx,ry,20,.9)
            for z,x,rx,ry in ((5,-.15,6.89,5.14),(7,2.75,10.33,5.51),
                              (9.2,1.86,9.5,5.45),(12,.32,7.41,5.25),
                              (16.8,-.44,5.86,4.8),(19.5,-.6,5.41,4.96),
                              (20.3,-.65,5.35,4.92),(21,-.7,4.6,4.31))],'Wax')
    c.finish()


def _leg(bones, suf, sign):
    c = _Cut('Equinox_Trousers'+suf)
    hip, knee, foot = (bones[n+suf] for n in ('thigh','calf','foot'))
    high = hip.z
    bend = knee.z
    # Slightly gathered fabric above the top of the boots.
    profile = [
        (16,5,4.6,0),(19,5.2,4.9,0),(20.8,5.63,5.12,0),
        (22,7.32,6.23,0),(24.6,6.68,6.15,-.25),(31,7.31,6.5,-.88),
        (bend-12,8,6.89,-.95),(bend-7,7.3,6.73,-.36),(bend-1,7.44,6.73,.24),
        (bend+5,7.83,6.93,.03),(bend+12,8.9,7.86,.05),
        (high-20,10.04,8.48,.18),(high-8,11.42,9.37,-.12),
        (high-3,11.9,9.8,-.3),(high+4,11.42,9.66,-.69),(high+9,10.08,8.88,-.8)]
    creases = [(22.7,sign,.73,1.43,1.2),(26,2,1.42,.96,1.05),(28.7,-sign,-2.75,.8,1.27),
               (bend-9,1.4,2.24,1.03,1.4),(bend-5,.25,2.27,1.1,1.27),
               (bend+3,-2,2.4,.73,1.25),(bend+8,sign,2.83,1.24,1.33),
               (bend+12,-.3,-2.28,.82,1.5),(high-14,sign,-3.43,.9,1.63),
               (high-9,sign,.93,1.24,1.34),(high-4,0,2.47,.8,1.41)]

    def center(z):
        a,b = (foot,knee) if z<bend else (knee,hip)
        return a.lerp(b,(z-a.z)/(b.z-a.z))

    def cloth(a,z,pad=0):
        rx,ry,cx = _ease(profile,z)
        r = _crease(a,z,creases)+.16*sin(4*a+z*.17)+.12*cos(7*a-.06*z)+pad
        p = center(z) + V((cx+cos(a)*(.86*rx+.52*r),sin(a)*(.88*ry+.52*r),0))
        # Blend the two round thigh sections into the ellipse under the
        # duster, before they reach the belted waist.
        seat = bones['pelvis'] + V((-.88,0,z-bones['pelvis'].z))
        q = p-seat
        radius = ((q.x/10.62)**2 + (q.y/16.29)**2)**.5
        t = min(1,max(0,(z-high+21)/10))
        return p.lerp(seat+q/max(1,radius),t)

    levels = [16,19,20.8]+[21.7+i*1.16 for i in range(int((high+9-21.7)/1.16))]
    c.loft([[cloth(i*TAU/20,z) for i in range(20)] for z in levels], ['Wax' if z<bend-7 else 'Pants' for z in levels])
    # Tall boots, pointed at the instep with an inset of coloured silk.
    def vamp(t):
        return bend-10.7+6.2*cos(t)+1.75*cos(2*t)
    c.loft([[cloth(a,vamp(a)+dh,r) for a in (j*TAU/36 for j in range(36))]
             for dh,r in ((-4,-.2),(-3.81,.52),(-.54,1.02),(.04,.91),(.21,-.08))],
             ['Storm','Jacket','MoonGold','DawnGold'],False)
    def inset(u,v,d):
        return cloth(.66*u*(.32+.68*v),16.4+(vamp(u*.66)-17.4)*v,.71+d)
    _silk(c,inset,10,15,'Jacket')
    for side in (-1,1):
        _edge(c,lambda t:inset(side,t,.08),16,.16,'DawnGold')
    for level in (.43,.57):
        _edge(c,lambda t:inset(2*t-1,level+.11*abs(2*t-1),.18),8,.27,'MoonGold')
    _edge(c,lambda t:inset(2*t-1,.7+.17*abs(2*t-1),.12),10,.29,'DawnGold')
    _edge(c,lambda t:cloth(sign*1.51,40+t*45,.11),28,.2,'Mantle')
    if sign>0:
        for highpoint in (65,71):
            c.loft([[cloth(a,highpoint+x+2*sin(a),d) for a in (j*TAU/24 for j in range(24))]
                    for x,d in ((-1,-.23),(-.94,.45),(.74,.44),(1.04,-.21))],
                   ['DawnGold','Leather','MoonGold'],False)
    c.finish()


def _sleeve(bones, suf, sign):
    shoulder, elbow, hand = (bones[n+suf] for n in ('upperarm','lowerarm','hand'))
    fore = (elbow-hand).normalized()
    upper = (shoulder-elbow).normalized()
    bend = (elbow-hand).length
    h = bend + (shoulder-elbow).length
    c = _Cut('Equinox_Sleeve'+suf)
    shape = [(-1.7,4.05,3.94),(-.9,4.33,4.07),(3.3,4.71,4.5),(4.5,5.11,4.9),
             (6.1,5.9,5.52),(9,5.51,5.38),(bend-12,6.52,6.26),
             (bend-6,6.97,6.59),(bend,6.22,6.01),(bend+6,6.89,6.63),
             (bend+13,7.34,6.92),(h-8,7.92,7.66),(h-2,8.75,8.24),
             (h+2.65,8.34,7.84),(h+5.41,6.53,6.78),(h+7.2,4.4,4.6),(h+8,2.25,2.56)]
    folds = [(6.3,.51,1.72,1.05,1),(9.1,1.32*sign,2,1.1,1.3),
             (13,1.34,-2.87,.85,1.42),(bend-8,sign,2.56,.68,1.25),
             (bend-4,sign,2.25,1.14,1.04),(bend,0,-1.25,.86,1.2),
             (bend+3,1.43,1.25,1.27,1.18),(bend+7.6,-.12,-2.28,.76,1.61),
             (bend+14,-.7,2.3,.72,1.63),(h-6,.75,-2.6,.48,1.25)]

    def cloth(a,t,pad=0):
        center = hand+fore*t if t < bend else elbow+upper*(t-bend)
        if t>h:
            center -= Y*(sign*(t-h)*.18)
        axis = fore.lerp(upper,max(0,min(1,.5+(t-bend)/20))).normalized()
        v = axis.cross(X).normalized()
        u = v.cross(axis)
        rx,ry = _ease(shape,t)
        r = min(1,max(0,(t-3)/2))*.53*(_crease(a,t,folds)+.18*sin(5*a+t*.13)+.08*sin(9*a-t*.21))+pad
        return center+u*((.84*rx+r)*cos(a))+v*((.87*ry+r)*sin(a))

    levels = [-1.7,-.9,1.22,3.25,4.3]+[5.26+i*1.01 for i in range(int((h+.1-5)/1.01))]
    levels += [h+.5,h+2.65,h+4.4,h+5.41,h+6.43,h+7.2,h+8]
    c.loft([[cloth(i*TAU/22,t) for i in range(22)] for t in levels],['Wax' if t<bend-4 else 'Pearl' for t in levels])
    def wrap(t,depth,slope=0):
        return [cloth(a,t+slope*cos(a-sign*1.44),depth) for a in (j*TAU/32 for j in range(32))]
    c.loft([wrap(t,r) for t,r in ((-1.66,-.21),(-1.24,.69),(.31,.61),(2.97,.62),(3.3,-.21))],
           ['DawnGold','MoonGold','Jacket','DawnGold'],False)
    c.loft([wrap(bend+t,r,2.85) for t,r in ((-9,-.2),(-8.71,.35),(-3,1.13),(-2.22,1.1),(-2.02,-.3))],
           ['DawnGold','Jacket','MoonGold','Storm'],False)
    def guard(u,v,d):
        return cloth(sign*(1.05+.93*u*(1-.46*abs(2*v-1))),
                     2.6+v*(bend-6)+1.4*(1-abs(u)),.72+d)
    _silk(c,guard,12,13,'Jacket')
    for s in (-1,1):
        _edge(c,lambda t:guard(s,t,.03),14,.19)
    for level in (.32,.48):
        _edge(c,lambda t:guard(2*t-1,level+.21*abs(2*t-1),.09),14,.29,'Mantle')
    c.loft([wrap(h+t,r) for t,r in ((-15,-.2),(-14.4,.53),(-11,.74),(-6,1.26),(-5.1,-.26))],
           ['MoonGold','Jacket','Mantle','DawnGold'],False)
    if sign<0:
        _sprig(c,lambda x,z,d:cloth(-1.56+.67*x,h-10.1+4.85*z,1.12+d))
    c.finish()


def _doublet(bones):
    hip = bones['pelvis']
    shoulder = (bones['upperarm_r']+bones['upperarm_l'])*.5
    high = shoulder.z-hip.z
    c = _Cut('Equinox_Doublet')
    # Smooth underlayer between the leg openings.
    c.loft([_ring(hip+V((x,0,z)),X,Y,rx,ry,24,.91) for z,x,rx,ry in
            ((-10,-1,6.1,10.4),(-7,-1.1,9.1,15.86),(-1,-.75,10.27,16.34),
             (5,-.55,9.9,15.78),(9,-.48,9.8,15.3))],'Pants')
    cut = [(-7,10.67,17.49),(-3,11.67,17.89),(3,11.29,17.61),(9,10.72,15.46),
           (13,10.15,14.3),(17,10.09,14.43),(23,10.92,15.32),
           (high-16,11.62,17.71),(high-8,12.44,19.2),(high,12.04,19.54),
           (high+4,10.48,18.97),(high+6,9.12,17.44),(high+7.7,7.45,13.14),
           (high+8.83,6.28,7.12)]

    def body(a,z,d=0):
        rx,ry = _ease(cut,z)
        ease = (.53*sin(3*a+.67*z)+.29*cos(5*a+.88*z))*exp(-.012*(z-17)**2)
        drift = .18*sin(11*a+.05*z)+.09*cos(15*a-.27*z)
        x = hip.x+(shoulder.x-hip.x)*max(0,min(1,z/high))
        return V((x+(rx+d+ease+drift)*cos(a),hip.y+(ry+d+ease+drift)*sin(a),hip.z+z))

    c.loft([[body(TAU*i/40,z) for i in range(40)]
            for z in [i*1.25-7 for i in range(50)]+[high+7.7,high+8.83]],'Storm')
    # The lapels frame a pleated ivory shirt and cross above the sash.
    def insert(u,v,d):
        return body(u*(.6-.36*v+.26*sin(pi*v)),high+6.5-v*(high-3.9),.52+d)
    _silk(c,insert,22,31,'Pearl')
    for s in (-1,1):
        def lapel(u,v,d):
            z = high+7-v*(high-2.2)-1.37*u
            spread = .62+.36*sin(pi*v)-.35*v
            return body(s*(spread+.345*u-.074*abs(2*v-1)),z,
                        d+1.06+.6*(1-u*u)+.44*sin(pi*v))
        _silk(c,lapel,10,31,'Jacket','Mantle')
        _edge(c,lambda t:lapel(-1,t,.08),28,.26)
        _edge(c,lambda t:lapel(.84,t,.12),28,.15,'DawnGold')
        _edge(c,lambda t:lapel(.18+.52*cos(pi*t),t*.28+.32,.19),14,.34,'Mantle')
        # Side and back tailoring follows the curvature of the waist.
        for offset,colour in ((1.3,'Mantle'),(2.3,'Jacket')):
            _edge(c,lambda t:body(s*(offset+.14*sin(pi*t)),10+t*(high-9),.18),28,.41,colour)
        for angle in (.08,.19):
            _edge(c,lambda t:insert(s*angle,t,.15),23,.14,'Ivory')
    # Turned standing collar. Offset with the neck and open below the chin.
    def neck(a,h,r):
        center = bones['neck_01']+V((h*.16,0,h-.56))
        return center+V(((r+.31)*cos(a),r*sin(a),-2.46*max(0,cos(a))**5))
    c.loft([[neck(TAU*i/40,z,r) for i in range(40)]
            for z,r in ((-5.2,7.77),(-1.4,7.28),(3.51,6.56),(4,6.74),(4.24,6.28),
                        (3.91,5.22),(-4.7,4.97),(-5.2,7.77))],
           ['Jacket','Storm','DawnGold','MoonGold','Pearl','Storm','Jacket'],False)
    _edge(c,lambda t:neck(t*TAU,.54,7.36),44,.29,'Mantle')
    # Gather the cravat under a small cut stone.
    for s in (-1,1):
        def tie(u,v,d):
            a = s*(.11+.23*v+.14*u)
            return body(a,high+3.45-(13+3.5*abs(u+.28)+(2 if s<0 else 0))*v,
                        1.4+d+.29*cos(pi*u)+.91*sin(pi*v))
        _silk(c,tie,8,13,'Mantle')
        _edge(c,lambda t:tie(-1+2*t,1,.09),8)
    _jewel(c,body(0,high+1.95,2.41),V((1,0,.17)),Z,.83)
    # Waist cincher and diagonal sash. No rigid pockets obstruct the leg swing.
    for h,r,w,dye in ((10.5,2.45,3.05,'Mantle'),(8.5,2.98,1.84,'Leather')):
        def band(a,v,d):
            return body(a,h+w*v+1.63*sin(a+.53)+.34*cos(3*a+v),r+d+.26*cos(a))
        c.loft([[band(i*TAU/48,v,d) for i in range(48)]
                for v,d in ((-1,-r-.1),(-.93,.24),(0,.15),(.92,.26),(1,-r-.1),(-1,-r-.1))],dye,False)
        for s in (-1,1):
            _edge(c,lambda t:band(t*TAU,s*.89,.29),48,.18,'DawnGold')
    _jewel(c,body(-.58,8.42,3.41),V((.91,-.42,0)),Z,.97)
    for k in range(2):
        _edge(c,lambda t:body(-.51+1.48*t,8.13+3.71*t-(5.52+k*2.58)*sin(pi*t),3.14+1.24*sin(pi*t)),
              24,.17 if k else .24,'MoonGold' if k else 'DawnGold')
    c.finish()
    _tails(body)


def _tails(body):
    c = _Cut('Equinox_Split_coattails')
    for side in (-1,1):
        # Split along the side seam and spine. Keeping each panel over its own
        # thigh lets the projected skin follow both strides independently.
        def skirt(u,v,d):
            a = side*(.98+.77*u+(.38-.14*u)*v)
            reach = 32+11*(1-abs(u-.21))+(6 if side<0 else 0)
            top = body(a,8.81,1.83)
            x = 1.16+cos(a)*(14.61+4.62*v)-v*v*6.67
            y = sin(a)*(22+6*v)
            wave = sin(5*u+1.08*v)+.47*cos(8*u-.71*v)
            p = top.lerp(V((x,y,top.z-reach)),v)
            return p+V((cos(a),sin(a),0))*(wave*1.13*v+d+2.67*sin(pi*v)**.83)
        _silk(c,skirt,24,18,'Pearl','Mantle')
        _edge(c,lambda t:skirt(-1,t,.07),18,.31,'DawnGold')
        _edge(c,lambda t:skirt(2*t-1,1,.05),24,.32,'MoonGold')
        _edge(c,lambda t:skirt(2*t-1,.91,.14),24,.74,'Mantle')
        _sprig(c,lambda x,z,d:skirt(.08+.43*x,.67-.116*z+.053*abs(x),.19+d),'Mantle')
        def tail(u,v,d):
            a = side*(2.42+.64*u+.13*v)
            top = body(a,9.4,1.64)
            reach = 54+16*(1-abs(u-.08))+(4 if side>0 else 0)
            x = -19-7*v-6*cos(u*1.5)
            y = side*(17.9-12*u+4.82*v)
            p = top.lerp(V((x,y,top.z-reach)),v)
            return p+V((cos(a),sin(a),0))*(v*1.43*sin(5.6*u-.97*v)+d)
        _silk(c,tail,24,20,'Jacket','Mantle')
        for s in (-1,1):
            _edge(c,lambda t:tail(s,t,.06),24,.29,'DawnGold')
        _edge(c,lambda t:tail(2*t-1,1,.1),24,.37,'MoonGold')
        _edge(c,lambda t:tail(2*t-1,.88,.18),24,1.09,'Mantle')
        _edge(c,lambda t:tail(2*t-1,.8,.18),24,.34,'Pearl')
        _sprig(c,lambda x,z,d:tail(.02+.61*x,.59-.15*z+.059*abs(x),.21+d))
        for s in (-1,1):
            _edge(c,lambda t:tail(.02+s*(.73*sin(pi*t)+.023),.74-.48*t,.21),
                  20,.19,'Mantle')
        # Long contrasting sash ends lift away from the back as they taper.
        def streamer(u,v,d):
            a = side*(1.68+.17*u)
            top = body(a,10.37,2.81)
            reach = (59 if side<0 else 48)-6.2*u
            end = V((-28+4.39*u,side*(38+1.97*u),top.z-reach))
            return top.lerp(end,v)+V((7*sin(pi*v),side*(3.16*sin(pi*v)+d),.84*cos(3*u)))
        _silk(c,streamer,6,18,'Mantle','Pearl')
        for s in (-1,1):
            _edge(c,lambda t:streamer(s,t,.15),18,.18)
        _edge(c,lambda t:streamer(2*t-1,.89,.11),6,.51,'Ivory')
    c.finish()


def _half_cape(bones):
    """One shoulder floats over the sleeve. The trailing edge avoids the spine."""
    c = _Cut('Equinox_Half_mantle')
    shoulder = bones['upperarm_r']
    # Cut lines are measured from the clavicle, front to back. The saddle arcs
    # over the shoulder head, the longer back point falls across the scapula.
    lines = [
        (0,(11,5,6),(15.8,5,-1.5),(17.4,6,-6)),
        (.13,(9,7,6),(15.6,14,-1),(16.2,16,-11.5)),
        (.24,(6,9,7),(12,21,.5),(12,26,-12.5)),
        (.36,(4,10,7.86),(7,25,3),(8.4,33,-12)),
        (.5,(0,10,8.7),(0,26,4),(-1.81,37,-16)),
        (.61,(-4,9,8.42),(-7,25,3),(-11,32,-18)),
        (.75,(-7,7,7.95),(-12,18,.52),(-16,22,-27)),
        (.86,(-9,4,7.4),(-14.67,12,-1),(-18.36,14,-20)),
        (1,(-10,-.75,6.46),(-15.4,-1,-.86),(-16.3,-6,-11))]
    def drape(u,v,d):
        f = .5+.5*u
        for row,next_row in zip(lines,lines[1:]):
            if f<=next_row[0]:
                break
        t = (f-row[0])/(next_row[0]-row[0])
        first,arch,last = [V(a).lerp(V(b),t) for a,b in zip(row[1:],next_row[1:])]
        p = first.lerp(arch,v).lerp(arch.lerp(last,v),v)
        p += (arch-(first+last)*.5)*(1.94*v*(1-v))
        n = V((cos(pi*f),sin(pi*f),2.4*(1-v)**2)).normalized()
        p += n*(d+v*(.82*sin(21*f+v)+.61*sin(43*f-v)))
        p += Z*(1.24+1.11*sin(pi*f))*sin(pi*v)
        return shoulder+V((0,-19,0))+p
    _silk(c,drape,42,16,'Jacket','Mantle',.43)
    def facing(u,v,d):
        return drape(u,.68+v*.29+.07*sin(4*pi*u)*(1-v),.46+d)
    _silk(c,facing,42,5,'Mantle')
    for p,w,dye in ((0,.27,'DawnGold'),(.28,.19,'Ivory'),(1,.31,'MoonGold')):
        _edge(c,lambda t:facing(2*t-1,p,.16),42,w,dye)
    for side in (-1,1):
        _edge(c,lambda t:drape(side,t,.22),18,.33,'MoonGold')
    _jewel(c,drape(.01,.54,.66),V((-.09,1,.81)),Z,.85)
    _sprig(c,lambda x,z,d:drape(.638+.217*x,.447-.18*z,.39+d))
    # Three pairs of inward-turning feathers form the seed crest.
    for side in (-1,1):
        for k in range(3):
            _edge(c,lambda t:drape(.04+side*(.09+t*(.23-.052*k)),
                                  .41+.083*k-.14*t*t,.52),11,.27 if k else .4,
                  'DawnGold' if k else 'Pearl')
    _edge(c,lambda t:drape(2*t-1,.034,.29),40,.23,'MoonGold')
    c.finish()


def dress(bones):
    from portrait import palette
    palette.update(Pearl='ecefe9',Storm='141e37')
    _doublet(bones)
    _half_cape(bones)
    for suffix, sign in (('_l',-1),('_r',1)):
        _sleeve(bones,suffix,sign)
        _leg(bones,suffix,sign)
        _boot(bones,suffix)
