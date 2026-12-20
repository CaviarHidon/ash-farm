"""Passenger information for walking transfers and the Brooklyn approach.

These are fittings on the ny_transit and lost_city structures. They can be
exported alone, without the detail assemblies in city_railworks.
"""
from collections import defaultdict

import ny_plan
import ny_transit as rail


# The names on the network map and entry lintels are uppercase. Use mixed
# case on the station wall, retaining abbreviations read as individual letters.
_TITLES = {"WTC":"World Trade Center", "JFK":"JFK Airport", "EAST NY":"East NY"}
_LOCAL = {"SOUTH YARD":"04 Basin access","KINGS HWY":"Greyline Farm","JFK":"Terminals"}


def _bullet(m,code,x,y,z,r):
    m.tube(rail._PAINT[code],(x,y,z),(x,y-.013,z),r,20)
    ink = "ink" if code in ("Q","L","7","LIRR") else "enamel"
    m.sign(ink,code,(x,y-.019,z),r*(1.19 if len(code)==1 else 1.85/len(code)))


def _name_board(city,name,lines):
    key = "StationName_"+name.replace(" ","_")
    m = city.model(key)
    m.block("ink",(0,0,0),(3.527,.093,.736),bevel=.014)
    m.block("enamel",(0,-.048,.308),(3.435,.009,.024))
    # Read left to right from the tracks, even when the slope runs in the
    # opposite direction. A single board serves both sides of a transfer.
    for i,code in enumerate(reversed(lines)):
        _bullet(m,code,1.46-.449*i,-.045,-.018,.201)
    title = _TITLES.get(name,name.title())
    left,right = -1.635,1.2-.449*(len(lines)-1)
    x = (left+right)/2
    h = min(.255,(right-left)/(.931*len(title)))
    m.sign("enamel",title,(x,-.057,.091),h)
    m.sign("paper",_LOCAL.get(name,"Street transfer"),(x,-.057,-.191),.101)
    return key


def _mounts(city):
    # Bolt into the low platform wall either side of the bench. Both
    # diagonal straps stop inside the rear 27 cm of the platform.
    m = city.model("StationStraps")
    for side in (-1,1):
        x = side*1.392
        m.block("dark",(x,.073,-.587),(.094,.075,1.637))
        m.block("steel",(x,.006,-.826),(.122,.182,.09))
        m.beam("rust",(x,.058,-.848),(side*.9,.056,-.37),.049)
        m.block("steel",(side*1.755,0,0),(.041,.118,.76))
        for z in (-.252,.224):
            m.tube("zinc",(side*1.697,-.044,z),(side*1.697,-.061,z),.018,6)
        for z in (-1.27,-1.09):
            m.block("steel",(x,.062,z),(.173,.155,.118))
            m.tube("dark",(x,-.014,z),(x,-.038,z),.022,6)
    m.block("steel",(0,0,.382),(3.581,.129,.034))
    m.block("rust",(0,0,-.379),(3.581,.121,.029))

    # Suspension rods stiffen the overhanging corners of the *platform*.
    # Nothing projects over the running rails or down into the road.
    m = city.model("StationKnee")
    m.block("steel",(0,1.737,-1.641),(.266,.129,.493))
    m.block("dark",(0,2.992,-.487),(.197,2.717,.122))
    for side in (-1,1):
        x = side*.093
        m.beam("rust",(x,1.761,-1.765),(x,4.103,-.519),.085,.115)
        m.beam("steel",(x,2.958,-1.125),(x,2.958,-.531),.078)
        for y,z in ((1.8,-1.741),(2.969,-1.116),(4.036,-.547)):
            m.tube("dark",(x,y,z),(side*.171,y,z),.034,6)
    m.block("steel",(0,4.144,-.417),(.322,.413,.188))


