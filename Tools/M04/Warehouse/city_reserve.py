"""Fixed details of the working Brooklyn reserve, built around Farmstead.cpp.

Local coordinates are metres east and north of the pump court datum. Nothing in
this layer occupies a bed, swings with a door or replaces a live piece of kit.
The Reserve prefix allows Main to omit the entire set for the classic farm.
"""
from math import cos, pi, radians, sin, tau

from city_municipal import turned
import ny_plan


def site(city,name,e,n,z=0,yaw=0,reach=61,scale=1):
    city.place("Reserve"+name,(e-ny_plan.ORIGIN[0],n-ny_plan.ORIGIN[1],z),yaw,scale,reach)


def wheel(m,x,y,z,r):
    """Hand wheel facing the local street, with a shut-off spindle and nut."""
    m.tube("brass",(x,y+.137,z),(x,y-.043,z),r*.19,10)
    m.tube("face_steel",(x,y-.041,z),(x,y-.065,z),r*.24,6)
    ring=[(x+r*cos(i*tau/16),y,z+r*sin(i*tau/16)) for i in range(16)]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        m.beam("oxblood",a,b,r*.14)
    for a in ring[::4]:
        m.beam("oxblood",(x,y,z),a,r*.098)


def gate(city):
    # Bolt-on frames follow the actual leaves, parked on the outside tracks.
    m=city.model("ReserveSlide")
    for x in (-2.141,2.141):
        m.block("face_steel",(x,-.216,2.198),(.134,.178,4.364))
        for h in (.432,2.22,3.911):
            m.block("rust",(x,-.312,h),(.174,.038,.277),bevel=.011)
            for d in (-.087,.087):
                m.tube("zinc",(x,-.337,h+d),(x,-.359,h+d),.029,6)
    for h in (.228,2.22,4.196):
        m.block("face_steel",(0,-.211,h),(4.303,.164,.147))
    for s in (-1,1):
        m.beam("face_steel",(0,-.232,2.215),(s*2.09,-.232,.331),.107,.12)
        m.beam("face_steel",(0,-.232,2.225),(s*2.09,-.232,4.122),.107,.12)
        x=s*1.728
        m.block("face_steel",(x,.021,.203),(.527,.274,.159))
        m.tube("dark",(x,-.282,.178),(x,-.368,.178),.149,14)
        m.tube("face_zinc",(x,-.378,.178),(x,-.414,.178),.101,12)
        m.tube("steel",(x,-.422,.178),(x,-.434,.178),.048,6)
        m.block("rust",(x,-.292,.342),(.517,.121,.087))
        for h in (.786,3.51):
            m.block("ink",(s*2.038,-.346,h),(.374,.096,.456),bevel=.018)
            for off in (-.121,.121):
                m.block("old_paint",(s*2.038,-.409,h+off),(.356,.043,.092),(0,s*14,0))
    for x in (-1.24,1.24):
        m.block("face_steel",(x,-.341,2.23),(.054,.19,1.16))
    m.block("dark",(0,-.441,2.223),(2.847,.071,1.074),bevel=.021)
    m.block("white",(0,-.484,2.223),(2.725,.014,.951))
    m.block("painted",(0,-.504,2.223),(2.674,.031,.907))
    m.sign("paper","GREYLINE",(0,-.524,2.395),.257)
    m.sign("paper","SEED  RESERVE",(0,-.524,2.054),.141)
    for x in (-1.25,1.25):
        for z in (1.851,2.578):
            m.tube("steel",(x,-.518,z),(x,-.538,z),.019,6)

    m=city.model("ReservePillar")
    # The pillars are 1.68 by 1.53 m. A rolled cap catches the backlight on
    # either approach. Leave the centre and the original electric lamp open.
    m.block("face_steel",(0,0,6.276),(1.785,1.66,.164),bevel=.025)
    m.block("face_zinc",(0,0,6.38),(1.882,1.702,.078),bevel=.012)
    for side in (-1,1):
        for x in (-.681,.681):
            m.block("face_steel",(x,side*.793,5.529),(.082,.098,1.34))
            m.beam("steel",(x,side*.802,5.36),(x*.67,side*1.147,5.14),.047)
        m.block("face_steel",(0,side*.973,5.137),(1.43,.521,.093))
        for k in range(-4,5):
            m.block("steel",(.122*k,side*1.219,4.889),(.023,.018,.455))
        m.block("face_zinc",(0,side*1.218,4.652),(1.142,.032,.034))
        m.sign("paper","04",(0,side*.776,5.708),.566,"front" if side<0 else "back")

    m=city.model("ReserveDrive")
    m.block("dark",(0,-.051,.606),(.589,.377,.934),bevel=.028)
    m.block("face_zinc",(0,-.253,.774),(.518,.063,.483),bevel=.017)
    m.block("yellow",(0,-.29,.859),(.432,.014,.153))
    m.sign("ink","DRIVE",(0,-.3,.861),.083)
    for k in range(5):
        m.block("steel",(0,-.301,.58+k*.031),(.395,.043,.018),(-12,0,0))
    m.tube("steel",(0,-.14,.331),(0,-.321,.331),.134,12)
    wheel(m,0,-.415,.333,.176)
    m.block("rust",(0,0,.078),(.657,.689,.121))
    for x in (-.237,.237):
        m.tube("rubber",(x,.049,1.023),(x,.049,1.516),.026)
        m.beam("steel",(x,.049,1.516),(x,.287,1.701),.046)
        m.tube("rubber",(x,.281,1.699),(x,.685,1.699),.025)
        m.block("face_zinc",(x,.689,1.699),(.075,.099,.079))
    m.block("face_steel",(0,.702,1.709),(.642,.185,.341),bevel=.022)
    m.block("old_paint",(0,.601,1.711),(.222,.017,.116))
    m.sign("ink","24V",(0,.586,1.713),.065)

    m=city.model("ReserveGateBed")
    # Set the south apron in the bare strip between the raised spine and the
    # street. The steel wheel channels are still visible through the joints.
    for j,(y,length) in enumerate(((-1.592,1.37),(-.129,1.408),(.938,.658))):
        for i in (-1,1):
            m.block("concrete_dark" if j==1 else "floor",(i*1.75,y,.001),(3.467,length,.036),bevel=.006)
    for x in (-3.514,3.514):
        m.block("tread",(x,-.61,.024),(.142,3.35,.041))
    for i in range(-6,7):
        m.block("dark",(i*.497,-1.623,.031),(.398,.314,.027))
        m.block("old_paint",(i*.497,-1.624,.053),(.246,.332,.018),(0,0,14))

    for gap,y in ((0,-91.10),(6.5,49.3)):
        for sign in (-1,1):
            # The north channel runs against the loaded mill. Its inner
            # side is blind. Keep both drives accessible from the street.
            reverse=y>0
            if not reverse or sign<0:
                site(city,"Slide",gap+5.85*sign,y-1.3,reach=84)
            site(city,"Pillar",gap+4.8*sign,y,reach=106)
            site(city,"Drive",gap+4.79*sign,y+(1.39 if reverse else -2.19),yaw=180 if reverse else 0,reach=41)
    site(city,"GateBed",0,-91.86,reach=45)


