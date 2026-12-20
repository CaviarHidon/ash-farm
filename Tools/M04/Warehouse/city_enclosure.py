"""Perimeter plant and loading-bay equipment at the Brooklyn reserve.

All dimensions follow Farmstead.cpp in metres. Local -Y faces the street.
The shallow north bay is a service hatch in the mill, not another entrance.
"""
from math import cos, sin, tau

from city_reserve import site, wheel


def fixings(m,x,y,z,sx,sz,r=.018):
    for side in (-1,1):
        for level in (-1,1):
            p=(x+side*sx,y,z+level*sz)
            m.tube("face_zinc",p,(p[0],y-.023,p[2]),r,6)


def panels(city):
    # Panel edge caps are continuous but rainwater drips have small gaps at
    # each joint. Precast anchor cups sit at the original casting positions.
    m=city.model("ReserveLintel")
    for side in (-1,1):
        m.block("face_zinc",(0,side*.388,4.698),(.994,.084,.153))
        m.block("face_steel",(0,side*.437,4.66),(.994,.028,.039))
        m.block("concrete_dark",(0,side*.423,1.003),(.995,.033,.069))
        m.block("concrete",(0,side*.43,1.046),(.991,.029,.046))
    m.block("face_concrete",(0,0,4.801),(.998,.89,.152))
    m=city.model("ReserveAnchor")
    for z in (1.398,3.627):
        m.tube("concrete_dark",(0,-.341,z),(0,-.356,z),.06,10)
        m.tube("grease",(0,-.357,z),(0,-.36,z),.039,10)
        m.tube("face_zinc",(0,-.363,z),(0,-.369,z),.027,6)
    m=city.model("ReserveJoint")
    m.block("face_zinc",(0,0,5.133),(.481,1.171,.095),bevel=.016)
    for side in (-1,1):
        for z in (1.066,3.806):
            m.block("face_steel",(0,side*.555,z),(.288,.041,.178),bevel=.008)
            for x in (-.081,.081):
                m.tube("face_zinc",(x,side*.573,z),(x,side*.591,z),.033,6)
    m=city.model("ReserveNorthMarker")
    for x in (-1.456,1.456):
        m.block("face_steel",(x,0,2.244),(.094,.145,1.466))
    m.block("face_steel",(0,-.098,2.254),(3.203,.102,1.303),bevel=.039)
    m.block("white",(0,-.156,2.254),(3.107,.025,1.206))
    m.block("jade",(0,-.181,2.254),(3.028,.032,1.133))
    m.sign("enamel","GREYLINE",(0,-.202,2.452),.35)
    m.sign("paper","SERVICE   /   NORTH",(0,-.202,2.027),.172)
    fixings(m,0,-.199,2.252,1.436,.491)
    m=city.model("ReservePostCap")
    m.block("face_zinc",(0,0,4.957),(1.079,.418,.105),bevel=.011)
    m.block("face_steel",(0,0,4.885),(1.024,.377,.056))
    for side in (-1,1):
        m.block("face_steel",(side*.482,0,2.432),(.053,.243,.372),bevel=.015)
        for z in (2.32,2.54):
            m.tube("zinc",(side*.507,0,z),(side*.536,0,z),.029,6)
    for side in (-1,1):
        for i in range(35):
            n=-90.96+i*4
            site(city,"PostCap",side*39.7,n,reach=63)
        for n,gap in ((49.3,6.5),(-91.1,0)):
            start=gap+4.8*side
            size=abs(39.8*side-start)/9.
            for i in range(9):
                e=start+side*(i+.5)*size
                site(city,"Lintel",e,n,scale=(size,1,1),reach=78)
                site(city,"Joint",e+side*size*.5,n,reach=57)
                for d in (-1,1):
                    # Stays on the outer face only.
                    site(city,"Anchor",e+size*d*.34,n,yaw=180 if n>0 else 0,reach=23)
    for e in (-4.8,17.91):
        site(city,"NorthMarker",e,49.68,yaw=180,reach=76)


def wire(m,pts,r=.022):
    for a,b in zip(pts,pts[1:]):
        m.tube("rubber",a,b,r,6)


def wall_lamp(m,x,y,z):
    m.block("face_steel",(x,y,z),(.747,.231,.43),bevel=.047)
    m.block("dark",(x,y-.121,z),(.659,.081,.388),bevel=.033)
    m.block("ceramic",(x,y-.177,z),(.55,.056,.264),bevel=.019)
    for d in range(-3,4):
        m.block("steel",(x+d*.089,y-.214,z),(.02,.033,.329))
    m.block("face_zinc",(x,y-.153,z+.224),(.802,.445,.034),(-8,0,0))
    m.block("face_steel",(x,y-.201,z-.175),(.649,.057,.044))


