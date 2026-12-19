"""Run in UE's PythonScript commandlet. No map or Blueprint edits."""
import json
from pathlib import Path
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    source = ROOT/"ArtSource/Caldera/Sanctum"
    groups = json.loads((source/"sanctum.json").read_text(encoding="utf-8"))["groups"]
    assert {g["name"] for g in groups} == {"EclipseHall", "SunWheel"}
    materials = {m: station.load(station.PACKAGE+"/Materials/M_"+m)
                 for m in {slot for g in groups for slot in g["materials"]}}
    meshes = station.import_meshes(groups, materials, scenery=True, source=source,
                                   folder=station.PACKAGE+"/Caldera", smooth=True)
    for g in groups:
        mesh = meshes[g["name"]]
        body = mesh.get_editor_property("body_setup")
        complex_collision = body.get_editor_property("collision_trace_flag") == ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        if complex_collision != (g["name"] == "EclipseHall"):
            raise RuntimeError("Check collision for "+g["name"])
        box = mesh.get_bounding_box()
        for value, expected in zip((box.min, box.max), g["bounds"]):
            if (value-ue.Vector(*expected)).length() > .5:
                raise RuntimeError("Check import transform for "+g["name"])
    ue.log("ASHFARM_SANCTUM_READY EclipseHall and SunWheel")


if __name__ == "__main__":
    install()