def spine(city):
    m=city.model("ReserveLamp")
    turned(m,"face_steel",[(.002,.283),(.107,.283),(.134,.202),(.921,.191),(.999,.094)])
    for z,r in ((.182,.203),(.794,.202),(1.02,.107),(2.981,.107),(3.797,.099)):
        m.tube("face_zinc",(0,0,z),(0,0,z+.057),r,12)
    for i in range(6):
        x,y=.237*cos(tau*i/6),.237*sin(tau*i/6)
        m.tube("zinc",(x,y,.08),(x,y,.149),.026,6)
    m.block("face_steel",(0,-.182,.481),(.172,.079,.337),bevel=.027)
    m.block("face_zinc",(0,-.23,.481),(.13,.021,.267))
    m.block("old_paint",(0,-.242,.538),(.093,.016,.072))
    m.tube("rubber",(.04,-.087,.777),(.04,-.087,3.717),.022,6)
    m.beam("rubber",(.04,-.087,3.717),(-.856,-.087,3.743),.034)
    m.block("face_steel",(-.90,0,3.839),(.719,.488,.133),bevel=.051)
    for x in (-1.197,-.605):
        m.block("face_zinc",(x,0,3.697),(.041,.447,.197))
    for y in (-.193,.193):
        m.block("face_steel",(-.90,y,3.669),(.601,.041,.16))
    for i in range(6):
        m.block("steel",(-1.174+i*.109,0,3.589),(.012,.421,.011))
    for n in (-84.2,-65.5,-44.5,-22.5,-1.8):
        for d in (-1,1):
            site(city,"Lamp",3.55*d,n,yaw=180 if d<0 else 0)

    m=city.model("ReserveBay")
    # Removable stainless drain lids beside each three-metre concrete panel.
    for k in range(3):
        y=k-1
        m.block("dark",(0,y,.03),(.261,.943,.027))
        for x in (-.122,.122):
            m.block("face_zinc",(x,y,.047),(.026,.957,.021))
        for j in range(13):
            m.block("face_steel",(0,y+.073*(j-6),.049),(.24,.031,.022))
    m=city.model("ReserveDowel")
    for s in (-1,1):
        m.block("face_zinc",(s*.19,0,.018),(.247,.126,.022))
        m.tube("rust",(s*.186,0,.028),(s*.186,0,.04),.032,6)
        m.block("old_paint",(s*.19,0,.027),(.185,.076,.012))
    for k in range(30):
        y=-89.10+3*k
        for sign in (-1,1):
            if (k+int(sign>0))%4==0:
                site(city,"Bay",3.25*sign,y,reach=36)
        if k:
            site(city,"Dowel",0,y-1.496,z=.035,reach=33)



