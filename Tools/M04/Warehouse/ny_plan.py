"""Drought-era street plan. Local dimensions in metres, world in author cm."""
from collections import defaultdict
from math import dist

DX, DY = 48, 40
FARM = (12,-12,2,4)
HOME = (13,-9.5)
ORIGIN = (-DX*HOME[0],-DY*HOME[1],0)
BASIN_OFFSET = (21000,-73000,-10500)


def basin_world(x,y,z):
    return tuple(p+offset for p,offset in zip((x,y,z),BASIN_OFFSET))


def farm_height(ground,x,y):
    # Match the original 72 m tile and animal ranges. Ease into the street.
    t = max(0.,min(1.,(4200-abs(x))/600,(5400-y)/1800,(y+9400)/1250))
    return -1.4+(ground(x,y)+1.4)*t*t*(3-2*t)


ENTRY = (14, -14)
# Contiguous strips of blocks. A shared street belongs to both adjacent districts.
LAND = {
    "Downtown": ((2,5,0,1),(1,6,1,3),(0,7,3,10)),
    "Midtown": ((0,8,10,26),),
    "Harlem": ((0,8,26,27),(1,8,27,28),(1,7,28,31),(2,7,31,34),(3,7,34,36)),
    "Brooklyn": ((12,19,-14,-12),(10,22,-12,-8),(9,24,-8,-3),
                 (10,24,-3,5),(10,20,5,8),(11,17,8,10)),
    "Queens": ((24,30,-1,5),(20,30,5,8),(17,30,8,10),
               (11,30,10,18),(12,28,18,22),(14,24,22,24)),
    "Bronx": ((8,16,28,33),(9,21,33,41),(6,9,38,41),(11,19,41,43)),
}
# Abutment to abutment, with tower profile. Kept separate from the rail bridges.
BRIDGES = {
    "Brooklyn": ((7,3),(10,3),"gothic"),
    "Manhattan": ((7,5),(10,5),"steel"),
    "Williamsburg": ((7,9),(11,9),"truss"),
    "Queensboro": ((8,17),(11,17),"truss"),
    "RFK": ((8,21),(12,21),"steel"),
    "Macombs Dam": ((7,32),(8,32),"truss"),
    "University Heights": ((7,35),(9,35),"truss"),
    "Broadway": ((6,36),(6,38),"truss"),
    "Bronx Whitestone": ((15,24),(15,28),"steel"),
    "Throgs Neck": ((20,24),(20,33),"steel"),
}
TUNNELS = {'Battery': ((6,2),(10,2)), 'Queens Midtown': ((8,14),(11,14))}
# Lower left, span, use. Exclude interior streets from the graph and road paint.
CAMPUS = ((3,19,3,6,"park"),(25,0,4,3,"airport"),(22,18,4,3,"airport"),
          (10,33,2,2,"stadium"), (16,34,3,3,"park"), (16,-6,3,3,"park"),
          (20,13,2,2,"stadium"))
SPECIAL = {
    (1,3):"wtc", (4,12):"empire", (6,15):"chrysler", (1,16):"times",
    (5,9):"flatiron", (5,14):"station", (1,13):"station", (3,4):"cityhall",
    (3,16):"theatre", (3,17):"tenement", (6,3):"tenement", (2,0):"depot",
    (10,3):"tenement", (11,3):"market", (10,4):"depot", (11,4):"theatre",
    (13,-14):"shelter",(14,-14):"market",(13,-13):"tenement",(14,-13):"hospital",
    (12,-14):"depot", (15,-14):"fire", (10,-9):"depot",(10,-10):"depot",
    (12,12):"station", (27,7):"station", (27,3):"station", (19,20):"depot",
    (12,33):"station", (6,27):"station", (14,2):"station", (5,3):"station", (15,28):"depot", (14,28):"power", (6,29):"tenement",
    (7,19):"theatre", (12,19):"depot", (0,14):"depot", (1,15):"tenement",
    (4,6):"hospital", (2,15):"police", (6,4):"school", (4,3):"fire",
    (0,8):"power", (1,8):"water",(6,8):"waste",(3,1):"shelter",(3,2):"market",
}
# Broadway in plan cuts across four avenue grids. Paved plazas keep this axis open.
BROADWAY = ((6,4),(5,8),(4,12),(3,16),(2,20))
SERVICES = ('hospital','school','police','fire','shelter','market','water','power',
            'waste','park','station','depot','theatre')
DISTRICTS = ('Downtown','Midtown','Harlem','Bronx','Brooklyn','Queens')


def tunnel_lamp(index):
    # The mesh and the associated movable light must share one ballast.
    return ("fault_warm","warm","fault_cyan","warm","fault_amber","warm","warm")[index%7]


def metres(point):
    i,j = point
    return i*DX,j*DY


def world(x,y,z=0):
    return tuple(round((p+offset)*100,4) for p,offset in zip((x,y,z),ORIGIN))


def street(*points):
    return [world(*metres(p)) for p in points]


