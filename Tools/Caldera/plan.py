"""Run with python -B Tools/Caldera/plan.py after exporting the rim and patrol trails.

North is up. Draw the architectural survey in local metres and annotate in pixels.
Reads the same terrain function, routes, organic trunks and plots as the game.
"""
import ast
from collections import Counter
import json
from math import sin, cos, radians, atan2, degrees, hypot
from pathlib import Path
import re
import sys
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Tools/M04/Warehouse"))
import basin
import expedition
from station_geometry import Station


def data(source, variable):
    """Only read literal tables. The Blender scripts also import bpy at module level."""
    tree = ast.parse(Path(__file__).with_name(source).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id == variable:
                return ast.literal_eval(node.value)
    raise KeyError(variable)


INK, BONE, DUST = "#201f20", "#fbf0dc", "#cdbba3"
GOLD, CYAN, FIRE, ROSE = "#ffca78", "#95e4ef", "#ff955c", "#ff8c8c"
STONE, ORBIT = "#ebd5ac", "#d4bcfa"
COLOURS = [GOLD, CYAN, FIRE, STONE]
LANDMARKS = ((-126,150,"蚀日圣所"),(91,178,"铜穹观测宫"),(-145,-125,"螺旋高炉"))
CENTRE = tuple(v/100 for v in data("avenues.py","CENTER"))
STONE_RADIUS = data("avenues.py","RADIUS")/100
LOCUS_RADIUS = 195.83
SENTRIES = ("巡灯蛾","棱镜水母","焰翼蝠")
BENEFIT = ("圣所反击时间增加 3 秒","观测盘多亮 2 秒","炉心热浪减速 25%")
OX, OY, SCALE = 433, 455, 1.17
out = []
draw = out.append


def xy(e, n):
    return OX + SCALE*e, OY - SCALE*n


def path(points, color, width=1, extra=""):
    d = " ".join("%.1f,%.1f" % xy(*p) for p in points)
    draw(f'<polyline points="{d}" stroke="{color}" stroke-width="{width}" {extra}/>')


def text(x, y, label, size=16, col=BONE, weight=400, anchor="start", extra=""):
    draw(f'<text x="{x:.1f}" y="{y:.1f}" fill="{col}" text-anchor="{anchor}" font-size="{size}" '
         f'font-weight="{weight}" {extra}>{label}</text>')


def pin(e, n, label, dx, dy, color=DUST, size=15, anchor="start", weight=500):
    x, y = xy(e, n)
    text(x+dx, y+dy, label, size, color, weight, anchor, 'class="map"')


def circle(x, y, radius, color, fill="none", width=1, more=""):
    draw(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius:.2f}" fill="{fill}" '
         f'stroke="{color}" stroke-width="{width}" {more}/>')


def territory_data():
    # Plot the actual meshes and patrol points. Fail rather than publish an outdated map.
    stations = data("territories.py","SITES")
    trails = json.loads((ROOT / "ArtSource/Caldera/Trails/patrols.json").read_text(encoding="utf-8"))
    assert trails["units"] == "cm" and len(trails["routes"]) == len(stations) == 6
    src = ROOT / "Source/AshFarm/Private"
    parts = (src / "TerritoryStations.inl").read_text(encoding="utf-8").split("Stands")[0]
    routes = (src / "TerritoryPatrols.inl").read_text(encoding="utf-8")
    def ue_points(text):
        return [(int(e),int(n),int(z)) for n,e,z in re.findall(
            r"[({]\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\s*[)}]", text)]
    assert ue_points(parts) == [s[1:4] for s in stations]
    assert ue_points(routes) == [tuple(p) for route in trails["routes"] for p in route]
    return stations, trails


