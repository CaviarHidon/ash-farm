"""Walk-in ground floors for civic parcels. Dimensions use ny_services._Lot.

Daylight enters through the lost side glazing. Keep the central aisle clear
from the street through the first bay, including in front of closed shutters.
"""
from math import cos, sin, tau
from random import Random


def lookout(p,cx,cy):
    """A radio watch cabin above the refugee tents. Climb the old cargo ramps."""
    def box(mat,x,y,z,w,d,h,rot=(0,0,0)):
        p.box(mat,cx+x,cy+y,z,w,d,h,rot)
    def beam(mat,a,b,w):
        p.beam(mat,(cx+a[0],cy+a[1],a[2]),(cx+b[0],cy+b[1],b[2]),w)
    def rail(a,b):
        u,v,z = a
        x,y,t = b
        for h in (.49,1.08):
            beam("rust",(u,v,z+h),(x,y,t+h),.075)
        for k in range(5):
            s = k/4
            box("steel",u+(x-u)*s,v+(y-v)*s,z+(t-z)*s+.53,.082,.082,1.14)

    # The second flight doubles back beside the first. Both 2.1 m landings
    # have a clear turn and the lower platform remains open on the west.
    lo,hi = -13.4,-4.95
    levels = (.15,3.84,7.53,11.22)
    route = [(-15.15,1,.08)]
    for i,(z,t) in enumerate(zip(levels,levels[1:])):
        s = (-1)**i
        a,b = (lo,hi) if s==1 else (hi,lo)
        route.extend(((a,s,z),(b,s,t)))
        pts = [(cx+x,cy+y,h-d) for d in (0,.16)
               for x,y,h in ((a,s-.99*s,z),(b,s-.99*s,t),(b,s+.99*s,t),(a,s+.99*s,z))]
        p.mesh("tread",pts,[(0,1,2,3),(7,6,5,4)]+[(j,j+4,(j+1)%4+4,(j+1)%4) for j in range(4)])
        for v in (s*.07,s*1.93):
            rail((a,v,z),(b,v,t))
            beam("old_paint",(a,v,z+.04),(b,v,t+.04),.072)
        u = b+s*1.05
        box("steel",u,0,t-.11,2.1,4,.22)
        for v in (-1.93,1.93):
            rail((b,v,t),(u+s,v,t))
        if i<2:
            rail((u+s,-1.93,t),(u+s,1.93,t))
            route.extend(((u,s,t),(u,-s,t)))
        else:
            rail((u+s,-1.93,t),(u+s,-.36,t))
    for u in (lo-1.94,lo,hi,hi+1.94):
        for v in (-1.93,1.93):
            box("rust",u,v,3.71 if u<=lo else 5.52,.16,.16,7.53 if u<=lo else 11.16)
            box("concrete_dark",u,v,.24,.52,.52,.48)
    route.extend(((-3.88,1,11.22),(-2.3,1,11.22),(.06,1,11.22)))
    p.d.entry("lookout",*(p.at((cx+u,cy+v,z)) for u,v,z in route))
    # Low armoured sills, missing glass and a roof pitched away from the door.
    for s in (-1,1):
        box("painted",0,2.3*s,11.75,4.82,.2,1.06)
        box("steel",0,2.3*s,13.75,4.82,.23,.37)
        for u in (-2.3,-.51,2.3):
            box("rust",u,2.3*s,12.92,.16,.2,1.55)
        box("steel",2.3*s,0,13.77,.2,4.71,.33)
    box("painted",2.3,0,11.75,.2,4.61,1.06)
    box("ink",-2.3,-1.31,12.45,.2,2.02,2.47)
    box("warm",-2.36,1,13.59,.34,1.5,.08)
    box("rust",0,0,14.08,6.7,6.5,.32,(3,-4,0))
    box("old_paint",0,-2.43,11.81,4.24,.1,.31)
    beam("wood",(-1.93,-2.44,12.25),(-.27,-2.44,13.7),.17)
    beam("steel",(0,0,13.81),(-1,0,21),.15)
    box("signal",-1,0,21,.46,.46,.43)
    box("wood",.27,-1.65,12.09,3.47,.92,.14)
    for u in (-1.16,1.69):
        box("steel",u,-1.65,11.64,.14,.81,.86)
    box("olive",1.18,-1.76,12.46,1.07,.63,.6)
    box("ink",1.18,-1.43,12.46,.99,.05,.49)
    box("warm",1.12,-1.39,12.56,.57,.04,.092)
    for i in range(4):
        box("zinc",.89+i*.18,-1.37,12.33,.1,.14,.1)
    box("paper",-.37,-1.65,12.17,1.03,.72,.014,(0,0,7))
    box("rust",-.48,-1.66,12.19,.61,.04,.015,(0,0,-18))
    box("wood",-.56,-.64,11.52,.63,.64,.6)
    box("steel",-.56,-.29,11.89,.66,.082,.88)
    box("olive",1.75,1.3,11.6,.84,1.33,.76)
    for v in (.96,1.62):
        box("rust",1.75,v,11.62,.88,.08,.79)