def service_hatch(city):
    m=city.model("ReserveMillRear")
    # Two recessed halves on a galvanized threshold with cast strap hinges.
    m.block("face_steel",(0,-.026,1.494),(3.671,.097,2.997),bevel=.022)
    for d in (-1,1):
        x=d*.888
        m.block("painted",(x,-.093,1.488),(1.745,.077,2.892),bevel=.018)
        m.block("face_zinc",(x,-.142,1.846),(1.611,.045,1.913),bevel=.009)
        m.block("dark",(x,-.171,1.843),(1.515,.018,1.818))
        for i in range(17):
            m.block("face_steel",(x,-.207,.991+i*.106),(1.499,.107,.047),(-37,0,0))
        for u in (-.716,.716):
            m.block("face_zinc",(x+u,-.198,1.842),(.056,.14,1.834))
        for h in (.177,.832,2.867):
            m.block("steel",(1.727*d,-.164,h),(.479,.066,.081),bevel=.014)
            m.tube("face_zinc",(1.808*d,-.193,h-.09),(1.808*d,-.193,h+.09),.051,10)
            for pos in (1.552,1.911):
                m.tube("zinc",(pos*d,-.169,h),(pos*d,-.217,h),.023,6)
        m.block("dark",(x,-.143,.506),(1.564,.029,.541))
        m.block("oxblood",(x,-.165,.506),(1.434,.024,.431))
        fixings(m,x,-.184,.506,.642,.169)
        m.sign("white","FAN     01" if d<0 else "FAN     02",(x,-.183,.508),.132)
    m.block("face_steel",(0,-.16,1.484),(.121,.102,2.934))
    m.block("face_zinc",(0,-.163,3.01),(3.953,.371,.078),(8,0,0))
    m.block("face_steel",(0,-.059,3.486),(3.457,.142,.649),bevel=.014)
    m.block("yellow",(0,-.144,3.486),(3.336,.042,.541))
    m.sign("ink","MILL    04   /   EXHAUST",(0,-.17,3.484),.194)
    for x in (-1.45,1.45):
        wall_lamp(m,x,-.075,4.299)
        wire(m,[(x,.025,4.374),(x,-.072,4.728),(x*.82,-.076,4.902),
                (x*.47,-.074,4.907),(0,-.067,4.928)])
    m.block("face_zinc",(0,-.062,4.917),(.361,.185,.347),bevel=.026)
    # Wall at N 47.65 m. Keep the western 1.2 m exit free.
    site(city,"MillRear",7.034,47.652,yaw=180,reach=84)


def exhaust(city):
    m=city.model("ReserveMillStack")
    # The original storey plates run behind a continuous steel sheet. Its
    # exposed edges are tied back to these girts, at the height of each deck.
    for z in (3.88,9.01,14.26,20.1):
        if z>5:
            m.block("face_steel",(0,-.053,z),(10.689,.154,.189))
            m.block("face_zinc",(0,-.137,z+.107),(10.701,.052,.067))
        else:
            m.block("face_steel",(-2.918,-.043,z),(4.814,.132,.158))
    for x in (-5.203,-4.26,-2.36,-.469,4.927):
        m.block("face_zinc",(x,-.043,10.776),(.148,.121,21.183))
        for h in (2.064,6.13,11.543,16.12,19.67):
            m.block("face_steel",(x,-.115,h),(.211,.071,.423))
            fixings(m,x,-.142,h,.063,.147)
    m.block("face_steel",(0,-.101,21.422),(10.814,.327,.182))
    for k in range(20):
        m.block("face_zinc",(-5.044+.54*k,-.051,13.113),(.022,.075,16.029))
    # Two bent ducts connect the intake hoppers to their rain hoods. The
    # dormant fan behind the fins is built from its own hub and blades.
    for x,r in ((-3.27,.374),(-1.463,.298)):
        for z in (6.652,8.135,10.162,12.113,14.652,16.959,19.023,20.982):
            m.tube("face_steel",(x,-.634,z-.06),(x,-.634,z+.072),r+.043,16)
            m.block("steel",(x,-.298,z),(.188,.572,.088))
        m.tube("face_zinc",(x,-.634,6.24),(x,-.634,21.99),r,20)
        for z in (6.167,21.901,22.103,22.223):
            m.tube("face_steel",(x,-.634,z),(x,-.634,z+.034),r+.031,20)
        for u in (-.63,.63):
            m.block("face_zinc",(x+r*u,-.634,22.157),(.051,.052,.389))
        m.tube("dark",(x,-.634,21.99),(x,-.634,22.027),r*.919,18)
        m.tube("face_zinc",(x,-.634,22.314),(x,-.634,22.383),r+.112,20)
        m.block("face_steel",(x,-.502,5.714),(1.386,1.155,1.223),bevel=.047)
        m.tube("rubber",(x,-1.056,5.728),(x,-1.108,5.728),.527,20)
        for i in range(6):
            angle=i*tau/6
            m.beam("face_zinc",(x,-1.139,5.728),
                   (x+.49*cos(angle),-1.139,5.728+.49*sin(angle)),.129,.036)
        m.tube("steel",(x,-1.108,5.728),(x,-1.198,5.728),.116,10)
        for k in range(9):
            m.block("face_zinc",(x,-1.233,5.238+.123*k),(1.167,.114,.036),(-22,0,0))
        for side in (-1,1):
            m.block("steel",(x+.57*side,-1.162,5.723),(.057,.193,1.108))
    # Exposed water-return pipe above the closed side of the north gate.
    for s in (-1,1):
        x=s*.19+3.663
        m.tube("oxblood",(x,-.264,5.282),(x,-.264,16.864),.102,10)
        for z in (5.386,7.299,9.194,11.782,13.766,15.43):
            m.tube("steel",(x,-.264,z),(x,-.264,z+.108),.136,10)
            m.block("face_steel",(x,-.123,z+.061),(.081,.262,.044))
        for z in (5.282,16.864):
            m.tube("rust",(x,-.266,z),(x,0,z),.107,10)
    wheel(m,3.853,-.426,6.82,.278)
    # Enamel panel on the access side, legible from the Brooklyn station.
    m.block("dark",(1.241,-.163,12.217),(3.374,.166,2.128),bevel=.049)
    m.block("painted",(1.241,-.268,12.217),(3.27,.057,2.041))
    m.sign("paper","04",(1.241,-.307,12.439),1.164)
    m.sign("white","G R A I N",(1.241,-.307,11.597),.279)
    fixings(m,1.24,-.298,12.217,1.52,.915,.035)
    site(city,"MillStack",9.11,47.65,yaw=180,reach=138)


def build(city):
    panels(city)
    service_hatch(city)
    exhaust(city)

