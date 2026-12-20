"""Fittings on the existing theatre, Times Square and occupied storefronts.

All dimensions are metres in the unturned facade frame. Keep the original
lettering, marquee bulbs and outage circuits. The street signs are below
the first storey. Only a small display occupies the inside of a window.
"""
from math import cos, sin, tau
from random import Random

import lost_city
import ny_access
import ny_housing
import ny_plan


def _ring(m,mat,x,y,z,r,width,n):
    pts = [(x+r*cos(i*tau/n),y,z+r*sin(i*tau/n)) for i in range(n)]
    for a,b in zip(pts,pts[1:]+pts[:1]):
        m.beam(mat,a,b,width)


def _shops(city):
    m = city.model("ShopRoll")
    # Box over the existing torn shutter. A rolled leading edge, protective
    # hood and two pairs of bearing bands remain above the top window rail.
    m.block("face_steel",(0,-.193,2.888),(1,.416,.286))
    m.tube("face_zinc",(-.498,-.362,2.833),(.498,-.362,2.833),.152,12)
    for j in range(5):
        a = (j-2)*.49
        m.block("grease",(0,-.362-.151*cos(a),2.833+.151*sin(a)),(.979,.021,.021))
    for x in (-.477,-.39,.39,.477):
        m.tube("rust",(x-.012,-.362,2.833),(x+.012,-.362,2.833),.174,10)
    m.block("steel",(0,-.252,3.037),(1,.526,.067))

    m = city.model("ShopGuide")
    m.block("face_steel",(0,-.117,1.764),(.124,.264,1.868))
    for s in (-1,1):
        m.block("rust",(s*.052,-.263,1.769),(.035,.085,1.86))
    m.block("dark",(0,-.252,1.769),(.058,.023,1.837))
    for z in (.914,1.825,2.506):
        m.block("face_zinc",(0,-.203,z),(.184,.23,.069))
        m.tube("rust",(0,-.308,z),(0,-.337,z),.022,6)
    m.block("grease",(0,-.183,2.775),(.193,.397,.241))

    # Both board types sit in deep sheet-metal channels. Width is the
    # actual painted surface, independent of the fixed bezel height.
    for historic in (False,True):
        m = city.model("ShopNeonTrim" if historic else "ShopTinTrim")
        h = .551 if historic else .44
        for s in (-1,1):
            m.block("face_steel",(0,.014,h*s),(1.028,.227,.065))
            m.block("brass" if historic else "rust",(0,-.109,h*s),(1.03,.048,.039))
            m.block("face_zinc",(s*.508,-.014,0),(.012,.153,h*2))
            m.block("steel",(s*.499,.137,0),(.023,.202,h*1.91))
            for t in (-1,1):
                m.block("rust",(s*.491,-.088,t*(h-.037)),(.036,.072,.117))
        for i in range(-3,4):
            m.block("steel",(i*.124,.079,-h-.042),(.014,.159,.038))

    # Pleated valances stop short of the surviving sign and the ragged
    # right corner. The slight differences in drop keep a worn hem.
    for key,colour in (("Clay","oxblood"),("Indigo","painted")):
        m = city.model("Shop"+key)
        m.block("face_steel",(0,.013,.022),(1,.15,.172))
        for j in range(8):
            x = (j-3.5)*.125
            drop = .29+.017*sin(8*j)
            edge = [(x-.0625,.076),(x-.0625,-drop+.057),(x-.044,-drop),
                    (x,-drop-.033),(x+.044,-drop),(x+.0625,-drop+.057),(x+.0625,.076)]
            pts = [(a,b,z) for b in (-.092,-.048) for a,z in edge]
            m.surface(colour if j%2 else "canvas",pts,[tuple(range(7)),tuple(reversed(range(7,14)))]
                      +[(k,k+7,(k+1)%7+7,(k+1)%7) for k in range(7)])
        m.block("dark",(0,-.094,.091),(1,.061,.069))

    # The hanging signs follow the actual use selected in ny_rooms. They
    # read along the sidewalk, leaving the main board visible head-on.
    for k,(word,colour) in enumerate((("WASH","painted"),("FOOD","oxblood"),("RX","patina"),
                                       ("RADIO","rust"),("CAFE","olive"),("BOOKS","grease"))):
        m = city.model("ShopBlade"+str(k))
        m.block("face_steel",(0,-.064,.021),(.262,.159,1.603))
        for s in (-1,1):
            m.block("rust",(0,-.804,s*.676),(.093,1.512,.093))
            m.block("face_zinc",(0,-.156,s*.674),(.329,.179,.202))
            for t in (-1,1):
                m.tube("brass",(t*.122,-.239,s*.675),(t*.122,-.267,s*.675),.029,6)
        m.tube("face_zinc",(-.138,-.916,0),(.138,-.916,0),.661,20)
        for s in (-1,1):
            m.tube(colour,(s*.129,-.916,0),(s*.168,-.916,0),.604,20)
            for t in (-1,1):
                m.block("brass",(s*.174,-.916,t*.268),(.025,.814,.039))
            m.sign("enamel",word,(s*.189,-.916,0),.263 if len(word)>2 else .384,
                   "left" if s<0 else "right")


