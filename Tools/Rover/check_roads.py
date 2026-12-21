"""Source clearance for the stock 06 body. Run python -B Tools/Rover/check_roads.py."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Tools/M04/Warehouse"))
import ny_architecture
import ny_clearance as clearance
import ny_lanes
import ny_plan as plan


def survey():
    original = clearance.RADIUS, clearance.HEIGHT, clearance.STEP
    try:
        # 208 cm collision width, 202 cm roof with 8 cm reserve. The 36 cm
        # underbody clearance retains 8 cm for uneven tarmac and road paint.
        clearance.RADIUS, clearance.HEIGHT, clearance.STEP = 1.04, 2.10, .28
        scene = clearance.Survey()
        def road(kind, label, points):
            scene.route(kind, label, [(*plan.metres(p), 0.) for p in points])

        # Grid indices identify junctions. Only retained links are roads and
        # their sampled centres now follow the same bends used for paving.
        for a,b in plan.network()[2]:
            scene.route("street", str((a,b)), [(x,y,0.) for x,y in ny_lanes.line(a,b)])
        for name,(a,b,_) in plan.BRIDGES.items():
            road("bridge", name, [a,b])
        for name,path in plan.paths().items():
            if name.startswith("NY_Tunnel"):
                scene.route("tunnel", name, list(map(clearance.local, path)))
        scene.route("approach", "04", list(map(clearance.local,plan.APPROACH[1:])))
        road("avenue", "Broadway", plan.BROADWAY)
        clearance.lost_city.build(scene,None)
        # Render-only facade details must not visibly intersect the truck.
        ny_architecture.build(scene)
        results = {"width_m":2.08, "height_m":2.10, "road_tolerance_m":.28, "groups":{}, "failures":[],
                   "scope":"Swept centre corridors and centre floor along the generated polylines before FBX. No turning envelope, dynamic actors or desert terrain."}
        for kind, routes in scene.routes.items():
            distance = 0.
            for name,(segments,) in routes.items():
                distance += sum(s.length for s in segments)
                for segment in segments:
                    problem = segment.issue()
                    if problem:
                        results["failures"].append({"kind":kind,"name":name,**problem})
                        break
            results["groups"][kind] = dict(count=len(routes),horizontal_m=round(distance,2))
        return results
    finally:
        clearance.RADIUS, clearance.HEIGHT, clearance.STEP = original


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    report = survey()
    payload = json.dumps(report,indent=2,ensure_ascii=False)
    print(payload)
    if args.out:
        args.out.write_text(payload+"\n", encoding="utf-8")
    raise SystemExit(1 if report["failures"] else 0)
