"""UE PythonScript commandlet. Import only the two pulse tide overlays."""
import json
import sys
from pathlib import Path
import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    source = ROOT/"ArtSource/Caldera/Overgrowth"
    groups = json.loads((source/"overgrowth.json").read_text(encoding="utf-8"))["groups"]
    assert {g["name"] for g in groups} == {"RimGrowth", "RimVeins"}
    materials = {m: station.load(station.PACKAGE+"/Materials/M_"+m)
                 for m in {slot for g in groups for slot in g["materials"]}}
    for g in groups:
        solid = g["name"] == "RimGrowth"
        # import_meshes disables automatic collision. Only the structural mesh
        # opts into per-poly collision. The FX component also sets NoCollision.
        mesh = station.import_meshes([g], materials, source=source, scenery=solid,
                                     smooth=True, folder=station.PACKAGE+"/Caldera")[g["name"]]
        body = mesh.get_editor_property("body_setup")
        complex_flag = ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        if bool(body and body.get_editor_property("collision_trace_flag") == complex_flag) != solid:
            raise RuntimeError("Unexpected collision setup on "+g["name"])
        box = mesh.get_bounding_box()
        for value, expected in zip((box.min,box.max),g["bounds"]):
            if (value-ue.Vector(*expected)).length() > .5:
                raise RuntimeError("Check basin pivot on "+g["name"])
    ue.log("ASHFARM_OVERGROWTH_READY")


if __name__ == "__main__":
    install()
