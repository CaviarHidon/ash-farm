"""Import Greyline J7 via the PythonScript commandlet. No map changes."""
import json
from pathlib import Path
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT / "Tools/M04/Warehouse"))
import import_station as station

SOURCE = ROOT / "ArtSource/Jetpack"
ASSETS = station.PACKAGE + "/Jetpack"


def exhaust_material(name, rgb):
    """Additive exhaust. Fade the grazing faces so overlapping jets keep a soft rim."""
    path = ASSETS + "/" + name
    mat = (station.load(path) if station.LIB.does_asset_exist(path)
           else station.TOOLS.create_asset(name, ASSETS, ue.Material, ue.MaterialFactoryNew()))
    editor = station.MAT
    editor.delete_all_material_expressions(mat)
    mat.set_editor_property("blend_mode", ue.BlendMode.BLEND_ADDITIVE)
    mat.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
    colour = editor.create_material_expression(mat, ue.MaterialExpressionConstant3Vector, -380, -160)
    colour.set_editor_property("constant", ue.LinearColor(*rgb,1.))
    fresnel = editor.create_material_expression(mat, ue.MaterialExpressionFresnel, -650, 120)
    soft = editor.create_material_expression(mat, ue.MaterialExpressionOneMinus, -380, 120)
    if not (editor.connect_material_expressions(fresnel,"",soft,"") and
            editor.connect_material_property(soft,"",ue.MaterialProperty.MP_OPACITY) and
            editor.connect_material_property(colour,"",ue.MaterialProperty.MP_EMISSIVE_COLOR)):
        raise RuntimeError("Could not connect "+name)
    editor.recompile_material(mat)
    station.save(mat)
    return mat


def install():
    spec = json.loads((SOURCE/"layout.json").read_text(encoding="utf8"))
    assert spec["exit_cm"]==[-13.5,13.5,-22.]
    groups = {g["name"]:g for g in spec["groups"]}
    frame, plume = groups["Jetpack_Frame"],groups["Jetpack_Plume"]
    metals = {key:station.load(station.PACKAGE+"/Materials/M_"+key) for key in frame["materials"]}
    exhaust = {"cyan":exhaust_material("M_J7_Exhaust",(.018,1.12,3.6)),
               "frost":exhaust_material("M_J7_Core",(2.7,4.8,5.8))}
    for group, materials in ((frame,metals),(plume,exhaust)):
        name = group["name"]
        mesh = station.import_meshes([group],materials,source=SOURCE,folder=ASSETS,smooth=True)[name]
        if len(mesh.get_editor_property("static_materials")) != len(group["materials"]):
            raise RuntimeError("Unexpected material slots for "+name)
        box = mesh.get_bounding_box()
        if group==frame:
            assert -23<box.min.x<-21 and -1<box.max.x<1 and 21<box.max.y<22 and -23<box.min.z<-21
        else:
            assert -39<box.min.z<-37 and 0<box.max.z<1 and 4<box.max.x<5
    ue.log("ASHFARM_JETPACK_READY 2 meshes")


if __name__=="__main__":
    install()
