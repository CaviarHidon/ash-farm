"""UE PythonScript commandlet. Import the two works and their removable infestation."""
import json
from pathlib import Path
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    source = ROOT/"ArtSource/Caldera/Citadels"
    groups = json.loads((source/"citadels.json").read_text(encoding="utf-8"))["groups"]
    assert {g["name"] for g in groups} == {"CitadelDome", "CitadelSpire", "CitadelBlight"}
    materials = {key: station.load(station.PACKAGE+"/Materials/M_"+key)
                 for key in {slot for g in groups for slot in g["materials"]}}
    meshes = station.import_meshes(groups, materials, scenery=True, source=source,
                                   folder=station.PACKAGE+"/Caldera", smooth=True)
    for group in groups:
        mesh = meshes[group["name"]]
        body = mesh.get_editor_property("body_setup")
        flag = body.get_editor_property("collision_trace_flag")
        if (flag == ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE) != (group["name"] != "CitadelBlight"):
            raise RuntimeError("Unexpected collision profile on "+group["name"])
        box = mesh.get_bounding_box()
        for value, expected in zip((box.min, box.max), group["bounds"]):
            if (value-ue.Vector(*expected)).length() > .5:
                raise RuntimeError("Check import transform for "+group["name"])
    ue.log("ASHFARM_CITADELS_READY observatory, furnace and removable blight")


if __name__ == "__main__":
    install()