def _breach(p, x, front, z, r):
    """Blackened gouge, a flaking lip, a snapped reinforcing bar and spall."""
    profile = [(.96+.23*r.random())*(.65 if i%3==0 else 1) for i in range(14)]
    for n, (mat, size) in enumerate((("soot",1.09),("shale",.79),("fissure",.53))):
        y = front-.024-.015*n
        pts = [(x+size*rad*cos(i*tau/14),y,z+.89*size*rad*sin(i*tau/14))
               for i,rad in enumerate(profile)]
        p.mesh(mat,pts+[(x,y,z)],[(14,i,(i+1)%14) for i in range(14)])
    p.beam("rust",(x-.31,front-.08,z+.53),(x-.26,front-.13,z-.09),.053)
    p.beam("rust",(x-.26,front-.13,z-.09),(x-.09,front-.37,z-.45),.053)
    p.beam("steel",(x+.11,front-.08,z-.68),(x+.26,front-.21,z+.17),.049)
    for i in range(5):
        a = r.uniform(-1.1,1.1)
        p.box(("basalt","floor","shale")[i%3],x+a,front-r.uniform(.1,1.3),
              .09,r.uniform(.17,.53),.28,.2,(12,17,41*i))


def _lamp(p,x,y,z):
    p.box("dark",x,y,z,1.68,.41,.13)
    p.box("warm",x,y,z-.076,1.43,.24,.04)


