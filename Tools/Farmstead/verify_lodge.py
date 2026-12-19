"""Run in a dedicated rendered UE editor with Main loaded."""
from pathlib import Path
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
look = (root / "Tools/M04/Warehouse/verify_look.py").read_text(encoding="utf-8-sig")
exec(look.split("\ndef exercise():")[0])
output = root / "Saved/Lodge"


def exercise():
    output.mkdir(parents=True, exist_ok=True)
    world, pc, _, mode = yield from start()
    state = unreal.GameplayStatics.get_game_state(world)
    ui = pc.get_editor_property("terminal")
    mode.speed(1)
    yield from until(lambda: state.get_editor_property("minute") >= 361, "opening")
    pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
    boom = pawn.get_component_by_class(unreal.SpringArmComponent)
    yield from input_action(pc, "FarmExploreView")
    yield from frames(32)
    yield from input_action(pc, "FarmFirstPersonView")
    check("first person", pc.is_first_person(), True)
    movement = pawn.get_component_by_class(unreal.CharacterMovementComponent)
    report["routes"] = {}
    failed = []
    routes = {
        "Home": ((-3285,3070), [(0,-2335)]),
        "Bed": ((-3285,3070), [(0,-2440),(1,3320)]),
        "Table": ((-3285,3070), [(0,-2460),(1,2980)]),
    }
    for name, (start_xy, path) in routes.items():
        movement.stop_movement_immediately()
        pawn.set_actor_location(unreal.Vector(*start_xy, 106), False, True)
        movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
        yield from frames(10)
        points = report["routes"][name] = []
        for axis, goal in path + [(i,start_xy[i]) for i,_ in reversed(path)]:
            def pos():
                p = pawn.get_actor_location()
                return [round(p.x),round(p.y),round(p.z)]
            sign = 1 if goal > pos()[axis] else -1
            direction = unreal.Vector(sign if not axis else 0, sign if axis else 0, 0)
            prev = pos()[axis]
            for frame in range(800):
                here = pos()[axis]
                if sign*(goal-here) < 12:
                    break
                if frame and frame % 32 == 0:
                    if abs(prev-here) < 4:
                        break
                    prev = here
                pawn.add_movement_input(direction, 1, True)
                yield
            movement.stop_movement_immediately()
            yield from frames(6)
            points.append(pos())
            if abs(pos()[axis]-goal) > 40 or pos()[2] < 50:
                failed.append(name)
                break
        unreal.log("LODGE " + name + str(points))
    movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
    state.set_editor_property("minute", 735)

    def view(eye, aim):
        p = unreal.Vector(*eye)
        pawn.set_actor_location(p-unreal.Vector(0, 0, 68), False, True)
        boom.set_world_rotation(unreal.MathLibrary.find_look_at_rotation(p, unreal.Vector(*aim)), False, True)
        yield from frames(23)

    def photo(name, hud=False):
        if not hud:
            ui.set_visibility(unreal.SlateVisibility.COLLAPSED)
        yield from frames(13)
        ui.command("Capture")
        (root / "Saved/Greyline.png").replace(output / (name+".png"))
        ui.set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
        report["screenshots"].append(name)
        unreal.log("LODGE PHOTO " + name)


    state.set_editor_property("minute", 965)
    yield from frames(46)
    for name, eye, aim in [
        ("Home",(-2770,3120,166),(-2220,2960,123)),
        ("Desk",(-2680,2840,163),(-2060,3210,142)),
        ("Bed",(-2470,3290,151),(-2110,3380,109)),
        ("Kitchen",(-2490,3120,160),(-2680,2780,133)),
        ("Window",(-2340,2950,156),(-2010,3100,138)),
        ("Entrance",(-2300,3070,171),(-2870,3240,160)),
    ]:
        yield from view(eye, aim)
        yield from photo(name)
    state.set_editor_property("minute", 1320)
    yield from frames(48)
    yield from view((-2770,3120,166),(-2220,2960,123))
    yield from photo("Night")
    check("walk in and return", failed, [])
    yield from stop()


exec(look[look.index("def tick(_dt):"):])
