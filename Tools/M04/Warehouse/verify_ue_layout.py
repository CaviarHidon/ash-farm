"""Read-only UE check of Main. Launch the full editor using -ExecutePythonScript=<this file>.

The full editor registers the template floor's static-mesh physics. Set ASHFARM_UE_LAYOUT_REPORT
to save the result, or ASHFARM_LAYOUT_ROUTES to supply an existing verify_layout.py route JSON.
"""

import json
import math
import os
import sys
import tempfile
from pathlib import Path

import unreal as ue


MAIN = "/Game/0_/Maps/Main"
STATION = "M04_Greyline_Warehouse"
EXTENSION = "M04_Greyline_ServiceGround"
RADIUS, HALF_HEIGHT = 42.0, 96.0
# A character normally rides slightly above its floor; UCX ramp steps are 2 cm high.
FLOOR_GAP = 2.4
STEP = 20.0


def planned_routes():
    route_file = os.environ.get("ASHFARM_LAYOUT_ROUTES")
    if route_file:
        data = json.loads(Path(route_file).read_text(encoding="utf-8-sig"))
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import verify_layout

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "walks.json"
            verify_layout.check_layout(path)
            data = json.loads(path.read_text(encoding="utf-8"))
    if (data["units"], data["frame"], data["z_reference"], data["radius_cm"], data["half_height_cm"]) != (
            "cm", "author_xyz", "feet", RADIUS, HALF_HEIGHT):
        raise ValueError("Unexpected authored route units, frame or capsule")
    return data["routes"]


def hit_name(hit):
    actor, component = hit["hit_actor"], hit["hit_component"]
    return (actor.get_actor_label() if actor else "?") + "/" + (component.get_name() if component else "?")


def pawn_line(world, start, end, ignore=()):
    hit = ue.SystemLibrary.line_trace_single_by_profile(
        world, start, end, "Pawn", False, list(ignore), ue.DrawDebugTrace.NONE, False)
    return hit.to_dict() if hit else None


def floor_at(world, point):
    hit = pawn_line(world, point + ue.Vector(0, 0, 25), point - ue.Vector(0, 0, 35))
    if not hit or not hit["blocking_hit"] or hit["initial_overlap"] or hit["impact_normal"].z < 0.70:
        raise ValueError(f"No walkable ground at ({point.x:.0f},{point.y:.0f},{point.z:.0f}): "
                         + (hit_name(hit) if hit else "no hit"))
    return hit


def walk(world, points):
    """Use the map's blocking surface at every sample, then sweep the standing capsule."""
    support_actors = set()
    previous_center = None
    sweeps = 0
    for i in range(1, len(points)):
        a, b = points[i - 1:i + 1]
        samples = max(1, math.ceil(math.hypot(b.x - a.x, b.y - a.y) / STEP))
        for j in range(0 if i == 1 else 1, samples + 1):
            point = a + (b - a) * (j / samples)
            ground = floor_at(world, point)
            support_actors.add(ground["hit_actor"].get_actor_label())
            center = ue.Vector(point.x, point.y, ground["impact_point"].z + HALF_HEIGHT + FLOOR_GAP)
            if previous_center is not None:
                if abs(center.z - previous_center.z) > 5.1:
                    raise ValueError(f"Floor step {abs(center.z - previous_center.z):.1f} cm at ({point.x:.0f},{point.y:.0f})")
                hit = ue.SystemLibrary.capsule_trace_single_by_profile(
                    world, previous_center, center, RADIUS, HALF_HEIGHT, "Pawn",
                    False, [], ue.DrawDebugTrace.NONE, False)
                if hit:
                    info = hit.to_dict()
                    raise ValueError(f"Capsule blocked by {hit_name(info)} at ({point.x:.0f},{point.y:.0f},{point.z:.0f}), "
                                     f"initial overlap={info['initial_overlap']}")
                sweeps += 1
            previous_center = center
    return {"sweeps": sweeps, "floor_actors": sorted(support_actors)}


def original_approach(world, floor, target):
    """Choose a supported point on the original farm floor and walk directly to a ramp toe."""
    center, extent = floor.get_actor_bounds(True)
    candidates = []
    for fx in (-0.85, -0.55, -0.25, 0, 0.25, 0.55, 0.85):
        for fy in (-0.85, -0.55, -0.25, 0, 0.25, 0.55, 0.85):
            point = ue.Vector(center.x + fx * extent.x, center.y + fy * extent.y, center.z + extent.z)
            distance = math.hypot(target.x - point.x, target.y - point.y)
            if distance > 2 * RADIUS:
                candidates.append((distance, point))
    reasons = []
    for _, point in sorted(candidates, key=lambda item: item[0]):
        try:
            if floor_at(world, point)["hit_actor"] != floor:
                continue
            result = walk(world, [point, target])
            result["world_start"] = [point.x, point.y, point.z]
            return result
        except ValueError as error:
            reasons.append(str(error))
    raise ValueError("No clear approach from original Floor_0 to the ramp toe: " + "; ".join(reasons[:3]))


