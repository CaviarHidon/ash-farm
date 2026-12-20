"""Close-range trade fittings on the existing work bays, in local metres."""
from math import cos, sin, tau


def dress(style,p,q):
    from ny_room_detail import _drape, _ledge, _rim, _vessel, _wire

    if style==25:
        # Fired pots cooling on the kiln, sprung door and damper below.
        for i,mat in enumerate(("ochre","ceramic","patina","rust")):
            _vessel(q,-.78+.48*i,-1.21,2.03,.16,.29+.12*(i%2),mat,"canvas")
        _ledge(q,"steel",0,-1.5,.425,1.49,.19,.065)
        for x in (-.78,.78):
            for h in (.62,1.31):
                _ledge(q,"dark",x,-1.48,h,.19,.12,.11)
        q.dial("paper",0,-1.50,1.42,.16)
        _rim(q,"brass",0,-1.51,1.42,.18,.14,.025)
        _wire(q,"ink",[(0,-1.55,1.42),(.087,-1.55,1.49)],.022)
        for x in (-.12,.11):
            _wire(p,"rust",[(x,-1.27,1.27),(x*2.9,-1.41,1.24),
                            (x*3.1,-1.41,1.11),(x,-1.41,.95)],.047)
    elif style==26:
        # Alternating picks and a chevron sample passing under the shuttle.
        for i,mat in enumerate(("olive","rust","canvas","oxblood")):
            p.panel(mat,0,-1.037,.75+.055*i,2.30,.044)
        for i in range(8):
            x=(i-3.5)*.28
            for j in range(2):
                z=1.03+.114*j
                _wire(p,"painted" if j else "oxblood",
                      [(x-.14,-1.05,z),(x,-1.05,z+.11),(x+.14,-1.05,z)],.048)
        p.box("wood",0,-1.101,1.39,2.53,.088,.093)
        p.box("brass",.43,-1.189,1.43,.51,.106,.077,(0,0,8))
        _drape(q,"patina",-.41,-1.34,.51,.96,.52,.388,4)
    elif style==27:
        for i in range(4):
            p.box("wood" if i%2 else "canvas",-.91,-.62,.967+.094*i,
                  1.02+.05*i,.237,.094,(0,0,4-3*i))
        # Saw teeth project beyond the base disc.
        for i in range(16):
            a=tau*i/16
            p.mesh("steel",[(r*cos(t),-.745,1.21+r*sin(t))
                            for t,r in ((a,.34),(a+.23,.41),(a+.35,.34))],
                   [(0,1,2),(2,1,0)])
        p.box("brass",.88,-.49,.948,.19,.85,.056)
        p.box("steel",.72,-.886,.956,.51,.051,.07)
        for i in range(12):
            p.mat("ink",.93,-.79+.056*i,.979,.074 if i%3==0 else .04,.009)
    elif style==28:
        for i,mat in enumerate(("rust","olive","ochre","painted","oxblood")):
            x=.51*(i-2)
            p.panel("paper",x,-.756,1.134,.27,.213)
            p.panel(mat,x,-.762,1.153,.206,.11)
            p.panel("ink",x,-.766,1.069,.119,.018)
            _wire(p,"steel",[(x+u,-.57,z) for u,z in
                             ((-.215,1.32),(-.17,1.56),(0,1.61),(.17,1.56),(.215,1.32))])
            for j in range(3):
                p.panel(mat,x+.117*(j-1),-.033,1.645-.031*j,.041,.11+.07*j)
        for x in (-1.32,1.32):
            p.box("wood",x,-.65,.95,.078,.69,.06)
            p.box("zinc",x,-.945,.962,.163,.16,.084)
            p.box("rust",x,-1.074,.963,.161,.108,.073)
    elif style==29:
        # Two rubber suction cups linked by a handle on the inclined front sheet.
        def glass(x,t,depth):
            return (x,-1.351+.42262*t-.90631*depth,.79+.90631*t+.42262*depth)
        for x in (-.72,.18):
            for mat,d,r in (("rubber",.044,.177),("ochre",.073,.123)):
                p.mesh(mat,[glass(x+r*cos(tau*i/12),r*sin(tau*i/12),d)
                            for i in range(12)],[tuple(range(12))])
            p.beam("steel",glass(x,0,.065),glass(x,0,.21),.079)
        p.beam("ochre",glass(-.75,0,.21),glass(.21,0,.21),.083)
        for t in (-.46,.44):
            _wire(p,"zinc",[glass(x,t,.04) for x in (-1.18,.65)],.023)
        _vessel(q,1.13,-.57,.92,.125,.31,"patina")
        q.mat("painted",-.46,-.544,.928,1.61,.838)
        for i in range(7):
            q.mat("zinc",-1.16+.23*i,-.544,.934,.009,.832)
        q.box("steel",-.72,-.44,.961,.081,.79,.044,(0,0,-35))
    elif style==30:
        for i in range(7):
            for j in range(4):
                p.panel("brass",.42*(i-3),-.593,.389+.47*j,.265,.038)
        for i,(x,h,w) in enumerate(((-.8,.34,.83),(.11,.51,.84),(.74,.27,.38),(-.72,.21,.54))):
            z=.34 if i==3 else 0
            _ledge(p,"canvas" if i%2 else "ochre",x,-.57,z+h,w,.564,h)
            p.panel("paper",x+.04,-1.143,z+h*.55,w*.46,h*.42)
            p.panel("ink",x+.04,-1.15,z+h*.55,w*.28,.024)
            for s in (-1,1):
                p.panel("rust",x+s*w*.36,-1.14,z+h/2,.023,h)
                p.mat("rust",x+s*w*.36,-.856,z+h+.003,.023,.559)
        _vessel(q,-1.14,-.57,.92,.087,.185,"ink")
    elif style==31:
        for x in (-.89,.89):
            p.panel("zinc",x,-.908,1.476,.075,1.019)
            for h in (1.147,1.723):
                _ledge(p,"brass",x,-.917,h,.247,.108,.092)
        for i in range(6):
            p.panel("ink",.215*(i-2.5),-.963,1.43,.122,.077+.017*(i%3))
            p.mat("ink",-.22,-.79+.081*i,.935,.665-.058*(i%3),.037)
        p.mat("rust",.363,-.58,.934,.344,.423)
        for i in range(7):
            for j in range(3):
                q.panel("paper",.43*(i-3),-.634,.457+.48*j,.29,.087)
                q.panel("ink",.43*(i-3),-.64,.457+.48*j,.178,.024)
        _vessel(p,1.203,-.613,.92,.149,.349,"ink")
    elif style==32:
        # Waypoints, contour lines and a pair of rolled field charts.
        path=[(-1.32,.61),(-.87,.89),(-.42,.83),(-.19,1.22),(.71,1.41),(.82,1.81),(1.29,1.68)]
        _wire(p,"painted",[(x,-.305,z) for x,z in path],.052)
        for x,z in path:
            p.dial("oxblood",x,-.31,z,.061)
        for x,z in ((-.87,1.5),(.81,.96)):
            _wire(p,"ochre",[(x+.30*cos(tau*i/6),-.25,z+.194*sin(tau*i/6))
                             for i in range(7)],.018)
        for x in (-1.1,1.14):
            q.drum("paper",x,-.31,.92,1.79,.118)
            q.dial("oxblood",x,-.433,1.31,.065)
    elif style==33:
        _rim(p,"steel",0,-1.782,1.56,.139,.087,.05)
        p.dial("ink",0,-1.828,1.56,.088)
        p.dial("painted",.038,-1.831,1.599,.028)
        p.box("dark",.145,-1.309,1.927,.211,.254,.135)
        p.panel("zinc",.145,-1.444,1.927,.153,.091)
        _wire(p,"rubber",[(.31,-1.5,1.51),(.41,-1.58,1.32),(.43,-1.63,1.07),(.32,-1.64,.97)],.029)
        for x in (-.315,.315):
            p.panel("brass",x,-1.538,1.57,.032,.572)
        for x in (-1.42,1.42):
            p.beam("steel",(x,0,2.35),(x,-.17,2.35),.034)
        _wire(p,"steel",[(-1.42,-.16,2.35),(0,-.179,2.29),(1.42,-.16,2.35)])
        for i in range(5):
            x=.53*(i-2)
            z=2.08+.022*abs(i-2)
            p.panel("paper",x,-.19,z,.41,.462)
            p.panel("soot",x,-.198,z+.024,.36,.356)
            p.dial("zinc",x,-.204,z+.066,.068)
            p.panel("zinc",x,-.208,z-.063,.217,.096)
            p.panel("wood",x,-.216,z+.222,.048,.102)
    elif style==34:
        for i in range(6):
            for j in range(3):
                x,z=.45*(i-2.5),.4+.55*j
                p.panel("painted" if (i+j)%2 else "olive",x-.081,-.56,z-.038,.16,.201)
                for k in range(3):
                    p.panel("ink",x+.096,-.558,z+.022-.053*k,.15-.021*((i+k)%3),.022)
                p.panel("rust",x,-.559,z-.185,.316,.032)
        for i in range(3):
            _ledge(p,"brass",0,-.52,.18+.55*i,2.78,.103,.051)
        q.mat("paper",.25,-1.089,.516,.86,.445)
        q.mat("ink",.25,-1.049,.523,.72,.071)
    elif style==35:
        _ledge(p,"brass",0,-.58,.994,1.22,.145,.046)
        for s in (-1,1):
            x=.25*s
            p.panel("paper",x,-.618,1.263,.491,.55)
            for i in range(5):
                p.panel("ink",x,-.624,1.219+.04*i,.42,.008)
            for i in range(5):
                u=x+.076*(i-2)
                z=1.239+.02*((i*i+2*s)%7)
                p.dial("ink",u,-.632,z,.021)
                p.panel("ink",u+.017,-.635,z+.048,.008,.096)
        for i in range(21):
            p.mat("dark",.1*(i-10)+.047,-.85,.865,.009,.325)
        for x in (-.146,0,.146):
            _ledge(p,"brass",x,-.58,.133,.103,.264,.053)
    elif style==36:
        for x in (-.75,.75):
            for r in (.24,.36):
                _rim(p,"steel",x,-.066,1.79,r,r-.009,.002,12)
            p.dial("paper",x,-.074,1.79,.038)
            p.box("zinc",x+.444,-.247,1.003,.103,.103,.166)
            p.beam("brass",(x+.444,-.247,1.076),(x+.175,-.724,1.023),.032)
            p.box("steel",x+.173,-.725,1.012,.077,.1,.061)
            p.panel("paper",x,-1.046,.645,.774,.119)
    elif style==37:
        # Film leader frozen on three. Pierced reels and a loop of film.
        for r in (.67,.593):
            _rim(p,"ink",0,-.153,1.42,r,r-.018,.002,14)
        p.panel("soot",0,-.151,1.42,.009,1.63)
        p.panel("soot",0,-.151,1.42,2.94,.009)
        for z in (1.075,1.42,1.765):
            p.panel("ink",0,-.165,z,.407,.083)
        p.panel("ink",.174,-.171,1.42,.083,.716)
        _wire(p,"rust",[(0,-.174,1.42),(-.95,-.174,2.249)],.028)
        for x in (-.45,.45):
            for i in range(5):
                q.dial("dark",x+.273*cos(i*tau/5),-.715,1.84+.273*sin(i*tau/5),.08)
            q.dial("brass",x,-.728,1.84,.056)
        _wire(q,"rust",[(-.78,-.732,1.65),(-.62,-.913,1.31),(-.246,-.922,1.132),
                        (.221,-.922,1.24),(.645,-.786,1.673)],.042)
        for i in range(4):
            q.panel("steel",.328,-.875,1.11+.073*i,.231,.032)
    elif style==38:
        for x in (-.144,.144):
            _wire(p,"rubber",[(0,-1.26,2.33),(x,-1.505,2.087),(x,-1.56,1.926)],.047)
        for z in (.73,1.86):
            for i in range(5):
                p.mesh("dark",[(.345*cos(a),-1.26+.345*sin(a),z+dz)
                               for k,dz in ((i,0),(i+1,0),(i+1,.061),(i,.061))
                               for a in ((k+5)*tau/10,)],[(0,1,2,3)])
        p.panel("dark",0,-1.604,1.311,.066,.989)
        for i in range(11):
            z=.853+i*.082
            for s in (-1,1):
                _wire(p,"canvas",[(-.044,-1.61,z),(.044,-1.61,z+s*.044)],.013)
        _drape(q,"oxblood",-.63,-1.34,.51,.65,.45,.36,4)
        _vessel(q,.78,-1.09,.51,.111,.382,"olive")
    elif style==39:
        for s in (-1,1):
            x=s*1.088
            # Plate collars sit on the bar axis. Grip bands leave bare knurling.
            p.d.tube("steel",p.at(x-.14,-.75,1.23),p.at(x+.14,-.75,1.23),.322,10)
            p.d.tube("brass",p.at(x-.18,-.75,1.23),p.at(x+.18,-.75,1.23),.098,8)
            p.box("rubber",s*.455,-.75,1.23,.257,.081,.081)
            _ledge(p,"steel",.74*s,-.58,1.174,.191,.33,.076)
        _drape(p,"canvas",.015,-2.343,.54,.46,.612,.304,4)
        p.mat("dark",0,-1.244,.547,.498,.083)
