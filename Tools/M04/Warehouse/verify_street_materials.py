"""Check rendered section materials against city FBX manifests in UE.

Run with -run=pythonscript. Set ASHFARM_REPAIR_CITY_SLOTS=1 to rebind only
mismatches on the active sections of the listed meshes. No map changes.
"""
import json
import os
from pathlib import Path
import sys

import unreal as ue

root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
try:
    import import_station as imp
finally:
    sys.path.pop(0)


def meshes():
    for layer in ("Basin","Architecture","Streetworks"):
        path=imp.ART/layer/(layer.lower()+".json")
        for row in json.loads(path.read_text(encoding="utf8"))["groups"]:
            if layer=="Basin" and not (row["name"].startswith("NY_") or row["name"]=="Starport"):
                continue
            package="/Game/0_/Streetworks" if layer=="Streetworks" else imp.PACKAGE+"/Meshes"
            asset=package+"/SM_"+row["name"]
            yield row,imp.load(asset) if imp.LIB.does_asset_exist(asset) else None


def verify():
    report=dict(meshes=0,sections=0,changed=[],failed=[])
    path=root/"Saved/Streetworks/materials.json"
    path.parent.mkdir(exist_ok=True,parents=True)
    repair=os.getenv("ASHFARM_REPAIR_CITY_SLOTS")=="1"
    ed=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem) or ue.get_default_object(ue.StaticMeshEditorSubsystem)
    for row,mesh in meshes():
        name=row["name"]
        if not mesh:
            report["failed"].append([name,"missing asset"])
            continue
        slots=list(mesh.get_editor_property("static_materials"))
        current={ed.get_lod_material_slot(mesh,0,i) for i in range(mesh.get_num_sections(0))}
        report["meshes"]+=1
        report["sections"]+=len(current)
        assignments={}
        for idx in sorted(current):
            if not 0<=idx<len(slots):
                report["failed"].append([name,"invalid section",idx])
                continue
            slot=slots[idx]
            imported=str(slot.get_editor_property("imported_material_slot_name"))
            if imported not in row["materials"]:
                report["failed"].append([name,"source not in manifest",imported])
                continue
            key=imp.surface_for_slot(slot,row)
            material=imp.load(imp.PACKAGE+"/Materials/M_"+key)
            if mesh.get_material(idx)!=material:
                record=[name,idx,str(slot.material_slot_name),imported,key]
                if repair:
                    assignments[idx]=material
                    slot.set_editor_property("material_interface",material)
                    report["changed"].append(record)
                else:
                    report["failed"].append(record)
        if assignments:
            mesh.set_editor_property("static_materials",slots)
            for idx,material in assignments.items():
                if mesh.get_material(idx)!=material:
                    raise RuntimeError(f"Unresolved material at {name} [{idx}]")
            imp.save(mesh)
            ue.log(f"SLOT_FIXED {name} {len(assignments)}")
    path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    ue.log("SLOT_CHECK "+str({k:len(v) if isinstance(v,list) else v for k,v in report.items()}))
    if report["failed"]:
        raise RuntimeError("City material mismatch. See "+str(path))


if __name__=="__main__":
    verify()