def shell(p,kind,wall,trim,x,front,back,width,height,opening=3,lintel=3.15):
    """Four load-bearing walls with a clear threshold and actual window gaps."""
    r = Random(round(p.x*109+p.y*37))
    mid = (front+back)/2
    depth = back-front
    p.box("shop_floor",x,mid,.014,width,depth,.052)
    p.box(wall,x,back-.19,height/2,width,.38,height)
    p.box(wall,x,front+.19,(height+lintel)/2,opening,.38,height-lintel)
    p.box("dark",x,front+.06,lintel,opening+.41,.73,.2)
    _lamp(p,x,front-.19,lintel-.11)
    inside = min(6,depth-1.47)
    if kind=="control_tower":
        inside = 4.33   # Approach the console without standing inside it.
    p.entry(kind,(x,front-2.8,0),(x,front,.04),(x,front+inside,.04))
    for s in (-1,1):
        jamb = x+s*(opening/2+.046)
        p.box(wall,x+s*(width+opening)/4,front+.19,height/2,
              (width-opening)/2,.38,height)
        p.box(trim,jamb,front+.09,lintel/2,.24,.67,lintel)
        p.box("old_paint",jamb,front-.267,1.24,.22,.045,1.26)
        for i in range(3):
            p.box("ink",jamb,front-.304,.84+.38*i,.23,.051,.16,(0,s*23,0))
        p.box("tread",x+s*(opening/2-.22),front,.051,.24,.96,.024)
        # The firehouse opens internally into its drying tower to the west.
        if kind=="fire" and s<0:
            continue
        u = x+s*(width/2-.21)
        for z,h in ((.47,.94),((height+2.88)/2,height-2.88)):
            p.box(wall,u,mid,z,.42,depth-.76,h)
        p.box(trim,u,mid,.965,.54,depth-.7,.096)
        bays = max(1,round((depth-.76)/4.15))
        spacing = (depth-.76)/bays
        for i in range(bays+1):
            y = front+.38+i*spacing
            p.box(wall,u,y,1.9,.48,.49,1.98)
            if i==bays:
                break
            if r.random()<.39:
                p.beam("wood",(u-.24*s,y,.98),(u-.24*s,y+spacing,2.86),.18)
            else:
                p.beam("steel",(u,y+spacing*.5,.92),(u,y+spacing*.49,2.92),.091)
        # Interior skirting and the old queue line on the worn floor.
        p.box("grease",u-s*.235,mid,.176,.07,depth-.82,.26)
        p.box("old_paint",x+1.18*s,mid,.047,.073,depth-1.96,.014)
    flank = r.choice((-1,1)) if kind!="hospital" else 1
    _breach(p,x+flank*(width+opening)*.32,front,1.26,r)
    # One dead cable arcs in front of the surviving lintel, out of reach.
    wire = [(x-opening*.63+t*opening*1.26,front-.48,lintel+.21-.45*4*t*(1-t))
            for t in (0,.17,.37,.57,.78,1)]
    for a,b in zip(wire,wire[1:]):
        p.beam("rubber",a,b,.053)
    for i in range(1 if depth<8 else 3):
        y = front+depth*(i+.5)/(1 if depth<8 else 3)
        p.box("steel",x,y,height-.088,width-.72,.23,.16)
        _lamp(p,x+(-1)**i*1.7,y,height-.22)
    # Salvaged instructions and loose papers gathered where the wind stops.
    for i in range(6):
        p.box("paper" if i%3 else "bone",x+r.uniform(-1.8,1.8),mid+r.uniform(-1,1),
              .055+i*.003,.26,.36,.005,(0,0,r.randrange(180)))


def _board(p,x,y,z,title,trim="old_paint",width=6):
    p.box("dark",x,y,z,width,.2,1.16)
    p.box(trim,x,y-.123,z+.53,width,.04,.062)
    p.sign("paper",title,x,y-.128,z,min(.55,width/(len(title)+1)))


def _bench(p,x,y,w,trim):
    p.box(trim,x,y,.56,w,.66,.13)
    p.box(trim,x,y-.32,.91,w,.126,.72,(-8,0,0))
    for s in (-1,1):
        p.box("steel",x+s*w*.38,y,.26,.13,.57,.52)


def _cot(p,x,y,blanket,high=False):
    levels = (.53,1.84) if high else (.68,)
    for u in (-1.07,1.07):
        for v in (-.44,.44):
            p.box("steel",x+u,y+v,levels[-1]/2+.19,.086,.086,levels[-1]+.38)
    for z in levels:
        p.box("dark",x,y,z,2.19,1.06,.154)
        p.box("canvas",x,y,z+.14,2.09,.96,.16)
        p.box(blanket,x-.32,y+.03,z+.248,1.34,1.04,.074)
        p.box("paper",x+.76,y,z+.28,.49,.72,.16,(0,0,-8))


def _counter(p,x,y,w,trim):
    p.box(trim,x,y,.59,w,.97,1.16)
    p.box("wood",x,y,1.19,w+.28,1.07,.14)
    p.box("steel",x,y-.51,.23,w,.08,.21)
    p.box("ink",x+.22*w,y,1.55,.76,.18,.59,(9,0,0))
    p.box("patina",x+.22*w,y-.104,1.53,.68,.03,.46,(9,0,0))
    p.box("paper",x-.15*w,y-.24,1.29,.62,.4,.06,(0,0,17))


