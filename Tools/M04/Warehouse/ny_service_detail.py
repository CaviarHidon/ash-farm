"""Non-colliding wear, fittings and props for the civic ground floors.

Coordinates in the tables use the same lot frame as ny_services. The entry
inventory supplies the actual threshold, including offsets on asymmetric lots.
Use narrow planar faces for stitching, enamel and chipped paint. Reserve solid
geometry for silhouettes, equipment and fixtures the player can walk around.
"""
from math import cos, sin, tau
from random import Random

import ny_civic_exteriors


# Threshold in the parent lot, original floor thickness, local scale.
_CITY = 26/28
_AIR = 106/108
_LOTS = {
    "hospital": (0,-7,.04,_CITY), "school": (0,-7,.04,_CITY),
    "police": (0,-7,.04,_CITY), "shelter": (0,-7,.04,_CITY),
    "theatre": (0,-7.5,.04,_CITY), "station": (0,-5.2,.04,_CITY),
    "cityhall": (0,-5.2,.04,_CITY), "fire": (2,-7,.04,_CITY),
    "depot": (-6.6,-3.9,.04,_CITY), "repairs": (5.7,-6,0,_CITY),
    "market": (0,7.15,.04,_CITY),
    "airport": (0,42.5,.04,_AIR), "control_tower": (60,23.32,.04,_AIR),
    "stadium": (0,-29.62,0,66/68),
    "quarantine": (1.53,-4.5,.075,1),
    "camp": (-3.24,0,.05,1), "lookout": (-2.3,1,11.22,1),
    **{kind: (-9.65,-7.5,.04,_CITY) for kind in ("power","water","waste")},
}


class _Set:
    def __init__(self,d,kind,x,y,z):
        self.d = d
        a,b,h,self.s = _LOTS[kind]
        self.origin = (x-a*self.s,y-b*self.s,z-h*self.s)
        self.r = Random(round(10973*x-17713*y))

    def at(self,x,y,z):
        u,v,t = self.origin
        return u+x*self.s,v+y*self.s,t+z*self.s

    def box(self,mat,x,y,z,w,depth,h,rot=(0,0,0)):
        self.d.block(mat,self.at(x,y,z),(w*self.s,depth*self.s,h*self.s),rot=rot)

    def line(self,mat,a,b,width):
        self.d.beam(mat,self.at(*a),self.at(*b),width*self.s)

    def pipe(self,mat,a,b,r,n=8):
        self.d.tube(mat,self.at(*a),self.at(*b),r*self.s,n)

    def sign(self,mat,word,x,y,z,h):
        self.d.sign(mat,word,self.at(x,y,z),h*self.s)

    def mesh(self,mat,points,faces):
        self.d.surface(mat,[self.at(*v) for v in points],faces)

    def face(self,mat,x,y,z,w,h,slant=0,slope=0):
        # The sloped version follows tilted seats and monitor glass.
        self.mesh(mat,[(x+u+v*slant,y+v*slope,z+v)
                       for u,v in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))],
                  [(0,1,2,3)])


def _bulletin(p,x,y,z,width,trim):
    """Torn evacuation notices with perforated edges, tape and rain streaks."""
    p.box("rust",x,y,z,width,.12,1.37)
    p.face("ink",x,y-.068,z,width-.1,1.28)
    for i in range(3):
        u = x+(i-1)*width*.29
        v = z+p.r.uniform(-.14,.14)
        w = width*.24
        lean = p.r.uniform(-.09,.09)
        p.face(("bone","paper","canvas")[i],u,y-.081,v,w,.83,lean)
        p.face(trim,u,y-.093,v+.225,w*.75,.13)
        for k in range(4):
            p.face("grease",u,y-.095,v+.036-.088*k,w*p.r.uniform(.44,.77),.029)
        p.face("old_paint",u-.06,y-.099,v+.41,.165,.083,.22)
        p.face("grease",u+.085,y-.098,v-.376,w*.142,.095,-.32)


