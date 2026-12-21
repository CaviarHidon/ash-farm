"""UE PythonScript commandlet to import the forty infected joint meshes only."""
import json
from pathlib import Path
import sys
import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(ROOT/"Tools/M04/Warehouse"))
import import_station as station

SOURCE = ROOT/"ArtSource/Infected"
ASSETS = "/Game/0_/Combat/Infected"


def install():
    spec = json.loads((SOURCE/"layout.json").read_text(encoding="utf-8"))
    groups = spec["groups"]
    joints = spec["joints"]
    kinds = ("Walker","Runner","Spitter","Brute")
    parts = ("Torso","Head","ArmL","ArmR","ForearmL","ForearmR","ThighL","ThighR","ShinL","ShinR")
    assert set(joints)==set(parts)
    assert {g["name"] for g in groups}=={kind+"_"+part for kind in kinds for part in parts}
    keys = {key for g in groups for key in g["materials"]}
    materials = {key:station.load(station.PACKAGE+"/Materials/M_"+key) for key in keys}
    meshes = station.import_meshes(groups,materials,source=SOURCE,folder=ASSETS,smooth=True)
    for group in groups:
        name = group["name"]
        mesh = meshes[name]
        if len(mesh.get_editor_property("static_materials")) != len(group["materials"]):
            raise RuntimeError("Missing material slot on "+name)
        bounds = mesh.get_bounding_box()
        for actual, expected in zip((bounds.min,bounds.max), group["bounds"]):
            if (actual-ue.Vector(*expected)).length() > .1:
                raise RuntimeError("Joint origin or scale mismatch on "+name)
    ue.log("ASHFARM_INFECTED_READY %d joint meshes" % len(meshes))


if __name__=="__main__":
    install()