def _cargo(p,x,y,z,trim):
    p.box(trim,x,y,z+.58,1.65,1.26,1.16)
    for u in (-.53,.53):
        p.box("steel",x+u,y,z+.58,.096,1.32,1.205)
    p.box("paper",x+.16,y-.65,z+.68,.36,.05,.29)


def public(p,kind,trim):
    """Triage, temporary school, precinct and shelter share the city frame."""
    if kind=="hospital":
        _board(p,0,11.47,2.64,"TRIAGE    /    03",trim,8)
        _counter(p,0,8.3,5.7,"white")
        for w,h in ((1.28,.41),(.41,1.28)):
            p.box("oxblood",0,7.76,.69,w,.06,h*.62)
        for s in (-1,1):
            for i in range(3):
                y = -1.7+i*4.1
                x = s*6.71
                _cot(p,x,y,"patina" if i!=1 else "olive")
                # Oxygen bottle, valve and overhead tracks for hanging screens.
                p.tube("painted",(x+1.66,y,.08),(x+1.66,y,1.28),.22)
                p.tube("brass",(x+1.66,y,1.28),(x+1.66,y,1.46),.098)
                p.box("steel",x,y+1.5,3.41,5.5,.074,.19)
                if s==1 and i==0:
                    continue
                p.box("canvas",x+s*.96,y+1.5,1.93,2.86,.058,2.86)
                p.box("patina",x+s*.96,y+1.5,1.22,2.92,.078,.22)
    elif kind=="school":
        p.box("wood",0,11.46,1.77,10.81,.22,2.65)
        p.box("ink",0,11.32,1.77,10.51,.094,2.38)
        p.sign("paper","DAYS   SINCE   RAIN",0,11.24,2.28,.52)
        for n in range(15):
            x = -2.62+n*.36
            if n%5==4:
                p.beam("paper",(x-1.55,11.23,1.29),(x-.13,11.23,1.82),.039)
            else:
                p.box("paper",x,11.24,1.54,.058,.042,.67,(0,n%4-2,0))
        for s in (-1,1):
            for i in range(3):
                y = -.7+2.94*i
                for j in range(2):
                    x = s*(3.57+5.25*j)
                    p.box("wood",x,y,.85,3.54,.83,.11)
                    for u in (-1.46,1.46):
                        p.box("rust",x+u,y,.435,.12,.67,.87)
                    _bench(p,x,y-.81,3,trim if j==0 else "wood")
        _counter(p,-2.3,8.44,3.72,"wood")
    elif kind=="police":
        _board(p,0,11.46,2.49,"DISPATCH    /    911",trim,8.7)
        _counter(p,0,6.55,8,trim)
        for s in (-1,1):
            _counter(p,s*7.5,-2.7,4.81,"steel")
            # Holding cages with a missing gate at the near end.
            x = s*8.57
            for z in (.25,2.97):
                p.box("dark",x,3,z,7.78,.19,.24)
            for i in range(13):
                p.box("steel",x+s*(i*.42-1.34),3,1.56,.093,.11,2.84)
            p.box("concrete_dark",x-s*3.76,7.4,1.78,.22,8.8,3.56)
            _bench(p,x,9,5.41,"wood")
    else:
        _board(p,0,11.43,2.63,"BEDS    /    48",trim)
        _counter(p,1.33,8.72,4.7,"olive")
        for s in (-1,1):
            for i in range(4):
                _cot(p,s*7.4,-3.74+3.58*i,"olive" if i%2 else "rust",True)
                _cargo(p,s*10.12,-3.85+3.58*i,.05,"wood")
            p.box("canvas",s*5.34,1.4,2.59,.09,11.27,1.39)


