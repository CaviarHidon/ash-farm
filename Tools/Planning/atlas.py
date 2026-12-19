"""Plan sheets from the same Main-map parcel, road, relief and population tables.
Run with python -B Tools/Planning/atlas.py. Rebuild relief.py after terrain changes.
"""
import base64
import json
import re
from pathlib import Path
from html import escape
from relief import ROOT, EXTENT, build
import ny_plan as plan
import ny_transit as transit
import expedition
import basin

OUT=ROOT/"Docs/Planning"
OUT.mkdir(parents=True,exist_ok=True)
cache=ROOT/"Saved/Planning/terrain.jpg"
if not cache.exists():
    build(cache)
img=base64.b64encode(cache.read_bytes()).decode("ascii")
cells,lots,edges=plan.network()
ink,cream,sand,gold,ice,green='#221e1b','#fbf1da','#d6c2a3','#ffb457','#88d7dd','#bece8e'
def fmt(x):
    return f'{x:.2f}'.rstrip('0').rstrip('.')
buf=[]
put=buf.append
def group(name):
    put(f'<g id="{name}">')
def end():
    put('</g>')
def box(x,y,w,h,c,extra=''):
    put(f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="{c}" {extra}/>')
def line(path,c,w=2,dash=''):
    pts=' '.join(f'{fmt(x)},{fmt(y)}' for x,y in path)
    put(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>')
def dot(x,y,r,c):
    put(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{r}" fill="{c}"/>')
def txt(x,y,s,size=20,c=cream,anchor='start',bold=False,halo=False):
    extra=f'stroke="{ink}" stroke-width="6" paint-order="stroke"' if halo else ''
    put(f'<text x="{fmt(x)}" y="{fmt(y)}" font-size="{size}" fill="{c}" text-anchor="{anchor}" font-weight="{700 if bold else 400}" {extra}>{escape(str(s))}</text>')
def main(x,y):
    return 611+.68*x,1680-.68*y
def index(x,y):
    return 1404+.14*(x+1804),224+.14*(3270-y)
def block(i,j):
    x,y,_=plan.world(*plan.metres((i,j)))
    return main(x/100,y/100)
def yard(x,y):
    return 1668+4.34*x,1395-4.34*y
def valley(x,y):
    return main(210+x/100,-730+y/100)
def scale(x,y,s,n):
    w=s*n
    box(x,y,w,7,cream)
    box(x+w/2,y,w/2,7,gold)
    for i in (0,.5,1):
        line([(x+i*w,y-2),(x+i*w,y+10)],cream,1.5)
    txt(x,y-9,'0',16,cream,'start',False,True)
    txt(x+w,y-9,str(n)+' m',16,cream,'end',False,True)
def label(x,y,name,size=20,c=cream):
    txt(*main(x,y),name,size,c,'middle',True,True)
def leader(point,offset,name,c=cream):
    x,y=point
    dx,dy=offset
    s=1 if dx>=0 else -1
    line([(x,y),(x+dx-s*17,y+dy),(x+dx,y+dy)],ink,4)
    line([(x,y),(x+dx-s*17,y+dy),(x+dx,y+dy)],c,1.6)
    dot(x,y,6,ink)
    dot(x,y,3.7,c)
    txt(x+dx+6*s,y+dy+6,name,18,c,'start' if s>0 else 'end',True,True)
def title(x,y,n,title,sub):
    txt(x,y,n,20,gold,'start',True)
    txt(x+48,y,title,26,cream,'start',True)
    txt(1936,y,sub,16,sand,'end')

put('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1990" height="2600" viewBox="0 0 1990 2600" lang="zh-CN">')
put('<title>灰烬农场 · 旱城全域规划底图</title><defs>')
put(f'<image id="dem" width="3800" height="5470" preserveAspectRatio="none" xlink:href="data:image/jpeg;base64,{img}"/>')
put('<clipPath id="sheet"><rect x="50" y="150" width="1292" height="2380"/></clipPath></defs>')
put('<g font-family="Microsoft YaHei, sans-serif" stroke-linecap="round" stroke-linejoin="round">')
box(0,0,1990,2600,ink)
txt(50,49,'A S H   F A R M      /      M A I N      +      0 1',19,gold,'start',True)
txt(48,111,'旱城全域规划底图',46,cream,'start',True)
txt(521,106,'纽约四区   /   灰线农场   /   04 引道   /   旧盆地',24,sand)
txt(1342,53,'主图格网   250 m',20,cream,'end',True)
txt(1342,92,'上北下南   ·   右东左西',19,sand,'end')
txt(1936,53,'UE   +X 北   /   +Y 东',20,ice,'end',True)
txt(1936,92,'坐标相对农场出生点，单位为米',19,sand,'end')
put('<g clip-path="url(#sheet)">')
start=len(buf)
put('<use xlink:href="#dem" transform="translate(-615.72 -543.6) scale(.68)"/>')
group('city')
for (i,j),(w,h,k) in lots.items():
    x,y=block(i,j+h)
    a,b=w*48*.68,h*40*.68
    color={'Downtown':'#9e7351','Midtown':'#af825e','Harlem':'#947657','Queens':'#717272','Bronx':'#897361','Brooklyn':'#9b604a'}[cells[i,j]]
    color={'farm':'#d39141','airport':'#54585a','park':'#788556','stadium':'#878567'}.get(k,color)
    box(x,y,a,b,color)
    if k not in ('park','airport','farm','plaza','stadium'):
        box(x+5,y+5,a-10,b-10,'#382f29' if k in ('block','tenement') else '#514137')
    elif k=='airport':
        for gap in (.24,.76):
            line([(x+9,y+b*gap),(x+a-9,y+b*gap)],cream,1.6,'6 4')
    if k=='depot':
        box(x+a*.5-4,y+b*.5-4,8,8,gold)
d=''.join(f'M{fmt(block(*a)[0])},{fmt(block(*a)[1])}L{fmt(block(*b)[0])},{fmt(block(*b)[1])}' for a,b in edges)
put(f'<path d="{d}" stroke="#d1b997" stroke-width="1.6" fill="none"/>')
line([block(*p) for p in plan.BROADWAY],cream,3)
end()
group('roads')
for a,b,_ in plan.BRIDGES.values():
    path=[block(*a),block(*b)]
    line(path,ink,12)
    line(path,gold,8)
    line(path,ink,3)
for a,b in plan.TUNNELS.values():
    line([block(*a),block(*b)],'#ded4ff',5,'6 5')
road=[main(x/100,y/100) for x,y,z in plan.APPROACH[1:]]
line(road,ink,13)
line(road,gold,8)
line(road,ink,3)
for name,path in expedition.PATHS.items():
    line([valley(*p) for p in path],sand,2.3,'6 4')
for a,b in expedition.CAUSEWAYS:
    line([valley(*a),valley(*b)],cream,3.5)
for i in range(-52,52):
    if i not in (-23,-22,14,32,33,34,35):
        line([valley(basin.road(y),y) for y in (228*i,228*(i+1))],gold,3.8)
line([main(x/100,y/100) for x,y,z in plan.APPROACH[:2]],sand,2.3,'6 4')
end()
group('rail')
for key,p in transit.LINES.items():
    line([block(*a) for a in p],ink,4.2)
    line([block(*a) for a in p],ice,2.2)
    for name,i,j in transit.STATIONS[key]:
        dot(*block(i,j),3.6,ink)
        dot(*block(i,j),2.2,ice)
end()
group('grid')
for i in range(-750,1001,250):
    x,y=main(i,0)
    line([(x,150),(x,2530)],'#ecdac041',1.3,'3 6')
    txt(x,175,('E ' if i==1000 else '')+str(i),15,sand,'middle',True,True)
for j in range(-1000,2001,250):
    x,y=main(0,j)
    line([(50,y),(1342,y)],'#ecdac041',1.3,'3 6')
    txt(58,y-6,str(j),15,sand,'start',True,True)
end()
group('labels')
for x,y,s,size in ((44,2001,'布 朗 克 斯',31),(-450,1470,'哈莱姆',23),(-432,1030,'曼 哈 顿',29),
                   (369,960,'皇 后 区',33),(144,353,'布 鲁 克 林',31),(-170,802,'干 谷',17),
                   (107,-1097,'旧    盆    地',33)):
    label(x,y,s,size)
for i,j,name in [(3.5,21.5,'中央公园'),(17.5,-4.5,'展望公园'),
                 (17.5,35.5,'布朗克斯公园'),(24,19.5,'拉瓜迪亚'),(27,1.5,'肯尼迪机场')]:
    txt(*block(i,j),name,18,cream,'middle',True,True)
for i,j,off,name in [(1.5,16.5,(-71,-13),'时代广场'),(1.5,3.5,(-71,20),'世贸一号'),(4.5,12.5,(-163,-12),'帝国大厦'),
                     (6.5,15.5,(30,41),'克莱斯勒'),(5.5,9.5,(-199,20),'熨斗大厦')]:
    leader(block(i,j),off,name)
leader(block(8.5,3),(-53,65),'布鲁克林桥',gold)
leader(block(14,-8.5),(150,-20),'国王公路站',ice)
leader(block(14,-13.5),(135,49),'南场站',ice)
leader(main(48,-386),(-98,-36),'04 进城引道',gold)
for x,y,dx,dy,name in [(-16200,16800,-117,-32,'检疫站'),(1200,16700,71,-33,'折光门'),
                    (-15000,-5000,-95,22,'方舟残骸'),(12700,-12400,127,47,'晶坑'),
                    (18200,-980,131,11,'风场'),(-2790,-12520,-98,48,'冷却塔'),(1350,-15140,18,70,'反应堆')]:
    leader(valley(x,y),(dx,dy),name)
x,y=main(0,0)
dot(x,y,11,ink)
dot(x,y,7,gold)
leader((x,y),(-94,15),'灰线农场',gold)
overview=buf[start:]+['</g>']
scale(93,2488,.68,500)
txt(1301,231,'N',24,cream,'middle',True,True)
put('<path d="M1301 242l-12 48 12-10 12 10Z" fill="#ffb457"/>')
end()
end()

title(1404,197,'01','全域索引','3.80 × 5.47 km')
put('<use xlink:href="#dem" transform="translate(1404 224) scale(.14)"/>')
for district,rectangles in plan.LAND.items():
    for a,b,c,d in rectangles:
        x,y=index(a*48-624,d*40+380)
        box(x,y,.14*(b-a)*48,.14*(d-c)*40,'#997459')
for i,j,w,h,k in plan.CAMPUS:
    if k in ('park','airport'):
        box(*index(i*48-624,(j+h)*40+380),w*48*.14,h*40*.14,'#aeb97f' if k=='park' else ice)
for a,b,_ in plan.BRIDGES.values():
    line([index(i*48-624,j*40+380) for i,j in (a,b)],gold,2)
line([index(x/100,y/100) for x,y,z in plan.APPROACH[1:]],gold,2.5)
box(*index(-825,2250),1900*.14,3500*.14,'none','stroke="#faecd4" stroke-width="2" stroke-dasharray="9 6"')
txt(1431,263,'虚线框为左侧主图',17,cream,'start',True,True)
for x,y,t in [(-420,1030,'纽约四区'),(0,0,'灰线农场'),(210,-730,'旧盆地')]:
    u,v=index(x,y)
    dot(u,v,5,gold)
    txt(u+10,v+6,t,17,cream,'start',True,True)
scale(1435,951,.14,1000)
title(1404,1058,'02','街区农场','96 × 160 m')
box(1404,1086,532,806,'#46362a')
start=len(buf)
box(*yard(-48,60),96*4.34,160*4.34,'#896548')
for name,coords in [('N',[(-48,60),(48,60)]),('E',[(48,60),(48,-100)]),('S',[(-48,-100),(48,-100)]),('W',[(-48,-100),(-48,60)])]:
    pts=[yard(*p) for p in coords]
    line(pts,ink,38)
    line(pts,sand,2,'8 10')
line([yard(48,70),yard(48,-108)],ice,4)
dot(*yard(48,40),9,ice)
txt(1858,1110,'Q',19,ice,'middle',True)
txt(1857,1226,'国王公路站',16,ice,'end',True,True)
box(*yard(-22.5,10),45*4.34,20*4.34,'#5f613e')
for k in ('NY_FarmNorth','NY_FarmToQ','NY_FarmWest','NY_FarmSouth'):
    line([yard(x/100,y/100) for x,y,z in plan.paths()[k]],gold,3.5,'8 5')
anchors={g['name']:g['pivot'] for g in json.loads((ROOT/'ArtSource/Homestead/layout.json').read_text(encoding='utf-8'))['groups']}
anchors['Shell']=(-1760,1520,16)
for k,w,h,t,dy in [('AnnexShell',8,12,'周转仓',-51),('Shell',18,12,'主仓',-51),('HomeShell',9.75,8.2,'日晷小屋',-51)]:
    e,n,_=anchors[k]
    x,y=yard(e/100,n/100)
    box(x-w*2.17,y-h*2.17,w*4.34,h*4.34,'#c99665','stroke="#fbeccf" stroke-width="2"')
    box(x-6,y+h*2.17-6,12,6,ink)
    line([(x,y-h*2.17),(x,y+dy+7)],cream,1.5)
    txt(x,y+dy,t,16,cream,'middle',True,True)
for x,y in ((-1.6,5.5),(-1.4,-1),(7.86,5.79),(8.06,-.71),(17.33,6.08),(17.53,-.42)):
    box(yard(x,y)[0]-3,yard(x,y)[1]-6,6,12,green)
dot(*yard(-1.6,9),5.5,ice)
dot(*yard(0,0),6,gold)
leader(yard(4.5,42),(-64,16),'06 号车',gold)
for x,y,t in [(0,49,'北门'),(-32,-12,'西门'),(11,-18,'种植床'),(-9,-36,'南田步道'),(0,-90,'南门')]:
    txt(*yard(x,y),t,17,cream,'middle',True,True)
detail=buf[start:]
scale(1487,1784,4.34,20)
title(1404,1966,'03','地图图例','MAIN    /    01')
for i,(c,t,st) in enumerate([(sand,'街道中心线',''),(ice,'高架轨道与站台',''),(gold,'公路桥与引道',''),('#ded4ff','下穿隧道','7 5'),(sand,'盆地踏勘路径','6 4'),(green,'公园与绿地','rect'),(gold,'救援仓','rect'),(cream,'机场跑道','9 3')]):
    x,y=1404+(i%2)*267,2028+(i//2)*58
    if st=='rect': box(x+17,y-11,13,13,c)
    else: line([(x,y-5),(x+49,y-5)],c,4,st)
    txt(x+65,y,t,20)
line([(1404,2250),(1936,2250)],'#786455')
txt(1404,2306,'04    /    规划基准',22,gold,'start',True)
for i,s in enumerate(('出生点 E 0   N 0   ·   旧盆地中心 E 210   S 730','图内距离按游戏平面投影计算。','底色为地形高程与坡向，外围包含远景山地。','街块按地块绘制，未逐一标注门洞与障碍。','步行路径和轨道不代表载具可以通行。')):
    txt(1404,2358+i*40,s,19,sand)
txt(50,2578,'灰烬农场    /    地形与交通规划     •     ASH FARM     +     GREYLINE',18,sand)
txt(1936,2578,'NY PLAN    /    EXPEDITION    /    HOMESTEAD',16,sand,'end')
end()
put('</svg>')
svg='\n'.join(buf)
(OUT/'Main.svg').write_text(svg,encoding='utf8')
# The hand-authored families in BasinClans.cpp use the middle of their route
# for ground species, the first waypoint for airborne species.
sites=[[1,"Ram","西侧缓坡",-501,-2900],[3,"Jerboa","北门干沟",1285,203.5],
       [5,"Fox","北门狐穴",1905,-66],[6,"Armadillo","南坡盐滩",-2995,-408.5],
       [7,"Crane","农场上空",-1100,985],[9,"Moth","南门外",-1440,-480],
       [11,"Maw","南线岩道",-6125,1155],[12,"Veil","盆地上空",-3000,4900]]
table=(ROOT/'Source/AshFarm/Private/WildRanges.inl').read_text(encoding='utf8')
for row in re.finditer(r'RANGE\((\d+),\s*(\w+),\s*"([^"]+)",\s*(-?\d+),\s*(-?\d+),',table):
    num,kind,name,north,east=row.groups()
    sites.append([int(num),kind,name,int(north),int(east)])
assert len(sites)==8+table.count('RANGE(')
layers=['<defs>',buf[2],'</defs>',*overview,
        f'<g id="farm" transform="translate(611 1680) scale({.68/4.34}) translate(-1668 -1395)">',*detail,'</g>']
page=Path(__file__).with_name('planner.html').read_text(encoding='utf8')
page=page.replace('@@LAYERS@@','\n'.join(layers)).replace('@@SITES@@',json.dumps(sites,ensure_ascii=False))
(OUT/'Planner.html').write_text(page,encoding='utf8')
print('Wrote Main.svg and Planner.html with',len(sites),'habitats')