def scale_support(world, to_world, station, floor, extension):
    # Centre of the six plate deck (455..745, -1085..-766). Test actual registered
    # collision both with and without the template floor, and sample that floor alone.
    x, y = 600, -925.5
    start, end = to_world((x, y, 40)), to_world((x, y, -65))
    surfaces = {}
    for name, expected, ignore in (("combined", station, []),
                                   ("station_only", station, [floor, extension]),
                                   ("original_floor_only", floor, [station, extension])):
        hit = pawn_line(world, start, end, ignore)
        if not hit or not hit["blocking_hit"] or hit["hit_actor"] != expected or hit["impact_normal"].z < 0.70:
            raise ValueError(f"Scale centre {name}: expected {expected.get_actor_label()}, got "
                             + (hit_name(hit) if hit else "no ground"))
        surfaces[name] = {"component": hit_name(hit), "world_z_cm": hit["impact_point"].z}
    height = surfaces["combined"]["world_z_cm"]
    separation = height - surfaces["original_floor_only"]["world_z_cm"]
    if abs(height - surfaces["station_only"]["world_z_cm"]) > 0.1 or separation <= 0.5:
        raise ValueError(f"Scale deck fails physical separation from the original floor ({separation:.2f} cm)")
    return {"author_xy": [x, y], "surfaces": surfaces, "above_original_cm": separation}


