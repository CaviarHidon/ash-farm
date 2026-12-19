"""Play a first-person architectural tour in Main. Never change PlayerStart or the map."""
from math import atan2, degrees
from pathlib import Path
import sys
import time
import traceback
import unreal as ue

root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
try:
    import ny_access
    import ny_plan
    from ny_views import INTERIORS
    doors, _ = ny_access.entrances()
finally:
    sys.path.pop(0)

# Visit the actual public approaches. The player crosses each door on foot.
stops = [("empire","帝国大厦 · 飞艇撤离厅"),("chrysler","克莱斯勒大厦 · 车辆检修"),
         ("wtc","世贸一号 · 通信中继"),("flatiron","熨斗大厦 · 末版印刷"),
         ("times","时代广场 · 42 台演播室"),("theatre","剧院"),("hospital","急诊分流"),
         ("station","车站"),("cityhall","市政厅"),("airport","机场航站楼")]
# Anchor each street stop to its photographed room. An angled row on another
# street may now be nearer to the farm even though it has the same shop sign.
anchors = {}
for i,(view,title) in enumerate((
    ("CityLaundry","洗衣铺"),("CityMarket","杂货铺"),("CityPharmacy","药房"),
    ("CityRadio","无线电工坊"),("CityKitchen","家庭食堂"),("CityLibrary","旧书室"),
    ("CityDorm","宿舍"),("CityLounge","休息厅"),("CitySeedlings","育苗间"),
    ("CityPurifier","净水站"),
)):
    kind = f"row_{i}"
    stops.append((kind,title))
    anchors[kind] = INTERIORS[view][0][:2]


def key(name):
    k = ue.Key()
    k.import_text("(KeyName="+name+")")
    return k


def show(game, pc, pawn, index):
    kind,label = stops[index]
    east,north = anchors.get(kind,(624,-380))
    def distance(item):
        x,y,z = item[0]
        return (x-east)**2+(y-north)**2
    start,door,_ = min((p for name,p in doors.items() if name.endswith(" "+kind)),key=distance)
    x,y,z = ny_plan.world(*start)
    u,v,w = ny_plan.world(*door)
    pawn.get_component_by_class(ue.CharacterMovementComponent).stop_movement_immediately()
    pawn.set_actor_location(ue.Vector(y,x,z+104),False,True)
    if not pc.is_first_person():
        ue.SystemLibrary.execute_console_command(game,"FarmFirstPerson",pc)
    boom = pawn.get_component_by_class(ue.SpringArmComponent)
    # City east/north are mapped onto UE Y/X respectively.
    boom.set_world_rotation(ue.Rotator(pitch=-3,yaw=degrees(atan2(u-x,v-y))),False,True)
    ue.SystemLibrary.print_string(game,f"{index+1} / {len(stops)}   {label}    PgUp / PgDn 切换   WASD 行走",
                                  True,True,ue.LinearColor(1,.7,.32,1),5.)
    ue.log(f"ASHFARM_ROOM_VISIT {kind} {x} {y}")


def tour():
    levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    ed = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
    if levels.is_in_play_in_editor() or ed.get_editor_world().get_path_name()!="/Game/0_/Maps/Main.Main":
        raise RuntimeError("Open Main and stop PIE before the tour.")
    back,next_stop = key("PageUp"),key("PageDown")
    levels.editor_request_begin_play()
    deadline = time.monotonic()+90
    while time.monotonic()<deadline:
        game = ed.get_game_world()
        if game and ue.GameplayStatics.get_player_pawn(game,0):
            break
        yield
    else:
        raise TimeoutError("PIE did not start")
    for i in range(12):
        yield
    pc = ue.GameplayStatics.get_player_controller(game,0)
    pawn = ue.GameplayStatics.get_player_pawn(game,0)
    index = 0
    show(game,pc,pawn,index)
    held = 0
    while levels.is_in_play_in_editor() and ed.get_game_world()==game:
        move = int(pc.is_input_key_down(next_stop))-int(pc.is_input_key_down(back))
        if move and not held:
            index = (index+move)%len(stops)
            show(game,pc,pawn,index)
        held = move
        yield


def tick(delta):
    if visits.gi_running:
        return
    try:
        next(visits)
        return
    except StopIteration:
        pass
    except Exception:
        ue.log_error(traceback.format_exc())
    ue.unregister_slate_post_tick_callback(handle)


ue.EditorPythonScripting.set_keep_python_script_alive(True)
visits = tour()
handle = ue.register_slate_post_tick_callback(tick)
