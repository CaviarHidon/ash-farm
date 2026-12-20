"""Civic frontage and freight-yard fittings in the ny_services lot frame.

Place each assembly relative to the measured threshold. The set transforms
both the ground offset and the lot scale, including the offset repair shop.
"""
from math import cos, sin, tau
from random import Random

import ny_access
import ny_service_detail
import ny_services


class _Site(ny_service_detail._Set):
    def put(self,name,x,y,z=0,yaw=0,reach=82):
        self.d.place(name,self.at(x,y,z),yaw,self.s,reach)


def _tag(m,x,y,z,width,height,mat,letters,size,ink="paper"):
    m.block("dark",(x,y-.031,z),(width,.084,height))
    m.block(mat,(x,y-.077,z),(width-.052,.031,height-.047))
    m.sign(ink,letters,(x,y-.099,z),size)
    for s in (-1,1):
        m.tube("brass",(x+s*(width*.5-.059),y-.078,z),
               (x+s*(width*.5-.059),y-.109,z),.015,6)


def _radial(m,mat,x,y,z,rings,n,close=True):
    pts=[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z+h) for r,h in rings for i in range(n)]
    top=len(pts)-n
    faces=[(i,j,j+n,i+n) for i in range(top) for j in (i+1 if (i+1)%n else i+1-n,)]
    if close:
        faces.extend([tuple(reversed(range(n))),tuple(range(top,len(pts)))])
    m.surface(mat,pts,faces)