def water(city):
    m=city.model("ReserveRunnel")
    for x in (-.52,.52):
        m.block("steel",(x,0,.176),(.097,1.026,.071),bevel=.009)
        for y in (-.388,.388):
            m.tube("zinc",(x,y,.21),(x,y,.231),.029,6)
    for i in range(9):
        m.block("face_zinc",(0,(i-4)*.097,.202),(.996,.024,.016))
    m=city.model("ReserveSluice")
    for s in (-1,1):
        m.block("rust",(s*.378,0,.376),(.069,.099,.568))
        m.block("face_steel",(s*.378,0,.636),(.125,.138,.075))
        m.tube("zinc",(s*.378,0,.662),(s*.378,0,.702),.032,6)
    m.block("face_steel",(0,0,.618),(.839,.128,.039))
    m.block("face_zinc",(0,0,.222),(.706,.054,.258))
    m.block("steel",(0,0,.363),(.713,.083,.057))
    m.tube("brass",(0,0,.27),(0,0,.831),.027,10)
    for i in range(8):
        y=.466+i*.036
        m.tube("face_steel",(0,0,y),(0,0,y+.01),.031)
    ring=[(.173*cos(a*tau/16),.173*sin(a*tau/16),.814) for a in range(16)]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        m.beam("oxblood",a,b,.022)
    for p in ring[::4]:
        m.beam("oxblood",(0,0,.814),p,.017)
    m.block("yellow",(.243,-.071,.581),(.164,.014,.112))
    m.sign("ink","IN",(.243,-.082,.58),.055)
    for n in (-11.5,-33.5,-55.5):
        for dy in (-6.81,0,6.81):
            site(city,"Runnel",-19.44,n+dy,reach=26)
        site(city,"Sluice",-19.44,n+8.053,reach=38)

    # The live float is on the east. Leave its sight line open and tap off
    # the southern face into two butterfly valves and a return manifold.
    m=city.model("ReserveTank")
    turned(m,"concrete_dark",[(-.047,2.558),(.142,2.557),(.203,2.422)],32)
    for z in (1.206,2.218,3.297,4.729):
        turned(m,"face_steel",[(z-.024,2.36),(z-.019,2.412),(z+.019,2.412),(z+.025,2.374)],32)
    for i in range(28):
        a=tau*i/28
        x,y=cos(a),sin(a)
        for z in (.45,3.66,5.12):
            m.tube("dark",(2.443*x,2.443*y,z),(2.511*x,2.511*y,z),.026,6)
        if i%2==1:
            m.tube("face_zinc",(2.39*x,2.39*y,.238),(2.39*x,2.39*y,5.123),.013,6)
    m.tube("face_steel",(.968,.114,5.168),(.968,.114,5.369),.416,20)
    m.tube("face_zinc",(.968,.114,5.369),(.968,.114,5.406),.453,20)
    m.block("steel",(.967,.115,5.465),(.443,.049,.044))
    for x in (.771,1.163):
        m.block("steel",(x,.115,5.423),(.036,.049,.123))
    m.block("face_steel",(2.419,-.61,2.12),(.276,.467,.499),bevel=.031)
    m.tube("ink",(2.51,-.61,2.12),(2.586,-.61,2.12),.202,18)
    m.tube("paper",(2.586,-.61,2.12),(2.594,-.61,2.12),.17,18)
    for i in range(11):
        a=(i-5)*.427
        m.beam("ink",(2.599,-.61+.133*sin(a),2.12+.133*cos(a)),
                     (2.599,-.61+.168*sin(a),2.12+.168*cos(a)),.011)
    m.beam("oxblood",(2.608,-.61,2.12),(2.608,-.676,2.234),.019)
    m.sign("ink","BAR",(2.605,-.61,2.045),.028,"right")
    m.tube("face_steel",(2.454,-.614,.825),(2.454,-.614,1.916),.041)
    m.tube("rust",(2.239,-.61,.862),(2.632,-.61,.862),.111)
    for x in (2.414,2.611):
        m.tube("face_steel",(x,-.61,.862),(x+.057,-.61,.862),.16,12)
    m.tube("rust",(2.649,-.61,.855),(2.649,-.61,.079),.109,12)
    m.tube("steel",(2.649,-.61,.77),(2.649,-.837,.77),.044)
    wheel(m,2.649,-.976,.77,.172)
    m.tube("steel",(2.643,-.61,.021),(2.643,-.61,.129),.188,12)
    m.block("dark",(2.415,.578,2.005),(.239,.388,2.83))
    for j in range(8):
        z=1.06+j*.32
        m.sign("white",str(j+1),(2.541,.553,z),.137,"right")
        for i in range(3):
            m.block("yellow",(2.545,.416,z+i*.105),(.021,.126 if not i else .064,.026))
    for j,n in enumerate((-72.3,-77.9)):
        site(city,"Tank",-32.3,n)
        tag="TankID"+str(j)
        m=city.model("Reserve"+tag)
        m.block("dark",(2.394,0,4.154),(.152,1.128,.49),bevel=.022)
        m.block("painted",(2.481,0,4.154),(.025,1.067,.423))
        m.sign("white","R 0"+str(j+1),(2.499,0,4.154),.224,"right")
        site(city,tag,-32.3,n)


