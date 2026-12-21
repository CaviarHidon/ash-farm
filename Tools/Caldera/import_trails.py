"""UE PythonScript batch entry. Import one non-blocking territory scenery mesh."""
import json
from pathlib import Path
import sys
import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    source=ROOT/"ArtSource/Caldera/Trails"
    spec=json.loads((source/"trails.json").read_text(encoding="utf-8"))
    group,=spec["groups"]
    assert group["name"]=="TerritoryTrails"
    materials={}
    for key in group["materials"]:
        relief=station.PACKAGE+"/Caldera/MI_Relic_"+key
        materials[key]=station.load(relief if station.LIB.does_asset_exist(relief)
                                    else station.PACKAGE+"/Materials/M_"+key)
    mesh=station.import_meshes([group],materials,source=source,smooth=True,
                               scenery=False,folder=station.PACKAGE+"/Caldera")[group["name"]]
    body=mesh.get_editor_property("body_setup")
    if body and body.get_editor_property("collision_trace_flag")==ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        raise RuntimeError("Unexpected collision on TerritoryTrails")
    box=mesh.get_bounding_box()
    for actual,expected in zip((box.min,box.max),group["bounds"]):
        if (actual-ue.Vector(*expected)).length()>.5:
            raise RuntimeError("Check TerritoryTrails basin origin")
    ue.log("ASHFARM_TRAILS_READY")


if __name__=="__main__":
    install()
