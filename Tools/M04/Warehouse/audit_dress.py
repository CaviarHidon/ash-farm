"""Check imported street and building bounds against routes and glazing.

Run python -B Tools/M04/Warehouse/audit_dress.py. Nothing is written, unless
--out is supplied. Coordinates in the report are in ny_plan metres.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

import audit_streetworks as street
import city_kit as kit
import ny_clearance as clearance


def _proxies():
    city = kit.City().load().load(kit.DRESS)
    # TradeBlock meshes are placed as actors in Main. Use their exact site
    # list for this in-memory pass only, never save it to Districts.bin.
    city.load(("dress_buildings",))
    source = kit.ROOT/"ArtSource/Greyline/StreetDress/dress.json"
    bounds = {g["name"]:g["bounds_m"] for g in json.loads(source.read_bytes())["groups"]}
    placed = {name for name,reach in city.records if name.startswith("Trade")}
    if set(bounds)!=placed:
        raise ValueError(("Manifest / scene mismatch",sorted(set(bounds)^placed)))
    proxy = kit.City()
    for name in sorted(placed):
        lo,hi = bounds[name]
        center = tuple((a+b)/2 for a,b in zip(lo,hi))
        # Include the half-unit rounding uncertainty of the five-place
        # bounds in dress.json, including the flat road meshes.
        size = tuple(b-a+.00001 for a,b in zip(lo,hi))
        proxy.module = city.origins[name]
        proxy.model(name).block("envelope",center,size)
    for key,data in city.records.items():
        if key[0] in placed:
            proxy.records[key] = data
    proxy.seen = {pair for pair in city.seen if pair[0] in placed}
    return proxy,tuple(city.panes)


def _street_glass(proxy, panes):
    """The bus shelters and airport infill have a separate pane stream."""
    grid = defaultdict(list)
    for i,packed in enumerate(panes):
        opening = street.Opening(i,(*kit.PANE.unpack(packed),0,1,1,0))
        for cell in street.voxels(opening.box):
            grid[cell].append(opening)
    suspects = []
    for (name,reach),data in sorted(proxy.records.items()):
        model = street.Model(proxy.station.groups[name])
        for i,row in enumerate(kit.INSTANCE.iter_unpack(data)):
            t = street.transform(row)
            box = model.box(t)
            candidates = {w for cell in street.voxels(box) for w in grid.get(cell,())
                          if street.intersects(w.box,box)}
            if candidates:
                vertices = [street.point(t,v) for v in model.vertices]
                for w in sorted(candidates,key=lambda w:w.index):
                    for hit in w.check(vertices,model.faces):
                        suspects.append(dict(model=name,reach_cm=reach,batch_index=i,
                                             location_m=street.xyz(t[0]),**hit))
    return suspects


def audit():
    proxy,panes = _proxies()
    scene = clearance.Survey()
    clearance.routes(scene)
    hits,checks,glass = street.scan(proxy,scene)
    contacts = []
    for category,entries in scene.routes.items():
        for name,paths in entries.items():
            for variant,path in enumerate(paths):
                for index,segment in enumerate(path):
                    for hit in hits.get(segment,()):
                        contacts.append(dict(category=category,route=name,variant=variant,
                                             segment=index,**hit))
    infill = _street_glass(proxy,panes)
    return dict(passed=not (contacts or infill or glass["suspects"]),
                method="Transformed source envelopes, continuous route sweeps and glazing cells. "
                       "Flags include alternative routes. Review possible overlaps at mesh level. "
                       "Runtime farm windows and moving warehouse parts are outside this survey.",
                models=dict(sorted(Counter(name for name,_ in proxy.seen).items())),
                checks=checks,routes=sum(len(v) for v in scene.routes.values()),
                route_contacts=contacts,windows=glass,street_panes=len(panes),
                street_pane_contacts=infill)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    result = audit()
    for key,items in (("routes",result["route_contacts"]),("windows",result["windows"]["suspects"]),
                      ("infill",result["street_pane_contacts"])):
        print(key,len(items),Counter(item["model"] for item in items))
        for item in items[:4]:
            print(item)
    print("DRESS_AUDIT",result["passed"],len(result["models"]),"models",
          result["checks"]["instances"],"instances",result["routes"],"routes",
          result["windows"]["panes"],"windows",result["street_panes"],"street panes")
    if args.out:
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    raise SystemExit(0 if result["passed"] else 1)
