"""Read-only checks after rebuilding the city, Streetworks, glazing and atlas.

Test the centres of opening banks, brick panels, building fixtures and lights.
This complements the source-mesh clearance and in-game collision tests.
"""
from collections import Counter, defaultdict
import json
from math import cos, floor, radians, sin

import city_kit
import ny_access
import ny_atlas
import ny_glazing
import ny_housing
import ny_plan


def ruins():
    """Index the actual oriented footprints, including mixed two-unit lots."""
    boxes=defaultdict(list)
    housing=ny_housing.inventory()[0]
    previous,_=ny_housing._original_housing()
    changed=Counter()
    cells,parcels,edges=ny_plan.network()
    for lot,units in housing.items():
        for unit,old in zip(units,previous[lot],strict=True):
            if not unit.ruined:
                assert not old.ruined, (lot,old.seed)
                continue
            if not old.ruined:
                assert not ny_housing.farm_neighbourhood(lot), lot
                changed[cells[lot]]+=1
            angle=radians(unit.yaw)
            boxes[lot].append((unit.x,unit.y,cos(angle),sin(angle),unit.w/2,unit.h/2))
    profiles=dict(ny_housing._office_heights(cells,parcels))
    for lot in ny_housing.fallen_offices():
        assert profiles[lot]<70, lot
        i,j=lot
        x,y=ny_plan.metres((i+.5,j+.5))
        boxes[lot].append((x,y,1,0,(ny_plan.DX-18)/2,(ny_plan.DY-18)/2))
        changed[cells[lot]]+=1
    report=ny_housing.survey()["city_buildings"]
    assert sum(changed.values())==round(report["before"]/3)
    for district,row in report["districts"].items():
        assert changed[district]==row["removed"] and abs(3*changed[district]-row["before"])<=2
    # Verify all outlines and positions, not just the number of orange roofs.
    atlas=ny_atlas.Map()
    ny_atlas.base(atlas,cells,parcels,edges)
    assert ny_atlas.DEST.read_text(encoding="utf-8").startswith("\n".join(atlas.rows)), "Rebuild NYC.svg"
    return boxes


def fittings():
    groups=json.loads((city_kit.SOURCE/"streetworks.json").read_text(encoding="utf-8"))["groups"]
    layers={g["name"]:g["layer"] for g in groups}
    watched={"city_houseworks","city_boroughs","city_officeworks","city_roofing","city_storefronts"}
    seen=set()
    with city_kit.OUTPUT.open("rb") as stream:
        tag,batches,total,panes=city_kit.HEADER.unpack(stream.read(city_kit.HEADER.size))
        assert tag==b"AFS2"
        for _ in range(batches):
            length,reach,count=city_kit.BATCH.unpack(stream.read(city_kit.BATCH.size))
            name=stream.read(length).decode("ascii")
            data=stream.read(city_kit.INSTANCE.size*count)
            total-=count
            if layers[name] in watched:
                seen.add(layers[name])
                for row in city_kit.INSTANCE.iter_unpack(data):
                    yield name,row
        assert seen==watched and total==0 and len(stream.read())==city_kit.PANE.size*panes


def main():
    boxes=ruins()
    checked=Counter()
    def check(group,label,x,y):
        checked[group]+=1
        i,j=floor(x/ny_plan.DX),floor(y/ny_plan.DY)
        for a in range(i-1,i+2):
            for b in range(j-1,j+2):
                for e,n,c,s,w,h in boxes.get((a,b),()):
                    u,v=x-e,y-n
                    if abs(c*u+s*v)<=w+.05 and abs(-s*u+c*v)<=h+.05:
                        raise ValueError(f"{label} at {(x,y)} in collapsed building {(a,b)}")
    def world(group,label,x,y):
        check(group,label,x/100-ny_plan.ORIGIN[0],y/100-ny_plan.ORIGIN[1])
    doors,layouts=ny_access.entrances()
    for label,points in doors.items():
        for x,y,_ in points[-2:]:
            check("thresholds_and_interiors",label,x,y)
    for label,((x,y,_),*_) in ny_access.practicals():
        world("room_lights",label,x,y)
    # Packed records are UE centimetres with the two horizontal axes exchanged.
    for name,row in fittings():
        world("street_fittings",name,row[1],row[0])
    data=ny_glazing.OUTPUT.read_bytes()
    assert data[:4]==b"AFGL" and len(data)==8+int.from_bytes(data[4:8],"little")*ny_glazing.RECORD.size
    for index,row in enumerate(ny_glazing.RECORD.iter_unpack(memoryview(data)[8:])):
        if row[9]<16:  # Higher IDs refer to warehouse-local pivots.
            world("brick_panels" if row[9] in (2,3) else "window_banks",index,row[1],row[0])
    assert checked["window_banks"] and checked["brick_panels"]
    print(json.dumps(dict(ruins=sum(map(len,boxes.values())),doors=len(doors),
                          layouts=len(layouts),checked=checked),indent=2))


if __name__=="__main__":
    main()
