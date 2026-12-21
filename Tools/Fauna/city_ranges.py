"""Survey New York using the same city meshes and terrain triangles as Main.

Coordinates stay in ny_plan metres (east, north, up) until export to UE. Called
from ranges.py. The survey does not require Blender, UE or third-party modules.
"""
from collections import defaultdict
from math import cos, dist, hypot, sin, sqrt

import lost_city
import ny_desert
import ny_plan as plan
from station_geometry import Station


def tiles(x0, x1, y0, y1):
    for i in range(int(x0//12), int(x1//12)+1):
        for j in range(int(y0//12), int(y1//12)+1):
            yield i, j


class CitySurvey(Station):
    def __init__(self, farm_ground):
        super().__init__()
        self.boxes = defaultdict(list)
        self.peaks = {}
        self.ground = ny_desert._terrain(self)
        lost_city.build(self, farm_ground)

    def surface(self, material, verts, faces):
        # Bound the complete triangles, including peaks between sample points.
        for face in faces:
            (a,b,c),(d,e,f),(g,h,i) = (verts[k] for k in face)
            top = max(c,f,i)
            for key in tiles(min(a,d,g), max(a,d,g), min(b,e,h), max(b,e,h)):
                self.peaks[key] = max(top, self.peaks.get(key, -1000))

    def prism(self, group, mat, verts, faces):
        if group == "NY_Dust" or mat == "alluvium":
            return
        if group == "NY_Transit" and len(verts) > 8 and faces:
            # A rail is one swept strip across several boroughs. A single
            # bounding box would cover most of the city between bends.
            for face in faces:
                self.prism(group, mat, [verts[k] for k in face], ())
            return
        u, v, z = zip(*verts)
        top = max(z)/100
        if top <= .215 and group not in ("NY_Desert", "NY_Bridges", "NY_Transit", "Starport"):
            # The park's gravel cross, footpath and turf are support surfaces.
            return
        ox, oy, _ = plan.ORIGIN
        box = min(u)/100-ox, max(u)/100-ox, min(v)/100-oy, max(v)/100-oy, min(z)/100
        for key in tiles(*box[:4]):
            self.peaks[key] = max(top, self.peaks.get(key, -1000))
            self.boxes[key].append(box)

    def peak(self, x, y, radius):
        return max(self.peaks.get(k, 0) for k in tiles(x-radius,x+radius,y-radius,y+radius))

    def blocked(self, x, y, rx, ry=None, ceiling=float("inf")):
        ry = rx if ry is None else ry
        for key in tiles(x-rx,x+rx,y-ry,y+ry):
            for a,b,c,d,base in self.boxes.get(key, ()):
                if base<=ceiling and a<=x+rx and b>=x-rx and c<=y+ry and d>=y-ry:
                    return True
        return False


# Stable IDs. Park anchors use (lot, offset from its centre) in city axes. Small
# mammals stay on turf flanking the paths. Even at full extension no family uses
# a through street, flight deck or elevated station as its support surface.
PARKS = (
    (201, "Fox", "Central Park South", (3,19), (-59,-76)),
    (202, "Jerboa", "Central Park North", (3,19), (-62,73)),
    (203, "Moth", "Central Salt Pan", (3,19), (36,109)),
    (204, "Armadillo", "Prospect Hill", (16,-6), (-5,-47)),
    (205, "Jerboa", "Prospect Hedge", (16,-6), (59,-47)),
    (206, "Moth", "Prospect Camp", (16,-6), (-60,48)),
    (207, "Jerboa", "Bronx West Wood", (16,34), (-60,-20)),
    (208, "Fox", "Bronx East Wood", (16,34), (58,-9)),
    (209, "Moth", "Bronx Park North", (16,34), (-6,28)),
    (210, "Jerboa", "Downtown South", (1,1), (-9,6)),
    (211, "Fox", "Downtown North", (1,7), (-9,6)),
    (212, "Armadillo", "Midtown West", (1,24), (-9,6)),
    (213, "Moth", "Midtown East", (6,12), (6,-6)),
    (214, "Jerboa", "Harlem Gardens", (4,27), (11,-6)),
    (215, "Moth", "Harlem Hedge", (5,27), (-11,8)),
    (216, "Fox", "Stadium Garden", (9,32), (-12.13,-6)),
    (217, "Jerboa", "North Bronx Park", (10,38), (-9,6)),
    (218, "Armadillo", "Old Yard Garden", (15,30), (12,-6)),
    (219, "Fox", "South Bronx Park", (15,33), (-11.8,-6)),
    (220, "Moth", "Brooklyn S Wood", (15,-2), (12,-7)),
    (221, "Moth", "Brooklyn N Wood", (15,3), (-7,8)),
    (222, "Jerboa", "East Farm Garden", (16,-11), (-9,6)),
    (223, "Armadillo", "Brooklyn N Park", (17,7), (11.7,-6)),
    (224, "Fox", "Prospect North St", (18,-2), (-12,-6)),
    (225, "Moth", "Prospect East St", (20,-4), (-13,6)),
    (226, "Armadillo", "Brooklyn E Park", (21,-9), (-11,-6)),
    (227, "Moth", "East Bank Park", (23,-6), (-6,5)),
    (228, "Moth", "Queens Bank", (12,21), (-12,6)),
    (229, "Jerboa", "Queens West Park", (13,15), (-9,6)),
    (230, "Armadillo", "N Airport W Park", (19,19), (-9,-6)),
    (231, "Fox", "N Airport S Park", (20,16), (-6.2,-6)),
    (232, "Jerboa", "Queens Gardens", (21,10), (11,-6)),
    (233, "Moth", "Stadium South", (21,12), (6,-8)),
    (234, "Moth", "N Airport Park", (22,22), (-10,8)),
    (235, "Moth", "Stadium East", (23,12), (-13,5)),
    (236, "Moth", "Queens East Park", (27,12), (12,-7)),
    (237, "Fox", "E Airport N Park", (29,7), (12.08,-6)),
)

# Dry river channels on both sides of the boroughs, and the 04 approach.
# Routes are relocated to the nearest level patch with no rock, wreck or pylon.
WASHES = (
    (238, "Stag", "Old Port South", 158,-67),
    (239, "Maw", "Downtown Wash", -60,112),
    (240, "Ram", "West River Bank", -65,299),
    (241, "Stag", "Midtown Beach", -58,493),
    (242, "Fox", "Old West Pier", -67,686),
    (243, "Armadillo", "West Dry Vale", -64,894),
    (244, "Maw", "Harlem West Vale", -34,1085),
    (245, "Ram", "Highland West", 36,1277),
    (246, "Stag", "Highland North", 137,1494),
    (247, "Fox", "North Shingle", 334,1694),
    (248, "Maw", "North Bronx Vale", 524,1783),
    (249, "Ram", "North Salt Hill", 723,1784),
    (250, "Stag", "North Cape", 935,1699),
    (251, "Armadillo", "Bronx East Bank", 1070,1525),
    (252, "Jerboa", "NE Vale", 1073,1344),
    (253, "Maw", "Neck Bridge East", 1070,1140),
    (254, "Ram", "N Airport Beach", 1224,944),
    (255, "Stag", "Queens N Shore", 1410,814),
    (256, "Fox", "East Gravel Bed", 1501,640),
    (257, "Armadillo", "East Salt Pan", 1500,460),
    (258, "Ram", "E Airport Slope", 1504,260),
    (259, "Maw", "E Airport Wash", 1500,62),
    (260, "Stag", "E Airport South", 1323,-99),
    (261, "Jerboa", "SE Shoals", 1210,-256),
    (262, "Ram", "SE Slope", 1132,-420),
    (263, "Fox", "Brooklyn S Beach", 954,-536),
    (264, "Armadillo", "South Gate East", 932,-592),
    (265, "Stag", "South Gate West", 560,-590),
    (266, "Maw", "South Yard Wash", 413,-469),
    (267, "Fox", "Old Port Vale", 365,-269),
    (268, "Stag", "Old Port Beach", 380,-80),
    (269, "Jerboa", "Lower East River", 409,155),
    (270, "Armadillo", "East Salt Vale", 414,314),
    (271, "Fox", "East River Isle", 457,475),
    (272, "Stag", "East River Shoal", 460,624),
    (273, "Maw", "Upper East River", 470,790),
    (274, "Ram", "East River North", 465,968),
    (275, "Jerboa", "Whitestone West", 604,1041),
    (276, "Stag", "Whitestone East", 832,1028),
    (277, "Fox", "Neck Bridge Vale", 877,1208),
    (278, "Armadillo", "Harlem Riverbed", 376,1333),
    (315, "Stag", "E Airport Beach", 1480,-88),
    (319, "Armadillo", "Neck Bridge West", 1000,1024),
    (333, "Maw", "N Airport E Vale", 1360,936),
    (339, "Jerboa", "Harlem Cliffs", 224,1616),
    (341, "Stag", "Brooklyn E Beach", 1080,-536),
    (350, "Fox", "Whitestone Vale", 680,1088),
    (351, "Armadillo", "North Sand Bed", 448,1664),
    (354, "Ram", "Bronx East Slope", 1064,1648),
)

# Flocks roost above the built-up blocks between parks. Keep IDs and XY
# explicit so a new building can change clearance without renumbering visits.
FLIGHTS = (
    (279, "Kite", "E Air Corridor", 1298,-28),
    (280, "Crane", "N Air Corridor", 1176,861),
    (281, "Kite", "Central Park Sky", 211,870),
    (282, "Crane", "Bronx Park Sky", 842,1413),
    (283, "Veil", "Prospect Sky", 841,-186),
    (284, "Crane", "Route 04 South", 648,-733),
    (285, "Kite", "Route 04 North", 704,-634),
    (286, "Veil", "Old Port Sky", 318,-49),
    (287, "Veil", "NE Wastes", 1138,1042),
    (288, "Veil", "North Cliff Pass", 810,1780),
    (289, "Veil", "East River Bridges", 446,552),
    (290, "Crane", "South Port Sky", 686,-453),
    (291, "Kite", "Old East Road", 1072,128),
    (292, "Crane", "East River N St", 640,352),
    (293, "Kite", "Queens Center", 816,504),
    (294, "Crane", "East Overpass", 1216,288),
    (295, "Kite", "Theater Street", 144,600),
    (296, "Kite", "West Yard", 568,-176),
    (297, "Crane", "Port Water Tower", 576,24),
    (298, "Kite", "Terminal East", 1240,672),
    (299, "Crane", "Bronx North St", 688,1584),
    (300, "Kite", "Civic Square", 216,144),
    (301, "Crane", "Queens West St", 744,776),
    (302, "Kite", "Central Park S St", 272,696),
    (303, "Crane", "Harlem North St", 216,1288),
    (304, "Kite", "E Airport N Stop", 1336,144),
    (305, "Kite", "Downtown Cut", 216,336),
    (306, "Crane", "East End South", 1120,-40),
    (307, "Kite", "Old Bridge Stop", 312,1520),
    (308, "Crane", "Brooklyn East", 904,104),
    (309, "Kite", "Brooklyn Depot", 560,208),
    (310, "Kite", "North Stadium", 576,1408),
    (311, "Crane", "Bronx South St", 424,1128),
    (312, "Kite", "North Freight", 584,1208),
    (313, "Crane", "South Overpass", 1008,264),
    (314, "Kite", "Midtown South St", 120,456),
    (316, "Crane", "N Airport S Stop", 1104,728),
    (317, "Kite", "Bronx NE St", 832,1608),
    (318, "Crane", "Whitestone S St", 720,936),
    (320, "Crane", "Old Campus", 832,656),
    (321, "Kite", "Farm West St", 504,-304),
    (322, "Kite", "Queens W Stop", 600,488),
    (323, "Crane", "Midtown E Bank", 400,880),
    (324, "Kite", "Harlem West St", 96,1152),
    (325, "Crane", "E Airport W Stop", 1176,80),
    (326, "Kite", "Farm North St", 688,-248),
    (327, "Kite", "North Shore Stop", 904,912),
    (328, "Crane", "Midtown W Bank", -16,792),
    (329, "Kite", "Queens NE St", 1368,624),
    (330, "Kite", "East Depot Roof", 992,0),
    (331, "Crane", "North Overpass", 576,1656),
    (332, "Kite", "Evacuation Road", 816,-552),
    (334, "Crane", "Downtown Plaza", 264,240),
    (335, "Crane", "North River Vale", 360,1216),
    (336, "Kite", "East Stadium", 912,416),
    (337, "Kite", "East Line North", 1216,424),
    (338, "Crane", "East Yard", 912,-416),
    (340, "Kite", "N Bridge S Stop", 240,1416),
    (342, "Crane", "Bronx East St", 936,1568),
    (343, "Kite", "Borough Line", 760,392),
    (344, "Crane", "Neck Bridge Stop", 952,1312),
    (345, "Kite", "Midtown W Stop", 64,696),
    (346, "Crane", "N Airport E Stop", 1280,792),
    (347, "Kite", "East Cut", 1344,368),
    (348, "Kite", "West Freight", 576,736),
    (349, "Crane", "River Mouth", 448,24),
    (352, "Crane", "Old Town Hill", 120,1368),
    (353, "Kite", "Downtown Market", 120,216),
    (355, "Crane", "South Yard W St", 536,-464),
    (356, "Kite", "Tunnel West Bank", 312,72),
)


# More families in the empty quadrants of existing parks. These sit on the
# opposite side of the paths from the first survey and keep the original tags.
CITY_PARKS = (
    # Keep tag 357 on the north lawn of Central Park. The only clear lane
    # at (4,27) overlaps family 214, and the other quadrants meet trees.
    (357, "Raccoon", "Harlem Commons", (3,19), (-24,109)),
    (358, "Tortoise", "Queens W Grove", (13,15), (12,-6)),
    (359, "Hare", "Central Glade", (3,19), (60,6)),
    (360, "Boar", "Central South Bank", (3,19), (9,-108)),
    (361, "Porcupine", "Central West", (3,19), (-57,12)),
    (362, "Skink", "Central Terrace", (3,19), (-6,60)),
    (363, "Tortoise", "Central N Garden", (3,19), (-9,105)),
    (364, "Raccoon", "Central NW Edge", (3,19), (-57,108)),
    (365, "Porcupine", "Bronx South Wood", (16,34), (24,-45)),
    (366, "Boar", "Bronx Park Hollow", (16,34), (-9,-12)),
    (367, "Hare", "Bronx Clearing", (16,34), (-57,12)),
    (368, "Skink", "Bronx Park Walk", (16,34), (-9,9)),
    (369, "Boar", "Prospect SW Wood", (16,-6), (-60,-45)),
    (370, "Raccoon", "Prospect Slope", (16,-6), (57,6)),
)

CITY_BANKS = (
    (371,"Hare","Brooklyn Bank",987,-555),
    (372,"Skink","Airport E Sand",1502,160),
    (373,"Raccoon","East River Cut",420,226),
    (374,"Tortoise","South Queens Bar",1210,-190),
    (375,"Porcupine","Flushing Shelf",1300,876),
    (376,"Boar","North Marsh",630,1783),
    (377,"Hare","Queens Rise",1504,573),
    (378,"Tortoise","West Rock Garden",-57,614),
    (379,"Porcupine","Freight Bank",431,-398),
    (380,"Skink","North Sand Spit",837,1785),
)

CITY_SKIES = (
    (381,"Jackdaw","Greyline East",738,-369),
    (382,"Bat","Southern Tracks",620,-495),
    (383,"Owl","Prospect West",741,-200),
    (384,"Swallow","North Gate Sky",617,-269),
    (385,"Jackdaw","Brooklyn Arcade",788,65),
    (386,"Bat","Old Viaduct",712,-72),
    (387,"Owl","West Terminal",1184,8),
    (388,"Swallow","JFK North",1320,76),
    (389,"Jackdaw","Queens Yard",845,317),
    (390,"Bat","Queens Court",1160,456),
    (391,"Owl","Northern Depot",969,807),
    (392,"Swallow","East Platform",1332,535),
    (393,"Jackdaw","Flushing West",941,581),
    (394,"Bat","Bronx Rail Shed",770,1480),
    (395,"Owl","Stadium Tower",536,1340),
    (396,"Swallow","Bronx Heights",589,1530),
    (397,"Jackdaw","Bronx Signal",927,1276),
    (398,"Bat","Midtown Attics",287,614),
    (399,"Owl","North Heights",235,1016),
    (400,"Swallow","East Avenue",318,781),
    (401,"Jackdaw","Canal Square",139,315),
    (402,"Bat","Lower Broadway",131,148),
    (403,"Owl","Harlem Tower",133,1163),
    (404,"Swallow","West Concourse",97,508),
)


def park_site(survey, lots, ident, kind, lot, offset):
    w,h,role = lots[lot]
    i,j = lot
    cx,cy = plan.metres((i+w/2,j+h/2))
    u,v = offset
    x,y = cx+u,cy+v
    width,height = w*plan.DX-14,h*plan.DY-14
    yaw = 90 if abs(u)>abs(v) else 0
    radius = 3.3 if kind == "Moth" else 4.85
    clear = min(width/2-abs(u),height/2-abs(v))
    if w>1 and role=="park":
        # Match AddRange: 3.18 m to the turning point plus den and tail,
        # outer lane at 1.30/1.95 m for three/four animals plus 1.30 m.
        # Check the whole oriented lane below overhanging high branches.
        lateral = 3.3 if kind=="Moth" else 2.60+.65*(ident%2)
        ceiling = 4.5 if kind=="Moth" else 1.75
        east = min(width/2-abs(u),abs(abs(u)-width*.382)-1.5,abs(u)-2.3)
        north = min(height/2-abs(v),abs(abs(v)-height*.36)-1.5,abs(v)-2.3)
        for angle in (yaw,90-yaw):
            rx,ry = (radius,lateral) if angle==90 else (lateral,radius)
            if east>=rx and north>=ry and not survey.blocked(x,y,rx,ry,ceiling):
                return x,y,1.81 if kind=="Moth" else .16,angle
        raise ValueError(f"Obstructed park at {lot}/{offset}")
    else:
        # The small park scales its 2.58 m path with the lot. The animals
        # keep to their own side, including 105 cm of body after each turn.
        path = 1.29*min(width/36,height/28,1)
        reach = 1.96+.76 if kind=="Moth" else 3.18+1.05
        if min(abs(u),abs(v))<path+reach:
            raise ValueError(f"Crosses park path at {lot}/{offset}")
    if role != "park" or clear < radius or survey.blocked(x,y,radius):
        raise ValueError(f"Obstructed park at {lot}/{offset}")
    return x,y,1.81 if kind=="Moth" else .16,yaw


def gentle(ground, x, y, z, a, b):
    # Settle rejects a height step over 20 cm and a face normal below .71.
    # Check slope in both directions as well as the +/-65 cm trace depth.
    for i in range(-a,a+1):
        for j in range(-b,b+1):
            u,v = x+i/5,y+j/5
            h = ground(u,v)
            if abs(h-z)>=.50:
                return False
            dx,dy = ground(u+.2,v)-h,ground(u,v+.2)-h
            if hypot(dx,dy)>.18:
                return False
    return True


def channel_site(survey, kind, target, occupied):
    # A turning adult Maw extends 3.60 m from its pivot at the 4.75 m
    # patrol endpoint. Include the scutes, even on non-colliding bushes.
    clearance = 9.0 if kind=="Maw" else 7.25
    for index in range(2200):
        angle, radius = index*2.39996323, sqrt(index)
        x = round(target[0]+radius*cos(angle), 2)
        y = round(target[1]+radius*sin(angle), 2)
        if ny_desert._distance(x,y)<40 or ny_desert._basin(x,y)<480:
            continue
        if survey.blocked(x,y,clearance) or any(hypot(x-u,y-v)<40 for u,v in occupied):
            continue
        z = survey.ground(x,y)
        # The two possible UE yaws are cardinal. Test a 20 cm lattice over
        # every lane plus the banks. Reject relief outside Settle's 65 cm trace.
        for yaw,a,b in ((0,14,24), (90,24,14)):
            if gentle(survey.ground,x,y,z,a,b):
                return x,y,z,yaw
    raise ValueError(f"No safe channel near {target}")


def city_sites(survey):
    lots = plan.lots()[1]
    sites = {}
    occupied = []
    for ident,kind,name,lot,offset in PARKS:
        x,y,z,yaw = park_site(survey,lots,ident,kind,lot,offset)
        occupied.append((x,y))
        sites[ident] = kind,name,x,y,z,yaw
    for ident,kind,name,x,y in WASHES:
        x,y,z,yaw = channel_site(survey,kind,(x,y),occupied)
        occupied.append((x,y))
        sites[ident] = kind,name,x,y,z,yaw
    for ident,kind,name,lot,offset in CITY_PARKS:
        x,y,z,yaw = park_site(survey,lots,ident,kind,lot,offset)
        if any(hypot(x-u,y-v)<15 for u,v in occupied):
            raise ValueError(f"Overlapping city habitat at {name}")
        occupied.append((x,y))
        sites[ident] = kind,name,x,y,z,yaw
    for ident,kind,name,x,y in CITY_BANKS:
        x,y,z,yaw = channel_site(survey,kind,(x,y),occupied)
        occupied.append((x,y))
        sites[ident] = kind,name,x,y,z,yaw
    for ident,kind,name,x,y in FLIGHTS + CITY_SKIES:
        # Highest obstacle, terrain or rail anywhere under the full formation
        # and wingspan, with room for weather, a hunting dive and a bank.
        radius,margin = (49,28.5) if kind=="Veil" else (22,13.5)
        z = survey.peak(x,y,radius) + margin
        sites[ident] = kind,name,x,y,z,0
    if len(sites) != sum(map(len, (PARKS,WASHES,FLIGHTS,CITY_PARKS,CITY_BANKS,CITY_SKIES))):
        raise ValueError("Duplicate city range ID")
    return sites


def verify_city(sites, basin_sites):
    # Preserve 130 m coverage minus the half diagonal of an 8 m grid cell.
    # Verify the whole road network, parks and airports, then the dry banks
    # extending 64 m beyond the borough limits. Include the raised connector
    # over the caldera lip separately, where the two terrain systems overlap.
    points = [(x,y) for _,_,x,y,_,_ in sites.values()]
    for x,y in basin_sites:
        east,north,_ = plan.basin_world(x,y,0)
        points.append((east/100-plan.ORIGIN[0],north/100-plan.ORIGIN[1]))
    east,north = zip(*map(plan.metres,plan.lots()[0]))
    xs = range(min(east)-64,max(east)+plan.DX+65,8)
    ys = range(min(north)-64,max(north)+plan.DY+65,8)
    samples = {(x,y) for x in xs for y in ys
               if ny_desert._distance(x,y)<=64}
    for path in plan.paths().values():
        for a,b in zip(path,path[1:]):
            n = int(dist(a,b)//800)+1
            for k in range(n+1):
                samples.add(tuple((v+(w-v)*k/n)/100-o for v,w,o in zip(a[:2],b[:2],plan.ORIGIN)))
    worst = 0.
    for p in samples:
        nearby = min(dist(p,q) for q in points)
        if nearby > 124:
            raise ValueError(f"No city habitat within 124 m of {p} ({nearby:.1f} m)")
        worst = max(worst,nearby)
    print(f"City: {len(samples)} samples; max nearest range {worst:.1f} m")
