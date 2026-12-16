"""Nine raised rail corridors over the city streets and dry riverbeds.

The routes adapt the New York lines at https://www.mta.info/maps to the valley.
Each station occupies one street block. A shared name denotes a walking transfer.
"""
from math import cos, hypot, pi, sin

from ny_plan import BRIDGES, DX, DY, TUNNELS, metres, network


# All coordinates used by the map are street indices. Geometry below uses metres.
LINES = {
    "1": ((2,0),(2,34),(6,34),(6,40)),
    "4": ((21,-4),(21,2),(6,2),(6,30),(9,30),(9,40)),
    "Q": ((14,-14),(14,5),(4,5),(4,18)),
    "7": ((0,15),(29,15)),
    "A": ((1,31),(1,4),(11,4),(11,-2),(23,-2),(23,5),(29,5)),
    "L": ((0,9),(19,9),(19,-1)),
    "MNR": ((7,14),(7,29),(13,29),(13,42)),
    "LIRR": ((2,13),(24,13),(24,7),(30,7)),
    "AIR": ((27,7),(27,3)),
}

# At a crossing the higher deck clears the full carriage below it. No adjacent
# lines share track. The AIR shuttle terminates under the Jamaica platform.
HEIGHTS = {"1":6.1, "4":6.1, "Q":11.3, "7":16.5, "A":16.5, "L":16.5,
           "MNR":11.3, "LIRR":16.5, "AIR":6.1}
COLORS = {"1":"#fa6551", "4":"#5ec28d", "Q":"#f2c24a", "7":"#bf80cc",
          "A":"#639ced", "L":"#bdbcc0", "MNR":"#71d0dd", "LIRR":"#f09555",
          "AIR":"#c8d675"}
_PAINT = {"1":"oxblood", "4":"jade", "Q":"yellow", "7":"lilac", "A":"painted",
          "L":"zinc", "MNR":"patina", "LIRR":"orange", "AIR":"olive"}

# A half index locates the middle of the boarding platform. The entry tags name
# the corner at the foot of the ramp. Pairs at a transfer share a street corner.
_PLATFORMS = {
    "1": (
        ("SOUTH GATE",2,.5,"SE"), ("WTC",2,3.5,"NE"), ("14 ST",2,8.5,"NE"),
        ("PENN",2,12.5,"NE"), ("TIMES SQ",2,15.5,"SE"), ("72 ST",2,19.5,"SW"),
        ("125 ST",2,26.5,"NW"), ("181 ST",2,32.5,"NE"), ("242 ST",6,39.5,"NE")),
    "4": (
        ("UTICA AV",21,-3.5,"SW"), ("ATLANTIC",14.5,2,"WS"), ("FULTON",6,3.5,"NE"),
        ("UNION SQ",6,8.5,"NE"), ("GRAND CENTRAL",6,14.5,"NE"), ("86 ST",6,22.5,"NW"),
        ("HARLEM",6,27.5,"NE"), ("YANKEE",9,33.5,"NE"), ("WOODLAWN",9,39.5,"NE")),
    "Q": (
        ("SOUTH YARD",14,-13.5,"SE"), ("KINGS HWY",14,-8.5,"NW"),
        ("PROSPECT PK",14,-4.5,"SE"), ("ATLANTIC",14,1.5,"NE"), ("CANAL",4,5.5,"SE"),
        ("BROADWAY",4,8.5,"NE"), ("5 AV",4,15.5,"SE"), ("57 ST",4,17.5,"NW")),
    "7": (
        ("HUDSON YD",.5,15,"WN"), ("TIMES SQ",2.5,15,"WN"), ("5 AV",4.5,15,"WN"),
        ("GRAND CENTRAL",6.5,15,"WS"), ("VERNON",11.5,15,"WN"),
        ("QUEENSBORO",15.5,15,"ES"), ("WOODSIDE",19.5,15,"WS"),
        ("111 ST",23.5,15,"EN"), ("FLUSHING",28.5,15,"ES")),
    "A": (
        ("INWOOD",1,30.5,"NE"), ("145 ST",1,26.5,"SE"), ("59 ST",1,18.5,"SW"),
        ("WTC",2.5,4,"WS"), ("FULTON",6.5,4,"WS"), ("HIGH ST",11,3.5,"SE"),
        ("HOYT",11,-1.5,"NW"), ("EAST NY",19.5,-2,"WN"),
        ("HOWARD BCH",23,2.5,"SW"), ("AQUEDUCT",27.5,5,"WS"), ("OZONE PK",28.5,5,"ES")),
    "L": (
        ("8 AV",.5,9,"WN"), ("14 ST",2.5,9,"WS"), ("BROADWAY",4.5,9,"WS"),
        ("UNION SQ",6.5,9,"WS"), ("BEDFORD",11.5,9,"WN"), ("BUSHWICK",15.5,9,"ES"),
        ("MYRTLE",19,5.5,"NW"), ("EAST NY",19,-.5,"SE")),
    "MNR": (
        ("GRAND CENTRAL",7,14.5,"NW"), ("HARLEM",7,27.5,"NW"),
        ("MELROSE",13,33.5,"SE"), ("FORDHAM",13,38.5,"NW"), ("WAKEFIELD",13,41.5,"NE")),
    "LIRR": (
        ("PENN",2.5,13,"WS"), ("LIC",12.5,13,"WS"), ("WOODSIDE",19.5,13,"WN"),
        ("FOREST HLS",24.5,7,"WN"), ("JAMAICA",27.5,7,"WS"), ("HOLLIS",29.5,7,"EN")),
    "AIR": (("JAMAICA",27,6.5,"NE"), ("AQUEDUCT",27,4.5,"NE"), ("JFK",27,3.5,"SE")),
}
STATIONS = {code: tuple((name,i,j) for name,i,j,_ in stops)
            for code,stops in _PLATFORMS.items()}


