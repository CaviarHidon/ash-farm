"""Main PIE. Stage two engagements on the raid street and fire real turret inputs."""
from pathlib import Path
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
harness = (root/"Tools/CitySiege/verify_main.py").read_text(encoding="utf-8-sig")
exec(harness.split("\ndef encounter(",1)[0])
output = root/"Saved"/"VehicleFire"
output.mkdir(parents=True,exist_ok=True)


def engagement(model, mode, damage, rounds):
    world,pc,hud,rules=yield from start()
    rules.speed(1)
    state=unreal.GameplayStatics.get_game_state(world)
    state.set_editor_property("minute",715)
    yield from until(lambda:state.get_editor_property("minute")>715, "daylight")
    unreal.SystemLibrary.execute_console_command(world,"FarmSiege "+mode,pc)
    yield from frames(3)
    titan,=actors(world,unreal.CityTitan)
    car,=[v for v in actors(world,unreal.GreylineRover) if str(v.get_vehicle_type()).lower()==model.lower()]
    pawn=unreal.GameplayStatics.get_player_pawn(world,0)
    # Stage beside the lane that the siege probe verified. The target follows
    # its normal movement and the turret still has to clear buildings to hit.
    where=pawn.get_actor_location()
    base=unreal.Vector(where.x,where.y,0)
    air=model=="VTOL"
    end=unreal.GameplayStatics.get_time_seconds(world)+4.25
    yield from until(lambda:unreal.GameplayStatics.get_time_seconds(world)>end, "arrival")
    yaw=unreal.MathLibrary.find_look_at_rotation(base,titan.get_aim_point()).yaw
    up=unreal.Vector(0,0,1)
    pawn.set_actor_location(base+up*435,False,True)
    car.set_actor_location_and_rotation(base,unreal.Rotator(yaw=yaw),False,True)
    for side in (-1,1):
        pawn.set_actor_location(base+car.get_actor_right_vector()*side*(343 if air else 223)+up*104,False,True)
        yield from frames(12)
        if pc.can_enter_rover() and pc.get_rover()==car:
            break
    yield from input_action(pc,"FarmRover")
    check(model+" crew",pc.is_driving() and pc.get_rover()==car,True)
    if pc.is_first_person():
        yield from input_action(pc,"FarmFirstPersonView")
    if air:
        for i in range(84):
            car.set_flight_and_fire(1. if i<54 else 0.,False)
            car.drive(1./60.,0.,0.,True)
        check("in flight",car.get_height_meters()>8.,True)
    yield from frames(6)
    focus=car.get_actor_location()+up*285+car.get_actor_forward_vector()*75
    look=unreal.MathLibrary.find_look_at_rotation(focus,titan.get_aim_point())
    car.look_around(look.yaw-yaw,look.pitch+(19 if air else 5))
    yield from frames(4)
    previous=titan.get_health()
    car.set_flight_and_fire(0.,True)
    car.drive(1./60.,0.,0.,True)
    check(model+" direct hit",previous-titan.get_health(),damage)
    # Capture reads the last completed viewport. Let the HUD draw the new HP.
    yield from frames(2)
    yield from shot(pc,model+"Hit")
    # Account for the cooldown and continue holding the trigger. No damage
    # helper or target edits are used to complete either fight.
    for i in range(600):
        if titan.is_dead():
            break
        car.set_flight_and_fire(0.,True)
        car.drive(1./60.,0.,0.,True)
    check(model+" defeat",titan.is_dead(),True)
    check(model+" rounds",car.get_shots_fired(),rounds)
    yield from stop()


def exercise():
    yield from engagement("Tank","Ground",365.,4)
    yield from engagement("VTOL","Air",70.,15)


exec("def tick(dt):"+harness.split("def tick(dt):",1)[1])
