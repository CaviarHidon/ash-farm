"""UE PythonScript commandlet. Import the six buildings in three static sectors."""
import json
from pathlib import Path
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    source = ROOT/"ArtSource/Caldera/Territories"
    groups = json.loads((source/"layout.json").read_text(encoding="utf-8"))["groups"]
    assert {g["name"] for g in groups} == {"TerritorySanctum","TerritoryLens","TerritoryForge"}
    materials = {m: station.load(station.PACKAGE+"/Materials/M_"+m)
                 for m in {slot for g in groups for slot in g["materials"]}}
    meshes = station.import_meshes(groups, materials, scenery=True, source=source,
                                   folder=station.PACKAGE+"/Caldera", smooth=True)
    for g in groups:
        mesh = meshes[g["name"]]
        body = mesh.get_editor_property("body_setup")
        assert body.get_editor_property("collision_trace_flag")==ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        box = mesh.get_bounding_box()
        for value, expected in zip((box.min,box.max),g["bounds"]):
            if (value-ue.Vector(*expected)).length() > .5:
                raise RuntimeError("Unexpected import transform for "+g["name"])
    ue.log("ASHFARM_TERRITORIES_READY 6 accessible buildings")


if __name__=="__main__":
    install()