def _market_models(city):
    # Greenmarket stalls. Retain the old canvas and repair each centre seam
    # with an open gable truss, a lamp and a hanging maker's board.
    m=city.model("MarketTruss")
    for x in (-5.4,5.4):
        m.beam("face_steel",(x,0,.01),(0,0,1.188),.106)
        m.beam("face_steel",(x,0,.02),(x,5.41,.02),.105)
        m.beam("rust",(x,0,-.817),(.813*x,0,.01),.078)
        m.beam("rust",(x,0,-.817),(x,1.261,.014),.078)
        m.block("face_zinc",(x,-.091,-.102),(.229,.094,.486))
        for z in (-.263,.034):
            m.tube("brass",(x,-.162,z),(x,-.125,z),.036,6)
    m.beam("rust",(0,0,1.184),(0,5.41,1.184),.107)
    m.beam("face_steel",(-5.439,5.395,0),(5.439,5.395,0),.092)
    for x in (-5.4,5.4):
        m.beam("face_steel",(x,5.395,0),(0,5.395,1.184),.086)
        m.beam("face_steel",(x,5.395,.04),(x,5.395,-3.238),.103)
    for i in range(-3,4):
        x=i*1.245
        m.beam("face_steel",(x,0,0),(x+(-1)**i*.672,0,1.18-abs(x+(-1)**i*.672)*.218),.082)
    for y in (.91,3.72):
        m.tube("dark",(0,y,-.288),(0,y,1.183),.028)
        _radial(m,"rust",0,y,-.473,((.352,0),(.349,.043),(.121,.178),(.083,.267)),10)
        m.tube("warm",(0,y,-.503),(0,y,-.462),.238,10)

    for key,label,colour in (("Seed","SEED   BANK","painted"),("Crop","DRY   GOODS","olive"),
                             ("Fruit","ORCHARD","oxblood")):
        m=city.model("Market"+key+"Sign")
        for x in (-1.27,1.27):
            m.tube("face_steel",(x,0,.02),(x,0,-.486),.023)
        _tag(m,0,0,-.643,3.67,.718,colour,label,.381)
        for z in (-.304,-.991):
            m.block("face_wood",(0,-.072,z),(3.763,.176,.069))

    m=city.model("MarketScale")
    m.tube("brass",(0,0,0),(0,0,-.346),.023)
    m.tube("painted",(0,.105,-.516),(0,-.105,-.516),.255,16)
    m.tube("paper",(0,-.107,-.516),(0,-.119,-.516),.219,16)
    for i in range(15):
        a=(i-7)*.326
        def tick(r):
            return r*sin(a),-.124,r*cos(a)-.516
        m.beam("dark",tick(.147 if i%2 else .118),tick(.195),.014)
    m.beam("rust",(.023,-.139,-.53),(-.078,-.139,-.38),.02)
    m.tube("brass",(0,-.109,-.516),(0,-.153,-.516),.027,10)
    for i in range(3):
        m.beam("dark",(0,0,-.706),(.318*cos(i*tau/3),.318*sin(i*tau/3),-1.322),.018)
    _radial(m,"face_zinc",0,0,-1.469,((.19,0),(.337,.152),(.289,.152),(.16,.066)),12)

    # Individual crates have their original slight skew. The slats, prices
    # and produce rotate together around the centre of the surviving box.
    for key,caption in (("Seed","SEEDS"),("Crop","CANS"),("Fruit","APPLES")):
        # The hanging boards face the street. A card on the middle crate
        # also identifies the stock when looking along the aisle.
        m=city.model("Market"+key+"Card")
        _tag(m,0,-.661,.034,.877,.327,"ink",caption,.159)
        for u in (-.307,.307):
            m.block("face_zinc",(u,-.704,.232),(.048,.079,.268))
            m.block("face_zinc",(u,-.654,.347),(.053,.161,.041))
        m=city.model("Market"+key+"Bin")
        for s in (-1,1):
            for z in (-.206,-.044,.116,.278):
                m.block("face_wood",(0,.639*s,z),(1.297,.059,.133))
                m.block("face_wood",(.639*s,0,z),(.058,1.239,.133))
            for t in (-1,1):
                m.block("rust",(s*.592,t*.657,.034),(.107,.059,.616))
                m.block("face_steel",(s*.664,t*.617,.034),(.054,.117,.616))
                for z in (-.18,.244):
                    m.tube("face_zinc",(s*.666,t*.617,z),(s*.71,t*.617,z),.019,6)
            m.block("paper",(0,.684*s,.094),(.439,.038,.171))
            m.block("oxblood",(.07,.706*s,.111),(.211,.022,.033))
        m.block("dark",(0,0,.296),(1.221,1.237,.038))
        rng=Random(len(key)*1447)
        if key=="Seed":
            for i in range(-2,3):
                for j in range(-1,2):
                    x,y=i*.222,j*.345
                    h=rng.uniform(.206,.349)
                    m.block(rng.choice(("straw","canvas","paper")),(x,y,.302+h/2),(.204,.287,h),bevel=.023)
                    m.block("olive",(x,y,.306+h),(.082,.302,.021))
                    m.block("paper",(x,y+.032,.321+h),(.13,.106,.018))
        elif key=="Crop":
            for i in range(-2,3):
                for j in range(-2,3):
                    x,y=.207*i,.207*j
                    if rng.random()<.14:
                        continue
                    mat=rng.choice(("rust","olive","zinc","ink"))
                    m.tube(mat,(x,y,.311),(x,y,.546),.094,10)
                    m.tube("paper",(x,y,.398),(x,y,.437),.095,10)
                    m.tube("face_zinc",(x,y,.538),(x,y,.559),.098,10)
        else:
            for layer,n in enumerate((5,4)):
                for i in range(n):
                    for j in range(n):
                        x=.23*(i-(n-1)/2)+rng.uniform(-.017,.017)
                        y=.23*(j-(n-1)/2)+rng.uniform(-.017,.017)
                        z=.312+.143*layer
                        _radial(m,rng.choice(("rust","oxblood","ochre","straw")),x,y,z,
                                ((.06,0),(.107,.083),(.093,.15),(.059,.18)),7)
                        if layer:
                            m.beam("bark",(x,y,z+.16),(x+.019,y,z+.212),.017)


