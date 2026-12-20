"""Install shared static meshes in UE without changing or saving Main."""
import json
import os
from pathlib import Path
import sys
import unreal as ue

sys.path.insert(0,str(Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))/"Tools/M04/Warehouse"))
try:
    import import_station as imp
finally:
    sys.path.pop(0)


def main():
    folder="/Game/0_/Streetworks"
    source=imp.ART/"Streetworks"
    groups=json.loads((source/"streetworks.json").read_text(encoding="utf8"))["groups"]
    names=set(os.getenv("ASHFARM_STREET_PARTS","").split())
    unknown=names-{g["name"] for g in groups}
    if unknown:
        raise ValueError("Unknown Streetworks mesh names: "+str(sorted(unknown)))
    materials={}
    for key in sorted({k for g in groups for k in g["materials"]}):
        mat=imp.load(imp.PACKAGE+"/Materials/M_"+key)
        if not mat.get_editor_property("used_with_instanced_static_meshes"):
            mat.set_editor_property("used_with_instanced_static_meshes",True)
            imp.MAT.recompile_material(mat)
            imp.save(mat)
        materials[key]=mat
    selected=[dict(g,motion=True) for g in groups if not names or g["name"] in names
              or not imp.LIB.does_asset_exist(folder+"/SM_"+g["name"])]
    for start in range(0,len(selected),32):
        imp.import_meshes(selected[start:start+32],materials,scenery=True,source=source,folder=folder,smooth=True)
    for group in groups:
        mesh=imp.load(folder+"/SM_"+group["name"])
        if mesh.get_bounds().box_extent.length()<.5:
            raise RuntimeError(group["name"]+" has no usable geometry")
    ue.log(f"STREET_IMPORTED {len(selected)} models, {len(groups)} checked")


if __name__=="__main__":
    main()
