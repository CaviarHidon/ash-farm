"""Close-up fittings on the clinical, community and farm service stations."""
from math import cos, sin, tau

from ny_room_detail import _ledge, _rim, _vessel, _wire


def _gauge(p,x,y,z,r):
    _rim(p,"brass",x,y,z,r*1.1,r,.022)
    for i in range(11):
        a=tau*(i+2.5)/15
        p.panel("oxblood" if i==0 else "ink",x+.83*r*cos(a),y-.024,
                z+.83*r*sin(a),r*.061,r*.105)
    p.dial("ink",x,y-.027,z,.1*r)


def dress(style,p,q):
    if style==40:   # Chair-side instrument tray, neck roll and suction hose.
        _ledge(p,"steel",.71,-1.02,1.03,.62,.41,.046)
        p.box("steel",.77,-1.03,.96,.4,.07,.08)
        for x in (.54,.65,.76):
            p.box("brass",x,-1.21,1.054,.027,.26,.032)
        _wire(p,"rubber",[(.96,-1.22,1.05),(.88,-1.43,.53),(.79,-1.35,.38),
                           (.67,-1.29,.49),(.65,-1.22,1.07)],.035)
        p.box("paper",0,-.45,1.64,.58,.16,.21,(31,0,0))
        _ledge(p,"enamel",-1,-.02,1.23,.91,.36,.07)
        for i,mat in enumerate(("patina","ceramic","oxblood")):
            _vessel(p,-1.31+i*.26,-.19,1.23,.09,.3-i*.05,mat)
    elif style==41:  # Feeding doors, tags and rotating catches on the kennels.
        for x in (-.71,.71):
            for z in (.52,1.46):
                p.panel("steel",x-.17,-1.02,z,.045,.83)
                p.panel("steel",x+.16,-1.022,z,.044,.83)
                p.box("brass",x+.19,-1.049,z,.28,.078,.079)
                p.panel("paper",x-.32,-1.054,z+.259,.36,.188)
                p.panel("oxblood",x-.33,-1.06,z+.282,.25,.032)
                _ledge(p,"painted",x-.19,-1.02,z-.24,.57,.164,.145)
        _vessel(q,.91,-.64,.92,.103,.31,"ceramic")
    elif style==42:  # Mixing valves, drain grate, folded towels and flask.
        for x,mat in ((-1.12,"oxblood"),(-.82,"painted")):
            p.box("brass",x,-.18,.98,.11,.35,.11)
            p.dial(mat,x,-.369,.98,.105)
            _rim(p,"steel",x,-.37,.98,.111,.084,.03)
        p.box("brass",-.97,-.195,.92,.37,.073,.067)
        _ledge(p,"wood",.78,-.01,1.58,1.13,.34,.061)
        for i,mat in enumerate(("canvas","paper","painted")):
            p.box(mat,.65,-.186,1.632+.105*i,.61,.301,.105)
        _vessel(p,1.15,-.201,1.58,.089,.24,"olive")
        for i in range(6):
            p.mat("steel",-.81+.048*i,-.52,.697,.019,.22)
    elif style==43:  # Chalk diagrams of the ringed moon and its orbit.
        for i,r in enumerate((.19,.37,.52)):
            x,z=.85,1.54
            pts=[(x+r*cos(tau*k/14),-.206,z+r*sin(tau*k/14)*(.52 if i else 1))
                 for k in range(15)]
            _wire(p,"paper",pts,.014)
            p.dial("ochre" if i==0 else "canvas",x+(r if i else 0),-.21,z,.128 if not i else .044)
        _ledge(p,"wood",0,-.17,.814,2.77,.165,.044)
        p.box("rust",.16,-.24,.869,.24,.12,.099)
        p.mat("paper",-.5,-.267,.821,.113,.027)
        q.mat("paper",.49,-1.83,.815,.55,.38)
    elif style==44:  # Open book on a sloped wooden lectern.
        p.box("wood",0,-.4,.903,.97,.56,.14,(12,0,0))
        for s in (-1,1):
            p.box("paper",s*.181,-.44,.993,.356,.43,.058,(12,-4*s,0))
            for i in range(6):
                p.box("ink",s*.179,-.575+i*.053,.999+i*.0113,.252,.009,.008,(12,-4*s,0))
        p.box("oxblood",0,-.49,1.005,.019,.29,.015,(12,0,0))
    elif style==45:  # Capped sample jars, silk-screen bands on the hive boxes.
        for i,x in enumerate((-.93,0,.93)):
            h=1.14+.38*(i%2)
            for j in range(3+i%2):
                p.panel("steel",x-.328,-.845,.19+.38*j,.043,.36)
                p.panel("steel",x+.328,-.845,.19+.38*j,.043,.36)
                p.panel("brass",x-.228,-.851,.19+.38*j,.1,.102)
            _vessel(p,x+.14,-.43,h,.119,.29,"brass","canvas")
        _vessel(q,-.91,-.51,.92,.114,.31,"ochre")
    elif style==46:  # Seedling shoots in the dark compost and bin labels.
        for s in (-1,1):
            for i in range(4):
                x,y=s*.73+(i-1.5)*.236,-.87+.226*(i%2)
                for j in (-1,1):
                    p.mesh("olive" if j==1 else "patina",
                           [(x,y,1.357),(x+.061*j,y-.079,1.48),
                            (x+.177*j,y,1.595+.068*(i%2)),(x+.079*j,y+.06,1.511)],
                           [(0,1,2,3),(3,2,1,0)])
            p.panel("ink",s*.73,-1.349,.81,.43,.193)
            p.panel("paper",s*.73,-1.352,.83,.351,.026)
            p.panel("paper",s*.73,-1.352,.78,.203,.021)
    elif style==47:  # Inspection covers, pump hubs and bolted flanges.
        for x in (-.81,.81):
            p.dial("ink",x,-1.34,.94,.155)
            p.dial("brass",x,-1.35,.94,.059)
            for i in range(8):
                a=tau*i/8
                p.panel("zinc",x+.342*cos(a),-1.34,.94+.342*sin(a),.047,.047)
            p.box("steel",x,-.56,1.779,.321,.321,.088)
            p.box("steel",x,-.56,2.115,.322,.322,.102)
            p.dial("paper",x,-.721,1.82,.143)
            _gauge(p,x,-.728,1.82,.135)
            p.beam("dark",(x,-.761,1.82),(x*.94,-.761,1.891),.016)
    elif style==48:  # Graduated barometers and a paper chart on the bench.
        for x in (-.91,0,.91):
            _gauge(p,x,-.068,1.83,.36)
            p.panel("dark",x,-.031,1.266,.538,.126)
            p.panel("canvas",x,-.039,1.266,.4,.045)
        p.mat("paper",.1,-.52,.925,1.24,.76)
        _wire(p,"oxblood",[(i*.1-.41,-.62+.141*sin(i*2),.931) for i in range(11)],.014)
    elif style==49:  # Busbars, probes on the failed cell and its meter.
        for i in range(7):
            for j in range(4):
                for dx in (-.105,.105):
                    p.panel("zinc",.43*(i-3)+dx,-.188,.61+.46*j,.006,.43)
        p.box("ochre",.55,-.22,.481,.367,.12,.57)
        p.panel("ink",.55,-.285,.609,.3,.13)
        p.dial("rubber",.55,-.286,.392,.107)
        for x,mat in ((.46,"oxblood"),(.64,"rubber")):
            _wire(p,mat,[(x,-.297,.241),(x*.52,-.34,.112),(x-.19,-.32,.423),
                         (x-.19,-.29,1.18),(x-.11,-.2,1.522)],.027)
    else:
        raise ValueError(style)
