"""Dedicated Main editor. Use real player inputs and the farm clock in a temporary PIE world."""
from pathlib import Path
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
harness = (root/"Tools/Rover/verify_main.py").read_text(encoding="utf-8-sig")
exec(harness.split("\ndef exercise():",1)[0])
output = root / "Saved/NightWatch"
output.mkdir(exist_ok=True,parents=True)


def exercise():
    world,pc,hud,mode = yield from start()
    mode.speed(1)
    state=unreal.GameplayStatics.get_game_state(world)
    ui=pc.get_editor_property("terminal")
    pawn=unreal.GameplayStatics.get_player_pawn(world,0)
    boom=pawn.get_component_by_class(unreal.SpringArmComponent)
    watch,=actors(world,unreal.NightWatch)
    stock=actors(world,unreal.AshFarmWarehouse)[0].get_inventory()
    timber=lambda:stock.get_quantity("Wood")
    start_stock=timber()
    unreal.SystemLibrary.execute_console_command(world,"FarmSiege Test",pc)
    yield from frames(5)
    check("siege ledger restored",timber(),start_stock)
    gear=pawn.get_component_by_class(unreal.CharacterAppearanceComponent)
    check("survivor",gear.get_appearance_mesh().get_skeletal_mesh_asset().get_name(),"SK_Survivor")
    body=pawn.get_component_by_class(unreal.SkeletalMeshComponent)
    check("animated body",bool(body.get_anim_instance()),True)
    check("body rig",body.get_num_bones()>50,True)
    report["bone_count"]=body.get_num_bones()
    ui.command("Build")
    yield from shot(ui,"Defence")
    ui.command("WatchMG")
    yield from frames(3)
    check("gun preview",len(actors(world,unreal.WatchGun)),1)
    yield from input_action(pc,"FarmSentry")
    check("switch to beam",actors(world,unreal.WatchGun)[0].is_laser(),True)
    yield from input_action(pc,"FarmContext")
    check("cancel",len(actors(world,unreal.WatchGun)),0)
    check("preview free",timber(),start_stock)
    yield from input_action(pc,"FarmExploreView")
    yield from frames(25)
    yield from shot(ui,"Suit")
    yield from input_action(pc,"FarmFirstPersonView")
    move=pawn.get_component_by_class(unreal.CharacterMovementComponent)
    move.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
    move.stop_movement_immediately()
    gate=watch.get_gate()
    vector=unreal.Vector
    look=unreal.MathLibrary.find_look_at_rotation
    def view(p,target):
        pawn.set_actor_location(p,False,True)
        boom.set_world_rotation(look(p+vector(0,0,68),target),False,True)
    view(gate+vector(-900,1080,356),gate+vector(-445,0,60))
    check("keep roadway open",watch.deploy(gate+vector(-400,0,0),False),False)
    pad=gate+vector(-350,-385,0)
    view(gate+vector(-670,-585,149),pad)
    yield from frames(10)
    yield from input_action(pc,"FarmSentry")
    yield from shot(ui,"Placement")
    yield from input_action(pc,"FarmSelect")
    check("first person build click",watch.get_gun_count(),1)
    check("machine gun charge",timber(),start_stock-3)
    view(gate+vector(-670,-585,149),pad+vector(0,0,105))
    yield from frames(7)
    yield from input_action(pc,"FarmSelect")
    check("first person recover click",watch.get_gun_count(),0)
    check("material credit",timber(),start_stock)
    view(gate+vector(-900,1080,356),gate+vector(-445,0,60))
    for side in (-1,1):
        for x in (350,505,690,815,940):
            for y in (385,545,690):
                p=gate+vector(-x,side*y,0)
                if watch.deploy(p,side>0):
                    report["site_"+str(side)]=[p.x,p.y]
                    break
            else:
                continue
            break
    check("two flanks",watch.get_gun_count(),2)
    check("two construction debits",timber(),start_stock-8)
    check("occupied site",watch.deploy(p,False),False)
    ui.set_visibility(unreal.SlateVisibility.COLLAPSED)
    yield from shot(ui,"Battery")
    ui.set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    view(gate+vector(-110,92,440),gate+vector(-1600,0,98))
    report["waves"]=[]

    def observe(number,total,required):
        started=time.monotonic()
        yield from until(lambda:watch.get_wave()==number,"wave "+str(number),8)
        yield from until(lambda:watch.get_pending_count()==0,"wave fully spawned",18)
        peak=watch.get_wave_peak()
        check("total spawned",watch.get_night_total(),total)
        check("living peak",peak>=required,True)
        group=watch.get_components_by_class(unreal.InstancedStaticMeshComponent)
        samples=[g.get_instance_count() for g in group]
        info=dict(number=number,night_total=total,peak=peak,
                  assembly_seconds=round(time.monotonic()-started,3),
                  parts=sum(samples),batches=len(group))
        report["waves"].append(info)
        # Record observed frame times without screenshot readbacks in the window.
        durations=[]
        for _ in range(32):
            t=time.monotonic()
            yield
            durations.append(1000*(time.monotonic()-t))
        info.update(median_frame_ms=round(sorted(durations)[16],2),
                    p95_frame_ms=round(sorted(durations)[30],2))
        unreal.log("NIGHT_WAVE "+json.dumps(info))

    state.set_editor_property("minute",1200)
    yield from observe(1,80,64)
    yield from shot(ui,"Raid")
    guns=actors(world,unreal.WatchGun)
    yield from until(lambda:all(g.get_shots()>0 for g in guns),"both guns fire",18)
    yield from until(lambda:watch.get_kills()>=80 or watch.get_gate_health()<=0,"wave cleared",78)
    check("ammunition independent",timber(),start_stock-8)
    report["shots"]=[g.get_shots() for g in guns]
    check("gate held",watch.get_gate_health()>0,True)
    report["wave1_gate"]=watch.get_gate_health()
    # Move the camera beyond 220 m. Remote combat must not rely on meshes.
    view(gate+vector(25000,0,3800),gate)
    state.set_editor_property("minute",1320)
    yield from observe(2,192,80)
    check("remote rendering suspended",
          sum(g.get_instance_count() for g in watch.get_components_by_class(unreal.InstancedStaticMeshComponent)),0)
    yield from until(lambda:watch.get_kills()>80,"remote fire",20)
    yield from until(lambda:watch.get_raiders()==0,"remote wave resolved",82)
    report["remote_kills"]=watch.get_kills()-80
    report["wave2_gate"]=watch.get_gate_health()
    yield from frames(28)
    view(gate+vector(-210,20,960),gate+vector(-2180,0,65))
    state.set_editor_property("day",2)
    state.set_editor_property("minute",0)
    yield from observe(3,336,110)
    group=watch.get_components_by_class(unreal.InstancedStaticMeshComponent)
    check("30 or fewer joint batches",len(group)<=30,True)
    check("100 articulated enemies",sum(g.get_instance_count() for g in group)>=1000,True)
    positions=[e.get_spawn_point() for e in actors(world,unreal.CityInfected)]
    report["flanks"]=[sum(1 for p in positions if (p.y-gate.y)*s>1150) for s in (-1,1)]
    yield from shot(ui,"Midnight")
    ui.set_visibility(unreal.SlateVisibility.COLLAPSED)
    view(gate+vector(-640,570,415),gate+vector(-2090,-100,98))
    yield from shot(ui,"Column")
    view(gate+vector(-685,65,193),gate+vector(-1920,0,112))
    yield from shot(ui,"Front")
    ui.set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    view(gate+vector(-115,30,370),gate+vector(-1060,0,80))
    for gun in guns:
        check("recover",watch.pack(gun),True)
    check("packing restores cost",timber(),start_stock)
    before=watch.get_gate_health()
    yield from until(lambda:watch.get_gate_health()<before,"gate takes damage",38)
    yield from shot(ui,"Breach")
    check("repair",watch.restore(),True)
    check("single repair debit",timber(),start_stock-2)
    check("no duplicate repair",watch.restore(),False)
    yield from until(lambda:watch.get_gate_health()<=0,"emergency seal",40)
    yield from frames(6)
    check("emergency seal",watch.get_raiders(),0)
    state.set_editor_property("minute",360)
    yield from frames(10)
    check("dawn cleanup",watch.get_raiders(),0)
    check("dawn rendering released",sum(g.get_instance_count() for g in group),0)
    yield from stop()


exec("def tick(dt):"+harness.split("def tick(dt):",1)[1])