def _spall(p,x,y,z,w,h):
    """Shattered plaster in front of a wall, with burnt streaks below."""
    points = [(p.r.uniform(.53,1.07)*cos(i*tau/13),
               p.r.uniform(.47,1.07)*sin(i*tau/13)) for i in range(13)]
    for k,(mat,f) in enumerate((("shale",1),("soot",.78),("fissure",.41))):
        t = y-.013*k
        p.mesh(mat,[(x+u*w*f,t,z+v*h*f) for u,v in points]+[(x,t,z)],
               [(13,i,(i+1)%13) for i in range(13)])
    for i in range(5):
        u = x+p.r.uniform(-.56,.56)*w
        v = z+p.r.uniform(.04,.47)*h
        p.mesh("soot",[(u-.045,y-.016,v),(u,y-.016,v-p.r.uniform(.81,1.21)*h),
                       (u+.075,y-.016,v+.09)],[(0,1,2)])


def _relay(p,x,y,z):
    """Surface-mounted breaker box. A hanging conduit ends at a broken clip."""
    p.box("steel",x,y-.131,z,.75,.288,1.05)
    p.face("ink",x,y-.292,z,.69,.95)
    p.face("patina",x,y-.307,z+.24,.57,.28)
    for i in range(5):
        p.face("brass" if i%2 else "zinc",x-.228+i*.113,y-.306,z-.24,.071,.21)
        p.face("warm" if i==0 else "rust",x-.228+i*.113,y-.312,z-.076,.052,.042)
    p.box("rust",x+.354,y-.456,z,.08,.42,.97,(0,0,-11))
    for u in (-.18,.09):
        p.pipe("rust",(x+u,y-.156,z+.49),(x+u,y-.156,z+1.75),.062,6)
    a = x-.27,y-.156,z-.46
    for v in ((-.19,-.28,-.96),(.21,-.35,-1.15),(.54,-.19,-.83)):
        b = x+v[0],y+v[1],z+v[2]
        p.line("rubber",a,b,.036)
        a = b


def _canopy(p,x,y,w,trim):
    # Riveted cap, alternating dead bulbs, patched edge and lean-to supports.
    for z in (3.73,4.76):
        p.box("rust",x,y-3.11,z,w+.12,.088,.069)
    for i in range(17):
        u = x+w*(i-8)/17
        p.face("brass" if i%3 else "steel",u,y-3.168,4.74,.061,.061)
        if abs(i-8)>3:
            p.face("warm" if i%3 else "ink",u,y-3.168,3.72,.193,.054)
    for s in (-1,1):
        p.box(trim,x+s*w*.47,y-1.48,3.51,.17,2.76,.165)
        p.line("rust",(x+s*w*.47,y-.26,2.56),(x+s*w*.47,y-1.37,3.51),.078)
        p.box("steel",x+s*w*.47,y-.1,2.51,.23,.23,.47)
    _spall(p,x+w*.399,y-3.173,4.43,.41,.19)


def _ceiling(p,x,y0,y1,z):
    """Exposed conduits held by a ladder tray, one of the cables torn loose."""
    for i in range(3):
        u = x+i*.176
        # End faces are inside masonry, upper strips hidden by the tray.
        section = [(u+.072*cos(j*tau/6),y,z+.072*sin(j*tau/6))
                   for y in (y0,y1) for j in range(2,8)]
        p.mesh(("rust","steel","dark")[i],section,
               [(j,j+6,j+7,j+1) for j in range(5)])
    for i in range(4):
        v = y0+(y1-y0)*(i+.45)/4
        p.mesh("steel",[(x+u,v+dv,z-.127) for u,dv in
                         ((-.22,-.065),(-.22,.065),(.56,.065),(.56,-.065))],
               [(0,1,2,3)])
        p.face("steel",x+.17,v-.065,z-.088,.78,.079)
        p.face("rust",x+.17,v-.06,z+.13,.074,.42)
    a = x,y0,z
    for t,dz in ((.16,-.28),(.28,-.37),(.39,-.31),(.52,0)):
        b = x-.11,y0+t*(y1-y0),z+dz
        p.mesh("rubber",[(v[0]+du,v[1],v[2]) for v,du in
                         ((a,-.022),(a,.022),(b,.022),(b,-.022))],
               [(0,1,2,3),(3,2,1,0)])
        a = b


def _screen(p,x,y,z):
    """Fading scan lines on the surviving status monitor."""
    p.face("ink",x,y,z,.604,.38,0,-.158)
    for i in range(5):
        u = p.r.uniform(.146,.35)
        t = .128-.061*i
        p.face("patina" if i else "old_paint",x-.24+u/2,y-.009-.158*t,z+t,u,.032,0,-.158)
        p.face("warm" if i==1 else "brass",x+.23,y-.011-.158*t,z+t,.036,.026,0,-.158)


