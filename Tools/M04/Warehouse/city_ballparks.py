"""Close detail for the two damaged, shortened ballparks in ny_services.

Keep the 24 straight chords and the four missing stand sections. Model the
seating as rows on their actual grades, with the original ramps between them.
All clearances are measured in _Lot space, before scaling to the city grid.
"""
from math import atan2, cos, degrees, hypot, sin, sqrt, tau

import ny_plan as plan
from ny_services import _Lot


SIDES = (-1,1)
GAPS = (3,4,17,18)


def _seats(m, colour, n, broken):
    # X stretches to each free chord, Y to one row depth. Fixed height keeps
    # pans, brackets and arms at the same level on both tiers.
    m.block("face_concrete",(0,0,-.068),(1,1,.163))
    m.block("concrete_dark",(0,-.434,-.44),(1,.113,.894))
    m.block("dark",(0,.146,.271),(.974,.108,.117))
    for j in range(n):
        x = (j+.5)/n-.5
        m.block("face_steel",(x,.152,.192),(.171/n,.166,.401))
        if broken and j in (1,2,n-2):
            # An empty pedestal, a surviving arm and a fractured panel.
            if j==1:
                m.block("rust",(x,.137,.419),(.64/n,.199,.113),rot=(18,0,0))
            if j==n-2:
                m.block(colour,(x,.22,.532),(.81/n,.107,.434),rot=(-32,0,0))
            continue
        folded = j%4==1
        m.block(colour,(x,.145 if folded else -.033,.552 if folded else .421),
                (.826/n,.474,.091),rot=(-68 if folded else -3,0,0))
        m.block(colour,(x,.304,.707),(.827/n,.096,.631),rot=(-11,0,0))
        m.block("face_steel",(x+.444/n,.076,.411),(.071/n,.095,.553))
        m.block("dark",(x+.444/n,.013,.704),(.099/n,.362,.073))
    if broken:
        m.block("wood",(-.147,-.139,.056),(.387,.167,.072),rot=(0,-4,0))


def _stands(city):
    for suffix,colour,edge in (("Bronx","painted","ceramic"),("Queens","jade","orange")):
        for kind,n in (("Lower",7),("Upper",10)):
            for broken in (False,True):
                name = "Bowl"+suffix+kind+("Loss" if broken else "")
                _seats(city.model(name),colour,n,broken)

        # Field-side pads, top welt and catch rail. Their top follows the
        # original two metre parapet, leaving the first row above it.
        m = city.model("BowlPad"+suffix)
        for j in range(6):
            x = (j-2.5)/6
            m.block(colour,(x,-.068,1.036),(.163,.158,1.874))
            m.block("dark",(x,-.151,.241),(.161,.022,.197))
            m.block("face_zinc",(x,-.156,1.826),(.019,.026,.084))
        m.block(edge,(0,-.107,1.974),(1,.119,.109))
        for j in range(5):
            m.block("face_steel",((j-2)*.24,-.057,2.303),(.01,.057,.651))
        for z in (2.312,2.638):
            m.block("face_zinc",(0,-.057,z),(1,.063,.046))

    m = city.model("BowlWalk")
    for j in range(5):
        x = (j-2)*.243
        m.block("face_steel",(x,0,.51),(.011,.062,1.019))
        m.block("dark",(x,0,.037),(.037,.214,.077))
    for z in (.138,.507,1.027):
        m.block("face_zinc",(0,0,z),(1,.057,.064))

    # Four flights of nine steps cover each surviving floor rib. The mesh
    # starts at x=0 and ends one quarter of the way up the existing rake.
    m = city.model("BowlStairs")
    for j in range(9):
        x = (j+.5)/9
        z = (j+1)*11.49/36
        m.block("face_concrete",(x,0,z-.208),(1/9,.998,.423))
        if j%3==0:
            m.block("old_paint",(x-.041,0,z+.004),(.023,.961,.025))
    for j in range(3):
        x = (1.5+3*j)/9
        m.block("face_zinc",(x,.417,x*2.8725+.566),(.014,.051,1.175))
    m.beam("face_steel",(0,.417,1.134),(1,.417,4.0065),.062,.034)


