"""Import the generated meshes, local finishes, collision and lamps into Main."""
from pathlib import Path
import os,sys,json,runpy
import unreal as ue
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
import import_station as imp
import ny_maple as lot
folder="/Game/0_/Maple"
src=root/"Saved/Maple"
M=imp.MAT
P=ue.MaterialProperty
S=ue.MaterialSamplerType

# UE samples these existing project maps in linear space. Wood and fabrics
# use the red channel for value variation under the vertex pigment.
FINISHES={
    "wood":("Face_timber",.495,.49,1.48),
    "plank":("Face_timber",.365,.38,1.88),
    "paint":("concrete_wall_009",.56,.883,.26),
    "plaster":("concrete_wall_009",.81,.87,.36),
    "stone":("Face_stone",.83,.40,1.55),
    "marble":("concrete_floor",.29,.78,.75),
    "shingle":("worn_asphalt",.86,.35,3.55),
    "linen":("rough_linen",.88,.34,1.87),
    "rug":("rough_linen",.935,.29,1.99),
    "leather":("rough_linen",.52,.63,.86),
    "leaf":(None,.73,1,0),
    "lawn":("dirt_aerial_03",.94,.18,1.92),
    "metal":(None,.315,1,0),
    "mirror":(None,.065,1,0),
    "glow":(None,.52,1,0),
    "fire":(None,.56,1,0),
}


def material(key):
    if key=="glass":
        return imp.load(imp.PACKAGE+"/Materials/M_WindowGlass")
    name="M_Maple_"+key
    path=folder+"/"+name
    mat=imp.load(path) if imp.LIB.does_asset_exist(path) else imp.TOOLS.create_asset(name,folder,ue.Material,ue.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    mat.set_editor_property("two_sided",key in ("leaf","linen","rug"))
    tex,rough,base,mult=FINISHES[key]
    def node(t,x,y,**props):
        n=M.create_material_expression(mat,t,x,y)
        for k,v in props.items():n.set_editor_property(k,v)
        return n
    def link(a,p,b,q):assert M.connect_material_expressions(a,p,b,q)
    def output(a,p,field):assert M.connect_material_property(a,p,field)
    def scalar(v,y):return node(ue.MaterialExpressionConstant,-345,y,r=float(v))
    def sample(suffix,y):
        asset=imp.load(imp.PACKAGE+"/Textures/T_"+tex+"_"+suffix)
        st=S.SAMPLERTYPE_NORMAL if suffix=="normaldx" else (
            S.SAMPLERTYPE_COLOR if asset.get_editor_property("srgb") else S.SAMPLERTYPE_LINEAR_COLOR)
        return node(ue.MaterialExpressionTextureSample,-1220,y,texture=asset,sampler_type=st)
    color=node(ue.MaterialExpressionVertexColor,-750,-460)
    if tex:
        k=node(ue.MaterialExpressionMultiply,-904,-188,const_b=float(mult))
        link(sample("color",-225),"R",k,"A")
        v=node(ue.MaterialExpressionAdd,-705,-182,const_b=float(base))
        link(k,"",v,"A")
        pigment=node(ue.MaterialExpressionMultiply,-400,-399)
        link(color,"",pigment,"A")
        link(v,"",pigment,"B")
        color=pigment
        normal=sample("normaldx",275)
        if key in ("paint","plaster","marble","wood","plank","leather","linen"):
            l=node(ue.MaterialExpressionLinearInterpolate,-776,360,const_alpha=.30 if key in ("paint","plaster","marble") else .67)
            link(node(ue.MaterialExpressionConstant3Vector,-1158,581,constant=ue.LinearColor(0,0,1,1)),"",l,"A")
            link(normal,"RGB",l,"B")
            output(l,"",P.MP_NORMAL)
        else:output(normal,"RGB",P.MP_NORMAL)
    output(color,"",P.MP_BASE_COLOR)
    if key in ("glow","fire"):
        light=node(ue.MaterialExpressionMultiply,-354,-110,const_b=2.15 if key=="glow" else 5.5)
        link(color,"",light,"A")
        output(light,"",P.MP_EMISSIVE_COLOR)
    if key=="leaf":
        bounce=node(ue.MaterialExpressionMultiply,-355,-109,const_b=.079)
        link(color,"",bounce,"A")
        output(bounce,"",P.MP_EMISSIVE_COLOR)
    output(scalar(rough,166),"",P.MP_ROUGHNESS)
    output(scalar(dict(metal=.62,mirror=.88).get(key,0),40),"",P.MP_METALLIC)
    M.recompile_material(mat)
    imp.save(mat)
    return mat


def lights():
    # Position above local finished floor, flux, radius (m), temperature.
    f,u=lot.FLOORS
    return {
        "Porch":((.63,-.467,2.24),235,2.8,2850),
        "Rear":((2.665,12.41,2.21),182,2.55,2900),
        "Coach":((5.95,5.76,2.30),136,2.23,2850),
        "PathL":((.42,-3.6,.421),51,1.12,2700),
        "PathR":((2.88,-5.37,.421),47,1.17,2700),
        "Hall":((1.81,2.77,f+2.44),269,3.45,3350),
        "Lounge":((-2.75,2.55,f+2.41),390,3.66,3400),
        "FloorLamp":((-.74,.846,f+1.283),108,1.88,2680),
        "Hearth":((-4.24,1.55,f+.56),121,1.83,1920),
        "Kitchen":((-2.21,9.22,f+1.905),437,3.92,3300),
        "Range":((-4.17,10.29,f+1.61),79,1.58,2850),
        "Table":((3.34,9,f+1.9),303,3.55,3040),
        "Stairs":((3.96,4.54,u+1.46),233,3.48,3200),
        "Landing":((-1.69,5.93,u+2.38),202,3.18,3160),
        "Suite":((-2.75,2.55,u+2.41),360,3.92,3350),
        "NightstandL":((-.183,1.25,u+1.193),93,1.74,2650),
        "NightstandR":((-.183,4.07,u+1.193),93,1.74,2650),
        "Pets":((1.91,2.35,u+2.4),219,2.98,3280),
        "Studio":((-2.83,9.29,u+2.48),382,3.38,3390),
        "StudioDesk":((-1.35,9.538,u+1.01),58,1.25,2710),
        "Linen":((.434,9.18,u+2.37),282,3.39,3150),
        "LinenRail":((.434,11.24,u+1.41),45,1.5,2670),
        "Vanity":((2.49,8.71,u+1.98),235,2.65,3200),
        "Bath":((3.49,10.59,u+2.45),191,2.94,3540),
    }


def install():
    rows=json.loads((src/"parts.json").read_text())
    selected=os.getenv("MAPLE_PARTS","").split()
    if not os.getenv("MAPLE_PLACE_ONLY"):
        imp.LIB.make_directory(folder)
        keys={m for g in rows if not selected or g["name"] in selected for m in g["materials"]}
        assert keys,selected
        materials={}
        for m in sorted(keys):
            path=folder+"/M_Maple_"+m
            materials[m]=imp.load(path) if selected and imp.LIB.does_asset_exist(path) else material(m)
        ue.log("MAPLE_SURFACES "+str(list(materials)))
        if not os.getenv("MAPLE_FINISH_ONLY"):
            for g in rows:
                if selected and g["name"] not in selected:continue
                imp.import_meshes([g],materials,scenery=True,source=src,folder=folder,smooth=True)
                ue.log("MAPLE_ASSET "+g["name"])
    if os.getenv("MAPLE_ASSETS_ONLY"):return
    runpy.run_path(str(root/"Tools/Villa/install.py"))["place"]()


if __name__=="__main__":
    install()