def _line_map(city,connections):
    m = city.model("StationBrighton")
    m.block("steel",(0,0,1.433),(1.293,.089,1.706),bevel=.019)
    m.block("paper",(0,-.048,1.433),(1.215,.014,1.644))
    m.block("ink",(0,-.062,2.101),(1.21,.019,.294))
    _bullet(m,"Q",-.434,-.066,2.098,.113)
    m.sign("enamel","Brighton Line",(.129,-.077,2.102),.094)
    # A route strip, in the same order as the nine-line city atlas. Only
    # named shared stops are transfers. Grade crossings do not count.
    stations = rail.STATIONS["Q"]
    lo,hi = .728,1.839
    m.block("yellow",(-.446,-.061,(lo+hi)/2),(.072,.02,hi-lo))
    for i,(name,_,_) in enumerate(stations):
        z = lo+(hi-lo)*i/(len(stations)-1)
        m.tube("ink",(-.446,-.068,z),(-.446,-.077,z),.046,12)
        m.tube("enamel",(-.446,-.075,z),(-.446,-.084,z),.022,12)
        m.sign("ink",name.title(),(.012,-.066,z),.069)
        for code in connections[name]:
            if code!="Q":
                _bullet(m,code,.449,-.056,z,.058)
    for x in (-.585,.585):
        m.block("dark",(x,.048,.695),(.064,.092,1.394))
        m.block("steel",(x,.018,.043),(.145,.176,.086))
        for z in (.681,1.887):
            m.tube("dark",(x,-.043,z),(x,-.069,z),.013,6)


def _service(city):
    # Historical subway fares, dated on the paper insert. See the MTA's
    # August 2023 fare leaflet at https://www.mta.info/document/118601 .
    m = city.model("StationFare")
    m.block("dark",(0,0,0),(.703,.078,.682),bevel=.017)
    m.block("paper",(0,-.042,0),(.632,.015,.621))
    m.block("ink",(0,-.054,.239),(.631,.017,.136))
    m.sign("enamel","Subway fares",(0,-.069,.238),.059)
    for label,z,h in (("Base     $2.90",.091,.051),("Reduced     $1.45",-.026,.043),
                      ("7 days     $34",-.12,.043),("AUG 20  2023",-.252,.038)):
        m.sign("ink",label,(0,-.056,z),h)
    m.block("ink",(0,-.054,-.184),(.556,.009,.009))
    for side in (-1,1):
        m.block("rust",(side*.264,.042,-.423),(.056,.06,.318))
        for z in (-.275,.275):
            m.tube("steel",(side*.286,-.047,z),(side*.286,-.059,z),.012,6)

    m = city.model("StationService")
    m.block("dark",(0,0,.095),(.936,.389,.19))
    m.block("steel",(0,0,.677),(.854,.333,1.036),bevel=.021)
    m.block("rust",(0,0,1.202),(.916,.395,.048))
    m.block("dark",(0,-.176,.68),(.773,.036,.911))
    m.block("steel",(0,-.198,.68),(.735,.027,.87))
    for z in (.316,.478,.904,1.065):
        m.tube("dark",(-.371,-.214,z-.051),(-.371,-.214,z+.051),.021)
    for i in range(5):
        m.block("dark",(-.048,-.215,.34+.045*i),(.446,.022,.021),(-13,0,0))
    m.block("dark",(.275,-.223,.726),(.077,.039,.235))
    m.tube("zinc",(.275,-.263,.676),(.275,-.263,.78),.018)
    for z in (.685,.771):
        m.tube("zinc",(.275,-.233,z),(.275,-.273,z),.015)
    m.block("ink",(-.058,-.219,.964),(.526,.021,.155))
    m.sign("paper","SIGNALS",(-.058,-.237,.966),.063)
    m.tube("ink",(-.195,-.212,.731),(-.195,-.232,.731),.085,16)
    m.tube("paper",(-.195,-.23,.731),(-.195,-.237,.731),.069,16)
    m.beam("dark",(-.195,-.24,.731),(-.229,-.24,.766),.009)
    for i in range(3):
        x = -.023+.079*i
        m.tube("dark",(x,-.21,.73),(x,-.227,.73),.032)
        m.tube("rust",(x,-.226,.73),(x,-.242,.73),.02)
    for side in (-1,1):
        x = side*.449
        m.tube("dark",(x,0,.232),(x,0,.873),.021)
        m.tube("steel",(x,0,.873),(side*.414,0,.873),.027)
        m.tube("steel",(x,0,.248),(side*.414,0,.248),.027)


