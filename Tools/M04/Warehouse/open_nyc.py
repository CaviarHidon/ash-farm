"""Frame Main's New York in the editor. Does not move PlayerStart or start PIE."""
import os
from pathlib import Path
import sys

import unreal as ue

root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(root / "Tools/M04/Warehouse"))
try:
    import ny_plan
    from ny_views import EXTERIORS, INTERIORS, RESIDENTIAL
finally:
    sys.path.pop(0)


def point(p):
    x,y,z = ny_plan.world(*p)
    return ue.Vector(y,x,z)


def show():
    levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
    if levels.is_in_play_in_editor() or editor.get_editor_world().get_path_name()!="/Game/0_/Maps/Main.Main":
        ue.log_warning("Open Main and stop PIE to frame the city.")
        return
    views = {
        **EXTERIORS,
        **INTERIORS,
        **RESIDENTIAL,
        "empire": ((152,428,148),(216,500,134)),
        "chrysler": ((363,567,117),(312,620,123)),
        "trade": ((-88,57,103),(72,140,97)),
        "flatiron": ((241,357,28),(264,374,38)),
        "times": ((69,636,1.9),(72,650,7.1)),
        "skyline": ((535,-83,126),(178,247,36)),
        "bridge": ((466,121,3.1),(310,118,24)),
        "midtown": ((-105,439,174),(236,702,53)),
        "south": ((672,-583,2.1),(672,-480,8.6)),
        "station": ((674.7,-550,14.04),(672.5,-530,13.68)),
        "park": ((192,668,160),(215,969,15)),
        "bronx": ((393,1253,99),(556,1407,4)),
        "farm": ((601,-431,38),(623,-376,3)),
        "queens": ((1140,-38,88),(1308,65,0)),
        "plan": ((508,580,1740),(720,580,0)),
    }
    name = os.environ.get("ASHFARM_NYC_VIEW","farm")
    eye,target = map(point,views[name])
    editor.set_level_viewport_camera_info(eye,ue.MathLibrary.find_look_at_rotation(eye,target))
    levels.editor_set_game_view(True)
    ue.log(f"NYC_PREVIEW_READY {name} {editor.get_level_viewport_camera_info()}")


show()
