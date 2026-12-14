"""Rendered Main PIE. Exercise all eight families, observation controls and M12 weather."""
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
# Species -> habitat tab, adults (leader first), young. Tags are one-based.
clans = {
    "Ram": ("FieldLand", (1, 2), (13, 14)),
    "Jerboa": ("FieldLand", (3, 4), (15, 16, 17)),
    "Fox": ("FieldLand", (5, 18), (19, 20)),
    "Armadillo": ("FieldLand", (6, 21), (22, 23)),
    "Crane": ("FieldAir", (7, 8, 24), (25, 26, 27)),
    "Moth": ("FieldAir", (9, 10, 28), (29, 30, 31, 32)),
    "Maw": ("FieldBeasts", (11, 33), (34, 35)),
    "Veil": ("FieldBeasts", (12, 36), (37, 38)),
}
by_tag = {tag: kind for kind, (_, adults, young) in clans.items() for tag in adults + young}
residents = [by_tag[tag] for tag in range(1, 39)]
joint_counts = {"Ram": 12, "Jerboa": 9, "Fox": 13, "Armadillo": 7,
                "Crane": 7, "Moth": 7, "Maw": 16, "Veil": 9}
# Only the original residents own separate habitat meshes.
props = {1: 1, 2: 1, 3: 3, 4: 3, 5: 1, 6: 2}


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


def family(group, kind):
    _, adults, young = clans[kind]
    return [group[tag-1] for tag in adults + young]


def check_families(group):
    report["families"] = {}
    for kind, (_, adults, young) in clans.items():
        members = family(group, kind)
        leader = adults[0]
        check(kind + " leader", [a.get_tag_number() for a in members if a.is_leader()], [leader])
        check(kind + " independent leader", group[leader-1].get_guide_id(), 0)
        check(kind + " clan ID", all(a.get_clan_id() == leader for a in members), True)
        check(kind + " young", [a.get_tag_number() for a in members if a.is_young()], list(young))
        check(kind + " adult guides", all(group[tag-1].get_guide_id() in adults for tag in young), True)
        check(kind + " valid guides", all(a.get_guide_id() in (0,) + adults and
              a.get_guide_id() != a.get_tag_number() for a in members), True)
        report["families"][kind] = [
            {"tag": a.get_tag_number(), "young": a.is_young(), "guide": a.get_guide_id(),
             "leader": a.is_leader(), "action": str(a.get_behaviour())} for a in members]


