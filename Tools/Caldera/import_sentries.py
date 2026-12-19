"""UE PythonScript commandlet. Import the nine patrol meshes without touching Main."""
import json
from pathlib import Path
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    source = ROOT/"ArtSource/Caldera/Sentries"
    groups = json.loads((source/"layout.json").read_text(encoding="utf8"))["groups"]
    # Pivots have to match AEclipseSentry::Configure even for an incremental export.
    bind = {"Lantern":[0,0,0],"LanternL":[12,-14,5],"LanternR":[12,14,5],
            "Prism":[0,0,0],"PrismRing":[0,0,7],"PrismFringe":[0,0,-12],
            "Ember":[0,0,0],"EmberL":[19,-15,9],"EmberR":[19,15,9]}
    assert {g["name"]:g["pivot"] for g in groups} == {"Sentry_"+k:p for k,p in bind.items()}
    keys = {key for g in groups for key in g["materials"]}
    materials = {key:station.load(station.PACKAGE+"/Materials/M_"+key) for key in keys}
    meshes = station.import_meshes(groups,materials,source=source,
                                    folder=station.PACKAGE+"/Caldera",smooth=True)
    for group in groups:
        mesh = meshes[group["name"]]
        if len(mesh.get_editor_property("static_materials")) != len(group["materials"]):
            raise RuntimeError("Unexpected material slots on "+group["name"])
        box = mesh.get_bounding_box()
        for actual, expected in zip([box.min,box.max],group["bounds"]):
            if (actual-ue.Vector(*expected)).length() > .3:
                raise RuntimeError("Unexpected mesh bounds on "+group["name"])
    ue.log("ASHFARM_SENTRIES_READY %d meshes" % len(meshes))


def main():
    install()


if __name__=="__main__":
    main()
