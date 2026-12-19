"""Repeatable Main traversal, UE Python in a dedicated editor. Records wall time between Slate ticks."""
import sys
import os
from pathlib import Path
import unreal

root=Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
import ny_plan
exec((root/"Tools/M07/verify_main.py").read_text(encoding="utf-8-sig").split("def exercise():")[0])
output=Path(os.environ.get("ASHFARM_PROFILE",root/"Saved/FrameCheck"))
output.mkdir(parents=True,exist_ok=True)
report["segments"]={}


def add(label,dt):
    values=sorted(dt)
    def quant(p):
        return round(values[math.ceil(p*len(values))-1],2)
    result={"frames":len(values),"mean_ms":round(sum(values)/len(values),2),"p50_ms":quant(.5),
            "p95_ms":quant(.95),"p99_ms":quant(.99),"max_ms":quant(1),
            "over_33ms":sum(x>100/3 for x in values),"over_50ms":sum(x>50 for x in values)}
    report["segments"][label]=result
    report.setdefault("intervals_ms",{})[label]=[round(v,3) for v in dt]
    unreal.log("TRAVERSE "+label+" "+str(result))


def exercise():
    world,pc,_,mode=yield from start()
    mode.speed(1)
    pawn=unreal.GameplayStatics.get_player_pawn(world,0)
    movement=pawn.get_component_by_class(unreal.CharacterMovementComponent)
    boom=pawn.get_component_by_class(unreal.SpringArmComponent)
    unreal.SystemLibrary.execute_console_command(world,"FarmFirstPerson",pc)
    if not pc.is_first_person():
        unreal.SystemLibrary.execute_console_command(world,"FarmBasin",pc)
    check("first person",pc.is_first_person(),True)
    movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
    movement.stop_movement_immediately()
    def city(e,n,z):
        x,y,h=ny_plan.world(e,n,z)
        return unreal.Vector(y,x,h)
    def sample(label,a,b,look,frames):
        wall=[]
        boom.set_world_rotation(unreal.MathLibrary.find_look_at_rotation(a,look),False,True)
        start=time.perf_counter()
        for i in range(frames):
            pawn.set_actor_location(a+(b-a)*(i/(frames-1)),False,True)
            yield
            t=time.perf_counter()
            wall.append((t-start)*1000)
            start=t
        add(label,wall)
    home=pawn.get_actor_location()
    yield from frames(60)
    # Use the same positions every run. Do not equate scripted travel with live input latency.
    for i in (1,2):
        yield from sample("farm"+str(i),home,home+unreal.Vector(800,0,500),home+unreal.Vector(2900,300,0),140)
        yield from sample("city"+str(i),city(216,880,65),city(216,620,65),city(216,400,0),210)
        yield from sample("road"+str(i),unreal.Vector(-23500,4800,7900),unreal.Vector(-57800,4800,-2000),
                          unreal.Vector(-73000,21000,-8200),240)
        yield from sample("basin"+str(i),unreal.Vector(-58000,22400,-5900),unreal.Vector(-70600,21900,-9350),
                          unreal.Vector(-73000,21000,-7500),150)
        movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
        unreal.SystemLibrary.execute_console_command(world,"FarmTide 4",pc)
        yield from frames(22)
        started=time.perf_counter()
        yield from input_action(pc,"FarmInteract")
        dt=[(time.perf_counter()-started)*1000]
        for j in range(90):
            t=time.perf_counter()
            yield
            dt.append((time.perf_counter()-t)*1000)
        check("boss "+str(i),len(actors(world,unreal.EclipseOracle)),1)
        add("boss"+str(i),dt)
        movement.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
        pawn.set_actor_location(home,False,True)
        yield from frames(18)
    yield from stop()


def tick(_):
    if flow.gi_running:
        return
    try:
        next(flow)
        return
    except StopIteration:
        report["result"]="PASS"
    except Exception:
        report.update(result="FAIL",error=traceback.format_exc())
        unreal.log_error(report["error"])
        if level.is_in_play_in_editor():
            level.editor_request_end_play()
    unreal.unregister_slate_post_tick_callback(handle)
    (output/"frames.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    if os.environ.get("ASHFARM_CALDERA_QUIT")=="1":
        unreal.SystemLibrary.quit_editor()


flow=exercise()
handle=unreal.register_slate_post_tick_callback(tick)
