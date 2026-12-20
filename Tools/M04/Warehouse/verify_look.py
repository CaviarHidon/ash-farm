"""Capture Main in a rendered editor with PIE stopped. Never saves level changes.

Run from the UE Python console. Set ASHFARM_LOOK_QUIT=1 only in a dedicated
editor. Screenshots and the check report go to Saved/Look.
"""
from pathlib import Path
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
harness = (root / "Tools/M07/verify_main.py").read_text(encoding="utf-8-sig")
exec(harness.split("def exercise():")[0])
output = root / "Saved/Look"
report["screenshots"] = []
report["lighting"] = {}


def exercise():
    check("Main loaded", editor.get_editor_world().get_path_name(), "/Game/0_/Maps/Main.Main")
    output.mkdir(parents=True, exist_ok=True)
    world, pc, _, mode = yield from start()
    state = unreal.GameplayStatics.get_game_state(world)
    ui = pc.get_editor_property("terminal")
    mode.speed(1)
    fog_actor, = [a for a in actors(world, unreal.ExponentialHeightFog) if a.actor_has_tag("GreylineDust")]
    fog = fog_actor.root_component
    check("six beds", len(actors(world, unreal.PlantBed)), 6)
    manifest = root / "ArtSource/Greyline/Architecture/architecture.json"
    groups = json.loads(manifest.read_text(encoding="utf-8"))["groups"]
    tiles = [a.static_mesh_component for a in actors(world, unreal.StaticMeshActor)
             if a.actor_has_tag("GreylineArchitecture")]
    check("detail tile count", len(tiles), len(groups))
    check("detail meshes match exported tiles",
          sorted(c.static_mesh.get_name() for c in tiles) == sorted("SM_"+g["name"] for g in groups), True)
    triangle_counts = {c.static_mesh.get_name(): c.static_mesh.get_num_triangles(0) for c in tiles}
    report["architecture"] = {"exported_triangles": sum(g["triangles"] for g in groups),
                              "render_triangles": sum(triangle_counts.values()),
                              "lod0_by_mesh": dict(sorted(triangle_counts.items()))}
    check("detail meshes have render data", all(n > 0 for n in triangle_counts.values()), True)
    check("detail tiles do not block movement", all(
        c.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION for c in tiles), True)
    check("detail tiles have bounded draw distance", all(
        0 < c.get_editor_property("ld_max_draw_distance") <= 32500 for c in tiles), True)
    check("detail tiles do not cast shadows", any(c.get_editor_property("cast_shadow") for c in tiles), False)
    basin_path = root/"ArtSource/Greyline/Basin/basin.json"
    rooms = {"SM_"+g["name"]: g for g in json.loads(basin_path.read_text(encoding="utf8"))["groups"]
             if g["name"].startswith("NY_Room_")}
    fitted = [a.static_mesh_component for a in actors(world,unreal.StaticMeshActor)
              if a.actor_has_tag("GreylineRoomTile")]
    check("interior tiles and inventory agree",
          bool(rooms) and sorted(c.static_mesh.get_name() for c in fitted)==sorted(rooms),True)
    check("interiors retain collision",all(c.get_collision_enabled()!=unreal.CollisionEnabled.NO_COLLISION
          for c in fitted),True)
    check("interior draw distances",all(
          c.get_editor_property("ld_max_draw_distance")==rooms[c.static_mesh.get_name()]["cull_cm"]
          and not c.get_editor_property("cast_shadow") for c in fitted),True)
    report["interiors"] = dict(tiles=len(fitted),
                               triangles=sum(c.static_mesh.get_num_triangles(0) for c in fitted))
    check("real seconds per day at 1x", mode.get_editor_property("day_seconds"), 3600.0)
    lights = {a.root_component.get_editor_property("atmosphere_sun_light_index"): a.root_component
              for a in actors(world, unreal.DirectionalLight)}
    sun, moon = lights[0], lights[1]
    for light in [sun, moon]:
        check("moving shadows", light.get_editor_property("cast_dynamic_shadows"), True)

    def sample(light):
        rot = light.get_world_rotation()
        return dict(elevation=-rot.pitch, yaw=rot.yaw, intensity=light.get_editor_property("intensity"))

    def shot(name, hud=False):
        yield from frames(32)  # Let temporal history and the skylight capture settle.
        target = output / (name + ".png")
        if hud:
            ui.command("Capture")
            (root / "Saved/Greyline.png").replace(target)
        else:
            prefix = "look-" + str(time.time_ns())
            path = output / (prefix + ".png")
            unreal.SystemLibrary.execute_console_command(world, f'shot filename="{path.as_posix()}"', pc)
            yield from until(lambda: any(p.stat().st_size > 0 for p in output.glob(prefix + "*.png")),
                             "capture " + name, 10)
            next(output.glob(prefix + "*.png")).replace(target)
        report["screenshots"].append(name + ".png")
        report["lighting"][name] = dict(minute=state.get_editor_property("minute"),
                                         sun=sample(sun), moon=sample(moon))
        unreal.log("ASHFARM_LOOK_SHOT " + name)

    def advance(minute):
        state.set_editor_property("minute", minute)
        yield from until(lambda: state.get_editor_property("minute") > minute, "season lighting")

    def minute():
        return state.get_editor_property("minute")

    yield from until(lambda: minute() >= 361, "opening camera settles")
    # Streaming can finish partway through the minute. Measure two full
    # minutes from an observed transition, even on a slow first PIE launch.
    settled_minute = minute()
    yield from until(lambda: minute() > settled_minute, "next minute boundary")
    start_minute, start_seconds = minute(), unreal.GameplayStatics.get_time_seconds(world)
    first_yaw = sample(sun)["yaw"]
    yield from until(lambda: sample(sun)["yaw"] != first_yaw, "sub-minute sun motion", 4)
    check("shadows move between minutes", minute(), start_minute)
    yield from until(lambda: minute() >= start_minute + 2, "clock advances two minutes")
    elapsed = unreal.GameplayStatics.get_time_seconds(world) - start_seconds
    report["two_minutes_seconds"] = elapsed
    check("two minutes take five seconds", abs(elapsed - 5) < .35, True)
    mode.speed(0)
    paused = sample(sun)
    yield from frames(6)
    check("pause freezes light", sample(sun), paused)
    mode.speed(1)
    yield from shot("Farm", hud=True)
    pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
    origin = pawn.get_actor_location()
    boom = pawn.get_component_by_class(unreal.SpringArmComponent)
    yield from input_action(pc, "FarmExploreView")
    check("shoulder view", boom.get_editor_property("target_arm_length"), 325.0)
    yield from shot("Walk", hud=True)
    yield from input_action(pc, "FarmFirstPersonView")
    check("first person", pc.is_first_person(), True)
    movement = pawn.get_component_by_class(unreal.CharacterMovementComponent)
    movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING)

    def view(eye, aim):
        # World coordinates in UE cm. First-person target offset is 68 cm.
        p = unreal.Vector(*eye)
        pawn.set_actor_location(p - unreal.Vector(0, 0, 68), False, True)
        boom.set_world_rotation(unreal.MathLibrary.find_look_at_rotation(p, unreal.Vector(*aim)), False, True)

    import sys
    sys.path.insert(0, str(root / "Tools/M04/Warehouse"))
    try:
        import ny_plan
        from ny_views import EXTERIORS, INTERIORS, RESIDENTIAL
        if os.environ.get("ASHFARM_TRADE_VIEWS")=="1":
            import ny_trade_tour
            trade_views = ny_trade_tour.views()
        else:
            trade_views = {}
    finally:
        sys.path.pop(0)

    def south(p):
        x,y,z = ny_plan.basin_world(p[1],p[0],p[2])
        return y,x,z

    def city(name, eye, aim):
        def point(p):
            x,y,z = ny_plan.world(*p)
            return y,x,z
        view(point(eye),point(aim))
        yield from shot(name)

    bridge = ((466,121,3.1), (310,118,24))
    yield from city("CityDawn", *bridge)
    yield from city("FarmDawn", (655,-434,39), (619,-375,4))
    yield from city("CitySunrise", (535,-83,126), (178,247,36))
    basin = ((-4050, -720, 868), (4800, -1800, 1660))
    view(*basin)
    yield from shot("Dawn")
    dawn = sample(sun)
    view(south((2350,-3280,1160)),south((-5900,-6140,1400)))
    yield from shot("Dunes")
    view(*basin)
    yield from advance(720)
    yield from shot("Basin")
    midday = sample(sun)
    check("shorter shadows at noon", midday["elevation"] > dawn["elevation"] + 30, True)
    check("brighter at noon", midday["intensity"] > dawn["intensity"], True)
    for name,(eye,aim) in RESIDENTIAL.items():
        yield from city(name,eye,aim)
    for name,(eye,aim) in INTERIORS.items():
        yield from city(name,eye,aim)
    for name,(eye,aim) in trade_views.items():
        yield from city(name,eye,aim)
    if os.environ.get("ASHFARM_FACADES")=="1":
        for name,(eye,aim) in EXTERIORS.items():
            yield from city(name,eye,aim)
        import runpy
        views = runpy.run_path(str(root / "Tools/Farmstead/facade_views.py"))["VIEWS"]
        for name, (eye, aim) in views.items():
            view(eye,aim)
            yield from shot("Farm"+name)
    view(south((4890,-7660,390)),south((5490,-7660,345)))
    yield from shot("GrainRefuge")
    for name, eye, aim in [
        ("Gate", (1160, 440, 179), (9650, 0, 2360)),
        ("Court", (-300, -1100, 184), (1460, -1090, 240)),
        ("Living", (1360, 1555, 178), (1875, 1364, 144)),
        ("Approach", (14500, -16200, 1357), (19000, -16200, 2010)),
        ("Forecourt", (-3520, 146, 530), (3400, -1340, 1710)),
    ]:
        if name in ("Gate","Approach"):
            eye,aim = south(eye),south(aim)
        view(eye, aim)
        yield from shot(name)

    # Keep the arrival road, dry valley, each borough and station access in frame.
    for name,eye,aim in [
        ("City", (535,-83,126), (178,247,36)),
        ("CityPlan", (508,580,1740), (720,580,0)),
        ("CityBridge", *bridge),
        ("CityEmpire", (152,428,148), (216,500,134)),
        ("CityChrysler", (363,567,117), (312,620,123)),
        ("CityTrade", (-88,57,103), (72,140,97)),
        ("CityFlatiron", (241,357,28), (264,374,38)),
        ("CityTowers", (372,389,175), (225,532,96)),
        ("CityArch", (403,121,13), (366,117,18)),
        ("CityPavement", (722,-516,2.1), (718,-493,.45)),
        ("CityScars", (511,119,3.2), (484,120,-1)),
        ("CityMidtown", (-105,439,174), (236,702,53)),
        ("CityPark", (192,668,160), (215,969,15)),
        ("CityTheatre", (158,635,2.3), (170,658,10)),
        ("CityTimes", (86,635,2.1), (69,650,13)),
        ("CityMetro", (674.7,-550,14.04), (672.5,-530,13.68)),
        ("CityStreet", (672,-583,2.1), (672,-480,8.6)),
        ("CityHomes", (508,118,1.76), (494,142,9.3)),
        ("CityJFK", (1140,-38,88), (1308,65,0)),
        ("CityBronx", (393,1253,99), (556,1407,4)),
        ("FarmBlock", (601,-431,38), (623,-376,3)),
        ("FarmFields", (663,-482,62), (622,-421,1)),
        ("FarmPlatform", (669,-339,15), (615,-381,3)),
        ("FarmCourt", (646,-417,19), (612,-373,4)),
        ("FarmStreet", (631,-317,2.5), (629,-380,3.2)),
        ("CityDryValley", (113,-179,91), (166,98,47)),
        ("CityTunnel", (319,80,-4.28), (395,80,-5.5)),
        ("CityGorge", (413,23,22), (377,174,4)),
        ("CityAvenue", (138,466,8.9), (144,583,28)),
    ]:
        yield from city(name,eye,aim)
    view(*basin)
    yield from frames(15)
    disaster = next(s for s in unreal.ObjectIterator(unreal.FarmDisasterSubsystem) if s.get_outer() == world)
    noon = fog.get_editor_property("fog_density")
    # UE's Python struct wrappers reference live component data. Snapshot the
    # channels by value before changing the weather or advancing the clock.
    def dust_rgb():
        color = fog.get_editor_property("fog_inscattering_luminance")
        return [color.r, color.g, color.b]

    sunlit = dust_rgb()
    check("storm triggered", disaster.trigger("Sandstorm", 120), True)
    check("storm density", fog.get_editor_property("fog_density"), 5 * noon)
    check("storm tint", dust_rgb() != sunlit, True)
    yield from shot("Storm", hud=True)
    yield from city("CityStorm", *bridge)
    yield from city("CityDust", (722,-516,2.1), (718,-493,.45))
    view(*basin)
    disaster.end_disaster()
    check("density restored", fog.get_editor_property("fog_density"), noon)
    check("colour restored", dust_rgb(), sunlit)
    yield from advance(1080)
    yield from city("CityDusk", *bridge)
    yield from city("CityEmpireDusk", (152,428,148), (216,500,134))
    yield from city("CitySunset", (535,-83,126), (178,247,36))
    yield from city("NorthSunset", *RESIDENTIAL["NorthCorner"])
    view(*basin)
    yield from shot("Dusk")
    dusk = sample(sun)
    check("long evening shadows", dusk["elevation"] < midday["elevation"] - 30, True)
    check("opposite morning and evening shadows", math.cos(math.radians(dusk["yaw"] - dawn["yaw"])) < -.8, True)
    yield from advance(1140)
    check("twilight overlap", min(sample(sun)["intensity"], sample(moon)["intensity"]) > 0, True)
    yield from shot("Twilight")
    yield from advance(1280)
    check("night fog dims", max(dust_rgb()) < min(sunlit), True)
    check("sun below horizon", sample(sun)["intensity"], 0.0)
    check("moon lights the basin", sample(moon)["intensity"] > 0, True)
    yield from shot("Night")
    yield from city("CityNight", *bridge)
    yield from city("CityRuinNight", *RESIDENTIAL["CityRuin"])
    yield from city("CityLaneNight", *RESIDENTIAL["CityBendStreet"])
    yield from city("CityHallNight", *INTERIORS["CityEmpireHall"])
    yield from city("CityShopNight", *INTERIORS["CityShopRow"])
    yield from city("NorthNight", *RESIDENTIAL["NorthStreet"])
    yield from city("CityHomeNight", *INTERIORS["CityDorm"])
    if os.environ.get("ASHFARM_FACADES")=="1":
        yield from city("CityBallNight", *EXTERIORS["CityTimesBall"])
        yield from city("CityStationNight", *EXTERIORS["CityGrandCentral"])
    yield from city("CityNeon", (69,636,1.9), (72,650,7.1))
    if os.environ.get("ASHFARM_CITY_CAPTURE")=="1":
        # Same camera and exposure throughout. Keep a timestamp for every
        # captured frame so the clip preserves the rendered rhythm.
        directory = output/"CityPower"
        directory.mkdir(exist_ok=True,parents=True)
        stamp = str(time.time_ns())
        timeline=[]
        clip_start=unreal.GameplayStatics.get_time_seconds(world)
        while len(timeline)<180:
            now=unreal.GameplayStatics.get_time_seconds(world)-clip_start
            if now>9:
                break
            if timeline and now-timeline[-1]["time"]<.057:
                yield
                continue
            path=directory/(stamp+"-"+str(len(timeline)).zfill(4)+".png")
            unreal.SystemLibrary.execute_console_command(world,f'shot filename="{path.as_posix()}"',pc)
            yield from until(lambda: any(f.stat().st_size>0 for f in directory.glob(path.stem+"*.png")),
                             "city clip frame",8)
            frame=next(directory.glob(path.stem+"*.png"))
            timeline.append(dict(file=frame.name,time=round(now,5)))
        (directory/"timing.json").write_text(json.dumps(timeline,indent=2),encoding="utf8")
    night = sample(moon)
    eye = unreal.Vector(*south((2350,-3280,1160)))
    aim = eye - moon.get_forward_vector() * 10000 + unreal.Vector(1650, 0, -3000)
    view(eye.to_tuple(), aim.to_tuple())
    yield from shot("Moon")
    view((-300, -1100, 184), (1460, -1090, 240))
    yield from shot("NightCourt")
    pawn.set_actor_location(origin, False, True)
    movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
    yield from input_action(pc, "FarmFirstPersonView")
    yield from input_action(pc, "FarmExploreView")
    ui.command("TestClick_Rate2")
    check("terminal selects 2x", mode.get_rate(), 2)
    yield from shot("NightFarm", hud=True)
    yield from advance(1438)
    check("moving moon", abs(sample(moon)["yaw"] - night["yaw"]) > 15, True)
    check("storm before midnight", disaster.trigger("Sandstorm", 2), True)
    mode.speed(4)
    yield from until(lambda: state.get_editor_property("day") == 2 and minute() >= 2, "second day")
    check("overnight storm expires", str(disaster.get_active_type()), "None")
    check("night density restored", fog.get_editor_property("fog_density"), noon)
    check("night colour restored", max(dust_rgb()) < min(sunlit), True)
    check("moon still up after midnight", sample(moon)["elevation"] > 30, True)
    yield from stop()


def tick(_dt):
    if flow.gi_running:
        return
    try:
        next(flow)
        return
    except StopIteration:
        report["result"] = "PASS"
    except Exception:
        report.update(result="FAIL", error=traceback.format_exc())
        unreal.log_error(report["error"])
        if level.is_in_play_in_editor():
            level.editor_request_end_play()
    unreal.unregister_slate_post_tick_callback(handle)
    output.mkdir(parents=True, exist_ok=True)
    (output / "main-pie.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    unreal.log("ASHFARM_LOOK " + report["result"])
    if os.environ.get("ASHFARM_LOOK_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()


if level.is_in_play_in_editor():
    raise RuntimeError("Stop PIE before checking the environment")
flow = exercise()
handle = unreal.register_slate_post_tick_callback(tick)
