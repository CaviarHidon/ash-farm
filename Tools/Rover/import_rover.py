"""Run via UE's PythonScript commandlet. Only imports the three rover meshes."""
import json
from pathlib import Path
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
import import_station as station

FOLDER = ROOT/"ArtSource/Rover"
ASSETS = station.PACKAGE + "/Rover"


def install():
    spec = json.loads((FOLDER/"layout.json").read_text(encoding="utf8"))
    groups = spec["groups"]
    assert {g["name"] for g in groups} == {"Rover_Body", "Rover_WheelL", "Rover_WheelR"}
    keys = {key for g in groups for key in g["materials"]}
    materials = {key: station.load(station.PACKAGE + "/Materials/M_" + key) for key in keys}
    meshes = station.import_meshes(groups, materials, source=FOLDER, folder=ASSETS, smooth=True)
    for g in groups:
        mesh = meshes[g["name"]]
        if len(mesh.get_editor_property("static_materials")) != len(g["materials"]):
            raise RuntimeError("Wrong material slot count: " + g["name"])
        box = mesh.get_bounding_box()
        for actual, expected in zip([box.min, box.max], g["bounds"]):
            delta = (actual - ue.Vector(*expected)).length()
            if delta > 0.3:
                raise RuntimeError(f"{g['name']} bounds differ by {delta:.2f} cm")
    ue.log("ASHFARM_ROVER_READY %d meshes" % len(meshes))


if __name__ == "__main__":
    install()
