"""UE PythonScript commandlet for the observatory guardian. Main is untouched."""
import json
from pathlib import Path
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    source = ROOT/"ArtSource/Caldera/Oracle"
    groups = json.loads((source/"layout.json").read_text(encoding="utf8"))["groups"]
    assert {g["name"] for g in groups} == {
        "Oracle_Bell", "Oracle_Lens", "Oracle_Lower", "Oracle_Beam",
        "Oracle_Outer", "Oracle_Inner", "Oracle_Stream"}
    keys = {key for g in groups for key in g["materials"]}
    materials = {key: station.load(station.PACKAGE+"/Materials/M_"+key) for key in keys}
    meshes = station.import_meshes(groups, materials, source=source,
                                   folder=station.PACKAGE+"/Caldera", smooth=True)
    for group in groups:
        mesh = meshes[group["name"]]
        if len(mesh.get_editor_property("static_materials")) != len(group["materials"]):
            raise RuntimeError("Wrong material slots: " + group["name"])
        box = mesh.get_bounding_box()
        for actual, expected in zip([box.min,box.max],group["bounds"]):
            if (actual-ue.Vector(*expected)).length() > .3:
                raise RuntimeError("Unexpected bounds: "+group["name"])
    ue.log("ASHFARM_ORACLE_READY %d meshes" % len(meshes))


def main():
    install()


if __name__ == "__main__":
    main()