def terrain():
    # Lightly sampled isolines reveal the basin's high rim without obscuring the street plan.
    z = basin.landscape(Station())
    steps = range(-350, 351, 10)
    grid = {(x, y): z(100*x, 100*y)/100 for y in steps for x in steps}
    for h in range(8, 73, 8):
        segments = []
        for x in steps[:-1]:
            for y in steps[:-1]:
                corners = [(x,y), (x+10,y), (x+10,y+10), (x,y+10)]
                intersections = []
                for a,b in zip(corners, corners[1:]+corners[:1]):
                    if (grid[a] >= h) == (grid[b] >= h):
                        continue
                    u = (h-grid[a]) / (grid[b]-grid[a])
                    point = xy(a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u)
                    intersections.append("%.1f %.1f" % point)
                for a,b in zip(intersections[::2], intersections[1::2]):
                    segments.append(f'M{a}L{b}')
        if segments:
            draw(f'<path d="{"".join(segments)}" stroke="#8e725d" opacity=".24" stroke-width="1"/>')
    for houses in (False, True):
        for arc in rim["arcs"].values():
            r = arc["houseRadius" if houses else "radius"]
            a,b = arc["bearings"][0],arc["bearings"][-1]
            path([(r*cos(radians(a+(b-a)*i/28)), r*sin(radians(a+(b-a)*i/28)))
                  for i in range(29)], "#665243", 17 if houses else 14, 'opacity=".65"')


def locus(project,scale):
    """The shared survey line is not a continuous road. Draw it under playable routes."""
    x,y = project(*CENTRE)
    draw('<g stroke-dasharray="14 5 2 5" opacity=".9">')
    circle(x,y,LOCUS_RADIUS*scale,INK,width=4.2)
    circle(x,y,LOCUS_RADIUS*scale,ORBIT,width=1.65)
    draw('</g>')


def plaza():
    x,y = xy(*CENTRE)
    draw(f'<g transform="translate({x} {y})" stroke-linejoin="round">')
    circle(0,0,22*SCALE,STONE,INK,2,'stroke-dasharray="34 6" stroke-dashoffset="-3"')
    circle(0,0,18,ORBIT,"#383344",1)
    draw(f'<path d="M-11-11L-8 5 0 12 8 5 11-11 4-2 0-7-4-2Z" fill="#806951" stroke="{GOLD}" stroke-width="1.6"/>')
    draw(f'<path d="M0-3L3 2 0 8-3 2Z" fill="{CYAN}"/>')
    draw('</g>')
    pin(*CENTRE,"外域雕像",0,-36,BONE,18,"middle",700)
    pin(*CENTRE,"环心广场",0,50,STONE,14,"middle")


def roads():
    draw('<g stroke-linejoin="round" stroke-linecap="round">')
    links = list(expedition.PATHS.values()) + list(expedition.CAUSEWAYS)
    for track in links:
        path([(x/100,y/100) for x,y in track], "#a69782", 2, 'opacity=".7"')
    old = [(basin.road(n*100)/100,n) for n in range(-134,132,3)]
    for track in [old, [(-162,131),(-162,300)]]:
        path(track, "#706256", 8)
        path(track, "#c1a585", 1, 'stroke-dasharray="5 6"')
    for _, track in data("blight.py","regions"):
        primary = any((x/100, y/100) in track for x,y,z in nodes)
        path(track, "#782f49" if primary else "#ad6261", 8 if primary else 1.6,
             'opacity=".66"' if primary else 'opacity=".46" stroke-dasharray="2 5"')
        if primary:
            path(track, ROSE, 2.6)
    for e in (-167.65,-156.35):
        path([(e,179), (e,300)],ROSE,1.9)
    draw('</g>')
    x, y = xy(-162, 225)
    draw(f'<path d="M{x-11} {y}l11-13 11 13M{x-11} {y+12}l11-13 11 13" stroke="{ROSE}" stroke-width="3"/>')
    pin(-162,264,"往布鲁克林",22,-5,ROSE,17,weight=600)
    pin(-162,264,"04 引道",22,15)


def spore_nests():
    labels = [("检疫站孢巢",-24,5,.65),("东部孢巢",17,5,1),("南部孢巢",-76,-9,.78)]
    for (e,n,_), (label,dx,dy,size) in zip(nodes, labels):
        x,y = xy(e/100,n/100)
        if dx < -30:
            leader = f'M{x+dx+5} {y+dy-5}l14 14H{x-10}'
            draw(f'<path d="{leader}" stroke="{INK}" stroke-width="4"/>')
            draw(f'<path d="{leader}" stroke="{ROSE}" stroke-width="1.25"/>')
        draw(f'<use href="#nest" transform="translate({x} {y}) scale({size})"/>')
        pin(e/100,n/100,label,dx,dy,ROSE,15,"end" if dx<0 else "start",600)


