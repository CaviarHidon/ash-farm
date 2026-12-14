"""Record Main's animal journal in a dedicated editor with -UseFixedTimeStep -FPS=24.

Set ASHFARM_FAUNA_SET=Original for the first three shots and their old output path.
Set ASHFARM_FAUNA_SET=Clans for all eight families and a fox cub portrait.
The default five Frontier shots last just over 16 seconds. Only the PIE world is affected.
"""
import json
import os
from pathlib import Path
import traceback
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
exec((root / "Tools/M07/verify_main.py").read_text(encoding="utf-8-sig").split("def exercise():")[0])
edition = os.environ.get("ASHFARM_FAUNA_SET", "Frontier").casefold()
original = edition == "original"
families = edition == "clans"
output = root / ("Saved/ClanClip" if families else "Saved/FaunaClip" if original else "Saved/FrontierClip")
output.mkdir(parents=True, exist_ok=True)
shots = (
    [(0, "FieldLand", "Ram", 72), (2, "FieldLand", "Jerboa", 70), (4, "FieldLand", "Fox", 84)]
    if original else
    [(5, "FieldLand", "Armadillo", 60), (6, "FieldAir", "Crane", 68),
     (8, "FieldAir", "Moth", 60), (10, "FieldBeasts", "Maw", 120),
     (11, "FieldBeasts", "Veil", 84)]
)
if families:
    shots = [(0,"FieldLand","Ram",62), (2,"FieldLand","Jerboa",56),
             (4,"FieldLand","Fox",62), (18,"FieldLand","Fox",38),
             (5,"FieldLand","Armadillo",56), (6,"FieldAir","Crane",70),
             (8,"FieldAir","Moth",56), (10,"FieldBeasts","Maw",118),
             (11,"FieldBeasts","Veil",95)]


def exercise():
    check("Main loaded", editor.get_editor_world().get_path_name(), "/Game/0_/Maps/Main.Main")
    world, pc, hud, mode = yield from start()
    mode.speed(1)
    ui = pc.get_editor_property("terminal")
    clock = unreal.GameplayStatics.get_game_state(world)
    source = root / "Saved/Greyline.png"
    group = sorted(actors(world, unreal.BasinAnimal), key=lambda a: a.get_tag_number())
    for animal, _, species, _ in shots:
        check("journal index %d" % animal, str(group[animal].get_species()), species)
    hazard = None
    if not original:
        hazard = next(s for s in unreal.ObjectIterator(unreal.FarmDisasterSubsystem)
                      if s.get_outer() == world)
    index = 0
    timings = []
    # The encoder refuses partial takes, including an interrupted re-recording.
    manifest = output / "frames.json"
    manifest.write_text("[]", encoding="utf8")
    # The cuts show the actual terminal and uninterrupted wildlife motion.
    # A fixed game step keeps the speed independent of readback/PNG compression.
    for animal, tab, species, count in shots:
        if species == "Maw":
            if families:
                # Wait off camera for the patrol to return to its nursery.
                mode.speed(4)
                beast = group[animal]
                yield from until(lambda: beast.get_actor_location().x < -7240,
                                 "patrol reaches den", 32)
                mode.speed(1)
                yield from until(lambda: beast.get_actor_forward_vector().x > .8,
                                 "patrol faces road", 10)
            unreal.SystemLibrary.execute_console_command(world, "FarmExplore", pc)
            pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
            beast = group[animal]
        ui.command("Wildlife")
        if not original:
            ui.command(tab)
        overview = families and group[animal].is_leader()
        ui.command(("Clan_" if overview else "Observe_") + str(animal))
        check("observation lens " + species, str(ui.get_page()), "Observe")
        check("correct framing " + species, group[animal].is_clan_view(), overview)
        # Drop the cut and allow the view target, fill light and viewport to settle.
        yield from frames(5)
        for frame in range(count):
            if species == "Maw" and frame == 8:
                # Approach from the far shoulder of the track, clear of the animal.
                place = beast.get_actor_location() + beast.get_actor_forward_vector()*635
                place -= beast.get_actor_right_vector()*535
                pawn.set_actor_location(place + unreal.Vector(0,0,210), False, True)
            if species == "Maw" and frame == count - 24:
                # Radiation induces a two-second resonance before the dive.
                check("radiation cue", hazard.trigger("Radiation", 120), True)
            timings.append([index, clock.get_editor_property("minute"),
                            unreal.GameplayStatics.get_time_seconds(world), animal,
                            str(group[animal].get_behaviour())])
            stamp = source.stat().st_mtime_ns if source.exists() else None
            ui.command("Capture")
            if not source.is_file() or source.stat().st_mtime_ns == stamp:
                raise RuntimeError(f"Cannot capture Slate viewport at frame {index}")
            source.replace(output / f"{index:04}.png")
            index += 1
            yield
        unreal.log(f"ASHFARM_SHOT {species} {count} frames")
    ui.command("Close")
    if hazard is not None:
        hazard.end_disaster()
    manifest.write_text(json.dumps(timings), encoding="utf8")
    unreal.log(f"ASHFARM_WILDLIFE_FRAMES {index}")
    yield from stop()


def tick(_dt):
    if flow.gi_running:
        return
    try:
        next(flow)
        return
    except StopIteration:
        pass
    except Exception:
        unreal.log_error(traceback.format_exc())
        if level.is_in_play_in_editor():
            level.editor_request_end_play()
    unreal.unregister_slate_post_tick_callback(handle)
    if os.environ.get("ASHFARM_FAUNA_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()


if level.is_in_play_in_editor():
    raise RuntimeError("Stop PIE before recording")
flow = exercise()
handle = unreal.register_slate_post_tick_callback(tick)