def _score(city):
    # The original district name occupies the middle three metres of the
    # board. Mount the mechanical inning strip and service catwalk below.
    m = city.model("BowlScore")
    for s in SIDES:
        m.block("face_steel",(s*11.914,0,0),(.43,2.017,8.917))
        for i in range(8):
            m.tube("face_zinc",(s*11.91,-.982,i-3.5),(s*11.91,-1.051,i-3.5),.067,6)
        for i in range(4):
            x = s*(1.393+i*2.72)
            m.block("face_steel",(x,.928,0),(.154,.228,8.719))
            m.beam("face_steel",(x,1.064,-4.156),(x-s*2.719,1.064,-.071),.123)
            m.beam("face_steel",(x,1.064,4.156),(x-s*2.719,1.064,.071),.123)
        m.block("face_zinc",(0,0,s*4.305),(24.46,2.074,.239))
    m.block("dark",(0,-.882,3.296),(23.432,.25,1.219))
    m.sign("paper","INNING",(-9.242,-1.034,3.297),.667)
    for j,ch in enumerate("123456789RHE"):
        m.sign("paper",ch,(-6.023+j*1.489,-1.034,3.297),.681)
    m.block("face_steel",(0,-.871,-2.612),(23.558,.176,2.604))
    for i,ch in enumerate(("HOME","AWAY")):
        z = -2.021-i*1.167
        m.block("ink",(-9.242,-.992,z),(4.626,.115,1.016))
        m.sign("old_paint",ch,(-9.242,-1.076,z),.617)
        for j in range(12):
            x = -6.023+j*1.489
            m.block("dark" if j<9 else "rust",(x,-.996,z),(1.397,.11,1.012))
            if j<5 or j>=9:
                digit = ("01001241","20001350")[i][j if j<5 else j-4]
                m.sign("paper",digit,(x,-1.078,z),.614)
            for d in SIDES:
                m.block("face_zinc",(x+.473*d,-1.074,z+.412),(.084,.071,.084))
    m.block("tread",(0,-1.352,-4.406),(24.453,1.243,.181))
    for i in range(13):
        m.block("face_steel",((i-6)*1.984,-1.878,-3.969),(.071,.072,.98))
    for z in (-3.658,-3.973):
        m.block("face_zinc",(0,-1.878,z),(24.221,.065,.042))

    m = city.model("BowlScorePier")
    m.block("face_steel",(0,0,0),(.437,.468,5.672))
    m.block("face_concrete",(0,0,-2.641),(.926,.928,.789))
    for d in SIDES:
        m.beam("rust",(0,0,-.827),(d*1.866,0,2.729),.204)
        for z in (-1.75,-.251,2.346):
            m.block("face_zinc",(0,d*.237,z),(.664,.122,.356))

    m = city.model("BowlLights")
    # Wrap the two existing zinc reflectors. No extra live flood lights.
    for i in range(9):
        x = i-4
        for j in (-1,1):
            z = j*.94
            m.tube("dark",(x,-.432,z),(x,-.638,z),.446,10)
            m.tube("face_zinc",(x,-.63,z),(x,-.685,z),.387,10)
            m.tube("grease" if (i+3*j)%5==0 else "enamel",(x,-.68,z),(x,-.714,z),.289,10)
            m.block("face_steel",(x,-.676,z+.427),(.84,.37,.061))
        m.block("face_steel",(x,.549,0),(.073,.472,4.14))
    for z in (-1.948,0,1.948):
        m.block("face_steel",(0,.73,z),(9.071,.203,.099))
    m.block("tread",(0,.883,-2.037),(9.425,1.256,.094))
    for s in SIDES:
        m.beam("face_steel",(0,0,-5.981),(s*3.869,0,-2.021),.253)
        m.beam("face_zinc",(0,.83,-1.829),(s*4.251,.83,1.821),.103)
    for i in range(7):
        m.block("face_zinc",((i-3)*1.533,1.416,-1.557),(.065,.062,.982))
    m.block("face_steel",(0,1.416,-1.036),(9.296,.077,.071))
    for z in (-6,-8.199,-10.944,-13.269):
        m.tube("face_zinc",(0,0,z-.122),(0,0,z+.126),.615,10)
        m.block("face_steel",(0,.741,z),(.724,.457,.12))
    for s in SIDES:
        m.tube("face_steel",(s*.313,.966,-13.478),(s*.313,.966,-2.011),.053,6)
    for i in range(32):
        m.tube("face_zinc",(-.314,.971,-13.322+.357*i),(.314,.971,-13.322+.357*i),.034,6)