def storage(city):
    m=city.model("ReserveBin")
    # A continuous shell carries folded lap joints, with seam screws in each
    # vertical stiffener. Interrupt the middle joints for the original numbers.
    for z in (2.94,4.42,5.89,8.63,9.82,11.02,13.56,14.83,17.69,18.81):
        turned(m,"face_zinc",[(z-.053,3.86),(z-.031,3.931),(z+.009,3.943),(z+.041,3.857)],48)
    for k in range(24):
        x,y=cos(k*pi/12),sin(k*pi/12)
        for h in (1.83,7.36,12.30,19.80):
            m.tube("steel",(3.917*x,3.917*y,h),(4.021*x,4.021*y,h),.038,6)
    for d in (-1,1):
        x=d*1.32
        m.tube("dark",(x,0,22.121),(x,0,22.22),.64,20)
        for h in (22.223,22.332,22.441,22.55):
            m.tube("face_zinc",(x,0,h),(x,0,h+.046),.696,20)
        for a in range(6):
            u,v=cos(a*pi/3),sin(a*pi/3)
            m.tube("face_steel",(x+.634*u,.634*v,22.184),(x+.634*u,.634*v,22.634),.036,6)
        m.tube("steel",(x,0,22.616),(x,0,22.718),.744,20)
        verts=[(x+.747*cos(a*pi/10),.747*sin(a*pi/10),22.72) for a in range(20)]
        m.surface("face_zinc",verts+[(x,0,22.941)],[(i,(i+1)%20,20) for i in range(20)])
    # Existing hoist on the front-right tangent of the bin.
    for h in (4.42,9.34,14.27,18.86):
        for s in (-1,1):
            m.tube("steel",(1.8+s*.129,-3.71,h),(1.8+s*.129,-3.81,h),.034,6)
        m.block("face_steel",(1.8,-3.798,h),(.447,.074,.117))
    m.tube("rust",(1.80,-3.56,20.09),(1.8,-3.56,21.65),.172,12)
    m.tube("zinc",(1.80,-3.56,21.57),(1.81,-1.48,21.57),.17,12)
    m.tube("face_steel",(1.81,-1.48,21.57),(1.81,-1.48,20.61),.17,12)
    for y in (-3.25,-1.815):
        m.tube("face_steel",(1.8,y,21.57),(1.8,y+.078,21.57),.22,12)
    for e in (-32.1,-23.7):
        site(city,"Bin",e,36.6,reach=137)
    m=city.model("ReserveConveyor")
    for off in (-.411,.411):
        m.block("face_zinc",(0,off,0),(1,.063,.081))
    for x in (-.333,0,.333):
        m.tube("face_steel",(x,-.432,.037),(x,.432,.037),.046)
    for i in range(9):
        site(city,"Conveyor",-18.6+i*1.02,36,17.916,reach=74)
    for i in range(10):
        site(city,"Conveyor",-5.97+i,36,17.916,reach=74)


def build(city):
    gate(city)
    spine(city)
    water(city)
    storage(city)

