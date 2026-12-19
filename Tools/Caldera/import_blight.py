"""UE Python commandlet. Rebuild only the dedicated travelling pigment and the infestation."""
import json
from pathlib import Path
import sys
import unreal as ue

ROOT=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(ROOT/"Tools/M04/Warehouse"))
import import_station as station

PACKAGE=station.PACKAGE+"/Caldera"


def pulse():
    lib,edit=station.LIB,station.MAT
    path=PACKAGE+"/M_BlightPulse"
    mat=lib.load_asset(path) if lib.does_asset_exist(path) else station.TOOLS.create_asset(
        "M_BlightPulse",PACKAGE,ue.Material,ue.MaterialFactoryNew())
    edit.delete_all_material_expressions(mat)

    def node(cls,x,y,**props):
        e=edit.create_material_expression(mat,cls,x,y)
        for key,value in props.items():
            e.set_editor_property(key,value)
        return e

    def wire(src,dst,pin=""):
        if not edit.connect_material_expressions(src,"",dst,pin):
            raise RuntimeError("Pulse connection failed "+pin)

    def output(src,prop):
        if not edit.connect_material_property(src,"",prop):
            raise RuntimeError("Pulse output failed "+str(prop))

    uv=node(ue.MaterialExpressionTextureCoordinate,-1700,0)
    d=node(ue.MaterialExpressionComponentMask,-1500,0,r=True,g=False,b=False,a=False)
    wire(uv,d)
    t=node(ue.MaterialExpressionTime,-1700,235)
    clock=node(ue.MaterialExpressionMultiply,-1500,235,const_b=.36)
    wire(t,clock,"A")
    phase=node(ue.MaterialExpressionSubtract,-1240,15)
    wire(d,phase,"A")
    wire(clock,phase,"B")
    wave=node(ue.MaterialExpressionSine,-1050,15,period=1.)
    wire(phase,wave)
    positive=node(ue.MaterialExpressionSaturate,-850,15)
    wire(wave,positive)
    flash=node(ue.MaterialExpressionPower,-660,15,const_exponent=4.)
    wire(positive,flash,"Base")
    base=node(ue.MaterialExpressionConstant3Vector,-585,-327,constant=ue.LinearColor(.61,.018,.089,1))
    bright=node(ue.MaterialExpressionConstant3Vector,-585,-162,constant=ue.LinearColor(6.25,.78,.18,1))
    em=node(ue.MaterialExpressionLinearInterpolate,-325,-185)
    wire(base,em,"A")
    wire(bright,em,"B")
    wire(flash,em,"Alpha")
    output(em,ue.MaterialProperty.MP_EMISSIVE_COLOR)
    output(base,ue.MaterialProperty.MP_BASE_COLOR)
    edit.recompile_material(mat)
    station.save(mat)
    return mat


def install():
    source=ROOT/"ArtSource/Caldera/Blight"
    parts=json.loads((source/"blight.json").read_text(encoding="utf8"))
    materials={"current":pulse()}
    for m in {k for g in parts for k in g["materials"] if k!="current"}:
        materials[m]=station.load(station.PACKAGE+"/Materials/M_"+m)
    for g in parts:
        if g["name"] not in ("BlightGrove","BlightBridge","BlightFrame"):
            g["motion"]=True
    station.import_meshes(parts,materials,scenery=True,source=source,folder=PACKAGE,smooth=True)
    ue.log("CALDERA_BLIGHT_READY "+str(len(parts)))


if __name__=="__main__":
    install()