def rail_height(code,index):
    # A dives under 7 and L on the west side before climbing to the East River.
    i,j = index
    if code=="A" and i==1:
        return 16.5-5.2*max(0,min(1,(j-4.2)/4.8))
    return HEIGHTS[code]


class _Stop:
    """u runs uphill, v points from the rails across the boarding platform."""
    def __init__(self, code, name, i, j, entry):
        self.code, self.name, self.index = code, name, (i,j)
        self.x,self.y = metres(self.index)
        self.horizontal = entry[0] in "WE"
        self.along = 1 if entry[0] in "WS" else -1
        self.side = 1 if entry[1] in "EN" else -1
        self.end = (DX if self.horizontal else DY)*.5 - 8
        self.rail = rail_height(code,self.index)
        self.floor = self.rail+.94
        self.face = {"S":"front","N":"back","W":"left","E":"right"}[entry[0]]

    def pos(self,u,v,z):
        a,b = self.along*u,self.side*v
        return (self.x+a,self.y+b,z) if self.horizontal else (self.x+b,self.y+a,z)

    def path(self):
        # Ground apron, inclined slab, flat landing, then the clear middle aisle.
        e,h = self.end,self.floor
        return [self.pos(u,v,z) for u,v,z in (
            (-e-1.3,5.41,0),(-e,5.41,.045),(e-2.8,5.41,h),
            (e-1.4,5.41,h),(e-1.4,2.69,h),(0,2.69,h))]

    def build(self,d,serial):
        p,e,h,paint = self.pos,self.end,self.floor,_PAINT[self.code]
        def box(mat,u,v,z,w,b,t):
            d.block(mat,p(u,v,z),(w,b,t) if self.horizontal else (b,w,t))

        # The ramp is a closed solid. Shift the beam so its *top* surface hits
        # both landings exactly, including on the second elevated crossing tier.
        _,a,b,*_ = self.path()
        run,rise = 2*e-2.8,h-.045
        inv = .14/hypot(run,rise)
        shift = p(rise*inv,0,-run*inv)
        def lower(v):
            return (v[0]+shift[0]-self.x,v[1]+shift[1]-self.y,v[2]+shift[2])
        d.beam("tread",lower(a),lower(b),2.12,.28)
        for v in (4.39,6.43):
            d.beam("rust",p(-e,v,.48),p(e-2.8,v,h+.435),.10,.89)
            d.beam("yellow",p(-e,v,.96),p(e-2.8,v,h+.915),.11,.10)
            box("dark",-e,v,1.49,.16,.16,3.02)
        box("ink",-e,5.41,2.85,.22,2.64,.81)
        box(paint,-e,5.41,3.29,.24,2.64,.11)
        box("amber_arc",-e,5.41,2.42,.17,1.5,.06)
        caption = self.code+"  "+self.name
        d.sign("paper",caption,p(-e-.125,5.41,2.85),min(.36,2.68/len(caption)),self.face)

        # The aisle stays 1.80 m clear between tactile edge and canopy supports.
        box("concrete_dark",0,2.94,h-.215,e*2,2.86,.43)
        box("yellow",0,1.75,h+.014,e*2,.25,.028)
        box("concrete_dark",e-1.4,5.43,h-.215,2.8,2.12,.43)
        box("steel",e-1.4,6.43,h+.41,2.8,.12,.84)
        box("rust",e-.07,4.17,h+.45,.14,4.53,.90)
        box("rust",-1.44,4.25,h+.38,2*e-2.88,.13,.76)
        for u in (-6.8,5.2):
            box("steel",u,3.95,h+1.5,.24,.22,3)
            d.beam("rust",p(u,3.95,h+2.15),p(u,2,h+2.91),.19)
        box("rust",-1,2.95,h+3.02,15.7,2.8,.17)
        box("painted" if serial%3 else "steel",-2.61,3.05,h+3.18,12.48,2.6,.17)
        box(paint,-1,1.56,h+2.97,15.7,.11,.26)
        if serial%4:
            box("fault_warm" if serial%4==1 else "warm",-5.55,2.65,h+2.91,1.68,.13,.07)


