"""Blender must have produced Saved/Villa/parts.json first."""
import os,sys,json,runpy
from pathlib import Path
import unreal as ue

root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
import import_station as imp

def bake():
    if os.getenv("VILLA_SITE"):
        os.environ["MAPLE_TILE"]="NY_Fit_01_02"
        runpy.run_path(str(root/"Tools/Maple/site.py"))
    src=root/"Saved/Villa"
    folder="/Game/0_/Villa"
    imp.LIB.make_directory(folder)
    selected=os.getenv("VILLA_PARTS","").split()
    rows=json.loads((src/"parts.json").read_text())
    assert not set(selected)-{g["name"] for g in rows},selected
    for g in rows:
        if selected and g["name"] not in selected:continue
        materials={m:imp.load(imp.PACKAGE+"/Materials/M_WindowGlass" if m=="glass"
                              else "/Game/0_/Maple/M_Maple_"+m) for m in g["materials"]}
        imp.import_meshes([g],materials,scenery=True,source=src,folder=folder,smooth=True)
        ue.log("VILLA_ASSET "+g["name"])

if __name__=="__main__":
    bake()
