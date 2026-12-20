"""Inventory walk-in rooms independently of FBX. Reuse actual parcel seeds and door positions."""
from collections import Counter
from math import atan2, cos, degrees, dist, hypot, radians, sin

import lost_city
import ny_housing
import ny_plan
from ny_trades import COOL, NAMES
from station_geometry import Station


class _Surveyor(lost_city.District):
    # Preserve the complete RNG stream. No Blender geometry is needed when
    # querying door positions from the editor or indexing the source meshes.
    def block(self, *args, **kwargs):
        pass
    beam = tube = surface = sign = strip = block


def door_frame(kind,door,inside):
    """Recover a home's yaw and aisle depth from the traced entry line."""
    dy = inside[1]-door[1]
    if not kind.startswith(("row_", "house_")):
        # Civic and landmark plans have their own offsets and facing rules.
        return 0.,dy
    dx = inside[0]-door[0]
    return degrees(atan2(-dx,dy)),hypot(dx,dy)


def entrances():
    scene = Station()
    scene.doorways = []
    cells, parcels, _ = ny_plan.network()
    lost_city.approach(scene)
    lost_city.buildings(scene,cells,parcels,_Surveyor)
    doors = {}
    counts = Counter()
    layouts = Counter()
    homes,_ = ny_housing.inventory()
    expected = set()
    for lot,units in homes.items():
        for home in units:
            if not home.ruined:
                angle = radians(home.yaw)
                x = home.x+home.h/2*sin(angle)
                y = home.y-home.h/2*cos(angle)
                expected.add((lot,round(x,7),round(y,7)))
    for group, lot, kind, points in scene.doorways:
        outside, threshold, inside = points[-3:]
        assert dist(outside,threshold)>1 and dist(threshold,inside)>2, (lot,kind,points)
        counts[lot] += 1
        name = f"{group} {lot} {counts[lot]} {kind}"
        doors[name] = points
        category,_,style = kind.rpartition("_")
        if category in ("row","house"):
            # A count alone would miss swapping the two halves of a ruined lot.
            expected.remove((lot,round(threshold[0],7),round(threshold[1],7)))
        if category in ("row","tower","house","tenement"):
            layouts[int(style)] += 1
    assert len(NAMES)==len(set(NAMES))==50 and set(layouts)==set(range(len(NAMES))), layouts
    assert not expected, expected
    for lot,(_,_,kind) in parcels.items():
        if kind in ("farm","plaza","park"):
            continue
        if lot in ny_housing.fallen_offices():
            assert not counts[lot], lot
            continue
        if lot not in homes:
            assert counts[lot] >= (3 if kind=="tenement" else 1), (lot,kind)
    return doors, layouts


def practicals():
    """Return room light positions, short radii in cm, flux and RGB.

    These use the same asymmetric floor plans as the mesh. No point is
    selected at runtime, so returning to a block always restores the scene.
    """
    warm,cool = (255,206,159),(177,212,240)
    for name,points in entrances()[0].items():
        outside,door,inside = points[-3:]
        kind = name.split()[-1]
        x,y,z = door
        yaw,depth = door_frame(kind,door,inside)
        c,s = cos(radians(yaw)),sin(radians(yaw))
        group = name.split()[0].removeprefix("NY_")
        ident = f"{group}_{round(x*10)}_{round(y*10)}"
        def lamp(dx,dy,h,radius,lumens,color):
            return (ny_plan.world(x+c*dx-s*dy,y+s*dx+c*dy,z+h),radius,lumens,color)
        if kind.startswith(("row_","house_","tower_","tenement_")):
            mid = depth-.63
            style = int(kind.rsplit("_",1)[1])
            # Light the two opposing work bays from above the central aisle.
            # The dimmer lamp falls on the bedding behind their partitions.
            tint = cool if style in COOL else warm
            lights = [lamp(0,min(4.15,mid*.55),2.53,1010,995,tint),
                      lamp(0,mid*1.57,2.36,920,585,warm)]
        elif kind in ("empire","chrysler","flatiron","wtc","times"):
            lights = [lamp(0,3.3,3.24,890,510,cool),
                      lamp(0,inside[1]-y+5.8,3.1,790,690,warm if kind!="wtc" else cool)]
        elif kind=="airport":
            lights = [lamp(k*9,-depth,3.85,1140,1150,cool if k%3 else warm)
                      for k in range(-6,5) for depth in (6,18)]
        elif kind=="lookout":
            lights = [lamp(2.45,-1.62,2.08,397,330,warm)]
        elif kind in ("airside","stadium","camp"):
            continue
        elif kind in ("market","control_tower","quarantine","repairs"):
            lights = [lamp(0,2.21,2.47,620,495,warm)]
        else:
            tint = cool if kind in ("police","hospital","water","power") else warm
            lights = [lamp(0,3.72,2.8,890,960,tint),lamp(0,11.5,2.85,970,980,warm)]
            if kind in ("station","cityhall","hospital","school","theatre","shelter","fire"):
                lights += [lamp(7*s,8.4,2.63,735,640,tint) for s in (-1,1)]
        for index,light in enumerate(lights):
            yield f"{ident}_{index}",light


if __name__=="__main__":
    doors, layouts = entrances()
    print(len(doors),"entrances;",sum(layouts.values()),"ordinary rooms",sorted(layouts.items()))
    print(Counter(name.split()[-1].split('_')[0] for name in doors))
