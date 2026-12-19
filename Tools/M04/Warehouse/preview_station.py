"""Preview the station in Simulate or start a playable expedition at the farm."""

import os
import time
import traceback

import unreal as ue


MAIN = "/Game/0_/Maps/Main"
STATION = "M04_Greyline_Warehouse"
SIMULATION_TIMEOUT = 60.0
EXPEDITION = os.environ.get("ASHFARM_EXPEDITION") == "1"
QUARTER = os.environ.get("ASHFARM_HOMESTEAD") == "1"
CALDERA = os.environ.get("ASHFARM_CALDERA") == "1"


def frame_entrance(editor, station):
    if QUARTER:
        eye, target = ue.Vector(-1910,-700,1350),ue.Vector(1180,-600,146)
        editor.set_level_viewport_camera_info(eye, ue.MathLibrary.find_look_at_rotation(eye, target))
        return
    if EXPEDITION:
        eye = ue.Vector(1160, 440, 179)
        target = ue.Vector(9650, 0, 2360)
        editor.set_level_viewport_camera_info(eye, ue.MathLibrary.find_look_at_rotation(eye, target))
        return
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
                    if EXPEDITION:
                        levels.editor_request_begin_play()
                    else:
                        levels.editor_play_simulate()
                return

            game = editor.get_game_world()
            if game and EXPEDITION:
                pc = ue.GameplayStatics.get_player_controller(game, 0)
                pawn = ue.GameplayStatics.get_player_pawn(game, 0)
                arm = pawn.get_component_by_class(ue.SpringArmComponent) if pawn else None
                if pc and arm:
                    if CALDERA:
                        stop = os.environ.get("ASHFARM_TIDE")
                        command = "FarmTide "+stop if stop in tuple(map(str,range(1,12))) else "FarmBasin"
                        ue.SystemLibrary.execute_console_command(game, command, pc)
                    elif QUARTER:
                        ue.SystemLibrary.execute_console_command(game, "FarmFirstPerson", pc)
                        arm.set_world_rotation(ue.Rotator(pitch=2, yaw=44), False, False)
                    else:
                        ue.SystemLibrary.execute_console_command(game, "FarmExplore", pc)
                        arm.set_world_rotation(ue.Rotator(pitch=14, yaw=-10), False, False)
                    ue.log(f"ASHFARM_EXPEDITION_READY map={game.get_path_name()}")
                    ue.unregister_slate_post_tick_callback(handle)
                    return
            elif game:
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
                               f"Play did not become ready within {SIMULATION_TIMEOUT:g}s")
                ue.unregister_slate_post_tick_callback(handle)
        except Exception:
            ue.unregister_slate_post_tick_callback(handle)
            ue.log_error("ASHFARM_PREVIEW_ERROR " + traceback.format_exc())

    handle = ue.register_slate_post_tick_callback(tick)


open_preview()
