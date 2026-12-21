"""Export the field map from the same street, parcel and rail data as the FBX.

Run python -B Tools/M04/Warehouse/ny_atlas.py. No GIS or drawing packages needed.
"""
from collections import Counter, defaultdict
from html import escape
import json
from math import cos, dist, radians, sin, tau
from pathlib import Path

import ny_curve
import ny_housing
import ny_maple, ny_villa, ny_cedar
import ny_lanes
import ny_plan as plan
import ny_transit as rail


ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "Docs/Look/NYC.svg"
EARTH, INK, MIST, IVORY = "#382a21", "#211b17", "#d6c3a7", "#f6ecd8"
AMBER, AQUA, MOSS, RULE = "#f2b361", "#93cada", "#68704c", "#735444"
LAND = {"Downtown":"#84634b", "Midtown":"#876a50", "Harlem":"#735740",
        "Bronx":"#6b5e50", "Brooklyn":"#784f41", "Queens":"#67605a"}
BRIDGES = {"Brooklyn":"布鲁克林桥","Manhattan":"曼哈顿桥","Williamsburg":"威廉斯堡桥",
           "Queensboro":"皇后区大桥","RFK":"罗伯特·肯尼迪桥","Macombs Dam":"马科姆斯坝桥",
           "University Heights":"大学高地桥","Broadway":"百老汇桥","Bronx Whitestone":"白石桥",
           "Throgs Neck":"斯罗格斯颈桥"}
TUNNELS = {"Battery":"布鲁克林–炮台公园隧道", "Queens Midtown":"皇后区–中城隧道"}
# Use the same pictograms in the key and on the actual lots. Each path sits
# inside a 20 x 20 symbol around (0,0).
SYMBOLS = {
    "hospital":("医院","M-6 0H6M0 -6V6"),
    "shelter":("避难所","M-7 4L0 -6 7 4ZM0 -5V4"),
    "police":("警局","M-5 -4L0 -6 5 -4V0Q4 4 0 6Q-4 4 -5 0Z"),
    "fire":("消防站","M0 6Q-8 3 -3 -4L-1 -1 1 -7Q10 4 0 6Z"),
    "school":("学校","M-6 -5L0 -3 6 -5V4L0 6 -6 4ZM0 -3V6"),
    "market":("市场","M-6 -1L-4 -5H4L6 -1ZM-4 -1V5H4V-1"),
    "power":("电站","M2 -7L-4 1H1L-2 7 5 -2H0Z"),
    "water":("供水","M0 -7Q10 5 0 6Q-10 5 0 -7Z"),
    "waste":("污水厂","M-6 -3Q-3 -6 0 -3T6 -3M-6 2Q-3 -1 0 2T6 2M-6 6H6"),
    "theatre":("剧院","M-6 -5H6V5L2 2 0 -3 -2 2 -6 5Z"),
    "station":("车站","M-4 2V-5H4V2ZM-2 2L-5 6M2 2L5 6M-4 -1H4"),
    "depot":("救援仓","M-6 5V-3L0 -6 6 -3V5ZM-3 5V0H3V5"),
    "park":("公园","M-6 3L0 -6 6 3ZM0 3V6"),
    "stadium":("球场","M-6 -4H6V4H-6ZM0 -4V4"),
}


def project(x,y):
    """Local metres, with north pointing up the page."""
    return 720+x, 1820-y


def pt(i,j):
    return project(*plan.metres((i,j)))


def points(path):
    return " ".join(f"{x:g},{y:g}" for x,y in path)


def boundary(i,j,w,h,streets):
    """Share the same bends on both sides of a street, including large sites."""
    perimeter = ([(i,y) for y in range(j,j+h)] +
                 [(x,j+h) for x in range(i,i+w)] +
                 [(i+w,y) for y in range(j+h,j,-1)] +
                 [(x,j) for x in range(i+w,i,-1)])
    for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):
        if (a,b) in streets:
            yield from streets[a,b][:-1]
        elif (b,a) in streets:
            yield from streets[b,a][:0:-1]
        else:
            # The two parcels share a fill here, with no road between them.
            yield project(*ny_lanes.node(a))


