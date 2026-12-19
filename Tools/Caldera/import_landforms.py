"""UE PythonScript commandlet. Import assets only; no level or Blueprint changes."""
import json
import sys
from pathlib import Path

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    source = ROOT/"ArtSource/Caldera/Landforms"
    groups = json.loads((source/"landforms.json").read_text(encoding="utf-8"))["groups"]
    assert {g["name"] for g in groups} == {"DeltaBanks", "PrismRidge", "SlagFields"}
    materials = {m: station.load(station.PACKAGE+"/Materials/M_"+m)
                 for m in {slot for g in groups for slot in g["materials"]}}
    meshes = station.import_meshes(groups, materials, scenery=True, smooth=True, source=source,
                                   folder=station.PACKAGE+"/Caldera")
    for g in groups:
        mesh = meshes[g["name"]]
        body = mesh.get_editor_property("body_setup")
        assert body.get_editor_property("collision_trace_flag") == ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        box = mesh.get_bounding_box()
        for value, expected in zip((box.min, box.max), g["bounds"]):
            if (value-ue.Vector(*expected)).length() > 0.5:
                raise RuntimeError("Check import transform for "+g["name"])
    ue.log("ASHFARM_LANDFORMS_READY %d static sectors" % len(meshes))


if __name__ == "__main__":
    install()
