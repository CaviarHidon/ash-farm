"""Read-only Main check in the full UE editor (-ExecutePythonScript).

ASHFARM_EXPEDITION_REPORT optionally receives a JSON report. All reported
positions use author world coordinates in cm: UE world XYZ equals (y, x, z).
"""
import json
import math
import os
from pathlib import Path
import sys

import unreal as ue


MAIN = "/Game/0_/Maps/Main"
RADIUS, HALF_HEIGHT, STRIDE = 42., 96., 25.
FLOOR_GAP, STEP_UP = 2.4, 20.
MIN_UP = math.cos(math.radians(45))


def routes():
    sys.path.insert(0, str(Path(ue.Paths.project_dir())/"Tools/M04/Warehouse"))
    try:
        import basin
        import causeway
        import expedition
        import ny_plan
        import ny_transit
        import ny_lanes
        residential = dict(ny_lanes.walks())
        import relics
        import refraction_gate
        from station_geometry import Station
    finally:
        sys.path.pop(0)

    # The exact triangulated surface, including the grade limiter. Sampling
    # basin.height directly here would not match the imported mesh.
    ground = basin.landscape(Station())
    trails = dict(expedition.PATHS)
    # Join the old basin spur to both off-road trailheads along a lane of the
    # broken highway. Avoid the longitudinal split down the centre of the road.
    south, middle, north = trails["Ark"][0], trails["WestRoad"][-1], trails["Starport"][0]
    road = [south]
    for a,b in ((south,middle),(middle,north)):
        for y in range(int(a[1])+175, int(b[1])-65, 175):
            road.append((basin.road(y)+88, y))
        road.append(b)
    trails["Highway"] = road
    # Keep all three original paths through the southern basin. The occupied
    # farm is now in Brooklyn and has its own NY_Farm... routes below.
    trails["BasinNorth"] = [(0,0), (320,180), (340,860), trails["RefractionGate"][0]]
    trails["BasinSouth"] = [(0,0), (0,-500), trails["Crater"][0]]
    trails["BasinWest"] = [(0,0), (0,-500), trails["WestRoad"][0]]

    def basin_height(name, x, y):
        z = ground(x,y)
        if name == "Ark":
            t = min(1., max(0., (-11700-x)/800))
            return z+(215-z)*t
        if name == "RefractionGate":
            t = min(1., max(0., (3200-abs(y-refraction_gate.CENTER[1]))/600))
            return z+(refraction_gate.DECK-z)*t
        return z

    # The player and traces share the same world-space waypoints. Only the
    # terrain and broken viaduct use the southern basin translation.
    paths = {name:[ny_plan.basin_world(x,y,basin_height(name,x,y)) for x,y in path]
             for name,path in trails.items()}
    for name,path in causeway.routes(ground).items():
        paths[name] = [ny_plan.basin_world(*point) for point in path]
    for name,path in relics.grain_paths(ground).items():
        paths[name] = [ny_plan.basin_world(*point) for point in path]
    paths.update(ny_plan.paths(ground))
    paths.update(residential)
    for code,name,path in ny_transit.ramps():
        key = f"Station_{code}_{name.replace(' ', '_')}"
        paths[key] = [ny_plan.world(*point) for point in path]

    def nominal(name, x, y, z=0.):
        # The Homestead test also traces its "north" path over this tile.
        if name.startswith("NY_Farm") or name=="north":
            return ny_plan.farm_height(ground,x,y)
        if name in trails:
            # A straight line between distant waypoints would miss gullies.
            # Re-sample the original triangulated ground every STRIDE cm.
            dx,dy,dz = ny_plan.BASIN_OFFSET
            return basin_height(name,x-dx,y-dy)+dz
        # Bridge decks, station ramps, streets and tunnels supply their own
        # heights, even directly above or below another walkable surface.
        return z

    return paths, nominal


def doorways():
    """Translate each locally generated entrance into the map's author cm."""
    sys.path.insert(0,str(Path(ue.Paths.project_dir())/"Tools/M04/Warehouse"))
    try:
        import ny_access
        import ny_plan
        entries,_ = ny_access.entrances()
        return {name:[ny_plan.world(*p) for p in route] for name,route in entries.items()}
    finally:
        sys.path.pop(0)


def samples(name, path, nominal):
    for i,(a,b) in enumerate(zip(path,path[1:])):
        length = math.hypot(b[0]-a[0], b[1]-a[1])
        count = max(1, math.ceil(length/STRIDE))
        for j in range(0 if i == 0 else 1, count+1):
            v = tuple(p + (q-p)*j/count for p,q in zip(a,b))
            yield v[0], v[1], nominal(name,*v)


def trace(world, a, b):
    hit = ue.SystemLibrary.capsule_trace_single_by_profile(
        world, a, b, RADIUS, HALF_HEIGHT, "Pawn", False, [], ue.DrawDebugTrace.NONE, False)
    return hit.to_dict() if hit else None


def label(hit):
    actor = hit["hit_actor"] if hit else None
    return actor.get_actor_label() if actor else "no actor"