def footprint(home):
    # Rotate in the author's east/north frame before flipping north for SVG.
    angle = radians(home.yaw)
    c,s = cos(angle), sin(angle)
    for i,j in ((-1,1),(1,1),(1,-1),(-1,-1)):
        u,v = i*home.w/2,j*home.h/2
        yield project(home.x+c*u-s*v,home.y+s*u+c*v)


class Map:
    def __init__(self):
        self.rows = ['<svg xmlns="http://www.w3.org/2000/svg" '
                     'xmlns:xlink="http://www.w3.org/1999/xlink" width="2260" height="2640" '
                     'viewBox="0 0 2260 2640" lang="zh-CN">',
                     '<title>灰烬农场 · 纽约废城交通图</title>',
                     '<desc>游戏地图。铁路按线路着色，琥珀数字对应桥梁索引，右下角为公共设施图例。</desc>',
                     '<g font-family="Microsoft YaHei" '
                     'stroke-linecap="round" stroke-linejoin="round">']

    def box(self, x,y,w,h,color,r=0):
        self.rows.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"'
                         f' rx="{r:g}" fill="{color}"/>')

    def line(self, path, stroke, width=1, dash=""):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.rows.append(f'<polyline points="{points(path)}" stroke="{stroke}"'
                         f' stroke-width="{width}" fill="none"{extra}/>')

    def dot(self,x,y,r,color,stroke="none",width=1):
        self.rows.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{color}"'
                         f' stroke="{stroke}" stroke-width="{width}"/>')

    def text(self,x,y,s,size,fill=IVORY,align="start",bold=False):
        self.rows.append(f'<text x="{x:g}" y="{y:g}" text-anchor="{align}" fill="{fill}"'
                         f' font-size="{size}" font-weight="{700 if bold else 400}">{escape(str(s))}</text>')

    def layer(self,name):
        self.rows.append(f'</g><g id="{name}" font-family="Microsoft YaHei"'
                         ' stroke-linecap="round" stroke-linejoin="round">')

    def title(self,x,y,name,code):
        self.box(x,y-24,5,25,AMBER)
        self.text(x+18,y,name,26,IVORY,bold=True)
        self.text(x+147,y-1,code,16,MIST)

    def symbol(self,x,y,kind):
        self.rows.append(f'<use x="{x:g}" y="{y:g}" xlink:href="#{kind}"/>')

    def save(self):
        DEST.write_text("\n".join(self.rows+['</g></svg>'])+"\n", encoding="utf-8")


def terrain(m):
    """Dry washes, dune crests and survey ticks. Decorative relief, not elevation data."""
    m.layer("badlands")
    m.box(0,0,2260,2640,EARTH)
    # Patchy desert varnish and broken ridgelines. The outlines grow from
    # a common centre, using the same harmonics for neighbouring strata.
    for x,y,w,h,phase in ((670,158,625,284,3),(1670,740,612,317,9),
                          (1130,1510,394,782,5),(236,2190,523,371,8),
                          (1370,2463,552,407,2),(2080,1830,606,591,1),
                          (572,1327,316,483,4)):
        for layer in range(11,0,-1):
            outline = []
            for step in range(88):
                t = tau*step/88
                radius = (layer/11)*(.95+.14*sin(3*t+phase)+.085*cos(6*t-phase)
                                     +.03*sin(13*t+phase)+.015*cos(22*t+layer*.14))
                outline.append((round(x+w*radius*(cos(t)+.38*sin(t))),
                                round(y+h*radius*sin(t))))
            fill = {11:"#3e2d22",7:"#443125",3:"#4c3628"}.get(layer,"none")
            m.rows.append(f'<polygon points="{points(outline)}" stroke="#543b2a"'
                          f' fill="{fill}" stroke-width="1.4"/>')
    for i in range(-13,31,4):
        for j in range(-17,44,4):
            x,y = pt(i,j)
            m.line([(x-4,y),(x+4,y)],"#78563c",1.5)
            m.line([(x,y-4),(x,y+4)],"#78563c",1.5)
    m.box(0,0,457,1760,"#2b231d")
    m.box(0,0,742,334,"#2b231d")
    m.line([(457,1760),(457,334),(742,334),(742,0)],RULE,2)