def avenues():
    for k,points in data("avenues.py","ROUTES"):
        track=[(e/100,n/100) for e,n in points]
        path(track,INK,5.4)
        path(track,COLOURS[k],2.65)
    for k,e,n in data("avenues.py","HUBS"):
        circle(*xy(e/100,n/100),4.6,COLOURS[k],INK,2)


def blocks():
    for obj in rim["features"]:
        kind = obj["kind"]
        corners = obj["footprint"]
        if kind == "span":
            (a,b), (u,v) = obj["start"], obj["end"]
            if obj["broken"]:
                path([(a,b),(u,v)], "#ffd8a2", 1, 'stroke-dasharray="1 3"')
                path([(a,b),(.8*a+.2*u,.8*b+.2*v)], DUST, 5)
                path([(u,v),(.2*a+.8*u,.2*b+.8*v)], DUST, 5)
            else:
                path([(a,b),(u,v)], "#e8c89e", 5.2)
                path([(a,b),(u,v)], "#81563b", 2.1)
            for e,n in ((a,b),(u,v)):
                circle(*xy(e,n), 3.6, "#f1d8b8", "#bd8d5b", 1.3)
        elif kind == "beacon":
            x, y = xy(*obj["center"][:2])
            r = obj["size"][0] * SCALE / 2
            circle(x,y,r,DUST,"#584439",2)
            circle(x,y,r*.46,GOLD,GOLD)
        else:
            path(corners + corners[:1], DUST, 1.5, 'fill="#a8784d"')
            path([corners[2], corners[3]], "#ffdfb1", 2)
    for e,n in ((-219,12),(214,-66)):
        draw('<use href="#log" x="%.1f" y="%.1f"/>' % xy(e,n))
    pin(-219,12,"守望廊",13,4,BONE)
    pin(228,-66,"引水殿",19,5,BONE)
    pin(83,-266,"南侧圣碑",18,5,BONE)
    pin(-278,44,"西拱廊",0,0,GOLD,16,"middle",600)
    pin(258,130,"东拱廊",0,0,GOLD,16,"middle",600)
    pin(-16,-243,"南拱廊",0,0,GOLD,16,"middle",600)
    for (e,n,*_),name in zip(expedition.SITES,("折光门","方舟残骸","晶坑")):
        x,y=xy(e/100,n/100)
        if name == "晶坑":
            draw(f'<g transform="translate({x} {y})" stroke="{CYAN}" fill="#284a58" stroke-width="1.6">')
            draw('<path d="M-4 9L-13-5-7-4 1 4 9-6 14-7 8 6Z"/><path d="M-2 10L-6-4 1-15 6-4 3 8ZM1-15L1-2-2 10"/>')
            draw('</g>')
            pin(e/100,n/100,name,-19,5,CYAN,16,"end",600)
        else:
            circle(x,y,3.6,DUST,INK,1.6)
            pin(e/100,n/100,name,-10,5,DUST,14,"end")


def court_shapes():
    # Floor-level plans of the two open courts and the sanctuary. Towers are read at the base.
    for idx,(e,n,z,r,south,sz,north,nz) in enumerate(data("courts.py","SITES"),start=1):
        x,y = xy(e/100,n/100)
        col = COLOURS[idx]
        draw(f'<g transform="translate({x} {y}) scale({SCALE/100})" stroke="{col}">')
        draw(f'<path d="M0 {-north}V{south}" stroke-width="400" opacity=".75"/>')
        draw(f'<path d="M0 {-north}V{south}" stroke="{INK}" stroke-width="215"/>')
        circle(0,0,r,col,"#244046" if idx==1 else "#5c3125",140)
        if idx==1:
            for dx,dy in ((-665,384),(665,384),(0,-768)):
                circle(dx,dy,207,CYAN,CYAN,80)
        else:
            for rr in (300,700):
                circle(0,0,rr,FIRE,width=110)
        total = 12 if idx==1 else 4
        for i in range(total):
            angle = 360*(i+.5)/total
            wh,d = (340,1900) if idx==1 else (610,1670)
            draw(f'<rect x="{-wh/2}" y="{d-wh/2}" width="{wh}" height="{wh}" transform="rotate({angle})" fill="{col}"/>')
        draw('</g>')
    x,y = xy(*LANDMARKS[0][:2])
    draw(f'<g transform="translate({x} {y}) scale({SCALE})" stroke="{GOLD}">')
    draw('<path fill="#57412a" stroke-width="2" d="M-23-10H23V10H-23Z"/>')
    for dx in (-12.8,12.8):
        draw(f'<rect x="{dx-4}" y="-22" width="8" height="7" fill="#e8c89e"/>')
    circle(0,0,12,GOLD,INK,2)
    circle(0,0,7,GOLD,width=1.5)
    for dx in (-18,18):
        for dy in (-8,8):
            circle(dx,dy,3,GOLD,GOLD)
    draw('</g>')


