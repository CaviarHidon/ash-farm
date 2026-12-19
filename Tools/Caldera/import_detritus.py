"""UE PythonScript batch entry for the two non-blocking Caldera detail layers."""
import json
from pathlib import Path
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    folder = ROOT/"ArtSource/Caldera/Detritus"
    groups = json.loads((folder/"detritus.json").read_text(encoding="utf-8"))["groups"]
    assert {g["name"] for g in groups} == {"RimFootings", "RimHyphae"}
    materials = {m: station.load(station.PACKAGE+"/Materials/M_"+m)
                 for m in {slot for g in groups for slot in g["materials"]}}
    # Non-scenery import skips complex collision. The spawning actor also sets
    # NoCollision, leaving shadow casting enabled for both static components.
    meshes = station.import_meshes(groups, materials, source=folder, smooth=True,
                                   scenery=False, folder=station.PACKAGE+"/Caldera")
    for g in groups:
        mesh = meshes[g["name"]]
        body = mesh.get_editor_property("body_setup")
        if body and body.get_editor_property("collision_trace_flag") == ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
            raise RuntimeError("Unexpected collision on "+g["name"])
        box = mesh.get_bounding_box()
        for value, expected in zip((box.min,box.max),g["bounds"]):
            if (value-ue.Vector(*expected)).length() > .5:
                raise RuntimeError("Check basin pivot on "+g["name"])
    ue.log("ASHFARM_DETRITUS_READY")


if __name__ == "__main__":
    install()
