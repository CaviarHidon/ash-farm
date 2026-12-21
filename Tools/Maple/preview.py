"""Preview the actual Main PIE scene. PgUp/PgDn are bounded to this game session."""
from pathlib import Path
import sys,os,time,traceback,json
import unreal as ue
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path[:0]=[str(root/"Tools/M04/Warehouse"),str(root/"Tools/Maple")]
import ny_plan
import runpy


def select_house(name):
    global house,villa,layout,site,VIEWS,start_point,output
    house=name
    villa=house=="Villa"
    site=__import__("ny_"+house.lower())
    layout=runpy.run_path(str(root/"Tools"/house/"views.py"))
    VIEWS=layout["VIEWS"]
    start_point=(site.DOOR,-9.42,1.06) if villa else (1.73,-4.71,1.061)
    output=root/"Saved"/house/"PIE"


select_house("Villa" if os.getenv("ASHFARM_ROOM_TOUR")=="villa" else "Maple")
levels=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
editor=ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
checking=bool(os.getenv("MAPLE_CHECK"))
quit_after=bool(os.getenv("MAPLE_QUIT"))


def pos(p):
    e,n,h=ny_plan.world(site.X+p[0],site.Y+p[1],site.Z+p[2])
    return ue.Vector(n,e,h)


def frames(n):
    for _ in range(n):yield


def key(name):
    k=ue.Key()
    k.import_text(name)
    assert ue.InputLibrary.key_is_valid(k),name
    return k


def walk(pawn,move):
    # Real movement across the front stairs, into the hall, up to the landing,
    # through a bedroom door, then back down the same flight to the garden.
    f,u=site.FLOORS
    s=pos((0,0,0))
    def point():
        v=pawn.get_actor_location()-s
        return [round(x*.01,3) for x in (v.y,v.x,v.z)]
    move.stop_movement_immediately()
    pawn.set_actor_location(pos(start_point),False,True)
    move.set_movement_mode(ue.MovementMode.MOVE_WALKING)
    yield from frames(14)
    results=[]
    path=[(1,.59,f),(0,4.04,f),(1,5.88,u),(0,-.69,u),(1,4.16,u),
          (1,5.88,u)]
    # Sample the five upper thresholds, descend and cross to the back patio.
    for x,y in ((-1.915,7.41),(.435,7.75),(2.32,4.03),(3.38,7.76)):
        path.extend([(0,x,u),(1,y,u),(1,5.88,u)])
    path.extend([(0,4.04,u),(1,.59,f),(0,1.73,f),(1,-4.42,0),
                 (1,6.17,f),(0,-2.16,f),(1,7.31,f),(1,6.17,f),
                 (0,1.68,f),(1,13.79,0)])
    if villa:path=layout["route"]()
    for axis,goal,floor in path:
        sign=1 if goal>point()[axis] else -1
        direction=ue.Vector(sign if axis else 0,0 if axis else sign,0)
        prev=point()[axis]
        for i in range(620):
            x=point()[axis]
            if (goal-x)*sign<.021:break
            if i and i%33==0:
                if abs(x-prev)<.025:break
                prev=x
            pawn.add_movement_input(direction,min(1.,max(.12,abs(x-goal)*2.7)),True)
            yield
        move.stop_movement_immediately()
        yield from frames(9)
        p=point()
        ok=abs(p[axis]-goal)<.25 and abs(p[2]-.98-floor)<.23
        results.append(dict(axis=axis,target=goal,actual=p,ok=ok))
        ue.log("MAPLE_WALK "+str(results[-1]))
        if not ok:break
    (output/"walk.json").write_text(json.dumps(results,indent=2))