def _stops():
    for code, stops in _PLATFORMS.items():
        for stop in stops:
            yield _Stop(code,*stop)


def ramps():
    """Yield the actual walkable centreline of every access ramp in local metres."""
    for s in _stops():
        yield s.code,s.name,s.path()


def _direction(a,b):
    dx,dy = b[0]-a[0],b[1]-a[1]
    if bool(dx)==bool(dy):
        raise ValueError(f"Expected axial track between {a} and {b}")
    length = abs(dx)+abs(dy)
    return dx//length,dy//length


def _spine(path):
    """One swept cross-section at each tangent point and five per short bend."""
    yield (*metres(path[0]),*_direction(path[0],path[1]))
    radius = 8
    for a,b,c in zip(path,path[1:],path[2:]):
        x,y = metres(b)
        u,v = _direction(a,b)
        j,k = _direction(b,c)
        assert u*j+v*k==0
        for n in range(4):
            co,si = cos(n*pi/6),sin(n*pi/6)
            yield (x+radius*(u*(si-1)+j*(1-co)), y+radius*(v*(si-1)+k*(1-co)),
                   u*co+j*si,v*co+k*si)
    yield (*metres(path[-1]),*_direction(path[-2],path[-1]))


def _track(d,code,path):
    # Sweep the whole alignment per strip so the rails and beams meet exactly at
    # corners. A straight 1 km run costs the same as a single block of track.
    spine = list(_spine(path))
    if code=="A":
        spine.insert(1,(DX,9*DY,0,-1))
    def strip(mat,offset,width,bottom,top):
        low,high = offset-width/2,offset+width/2
        vertices = [(x-v*t,y+u*t,rail_height(code,(x/DX,y/DY))+z) for x,y,u,v in spine
                    for t,z in ((low,bottom),(high,bottom),(high,top),(low,top))]
        last = len(vertices)-4
        faces = [(3,2,1,0),tuple(range(last,last+4))]
        for i in range(0,last,4):
            for j in range(4):
                a,b = i+j,i+(j+1)%4
                faces.append((a,b,b+4,a+4))
        d.surface(mat,vertices,faces)
    strip("concrete_dark",0,3.62,-.56,-.16)
    for side in (-1,1):
        strip("rust",side*1.49,.32,-.97,-.56)
        strip("zinc",side*.722,.12,-.16,0)
    # Mechanical stops at the ends of each isolated remnant.
    for x,y,u,v in (spine[0],spine[-1]):
        h = rail_height(code,(x/DX,y/DY))
        d.beam("yellow",(x-v*1.2,y+u*1.2,h+.47),(x+v*1.2,y-u*1.2,h+.47),.53,1.16)
        d.block("signal",(x,y,h+1.12),(.25,.25,.18))