def _counter(p,x,y,w,trim):
    _screen(p,x+.22*w,y-.135,1.53)
    for s in (-1,1):
        p.face("steel",x+s*(w/2-.08),y-.512,.72,.096,.79)
        p.face(trim,x+s*w*.33,y-.502,1,w*.264,.081)
    # Mechanical keyboard, salvaged radio handset and the laminated manifest.
    p.box("dark",x+.22*w,y-.331,1.294,.63,.203,.061)
    for i in range(3):
        p.mesh("zinc",[(x+.22*w+u,y-.39+.062*i+v,1.334) for u,v in
                      ((-.25,-.016),(.25,-.016),(.25,.016),(-.25,.016))],[(0,1,2,3)])
    p.box("olive",x-.346*w,y,1.394,.371,.311,.274)
    p.box("rubber",x-.346*w,y-.03,1.568,.453,.135,.099,(0,0,7))
    p.face("warm",x-.346*w,y-.168,1.42,.127,.042)


def _ward(p):
    # A replacement sign straddles the projecting rear pier at x=-1.
    p.box("ink",0,11.013,2.65,8.27,.24,1.231)
    p.box("oxblood",0,10.879,3.188,8.2,.06,.1)
    p.sign("paper","TRIAGE   /   03",0,10.873,2.65,.57)
    _counter(p,0,8.3,5.7,"oxblood")
    for s in (-1,1):
        _bulletin(p,5*s,11.54,1.96,2.37,"oxblood")
        # Trolley drawers, oxygen gauge and infusion stand at the aisle beds.
        u = 4.66*s
        v = 2.39
        p.box("white",u,v,.617,.82,.64,.948)
        p.box("steel",u,v,1.105,.9,.75,.064)
        for i in range(3):
            p.face("patina",u,v-.331,.339+.276*i,.716,.217)
            p.box("steel",u,v-.362,.385+.276*i,.28,.067,.042)
        for i in (-1,1):
            p.pipe("rubber",(u+i*.311,v-.32,.16),(u+i*.311,v-.173,.16),.119)
            p.pipe("ceramic",(u+i*.236,v,1.13),(u+i*.236,v,1.35),.085)
            p.pipe("oxblood",(u+i*.236,v,1.35),(u+i*.236,v,1.399),.088)
        for i in range(3):
            x,y = s*6.71,-1.7+i*4.1
            p.box("steel",x,y-.467,1.103,2.23,.079,.081)
            p.box("steel",x+.84,y+.48,1.61,.053,.057,1.96)
            p.box("steel",x+.692,y+.48,2.56,.37,.062,.066)
            p.box("paper",x+.54,y+.48,2.31,.244,.113,.44)
            p.face("patina",x+.54,y+.417,2.202,.213,.166)
            p.line("rubber",(x+.54,y+.48,2.11),(x+.327,y+.32,.95),.023)
            if i==0 and s>0:
                continue
            # The emergency partitions have stitched vertical folds.
            for j in range(7):
                q = x+s*.96+(j-3)*.395
                p.face("bone" if j%3 else "paper",q,y+1.447,1.94,.056,2.76,.012)
            p.face("soot",x+s*.96,y+1.44,2.33,.56,.49)
            p.sign("paper",f"{i*2+(1 if s<0 else 2):02}",x+s*.96,y+1.43,2.33,.251)