def _approach(city):
    # The pylons and both faces of the large overhead sign already exist.
    # Wrap their edges, leaving the three active luminaires uncovered.
    m = city.model("StationPortal")
    for side in (-1,1):
        x = side*4.78
        m.block("dark",(x,0,.293),(.415,.501,.577))
        for z in (.592,1.371,4.522,6.164):
            m.block("steel",(x,0,z),(.447,.488,.134))
            for dx in (-.145,.145):
                m.tube("dark",(x+dx,-.26,z),(x+dx,.26,z),.034,6)
        for dx in (-.148,.148):
            m.block("steel",(x+dx,-.194,3.472),(.062,.055,5.859))
        for i in range(3):
            m.block("yellow",(x,-.201,.755+i*.226),(.23,.042,.103),(0,25,0))
        for y in (-.173,.173):
            m.beam("rust",(x,y,4.385),(side*2.709,y,6.441),.083)
            m.beam("steel",(x,y,5.611),(side*3.499,y,5.652),.074)
        m.block("steel",(side*5.084,-.047,7.458),(.148,.666,2.246))
        for i in range(8):
            m.tube("dark",(side*5.083,-.375,6.591+i*.243),
                   (side*5.083,-.405,6.591+i*.243),.033,6)
        # Drivers heading south see the return arrows beside '04 / BASIN'.
        u = side*3.783
        m.block("old_paint",(u,.263,7.392),(.095,.061,.767))
        for s in (-1,1):
            m.beam("old_paint",(u,.262,7.771),(u+s*.288,.262,7.469),.062,.103)
    for z in (6.368,8.519):
        m.block("steel",(0,-.021,z),(10.374,.559,.087))
    for x in (-3.9,0,3.9):
        m.block("dark",(x,-.331,8.631),(1.136,.282,.058))
        for i in range(-2,3):
            m.tube("steel",(x+i*.2,-.441,8.476),(x+i*.2,-.441,8.604),.011,6)
    # An advance sign on the east post, on the same side as the Q ramp.
    m.block("ink",(4.78,-.276,3.102),(1.631,.112,.736),bevel=.015)
    _bullet(m,"Q",4.302,-.331,3.119,.218)
    m.sign("enamel","South",(4.997,-.343,3.224),.158)
    m.sign("enamel","Yard",(4.997,-.343,3.003),.158)
    for y,z in ((-937,-93.15),(-584,0)):
        city.place("StationPortal",(14*ny_plan.DX,y,z),reach=118)


def build(city):
    _approach(city)
    _service(city)
    _mounts(city)
    lines = defaultdict(list)
    stops = list(rail._stops())
    for s in stops:
        lines[s.name].append(s.code)
    _line_map(city,lines)
    boards = {name:_name_board(city,name,codes) for name,codes in lines.items()
              if len(codes)>1 or name in _LOCAL}
    for s in stops:
        yaw = (0 if s.horizontal else -90)+(180 if s.side<0 else 0)
        def put(name,u,v,z,reach):
            city.place(name,s.pos(u,v,s.floor+z),yaw,reach=reach)
        if s.name in boards:
            put(boards[s.name],-2.755,4.054,1.714,62)
            put("StationStraps",-2.755,4.054,1.714,62)
            for u in (-s.end+1.65,-6.795,5.2,s.end-1.65):
                put("StationKnee",u,0,0,72)
            put("StationService",-5.55,3.981,0,45)
            if s.code in ("Q","1","4","7","A","L"):
                put("StationFare",-5.55,3.982,1.681,35)
        if s.code=="Q":
            # At Kings Highway the diagram greets riders at the top of the
            # ramp and leaves the open bay facing the farm unobstructed.
            put("StationBrighton",7.85 if s.name=="KINGS HWY" else 2.828,4.038,0,46)