def _diamond(city):
    m = city.model("BowlChalk")
    # Follow the original 11 m diamond. The dirt strips, grass and four
    # existing bag tops are at different heights. Stop at each bag.
    for s in SIDES:
        m.strip("paper",(s*.739,-13.261,.241),(s*10.239,-3.761,.241),.098)
        m.strip("paper",(s*11.794,-2.206,.107),(s*13.313,-.687,.107),.098)
        for x in (1.269,2.524):
            edge = x-14-1.4*sqrt(2)
            m.strip("paper",(s*x,-15.704,.104),(s*x,edge,.104),.088)
            m.strip("paper",(s*x,edge,.241),(s*x,-12.247,.241),.088)
        for y,h in ((-15.66,.106),(-12.25,.241)):
            m.strip("paper",(s*1.207,y,h),(s*2.567,y,h),.084)
        for j in range(3):
            x = s*(1.567+.241*j)
            m.strip("ochre",(x,-14.936,.101),(x+.193,-14.459,.101),.091)
        for j in range(11):
            a,b = tau*j/12,tau*(j+.9)/12
            m.strip("paper",(s*8.6+1.418*cos(a),-9.956+1.418*sin(a),.104),
                    (s*8.6+1.418*cos(b),-9.956+1.418*sin(b),.104),.073)
    m.tube("ochre",(0,-3,.088),(0,-3,.104),2.456,24)
    m.tube("road_sand",(0,-3,.102),(0,-3,.111),2.19,24)
    m.block("paper",(0,-2.619,.119),(1.051,.319,.021))
    for i in range(6):
        x = (i-2)*.234
        m.strip("ochre",(x,-3.514,.116),(x+.083,-3.11-.37*(i%3),.116),.091)

    for suffix,mat in (("Bronx","old_paint"),("Queens","orange")):
        m = city.model("BowlFoul"+suffix)
        m.tube("face_concrete",(0,0,.024),(0,0,.597),.369,10)
        m.tube(mat,(0,0,.553),(0,0,13.42),.139,10)
        for z in (.562,2.095,5.171,9.126,13.419):
            m.tube("face_steel",(0,0,z-.077),(0,0,z+.077),.175,10)
        for x in (.38,.698,1.016):
            m.block(mat,(x,0,9.267),(.038,.053,7.961))
        for i in range(16):
            m.block(mat,(.53,0,5.33+i*.525),(1.037,.047,.038))

    m = city.model("BowlScreen")
    for x in (-1.734,1.734):
        m.block("face_steel",(x,0,1.406),(.107,.101,2.721))
        m.block("face_concrete",(x,0,.201),(.361,.331,.252))
    for z in (.63,2.73):
        m.block("face_steel",(0,0,z),(3.563,.089,.083))
    m.block("painted",(0,0,.368),(3.44,.181,.567))
    for i in range(16):
        m.block("steel",((i-7.5)*.214,0,1.695),(.012,.012,2.101))
    for i in range(9):
        m.block("steel",(0,.005,.835+i*.208),(3.446,.016,.013))
    m.block("old_paint",(0,0,1.126),(3.581,.098,.117))

    m = city.model("BowlBats")
    m.block("face_wood",(0,0,.162),(1.83,.541,.17))
    for s in SIDES:
        m.block("wood",(s*.853,0,.632),(.095,.422,1.056))
    for z in (.344,.794):
        m.block("face_wood",(0,.183,z),(1.827,.114,.136))
    for j in range(8):
        if j in (2,6):
            continue
        x = (j-3.5)*.209
        z = 1.163+(j%3)*.094
        m.block("face_wood",(x-.077,.014,.801),(.058,.367,.072))
        m.tube("wood",(x,-.093,.246),(x,.044,.726),.072,10)
        m.tube("brass",(x,.041,.697),(x,.072,.885),.047,8)
        m.tube("rubber",(x,.065,.829),(x,.153,z),.033)
        m.tube("wood",(x,.153,z-.014),(x,.153,z+.027),.057)

    m = city.model("BowlCooler")
    m.block("dark",(0,0,.651),(.848,.777,.144))
    for s in SIDES:
        m.block("face_steel",(s*.307,0,.327),(.066,.511,.516))
    m.tube("orange",(0,0,.71),(0,0,1.463),.354,12)
    for z in (.747,1.41):
        m.tube("enamel",(0,0,z-.048),(0,0,z+.048),.382,12)
    m.tube("dark",(0,0,1.431),(0,0,1.547),.388,12)
    m.tube("face_zinc",(0,-.292,.918),(0,-.47,.918),.045)
    m.tube("face_zinc",(0,-.456,.938),(0,-.456,.816),.033)
    m.block("paper",(0,-.358,1.169),(.396,.029,.198))
    m.block("dark",(0,-.382,1.165),(.224,.023,.061))