def tour():
    global active_world
    assert editor.get_editor_world().get_path_name()=="/Game/0_/Maps/Main.Main"
    assert not levels.is_in_play_in_editor()
    levels.editor_request_begin_play()
    start=time.monotonic()
    while time.monotonic()-start<120:
        game=editor.get_game_world()
        if game and ue.GameplayStatics.get_player_pawn(game,0):break
        yield
    else:raise TimeoutError("PIE")
    active_world=game
    yield from frames(18)
    pc=ue.GameplayStatics.get_player_controller(game,0)
    pawn=ue.GameplayStatics.get_player_pawn(game,0)
    state=ue.GameplayStatics.get_game_state(game)
    mode=ue.GameplayStatics.get_game_mode(game)
    ui=pc.get_editor_property("terminal")
    boom=pawn.get_component_by_class(ue.SpringArmComponent)
    move=pawn.get_component_by_class(ue.CharacterMovementComponent)
    def cmd(s):ue.SystemLibrary.execute_console_command(game,s,pc)
    # The player stands in the road for the street views. Stop combat only
    # in this PIE instance so the tour cannot be taken back to the base.
    for actor in ue.GameplayStatics.get_all_actors_of_class(game,ue.Actor):
        if actor.get_class().get_name() in ("CityInfectedDirector","CitySiegeDirector"):
            actor.set_actor_tick_enabled(False)
            ue.log("MAPLE_TOUR_COMBAT_PAUSED")
    cmd("FarmFirstPerson")
    yield from frames(6)
    assert pc.is_first_person()
    ui.set_visibility(ue.SlateVisibility.COLLAPSED)
    mode.speed(1)
    homes={name:a for name in ("Maple","Villa")
           for a in ue.GameplayStatics.get_all_actors_of_class(game,ue.StreetResidence)
           if a.actor_has_tag("Greyline"+name)}
    assert len(homes)==2,homes
    if checking:output.mkdir(exist_ok=True,parents=True)
    keys=[key(k) for k in ("PageUp","PageDown","Home","End","Insert")]
    held=[False]*len(keys)
    times=[577,732,1056,1101,1250]
    hour=0
    def clock(t):state.set_editor_property("minute",t)
    live_controls=[False]
    def show(i):
        name,label,eye,aim,fov,minute=VIEWS[i]
        clock(minute)
        move.stop_movement_immediately()
        move.set_movement_mode(ue.MovementMode.MOVE_FLYING)
        pawn.set_actor_location(pos(eye)-ue.Vector(0,0,68),False,True)
        boom.set_world_rotation(ue.MathLibrary.find_look_at_rotation(pos(eye),pos(aim)),False,True)
        cmd("FOV "+str(fov))
        ue.log("MAPLE_VIEW "+name)
        if not checking or live_controls[0]:
            ue.SystemLibrary.print_string(game,f"{i+1}/{len(VIEWS)}   {label}    PgUp / PgDn 换景   Home 时间   End 步行   Insert 换房",
                      True,True,ue.LinearColor(1,.764,.435,1),4.)
    if checking:
        if villa and not os.getenv("VILLA_NO_STREAM_TEST"):
            probe=runpy.run_path(str(root/"Tools/Villa/stream_test.py"))["run"]
            try:
                yield from probe(game,homes,pawn,move,output)
            except Exception:
                ue.log_error("VILLA_CHECK_FAILED "+traceback.format_exc())
        selected=os.getenv("MAPLE_SHOTS","").split()
        for i,(name,*_) in enumerate(VIEWS):
            if selected and name not in selected:continue
            show(i)
            for _ in range(1800):
                yield
                if homes[house].details_visible():break
            else:raise TimeoutError(house+" loading")
            yield from frames(70 if not i else 29)
            ui.command("Capture")
            (root/"Saved/Greyline.png").replace(output/(name+".png"))
            ue.log("MAPLE_CAPTURE "+name)
        if not os.getenv("MAPLE_NO_WALK"):
            clock(700)
            yield from walk(pawn,move)
            if villa and os.getenv("MAPLE_BOTH"):
                select_house("Maple")
                output.mkdir(exist_ok=True,parents=True)
                for i in (0,2,7):
                    show(i)
                    yield from frames(96)
                    assert homes[house].details_visible()
                    ui.command("Capture")
                    (root/"Saved/Greyline.png").replace(output/(VIEWS[i][0]+".png"))
                yield from walk(pawn,move)
                select_house("Villa")
        ue.log("MAPLE_TEST_DONE")
        if quit_after:
            active_world=None
            levels.editor_request_end_play()
            while levels.is_in_play_in_editor():yield
            yield from frames(4)
            return
    live_controls[0]=True
    index=0
    show(index)
    ue.log("MAPLE_READY")
    while levels.is_in_play_in_editor() and editor.get_game_world()==game:
        down=[pc.is_input_key_down(k) for k in keys]
        prev,nxt,shift,walk_in,switch=[k and not h for k,h in zip(down,held)]
        if switch:
            select_house("Maple" if villa else "Villa")
            index=0
        if prev or nxt or switch:
            if not pc.is_first_person():cmd("FarmFirstPerson")
            ui.set_visibility(ue.SlateVisibility.COLLAPSED)
            index=(index+int(nxt)-int(prev))%len(VIEWS)
            show(index)
        if shift:
            hour=(hour+1)%len(times)
            clock(times[hour])
        if walk_in:
            move.stop_movement_immediately()
            pawn.set_actor_location(pos(start_point),False,True)
            move.set_movement_mode(ue.MovementMode.MOVE_WALKING)
            boom.set_world_rotation(ue.Rotator(pitch=0,yaw=0),False,True)
            cmd("FOV 0")
            ui.set_visibility(ue.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
        held=down
        yield


def tick(_dt):
    if flow.gi_running:return
    # Manual Stop / Esc invalidates the pawn immediately, even during a check.
    if active_world is not None and (not levels.is_in_play_in_editor() or editor.get_game_world()!=active_world):
        ue.unregister_slate_post_tick_callback(handle)
        flow.close()
        return
    try:
        next(flow)
        return
    except StopIteration:pass
    except Exception:ue.log_error(traceback.format_exc())
    ue.unregister_slate_post_tick_callback(handle)
    if quit_after:ue.SystemLibrary.quit_editor()


ue.EditorPythonScripting.set_keep_python_script_alive(True)
active_world=None
flow=tour()
handle=ue.register_slate_post_tick_callback(tick)