def _displays(city):
    for k in range(6):
        m = city.model("ShopStock"+str(k))
        for s in (-1,1):
            m.block("rust",(s*.439,0,.58),(.058,.404,1.166))
        m.block("face_zinc",(0,0,.893),(1.047,.568,.078))
        m.block("wood",(0,.139,1.024),(1.011,.232,.199))
        m.block("dark",(0,-.274,.993),(.516,.053,.151))
        m.block("paper",(0,-.303,.998),(.379,.025,.104))
        m.block("grease",(0,-.318,1.006),(.277,.018,.024))
        if k==0:
            for j in range(4):
                m.block(("canvas","paper","patina","paper")[j],(.024*sin(j*4),.092,1.175+j*.118),
                        (.769,.369,.119),rot=(0,0,4*j-6),bevel=.026)
        elif k in (1,2):
            for j in range(5):
                x = (j-2)*.19
                h = (.283,.346,.41)[(j+k)%3]
                mat = ("olive","oxblood","brass")[j%3] if k==1 else ("ceramic","patina")[j%2]
                m.tube(mat,(x,.132,1.116),(x,.132,1.12+h),.086)
                m.tube("steel",(x,.132,1.109+h),(x,.132,1.156+h),.088)
                m.tube("paper",(x,.132,1.167),(x,.132,1.281),.089)
                m.block(mat,(x,.046,1.226),(.076,.014,.048))
        elif k==3:
            m.block("rust",(0,.084,1.347),(.907,.294,.461),bevel=.032)
            m.block("grease",(-.153,-.073,1.347),(.509,.037,.382))
            for j in range(-2,3):
                m.block("brass",(-.153,-.099,1.347+.071*j),(.502,.026,.024))
            m.block("old_paint",(.26,-.071,1.429),(.248,.037,.113))
            for x in (.195,.339):
                m.tube("dark",(x,-.057,1.247),(x,-.139,1.247),.062)
            m.beam("steel",(-.311,.119,1.545),(-.131,.119,2.031),.019)
        elif k==4:
            for j in range(3):
                x = .301*(j-1)
                m.tube("ceramic",(x,.107,1.12),(x,.107,1.33),.098,12)
                m.tube("ink",(x,.107,1.329),(x,.107,1.337),.079,12)
                _ring(m,"ceramic",x+.102,.073,1.23,.059,.024,8)
        else:
            for j in range(8):
                x = (j-3.5)*.109
                h = .277+.063*(j%3)
                m.block(("patina","rust","brass","olive")[j%4],(x,.096,1.121+h/2),(.101,.248,h))
                m.block("paper",(x,-.031,1.274),(.068,.016,.15))


class _Survey(ny_access._Surveyor):
    def shopfront(self,kind,style,x,y,w,h,z,blown,old_sign,wall):
        self.s.append((kind,style,x,y-h/2,w,blown,old_sign))


def _outfit(city,kind,style,x,y,w,blown,old_sign):
    def put(key,u,v=0,z=0,scale=1,reach=58):
        city.place("Shop"+key,(x+u,y+v,z),scale=(scale,1,1),reach=reach)
    r = Random(round(x*163+y*383))
    a = w/2
    jamb = a-min(.3*a,2.45)
    span = jamb-1.59
    if kind=="tenement":
        put("NeonTrim",0,-1.572,3.54,.92*w,82)
    elif old_sign is None:
        put("TinTrim",0,-1.546,3.24,5.64,72)
    else:
        put("TinTrim",old_sign-x,-1.655,3.13,4.31,72)
    if kind!="tower" or r.random()<.72:
        put("Roll",blown*(1.628+.5*(span-.054)),scale=span-.054)
        put("Guide",blown*(jamb+.102))
    if kind=="tower" and style<6:
        put("Blade"+str(style),blown*(a-1.212),0,3.515,reach=88)
    if kind!="tenement" and (kind=="row" or r.random()<.62):
        l = -.43*w+.34
        end = min(-3.111,old_sign-x-2.439 if old_sign is not None else -3.111)
        if end-l>1.911:
            count = max(1,round((end-l)/3.27))
            width = (end-l)/count
            for j in range(count):
                put("Clay" if style in (1,4,5,7) else "Indigo",l+(j+.5)*width,-1.378,2.864,
                    width-.009,69)
    if style<6:
        # One bay behind the boarded lights, not the breached opening.
        # Keep the cross-aisle and the shop's deeper fixtures clear.
        n = max(1,round(span/1.48))
        i = n//2 if n<4 else r.randrange(1,n-1)
        put("Stock"+str(style),-blown*(1.59+(i+.5)*span/n),.708,.14,reach=45)