def fire(p):
    _board(p,2,11.43,3.78,"LADDER   42","oxblood",9)
    for i in range(7):
        x = -1.3+1.1*i
        p.box("steel",x,10.91,1.44,1.06,1.19,2.88)
        p.box("oxblood",x,10.27,1.38,.94,.12,2.47)
        p.box("brass",x+.29,10.18,1.25,.096,.1,.28)
        p.box("ink",x,10.19,2.18,.68,.08,.18)
    # Ladder on trestles, rolled hoses and the brass pole in the tower.
    for x in (6.73,7.81):
        p.beam("rust",(x,-3,.54),(x,7,2.43),.18)
        p.box("steel",x,6,1.1,.22,.61,2.2)
        p.box("steel",x,-2,.38,.22,.61,.76)
    for i in range(16):
        p.box("zinc",7.27,-3+i*.65,.54+i*.65*.189,1.08,.095,.09)
    p.tube("brass",(-11,-3,0),(-11,-3,6),.128,12)
    for i in range(4):
        x = -11.45+i*2.39
        for y,radius,mat in ((7,.98,"steel"),(6.93,.86,"oxblood"),(6.86,.38,"ink")):
            p.tube(mat,(x,y+.38,1.19),(x,y,1.19),radius,12)


def utility(p,kind,trim):
    label = {"water":"WELL  03", "waste":"FILTER  02", "power":"GRID  04"}[kind]
    _board(p,-9.65,10.06,3.7,label,trim)
    _counter(p,-9.65,8.26,4.74,trim)
    for s in (-1,1):
        x = -9.65+3.42*s
        p.tube("rust",(x,-7,5.3),(x,10.4,5.3),.31)
        for i in range(3):
            y = -4.11+4.18*i
            p.box("concrete",x,y,.21,2.35,2.74,.43)
            if kind=="power":
                p.box("steel",x,y,1.91,2,2.32,3.06)
                for j in range(4):
                    p.box("ink",x,y-1.21,1.1+.31*j,1.64,.14,.14)
                for u in (-.55,.55):
                    p.tube("ceramic",(x+u,y,3.44),(x+u,y,4.44),.21)
                    p.beam("rubber",(x+u,y,4.43),(x,y,5.27),.13)
                p.box("signal" if i==1 else "old_paint",x,y-1.21,2.83,.41,.12,.12)
            elif kind=="water":
                p.tube("patina",(x,y,.4),(x,y,5.3),.54)
                p.tube("rust",(x,y,1.27),(x,y,1.54),.81)
                p.tube("steel",(x,y,1.48),(x,y-1.11,1.48),.19)
                p.tube("oxblood",(x,y-1,1.48),(x,y-1.17,1.48),.47,10)
                p.tube("paper",(x,y,2.91),(x,y-.65,2.91),.33,10)
                p.beam("ink",(x,y-.68,2.91),(x-.21,y-.68,3.05),.046)
            else:
                p.tube("olive",(x,y,.4),(x,y,3.44),1.06,12)
                for z in (.59,3.2):
                    p.tube("rust",(x,y,z),(x,y,z+.16),1.13,12)
                p.tube("steel",(x,y,3.43),(x,y,5.3),.38)
                p.box("old_paint",x,y-1.05,1.91,.87,.11,.57)


def market(p):
    _board(p,0,11.73,2.41,"RATIONS","olive")
    for s in (-1,1):
        _counter(p,s*5,9.12,5.82,"wood")
        for i in range(3):
            _cargo(p,s*(8.91+i*1.91),10.18,.04,"wood" if i else "olive")
        for i in range(4):
            x = s*(3.54+.46*i)
            p.tube("brass" if i%2 else "olive",(x,9,1.25),(x,9,1.72),.16)