def courts():
    court_shapes()
    for i,(e,n,name) in enumerate(LANDMARKS):
        x,y=xy(e,n)
        col=COLOURS[i]
        circle(x,y,34,col,width=1.1,more='stroke-dasharray="2 4"')
        dx,dy = [(43,31),(49,-31),(91,-8)][i]
        text(x+dx, y+dy, "ABC"[i], 18, col, 700, "middle", 'class="map en"')
        text(x+dx+19, y+dy, name, 18, col, 700, extra='class="map"')


def device(x,y,col,tower=False,factor=1):
    draw(f'<g transform="translate({x} {y}) scale({factor})" stroke-width="1.8" stroke="{col}" fill="{INK}">')
    if tower:
        draw('<path d="M0-9L9 7H-9Z"/><path d="M-3 2H3M0-2V5"/>')
    else:
        draw('<rect x="-7" y="-7" width="14" height="14"/><path d="M-4 0H4M0-4V4"/>')
    draw('</g>')


def patrol(i,project,detail=False):
    col = COLOURS[i//2]
    pts = [project(e/100,n/100) for e,n,z in trails["routes"][i]]
    d = "M" + " ".join("%.1f %.1f" % p for p in pts) + "Z"
    draw(f'<path d="{d}" stroke="{INK}" stroke-width="4" fill="{col}" fill-opacity=".09"/>')
    draw(f'<path d="{d}" stroke="{col}" stroke-width="{2.4 if detail else 1.8}" '
         f'stroke-dasharray="{"6 4" if detail else "4 3"}" fill="none"/>')
    if detail:
        for j in (3,15):
            x,y = pts[j]
            angle = degrees(atan2(pts[j+1][1]-y,pts[j+1][0]-x))
            draw(f'<path transform="translate({x} {y}) rotate({angle})" d="M7 0L-6-6-3 0-6 6Z" fill="{col}" stroke="{INK}"/>')


def stations_on_plan():
    for i,(name,e,n,*_) in enumerate(stations):
        patrol(i,xy)
        dx,dy = [(-15,5),(14,5),(15,6),(-14,-8),(14,6),(16,8)][i]
        col = COLOURS[i//2]
        device(*xy(e/100,n/100),col,i%2)
        pin(e/100,n/100,name,dx,dy,BONE,14,"start" if dx>0 else "end")


def emblem(idx,x,y):
    """Line emblems share the distinguishing silhouettes of the three in-game bosses."""
    col = COLOURS[idx]
    draw(f'<g transform="translate({x} {y})" stroke="{col}" fill="none" stroke-width="1.5" stroke-linejoin="round">')
    circle(0,0,55,col,["#372e27","#21343a","#3a2925"][idx],1,'stroke-opacity=".58"')
    circle(0,0,51,col,width=1.5,more='stroke-dasharray="1 8" opacity=".65"')
    for sign in (1,-1):
        draw(f'<g transform="scale({sign} 1)">')
        if idx==0:
            draw('''<path d="M8-7L37-22 57-18 31 0 22 22 10 9 7 5Z" fill="#714d32"/>
<path d="M10-4L52-18 31 0M9 1L24 17 22 5 40-15M9-8L15-16 19-32M15-16L28-25M10-9L7-26"/>
<path d="M9 6L17 15 13 22 2 25 12 17Z" fill="#e6bf82"/>''')
            circle(33,-9,4,CYAN,INK)
        elif idx==1:
            draw('''<path d="M0-29L17-26 35-15 25-3 13-7 7-11 0-11" fill="#345867"/>
<path d="M0 4L12 5 21 9 14 15 6 12 0 15" fill="#345867"/>
<path d="M17 12L21 24 16 34 21 40M11 13L7 20 13 31 7 43M2 14L5 23 2 31M7-29L2-38"/>
<ellipse rx="41" ry="18" cy="-10" transform="rotate(14)" stroke="#c1aaed"/>
<path d="M30-26L34-32 37-24 33-18Z" fill="#8c91d5"/>''')
        else:
            draw('''<path d="M0-33L13-32 10-16 24-9 23 10 6 20 0 17" fill="#77422e"/>
<path d="M13-29L0-22M10-23L0-16M38-14L47-23 44 1 52 17 42 7 36-4"/>
<path d="M44-8L28-10 19 4 23 17 40 23 46 15 40 13 33 15 32 3 43-2Z" fill="#733a28"/>
<path d="M19 13L25 28 19 34 18 24 12 17Z" fill="#ed8c57"/>
<path d="M0-43L5-36 9-41 8-33H0" fill="#ffbd7e"/>''')
            circle(15,-7,2.5,GOLD,GOLD)
        draw('</g>')
    center = (0,-5,5)[idx]
    circle(0,center,11,col,INK)
    circle(0,center,7,col,col)
    if idx==0:
        draw('<ellipse rx="2" ry="7" stroke="none" fill="#211f1e"/>')
    elif idx==1:
        draw('<path d="M0-13L1-6 8-5 1-4 0 3-1-4-8-5-1-6Z" fill="#232750" stroke="none"/>')
    else:
        circle(0,5,4,BONE,BONE)
    draw('</g>')


def regent(x,y):
    """Split crown, amber face and the shattered orb in the Regent's hand."""
    draw(f'<g transform="translate({x} {y})" stroke-width="1.5" stroke-linejoin="round" fill="none" stroke="{STONE}">')
    circle(0,0,55,ORBIT,"#302c37",1,'stroke-opacity=".6"')
    circle(0,0,51,ORBIT,width=1.5,more='stroke-dasharray="1 8" opacity=".65"')
    circle(0,-14,23,ORBIT,width=1.3,more='stroke-dasharray="28 8"')
    draw('''<path d="M-23 39L-17 11-27 4-10-4 0 0 10-4 27 4 17 11 23 39 0 46Z" fill="#584c46"/>
<path d="M-21 2L0 21 21 2M-18 10L0 28 18 10M-9 22L-13 40M9 22L13 40M0 29V45"/>
<path d="M-16-43L-11-9 0 5 11-9 16-43 5-19 0-28-5-19Z" fill="#806951"/>
<path d="M-9-13L0-16 9-13 0 2Z" fill="#332c31"/>
<path d="M-27 4L-32 19-38 2-47-1-37 29-20 18M27 4L32 19 36 2 44-1 37 29 20 18" fill="#645247"/>
<path d="M-47-1L-48-10-43-4-38-11-38 2M35 2L30-10 38-5 49-11 45-1"/>''')
    draw(f'<path d="M-4-11L0-15 4-11 0-5Z" fill="{GOLD}" stroke="{GOLD}"/>')
    circle(38,-19,10,CYAN,"#314354")
    draw(f'<path d="M37-29L41-21 36-17 39-9M30-15L36-17" stroke="{CYAN}"/>')
    draw(f'<ellipse cx="38" cy="-19" rx="15" ry="3" transform="rotate(-22 38 -19)" stroke="{ORBIT}"/>')
    draw('</g>')


def fieldnotes():
    text(869,132,"遗迹与守卫",22,BONE,700)
    text(1280,132,"步行到祭台旁按 E",15,DUST,anchor="end")
    for i,(place,coords,boss,loot,action1,action2) in enumerate((
        ("蚀日圣所","西 126 m　北 150 m　北门内祭台","冠蚀守望者","净水 × 3","接通北门两侧的水电。","躲开橙圈，在青圈内按 E 反击。"),
        ("铜穹观测宫","东 91 m　北 178 m　南侧祭台","窥星母鳐","净水 × 2","找到亮起的观测盘，跑进青圈。","留在圈内，等光束自动反射。"),
        ("螺旋高炉","西 145 m　南 125 m　北侧祭台","熔脊铸王","木材 × 3","橙环逼近时按空格跳过冲击波。","趁核心暴露时按 E 反击。"))):
        y = 174 + i*168
        draw(f'<path d="M869 {y-21}H1280" stroke="#675849"/>')
        col=COLOURS[i]
        text(869,y+8,"ABC"[i],18,col,700,extra='class="en"')
        text(896,y+8,place,18,col,700)
        text(1280,y+7,coords,15,DUST,anchor="end")
        emblem(i,933,y+77)
        text(1012,y+53,boss,22,BONE,700)
        text(1280,y+52,loot,15,col,anchor="end")
        text(1012,y+85,action1,15,DUST)
        text(1012,y+111,action2,15,DUST)
    draw('<path d="M869 657H1280" stroke="#675849"/>')
    text(869,695,"外域雕像",20,BONE,700)
    text(1280,694,f"圆心　东 {CENTRE[0]} m　北 {CENTRE[1]} m",15,ORBIT,anchor="end")
    regent(933,772)
    draw(f'<path d="M1012 733h42" stroke="{ORBIT}" stroke-width="1.8" stroke-dasharray="14 5 2 5"/>')
    draw(f'<path d="M1012 765h42" stroke="{STONE}" stroke-width="3"/>')
    text(1067,739,f"遗迹布局圆　半径 {LOCUS_RADIUS} m",16,ORBIT,600)
    text(1067,771,f"环形石道　　半径 {STONE_RADIUS} m",16,STONE,600)
    text(1012,805,"穿过雕像下方的广场，沿石道前往",15,DUST)
    text(1012,830,"三座遗迹，或走东南支路去晶坑。",15,DUST)


def key():
    text(40,61,"旧盆地",34,BONE,700)
    text(166,59,"遗迹分布与首领挑战",23,DUST,500)
    text(1280,57,"GREYLINE    /    CALDERA     +     FIELD SURVEY",14,GOLD,600,"end",'class="en"')
    draw('<path d="M40 83H1280" stroke="#846f5a"/>')
    text(72,148,"N",16,BONE,600,"middle",'class="en"')
    draw('<path d="M72 155L62 188 72 182 82 188Z" fill="#f4deb7"/><path d="M72 155V182L82 188Z" fill="#b37e4b"/>')
    text(804,146,"每格 50 m",15,DUST,anchor="end",extra='class="map"')
    device(612,173,BONE)
    text(627,178,"增益",14,BONE,extra='class="map"')
    device(681,173,BONE,True)
    text(696,178,"召回",14,BONE,extra='class="map"')
    draw(f'<path d="M743 173h21" stroke="{BONE}" stroke-width="2" stroke-dasharray="4 3"/>')
    text(774,178,"巡哨",14,BONE,extra='class="map"')
    y=815
    for i in range(2):
        draw(f'<rect x="{64+i*50*SCALE}" y="{y}" width="{50*SCALE}" height="6" fill="{BONE if i==0 else INK}" stroke="{BONE}"/>')
    text(64,805,"0",13,DUST)
    text(181,805,"100 m",13,DUST,anchor="end")
    draw('<use href="#log" x="656" y="812"/><use href="#nest" x="738" y="812"/>')
    text(672,818,"残卷",15,BONE,extra='class="map"')
    text(756,818,"孢巢",15,BONE,extra='class="map"')


def header(title,desc):
    draw(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="880" viewBox="0 0 1320 880" xml:lang="zh-CN" role="img" aria-labelledby="title desc">
<title id="title">{title}</title>
<desc id="desc">{desc}</desc>
<defs>
<style>text{{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif}}.map{{paint-order:stroke;stroke:#292423;stroke-width:5;stroke-linejoin:round}}.en{{font-family:Consolas,monospace;letter-spacing:2px}}</style>
<radialGradient id="land"><stop stop-color="#403635"/><stop offset="1" stop-color="#292625"/></radialGradient>
<pattern id="grid" width="{50*SCALE}" height="{50*SCALE}" x="{OX}" y="{OY}" patternUnits="userSpaceOnUse"><path d="M0 {50*SCALE}V0H{50*SCALE}" fill="none" stroke="#866e56" stroke-width="1.3" opacity=".43"/></pattern>
<g id="nest"><circle r="10.5" fill="#482329" stroke="{ROSE}" stroke-width="1.75" stroke-dasharray="6 2.25"/><circle r="5.3" fill="{ROSE}"/></g>
<g id="log"><path d="M0-8 7 0 0 8-7 0Z" fill="{INK}" stroke="{CYAN}" stroke-width="2"/><circle r="2" fill="{CYAN}"/></g>
<clipPath id="border"><rect x="40" y="108" width="786" height="736"/></clipPath>
</defs>
<rect width="1320" height="880" fill="{INK}"/>''')


def save(name):
    draw('</svg>')
    result = "\n".join(out)+"\n"
    ElementTree.fromstring(result)
    target = ROOT / f"Docs/Caldera/{name}.svg"
    target.write_text(result,encoding="utf-8")
    print(target)
    out.clear()


def build():
    header("旧盆地遗迹分布与首领挑战", "北朝上。西北圣所、东北观测宫和西南高炉与外域雕像等距。"
           "淡紫色点划线标示三座遗迹所在的圆。广场外侧的环形石道连通三处领地和东南晶坑。"
           "红色菌脉在西北检疫站沿引道朝布鲁克林蔓延。"
           "方形为辅助装置，三角形为召回信标，六条虚线环为巡哨的飞行路线。")
    draw('''<g clip-path="url(#border)" fill="none">
<rect width="826" height="844" fill="url(#land)"/><rect width="826" height="844" fill="url(#grid)"/>''')
    terrain()
    locus(xy,SCALE)
    roads()
    avenues()
    blocks()
    plaza()
    courts()
    stations_on_plan()
    spore_nests()
    draw('</g><rect x="40" y="108" width="786" height="736" fill="none" stroke="#8a745d"/>')
    key()
    fieldnotes()
    save("Plan")


def detail_map(i):
    col = COLOURS[i]
    west = 40+420*i
    e,n,place = LANDMARKS[i]
    # One scale for all three districts. Leave room for both northern patrols.
    scale = 2.4
    cx = west+200
    cy = 427 if i==0 else 391 + 4*scale
    def project(x,y):
        return cx+(x-e)*scale,cy-(y-n)*scale
    draw(f'''<defs>
<clipPath id="district{i}"><rect x="{west}" y="161" width="400" height="454"/></clipPath>
<pattern id="local{i}" width="{20*scale}" height="{20*scale}" x="{cx}" y="{cy}" patternUnits="userSpaceOnUse"><path d="M0 {20*scale}V0H{20*scale}" fill="none" stroke="#9e856b" stroke-width="1.5" opacity=".52"/></pattern>
</defs>
<g clip-path="url(#district{i})" fill="none">
<rect x="{west}" y="161" width="400" height="454" fill="url(#land)"/>
<rect x="{west}" y="161" width="400" height="454" fill="url(#local{i})"/>''')
    locus(project,scale)
    x,y = xy(e,n)
    draw(f'<g transform="translate({cx} {cy}) scale({scale/SCALE}) translate({-x} {-y})">')
    draw('<use href="#strands" opacity=".35"/><use href="#avenues"/><use href="#courts"/>')
    draw('</g>')
    for j in (2*i,2*i+1):
        patrol(j,project,True)
        name,ue,un,z,side,run,foot = stations[j]
        x,y = project(ue/100,un/100)
        # Deck outline and ramp centreline in metres, drawn at true scale.
        draw(f'<path d="M{x} {y}v{-side*run*scale/100}" stroke="{col}" stroke-width="9"/>')
        draw(f'<path d="M{x} {y}v{-side*run*scale/100}" stroke="{INK}" stroke-width="4"/>')
        w,h = 11.56*scale,9.2*scale
        draw(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" fill="{INK}" stroke="{col}" stroke-width="1.5"/>')
        device(x,y,col,j%2,.88)
        dx,dy,anchor = [ (-21,5,"end"),(21,5,"start"),(23,5,"start"),(-21,5,"end"),
                         (0,38,"middle"),(0,39,"middle") ][j]
        text(x+dx,y+dy,name,16,BONE,600,anchor,'class="map"')
        branch = ("北","东北","西南","北","西","东北")[j]
        px,py = [(-116,249),(-66,233),(65,106),(95,260),(-196,-81),(-88,-68)][j]
        distance = trails["stats"][j]["length"]/100
        text(*project(px,py),f"{branch}线  {distance:.0f} m",15,col,600,"middle",'class="map"')
    draw('</g>')
    draw(f'<rect x="{west}" y="161" width="400" height="454" fill="none" stroke="#826c58"/>')
    text(west,134,"ABC"[i],22,col,700,extra='class="en"')
    text(west+32,134,place,22,col,700)
    text(west+400,133,SENTRIES[i]+"巡区",16,DUST,anchor="end")
    for j in (2*i,2*i+1):
        name,ue,un,z,side,run,foot = stations[j]
        row = 660+(j%2)*77
        device(west+11,row-6,col,j%2,1.1)
        text(west+32,row,name,18,BONE,600)
        location = f'{"东" if ue>0 else "西"} {abs(ue)//100} m　{"北" if un>0 else "南"} {abs(un)//100} m'
        text(west+400,row,location,15,DUST,anchor="end")
        action = "召回或放出两支"+SENTRIES[i]+"巡哨" if j%2 else BENEFIT[i]
        text(west+32,row+28,action,16,col)
    draw(f'<path d="M{west} 707h400" stroke="#635341"/>')


def territories():
    header("旧盆地附属建筑与巡哨路线", "北朝上。三座遗迹的局部放大图。"
           "每处有一座辅助建筑、一座召回塔和两条巡游路线。各工位标注相对旧盆地原点的方位与距离。")
    draw('<defs><g id="courts" fill="none">')
    court_shapes()
    draw('</g><g id="strands" fill="none" stroke-linecap="round">')
    path([(basin.road(n*100)/100,n) for n in range(-134,132,3)],"#a69782",4)
    path([(-162,131),(-162,300)],"#a69782",5)
    for track in expedition.PATHS.values():
        path([(x/100,y/100) for x,y in track],DUST,1.4)
    for _,track in data("blight.py","regions"):
        path(track,"#c16769",1.3,'stroke-dasharray="1 3"')
    draw('</g><g id="avenues" fill="none" stroke-linecap="round" stroke-linejoin="round">')
    avenues()
    draw('</g></defs>')
    text(40,61,"旧盆地",34,BONE,700)
    text(166,59,"附属建筑与巡哨路线",23,DUST,500)
    text(1280,56,"上北下南　/　每格 20 m　/　坐标采用旧盆地原点",16,DUST,anchor="end")
    draw('<path d="M40 83H1280M40 797H1280" stroke="#846f5a"/>')
    for i in range(3):
        detail_map(i)
    text(40,840,"沿实线石道上坡，右键或 E 使用装置。",16,BONE,600)
    text(373,840,"虚线箭头为巡哨飞行方向，标注为单圈路程。",16,DUST)
    draw(f'<path d="M866 834h42" stroke="{ORBIT}" stroke-width="1.8" stroke-dasharray="14 5 2 5"/>')
    text(922,840,f"三座遗迹与外域雕像相距约 {LOCUS_RADIUS} m。",16,ORBIT,600)
    save("Territories")


if __name__ == "__main__":
    rim = json.loads((ROOT / "ArtSource/Caldera/Rim/plan.json").read_text(encoding="utf-8"))
    stations,trails = territory_data()
    nodes = data("blight.py","NODES")
    assert len(nodes)==3
    assert all(abs(hypot(e-CENTRE[0],n-CENTRE[1])-LOCUS_RADIUS) < .01 for e,n,_ in LANDMARKS)
    for zone,arc in rim["arcs"].items():
        entries = [obj for obj in rim["features"] if obj["sector"]==zone]
        counts = Counter(obj["kind"] for obj in entries)
        assert counts["span"] == 7 and counts["house"] == 5 and arc["pitch"] == 19
        assert [obj["bay"] for obj in entries if obj["kind"]=="house"] == [2,3,4,5,6]
        assert [obj["id"] for obj in entries if obj.get("broken")] == [zone+".span.04"]
    build()
    territories()
