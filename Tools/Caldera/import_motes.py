"""Tiny mesh particles animate on the GPU with independent phase and drift."""
import json
from pathlib import Path
import sys
import unreal as ue

ROOT=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(ROOT/"Tools/M04/Warehouse"))
import import_station as station

PACKAGE=station.PACKAGE+"/Caldera"
MAT=station.MAT


def material(name,index):
    asset=PACKAGE+"/M_"+name
    m=station.load(asset) if station.LIB.does_asset_exist(asset) else station.TOOLS.create_asset(
        "M_"+name,PACKAGE,ue.Material,ue.MaterialFactoryNew())
    MAT.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode",ue.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property("shading_model",ue.MaterialShadingModel.MSM_UNLIT)

    def node(typ,x,y,**attrs):
        op=MAT.create_material_expression(m,getattr(ue,"MaterialExpression"+typ),x,y)
        for k,v in attrs.items():
            op.set_editor_property(k,v)
        return op

    def wire(src,dst,key=""):
        if not MAT.connect_material_expressions(src,"",dst,key):
            raise RuntimeError(name+" wire "+key)

    def pair(typ,a,b,x,y):
        op=node(typ,x,y)
        wire(a,op,"A")
        if type(b)==float:
            op.set_editor_property("const_b",b)
        else:
            wire(b,op,"B")
        return op

    def output(src,key):
        if not MAT.connect_material_property(src,"",getattr(ue.MaterialProperty,"MP_"+key)):
            raise RuntimeError(name+" output "+key)

    speed=(.22,.16,.37)[index]
    wind=((-70,325,-19),(21,-15,142),(41,86,362))[index]
    rgb=((.54,.37,.19),(.23,.82,1.52),(3.8,.89,.16))[index]
    uv=node("TextureCoordinate",-2540,0)
    seed=node("ComponentMask",-2340,0,r=True,g=False,b=False,a=False)
    frequency=node("ComponentMask",-2340,273,r=False,g=True,b=False,a=False)
    wire(uv,seed)
    wire(uv,frequency)
    rate=pair("Add",pair("Multiply",frequency,speed*.7,-2080,279),speed,-1880,278)
    cycles=pair("Multiply",node("Time",-2110,542),rate,-1660,251)
    age=node("Frac",-1220,0)
    wire(pair("Add",cycles,seed,-1420,0),age)
    fade=node("Sine",-648,-260,period=2.)
    wire(age,fade)
    output(fade,"OPACITY")
    output(node("Constant3Vector",-361,-486,constant=ue.LinearColor(*rgb,1)),"EMISSIVE_COLOR")
    drift=pair("Multiply",age,node("Constant3Vector",-1080,284,constant=ue.LinearColor(*wind,1)),-675,107)
    curl=node("Sine",-855,580,period=1.)
    wire(pair("Add",age,frequency,-1110,603),curl)
    side=pair("Multiply",curl,node("Constant3Vector",-938,829,constant=ue.LinearColor(33.,14.,11.,1)),-640,587)
    output(pair("Add",drift,side,-335,171),"WORLD_POSITION_OFFSET")
    MAT.recompile_material(m)
    station.save(m)
    return m


def install():
    folder=ROOT/"ArtSource/Caldera/Motes"
    groups=json.loads((folder/"layout.json").read_text(encoding="utf-8"))
    slots={g["name"]:material(g["name"],index) for index,g in enumerate(groups)}
    station.import_meshes(groups,slots,source=folder,folder=PACKAGE,scenery=True)
    ue.log("CALDERA_MOTES_READY")


if __name__=="__main__":
    install()
