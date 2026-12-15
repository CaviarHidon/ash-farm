"""Record Main's animal journal in a dedicated editor with -UseFixedTimeStep -FPS=24.

Set ASHFARM_FAUNA_SET=Original for the first three shots and their old output path.
Set ASHFARM_FAUNA_SET=Clans for all eight families and a fox cub portrait.
Set ASHFARM_FAUNA_SET=Ranges for two distant families each of stag and kite.
The default five Frontier shots last just over 16 seconds. Only the PIE world is affected.
"""
import json
import os
from pathlib import Path
import re
import traceback
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
exec((root / "Tools/M07/verify_main.py").read_text(encoding="utf-8-sig").split("def exercise():")[0])
edition = os.environ.get("ASHFARM_FAUNA_SET", "Frontier").casefold()
original = edition == "original"
families = edition == "clans"
ranges = edition == "ranges"
output = root / "Saved" / {"original":"FaunaClip", "clans":"ClanClip", "ranges":"RangesClip",
                           "frontier":"FrontierClip"}[edition]
output.mkdir(parents=True, exist_ok=True)
# Leader tag, subject tag, species, frame count. Tags persist across rotations.
shots = (
    [(1, 1, "Ram", 72), (3, 3, "Jerboa", 70), (5, 5, "Fox", 84)]
    if original else
    [(6, 6, "Armadillo", 60), (7, 7, "Crane", 68), (9, 9, "Moth", 60),
     (11, 11, "Maw", 120), (12, 12, "Veil", 84)]
)
if families:
    shots = [(1, 1, "Ram", 62), (3, 3, "Jerboa", 56), (5, 5, "Fox", 62),
             (5, 19, "Fox", 38), (6, 6, "Armadillo", 56), (7, 7, "Crane", 70),
             (9, 9, "Moth", 56), (11, 11, "Maw", 118), (12, 12, "Veil", 95)]
if ranges:
    catalog = (root / "Source/AshFarm/Private/WildRanges.inl").read_text(encoding="utf-8-sig")
    sites = re.findall(r'RANGE\(\s*(\d+),\s*(Stag|Kite),', catalog)
    shots = []
    for species in ("Stag", "Kite"):
        tags = [int(site)*10 for site, kind in sites if kind == species]
        if len(set(tags)) < 2:
            raise RuntimeError(f"Need two ranges for {species}")
        shots.extend([(tags[0], tags[0], species, 72), (tags[0], tags[0], species, 86)])
        if species == "Stag":
            shots.append((tags[0], tags[0]+2, species, 56))
        shots.append((tags[-1], tags[-1], species, 72))


def exercise():
    check("Main loaded", editor.get_editor_world().get_path_name(), "/Game/0_/Maps/Main.Main")
    world, pc, hud, mode = yield from start()
    mode.speed(1)
    ui = pc.get_editor_property("terminal")
    clock = unreal.GameplayStatics.get_game_state(world)
    source = root / "Saved/Greyline.png"
    population, = actors(world, unreal.BasinPopulation)
    active = []
    hazard = None
    if families or edition == "frontier":
        hazard = next(s for s in unreal.ObjectIterator(unreal.FarmDisasterSubsystem)
                      if s.get_outer() == world)
    index = 0
    timings = []
    # The encoder refuses partial takes, including an interrupted re-recording.
    manifest = output / "frames.json"
    manifest.write_text("[]", encoding="utf8")
    # The cuts show the actual terminal and uninterrupted wildlife motion.
    # A fixed game step keeps the speed independent of readback/PNG compression.
    for cut, (leader, tag, species, count) in enumerate(shots):
        ui.command("Close")
        yield from frames()
        if leader not in active:
            # Keep both beasts through the radiation cue and the cut to Veil.
            active = [11, 12] if species == "Maw" else [leader]
            check(f"preview {active}", population.preview_families(active), True)
            yield from frames()
        animal = next(a for a in actors(world, unreal.BasinAnimal) if a.get_tag_number() == tag)
        check(f"species of tag {tag}", str(animal.get_species()), species)
        check(f"family of tag {tag}", animal.get_clan_id(), leader)
        if species == "Maw":
            if families:
                # Wait off camera for the patrol to return to its nursery.
                mode.speed(4)
                yield from until(lambda: animal.get_actor_location().x < -7240,
                                 "patrol reaches den", 32)
                mode.speed(1)
                yield from until(lambda: animal.get_actor_forward_vector().x > .8,
                                 "patrol faces road", 10)
            unreal.SystemLibrary.execute_console_command(world, "FarmExplore", pc)
            pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
        ui.command("Wildlife")
        ui.command("FieldBeasts" if animal.is_monster() else "FieldAir" if animal.is_airborne() else "FieldLand")
        closeup = cut and leader == shots[cut-1][0]
        overview = (families or (ranges and not closeup)) and animal.is_leader()
        if overview:
            ui.command(f"TestClick_Clan_{leader}")
        else:
            ui.command(f"TestClick_Members_{leader}")
            ui.command(f"TestClick_Observe_{tag}")
        check("observation lens " + species, str(ui.get_page()), "Observe")
        check("correct framing " + species, animal.is_clan_view(), overview)
        if ranges and animal.is_young():
            ui.command("TestClick_ReverseView")
        # Drop the cut and allow the view target, fill light and viewport to settle.
        yield from frames(5)
        check(f"camera tag {tag}", pc.get_view_target() == animal, True)
        for frame in range(count):
            if species == "Maw" and frame == 8:
                # Approach from the far shoulder of the track, clear of the animal.
                place = animal.get_actor_location() + animal.get_actor_forward_vector()*635
                place -= animal.get_actor_right_vector()*535
                pawn.set_actor_location(place + unreal.Vector(0,0,210), False, True)
            if species == "Maw" and frame == count - 24:
                # Radiation induces a two-second resonance before the dive.
                check("radiation cue", hazard.trigger("Radiation", 120), True)
            timings.append([index, clock.get_editor_property("minute"),
                            unreal.GameplayStatics.get_time_seconds(world), tag,
                            str(animal.get_behaviour())])
            stamp = source.stat().st_mtime_ns if source.exists() else None
            ui.command("Capture")
            if not source.is_file() or source.stat().st_mtime_ns == stamp:
                raise RuntimeError(f"Cannot capture Slate viewport at frame {index}")
            source.replace(output / f"{index:04}.png")
            index += 1
            yield
        unreal.log(f"ASHFARM_SHOT {species} {count} frames tag={tag} habitat={animal.get_habitat_name()}")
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
