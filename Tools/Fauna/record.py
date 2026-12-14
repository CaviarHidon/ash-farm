"""Record the Main observation camera. Run in a dedicated rendered editor with -UseFixedTimeStep -FPS=24."""
import json
import os
from pathlib import Path
import traceback
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
exec((root / "Tools/M07/verify_main.py").read_text(encoding="utf-8-sig").split("def exercise():")[0])
output = root / "Saved/FaunaClip"
output.mkdir(parents=True, exist_ok=True)


def exercise():
    world, pc, hud, mode = yield from start()
    mode.speed(1)
    ui = pc.get_editor_property("terminal")
    clock = unreal.GameplayStatics.get_game_state(world)
    source = root / "Saved/Greyline.png"
    group = sorted(actors(world,unreal.BasinAnimal),key=lambda a: a.get_tag_number())
    assert len(group) == 5
    index = 0
    timings = []
    # The cuts show the actual terminal and uninterrupted wildlife motion.
    # A fixed game step keeps the speed independent of readback/PNG compression.
    for animal, count, reverse in [(0,72,False),(2,70,False),(4,84,False)]:
        ui.command("Wildlife")
        ui.command("Observe_" + str(animal))
        if reverse:
            ui.command("ReverseView")
        yield from frames(5)
        for frame in range(count):
            timings.append([index, clock.get_editor_property("minute"),
                            unreal.GameplayStatics.get_time_seconds(world),animal,
                            str(group[animal].get_behaviour())])
            ui.command("Capture")
            if not source.exists():
                raise RuntimeError("Cannot capture Slate viewport")
            source.replace(output / f"{index:04}.png")
            index += 1
            yield
    ui.command("Close")
    (output/"frames.json").write_text(json.dumps(timings),encoding="utf8")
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
