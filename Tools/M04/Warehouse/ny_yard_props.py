"""Weathered courtyard details. Local +X runs along the boundary of the lot."""
from math import cos, degrees, sin, tau


def draw(d, r, x, y, angle, kind):
    """Place one cluster on the raised yard in city metres."""
    c,s = cos(angle),sin(angle)

    def p(u,v,z=0):
        return x+c*u-s*v,y+s*u+c*v,.106+z

    def box(mat,u,v,z,w,h,t,yaw=0):
        d.block(mat,p(u,v,z),(w,h,t),rot=(0,0,degrees(angle)+yaw))

    def stone(u,v,size):
        a = r.random()*tau
        ring = [p(u+size*cos(a+i*tau/5),v+.76*size*sin(a+i*tau/5))
                for i in range(5)]
        # Turn the crest with the skirt so each side follows the angular break.
        crest = [p(u+size*(i*cos(a)-j*sin(a)),v+size*(i*sin(a)+j*cos(a)),size*z)
                 for i,j,z in ((.38,-.17,.56),(.09,.31,.4),(-.39,-.13,.81))]
        d.surface(r.choice(("shale","basalt","sandstone")),ring+crest,
                  [(0,1,5),(1,6,5),(1,2,6),(2,7,6),(2,3,7),(3,4,7),
                   (4,5,7),(4,0,5),(5,6,7)])

    def grass(u,v,size,n):
        # Pairs of folded, wind-bent blades. Stubble is visible from both sides.
        for i in range(n):
            a = tau*(i+r.random())/n
            dx,dy = size*cos(a),size*sin(a)
            h = size*r.uniform(.35,1.24)
            t = r.uniform(.45,.91)
            pts = [p(u+dx*k-dy*j,v+dy*k+dx*j,z) for k,j,z in
                   ((.2,-.11,0),(.2,.11,0),(.44,.04,h*.65),(t,0,h))]
            d.surface(r.choice(("brush","brush","straw")),pts,
                      [(0,1,2),(2,1,0),(0,2,3),(3,2,0)])

    def branch(nodes,n=3):
        # Taper the branch through shared cross sections at each crook.
        pts = [p(u+rad*cos(tau*i/n),v+rad*sin(tau*i/n),z)
               for u,v,z,rad in nodes for i in range(n)]
        faces = [(j+i,j+(i+1)%n,j+(i+1)%n+n,j+i+n)
                 for j in range(0,len(pts)-n,n) for i in range(n)]
        faces.append(tuple(range(len(pts)-n,len(pts))))
        d.surface("bark",pts,faces)

    if kind=="tree":
        h = r.uniform(3.35,4.95)
        lean = r.uniform(-.4,.4)
        trunk = [(0,0,0,.31),(.12,-.07,.25*h,.19),(-.06,.04,.49*h,.14),
                 (lean,.16,.74*h,.084),(lean-.19,.32,.89*h,.048),
                 (lean+.1,.41,h,.012)]
        branch(trunk,4)
        for i in range(4):
            u,v,z,_ = trunk[1+(i+1)//2]
            a = i*2.45+r.uniform(-.32,.32)
            reach = r.uniform(.92,1.57)
            dx,dy = reach*cos(a),reach*sin(a)
            knee = (.53*dx,.53*dy,z+.1*h,.06)
            branch([(u,v,z,.1),knee,(dx,dy,z+.17*h,.033),
                    (.91*dx-.16*dy,.91*dy+.16*dx,z+.25*h,.011)])
            branch([knee,(.58*dx+.36*dy,.58*dy-.36*dx,z+.23*h,.014)])
        grass(-.72,.31,.82,7)
        for i in range(2):
            stone(.37+i*.4,r.uniform(-.54,.39),r.uniform(.15,.38))

    elif kind=="wall":
        gap = r.uniform(-.55,.55)
        for side in (-1,1):
            end = 2.1*side
            h = r.uniform(1.21,1.83)
            box("concrete_dark",end,0,h/2,.4,.42,h)
            box("floor",end,0,h,.48,.51,.12)
            # Staggered brick courses step down towards the breach.
            stop = gap+side*.4
            rim = [(end,0),(stop,0),(stop,.26)]
            for i in range(1,4):
                u = stop+(end-stop)*i/4
                rim.extend(((u,rim[-1][1]),(u,.25+i*(h-.42)/3)))
            rim.append((end,h-.17))
            if side>0:
                rim.reverse()
            n = len(rim)
            pts = [p(u,v,z) for v in (.14,-.14) for u,z in rim]
            d.surface(r.choice(("shale","rust")),pts,
                      [tuple(reversed(range(n))),tuple(range(n,2*n))]+
                      [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
        knee = p(gap+.3,-.07,.41)
        d.beam("rust",p(gap+.48,0,.19),knee,.038)
        d.beam("rust",knee,p(gap-.1,-.16,.47),.038)
        for i in range(2):
            box(r.choice(("rust","shale")),gap+r.uniform(-.6,.6),
                r.uniform(-.68,-.22),.07,.31,.17,.14,r.uniform(-74,74))

    elif kind=="fence":
        for u in (-2.4,0,2.4):
            h = r.uniform(1.24,1.59)
            box("bark",u,0,h/2,.18,.18,h)
        for side in (-1,1):
            for z in (.37,1.04):
                broken = side>0 and z>1
                d.beam("wood",p(2.44*side,-.12,z),
                       p(.54 if broken else 0,-.12,.51 if broken else z),.085,.17)
        for i in (-2,-1,1):
            u = i*.89
            box(r.choice(("wood","bark")),u,-.19,.71,.17,.08,r.uniform(.92,1.39))
        grass(r.uniform(-1.8,1.8),.48,.68,8)

    elif kind=="utility":
        box("concrete_dark",0,0,.16,2.71,1.58,.32)
        if r.random()<.6:
            h = r.uniform(1.64,2.23)
            d.tube("rust",p(-.43,0,.32),p(-.43,0,h),.66,8)
            for z in (.51,h-.19):
                band = [p(-.43+.677*cos(tau*i/8),.677*sin(tau*i/8),t)
                        for t in (z,z+.08) for i in range(8)]
                d.surface("steel",band,[(i,(i+1)%8,8+(i+1)%8,i+8) for i in range(8)])
            d.tube("dark",p(-.43,0,h),p(-.43,0,h+.14),.23,6)
        else:
            box("steel",-.43,0,1.22,1.37,.83,1.8)
            box("floor",-.43,0,2.14,1.53,.94,.12)
            box("rust",-.43,-.431,1.22,1.24,.05,1.6)
            box("ink",-.43,-.47,1.58,.72,.048,.35)
            box("old_paint",-.43,-.5,1.58,.49,.024,.15)
            for i in range(3):
                box("dark",-.43,-.47,.68+i*.11,.56,.04,.041)
        d.beam("rust",p(.1,0,.98),p(.91,0,.98),.2)
        d.beam("steel",p(.83,0,.32),p(.83,0,1.09),.21)
        box("oxblood",.83,0,1.13,.41,.105,.09,r.uniform(-50,50))
        grass(1.41,.29,.51,5)

    elif kind=="scrub":
        grass(-.16,.06,r.uniform(.45,.79),12)
        grass(.37,.18,.48,7)
        for i in range(4):
            stone(r.uniform(-.52,.52),r.uniform(-.56,-.17),r.uniform(.09,.27))
    else:
        raise ValueError(f"Unknown yard prop {kind!r}")
