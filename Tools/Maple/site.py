"""Refresh the two existing district assets without changing map actors."""
import json,os
import sys
from pathlib import Path
import unreal as ue
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
import import_station as imp

for folder,name in (("Basin","NY_Brooklyn"),("Architecture",os.getenv("MAPLE_TILE","NY_Fit_02_02"))):
    if name=="NY_Brooklyn" and os.getenv("MAPLE_TRIM_ONLY"):
        continue
    folder=imp.ART/folder
    spec=json.loads((folder/(folder.name.lower()+".json")).read_text(encoding="utf8"))
    group=next(g for g in spec["groups"] if g["name"]==name)
    mats={m:imp.load(imp.PACKAGE+"/Materials/M_"+m) for m in group["materials"]}
    old=imp.load(imp.PACKAGE+"/Meshes/SM_"+name)
    for slot in old.get_editor_property("static_materials"):
        mats.setdefault(str(slot.material_slot_name),slot.material_interface)
    imp.import_meshes([group],mats,scenery=folder.name=="Basin",source=folder)
    ue.log("MAPLE_SITE "+name)