def _public(p,kind):
    trim = {"hospital":"oxblood","police":"painted","school":"ochre","shelter":"olive"}[kind]
    _canopy(p,0,-7,10,trim)
    _bulletin(p,-3.85,-7.07,1.73,1.49,trim)
    _relay(p,4.44,-7,1.53)
    _ceiling(p,-3.73,-6.64,11.61,3.204)
    # Mullions, loss of paint and successive rain marks below the second floor.
    for i in range(6):
        x = -11+4*i
        if kind=="hospital" and i<2:
            continue
        p.box("concrete_dark",x,-7.087,5.56,3.53,.35,.131)
        p.box("steel",x,-6.537,6.42,.112,.431,1.79,(0,9 if i==3 else 0,0))
        for j in range(3):
            h = p.r.uniform(.12,.67)
            p.face("soot",x+p.r.uniform(-1.1,1.1),-7.021,5.468-h*.5,.076,h,.093)
    if kind=="hospital":
        _ward(p)
    elif kind=="school":
        _counter(p,-2.3,8.44,3.72,"ochre")
        for s in (-1,1):
            _bulletin(p,s*7.28,11.531,1.95,2.77,"ochre")
            for i in range(3):
                x,y = s*3.57,-.7+2.94*i
                p.box("olive",x,y,.951,.6,.391,.083,(0,0,i*6))
                p.box("paper",x,y,.978,.586,.382,.024,(0,0,i*6))
                p.box("old_paint",x+.48,y,.927,.031,.336,.036,(0,0,-18))
    elif kind=="police":
        _counter(p,0,6.55,8,trim)
        _map(p,0,11.046,1.24,4.28,1.18)
        for s in (-1,1):
            _counter(p,s*7.5,-2.7,4.81,trim)
    else:
        _counter(p,1.33,8.72,4.7,trim)
        for s in (-1,1):
            for i in range(4):
                x,y = s*7.4,-3.74+3.58*i
                p.box("rust",x,y-.472,2.316,2.222,.09,.089)
                p.box("steel",x-.679,y-.507,.919,.073,.083,1.76)
                for j in range(3):
                    p.box("steel",x-.883,y-.507,.813+j*.352,.41,.061,.053)


def _map(p,x,y,z,w,h):
    """Enamel route diagram. Parallel lines diverge past the interchanges."""
    p.box("rust",x,y,z,w,.13,h)
    p.face("paper",x,y-.083,z,w-.13,h-.13)
    for i in range(7):
        p.face("bone",x+(i-3)*w*.121,y-.094,z,.022,h*.87,.15)
    for j,mat in enumerate(("oxblood","painted","olive")):
        def point(k,t):
            return x+(.105*k-.421)*w,y-.106-j*.009,z+((j-1)*.16+.097*t)*h
        line = [point(i,t) for i,t in enumerate((1,1,-1,-1,-1,0,0,j-1,j-1))]
        for a,b in zip(line,line[1:]):
            x0,v,z0 = a
            x1,_,z1 = b
            p.mesh(mat,[(x0,v,z0-.029),(x1,v,z1-.029),(x1,v,z1+.029),(x0,v,z0+.029)],
                   [(0,1,2,3)])
        for a,b,c in line[1::2]:
            p.face("ink",a,b-.029,c,.118,.117)
            p.face("paper",a,b-.037,c,.063,.063)


def _case(p,x,y,z,mat):
    """Riveted suitcase with a handle and a loose baggage label."""
    p.box(mat,x,y,z+.316,.952,.41,.603)
    for s in (-1,1):
        p.box("grease",x+s*.307,y,z+.315,.063,.435,.646)
        p.face("brass",x+s*.307,y-.233,z+.451,.09,.109)
    p.box("dark",x,y,z+.653,.282,.09,.089)
    p.face("paper",x-.11,y-.222,z+.42,.163,.218,.26)
    p.face("oxblood",x-.11,y-.237,z+.37,.163,.037,.26)


def _dial(p,x,y,z,r):
    for i in range(12):
        a = tau*i/12
        t = .72 if i%3==0 else .78
        pts = [(x+r*(s*sin(a)+w*cos(a)),y,z+r*(s*cos(a)-w*sin(a)))
               for w,s in ((-.024,t),(.024,t),(.024,.875),(-.024,.875))]
        p.mesh("ink",pts,[(0,1,2,3)])
    p.pipe("brass",(x,y,z),(x,y-.103,z),r*.089,10)