def verify(report):
    world = ue.EditorLoadingAndSavingUtils.load_map(MAIN)
    if not world:
        raise RuntimeError(f"Unable to load {MAIN}")
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors()
    stations = [a for a in actors if isinstance(a, ue.AshFarmWarehouse)]
    if len(stations) != 1 or stations[0].get_actor_label() != STATION:
        raise RuntimeError(f"Expected one placed {STATION}, found {len(stations)}")
    station = stations[0]
    original_floor = next((a for a in actors if a.get_name() == "Floor_0"), None)
    extension = next((a for a in actors if a.get_actor_label() == EXTENSION), None)
    if not original_floor or not extension:
        raise RuntimeError("Missing Main's original farm floor or the dock extension")
    if [a for a in actors if a.actor_has_tag("FarmGround")] != [original_floor]:
        raise RuntimeError("Only the original farm floor should be buildable")
    if not any(a.get_actor_label() == "FarmNavBounds_M05" for a in actors):
        raise RuntimeError("Missing M05 navigation bounds")
    if not station.get_component_by_class(ue.FarmHighlightComponent):
        raise RuntimeError("Station is missing the shared selection component")
    counts = {kind.__name__: sum(isinstance(a, kind) for a in actors)
              for kind in (ue.PlantBed, ue.HandPump, ue.M03HarvestReceiver, ue.PlayerStart)}
    if tuple(counts.values()) != (6, 1, 1, 1):
        raise RuntimeError(f"Unexpected Main actor counts: {counts}")
    report["farm"] = dict(counts, warehouse=station.get_class().get_name(),
                          buildable_ground=original_floor.get_name(), navigation="FarmNavBounds_M05")
    # Regression for the M07 camera: the old post and scale crossed bed 0.
    # Check real visual bounds, including modules which have no collision of their own.
    report["clearance_cm"] = {}
    for name in ("Canopy","Apron","Pallets","Shell"):
        part, = station.get_components_by_tag(ue.StaticMeshComponent, name)
        c,e,_ = ue.SystemLibrary.get_component_bounds(part)
        gaps = []
        for other in actors:
            if isinstance(other,(ue.HandPump,ue.PlantBed)):
                p,h = other.get_actor_bounds(False)
                gaps.append(max(abs(c.x-p.x)-e.x-h.x,abs(c.y-p.y)-e.y-h.y))
        report["clearance_cm"][name] = round(min(gaps),1)
        if min(gaps)<2*RADIUS:
            raise RuntimeError(f"Insufficient separation between {name} and the existing farm: {min(gaps):.1f} cm")
    scenery = {a.get_actor_label():a for a in actors if a.get_actor_label().startswith("Greyline_")}
    if "Greyline_Basin" not in scenery:
        raise RuntimeError("Missing wasteland terrain")
    for x,y in [(-1570,0),(2860,0),(0,-3030),(35,2990)]:
        hit = pawn_line(world,ue.Vector(x,y,365),ue.Vector(x,y,-500),
                        [a for name,a in scenery.items() if name!="Greyline_Basin"])
        if not hit or hit["hit_actor"]!=scenery["Greyline_Basin"]:
            raise RuntimeError(f"Missing ground outside former platform at ({x},{y})")
    report["terrain"] = sorted(scenery)
    transform = station.get_actor_transform()

    def to_world(xyz):
        x, y, z = xyz
        return transform.transform_location(ue.Vector(x, -y, z))

    # Validate the saved level, not just the transient actors in the import session.
    manifest = Path(__file__).resolve().parents[3] / "ArtSource/Greyline/Export/station.json"
    lights = json.loads(manifest.read_text(encoding="utf-8-sig"))["lights"]
    fixtures = [a for a in actors if isinstance(a, ue.RectLight)
                and a.get_actor_label().startswith("GL_Interior_")]
    if len(fixtures) != len(lights):
        raise RuntimeError("Unexpected number of warehouse lights")
    report["interior_lights"] = {}
    for spec in lights:
        name = spec["name"]
        lamp, = [a for a in fixtures if a.get_actor_label() == "GL_Interior_" + name]
        comp = lamp.get_component_by_class(ue.RectLightComponent)
        if (lamp.get_attach_parent_actor() != station or
                (lamp.get_actor_location() - to_world(spec["loc"])).length() > .1 or
                abs(comp.get_editor_property("intensity") - spec["lumens"]) > .1 or
                not comp.get_editor_property("cast_shadows")):
            raise RuntimeError("Invalid fixture or attachment for " + name)
        report["interior_lights"][name] = comp.get_editor_property("intensity")

    # Positive controls: a clear path is meaningless when the commandlet hasn't initialized
    # physics or the warehouse blockers were not rebuilt after loading the saved map.
    wall = pawn_line(world, to_world((825, -45, 109)), to_world((945, -45, 109)))
    if not wall or wall["hit_actor"] != station:
        raise RuntimeError("Pawn collision control missed the warehouse's solid side wall")
    station_ground = pawn_line(world, to_world((0, -20, 24)), to_world((0, -20, -40)),
                               [original_floor, extension])
    if not station_ground or station_ground["hit_actor"] != station or station_ground["impact_normal"].z < 0.70:
        raise RuntimeError("The station floor does not support the capsule with the underlying farm floor excluded")
    report["controls"] = {"wall": hit_name(wall), "station_floor": hit_name(station_ground)}
    routes = planned_routes()
    try:
        report["scale_center"] = scale_support(world, to_world, station, original_floor, extension)
    except ValueError as error:
        report["errors"].append(str(error))
    for route in routes:
        name = route["from"] + " -> " + route["to"]
        try:
            result = walk(world, [to_world(p) for p in route["points"]])
            report["routes"][name] = result
        except ValueError as error:
            report["errors"].append(f"{name}: {error}")
    # Enter both ramps at grade. The personnel spur joins the raised door apron at -787;
    # a diagonal path onto its steep side doesn't represent the signed entrance.
    connections = {"PersonnelApron": [(-624.5, -953, -16), (-624.5, -787, -5)],
                   "ReceivingApron": [(600, -1200, -16)]}
    report["original_floor_approaches"] = {}
    for destination, approach in connections.items():
        route = next(r for r in routes if r["from"] == destination)
        follow = [to_world(p) for p in [*approach, route["points"][0]]]
        try:
            result = original_approach(world, original_floor, follow[0])
            ramp = walk(world, follow)
            result["sweeps"] += ramp["sweeps"]
            result["floor_actors"] = sorted(set(result["floor_actors"]) | set(ramp["floor_actors"]))
            result["world_toe"] = [follow[0].x, follow[0].y, follow[0].z]
            report["original_floor_approaches"][destination] = result
        except ValueError as error:
            report["errors"].append(f"Original Floor_0 -> {destination}: {error}")
    if report["errors"]:
        raise RuntimeError(" / ".join(report["errors"]))


def run():
    report = {"map": MAIN, "engine": ue.SystemLibrary.get_engine_version(), "profile": "Pawn",
              "capsule_radius_cm": RADIUS, "capsule_half_height_cm": HALF_HEIGHT, "floor_gap_cm": FLOOR_GAP,
              "routes": {}, "errors": []}
    try:
        verify(report)
        report["passed"] = True
        ue.log(f"ASHFARM_UE_LAYOUT_PASS routes={len(report['routes'])}, both original-floor approaches, and scale elevation")
    except Exception as error:
        report["passed"] = False
        if not report["errors"]:
            report["errors"].append(str(error))
        raise
    finally:
        path = os.environ.get("ASHFARM_UE_LAYOUT_REPORT")
        if path:
            Path(path).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        ue.log("ASHFARM_UE_LAYOUT_RESULT " + json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    run()
