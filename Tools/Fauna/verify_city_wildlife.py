"""Run from the UE Python console on Main, PIE stopped. Captures two preview rosters."""
from pathlib import Path
import json
import os
import shutil
import traceback
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
# Reuse the same PIE lifecycle, screenshot and family-budget checks as the full survey.
exec((root/"Tools/Fauna/verify_main.py").read_text(encoding="utf-8-sig").split("def advance(")[0])
output = root / "Saved/CityWildlife"
output.mkdir(parents=True, exist_ok=True)
report["animals"] = {}
groups_to_check = [
    ("FieldLand", {3570:"Raccoon", 3580:"Tortoise", 3590:"Hare", 3600:"Boar", 3610:"Porcupine", 3620:"Skink"}),
    ("FieldAir", {3810:"Jackdaw", 3820:"Bat", 3830:"Owl", 3840:"Swallow"}),
]


def inspect_meshes(group, kind):
    shared = {}
    for animal in group:
        current = {}
        for component in animal.get_components_by_class(unreal.StaticMeshComponent):
            mesh = component.get_editor_property("static_mesh")
            if not mesh or not mesh.get_name().startswith("SM_Urban_"):
                continue
            assert component.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION, kind
            count = component.get_num_materials()
            assert count > 0 and all(component.get_material(i) for i in range(count)), mesh.get_name()
            current[mesh.get_name()] = mesh
        assert len(current) == joint_counts[kind], (kind, sorted(current))
        if not shared:
            shared = current
        assert current == shared, "Meshes should be shared within a family"
    return sorted(shared)


def exercise_city():
    check("Main", editor.get_editor_world().get_path_name(), "/Game/0_/Maps/Main.Main")
    world,pc,hud,mode = yield from start()
    manager, = actors(world,unreal.BasinPopulation)
    ui = pc.get_editor_property("terminal")
    mode.speed(1)
    for tab, roster in groups_to_check:
        check(tab+" roster", manager.preview_families(list(roster)), True)
        yield from frames(5)
        active = validate(world)
        check(tab+" families", sorted(active), sorted(roster))
        ui.command("TestClick_Wildlife")
        ui.command("TestClick_"+tab)
        yield from shot(ui,tab)
        for tag,kind in roster.items():
            family = active[tag]
            adult = family[0]
            young = next(a for a in family if a.is_young())
            check(kind+" species", str(adult.get_species()), kind)
            check(kind+" route type", adult.is_airborne(), tab=="FieldAir")
            report["animals"][kind] = dict(tag=tag, members=len(family),
                location=adult.get_habitat_name(), meshes=inspect_meshes(family,kind))
            ui.command("TestClick_Clan_%d" % tag)
            yield from frames(3)
            check(kind+" group view", pc.get_view_target()==adult and adult.is_clan_view(), True)
            if tag == min(roster):
                yield from shot(ui,kind+"-family")
            ui.command("TestClick_ToLeader")
            yield from frames(3)
            check(kind+" adult view", pc.get_view_target()==adult and not adult.is_clan_view(), True)
            ui.command("TestClick_LogSighting")
            check(kind+" recorded", adult.get_record_count(), 1)
            yield from shot(ui, kind)
            ui.command("TestClick_FollowYoung")
            yield from frames(3)
            check(kind+" young view", pc.get_view_target()==young, True)
            if tag == min(roster):
                ui.command("TestClick_ReverseView")
                yield from shot(ui,kind+"-young")
            ui.command("TestClick_Wildlife")
            yield from frames(2)
        ui.command("Close")
        yield from frames(4)
    check("All new species",len(report["animals"]),10)
    check("Return to natural scheduling",manager.preview_families([]),True)
    yield from stop()


def tick_city(_dt):
    if city_flow.gi_running:
        return
    try:
        next(city_flow)
        return
    except StopIteration:
        report["result"] = "PASS"
    except Exception:
        report.update(result="FAIL",error=traceback.format_exc())
        unreal.log_error(report["error"])
        if level.is_in_play_in_editor():
            level.editor_request_end_play()
    unreal.unregister_slate_post_tick_callback(city_handle)
    (output/"main-pie.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    unreal.log("CITY_WILDLIFE_PIE "+report["result"])
    if os.environ.get("ASHFARM_WILDLIFE_QUIT")=="1":
        unreal.SystemLibrary.quit_editor()


if level.is_in_play_in_editor():
    raise RuntimeError("Stop PIE before running the urban wildlife check")
city_flow = exercise_city()
city_handle = unreal.register_slate_post_tick_callback(tick_city)