def _bays(path):
    for a,b in zip(path,path[1:]):
        u,v = _direction(a,b)
        i,j = a
        while (i,j)!=b:
            yield (i+u*.5,j+v*.5),bool(u)
            i,j = i+u,j+v


def _pier(d,index,h,horizontal,over_valley,station,tunnel):
    x,y = metres(index)
    def p(u,v,z):
        return (x+u,y+v,z) if horizontal else (x+v,y+u,z)
    def box(mat,u,v,z,w,b,t):
        d.block(mat,p(u,v,z),(w,b,t) if horizontal else (b,w,t))
    if tunnel:
        for side in (-1,1):
            box("concrete_dark",0,side*4.35,(h-11)*.5,1.61,.80,h+9.1)
        box("rust",0,0,h-1.45,2.59,9.65,1.1)
        return
    if over_valley:
        # Standalone crossings have their own weathered caissons down to the bed.
        box("concrete_dark",0,0,(h-11)*.5,2.22,3.1,h+9.1)
        box("shale",0,0,-5.2,5.45,5.45,9.72)
        box("rust",0,0,h-1.45,2.59,4.07,1.1)
        for s in (-1,1):
            d.beam("rust",p(0,0,h-5.75),p(s*12,0,h-1),1.49,.6)
        return
    # Keep the centre 4 m and the diagonal Broadway path free of all columns.
    # Paired legs support the wide platform and single cantilevers alternate.
    side = 1 if int(index[0]+index[1])%2 else -1
    i,j = index
    if 4 <= j <= 20 and abs(i-6+(j-4)/4)<.32:
        side = 1 if i-6+(j-4)/4>=0 else -1
    legs = (-1,1) if station else (side,)
    for s in legs:
        box("rust",0,s*3.49,h*.5-.55,1.07,.67,h-.99)
        if station or (i+j)%3<1:
            box("concrete_dark",0,s*3.49,.61,1.61,1.11,1.42)
        d.beam("steel",p(0,s*3.49,h-3.49),p(0,s*.35,h-1.28),.54,.45)
    box("dark",0,0,h-1.28,1.26,7.68,.69)
    if station:
        box("steel",0,station.side*3.42,h-.25,1.23,1.72,1.59)


def _car(d,stop,serial):
    """Derelict, steel-sided subway car. Its nose faces the stair entrance."""
    p,h = stop.pos,stop.rail
    def part(mat,u,v,z,w,b,t):
        size = (w,b,t) if stop.horizontal else (b,w,t)
        d.block(mat,p(u,v,h+z),size)
    paint = _PAINT[stop.code]
    shell = ("steel","zinc","rust","white")[serial%4]
    part("ink",0,0,.68,13.97,2.41,.51)
    part(shell,0,0,2.17,14.55,2.76,2.54)
    part("dark",0,0,2.57,14.61,2.81,.97)
    part(paint,0,0,1.75,14.65,2.84,.19)
    part("steel",0,0,3.54,14.35,2.47,.25)
    part("rust",-3.1,0,3.78,4.55,1.72,.25)
    part("zinc",3.68,0,3.76,3.27,1.61,.22)
    for s in (-1,1):
        part("rubber",s*4.68,0,.31,2.9,2.05,.62)
        part("dark",s*7.43,0,1.95,.32,.96,2.55)
        part("steel",s*7.52,0,2.57,.21,.67,.82)
        part("amber_arc" if s<0 else "rubber",-7.36,s*1.03,1.41,.17,.37,.14)
        for i in (-4.46,0,4.46):
            part(shell,i,s*1.42,2.13,1.46,.105,2.39)
            part("ink",i,s*1.48,2.55,1.09,.04,.83)
            part("dark",i,s*1.51,2.03,.08,.05,2.14)
        for i in (-6.46,-2.23,2.23,6.46):
            part("rust" if i*s>0 else shell,i,s*1.41,2.57,.21,.09,1.02)
    # A skewed patch panel and a broken cable distinguish the abandoned cars.
    d.beam("rust",p(1.1,1.48,h+2),p(3.4,1.48,h+3.08),.13,.28)
    d.beam("rubber",p(-5,1.41,h+3.62),p(-2,1.63,h+1.12),.052)