def _theatre(city):
    # Occupy the masonry outside the 2 m by 1.65 m ticket lights. The
    # little shelf already carries a TICKETS plate, so leave its face bare.
    m = city.model("ShowBoxOffice")
    for s in (-1,1):
        x = s*1.169
        m.block("ink",(x,-.158,1.934),(.156,.354,2.872))
        m.block("brass",(x,-.336,1.953),(.089,.061,2.787))
        for z in (.548,3.31):
            m.block("rust",(x,-.165,z),(.294,.479,.206))
            m.block("brass",(x,-.381,z),(.212,.099,.094))
        m.beam("brass",(s*.841,.077,.478),(s*.841,-.571,1.061),.079)
    for i in range(-5,6):
        x = i*.177
        m.block("face_steel",(x,-.116,.759),(.11,.178,.471))
        m.block("brass",(x,-.217,.759),(.047,.062,.481))
    for i in range(3):
        m.block("brass" if i!=1 else "ink",(0,-.191,3.316+.124*i),
                (2.816-.49*i,.638-.057*i,.129))
    for i in range(-3,4):
        m.tube("face_zinc",(i*.248,-.402,3.302),(i*.248,-.402,3.226),.074)
        m.tube("warm" if i%3 else "grease",(i*.248,-.402,3.236),(i*.248,-.402,3.194),.046)

    # Concentric chased mouldings frame the original neon star without
    # masking any of the remaining sockets around the bronze outer disk.
    m = city.model("ShowRoundel")
    for r,b,mat in ((2.84,.073,"brass"),(3.079,.066,"steel"),(3.693,.113,"brass")):
        _ring(m,mat,0,-.017 if r<3.5 else .298,0,r,b,32)
    for i in range(32):
        a = (i+.5)*tau/32
        def p(r,t):
            return r*sin(a),t,r*cos(a)
        m.beam("rust",p(3.524,.306),p(3.725,.306),.081)
        m.beam("brass" if i%4 else "old_paint",p(2.841,-.035),p(3.07,-.035),.046)
    # Rising stepped crest above the sunburst, on the red central pylon.
    m = city.model("ShowCrest")
    for j in range(-5,6):
        top = 22.988-.269*abs(j)
        low = 20.56-.26*abs(j)
        x = .69*j
        m.block("face_ashlar",(x,.016,(top+low)/2),(.636,.397,top-low))
        m.block("ink",(x,-.197,(top+low)/2),(.395,.121,top-low-.175))
        m.block("brass",(x,-.278,(top+low)/2),(.118,.079,top-low+.024))
        m.block("brass",(x,-.061,top),(.688,.598,.122))
    m = city.model("ShowLamp")
    m.block("ink",(0,-.064,0),(.486,.171,1.702))
    for i in range(-2,3):
        m.block("old_paint" if i%2 else "brass",(.078*i,-.166,0),
                (.057,.075,1.348-.14*abs(i)))
    for s in (-1,1):
        m.block("brass",(0,-.197,s*.68),(.669,.215,.088))
        m.block("ink",(0,-.122,s*.751),(.63,.294,.123))
    for i in range(5):
        m.block("brass",(0,-.181,(i-2)*.168),(.503,.124,.028))

    # Marquee architrave and metal returns above and below the title.
    m = city.model("ShowMarquee")
    for z in (5.42,6.885):
        m.block("brass",(0,-.004,z),(18.968,.138,.067))
        m.block("ink",(0,-.073,z),(18.971,.052,.019))
    for s in (-1,1):
        x = s*9.443
        m.block("rust",(x,0,6.103),(.158,.321,2.479))
        m.block("brass",(x,-.176,6.103),(.098,.073,2.394))
        for i in range(3):
            m.block("brass",(s*(9.224-.167*i),-.018,6.132),
                    (.101,.127,1.201-.283*i))
        for z in (4.861,7.435):
            m.block("ink",(s*4.788,.107,z),(9.575,.374,.09))
    m.block("brass",(0,.139,4.751),(19.17,.469,.081))
    for i in range(-11,12):
        u = .79*i
        # The existing square lamps occupy the centre. Individual recesses
        # retain empty sockets where the original array has failed.
        m.tube("ink",(u,.037,7.2),(u,-.086,7.2),.208,10)
        _ring(m,"steel",u,-.095,7.2,.215,.054,10)
        if i in (4,5,7,-8):
            m.tube("dark",(u,.027,7.2),(u,-.124,7.2),.124)

    m = city.model("ShowSoffit")
    for r,z,mat in ((.657,.008,"ink"),(.592,-.059,"brass"),(.515,-.118,"grease"),
                    (.326,-.169,"brass"),(.301,-.215,"canvas")):
        m.tube(mat,(0,0,z-.048),(0,0,z+.032),r,16)
    for i in range(12):
        a = i*tau/12
        x,y = .419*cos(a),.419*sin(a)
        m.tube("warm" if i not in (3,8) else "dark",(x,y,-.227),(x,y,-.145),.055)
        m.beam("brass",(.09*cos(a),.09*sin(a),-.267),(.31*cos(a),.31*sin(a),-.239),.026)
    m.tube("brass",(0,0,-.287),(0,0,-.246),.123)


