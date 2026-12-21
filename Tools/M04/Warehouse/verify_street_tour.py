"""Exercise the street preview in Main with simulated key states and live PIE."""
from pathlib import Path
import os
import runpy
import unreal

root=Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
scripts=root/"Tools/M04/Warehouse"
look=(scripts/"verify_look.py").read_text(encoding="utf-8-sig")
exec(look.split("\ndef exercise():")[0])
dress=os.getenv("ASHFARM_VERIFY_DRESS_TOUR")=="1"
output=root/("Saved/StreetDress/Tour" if dress else "Saved/Streetworks/Tour")


def exercise():
    output.mkdir(exist_ok=True,parents=True)
    preview=runpy.run_path(str(scripts/"preview_rooms.py"),
                           init_globals={"street_tour":True,"dress_tour":dress,"manual_tick":True})
    stops=preview["stops"]
    pressed=None
    index=None
    # UE Key wrappers don't compare by key name. Compare the serialized
    # keyboard name and hold each button over several ticks to test repeats.
    visits=preview["tour"](lambda k: k.export_text()==pressed)
    def drive(n,button=None):
        nonlocal pressed,index
        pressed=button
        for _ in range(n):
            index=next(visits)
            yield
        pressed=None

    while index is None:
        yield from drive(1)
    world=editor.get_game_world()
    pc=unreal.GameplayStatics.get_player_controller(world,0)
    pawn=unreal.GameplayStatics.get_player_pawn(world,0)
    state=unreal.GameplayStatics.get_game_state(world)
    camera=unreal.GameplayStatics.get_player_camera_manager(world,0)
    ui=pc.get_editor_property("terminal")
    ui.set_visibility(unreal.SlateVisibility.COLLAPSED)

    def lens():
        return round(camera.get_fov_angle(),1)
    def photograph(name):
        ui.command("Capture")
        (root/"Saved/Greyline.png").replace(output/(name+".png"))
        report["screenshots"].append(name)

    check("street stops",len(stops),16 if dress else 32)
    check("first person",pc.is_first_person(),True)
    yield from drive(12)
    original=lens()
    check("initial view",original,90.)
    for i,(name,eye,_) in enumerate(stops):
        if i:
            yield from drive(2,"PageDown")
        yield from drive(26)
        check(name+" index",index,i)
        actual=pawn.get_actor_location()+unreal.Vector(0,0,68)
        check(name+" eye within 4 cm",(actual-eye).length()<4,True)
        check(name+" normal lens",lens(),original)
        photograph(name)
        if name in ("Gatehouse","Metro","HarlemStoop","BusGlass","PierKnee","QueensPorch","Pressings","CurbRise",
                    "Row","TradePlug","TradeBlockCourt"):
            yield from drive(4,"End")
            yield from drive(28)
            check(name+" close lens",lens(),38.)
            photograph(name+"Lens")
        if name=="Gatehouse":
            yield from drive(2,"End")
            yield from drive(3)
            check("restore normal lens",lens(),original)
        if name=="BusGlass":
            windows=next(s for s in unreal.ObjectIterator(unreal.FarmWindowSystem) if s.get_outer()==world)
            before=windows.broken_count()
            yield from input_action(pc,"FarmStrikeWindow")
            yield from drive(7)
            check("aim strike",windows.broken_count(),before+1)
            photograph("BusStruck")
    yield from drive(2,"PageDown")
    yield from drive(4)
    check("wrap forward",index,0)
    yield from drive(3,"PageUp")
    yield from drive(4)
    check("wrap back",index,len(stops)-1)
    for minute in (1088,1270,392,695):
        yield from drive(3,"Home")
        yield from drive(6)
        check("time "+str(minute),abs(state.get_editor_property("minute")-minute)<3,True)
    yield from stop()
    check("clean exit",next(visits,None),None)


exec(look[look.index("def tick(_dt):"):])