def _gate(city):
    m = city.model("BowlTurn")
    # Fixed, out-of-service turnstiles against the side walls. They leave a
    # six metre central corridor clear below the old "GATE 04" sign.
    for d in SIDES:
        m.block("face_steel",(0,d*.579,.556),(.496,.158,1.156))
        m.block("tread",(0,d*.579,.052),(.822,.36,.084))
        for x in (-.312,.312):
            m.tube("dark",(x,.579*d,.073),(x,.579*d,.125),.047,6)
    m.block("face_steel",(0,0,1.074),(.61,1.606,.277),bevel=.07)
    m.block("dark",(0,-.441,1.233),(.399,.307,.069))
    m.block("old_paint",(0,-.493,1.274),(.243,.066,.023))
    m.block("ink",(0,-.81,1.078),(.381,.029,.129))
    m.block("oxblood",(0,-.834,1.078),(.209,.026,.043))
    m.tube("dark",(0,0,.857),(.363,0,.857),.193,12)
    for i in range(3):
        a = tau*i/3+.118
        m.tube("face_zinc",(.319,0,.857),(.657,.502*cos(a),.857+.502*sin(a)),.04)

    m = city.model("BowlGate")
    for s in SIDES:
        x = s*5.05
        m.block("face_steel",(x,-30.114,3.113),(.763,.197,1.461))
        m.block("dark",(x,-30.264,3.115),(.581,.178,1.207))
        for i in range(4):
            m.block("face_zinc",(x,-30.414,2.839+.169*i),(.512,.161,.032),rot=(14,0,0))
        for z in (.193,2.348,3.857):
            m.block("face_steel",(x,-30.172,z),(.817,.304,.171))
            for j in SIDES:
                m.tube("face_zinc",(x+j*.263,-30.361,z),(x+j*.263,-30.321,z),.044,6)
        m.tube("rust",(s*4.334,-29.787,4.178),(s*4.334,-18.887,4.178),.119)
        for i in range(5):
            y = -29.293+i*2.469
            m.block("face_steel",(s*4.339,y,4.323),(.338,.097,.397))
            m.block("rust",(s*4.697,y,1.806),(.133,.232,3.614))
        m.block("dark",(s*2.415,-26.113,4.498),(2.329,.629,.109))
    m.block("face_zinc",(0,-30.202,5.277),(12.117,.555,.124))