def _assembly(p,station):
    for s in (-1,1):
        # Classical portico bases, bronze collars and weathered ticket boards.
        for u in (2.15,4.5,7.5):
            x = s*u
            p.pipe("concrete_dark",(x,-8,.89),(x,-8,1.14),.77,10)
            p.pipe("brass",(x,-8,1.19),(x,-8,1.27),.645 if x!=4.5 else .716,10)
            if x!=4.5:
                p.pipe("concrete",(x,-8,9.32),(x,-8,9.59),.764,10)
                p.pipe("brass",(x,-8,9.24),(x,-8,9.34),.651,10)
        _bulletin(p,5.44*s,-5.28,2.45,2.43,"painted" if station else "oxblood")
        _spall(p,6.43*s,-5.733,7.18,1.56,2.3)
        _ceiling(p,4.28*s,-4.77,11.43,4.88)
        for i in range(3 if station else 4):
            x,y,w = (7.51*s,-1.7+2.8*i,6.78) if station else (6.6*s,-2.36+2.18*i,8.42)
            for j in (-1,1):
                p.box("dark",x+j*.38*w,y-.421,.857,.111,.168,.868,(-8,0,0))
                p.face("brass",x+j*.38*w,y-.48,1.18,.072,.078)
            for j in range(3):
                t = .686+j*.183
                p.face("grease",x,y-.405+.14*(t-.91),t,w,.022)
    if station:
        _dial(p,0,2.624,3.94,.98)
        _dial(p,0,-8.78,14.36,1.94)
        _map(p,0,11.49,1.94,4.45,2.28)
        for s in (-1,1):
            _counter(p,6.3*s,8.7,6.84,"brass")
            _case(p,s*5.141,1.16,.644,"olive" if s>0 else "rust")
            # Half-closed rolling grille, teller slot and departure tags.
            for i in range(2):
                u = s*(4.79+3.17*i)
                n = p.r.choice((2,3,4,7))
                p.box("dark",u,8.44,3.07-.082*n,3.06,.118,.164*n)
                for j in range(n):
                    p.face("steel",u,8.368,2.99-.164*j,3,.116)
                p.box("brass",u,8.14,1.31,.933,.37,.099)
                p.face("ink",u,8.147,.673,1.17,.403)
                p.face("old_paint",u,8.135,.75,.821,.084)
                p.face("brass",u,8.135,.593,.61,.041)
    else:
        # Shallow relief of a sun behind the old Manhattan street grid.
        for mat,y,r in (("brass",10.96,1.02),("patina",10.86,.954),("brass",10.766,.683)):
            p.pipe(mat,(0,y+.63,2.419),(0,y,2.419),r,28)
        for i in range(24):
            a = i*tau/24
            p.mesh("brass",[(r*cos(t),10.842,2.419+r*sin(t))
                            for r,t in ((.713,a-.059),(.917,a),(.713,a+.059))],[(0,1,2)])
        for i,t in enumerate((.33,.59,.41,.93,.62,.68,.43)):
            p.box("ink",(i-3)*.142,10.74,2.15+t/2,.118,.074,t)
        for i in range(-3,4):
            x = i*2.24
            p.box("brass",x,6.72,1.127,2.08,.122,.873)
            p.face("wood",x,6.646,1.127,1.97,.762)
            p.face("grease",x,6.634,1.127,1.72,.565)
            p.face("wood",x,6.62,1.127,1.64,.485)
            p.box("dark",x,7.07,1.791,.911,.21,.214)
            p.face("brass",x,6.951,1.793,.793,.133)
            p.box("paper",x+.63,7.26,1.72,.43,.599,.059,(0,0,7*i))
            p.pipe("rubber",(x+.13,7.75,2.14),(x+.14,7.81,2.19),.071,6)
        for s in (-1,1):
            p.box("brass",s*1.635,1,.102,.078,10.55,.029)
            for i in range(12):
                p.box("ochre",s*1.47,-3.38+i*.811,.104,.139,.139,.029,(0,0,45))
            for i in range(4):
                x = s*(2.37+i*1.58)
                p.box("wood",x,11.47,1.84,1.47,.29,3.61)
                p.face("grease",x,11.3,1.84,1.27,3.19)
                p.face("wood",x,11.284,1.84,1.16,3.075)


