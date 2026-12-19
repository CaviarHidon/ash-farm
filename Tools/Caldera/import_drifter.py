"""UE PythonScript commandlet. Imports the four meshes and their ISM material variants."""
from pathlib import Path
import json
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def instanced_material(key):
    # Cook the instanced vertex factory without changing shared station materials.
    source = station.PACKAGE+"/Materials/M_"+key
    target = station.PACKAGE+"/Caldera/M_Drifter_"+key
    if station.LIB.does_asset_exist(target):
        mat = station.load(target)
    else:
        mat = station.LIB.duplicate_asset(source, target)
    if not mat or mat.get_path_name().split(".")[0] != target:
        raise RuntimeError("Missing local material variant "+target)
    mat.set_editor_property("used_with_instanced_static_meshes",True)
    station.MAT.recompile_material(mat)
    if not mat.get_editor_property("used_with_instanced_static_meshes"):
        raise RuntimeError("Instance usage was not applied to "+target)
    station.save(mat)
    return mat


def install():
    source = ROOT/"ArtSource/Caldera/Drifter"
    groups = json.loads((source/"layout.json").read_text(encoding="utf8"))["groups"]
    assert {g["name"] for g in groups} == {
        "Drifter_Mantle", "Drifter_Tail", "Drifter_FinL", "Drifter_FinR"}
    materials = {key: instanced_material(key)
                 for key in sorted({k for g in groups for k in g["materials"]})}
    meshes = station.import_meshes(groups,materials,source=source,
                                    folder=station.PACKAGE+"/Caldera",smooth=True)
    for g in groups:
        mesh = meshes[g["name"]]
        if len(mesh.get_editor_property("static_materials")) != len(g["materials"]):
            raise RuntimeError("Wrong material slots on "+g["name"])
        box = mesh.get_bounding_box()
        for actual, expected in zip([box.min,box.max],g["bounds"]):
            if (actual-ue.Vector(*expected)).length() > .3:
                raise RuntimeError("Unexpected mesh bounds on "+g["name"])
    ue.log("ASHFARM_DRIFTER_READY %d meshes" % len(meshes))


if __name__ == "__main__":
    install()
