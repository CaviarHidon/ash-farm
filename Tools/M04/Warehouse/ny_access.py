"""Inventory walk-in rooms independently of FBX. Reuse actual parcel seeds and door positions."""
from collections import Counter
from math import dist

import lost_city
import ny_plan
from station_geometry import Station


class _Surveyor(lost_city.District):
    # Preserve the complete RNG stream. No Blender geometry is needed when
    # querying door positions from the editor or indexing the source meshes.
    def block(self, *args, **kwargs):
        pass
    beam = tube = surface = sign = strip = block


def entrances():
    scene = Station()
    scene.doorways = []
    cells, parcels, _ = ny_plan.network()
    lost_city.approach(scene)
    lost_city.buildings(scene,cells,parcels,_Surveyor)
    doors = {}
    counts = Counter()
    layouts = Counter()
    for group, lot, kind, points in scene.doorways:
        outside, threshold, inside = points[-3:]
        assert dist(outside,threshold)>1 and dist(threshold,inside)>2, (lot,kind,points)
        counts[lot] += 1
        name = f"{group} {lot} {counts[lot]} {kind}"
        doors[name] = points
        category,_,style = kind.rpartition("_")
        if category in ("row","tower","house","tenement"):
            layouts[int(style)] += 1
    assert set(layouts)==set(range(10)), layouts
    for lot,(_,_,kind) in parcels.items():
        if kind in ("farm","plaza","park"):
            continue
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
        group = name.split()[0].removeprefix("NY_")
        ident = f"{group}_{round(x*10)}_{round(y*10)}"
        def lamp(dx,dy,h,radius,lumens,color):
            return (ny_plan.world(x+dx,y+dy,z+h),radius,lumens,color)
        if kind.startswith(("row_","house_","tower_","tenement_")):
            mid = inside[1]-y-.63
            style = int(kind.rsplit("_",1)[1])
            # Light the two opposing work bays from above the central aisle.
            # The dimmer lamp falls on the bedding behind their partitions.
            tint = cool if style in (0,2,8,9) else warm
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