def _bowl(city,p,put,section,style):
    # Reverse the chord so local -Y always faces the infield. The radial
    # run is not constant around an ellipse. Project each tier depth onto
    # that chord's normal before stretching a tread.
    a,b = tau*section/24,tau*(section+1)/24
    def chord(name,r,h,inset,step=0):
        x,y = 24+15*r,18+13*r
        u,v = x*cos(a),y*sin(a)
        w,t = x*cos(b),y*sin(b)
        dx,dy = w-u,t-v
        length = hypot(dx,dy)
        dx,dy = dx/length,dy/length
        depth = (step*abs(dy*15*(cos(a)+cos(b))*.5-dx*13*(sin(a)+sin(b))*.5)
                 if step else 1)
        city.aligned(name,p.at((w-dx*inset,t-dy*inset,h)),p.at((u+dx*inset,v+dy*inset,h)),
                     scale_y=depth*p.s,scale_z=p.s,reach=117)

    chord("BowlPad"+style,0,0,.026)
    chord("BowlWalk",.473,7,.669)
    for tier,first,last,rise,base,delta in (("Lower",.014,.438,5/.45,2,0),
                                             ("Upper",.589,.988,6.3/.43,7,.57)):
        step = (last-first)/7
        for j in range(7):
            if tier=="Upper" and section in (5,6) and 1<=j<=4:
                continue  # scoreboard service bay and load-bearing legs
            r = first+step*(j+.5)
            top = base+(r+step*.5-delta)*rise
            damaged = (j+section*5+int(style=="Bronx"))%6==0
            if (section-1)%24 in GAPS or (section+1)%24 in GAPS:
                damaged |= j in (0,1,4)
            margin = .736
            if tier=="Upper" and j in (2,3,4) and section%6 in (2,3):
                margin=1.257  # space around floodlight masts
            name = "Bowl"+style+tier+("Loss" if damaged else "")
            chord(name,r,top+.028,margin,step)

    dx,dy = 15*cos(a),13*sin(a)
    run = hypot(dx,dy)
    yaw = degrees(atan2(dy,dx))
    h = .22*hypot(1,11.49/run)
    for i in range(4):
        if section%6==3 and i>=2:
            continue  # the existing pole occupies this part of the rib
        put("BowlStairs",24*cos(a)+dx*i/4,18*sin(a)+dy*i/4,1.95+h+11.49*i/4,
            yaw,94,run/4)


def _park(city,p):
    style = "Bronx" if p.y>1000 else "Queens"
    def put(name,x,y,z,yaw=0,reach=97,length=1):
        city.place(name,p.at((x,y,z)),yaw,(length*p.s,p.s,p.s),reach)
    for i in range(24):
        if i not in GAPS:
            _bowl(city,p,put,i,style)
    put("BowlScore",0,27,16,reach=157)
    put("BowlChalk",0,0,0,reach=131)
    put("BowlGate",0,0,0)
    for d in SIDES:
        put("BowlTurn",d*4.08,-28.411,0,90*(1+d),68)
        put("BowlScorePier",d*8.154,27,9.197,reach=132)
        put("BowlFoul"+style,d*21.226,7.226,0,90*(1+d),137)
        put("BowlBats",d*18.789,-4.441,.017,-90*d,60)
        put("BowlCooler",d*18.214,1.767,.031,-90*d,66)
        for y in (-5.61,2.797):
            put("BowlScreen",d*14.384,y,.015,90,79)
        for s in SIDES:
            put("BowlLights",d*25,s*20,24,90*(1-s),147)


def build(city):
    _stands(city)
    _score(city)
    _diamond(city)
    _gate(city)
    cells,parcels = plan.lots()
    for (i,j),(w,h,kind) in sorted(parcels.items()):
        if kind=="stadium":
            scale = min((plan.DX*w-14)/84,(plan.DY*h-14)/68)
            _park(city,_Lot(None,None,cells[i,j],*plan.metres((i+w/2,j+h/2)),scale))