def _theatre(p):
    _canopy(p,0,-7.5,8,"brass")
    for s in (-1,1):
        # Torn one-sheets under the marquee, fading neon and dead sockets.
        _bulletin(p,5.5*s,-8.988,2.26,2.195,"oxblood")
        for i in range(3):
            x = s*(5.5+3*i)
            p.box("brass",x,-9.27,8.91,.28,.082,4.7)
            for j in range(5):
                p.face("fault_amber" if j!=i else "soot",x,-9.331,7.05+.91*j,.126,.783)
        for j in range(10):
            x = s*(.42+.87*j)
            p.box("warm" if j%4 else "ink",x,-12.23,5.054,.228,.201,.202)
        _spall(p,7.64*s,-12.189,6.44,.932,.517)
        # Piped upholstery follows the original eight-degree seat rake.
        for row in range(4):
            for i in range(6):
                if (row==2 and i>3) or (s<0 and i==2 and row==1):
                    continue
                x,y = s*(2.32+1.36*i),-3.85+row*2.12
                for mat,w,h,depth in (("grease",.966,1.083,.519),("rust",.868,.988,.531)):
                    p.face(mat,x,y-depth,.64,w,h,0,.14054)
                p.face("brass",x,y-.493,.978,.257,.119,0,.14054)
                p.face("grease",x,y-.503,.981,.149,.043,0,.14054)
                if i==0:
                    p.box("wood",x-s*.516,y+.076,.751,.12,.793,.128)
                    p.box("steel",x-s*.516,y+.332,.48,.097,.093,.57)
        # Speaker cabinets flank a ripped and tied-back fire curtain.
        x = s*4.406
        p.box("ink",x,6.104,1.914,1.243,.882,1.897)
        for h,r in ((1.61,.426),(2.435,.282)):
            p.pipe("steel",(x,5.67,h),(x,5.59,h),r,12)
            p.pipe("dark",(x,5.58,h),(x,5.541,h),r*.858,12)
            p.pipe("ink",(x,5.56,h),(x,5.517,h),r*.421)
        for i in range(7):
            x = s*(4.36+.39*i)
            z = 4.37+p.r.uniform(-.37,.65)
            p.mesh("oxblood" if i%2 else "rust",
                   [(x-.236,6.74,5.647),(x-.153,6.489,z+.141),
                    (x+.068,6.58,z),(x+.233,6.77,5.647)],[(0,1,2,3),(3,2,1,0)])
    # Damaged footlights, rusty overhead rig and hanging spot barrels.
    for z in (5.07,5.47):
        p.box("dark",0,4.62,z,18.6,.084,.084)
    for i in range(16):
        p.line("rust",(-9.3+i*1.16,4.62,5.07+i%2*.4),(-8.14+i*1.16,4.62,5.47-i%2*.4),.061)
    for i in (-3,-2,-1,1,2,3):
        x = 1.834*i
        p.box("rust",x,4.62,5.314,.091,.107,.894)
        p.pipe("dark",(x,4.313,4.995),(x,4.885,4.642),.233,8)
        p.pipe("warm" if i%2 else "steel",(x,4.887,4.642),(x,4.91,4.63),.177)
    for side in (-1,1):
        _spall(p,4.67*side,10.436,4.527,1.481,.605)
        p.box("brass",4.781*side,5.089,.49,6.51,.117,.073)
    for i in range(4):
        p.box("brass",0,3.401+i*.41,.196+i*.21,2.92,.063,.043)


def _terminal(p):
    # Long-halted split-flap boards beside the grounded flights banner.
    for s in (-1,1):
        _ceiling(p,4.05*s,15.81,42.18,4.47)
        for i in range(4):
            x = (i+1)*s*8.5
            _counter(p,x,23.81,6.3,"old_paint")
            _case(p,x-1.583,35.38,.636,"ink" if i%2 else "rust")
        x = 5.32*s
        p.box("dark",x,29,2.533,4.83,.24,1.933)
        p.face("steel",x,28.86,2.53,4.66,1.783)
        for i in range(6):
            z = 3.242-.282*i
            p.face("ink",x,28.844,z,4.56,.261)
            for j in range(12):
                u = x-2.034+.342*j
                p.face("brass" if i%3 else "paper",u,28.831,z,p.r.uniform(.09,.269),.091)
            p.face("signal" if i==2 else "oxblood",x+1.924,28.831,z,.409,.117)
        for j in range(3):
            _case(p,s*(2.449+1.09*j),29.21,.058,("olive","painted","rust")[j])
        # Damaged mullions and the buckled tinted glazing at the outer gates.
        for j in range(4):
            x = s*(6.5+7*j)
            p.box("steel",x,15.49,2.24,.111,.154,2.464,(0,7 if j==2 else 0,0))
            p.box("brass",x,15.203,1.076,6.91,.15,.111)
            _spall(p,x,15.204,.625,1.218,.421)


