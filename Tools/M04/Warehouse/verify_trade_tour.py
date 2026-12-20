"""Check all 60 entrances in the first-person preview using live Main PIE."""
from pathlib import Path
import runpy
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
scripts = root/"Tools/M04/Warehouse"
look = (scripts/"verify_look.py").read_text(encoding="utf-8-sig")
exec(look.split("\ndef exercise():")[0])
output = root/"Saved/CityRenewal/TradeTour"


def exercise():
    preview = runpy.run_path(str(scripts/"preview_rooms.py"),init_globals={"manual_tick":True})
    stops = preview["stops"]
    held = None
    index = None
    visits = preview["tour"](lambda k: k.export_text()==held)
    def drive(count,button=None):
        nonlocal held,index
        held = button
        for _ in range(count):
            index = next(visits)
            yield

    while index is None:
        yield from drive(1)
    world = editor.get_game_world()
    pawn = unreal.GameplayStatics.get_player_pawn(world,0)
    pc = unreal.GameplayStatics.get_player_controller(world,0)
    check("tour stops",len(stops),60)
    check("first person",pc.is_first_person(),True)
    check("one stop per trade",[k for k,_ in stops[10:]],[f"row_{i}" for i in range(50)])
    for i,(kind,_) in enumerate(stops):
        if i:
            yield from drive(2,"PageDown")
        yield from drive(10)
        check(kind+" index",index,i)
        p = pawn.get_actor_location()
        approaches = [pts[0] for name,pts in preview["doors"].items() if name.endswith(" "+kind)]
        distances = []
        for start in approaches:
            x,y,z = preview["ny_plan"].world(*start)
            distances.append(((p.x-y)**2+(p.y-x)**2)**.5)
        check(kind+" approach",min(distances)<12,True)
    yield from drive(2,"PageDown")
    yield from drive(3)
    check("wrap forward",index,0)
    yield from drive(2,"PageUp")
    check("wrap back",index,len(stops)-1)
    yield from stop()
    check("clean exit",next(visits,None),None)


exec(look[look.index("def tick(_dt):"):])