def base(m,cells,lots,edges):
    m.rows.append('<defs>')
    for key,(label,path) in SYMBOLS.items():
        c = {"hospital":"#ff9271","shelter":AMBER,"fire":"#ff9271","water":AQUA,
             "depot":AMBER,"station":AMBER,"park":"#b7da8e","power":AMBER}.get(key,IVORY)
        m.rows.append(f'<g id="{key}"><title>{label}</title>')
        m.dot(0,0,10,INK)
        m.rows.append(f'<path stroke="{c}" stroke-width="2" fill="none" d="{path}"/></g>')
    m.rows.append('</defs>')
    terrain(m)
    m.layer("lots")
    streets = {(a,b):[project(*p) for p in ny_lanes.line(a,b)] for a,b in edges}
    grouped,roofs = defaultdict(list),defaultdict(list)
    housing,_ = ny_housing.inventory()
    offices = ny_housing.fallen_offices()
    for (i,j),(w,h,k) in lots.items():
        x,y = pt(i,j+h)
        color = {"park":MOSS,"farm":"#7c6039"}.get(k,LAND[cells[i,j]])
        grouped[color].append("M"+points(boundary(i,j,w,h,streets))+"Z")
        if k in ("park","airport","farm"):
            continue
        if (i,j) in housing:
            for unit in housing[i,j]:
                if unit.seed == ny_cedar.SEED and (i,j)==ny_cedar.LOT:
                    sx,sy=project(ny_cedar.X-5.5,ny_cedar.Y+13)
                    roofs[AMBER].append(f"M{sx} {sy}h11v13h-4v1.5h-7Z")
                    continue
                if unit.seed == ny_villa.SEED and (i,j)==ny_villa.LOT:
                    sx,sy=project(ny_villa.X-6,ny_villa.Y+12)
                    roofs[AMBER].append(f"M{sx} {sy}h12v14h-12Z")
                    continue
                if unit.seed == ny_maple.SEED and (i,j) == ny_maple.LOT:
                    sx,sy=project(ny_maple.X-5,ny_maple.Y+12)
                    roofs[AMBER].append(f"M{sx} {sy}h10v12h-10ZM{sx+10.7} {sy}h4v6h-4Z")
                    continue
                color = "#b36e4c" if unit.ruined else "#3c3531"
                roofs[color].append("M"+points(footprint(unit))+"Z")
            continue
        # Roof inset follows the actual parcel edges, including multi-block campuses.
        roof_color = "#b36e4c" if (i,j) in offices else "#3c3531" if k=="block" else "#48392e"
        roofs[roof_color].append(
            f"M{x+7} {y+7}h{w*plan.DX-14}v{h*plan.DY-14}h{-w*plan.DX+14}Z")
    for color,paths in (*grouped.items(),*roofs.items()):
        m.rows.append(f'<path fill="{color}" d="{"".join(paths)}"/>')
    m.layer("streets")
    strokes = defaultdict(list)
    for (a,b),path in streets.items():
        # Keep narrow lanes visible and leave the wider rail colours dominant.
        width = max(1.25, min(4, round(.55*ny_lanes.width(a,b),1)))
        strokes[width].append("M"+points(path))
    for width,paths in sorted(strokes.items()):
        m.rows.append(f'<path d="{"".join(paths)}" stroke="#c1a98b" stroke-width="{width}" fill="none"/>')
    m.line([pt(*p) for p in plan.BROADWAY],AMBER,5)
    m.layer("facilities")
    for (i,j),(w,h,kind) in lots.items():
        x,y = pt(i+w/2,j+h/2)
        if kind in SYMBOLS:
            m.symbol(x,y,kind)
        elif kind=="airport":
            m.box(x-77,y-44,154,88,"#39332d",5)
            for off in (-29,29):
                m.line([(x-68,y+off),(x+68,y+off)],MIST,2,"8 5")
            m.text(x,y+7,"JFK  肯尼迪" if j==0 else "LGA  拉瓜迪亚",18,IVORY,"middle",True)