def walk(world, name, path, nominal):
    result = {"samples": 0, "sweeps": 0, "step_rechecks": 0, "max_rise_cm": 0.,
              "max_slope_deg": 0., "length_cm": 0., "issue_count": 0, "issues": []}
    supports = set()
    previous = None
    for x,y,z in samples(name,path,nominal):
        result["samples"] += 1
        def issue(reason,hit=None):
            result["issue_count"] += 1
            if len(result["issues"]) < 12:
                result["issues"].append({"at": [round(k,1) for k in (x,y,z)],
                                         "reason": reason, "actor": label(hit)})
        # A short bracket prevents a sky object, a roof or the viaduct above
        # an underpass from being mistaken for the route's walking surface.
        hit = ue.SystemLibrary.line_trace_single_by_profile(
            world, ue.Vector(y,x,z+44), ue.Vector(y,x,z-37),
            "Pawn", False, [], ue.DrawDebugTrace.NONE, False)
        floor = hit.to_dict() if hit else None
        if not floor or not floor["blocking_hit"] or floor["initial_overlap"]:
            issue("no supporting surface", floor)
            previous = None
            continue
        up = min(1.,floor["impact_normal"].z)
        if up < MIN_UP:
            issue(f"unwalkable normal Z={up:.3f}",floor)
            previous = None
            continue
        foot = floor["impact_point"].z
        supports.add(label(floor))
        result["max_slope_deg"] = max(result["max_slope_deg"],math.degrees(math.acos(up)))
        # A radius R sphere tangent to a slope has its centre R / normal.z
        # above the vertical ray hit. Avoid clipping the uphill half of the foot.
        clearance = FLOOR_GAP + RADIUS*(1/up-1)
        centre = ue.Vector(y,x,foot+HALF_HEIGHT+clearance)
        if previous is not None:
            prev, old_foot = previous
            distance = math.hypot(centre.x-prev.x, centre.y-prev.y)
            rise = abs(foot-old_foot)
            result["max_rise_cm"] = max(result["max_rise_cm"],rise)
            result["length_cm"] += math.hypot(distance,rise)
            if rise > max(STEP_UP,distance+1):
                issue(f"abrupt step of {rise:.1f} cm",floor)
            blocked = trace(world,prev,centre)
            result["sweeps"] += 1
            if blocked:
                # Simulate stepping over the ragged asphalt lip. Retain the
                # full standing capsule and never ignore the blocking actor.
                lift = ue.Vector(0,0,STEP_UP)
                low = blocked["initial_overlap"] or (
                    blocked["impact_point"].z <= max(foot,old_foot)+STEP_UP)
                if low:
                    result["step_rechecks"] += 1
                    blocked = trace(world,prev+lift,centre+lift)
                if blocked:
                    issue("capsule obstructed",blocked)
        previous = centre,foot

    for key in ("max_rise_cm","max_slope_deg","length_cm"):
        result[key] = round(result[key],2)
    result["floor_actors"] = sorted(supports)
    result["passed"] = result["sweeps"] > 0 and not result["issue_count"]
    return result


def run():
    report = {"map": MAIN, "engine": ue.SystemLibrary.get_engine_version(),
              "profile": "Pawn", "capsule_radius_cm": RADIUS, "capsule_half_height_cm": HALF_HEIGHT,
              "stride_cm": STRIDE, "step_up_cm": STEP_UP, "frame": "author_xyz",
              "routes": {}, "passed": False}
    try:
        world = ue.EditorLoadingAndSavingUtils.load_map(MAIN)
        if not world:
            raise RuntimeError("Could not load Main")
        paths, nominal = routes()
        failed = []
        for name,path in paths.items():
            result = walk(world,name,path,nominal)
            report["routes"][name] = result
            if not result["passed"]:
                failed.append(name)
                ue.log_warning(f"ASHFARM_EXPEDITION_BLOCKED {name} {result['issues'][:3]}")
        report["sweeps"] = sum(r["sweeps"] for r in report["routes"].values())
        # Include outward traversal. A one-sided triangle may only block one
        # direction. Keep summary counts compact even for a city-wide check.
        doors = doorways()
        totals = report["doorways"] = dict(total=len(doors),passed=0,sweeps=0,issues={})
        for name,route in doors.items():
            result = walk(world,name,route+route[-2::-1],nominal)
            totals["sweeps"] += result["sweeps"]
            if result["passed"]:
                totals["passed"] += 1
            else:
                totals["issues"][name] = result["issues"]
                failed.append(name)
        ue.log(f"ASHFARM_DOORS passed={totals['passed']}/{totals['total']} sweeps={totals['sweeps']}")
        if failed:
            raise RuntimeError("Expedition route failures: " + ", ".join(failed))
        report["passed"] = True
        ue.log(f"ASHFARM_EXPEDITION_PASS routes={len(paths)} sweeps={report['sweeps']}")
    except Exception as error:
        report["error"] = str(error)
        raise
    finally:
        path = os.environ.get("ASHFARM_EXPEDITION_REPORT")
        if path:
            output = Path(path)
            output.parent.mkdir(parents=True,exist_ok=True)
            output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        ue.log("ASHFARM_EXPEDITION_RESULT " + json.dumps(report,ensure_ascii=False))


if __name__ == "__main__":
    run()
