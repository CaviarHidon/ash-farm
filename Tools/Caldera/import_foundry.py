"""UE PythonScript commandlet, import only the molten crab's articulated parts."""
from pathlib import Path
import json
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    source = ROOT/"ArtSource/Caldera/Foundry"
    groups = json.loads((source/"layout.json").read_text(encoding="utf8"))["groups"]
    names = {"Body", "Plume", "Heart"} | {p+k for p in ("Grip","Jaw","Fore","Mid","Rear") for k in "LR"}
    assert {g["name"] for g in groups} == {"Foundry_"+n for n in names}
    materials = {key:station.load(station.PACKAGE+"/Materials/M_"+key)
                 for key in {slot for g in groups for slot in g["materials"]}}
    meshes = station.import_meshes(groups, materials, source=source, folder=station.PACKAGE+"/Caldera",
                                   smooth=True)
    for g in groups:
        mesh = meshes[g["name"]]
        if len(mesh.get_editor_property("static_materials")) != len(g["materials"]):
            raise RuntimeError("Wrong material count on "+g["name"])
        bounds = mesh.get_bounding_box()
        for actual, expected in zip((bounds.min, bounds.max), g["bounds"]):
            if (actual-ue.Vector(*expected)).length() > .3:
                raise RuntimeError("Wrong bind pose on "+g["name"])
    ue.log("ASHFARM_FOUNDRY_READY %d articulated parts" % len(meshes))


if __name__=="__main__":
    install()