def _market(p):
    # Replay the exact rotations selected by _market without duplicating
    # its sequence of random numbers. Only the eighteen cargo boxes qualify.
    bins=("Seed","Crop","Fruit")
    class Survey(ny_access._Surveyor):
        def block(self,mat,centre,size,rot=(0,0,0),**kwargs):
            if size!=(1.24*p.s,1.25*p.s,.59*p.s):
                return
            x,y,_=((a-b)/p.s for a,b in zip(centre,p.origin))
            row=round((y+9)/6)
            key=bins[(row+int(x>0))%3]
            p.d.place("Market"+key+"Bin",centre,rot[2],p.s,50)
            if abs(y+9-row*6)<.01:
                p.d.place("Market"+key+"Card",centre,rot[2]+(-90 if x>0 else 90),p.s,50)

    x,y,_=p.origin
    seed=7761+453*int(x//48)+int(y//40)
    ny_services._market(ny_services._Lot(Survey(None,""),Random(seed),"",x,y,p.s))
    for side in (-1,1):
        for row in range(3):
            y=-11.53+row*6
            key=bins[(row+int(side>0))%3]
            p.put("MarketTruss",side*9,y,3.24)
            p.put("Market"+key+"Sign",side*8.61,y-.019,3.24)
            p.put("MarketScale",side*4.946,y,3.24,reach=54)


def _freight_models(city):
    # Rubber bump strips and folded seals sit on the steel jambs. The
    # shutter has stopped at the same 4.4 m head as the source doorway.
    m=city.model("FreightShutter")
    for s in (-1,1):
        x=3.618*s
        m.block("face_steel",(x,-.324,2.694),(.438,.651,5.388))
        m.block("rubber",(s*3.286,-.532,2.519),(.278,.493,5.038))
        m.block("dark",(x,-.779,.731),(.405,.447,1.473),bevel=.035)
        for i in range(3):
            m.block("old_paint",(x,-1.008,.332+i*.368),(.352,.036,.122),rot=(0,24,0))
        for z in (1.597,2.154,2.926,3.555,4.344,5.086):
            m.block("face_zinc",(x,-.674,z),(.409,.093,.114))
            for t in (-1,1):
                m.tube("rust",(x+t*.124,-.71,z),(x+t*.124,-.752,z),.028,6)
    m.block("face_steel",(0,-.383,5.752),(7.79,.792,.582))
    for i in range(8):
        m.block("face_zinc" if i in (0,3,7) else "face_steel",
                (0,-.766,4.49+.123*i),(6.298,.109,.066))
    for i in range(-4,5):
        m.block("old_paint",(i*.704,-.828,4.488),(.306,.041,.078))
    _tag(m,0,-.816,5.778,3.734,.5,"painted","RECEIVING  01",.255)
    m.block("dark",(3.608,-.765,3.864),(.377,.298,.964))
    for z,col in ((3.665,"patina"),(4.065,"fault_amber")):
        m.tube("face_zinc",(3.608,-.901,z),(3.608,-1.03,z),.157,10)
        m.tube(col,(3.608,-1.01,z),(3.608,-1.062,z),.114,10)
        m.block("face_steel",(3.608,-1.081,z+.164),(.328,.33,.043))

    # Reclaimed pallets stacked on the existing loading apron, clear of
    # both the striped vehicle lane and the workshop's walk-in route.
    m=city.model("FreightPallet")
    for z in (.024,.344):
        for j in range(-3,4):
            m.block("face_wood",(0,j*.171,z),(1.5,.142,.043))
            m.block("face_wood",(0,j*.171,z+.124),(1.5,.142,.043))
        for i in (-.62,0,.62):
            m.block("wood",(i,0,z+.063),(.119,1.189,.105))
    for z in (.219,.539):
        # A pair of weathered crosswise boards between each pallet.
        for i in (-.32,.32):
            m.block("face_wood",(i,0,z+.037),(.187,1.16,.173))
    for x in (-.341,.341):
        for y in (-.271,.271):
            m.block("olive" if x*y<0 else "canvas",(x,y,.912),(.648,.505,.562),bevel=.032)
            for dx in (-.217,.217):
                m.block("grease",(x+dx,y,.914),(.042,.533,.574))
            m.block("paper",(x,y-.266,.956),(.286,.024,.147))
            m.block("rust",(x,y-.285,.956),(.199,.018,.042))
    for y in (-.309,.309):
        m.block("old_paint",(0,y,1.2),(1.36,.043,.021))
        for s in (-1,1):
            m.block("old_paint",(s*.677,y,.879),(.024,.043,.659))

    # A stopped hand chain hoist on an I-section runway between the two
    # existing trusses. The gap in the roof stays open directly above it.
    m=city.model("FreightHoist")
    for z in (0,-.358):
        m.block("rust",(0,4,z),(.484,8.205,.077))
    m.block("face_steel",(0,4,-.179),(.081,8.205,.321))
    for y in (.055,7.944):
        m.block("face_steel",(0,y,.103),(.577,.465,.222))
    for s in (-1,1):
        m.block("old_paint",(s*.313,1.87,-.39),(.114,.936,.533))
        for y in (1.614,2.126):
            m.tube("face_steel",(s*.103,y,-.222),(s*.388,y,-.222),.121,10)
            m.tube("brass",(s*.354,y,-.222),(s*.413,y,-.222),.052,6)
    m.block("ochre",(0,1.87,-.695),(.839,.792,.494),bevel=.062)
    m.tube("face_zinc",(0,1.323,-.735),(0,2.414,-.735),.256,12)
    m.tube("dark",(0,1.288,-.735),(0,1.333,-.735),.173,12)
    _tag(m,0,1.297,-.733,.422,.229,"old_paint","2 T",.121,"ink")
    for s in (-1,1):
        m.tube("dark",(s*.168,1.872,-.843),(s*.168,1.872,-2.296),.033)
        m.block("old_paint",(0,1.872+s*.107,-2.309),(.432,.073,.352),bevel=.045)
    m.tube("face_steel",(0,1.668,-2.308),(0,2.078,-2.308),.143,10)
    hook=[(0,-2.414),(0,-2.621),(-.124,-2.712),(-.142,-2.823),(-.068,-2.934),
          (.074,-2.944),(.164,-2.868),(.176,-2.748)]
    for (x,z),(u,t) in zip(hook,hook[1:]):
        m.beam("rust",(x,1.874,z),(u,1.874,t),.072)
    for s in (-1,1):
        m.tube("dark",(.426,1.87+s*.161,-.721),(.426,1.87+s*.039,-3.579),.017,6)
    m.block("oxblood",(.426,1.87,-3.711),(.137,.177,.417),bevel=.03)
    for z in (-3.645,-3.784):
        m.tube("paper",(.426,1.758,z),(.426,1.802,z),.032)

    m=city.model("FreightHose")
    m.block("face_steel",(0,-.067,0),(.4,.207,.696))
    for i in range(4):
        y=-.217-i*.092
        m.tube("rubber",(0,y,0),(0,y-.083,0),.393,14)
    for y in (-.152,-.594):
        m.tube("oxblood",(0,y,0),(0,y-.068,0),.473,16)
    m.tube("brass",(0,-.649,0),(0,-.741,0),.11,10)
    for j in range(6):
        a=j*tau/6
        m.beam("rust",(.125*cos(a),-.682,.125*sin(a)),(.428*cos(a),-.682,.428*sin(a)),.054)
    loop=[(-.363,.063),(-.455,-.582),(-.296,-1.202),(-.046,-1.35),(.21,-1.282),(.32,-.784)]
    for (x,z),(u,t) in zip(loop,loop[1:]):
        m.beam("rubber",(x,-.411,z),(u,-.411,t),.056)
    m.tube("brass",(.32,-.411,-.841),(.32,-.411,-.645),.064)
    m.beam("face_zinc",(.32,-.411,-.651),(.454,-.411,-.531),.058)


def _fire_models(city):
    # The existing shopfront has three segmental arches. A projecting
    # voussoir face follows each chord while the raised central door stays up.
    m=city.model("EngineArch")
    for i in range(12):
        def arc(j,r):
            a=tau*j/24
            return (2.78+r)*cos(a),(.83+r)*sin(a)
        pts=[]
        for y in (.033,-.063):
            for j,r in ((i+.042,.016),(i+.042,.258),(i+.958,.258),(i+.958,.016)):
                x,z=arc(j,r)
                pts.append((x,y,z))
        m.surface("face_concrete" if i%3 else "ceramic",pts,
                  [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for s in (-1,1):
        x=s*3.03
        m.block("face_concrete",(x,-.034,-.085),(.684,.284,.296))
        m.block("dark",(x,-.054,-.289),(.594,.203,.091))
        m.block("face_steel",(x,-.031,-4.321),(.549,.23,.959))
        for z in (-4.623,-4.367,-4.111):
            m.block("old_paint",(x,-.159,z),(.411,.036,.088),rot=(0,s*21,0))
    # Lettering is clear of the surviving upper-storey glazing.
    m.block("face_concrete",(0,.801,1.887),(3.682,.374,.587))
    _tag(m,0,.617,1.89,3.508,.57,"oxblood","F . D . N . Y .",.269)

    m=city.model("EngineShutter")
    for i in range(6):
        x=(i-2.5)*.879
        for j in range(4):
            z=.675+.887*j
            m.block("oxblood",(x,-.038,z),(.843,.119,.799))
            m.block("rust",(x,-.112,z),(.707,.061,.633))
            m.block("oxblood",(x,-.134,z),(.604,.08,.526))
            if i in (0,5):
                m.block("face_steel",(x,-.176,z),(.091,.066,.289))
                for dz in (-.118,.118):
                    m.tube("brass",(x,-.21,z+dz),(x,-.237,z+dz),.026,6)
    m.block("dark",(0,-.019,.13),(5.345,.187,.255))
    for x in (-.63,.63):
        m.block("face_steel",(x,-.217,.764),(.347,.097,.056))
    m.block("enamel",(0,-.204,1.337),(5.224,.073,.091))
    m.tube("brass",(0,-.117,2.31),(0,-.24,2.31),.707,20)
    m.tube("oxblood",(0,-.23,2.31),(0,-.255,2.31),.631,20)
    m.sign("enamel","42",(0,-.259,2.31),.749)

    m=city.model("EngineBell")
    m.block("dark",(0,-.063,.215),(.409,.185,1.068))
    m.block("rust",(0,-.365,.672),(.407,.751,.117))
    m.beam("face_steel",(0,-.146,.302),(0,-.488,.649),.087)
    m.tube("dark",(0,-.562,.373),(0,-.562,.666),.077)
    _radial(m,"brass",0,-.562,-.082,
            ((.413,0),(.422,.079),(.294,.156),(.237,.387),(.176,.491),(.073,.521)),16)
    m.tube("dark",(0,-.562,-.256),(0,-.562,-.042),.052)
    m.tube("brass",(0,-.562,-.311),(0,-.562,-.191),.096,10)
    m.block("oxblood",(0,-.056,-.748),(.386,.17,.928))
    _tag(m,0,-.124,-.826,.508,.676,"oxblood","BOX",.146)
    m.block("brass",(0,-.252,-1.017),(.241,.118,.061))


def _hospital_models(city):
    # The ambulance return occupies the solid front of the lift core,
    # away from the emergency room's doors, fallen panels and ramp.
    m=city.model("WardAmbulance")
    for s in (-1,1):
        x=1.929*s
        m.block("face_steel",(x,-.158,1.63),(.155,.344,3.26))
        m.block("face_zinc",(x,-.413,1.07),(.297,.283,2.142))
        for i in range(5):
            m.block("oxblood",(x,-.558,.227+i*.423),(.286,.059,.151))
        m.beam("face_steel",(x,-.12,2.164),(x,-1.548,3.028),.135)
        m.beam("rust",(x,0,3.941),(x,-1.577,3.181),.087)
        m.block("dark",(s*1.312,-.808,2.955),(.269,1.198,.173))
        m.block("warm",(s*1.312,-.807,2.875),(.176,1.113,.052))
        m.block("face_zinc",(s*1.403,-.091,.691),(.105,.189,1.379))
    m.block("ceramic",(0,-.941,3.111),(4.626,1.902,.226))
    _tag(m,0,-1.892,3.263,4.604,.687,"oxblood","AMBULANCE",.443)
    m.block("face_zinc",(0,-.202,.697),(3.179,.155,.152))
    _tag(m,0,-.032,2.135,2.838,.527,"painted","TRIAGE    >",.283)
    m.block("face_steel",(0,-.048,2.142),(2.419,.103,.343))
    for w,h in ((.671,.216),(.216,.671)):
        m.block("oxblood",(0,-.036,1.445),(w,.09,h))

    m=city.model("WardStretcher")
    m.block("face_steel",(0,0,.89),(2.174,.798,.149),bevel=.049)
    m.block("patina",(0,0,1.033),(2.084,.747,.176),bevel=.066)
    m.block("paper",(-.694,0,1.174),(.596,.677,.16),bevel=.065)
    m.block("canvas",(.532,0,1.208),(.905,.741,.179),bevel=.049)
    for i in range(3):
        m.block("oxblood",(.233+i*.099,0,1.275),(.046,.747,.062))
    for s in (-1,1):
        y=.308*s
        m.block("face_steel",(0,y,.249),(1.696,.091,.083))
        for t in (-1,1):
            x=.78*t
            m.tube("rubber",(x,y-.052,.112),(x,y+.052,.112),.115,12)
            m.tube("face_zinc",(x,y-.078,.112),(x,y+.078,.112),.069,10)
            m.block("face_steel",(x,y,.171),(.058,.137,.144))
            m.beam("old_paint",(x,y,.242),(-x,y,.846),.073)
        m.tube("face_zinc",(-.641,s*.407,1.256),(.641,s*.407,1.256),.036)
        for j in range(-2,3):
            x=j*.31
            m.beam("face_steel",(x,s*.368,.893),(x,s*.407,1.257),.045)
    m.tube("face_steel",(-1.024,.295,.69),(-1.024,.295,2.078),.023)
    m.beam("face_steel",(-1.024,.29,2.065),(-.817,.29,2.065),.036)

    m=city.model("WardTower")
    for x in (-1.818,1.818):
        m.block("face_zinc",(x,-.113,2.915),(.166,.264,5.838))
    for j in range(6):
        z=j*.938+.441
        m.block("face_concrete",(0,-.052,z),(3.566,.142,.891))
        m.block("face_steel",(-1.267,-.143,z),(.388,.093,.943))
    m.block("oxblood",(.366,-.158,2.909),(2.22,.143,3.483))
    m.sign("paper","03",(.366,-.241,3.617),1.172)
    m.sign("paper","ER",(.366,-.241,2.093),.831)
    m.block("brass",(.366,-.231,2.848),(1.621,.04,.065))


def _other_models(city):
    # Vertical piers at the volunteer shelter, schools and precincts. The
    # centre fluting is narrower than the 55 cm concrete behind it.
    m=city.model("CivicPier")
    m.block("face_concrete",(0,-.046,.812),(.431,.12,1.656))
    for i in (-1,0,1):
        m.block("face_ashlar",(i*.136,-.119,.872),(.051,.061,1.368))
    for z in (.096,1.634):
        m.block("face_concrete",(0,-.121,z),(.522,.359,.169))
    m.block("brass",(0,-.183,1.481),(.387,.095,.067))

    m=city.model("CivicClock")
    # Retain the original twelve hour marks and the hands at 1:30.
    for j in range(60):
        a=j*tau/60
        if j%5==0:
            m.sign("ink",str(j//5 or 12),(1.183*sin(a),-.376,1.183*cos(a)),.28)
        else:
            m.surface("ink",[(r*sin(a)+w*cos(a),-.372,r*cos(a)-w*sin(a))
                             for w,r in ((-.012,1.566),(.012,1.566),(.012,1.653),(-.012,1.653))],
                      [(0,1,2,3)])
    for j in range(32):
        def p(i,r):
            a=i*tau/32
            return r*cos(a),-.316,r*sin(a)
        m.beam("brass",p(j,1.789),p(j+1,1.789),.096,.168)
        m.beam("patina",p(j,1.876),p(j+1,1.876),.091,.111)
        if j%4==0:
            m.tube("brass",p(j,1.849),(p(j,1.849)[0],.011,p(j,1.849)[2]),.076)
    m.tube("brass",(0,-.281,0),(0,-.573,0),.128,12)
    for s in (-1,1):
        m.block("face_ashlar",(s*2.184,-.085,0),(.337,.226,4.168))
        m.block("ceramic",(s*2.181,-.116,1.92),(.479,.298,.245))
        for z in (-1.202,0,1.204):
            m.block("face_concrete",(s*2.183,-.178,z),(.41,.211,.126))
    _tag(m,0,0,-2.918,4.174,.645,"painted","BOARD OF EDUCATION",.224)

    m=city.model("CivicCallBox")
    m.block("face_steel",(0,-.099,1.484),(.944,.211,1.621),bevel=.065)
    m.block("painted",(0,-.282,1.37),(.795,.363,1.117),bevel=.051)
    m.block("ink",(0,-.458,1.376),(.681,.045,.932))
    _tag(m,0,-.176,2.104,.716,.248,"painted","CALL",.123)
    m.block("rubber",(-.163,-.565,1.534),(.098,.179,.55),rot=(0,10,0))
    for s in (-1,1):
        m.tube("dark",(-.163+.046*s,-.511,1.541+.261*s),
               (-.163+.046*s,-.686,1.541+.261*s),.092,10)
    for i in range(3):
        for j in range(4):
            m.block("face_zinc",(.094+.067*i,-.498,1.483-.079*j),(.047,.042,.042))
    for j in range(4):
        m.block("brass",(.152,-.498,1.621+.038*j),(.223,.047,.018))
    pts=[(-.218,-.592,1.247),(-.307,-.537,.736),(-.263,-.357,.555),
         (-.09,-.311,.488),(.044,-.315,.587),(.058,-.315,.898)]
    for a,b in zip(pts,pts[1:]):
        m.beam("rubber",a,b,.026)
    m.block("painted",(0,-.244,2.333),(1.059,.516,.106))
    m.block("face_steel",(0,-.087,.37),(.221,.192,.757))

    m=city.model("CivicShelter")
    for s in (-1,1):
        x=s*1.743
        m.block("rust",(x,-.047,-.276),(.072,.166,2.45))
        m.block("face_zinc",(x,-.06,-1.346),(.153,.192,.174))
    _tag(m,0,-.112,-.473,3.706,.697,"olive","PICKUP   /   04",.323)
    for i in range(4):
        x=(i-1.5)*.833
        m.block("face_wood",(x,.016,-1.203),(.596,.044,.641))
        m.block("canvas",(x,-.026,-1.213),(.495,.044,.488))
        for j in range(3):
            m.block("grease",(x,-.062,-1.273-j*.064),(.345-j*.048,.027,.024))
        m.block("oxblood",(x,-.064,-1.104),(.25,.016,.068))
    m.block("face_steel",(0,.013,-1.448),(3.529,.161,.113))


def build(city):
    _market_models(city)
    _freight_models(city)
    _fire_models(city)
    _hospital_models(city)
    _other_models(city)
    levels={"shelter":2,"school":3,"police":4,"hospital":5}
    for label,path in ny_access.entrances()[0].items():
        kind=label.split()[-1]
        if kind not in levels and kind not in ("market","depot","repairs","fire"):
            continue
        p=_Site(city,kind,*path[-2])
        if kind=="market":
            _market(p)
        elif kind=="depot":
            p.put("FreightShutter",-6.6,-3.9)
            p.put("FreightPallet",-.489,-7.749,yaw=-8,reach=54)
            p.put("FreightPallet",.43,-9.24,yaw=7,reach=54)
        elif kind=="repairs":
            p.put("FreightHoist",11.789,-6,5.477)
            p.put("FreightHose",15.52,-6.42,1.929,reach=52)
        elif kind=="fire":
            for x in (-5,2,9):
                p.put("EngineArch",x,-7.98,4.81,reach=124)
                if x!=2:
                    p.put("EngineShutter",x,-7.805)
            p.put("EngineBell",5.969,-7.963,3.161,reach=56)
        else:
            for x in (-13,-9,-5,3,7,11):
                if (kind=="hospital" and x==-9) or abs(x)<5:
                    continue
                for i in range(1,levels[kind]):
                    p.put("CivicPier",x,-7.27,3.8*i)
            if kind=="hospital":
                p.put("WardAmbulance",-8.65,-9)
                p.put("WardStretcher",-8.769,-10.095,yaw=-8,reach=58)
                p.put("WardTower",-8.65,-9,9.641,reach=138)
            elif kind=="school":
                p.put("CivicClock",0,-8,14.6,reach=132)
            elif kind=="police":
                p.put("CivicCallBox",-6.71,-7)
            elif kind=="shelter":
                p.put("CivicShelter",-10,-9.411,2.785)