def _works(p,kind):
    trim = {"power":"ochre","water":"patina","waste":"olive"}[kind]
    _canopy(p,-9.65,-7.5,9.4,trim)
    _relay(p,-13.45,-7.5,1.54)
    _counter(p,-9.65,8.26,4.74,trim)
    for s in (-1,1):
        x = -9.65+s*3.42
        for i in range(3):
            y = -4.11+4.18*i
            if kind=="water":
                _dial(p,x,y-.672,2.91,.327)
                p.face("grease",x,y-1.183,1.48,.168,.167)
            elif kind=="power":
                for j in range(3):
                    p.face("old_paint",x-.26+.26*j,y-1.174,2.434,.121,.239,.42)
                    p.face("grease",x-.52+.52*j,y-1.179,.812,.291,.086)
            else:
                p.face("ink",x,y-1.121,1.91,.635,.137)
                p.face("oxblood",x,y-1.132,1.91,.127,.393)


def build(d,kind,x,y,z):
    """Called once per doorway. Dress both terminal entrances from landside."""
    if kind not in _LOTS:
        return
    p = _Set(d,kind,x,y,z)
    ny_civic_exteriors.build(p,kind)
    if kind in ("hospital","school","police","shelter"):
        _public(p,kind)
    elif kind=="theatre":
        _theatre(p)
    elif kind in ("station","cityhall"):
        _assembly(p,kind=="station")
    elif kind=="airport":
        _terminal(p)
    elif kind in ("power","water","waste"):
        _works(p,kind)
    elif kind=="control_tower":
        _counter(p,60,29.3,4.52,"old_paint")
        _relay(p,62.72,23.32,1.57)
    elif kind=="camp":
        # Seat the bags on the dirt so the bay with no groundsheet also works.
        _case(p,2.382,1.43,.04,p.r.choice(("rust","olive","ink")))
    elif kind=="lookout":
        _case(p,1.714,1.15,11.988,"rust")
        # Wall chart above the radio desk, facing back toward the ramp.
        p.box("wood",.84,-2.126,13.11,2.116,.14,1.136)
        p.box("paper",.84,-2.041,13.11,2.024,.045,1.024)
        for i in range(5):
            p.box("olive",.345+i*.291,-2.008,13.15,.039,.028,.817,(0,-17,0))
        p.line("oxblood",(.074,-1.98,12.917),(1.67,-1.98,13.211),.062)
    elif kind=="quarantine":
        _map(p,-.89,4.104,1.384,2.66,1.129)
        _relay(p,-1.246,-4.52,1.66)
    elif kind=="stadium":
        for s in (-1,1):
            for i in range(5):
                p.face("ink",5.05*s,-30.27,.798+i*.323,.514,.129,.41)
            p.box("brass",5.05*s,-30.21,3.024,.54,.27,.54)
            p.box("warm",5.05*s,-30.388,3.024,.392,.09,.394)
    elif kind=="market":
        for s in (-1,1):
            _screen(p,5*s+1.28,8.985,1.53)
            for i in range(4):
                x = s*(3.54+.46*i)
                p.face("paper",x,8.827,1.504,.194,.192)
                p.face("oxblood",x,8.816,1.556,.18,.038)
            _bulletin(p,s*3.42,7.08,2.02,1.54,"olive")
    elif kind=="fire":
        _spall(p,-4.91,-7.89,2.98,2.14,2.08)
        _relay(p,-1.5,-7.06,1.58)
        _ceiling(p,4.14,-6.57,11.41,5.76)
        for i in range(7):
            x = -1.3+1.1*i
            for j in range(3):
                p.face("grease",x,10.193,.445+j*.137,.683,.051)
            p.face("brass",x,10.134,2.18,.478,.111)
    elif kind=="depot":
        _relay(p,-11.12,-3.92,1.59)
        _bulletin(p,-1.462,-4.054,1.84,2.19,"ochre")
        for s in (-1,1):
            for i in range(3):
                for j in range(3):
                    u,v,t = -6.6+5.68*s,-2.361+i*5.4,.181+1.75*j
                    p.face("old_paint",u,v,t,1.626,.131)
                    p.face("ink",u-.34,v-.018,t,.274,.091)
    elif kind=="repairs":
        p.box("steel",9.62,10.519,2.474,6.445,.301,1.665)
        p.box("grease",9.62,10.339,2.474,6.26,.084,1.47)
        for i in range(9):
            u = 7.02+.643*i
            p.box("zinc",u,10.261,2.693,.08,.084,p.r.uniform(.373,.974),(0,i-3,0))
            p.box("rust",u,10.194,2.306,.129,.076,.41)