def depot(p):
    _board(p,-6.6,11.3,3.16,"COLD  CHAIN","patina")
    for s in (-1,1):
        u = -6.6+5.68*s
        for i in range(3):
            y = -1.5+5.4*i
            for dx in (-1.89,1.89):
                p.box("rust",u+dx,y,2.67,.19,.19,5.34)
            for j in range(3):
                z = .18+j*1.75
                p.box("steel",u,y,z,4,1.68,.22)
                if (i+j+s)%3:
                    _cargo(p,u+.84,y,z+.12,"olive" if j==2 else "wood")
                _cargo(p,u-.84,y,z+.12,"rust" if i==1 else "wood")
        p.box("old_paint",u,4,5.88,.39,15.3,.47)
    p.box("rust",-6.6,3,5.57,11.91,.53,.37)
    p.box("old_paint",-5.2,3,5.15,1.34,.96,.78)
    p.beam("steel",(-5.2,3,4.91),(-5.2,3,3.42),.058)
    p.tube("brass",(-5.2,2.79,3.48),(-5.2,3.21,3.48),.28)


def assembly(p,title,station):
    if station:
        _board(p,0,11.2,3.83,title,"brass",12)
        # Abandoned ticket windows and a stopped concourse clock.
        for s in (-1,1):
            _counter(p,s*6.3,8.7,6.84,"patina")
            for i in range(3):
                x = s*(3.21+i*3.17)
                p.box("brass",x,8.36,2.19,.11,.11,1.94)
                p.box("ink",x,8.36,3.46,1.32,.26,.79)
                p.sign("paper",str(i+1 if s<0 else i+4),x,8.19,3.46,.48)
                _bench(p,s*7.51,-1.7+2.8*i,6.78,"wood")
            p.box("brass",s*6.3,8.36,3.11,7.36,.24,.13)
        p.box("brass",0,2.8,4.62,.15,.31,1.29)
        for y,r,mat in ((2.7,1.01,"brass"),(2.64,.89,"paper")):
            p.tube(mat,(0,3,3.94),(0,y,3.94),r,16)
        for x,z in ((-.31,4.43),(.75,3.92)):
            p.beam("ink",(0,2.6,3.94),(x,2.6,z),.084)
    else:
        _board(p,0,11.21,4.13,"EMERGENCY  COUNCIL","brass",13)
        p.box("wood",0,8.6,.21,16.8,4.7,.39)
        p.box("rust",0,6.98,.28,15.6,1,.47)
        p.box("wood",0,7.4,1.01,15.61,1.29,1.36)
        for i in range(-3,4):
            p.box("oxblood",2.24*i,9.2,1.36,1.37,.23,1.94)
            p.beam("dark",(i*2.24,7.4,1.67),(i*2.24+.13,7.75,2.14),.062)
        for s in (-1,1):
            for i in range(4):
                _bench(p,6.6*s,-2.36+i*2.18,8.42,"wood")
            p.box("painted",s*9.87,10.8,2.74,1.61,.16,4.46,(0,s*6,0))
            p.box("brass",s*9.87,10.6,2.74,.31,.16,4.46,(0,s*6,0))
        p.box("oxblood",0,1,.069,3.56,10.58,.044)


def theatre(p):
    p.box("wood",0,8,.49,21.76,5.78,.94)
    p.box("brass",0,5.1,.96,21.92,.21,.12)
    p.box("ink",0,10.71,3.22,15.88,.25,4.54)
    p.box("canvas",0,10.56,3.25,13.83,.18,3.75)
    p.sign("ink","S H E L T E R   /   9",0,10.44,3.33,1.07)
    for s in (-1,1):
        for i in range(8):
            # Remaining folds of the curtain, torn progressively shorter.
            h = 4.74-max(0,3-i)*(.69 if s<0 else .32)
            p.tube("oxblood" if i%2 else "rust",(s*(5.61+i*.59),7.15,5.68-h),
                   (s*(5.11+i*.59),7.39,5.68),.43)
        for j in range(4):
            for i in range(6):
                if (j==2 and i>3) or (s<0 and i==2 and j==1):
                    continue
                x,y = s*(2.32+1.36*i),-3.85+j*2.12
                p.box("oxblood",x,y-.39,.64,1.08,.22,1.21,(-8,0,0))
                p.box("shale",x,y,.54,1.08,.84,.22)
        for i in range(7):
            p.box("warm" if (i+s)%3 else "soot",s*(.84+1.38*i),5.31,1.06,.46,.16,.22)
        p.box("old_paint",s*1.36,-.98,.063,.09,11.95,.028)
    for i in range(4):
        p.box("wood",0,3.64+i*.41,.11+i*.21,2.93,.44,.22)