def crossings(m):
    m.layer("crossings")
    for a,b,_ in plan.BRIDGES.values():
        path = [pt(*a),pt(*b)]
        m.line(path,INK,21)
        m.line(path,AMBER,17)
        m.line(path,INK,9)
    for a,b in plan.TUNNELS.values():
        path = [pt(*a),pt(*b)]
        m.line(path,INK,21)
        m.line(path,"#a4b6e9",17,"6 8")
        m.line(path,INK,9)
    m.layer("approach")
    ex,ey = pt(*plan.ENTRY)
    m.line([(ex,ey),(ex,ey+173)],AMBER,7)
    m.line([(ex-13,ey+157),(ex,ey+173),(ex+13,ey+157)],AMBER,6)
    m.text(ex-30,ey+99,"04   CITY   ↑",18,AMBER,"end",True)
    m.text(ex+30,ey+99,"↓   BASIN",18,AMBER,bold=True)
    m.text(ex,ey+210,"至旱谷",23,IVORY,"middle",True)
    m.text(ex-58,ey+44,"南场站",22,IVORY,"end",True)


def farm(m):
    # Map reference and enlarged north yard. Homestead coordinates are
    # centimetres relative to the spawn. Track geometry uses city metres.
    m.layer("greyline")
    i,j,w,h = plan.FARM
    u,v = pt(*plan.HOME)
    a,b = pt(i,j+h)
    right,bottom = pt(i+w,j)
    m.line([(a+5,b+5),(right-7,b+5),(right-7,bottom-5),(a+5,bottom-5),(a+5,b+5)],AMBER,3)
    m.dot(u,v,12,INK,AMBER,4)
    m.dot(u,v,5,IVORY)
    m.text(u,v+39,"灰线",21,IVORY,"middle",True)
    m.line([(a,b),(1088,b),(1030,2080)],AMBER,2.5,"6 8")
    m.box(64,1840,969,594,INK,7)
    m.box(72,1908,953,518,"#4c362a")
    m.title(92,1886,"灰线农场","GREYLINE   /   BROOKLYN")
    m.text(995,1886,"经典农庄 · 北区放大图",20,MIST,"end")
    scale = 6.75
    hx,hy = plan.metres(plan.HOME)
    def yard(x,y):
        return 522+scale*x,2345-scale*y
    def city(x,y,*_):
        return yard(x-hx,y-hy)
    left,top = city(*plan.metres((i,j+h)))
    east,_ = city(*plan.metres((i+w,j+h)))
    # West and east streets are tangent to the farm. Show the Q line in
    # section up to its first stop north of the farm's centre.
    roads = ([(105,top),(992,top)],[(left,top),(left,2391)],[(east,top),(east,2391)])
    for color,width,dash in (("#967252",65,""),("#413732",60,""),(MIST,2,"18 25")):
        for road in roads:
            m.line(road,color,width,dash)
    m.box(left+39,top+38,east-left-78,2426-top-38,"#644b35")
    m.box(*yard(-22.5,10),45*scale,20*scale,"#706443")
    m.line([(east,1918),(east,2417)],INK,18)
    m.line([(east,1918),(east,2417)],rail.COLORS["Q"],10)
    station = next(s for s in rail._stops() if s.name=="KINGS HWY")
    entry = [city(*p) for p in station.path()]
    m.line(entry,INK,15)
    m.line(entry,IVORY,6)
    footpath = [yard(x/100,y/100) for x,y,_ in plan.paths()["NY_FarmToQ"]]
    assert dist(footpath[-1],entry[0]) < .1, "Station ramp no longer meets the walking route"
    m.line(footpath,INK,10)
    m.line(footpath,AMBER,6,"11 7")
    m.text(573,2007,"至 Q 线坡道",19,IVORY,bold=True)
    m.dot(*entry[0],7,INK,IVORY,3)
    sx,sy = city(station.x,station.y)
    m.dot(sx,sy,9,IVORY,INK,3)
    m.box(sx+41,sy-21,46,40,rail.COLORS["Q"],9)
    m.text(sx+64,sy+7,"Q",22,INK,"middle",True)
    m.text(772,sy-10,"国王公路站",22,IVORY,"end",True)
    m.text(772,sy+21,"KINGS HWY",17,MIST,"end")
    m.text(sx+44,2011,"北行 ↑",18,IVORY)
    m.text(sx+44,2398,"南场 ↓",18,IVORY)
    layout = json.loads((ROOT/"ArtSource/Homestead/layout.json").read_text(encoding="utf-8"))
    anchors = {g["name"]:g["pivot"] for g in layout["groups"]}
    # Warehouse shell footprint is 18 x 12 m at the Main map placement.
    anchors["Shell"] = (-1760,1520,16)
    for key,w,h,name,color in (("AnnexShell",8,12,"周转仓","#a37557"),
                                ("Shell",18,12,"灰线仓库","#bf9366"),
                                ("HomeShell",9.75,8.2,"住宅","#b89c73")):
        x,y,_ = anchors[key]
        u,v = yard(x/100,y/100)
        w,h = w*scale,h*scale
        m.box(u-w/2-2,v-h/2-2,w+4,h+4,IVORY)
        m.box(u-w/2,v-h/2,w,h,color)
        m.box(u-w/2,v-h/2,w,h*.43,"#886049")
        m.box(u-9,v+h/2-5,18,7,INK)
        m.line([(u,v-h/2),(u,2154)],MIST,2)
        m.text(u,2141,name,21,IVORY,"middle",True)
    # Main bed centres in author metres, ordered by PlantBed_M01 index.
    for x,y in ((-1.6,5.5),(-1.4,-1),(7.86,5.79),(8.06,-.71),
                (17.33,6.08),(17.53,-.42)):
        u,v = yard(x,y)
        m.box(u-4,v-9,8,18,"#bed28e",2)
    pump = yard(-1.6,9)
    m.dot(*pump,6,AQUA,INK,2)
    m.line([pump,yard(-5,12),yard(-5,16)],AQUA,2)
    m.text(*yard(-5,17.5),"水泵",19,IVORY,"middle")
    m.text(*yard(11,-6.9),"种植区",20,IVORY,"middle",True)
    m.dot(*yard(0,0),6,AMBER,INK,3)
    m.text(*yard(0,-6.9),"起点",20,IVORY,"middle",True)
    m.line([(275,2011),(275+20*scale,2011)],IVORY,6)
    m.line([(275+10*scale,2011),(275+20*scale,2011)],INK,6)
    m.text(275,2042,"0",17,IVORY)
    m.text(275+20*scale,2042,"20 m",17,IVORY,"end")
    m.text(65,2584,"默认农庄出南门，沿西侧货运路向北再右转至国王公路站。经典农庄可从北门右转。",22,IVORY)