def lots():
    from random import Random
    cells, parcels = {}, {}
    for district, strips in LAND.items():
        for west,east,south,north in strips:
            for i in range(west,east):
                for j in range(south,north):
                    assert (i,j) not in cells
                    cells[i,j] = district
                    parcels[i,j] = (1,1,SPECIAL.get((i,j),"block"))
    assert SPECIAL.keys() <= cells.keys()
    for i,j,w,h,kind in CAMPUS:
        for x in range(i,i+w):
            for y in range(j,j+h):
                assert cells[x,y] == cells[i,j] and (x,y) not in SPECIAL
                del parcels[x,y]
        parcels[i,j] = (w,h,kind)
    for x,y in BROADWAY[:-1]:
        for j in range(y,y+4):
            assert parcels[x-1,j][2] == "block"
            parcels[x-1,j] = (1,1,"plaza")
    rng = Random(4301)
    for district in DISTRICTS:
        area = [p for p in parcels if cells[p]==district]
        available = [p for p in area if parcels[p][2]=="block"]
        rng.shuffle(available)
        uses = {parcels[p][2] for p in area}
        for kind in SERVICES:
            if kind not in uses:
                if kind=="depot":
                    # Keep freight yards near the perimeter.
                    edge = [p for p in available if any((p[0]+a,p[1]+b) not in cells
                            for a,b in ((0,1),(0,-1),(1,0),(-1,0)))]
                    if not edge:
                        continue
                    available.remove(edge[0])
                    p = edge[0]
                else:
                    p = available.pop()
                parcels[p] = (1,1,kind)
        for n in range(len(available)//12):
            parcels[available.pop()] = (1,1,("park","tenement","market","school","park")[n%5])
    # Reserve after allocation to keep the rest of Brooklyn unchanged.
    i,j,w,h = FARM
    for x in range(i,i+w):
        for y in range(j,j+h):
            previous = parcels.pop((x,y))
            assert previous in ((1,1,"block"),(1,1,"park"))
    parcels[i,j] = (w,h,"farm")
    return cells, parcels


def roads(parcels):
    edges = set()
    for (i,j),(w,h,_) in parcels.items():
        for x in range(i,i+w):
            for y in (j,j+h):
                edges.add(((x,y),(x+1,y)))
        for y in range(j,j+h):
            for x in (i,i+w):
                edges.add(((x,y),(x,y+1)))
    return sorted(edges)


def network():
    cells, parcels = lots()
    edges = roads(parcels)
    links = defaultdict(set)
    for a,b in edges:
        links[a].add(b)
        links[b].add(a)
    for a,b,_ in BRIDGES.values():
        assert a in links and b in links
        links[a].add(b)
        links[b].add(a)
    pending, seen = [ENTRY],set()
    while pending:
        v = pending.pop()
        if v not in seen:
            seen.add(v)
            pending.extend(links[v]-seen)
    assert seen==links.keys(), "Unreachable blocks"
    for (i,j),(w,h,kind) in parcels.items():
        assert (i,j) in seen and (i+w,j+h) in seen
    return cells,parcels,edges


# Southern causeway leads from the basin up to the city gate.
APPROACH = tuple(basin_world(*p) for p in ((-16200,13100,1180),(-16200,16800,1180),(-16200,18000,1191),
            (-16200,43000,10500),(-16200,55000,10500)))


def paths(ground=None):
    result = {"NY_Approach":list(APPROACH),
              "NY_Entrance":street((12,-14),(19,-14)),
              "NY_South":street(ENTRY,(14,3),(10,3)),
              "NY_Financial":street((7,3),(2,3),(2,0),(5,0),(5,4)),
              "NY_Park":street((3,19),(6,19),(6,25),(3,25),(3,19)),
              "NY_Broadway":street(*BROADWAY),
              "NY_Harlem":street((2,20),(2,31),(6,31),(6,36)),
              "NY_Bronx":street((6,38),(15,38),(15,28)),
              "NY_JFK":street((14,4),(30,4),(30,0),(25,0)),
              "NY_LGA":street((15,24),(15,18),(26,18),(26,21),(22,21))}
    north = [(0,0),(320,180),(340,860),(340,1120),(-104,1690),(-104,2130),
             (650,2630),(650,3290),(650,6000)]
    farm = {
        "NY_FarmNorth":north,
        "NY_FarmToQ":north+[(4259,6000),(4259,5330)],
        "NY_FarmWest":[(0,0),(0,-500),(-2070,-501),(-4080,-501),(-4800,-501)],
        "NY_FarmSouth":[(0,0),(0,-500),(-610,-925),(-725,-2060),(-475,-3400),(0,-4800),(0,-10000)],
    }
    for name,points in farm.items():
        result[name] = [(x,y,farm_height(ground,x,y) if ground else 0) for x,y in points]
    result.update({"NY_"+k.replace(" ",""):street(a,b) for k,(a,b,_) in BRIDGES.items()})
    for key,(a,b) in TUNNELS.items():
        x,y = metres(a)
        u,_ = metres(b)
        result["NY_Tunnel_"+key.replace(" ","")] = [
            world(p,y,q) for p,q in ((x,0),(x+6,0),(x+33,-6.7),(u-33,-6.7),(u-6,0),(u,0))]
    return result


if __name__ == "__main__":
    from collections import Counter
    cells,parcels,edges = network()
    print(len(cells),len(parcels),len(edges),Counter(p[2] for p in parcels.values()))
    print(sum(dist(metres(a),metres(b)) for a,b in edges), "street metres")
