"""Rendered Main PIE. Exercises the real animals, camera buttons and M12 weather."""
from pathlib import Path
import json
import os
import shutil
import traceback
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
harness = (root / "Tools/M07/verify_main.py").read_text(encoding="utf-8-sig")
exec(harness.split("def exercise():")[0])
output = Path(os.environ.get("ASHFARM_FAUNA_OUTPUT", root / "Saved/Fauna"))
output.mkdir(parents=True, exist_ok=True)
report["screenshots"] = []
residents = ["Ram", "Ram", "Jerboa", "Jerboa", "Fox", "Armadillo",
             "Crane", "Crane", "Moth", "Moth", "Maw", "Veil"]
joint_counts = {"Ram": 13, "Jerboa": 12, "Fox": 14, "Armadillo": 9,
                "Crane": 7, "Moth": 7, "Maw": 16, "Veil": 9}


def shot(ui, name):
    yield from frames(8)
    source = root / "Saved/Greyline.png"
    stamp = source.stat().st_mtime_ns if source.exists() else 0
    ui.command("Capture")
    yield from until(lambda: source.exists() and source.stat().st_mtime_ns != stamp, name, 12)
    shutil.copyfile(source, output / (name + ".png"))
    report["screenshots"].append(name + ".png")


def census(world):
    return sorted(actors(world, unreal.BasinAnimal), key=lambda a: a.get_tag_number())


def frontier_views(ui, pc, group):
    # Use the visible tab and its actual Slate button. Observation IDs remain
    # global, even when the field guide only lists a single habitat.
    for tab, index in [("FieldLand", 5), ("FieldAir", 6), ("FieldAir", 8),
                       ("FieldBeasts", 10), ("FieldBeasts", 11)]:
        name = residents[index].lower()
        ui.command("TestClick_Wildlife")
        ui.command("TestClick_" + tab)
        if index == 10:
            yield from shot(ui, "beasts")
        ui.command("TestClick_Observe_%d" % index)
        check(name + " observation", str(ui.get_page()), "Observe")
        yield from shot(ui, name)
        check(name + " camera target", pc.get_view_target() == group[index], True)


