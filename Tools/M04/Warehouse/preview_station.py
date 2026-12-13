"""Preview the entrance or the interior in Main and leave the editor in Simulate."""

import os
import time
import traceback

import unreal as ue


MAIN = "/Game/0_/Maps/Main"
STATION = "M04_Greyline_Warehouse"
SIMULATION_TIMEOUT = 60.0


def frame_entrance(editor, station):
    # Coordinates are relative to the station pivot, in Unreal centimetres.
    transform = station.get_actor_transform()
    if os.environ.get("ASHFARM_INTERIOR_VIEW") == "1":
        eye = transform.transform_location(ue.Vector(275, 173, 149))
        target = transform.transform_location(ue.Vector(-109, -248, 162))
    else:
        eye = transform.transform_location(ue.Vector(-855, 2425, 178))
        target = transform.transform_location(ue.Vector(-12, 370, 201))
    editor.set_level_viewport_camera_info(eye, ue.MathLibrary.find_look_at_rotation(eye, target))


def open_preview():
    ue.EditorPythonScripting.set_keep_python_script_alive(True)
    editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
    levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    editor_station = None
    deadline = None

    def tick(_delta):
        nonlocal editor_station, deadline
        try:
            if deadline is None:
                world = editor.get_editor_world()
                if not world or world.get_path_name().split(".", 1)[0] != MAIN:
                    world = ue.EditorLoadingAndSavingUtils.load_map(MAIN)
                if not world:
                    raise RuntimeError(f"Cannot open {MAIN}")
                editor_station = next((a for a in actors.get_all_level_actors()
                                       if a.get_actor_label() == STATION), None)
                if not editor_station:
                    raise RuntimeError(f"{STATION} is missing from {MAIN}")
                frame_entrance(editor, editor_station)
                ue.log(f"ASHFARM_PREVIEW_EDITOR map={world.get_path_name()} station={STATION}")
                deadline = time.monotonic() + SIMULATION_TIMEOUT
                if not editor.get_game_world():
                    levels.editor_play_simulate()
                return

            game = editor.get_game_world()
            if game:
                station = next((a for a in ue.GameplayStatics.get_all_actors_of_class(game, ue.AshFarmWarehouse)
                                if a.get_actor_label() == STATION), None)
                if station and station.get_inventory():
                    readout = str(station.get_terminal_readout()).strip()
                    if readout:
                        frame_entrance(editor, station)
                        levels.editor_set_game_view(True)
                        ue.log(f"ASHFARM_PREVIEW_READY map={game.get_path_name()} station={STATION} "
                               f"viewport={editor.get_level_viewport_camera_info()} "
                               f"terminal={' | '.join(readout.splitlines())}")
                        ue.unregister_slate_post_tick_callback(handle)
                        return
            if time.monotonic() >= deadline:
                if game:
                    levels.editor_request_end_play()
                frame_entrance(editor, editor_station)
                ue.log_warning(f"ASHFARM_PREVIEW_EDITOR_ONLY map={MAIN} station={STATION} "
                               f"Simulate did not become ready within {SIMULATION_TIMEOUT:g}s")
                ue.unregister_slate_post_tick_callback(handle)
        except Exception:
            ue.unregister_slate_post_tick_callback(handle)
            ue.log_error("ASHFARM_PREVIEW_ERROR " + traceback.format_exc())

    handle = ue.register_slate_post_tick_callback(tick)


open_preview()
