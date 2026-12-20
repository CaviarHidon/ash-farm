"""Render matching first-person detail passes in Main. No changes saved."""
from pathlib import Path
import os
import runpy
import struct
import sys
import unreal

root=Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
scripts=root/"Tools/M04/Warehouse"
look=(scripts/"verify_look.py").read_text(encoding="utf-8-sig")
exec(look.split("\ndef exercise():")[0])
full_hd=os.getenv("ASHFARM_STREET_HD","0")=="1"
output=root/"Saved/Streetworks"/("FullHD" if full_hd else "Scenes")


def capture(world,pc,ui,shot):
    target=output/(shot+".png")
    if not full_hd:
        ui.command("Capture")
        (root/"Saved/Greyline.png").replace(target)
        return
    # Use the renderer's full-sized viewport for inspecting fine joints.
    # A unique prefix keeps old captures from satisfying this request.
    prefix="detail-"+str(time.time_ns())
    path=output/(prefix+".png")
    command=f'HighResShot 1920x1080 filename="{path.as_posix()}"'
    unreal.SystemLibrary.execute_console_command(world,command,pc)
    def complete():
        for image in output.glob(prefix+"*.png"):
            try:
                with image.open("rb") as f:
                    f.seek(-8,2)
                    if f.read(4)==b"IEND":
                        return image
            except OSError:
                continue
    yield from until(complete,"capture "+shot,30)
    image=complete()
    with image.open("rb") as f:
        f.seek(16)
        width,height=struct.unpack(">II",f.read(8))
    check(shot+" resolution",(width,height),(1920,1080))
    image.replace(target)


def exercise():
    sys.path.insert(0,str(scripts))
    try:
        from city_kit import BATCH, HEADER, INSTANCE, OUTPUT, ny_plan, ue
        import ny_aprons
        ramps=ny_aprons.landings()
        groups=runpy.run_path(str(scripts/"street_views.py"))["GROUPS"]
    finally:
        sys.path.pop(0)
    views={k:v for group in groups.values() for k,v in group.items()}
    selected=os.getenv("ASHFARM_STREET_VIEWS","").split() or list(groups)
    output.mkdir(parents=True,exist_ok=True)
    world,pc,_,mode=yield from start()
    mode.speed(1)
    state=unreal.GameplayStatics.get_game_state(world)
    yield from until(lambda: state.get_editor_property("minute")>=361,"opening")
    yield from frames(30)
    streets=next(s for s in unreal.ObjectIterator(unreal.FarmStreetworks) if s.get_outer()==world)
    with OUTPUT.open("rb") as f:
        magic,batches,total,panes=HEADER.unpack(f.read(HEADER.size))
        assert magic==b"AFS2"
        classic="-classicfarm" in unreal.SystemLibrary.get_command_line().lower().split()
        if classic:
            for _ in range(batches):
                nchars,_,rows=BATCH.unpack(f.read(BATCH.size))
                name=f.read(nchars).decode("ascii")
                if name.startswith("Reserve"):
                    batches-=1
                    total-=rows
                f.seek(INSTANCE.size*rows,1)
    report["classic"]=classic
    check("instances loaded",streets.placed_count(),total)
    actor,=[a for a in unreal.GameplayStatics.get_all_actors_with_tag(world,"FarmStreetworks")]
    parts=actor.get_components_by_class(unreal.InstancedStaticMeshComponent)
    glass=[m for m in parts if m.component_has_tag("FarmGlazing")]
    parts=[m for m in parts if m not in glass]
    check("shelter lights",sum(m.get_instance_count() for m in glass),panes)
    check("registered batches",len(parts),batches)
    check("render instances",sum(m.get_instance_count() for m in parts),total)
    check("no new blocking collision",all(m.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION for m in parts),True)
    yield from input_action(pc,"FarmFirstPersonView")
    pawn=unreal.GameplayStatics.get_player_pawn(world,0)
    boom=pawn.get_component_by_class(unreal.SpringArmComponent)
    pawn.get_component_by_class(unreal.CharacterMovementComponent).set_movement_mode(unreal.MovementMode.MOVE_FLYING)
    ui=pc.get_editor_property("terminal")
    ui.set_visibility(unreal.SlateVisibility.COLLAPSED)
    def pos(p):
        return unreal.Vector(*ue(ny_plan.world(*p)))
    # Check actual collision after FBX import, using Pawn's trace profile.
    # Include the two sides of the landing and the centre at three depths.
    issues=[]
    samples=0
    for (a,b),cuts in ramps.items():
        for s in cuts:
            for dx,t in ((-.35,.123),(0,.489),(.35,.968)):
                x,y=ny_aprons.point(a,b,s+dx,t)
                expected=100*(ny_aprons.LOW+t/ny_aprons.DEPTH*(ny_aprons.TOP-ny_aprons.LOW))
                hit=unreal.SystemLibrary.line_trace_single_by_profile(
                    world,pos((x,y,.29)),pos((x,y,-.051)),"Pawn",False,[pawn],unreal.DrawDebugTrace.NONE,False)
                floor=hit.to_dict() if hit else None
                h=floor["impact_point"].z if floor and floor["blocking_hit"] else None
                if h is None or abs(h-expected)>.17:
                    component=str(floor.get("component")) if floor else ""
                    issues.append([x,y,h,expected,component])
                samples+=1
    report["grades"]=dict(samples=samples,ramps=sum(map(len,ramps.values())),errors=issues)
    unreal.log(f"STREET_GRADES {samples} mismatches {len(issues)}")
    for item in selected:
        for name in (groups[item] if item in groups else [item]):
            eye,aim=views[name]
            p=pos(eye)
            pawn.set_actor_location(p-unreal.Vector(0,0,68),False,True)
            boom.set_world_rotation(unreal.MathLibrary.find_look_at_rotation(p,pos(aim)),False,True)
            for active in ([False,True] if os.getenv("ASHFARM_STREET_COMPARE","1")=="1" else [True]):
                state.set_editor_property("minute",int(os.getenv("ASHFARM_STREET_MINUTE","714")))
                streets.set_detail_visible(active)
                yield from frames(38)
                shot=name if active else name+"Before"
                yield from capture(world,pc,ui,shot)
                report["screenshots"].append(shot)
                unreal.log("STREET_VIEW "+shot)
    yield from stop()
    check("curb levels within 1.7mm",len(issues),0)


exec(look[look.index("def tick(_dt):"):])