def exercise():
    check("Main", editor.get_editor_world().get_path_name(), "/Game/0_/Maps/Main.Main")
    world, pc, hud, mode = yield from start()
    ui = pc.get_editor_property("terminal")
    stock = actors(world, unreal.AshFarmWarehouse)[0].get_inventory()
    money = pc.player_state.get_balance()
    before = stock.get_used_capacity()
    group = census(world)
    check("twelve residents", [str(a.get_species()) for a in group], residents)
    check("resident IDs", [a.get_tag_number() for a in group], list(range(1, 13)))
    for a in group:
        parts = a.get_components_by_class(unreal.StaticMeshComponent)
        check("visible rig %d" % a.get_tag_number(), all(
            p.get_editor_property("static_mesh") is not None for p in parts), True)
        check("joint count %d" % a.get_tag_number(), len(parts), joint_counts[str(a.get_species())])
        check("no blocking %d" % a.get_tag_number(), all(
            p.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION for p in parts), True)
    ground = group[:6]
    ram, young, mouse, second, fox, digger = ground
    cranes, moths = group[6:8], group[8:10]
    maw, veil = group[10:]
    hazard = next(s for s in unreal.ObjectIterator(unreal.FarmDisasterSubsystem) if s.get_outer() == world)
    camera = unreal.GameplayStatics.get_player_camera_manager(world, 0)
    pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
    origin = pawn.get_actor_location()
    start_pos = ram.get_actor_location()
    initial = camera.get_camera_location()
    mode.speed(1)
    ui.command("TestClick_Wildlife")
    check("journal", str(ui.get_page()), "Wildlife")
    ui.command("TestClick_FieldLand")
    yield from shot(ui, "journal")
    ui.command("TestClick_Observe_0")
    check("observation", str(ui.get_page()), "Observe")
    yield from shot(ui, "ram")
    check("lens on ram", (camera.get_camera_location()-ram.get_actor_location()).length() < 640, True)
    ui.command("TestClick_LogSighting")
    ui.command("TestClick_LogSighting")
    check("no duplicate record", ram.get_record_count(), 1)
    first_angle = camera.get_camera_location()
    ui.command("TestClick_ReverseView")
    yield from shot(ui, "ram-reverse")
    check("opposite bank", (first_angle-camera.get_camera_location()).length()>500, True)
    ui.command("TestClick_NextAnimal")
    yield from frames()
    check("next lens", (camera.get_camera_location()-young.get_actor_location()).length() < 510, True)
    ui.command("TestClick_Wildlife")
    yield from frames()
    check("guide restores camera", (camera.get_camera_location()-initial).length() < 100, True)
    ui.command("TestClick_Observe_2")
    yield from shot(ui, "jerboa")
    ui.command("TestClick_ReverseView")
    yield from shot(ui, "jerboa-reverse")
    ui.command("TestClick_Wildlife")
    ui.command("TestClick_Observe_4")
    yield from shot(ui, "fox")
    ui.command("TestClick_ReverseView")
    yield from shot(ui, "fox-reverse")
    ui.command("Close")
    yield from frames()
    check("closed", str(ui.get_page()), "None")
    check("observation light off", any(c.is_visible() for a in group for c in
                                     a.get_components_by_class(unreal.PointLightComponent)), False)
    check("pawn not moved", (pawn.get_actor_location()-origin).length() < 5, True)
    mode.speed(4)
    yield from until(lambda: mouse.get_cache_count() + second.get_cache_count() > 0, "cache seeds", 16)
    check("seeds deposited", any(a.get_cache_count()>0 for a in (mouse,second)), True)
    check("wild patch used", any(a.get_wild_food()<4 for a in (mouse,second)), True)
    yield from until(lambda: str(fox.get_behaviour())=="Trail", "fox tracks movement", 16)
    check("fox follows rodents", str(fox.get_behaviour()), "Trail")
    yield from until(lambda: (ram.get_actor_location()-start_pos).length() > 25, "walking", 12)
    check("ram walks", (ram.get_actor_location()-start_pos).length() > 25, True)
    mode.speed(1)
    yield from frontier_views(ui, pc, group)
    ui.command("Close")
    yield from frames()
    check("frontier views released", pc.get_view_target() == pawn, True)
    check("frontier observation light off", any(c.is_visible() for a in group for c in
          a.get_components_by_class(unreal.PointLightComponent)), False)
    mode.speed(0)
    paused = [a.get_actor_location() for a in group]
    yield from frames(10)
    check("paused motion", all((a.get_actor_location()-b).length()<.1 for a,b in zip(group,paused)), True)
    mode.speed(4)
    report["weather"] = {}
    for wave, rest in [("AcidRain","Cover"),("Sandstorm","Hunker"),("Radiation","Shelter")]:
        check("trigger "+wave, hazard.trigger(wave,120), True)
        yield from until(lambda: all(str(a.get_behaviour()) == rest for a in ground), wave+" shelter", 14)
        check("at refuge "+wave, all(a.at_refuge() for a in ground), True)
        check("armadillo shelter "+wave, str(digger.get_behaviour()), rest)
        surge = wave == "Radiation"
        # A passing Veil can scatter moths even during radiation and force a
        # crane to break formation despite rain. Preserve the actual actions.
        report["weather"][wave] = [str(a.get_behaviour()) for a in group]
        crane_states = ("BreakAway",) if surge else ("Windward", "BreakAway")
        moth_states = ("Bloom", "Scatter") if surge else ("Fold",)
        check("cranes "+wave, all(str(a.get_behaviour()) in crane_states for a in cranes), True)
        check("moths "+wave, all(str(a.get_behaviour()) in moth_states for a in moths), True)
        check("maw "+wave, str(maw.get_behaviour()) in (("Enraged",) if surge else ("Withdraw", "Burrow")), True)
        check("veil "+wave, str(veil.get_behaviour()) in (("Resonate", "Swoop", "Soar") if surge else ("Ascend",)), True)
        if wave=="Sandstorm":
            yield from frames(14)
            ui.command("TestClick_Wildlife")
            ui.command("TestClick_FieldLand")
            ui.command("TestClick_Observe_2")
            yield from shot(ui, "sandstorm")
            ui.command("Close")
        hazard.end_disaster()
        yield from frames()
        check("hazard cleared "+wave, all(str(a.get_behaviour())!=rest for a in ground), True)
        check("maw patrol restored "+wave, str(maw.get_behaviour()), "Patrol")
    check("wild food isolated", stock.get_used_capacity(), before)
    check("cash isolated", pc.player_state.get_balance(), money)
    yield from stop()

    world, pc, hud, mode = yield from start()
    group = census(world)
    check("no duplicate residents", [str(a.get_species()) for a in group], residents)
    check("clean records", sum(a.get_record_count() for a in group), 0)
    check("clean seed caches", sum(a.get_cache_count() for a in group), 0)
    mode.speed(1)
    ram, other = group[:2]
    pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
    spot = ram.get_actor_location()
    unreal.SystemLibrary.execute_console_command(world, "FarmExplore", pc)
    pawn.set_actor_location(spot + unreal.Vector(0,125,100), False, True)
    yield from until(lambda: all(str(a.get_behaviour()) in ("Flee","Watch") for a in (ram,other)),
                     "group alarm", 5)
    check("herd responds", [str(a.get_behaviour()) for a in group[:2]], ["Flee","Flee"])
    maw = group[10]
    ahead = maw.get_actor_forward_vector()
    pawn.set_actor_location(maw.get_actor_location() + unreal.Vector(650*ahead.x, 650*ahead.y, 140), False, True)
    yield from until(lambda: str(maw.get_behaviour()) == "Challenge", "maw warns visitor", 5)
    check("maw signals before rush", str(maw.get_behaviour()), "Challenge")
    ui = pc.get_editor_property("terminal")
    # The exploration strip refreshes on the next in-game minute.
    after_refresh = unreal.GameplayStatics.get_time_seconds(world) + .55
    yield from until(lambda: unreal.GameplayStatics.get_time_seconds(world) >= after_refresh,
                     "warning on HUD", 4)
    yield from shot(ui, "warning")
    yield from until(lambda: str(maw.get_behaviour()) in ("Rush", "Bellow"), "maw commits", 6)
    check("maw responds after warning", str(maw.get_behaviour()) in ("Rush", "Bellow"), True)
    yield from until(lambda: str(maw.get_behaviour()) == "Bellow", "roar", 5)
    check("maw roar", str(maw.get_behaviour()), "Bellow")
    yield from until(lambda: str(maw.get_behaviour()) == "Recover", "cooldown", 5)
    check("maw recovery", str(maw.get_behaviour()), "Recover")
    veil = group[11]
    # Its circuit crosses the southern trail. The player may already have
    # triggered the first pass while checking the ground creature.
    report["veil_after_maw"] = str(veil.get_behaviour())
    pawn.set_actor_location(origin, False, True)
    mode.speed(4)
    yield from until(lambda: str(veil.get_behaviour())=="Orbit", "clear previous pass", 14)
    mode.speed(1)
    here = veil.get_actor_location()
    pawn.set_actor_location(unreal.Vector(here.x,here.y,350), False, True)
    yield from until(lambda: str(veil.get_behaviour())=="Resonate", "overhead warning", 5)
    check("veil overhead alert", str(veil.get_behaviour()), "Resonate")
    height = veil.get_actor_location().z
    yield from until(lambda: str(veil.get_behaviour())=="Swoop" and veil.get_actor_location().z<height-250,
                     "veil loses altitude", 7)
    check("veil swoop", str(veil.get_behaviour()), "Swoop")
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
    (output / "main-pie.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    unreal.log("AshFarm Fauna Main PIE " + report["result"])
    if os.environ.get("ASHFARM_FAUNA_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()


if level.is_in_play_in_editor():
    raise RuntimeError("Stop PIE before running wildlife verification")
flow = exercise()
handle = unreal.register_slate_post_tick_callback(tick)