def key(m,cells,edges):
    m.layer("keys")
    m.box(62,66,63,8,AMBER)
    m.text(143,77,"ASH FARM   /   GREYLINE",21,AMBER,bold=True)
    m.text(57,168,"纽约废城交通图",68,IVORY,bold=True)
    km = sum(ny_curve.length(ny_lanes.line(a,b)) for a,b in edges)/1000
    m.text(62,222,f"{len(cells):,} 个街区单元   ·   {km:.1f} 公里街道   ·   {len(plan.BRIDGES)} 座桥   ·   {len(plan.TUNNELS)} 条隧道",22,MIST)
    m.text(62,265,"灰线种子保全站周边   /   游戏内压缩比例",20,MIST)
    m.line([(62,304),(644,304)],RULE,2)
    for i in range(4):
        m.box(64+i*50,2489,50,9,IVORY if i%2==0 else RULE)
    for offset,value in ((0,"0"),(100,"100"),(200,"200 m")):
        m.text(64+offset,2526,value,18,MIST,"middle")
    m.text(825,102,"N",23,IVORY,"middle",True)
    m.rows.append(f'<path d="M825 117L803 181L825 169L847 181Z" fill="{IVORY}"/>')
    m.rows.append('<path d="M825 117L825 169L847 181Z" fill="#c28a58"/>')
    m.title(1818,104,"桥梁隧道","CROSSINGS")
    for i,k in enumerate(plan.BRIDGES,1):
        y = 128+i*40
        m.text(1818,y,f"{i:02}",21,AMBER,bold=True)
        m.text(1872,y,BRIDGES[k],21)
    for i,k in enumerate(plan.TUNNELS,1):
        y = 128+(len(plan.BRIDGES)+i)*40
        m.text(1818,y,f"T{i}",21,"#a4b6e9",bold=True)
        m.text(1872,y,TUNNELS[k],21)
    m.line([(1818,686),(2182,686)],RULE,2)
    m.title(1924,2050,"公共设施","FACILITIES")
    for i,(kind,(name,_)) in enumerate(SYMBOLS.items()):
        x,y = 1939+142*(i%2),2101+(i//2)*50
        m.symbol(x,y,kind)
        m.text(x+23,y+7,name,21)
    m.line([(1924,2446),(2182,2446)],RULE,2)
    m.text(2183,2582,"GREYLINE   /   NEW YORK",21,AMBER,"end",True)


def tracks(m):
    m.layer("rail")
    stops = defaultdict(list)
    for k in sorted(rail.LINES, key=rail.HEIGHTS.get):
        path = [pt(*p) for p in rail.LINES[k]]
        m.line(path,INK,11)
        m.line(path,rail.COLORS[k],7)
        for name,i,j in rail.STATIONS[k]:
            stops[name].append((pt(i,j),k))
    for platforms in stops.values():
        if len(platforms)<2:
            continue
        for (a,_),(b,_) in zip(platforms,platforms[1:]):
            m.line([a,b],INK,7)
            m.line([a,b],IVORY,3,"4 4")
    for name,platforms in stops.items():
        for (x,y),k in platforms:
            m.rows.append(f'<g><title>{k} · {name}</title>')
            if len(platforms)>1:
                m.dot(x,y,8,IVORY,INK,2.5)
                m.dot(x,y,3.5,INK)
            else:
                m.dot(x,y,6,IVORY,INK,2)
            m.rows.append('</g>')
    for idx,(a,b,_) in enumerate(plan.BRIDGES.values(),1):
        x,y = pt((a[0]+b[0])/2,(a[1]+b[1])/2)
        if a[1]==b[1] and a[1] in (5,9):
            m.line([(x,y),(x,y-23)],AMBER,2)
            y -= 25
        elif a[0]==b[0]==6:
            m.line([(x,y),(x-23,y)],AMBER,2)
            x -= 25
        m.dot(x,y,16,AMBER,INK,2)
        m.text(x,y+6,f"{idx:02}",16,INK,"middle",True)
    for idx,(a,b) in enumerate(plan.TUNNELS.values(),1):
        x,y = pt((a[0]+b[0])/2,(a[1]+b[1])/2)
        if a[1]==2:
            m.line([(x,y),(x,y+28)],"#a4b6e9",2)
            y+=28
        m.dot(x,y,16,"#a4b6e9",INK,2)
        m.text(x,y+6,f"T{idx}",16,INK,"middle",True)
    # Route markers float off the ends so that the terminus remains visible.
    ends = {"1":(6,40,-38,0),"4":(21,-4,0,30),"A":(1,31,-37,0),"Q":(4,18,0,0),
            "7":(29,15,28,0),"L":(0,9,-28,0),"MNR":(13,42,0,-25),
            "LIRR":(30,7,45,0),"AIR":(27,3,-40,0)}
    for code,(i,j,dx,dy) in ends.items():
        x,y = pt(i,j)
        w = max(30,12+11*len(code))
        m.box(x+dx-w/2-2,y+dy-16,w+4,32,INK,9)
        m.box(x+dx-w/2,y+dy-14,w,28,rail.COLORS[code],8)
        m.text(x+dx,y+dy+6,code,16,INK,"middle",True)


def lines_key(m):
    m.layer("rail-key")
    m.title(64,383,"轨道交通","RAIL NETWORK")
    stations = Counter(name for line in rail.STATIONS.values() for name,_,_ in line)
    transfers = sum(n>1 for n in stations.values())
    m.text(64,428,f"{len(rail.LINES)} 条线路   ·   {sum(stations.values())} 个站台   ·   {transfers} 处换乘",20,MIST)
    termini = {
        "SOUTH GATE":"南门", "242 ST":"242 街", "UTICA AV":"尤蒂卡大道", "WOODLAWN":"伍德劳恩",
        "SOUTH YARD":"南场", "57 ST":"57 街", "HUDSON YD":"哈德逊广场", "FLUSHING":"法拉盛",
        "INWOOD":"英伍德", "OZONE PK":"臭氧公园", "8 AV":"第八大道", "EAST NY":"东纽约",
        "GRAND CENTRAL":"中央车站", "WAKEFIELD":"韦克菲尔德", "PENN":"宾州车站",
        "HOLLIS":"霍利斯", "JAMAICA":"牙买加站", "JFK":"肯尼迪机场",
    }
    for idx,k in enumerate(rail.LINES):
        y = 496+idx*74
        m.box(64,y-27,74,38,rail.COLORS[k],9)
        m.text(101,y,k,20,INK,"middle",True)
        ends = [termini[rail.STATIONS[k][n][0]] for n in (0,-1)]
        m.text(158,y," ― ".join(ends),21,IVORY)
    m.line([(64,1157),(407,1157)],RULE,2)
    m.title(64,1231,"识图指引","MAP KEY")
    for i,s in enumerate(("街道与小巷","百老汇斜街","公路桥","公路隧道","轨道站台","步行换乘","地标建筑")):
        y = 1290+i*53
        path = [(67,y),(131,y)] if i else [(67,y+4),(86,y+3),(111,y-5),(131,y-4)]
        if i in (0,1,2):
            m.line(path,MIST if not i else AMBER,(3,5,13)[i])
            if i==2:
                m.line(path,INK,5)
        elif i==3:
            m.line(path,"#a4b6e9",13,"6 8")
            m.line(path,INK,5)
        elif i==4:
            m.line(path,rail.COLORS["A"],7)
            m.dot(99,y,6,IVORY,INK,2)
        elif i==5:
            m.line([(79,y),(119,y)],IVORY,3,"4 4")
            for x in (79,119):
                m.dot(x,y,6,INK,IVORY,4)
        elif i==6:
            m.dot(99,y,8,AMBER,INK,3)
        m.text(158,y+7,s,21)
    m.box(84,1650,31,21,"#b36e4c")
    m.text(158,1668,"全毁住宅与办公楼",21)
    m.text(64,1721,"悬停查看线路和站名。",20,MIST)


def labels(m,lots):
    m.layer("labels")
    for x,y,label,en,align in ((967,273,"布朗克斯","THE BRONX","end"),
                              (672,722,"曼哈顿","MANHATTAN","end"),
                              (2156,776,"皇后区","QUEENS","end"),
                              (1682,2374,"布鲁克林","BROOKLYN","start")):
        m.text(x,y,label,40,IVORY,align,True)
        m.text(x,y+35,en,19,AMBER,align,True)
    # Set long landmark names outside the street grid, ordered by latitude.
    landmarks = {k:(i+w/2,j+h/2) for (i,j),(w,h,k) in lots.items()
                 if k in ("times","chrysler","empire","flatiron","cityhall","wtc")}
    places = [
        ((1,30.5),"英伍德站",627,550),((6,27.5),"哈莱姆站",610,597),
        ((2.25,19),"百老汇",661,1015),(landmarks["times"],"时代广场",655,1105),
        (landmarks["chrysler"],"克莱斯勒大厦",655,1150),
        ((6,14.5),"中央车站",655,1202),((2,12.5),"宾州车站",655,1250),
        (landmarks["empire"],"帝国大厦",655,1306),
        (landmarks["flatiron"],"熨斗大厦",655,1396),
        (landmarks["cityhall"],"市政厅",655,1580),
        (landmarks["wtc"],"世贸一号楼",655,1660),((2,.5),"南门站",655,1745)]
    for p,label,x,y in places:
        u,v = pt(*p)
        m.text(x,y+7,label,20,IVORY,"end",True)
        offset = -13 if label in ("哈莱姆站","中央车站","克莱斯勒大厦") else 0
        m.line([(x+14,y),(x+32,y),(710,v+offset),(u-22,v+offset),(u-8,v)],MIST,1.6)
        if p in landmarks.values():
            m.dot(u,v,8,AMBER,INK,3)
    m.text(*pt(4.5,23.3),"中央公园",20,IVORY,"middle",True)
    m.text(*pt(17.5,-5.2),"展望公园",19,IVORY,"middle",True)
    m.text(*pt(17.5,34.6),"布朗克斯公园",17,IVORY,"middle",True)
    m.text(*pt(9.48,11.5),"干涸河床",17,"#c49b73","middle")
    m.text(*pt(30,16.4),"法拉盛站",19,IVORY,"end",True)


def main():
    cells,lots,edges = plan.network()
    m = Map()
    base(m,cells,lots,edges)
    crossings(m)
    tracks(m)
    key(m,cells,edges)
    lines_key(m)
    labels(m,lots)
    farm(m)
    m.save()
    print(DEST)


if __name__ == "__main__":
    main()