def airport(p,code):
    """Landside and runway entrances, a baggage hall and the tower's radio room."""
    p.box("shop_floor",-7,29,.014,104,27,.052)
    for u in (-58.75,44.75):
        p.box("concrete",u,29,2.4,.5,27,4.8)
    for s in (-1,1):
        y = 29+s*13.5
        p.entry("airport" if s>0 else "airside",(0,y+s*4,0),(0,y,.04),(0,y-s*7,.04))
        p.box("concrete",-7,y,4.13,104,.55,1.34)
        _lamp(p,0,y+s*.24,3.39)
        for j in (-1,1):
            # Open clerestory runs between the surviving concrete piers.
            span = 42 if j==1 else 56
            p.box("concrete",j*(3+span/2),y,.53,span,.56,1.06)
            for i in range(span//7+1):
                x = j*(3+7*i)
                p.box("concrete",x,y,2.21,.69,.87,4.42)
                if 0<i<span//7:
                    p.beam("steel",(x,y,1),(x-j*2.3,y,3.6),.14)
        for i in range(4):
            x = (i+1)*s*8.5
            p.box("steel",x,29,4.66,.28,26.73,.26)
            _lamp(p,x,26,4.47)
            _lamp(p,x,33,4.47)
            _counter(p,x,23.81,6.3,"painted" if code=="JFK" else "patina")
            _board(p,x,24.16,3.83,code+"   /   "+str(4+s*i),"old_paint",4.9)
            _bench(p,x,35.32,5.6,"steel")
            if i!=1:
                _cargo(p,x-1.52,28.37,.05,"olive")
    _board(p,0,29,4.09,code+"  /  ALL FLIGHTS GROUNDED","old_paint",16)
    # The carousel was used to sort supply crates after flights ceased.
    for x in (-47,-20,20):
        p.box("rubber",x,30.71,.52,9.73,3.15,.95)
        for j in range(10):
            p.box("steel",x-4.28+j*.95,30.71,1,.9,3.07,.12)
        for j in (-1,0,1):
            _cargo(p,x+j*2.9,30.61,1.08,"painted" if j==0 else "wood")
    shell(p,"control_tower","concrete","old_paint",60,23.32,30.68,7.36,4.63)
    _counter(p,60,29.3,4.52,"steel")
    _board(p,60,30.12,2.57,code+"  /  TWR","old_paint",5.1)
    for i in range(3):
        p.box("ink",58.27+i*.69,29.19,1.64,.64,.21,.67)
        p.box("patina",58.27+i*.69,29.06,1.65,.53,.076,.54)


def stadium(p):
    p.entry("stadium",(0,-33.3,0),(0,-29.62,0),(0,-16,.092))
    p.box("concrete_dark",0,-24.4,4.9,12,11.5,.76)
    for s in (-1,1):
        x = 5.05*s
        p.box("concrete",x,-24.4,2.28,.66,11.4,4.56)
        p.box("old_paint",x,-30.16,1.42,.62,.18,1.84)
        _lamp(p,2.42*s,-26.12,4.42)
        for i in range(4):
            _bench(p,s*17.84,-6+i*3.1,6.46,"wood")
        p.box("steel",s*17.84,-1.41,3.81,7.56,13.51,.19,(0,s*7,0))
        for dx in (-3.48,3.48):
            for y in (-7.5,4.71):
                p.box("rust",s*17.84+dx,y,1.9,.16,.16,3.8)
    _board(p,0,-30.29,4.66,"GATE    04","old_paint",11)
