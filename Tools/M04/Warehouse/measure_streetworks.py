"""Measure paired detail-on and detail-off Main traversals in rendered PIE.

Each pass repeats the same camera positions. Swap order on the second pair to
limit warm-cache bias. These are real Slate tick intervals, not a GPU trace.
"""
from pathlib import Path
import math
import os
import time
import unreal

root=Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
look=(root/"Tools/M04/Warehouse/verify_look.py").read_text(encoding="utf-8-sig")
exec(look.split("\ndef exercise():")[0])
output=root/"Saved/Streetworks/Perf"


TRACKS={
    "farm": ((654,-420,25),(633,-408,18),(612,-372,2.6)),
    "north_shops": ((579,-321,1.74),(625,-320,1.74),(608,-308,2.35)),
    "south_yard": ((672,-556,2.22),(672,-521,2.22),(672,-497,4.88)),
    "sidewalk": ((722,-518,1.68),(720.8,-488,1.68),(719,-476,2.44)),
    "train": ((674.6,-549,14),(674.6,-534,14),(673.84,-513,14.27)),
    "bridge": ((424,120,1.86),(372,120,1.86),(326,120,4.38)),
    "tunnel": ((323,80,-4.16),(425,80,-5.28),(451,80,-5.22)),
    "midtown": ((235,485,84),(226,609,72),(207,721,40)),
    "queens": ((1364,40,10),(1310,46,4),(1259,57,3)),
    "bronx": ((720,1084,8.67),(720,1150,3.09),(717,1225,2.33)),
}


def summarize(values):
    dt=sorted(values)
    def percentile(p):
        return round(dt[math.ceil(p*len(dt))-1],2)
    return dict(frames=len(dt),mean_ms=round(sum(dt)/len(dt),2),
                median_ms=percentile(.5),p95_ms=percentile(.95),p99_ms=percentile(.99),
                max_ms=percentile(1),over_33ms=sum(t>100/3 for t in dt),over_50ms=sum(t>50 for t in dt))


def exercise():
    import sys
    sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
    try:
        from city_kit import ny_plan,ue
    finally:
        sys.path.pop(0)
    world,pc,_,mode=yield from start()
    mode.speed(1)
    state=unreal.GameplayStatics.get_game_state(world)
    yield from until(lambda: state.get_editor_property("minute")>=361,"opening")
    yield from frames(30)
    streets=next(s for s in unreal.ObjectIterator(unreal.FarmStreetworks) if s.get_outer()==world)
    check("street instances",streets.placed_count()>0,True)
    report["instances"]=streets.placed_count()
    state.set_editor_property("minute",714)
    if not pc.is_first_person():
        unreal.SystemLibrary.execute_console_command(world,"FarmFirstPerson",pc)
        yield from frames(8)
    if not pc.is_first_person():
        yield from input_action(pc,"FarmFirstPersonView")
    check("first person",pc.is_first_person(),True)
    cap=unreal.SystemLibrary.get_console_variable_float_value("t.MaxFPS")
    uncap=os.getenv("ASHFARM_STREET_UNCAPPED","0")=="1"
    if uncap:
        unreal.SystemLibrary.execute_console_command(world,"t.MaxFPS 0",pc)
    report["max_fps"]=unreal.SystemLibrary.get_console_variable_float_value("t.MaxFPS")
    pawn=unreal.GameplayStatics.get_player_pawn(world,0)
    boom=pawn.get_component_by_class(unreal.SpringArmComponent)
    pawn.get_component_by_class(unreal.CharacterMovementComponent).set_movement_mode(unreal.MovementMode.MOVE_FLYING)
    pc.get_editor_property("terminal").set_visibility(unreal.SlateVisibility.COLLAPSED)
    offset=unreal.Vector(0,0,68)
    def pos(p):
        return unreal.Vector(*ue(ny_plan.world(*p)))
    report["tracks"]={}
    count=max(60,int(os.getenv("ASHFARM_STREET_FRAMES","180")))
    diagnose=os.getenv("ASHFARM_STREET_DIAGNOSE","0")=="1"
    order=["off","on"]
    if diagnose:
        order+=["no_detail_shadows","hidden_glazing"]
        actor,=unreal.GameplayStatics.get_all_actors_with_tag(world,"FarmStreetworks")
        shadows=[m for m in actor.get_components_by_class(unreal.InstancedStaticMeshComponent)
                 if m.get_editor_property("cast_shadow")]
        windows=unreal.GameplayStatics.get_all_actors_with_tag(world,"FarmGlazing")
        check("window system present",len(windows)>0,True)
    report["order"]=order+order[::-1]
    all_dt={key:[] for key in order}
    report["outliers_ms"]=[]
    for name in (os.getenv("ASHFARM_STREET_TRACKS","").split() or TRACKS):
        origin,end,target=map(pos,TRACKS[name])
        samples={key:[] for key in order}
        track=[origin+(end-origin)*(k/(count-1)) for k in range(count)]
        views=[unreal.MathLibrary.find_look_at_rotation(p,target) for p in track]
        # Prime the full path including window streaming and installed meshes.
        streets.set_detail_visible(True)
        for active in ["warm"]+report["order"]:
            enabled=active!="off"
            streets.set_detail_visible(enabled)
            if diagnose:
                for mesh in shadows:
                    mesh.set_cast_shadow(active!="no_detail_shadows")
                for actor in windows:
                    actor.set_actor_hidden_in_game(active=="hidden_glazing")
            state.set_editor_property("minute",714)
            pawn.set_actor_location(origin-offset,False,True)
            boom.set_world_rotation(views[0],False,True)
            yield from frames(42)
            dt=[]
            last=time.perf_counter()
            for k in range(0,count,4 if active=="warm" else 1):
                pawn.set_actor_location(track[k]-offset,False,True)
                boom.set_world_rotation(views[k],False,True)
                yield
                now=time.perf_counter()
                dt.append((now-last)*1000)
                last=now
            if active!="warm":
                all_dt[active].extend(dt)
                samples[active].extend(dt)
                for k,v in enumerate(dt):
                    if v>33.333:
                        report["outliers_ms"].append([name,active,k,round(v,2)])
        result={k:summarize(dt) for k,dt in samples.items()}
        report["tracks"][name]=result
        unreal.log(f"STREET_BENCH {name} {result}")
    streets.set_detail_visible(True)
    report["total"]={k:summarize(dt) for k,dt in all_dt.items()}
    unreal.log(f"STREET_BENCH total {report['total']}")
    if uncap:
        unreal.SystemLibrary.execute_console_command(world,f"t.MaxFPS {cap}",pc)
    yield from stop()


exec(look[look.index("def tick(_dt):"):])