def clan_views(ui, pc, group):
    for kind, (tab, adults, young) in clans.items():
        leader = group[adults[0]-1]
        child = group[young[0]-1]
        ui.command("TestClick_Wildlife")
        ui.command("TestClick_" + tab)
        ui.command("TestClick_Clan_%d" % (adults[0]-1))
        check(kind + " group view", str(ui.get_page()), "Observe")
        yield from shot(ui, "clan-" + kind.lower())
        check(kind + " group camera", pc.get_view_target() == leader and leader.is_clan_view(), True)
        ui.command("TestClick_FollowYoung")
        yield from frames()
        check(kind + " follow young", pc.get_view_target() == child and not child.is_clan_view(), True)
        check(kind + " old view reset", leader.is_clan_view(), False)
        leader_records = leader.get_record_count()
        ui.command("TestClick_LogSighting")
        ui.command("TestClick_LogSighting")
        check(kind + " young record", child.get_record_count(), 1)
        check(kind + " separate leader record", leader.get_record_count(), leader_records)
        if kind == "Fox":
            yield from shot(ui, "young-fox")
        ui.command("TestClick_ToClan")
        yield from frames()
        check(kind + " return to clan", pc.get_view_target() == leader and leader.is_clan_view(), True)
        ui.command("TestClick_ToLeader")
        yield from frames()
        check(kind + " return to leader", pc.get_view_target() == leader and not leader.is_clan_view(), True)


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
        ui.command("TestClick_Members_%d" % index)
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
    check("38 residents", [str(a.get_species()) for a in group], residents)
    check("resident IDs", [a.get_tag_number() for a in group], list(range(1, 39)))
    check_families(group)
    for a in group:
        parts = a.get_components_by_class(unreal.StaticMeshComponent)
        check("visible rig %d" % a.get_tag_number(), all(
            p.get_editor_property("static_mesh") is not None for p in parts), True)
        check("joint count %d" % a.get_tag_number(), len(parts),
              joint_counts[str(a.get_species())] + props.get(a.get_tag_number(), 0))
        check("no blocking %d" % a.get_tag_number(), all(
            p.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION for p in parts), True)
    ground = [a for a in group if clans[str(a.get_species())][0] == "FieldLand"]
    ram, other_ram, mouse, second, fox, digger = group[:6]
    cranes, moths = family(group, "Crane"), family(group, "Moth")
    maw, veil = group[10:12]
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
    ui.command("TestClick_Members_2")
    yield from shot(ui, "members")
    ui.command("TestClick_Members_0")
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
    check("next lens", pc.get_view_target() == other_ram and
          (camera.get_camera_location()-other_ram.get_actor_location()).length() < 640, True)
    ui.command("TestClick_Wildlife")
    yield from frames()
    check("guide restores camera", (camera.get_camera_location()-initial).length() < 100, True)
    ui.command("TestClick_FieldLand")
    ui.command("TestClick_Members_2")
    ui.command("TestClick_Observe_2")
    yield from shot(ui, "jerboa")
    ui.command("TestClick_ReverseView")
    yield from shot(ui, "jerboa-reverse")
    ui.command("TestClick_Wildlife")
    ui.command("TestClick_FieldLand")
    ui.command("TestClick_Members_4")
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
    jerboas = family(group, "Jerboa")
    total = sum(a.get_cache_count() for a in jerboas)
    check("shared seed cache", [a.get_family_cache() for a in jerboas], [total]*len(jerboas))
    check("young do not duplicate seed deposits", sum(a.get_cache_count() for a in jerboas if a.is_young()), 0)
    check("wild patch used", any(a.get_wild_food()<4 for a in (mouse,second)), True)
    yield from until(lambda: str(fox.get_behaviour())=="Trail", "fox tracks movement", 16)
    check("fox follows rodents", str(fox.get_behaviour()), "Trail")
    yield from until(lambda: (ram.get_actor_location()-start_pos).length() > 25, "walking", 12)
    check("ram walks", (ram.get_actor_location()-start_pos).length() > 25, True)
    mode.speed(1)
    yield from frontier_views(ui, pc, group)
    yield from clan_views(ui, pc, group)
    ui.command("Close")
    yield from frames()
    check("frontier views released", pc.get_view_target() == pawn, True)
    check("all clan views released", any(a.is_clan_view() for a in group), False)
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
            ui.command("TestClick_Members_2")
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
    check("clean shared cache", sum(a.get_family_cache() for a in family(group, "Jerboa")), 0)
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
    check("maw shields young", str(group[32].get_behaviour()), "Shield")
    check("young maws evade", all(str(a.get_behaviour()) in ("Hide", "Flee") for a in group[33:35]), True)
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
    check("veil shields young", str(group[35].get_behaviour()), "Shield")
    check("young veils stay high", [str(a.get_behaviour()) for a in group[36:38]], ["StayHigh", "StayHigh"])
    check("young veils above leader", all(a.get_actor_location().z > veil.get_actor_location().z
                                          for a in group[36:38]), True)
    # Cross a real midnight. Read body X so a defensive crouch on Z cannot
    # masquerade as growth, and compare all 38 residents with their own day one.
    def size(a):
        body = next(c for c in a.get_components_by_class(unreal.StaticMeshComponent)
                    if c.get_editor_property("static_mesh").get_name().endswith("_Body"))
        return body.get_editor_property("relative_scale3d").x

    state = unreal.GameplayStatics.get_game_state(world)
    sizes = [size(a) for a in group]
    mode.set_editor_property("day_seconds", 6.0)
    yield from until(lambda: state.get_editor_property("day") >= 2, "growth at midnight", 20)
    mode.set_editor_property("day_seconds", 720.0)
    yield from frames(3)
    check("day two same residents", census(world) == group, True)
    check("juvenile growth only", all(abs(size(a)/old - (1.015 if a.is_young() else 1.0)) < .0001
                                     for a,old in zip(group,sizes)), True)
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