def _stage(city,x,y,scale):
    def place(key,u,v,z,reach=105):
        city.place("Show"+key,(x+u*scale,y+v*scale,.106+z*scale),scale=scale,reach=reach)
    place("Roundel",0,-9.93,15,162)
    place("Crest",0,-9.141,0,162)
    place("Marquee",0,-12.204,0,147)
    for s in (-1,1):
        place("BoxOffice",s*8.5,-9.297,0)
        place("Lamp",s*11.5,-9.047,3.923)
        for u in (2.027,5.412,8.631):
            place("Soffit",s*u,-11.288,4.754)


def _times(city,center_x,front,a):
    # All the panels share the same 6.50 m carcass. Leave the exposed
    # stretches between them open, including the skewed, fallen display.
    def put(key,u,v,z,scale=(1,1,1),reach=166):
        city.place("Times"+key,(center_x+u,front+v,z),scale=scale,reach=reach)
    m = city.model("TimesBezel")
    for t in (-1,1):
        z = 3.19 if t>0 else -2.844
        m.block("steel",(0,-2.199,z),(.951,.199,.119))
        m.block("face_zinc",(0,-2.307,z),(.953,.065,.043))
    for i in range(-5,6):
        u = i*.085
        m.block("face_steel",(u,-1.638,3.283),(.008,1.287,.123))
        m.block("face_zinc",(u,-2.273,3.127),(.007,.151,.382))
        m.block("rust",(u,-2.242,-2.865),(.011,.213,.292))
    for s in (-1,1):
        u = s*.473
        m.block("steel",(u,-2.222,.109),(.009,.199,6.206))
        for i in range(-3,4):
            m.block("rust",(u,-2.376,.837*i),(.011,.167,.148))
    for z in (6,13,24,42,57):
        put("Bezel",0,0,z,(a,1,1))

    # Cleats on the blade signs frame each individual letter. No new
    # lettering is superimposed on the damaged RADIO and HOTEL channels.
    m = city.model("TimesBlade")
    for s in (-1,1):
        m.block("steel",(s*1.158,-2.428,12.399),(.119,.148,14.826))
        for j in range(6):
            u = s*.96
            z = 5.46+2.66*j
            m.block("face_zinc",(u,-2.532,z),(.192,.094,.357))
            m.tube("steel",(u,-2.56,z),(u,-2.631,z),.059,6)
    for i in range(4):
        z = 16.415-2.67*i
        m.block("rust",(0,-2.517,z),(2.122,.084,.069))
    for z in (4.976,19.85):
        m.block("face_zinc",(0,-1.643,z),(2.61,2.212,.19))
    for s in (-1,1):
        m.block("face_concrete",(s*.95,-1.287,.211),(.607,.641,.468))
        m.block("steel",(s*.95,-1.287,.481),(.536,.581,.094))
        for t in (-1,1):
            m.tube("rust",(s*.95+t*.177,-1.469,.511),(s*.95+t*.177,-1.469,.596),.041,6)
    for s in (-1,1):
        put("Blade",s*(a*.5+1.54),0,0)

    # Side channels tie each return to the upright. The outline
    # is beyond the last window at 43.5% of the width of the elevation.
    m = city.model("TimesChannel")
    for x in (-.158,.158):
        m.block("rust",(x,0,.5),(.092,.127,1.003))
        m.block("face_steel",(x,-.069,.5),(.039,.035,1.003))
    for j in range(4):
        m.beam("steel",((1-2*(j%2))*.158,0,j*.25),
               ((2*(j%2)-1)*.158,0,.25+j*.25),.044)
    m = city.model("TimesTie")
    m.block("rust",(0,0,0),(.981,.154,.124))
    m.block("face_steel",(.235,0,0),(.172,.236,.283))
    for j in range(2):
        m.tube("face_zinc",(.236,-.105,(j-.5)*.158),(.236,-.163,(j-.5)*.158),.036,6)
    for s in (-1,1):
        u = s*(a*.475+.282)
        for i in range(19):
            put("Channel",u,-1.618,2.963+i*3,(1,1,3))
        for z in (4,8,11,15,22,26,40,44,55,59):
            put("Tie",u-s*.226,-1.618,z)

    # A caged ladder joins the four actual galleries. Its landings extend
    # the plates on the west end, between the surviving sign and the mast.
    m = city.model("TimesExtension")
    m.block("tread",(0,0,0),(1.157,1.267,.141))
    m.block("rust",(-.528,0,.388),(.068,1.224,.059))
    for t in (-1,1):
        m.block("face_steel",(-.528,.564*t,.361),(.093,.093,.763))
        m.block("rust",(-.233,.591*t,-.089),(.953,.094,.133))
    m.block("old_paint",(-.527,0,.746),(.075,1.208,.067))
    m.beam("rust",(-.476,.488,-.057),(-.169,1.312,-.904),.115)
    m = city.model("TimesSteps")
    for t in (-1,1):
        m.block("steel",(t*.317,0,.5),(.068,.084,1))
    for j in range(3):
        m.block("face_zinc",(0,0,(j+.5)/3),(.638,.055,.062))
    m = city.model("TimesBow")
    pts = [(.447*cos(tau*i/16),-.591*sin(tau*i/16),0) for i in range(9)]
    for a0,b0 in zip(pts,pts[1:]):
        m.beam("rust",a0,b0,.048)
    m.block("face_steel",(0,0,0),(.929,.103,.061))
    for x0,y0,_ in pts[2:7:2]:
        m.block("rust",(x0,y0,.49),(.042,.037,.998))
    m = city.model("TimesStandOff")
    m.block("face_steel",(0,.672,0),(.116,1.437,.124))
    m.beam("rust",(0,1.363,-.49),(0,.044,0),.064)
    m.block("steel",(0,0,0),(.797,.108,.109))
    for z in (0,-.49):
        m.block("steel",(0,1.364,z),(.414,.132,.103))
    decks = (9.72,20.72,38.72,53.72)
    u = -(a*.475+.282)
    for z in decks:
        put("Extension",u,-2.88,z)
    for low,high in zip(decks,decks[1:]):
        for j in range(round(high-low)):
            put("Steps",u,-2.996,low+j)
            if 2<=j<round(high-low)-1:
                put("Bow",u,-2.996,low+j)
            if j%3==1:
                put("StandOff",u,-2.996,low+j+.32)

    # Strain relief, drip edge and individual bezels around the existing
    # 27 street bulbs. Keep the light strip and the doorway entirely clear.
    m = city.model("TimesBulbRail")
    m.block("face_steel",(0,-2.701,2.864),(a*.976,.222,.106))
    for k in range(-13,14):
        u = a*k/28
        m.block("grease",(u,-2.731,3.047),(.314,.163,.286))
        m.block("face_zinc",(u,-2.812,3.204),(.323,.129,.051))
    put("BulbRail",0,0,0,reach=97)


def build(city):
    _shops(city)
    _displays(city)
    _theatre(city)
    cells,parcels = ny_plan.lots()
    selected = {}
    for lot,(w,h,kind) in parcels.items():
        if kind in ("theatre","times"):
            x,y = ny_plan.metres((lot[0]+w/2,lot[1]+h/2))
            a,b = ny_plan.DX*w-14,ny_plan.DY*h-14
            if kind=="times":
                _times(city,x,y-.275*b,.64*a)
            else:
                _stage(city,x,y,min(a/36,b/28))
        elif kind=="tenement" or (kind=="block" and
                (cells[lot] in ("Midtown","Downtown") or lot in ny_housing.TOUR)):
            selected[lot] = w,h,kind
    shops = []
    lost_city.buildings(shops,cells,selected,_Survey)
    for shop in shops:
        _outfit(city,*shop)