def build(d):
    _,_,edges = network()
    roads = {((a+c)/2,(b+e)/2) for (a,b),(c,e) in edges}
    spans = {index for a,b,_ in BRIDGES.values() for index,_ in _bays((a,b))}
    tunnels = {index for route in TUNNELS.values() for index,_ in _bays(route)}
    stops = {s.index:s for s in _stops()}
    for code,path in LINES.items():
        _track(d,code,path)
        for index,horizontal in _bays(path):
            over_valley = index not in roads and index not in spans
            _pier(d,index,rail_height(code,index),horizontal,over_valley,stops.get(index),index in tunnels)
    for n,s in enumerate(stops.values()):
        s.build(d,n)
        if s.name in ("SOUTH YARD","WOODLAWN","145 ST","BUSHWICK","VERNON","LIC",
                      "MELROSE","JFK"):
            _car(d,s,n)


if __name__ == "__main__":
    # Fast layout regression for later edits, independent of Blender and Unreal.
    # In-engine sweeps are still needed for detailed clearance and foot support.
    from collections import defaultdict
    from itertools import combinations
    from math import ceil, dist, floor

    assert LINES.keys()==STATIONS.keys()==COLORS.keys()==HEIGHTS.keys()==_PAINT.keys()
    roads = {((a+c)/2,(b+e)/2) for (a,b),(c,e) in network()[2]}
    owners, crossings, transfers = {}, defaultdict(set), defaultdict(list)
    for code,path in LINES.items():
        for index,horizontal in _bays(path):
            assert index not in owners, ("Overlapping tracks",index)
            owners[index] = code,horizontal
            for op in (floor,ceil):
                crossings[tuple(map(op,index))].add(code)
    for point,codes in crossings.items():
        for a,b in combinations(codes,2):
            gap = abs(rail_height(a,point)-rail_height(b,point))
            assert gap>=5, ("Insufficient clearance",a,b,point,gap)
    used = set()
    for stop in _stops():
        assert stop.index in roads and stop.index not in used, (stop.name,stop.index)
        assert owners[stop.index]==(stop.code,stop.horizontal), (stop.name,stop.index)
        used.add(stop.index)
        entry,a,b,*_ = stop.path()
        assert b[2]-a[2] < dist(a[:2],b[:2]), ("Steep ramp",stop.name)
        transfers[stop.name].append((stop.code,entry))
    links = defaultdict(set)
    for name,entries in transfers.items():
        for (a,p),(b,q) in combinations(entries,2):
            assert dist(p,q)<=75, ("Transfer too far",name,a,b)
            links[a].add(b)
            links[b].add(a)
    # Every corridor can be reached by changing at one or more named stations.
    connected,pending = set(),["Q"]
    while pending:
        code = pending.pop()
        connected.add(code)
        pending.extend(links[code]-connected)
    assert connected==set(LINES)
    print(len(LINES),"lines,",len(used),"platforms,",len(transfers),"named stops,",
          sum(len(v)>1 for v in transfers.values()),"interchanges,",
          sum(len(v)>1 for v in crossings.values()),"grade-separated crossings")
