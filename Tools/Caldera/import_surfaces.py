"""UE commandlet. Use the project's licensed scans, isolated to the Caldera package.

The first UV set is a metric projection from the Blender generators. All three scales
use mesh UVs, including on moving wings, rotating crowns, lifts and hand wheels.
"""
from pathlib import Path
import sys
import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(ROOT/"Tools/M04/Warehouse"))
import import_station as station

EDIT, LIB, TOOLS = station.MAT, station.LIB, station.TOOLS
FOLDER = station.PACKAGE+"/Caldera"
STONE, WALL, PLATE, RUST, SLAB = "cliff_side","concrete_wall_009","rusty_metal_sheet","rusty_metal_04","concrete_floor"
# Measured linear mean of the source scans. Bring each back to a neutral range before tinting.
MEAN={STONE:(.204,.084,.027), WALL:(.362,.324,.266), PLATE:(.188,.157,.087),
      RUST:(.094,.052,.031), SLAB:(.388,.241,.133)}
# Scan, substrate sRGB, roughness, metal, normal strength, colour variation, tiling, grit.
RECIPES={
    "basalt": (STONE,"544b47",.83,.02,.88,.69,.87,.16),
    "sandstone":(STONE,"b28761",.89,.01,.79,.64,1.08,.24),
    "shale":(STONE,"675550",.81,.02,.83,.62,1.14,.20),
    "gravel":("dry_ground_rocks","998266",.89,.01,.78,.85,1.29,.17),
    "soot":(STONE,"383235",.86,.02,.62,.47,1.26,.09),
    "ceramic":(WALL,"c4b8a3",.62,.04,.85,.94,1.27,.11),
    "concrete":(WALL,"aea797",.78,.01,.88,.9,.94,.15),
    "concrete_dark":(SLAB,"656564",.79,.02,.8,.88,.89,.12),
    "floor":(SLAB,"847972",.71,.03,.9,.80,1.12,.12),
    "shop_floor":(SLAB,"948881",.71,.04,.82,.75,1.27,.12),
    "dark":(PLATE,"35444b",.52,.61,.60,.73,.83,.07),
    "steel":(PLATE,"737e80",.40,.77,.49,.62,1.16,.06),
    "zinc":(PLATE,"afb1a2",.45,.72,.43,.52,1.26,.07),
    "painted":(PLATE,"4f7781",.53,.42,.62,.68,1.16,.08),
    "orange":(RUST,"ba5c25",.51,.28,.56,.52,1.08,.10),
    "brass":(RUST,"b88b56",.40,.74,.37,.31,1.17,.055),
    "rust":(RUST,"854b37",.71,.31,.77,.68,1.15,.14),
    "patina":(PLATE,"497e7b",.57,.46,.66,.74,.93,.09),
    "oxblood":(RUST,"893d31",.53,.29,.63,.72,.84,.08),
    "eclipse":(STONE,"30283d",.44,.26,.42,.52,1.32,.045),
    "geode":(STONE,"563869",.29,.29,.33,.47,1.64,.033),
    "jade":(STONE,"225b61",.32,.22,.37,.51,1.54,.033),
    "bone":(WALL,"b29a77",.60,.04,.76,.96,1.79,.07),
}


MEAN["dry_ground_rocks"]=(.305,.175,.074)


def asset(name,kind,factory):
    path=FOLDER+"/"+name
    if LIB.does_asset_exist(path):
        return station.load(path)
    obj=TOOLS.create_asset(name,FOLDER,kind,factory())
    if obj is None:
        raise RuntimeError(path)
    return obj


def tex(slug,channel):
    return station.load(station.PACKAGE+"/Textures/T_"+slug+"_"+channel)


def parent():
    mat=asset("M_Relic",ue.Material,ue.MaterialFactoryNew)
    # Migrating rays reuse the same skin on instanced meshes. Persist the vertex
    # factory usage so a packaged build need not auto-enable it in the editor.
    mat.set_editor_property("used_with_instanced_static_meshes",True)
    EDIT.delete_all_material_expressions(mat)

    def node(typ,x,y,**props):
        op=EDIT.create_material_expression(mat,getattr(ue,"MaterialExpression"+typ),x,y)
        for k,v in props.items():
            op.set_editor_property(k,v)
        return op

    def wire(src,dst,pin):
        op,out=src if isinstance(src,tuple) else (src,"")
        if not EDIT.connect_material_expressions(op,out,dst,pin):
            raise RuntimeError(str(op)+"."+out+" > "+str(dst)+"."+pin)

    def result(src,channel):
        op,out=src if isinstance(src,tuple) else (src,"")
        if not EDIT.connect_material_property(op,out,getattr(ue.MaterialProperty,"MP_"+channel)):
            raise RuntimeError(channel)

    def pair(typ,a,b,x,y):
        op=node(typ,x,y)
        wire(a,op,"A")
        if isinstance(b,(int,float)):
            op.set_editor_property("const_b",float(b))
        else:
            wire(b,op,"B")
        return op

    def mix(a,b,t,x,y):
        op=pair("LinearInterpolate",a,b,x,y)
        if isinstance(t,float):
            op.set_editor_property("const_alpha",t)
        else:
            wire(t,op,"Alpha")
        return op

    def scalar(name,v,x,y):
        return node("ScalarParameter",x,y,parameter_name=name,default_value=v)

    def colour(name,rgb,x,y):
        return node("VectorParameter",x,y,parameter_name=name,default_value=ue.LinearColor(*rgb,1))

    def mul(*args):
        return pair("Multiply",*args)

    def add(*args):
        return pair("Add",*args)

    def sample(slug,kind,uv,x,y,parameter=""):
        image=tex(slug,kind)
        typ={"normaldx":"NORMAL","color":"COLOR" if image.get_editor_property("srgb") else "LINEAR_COLOR",
             "orm":"MASKS"}[kind]
        options={"texture":image,"sampler_type":getattr(ue.MaterialSamplerType,"SAMPLERTYPE_"+typ)}
        if parameter:
            options["parameter_name"]=parameter
        op=node("TextureSampleParameter2D" if parameter else "TextureSample",x,y,**options)
        wire(uv,op,"UVs")
        return op

    uv=node("TextureCoordinate",-3380,0)
    axis=mul(uv,scalar("Scale",1.,-3320,190),-3030,0)
    col=sample(WALL,"color",axis,-2680,-830,"Diffuse")
    orm=sample(WALL,"orm",axis,-2680,110,"Packed")
    normal=sample(WALL,"normaldx",axis,-2680,760,"Relief")
    # Independently tiled mineral deposits break up repeated panels and darker joints.
    dust=sample("dry_ground_rocks","color",mul(uv,.193,-3040,-1420),-2680,-1420)
    grit=sample("dry_ground_rocks","normaldx",mul(axis,5.37,-3050,1280),-2680,1280)
    grain=sample("dry_ground_rocks","orm",mul(axis,5.37,-3050,1640),-2680,1640)
    inv=colour("Balance",(2.76,3.1,3.76),-2280,-644)
    albedo=mul((col,"RGB"),inv,-2020,-832)
    spread=mix(node("Constant",-2020,-1050,r=1.),albedo,scalar("Variation",.75,-2010,-582),-1750,-825)
    macro=add(mul((dust,"R"),.86,-2190,-1360),.71,-1800,-1340)
    tinted=mul(spread,colour("Pigment",(.31,.28,.25),-1740,-527),-1480,-831)
    # Grit catches on upward faces. This path does not feed back into the normal output.
    ws=node("PixelNormalWS",-1760,-1820)
    mask=node("ComponentMask",-1480,-1820,r=False,g=False,b=True,a=False)
    wire(ws,mask,"")
    up=node("Saturate",-1220,-1820)
    wire(mask,up,"")
    dusting=mul(mul(up,(dust,"R"),-970,-1460),scalar("Dust",.13,-950,-1250),-650,-1440)
    stone=node("Constant3Vector",-690,-1010,constant=ue.LinearColor(.30,.195,.113,1))
    result(mix(mul(tinted,macro,-1090,-819),stone,dusting,-340,-800),"BASE_COLOR")
    # The roughest parts hold insulating oxide. Preserve the worn metallic highlights.
    rough=add(mul((orm,"G"),.43,-1990,45),mul((grain,"R"),-.16,-1700,243),-1360,62)
    r=add(scalar("Roughness",.58,-1350,-129),rough,-1060,-9)
    cap=node("Clamp",-520,10,min_default=.19,max_default=.96)
    wire(add(r,-.17,-830,14),cap,"")
    result(cap,"ROUGHNESS")
    metal=mul(scalar("Metal",.1,-1140,468),add(mul((orm,"G"),-.38,-1720,389),1.15,-1410,390),-870,445)
    result(metal,"METALLIC")
    result(mul((orm,"R"),add(mul((grain,"R"),.58,-1540,702),.42,-1240,683),-835,658),"AMBIENT_OCCLUSION")
    flat=node("Constant3Vector",-2330,653,constant=ue.LinearColor(0,0,1,1))
    medium=mix(flat,(normal,"RGB"),scalar("Height",.67,-2300,990),-1900,843)
    grain_xy=mul((grit,"RGB"),node("Constant3Vector",-2210,1460,constant=ue.LinearColor(.19,.19,0,1)),-1890,1290)
    n=node("Normalize",-870,1110)
    wire(add(medium,grain_xy,-1400,1060),n,"")
    result(n,"NORMAL")
    EDIT.recompile_material(mat)
    station.save(mat)
    return mat


def recipe(master,key,spec):
    slug,rgb,r,m,h,v,s,d=spec
    mi=asset("MI_Relic_"+key,ue.MaterialInstanceConstant,ue.MaterialInstanceConstantFactoryNew)
    EDIT.set_material_instance_parent(mi,master)
    linear=[(int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4)]
    setters={"Pigment":linear,"Balance":[1/x for x in MEAN[slug]]}
    # In the installed 5.8.3 the setters unconditionally return false. Check actual values.
    for k,value in setters.items():
        EDIT.set_material_instance_vector_parameter_value(mi,k,ue.LinearColor(*value,1))
        read=EDIT.get_material_instance_vector_parameter_value(mi,k)
        if max(abs(a-b) for a,b in zip((read.r,read.g,read.b),value))>.0001:
            raise RuntimeError(key+"/"+k)
    for k,value in {"Roughness":r,"Metal":m,"Height":h,"Variation":v,"Scale":s,"Dust":d}.items():
        EDIT.set_material_instance_scalar_parameter_value(mi,k,value)
        if abs(EDIT.get_material_instance_scalar_parameter_value(mi,k)-value)>.0001:
            raise RuntimeError(key+"/"+k)
    for k,chan in {"Relief":"normaldx","Diffuse":"color","Packed":"orm"}.items():
        image=tex(slug,chan)
        EDIT.set_material_instance_texture_parameter_value(mi,k,image)
        if EDIT.get_material_instance_texture_parameter_value(mi,k)!=image:
            raise RuntimeError(key+"/"+k)
    EDIT.update_material_instance(mi)
    station.save(mi)
    return mi


def install():
    master=parent()
    instances={k:recipe(master,k,spec) for k,spec in RECIPES.items()}
    bind(instances,LIB.list_assets(FOLDER,recursive=False))


def rebind(names):
    """Restore existing Caldera finishes after a partial geometry-only import."""
    instances={k:station.load(FOLDER+"/MI_Relic_"+k) for k in RECIPES}
    bind(instances,[FOLDER+"/SM_"+name for name in names])


def bind(instances,paths):
    count=bindings=0
    for path in paths:
        if not path.split("/")[-1].startswith("SM_"):
            continue
        mesh=station.load(path)
        slots=list(mesh.get_editor_property("static_materials"))
        dirty=False
        for slot in slots:
            key=str(slot.material_slot_name)
            if key not in instances:
                continue
            bindings+=1
            if slot.material_interface!=instances[key]:
                slot.set_editor_property("material_interface",instances[key])
                dirty=True
        if dirty:
            mesh.set_editor_property("static_materials",slots)
            for i,slot in enumerate(slots):
                if mesh.get_material(i)!=slot.material_interface:
                    raise RuntimeError(f"Binding failed for {path} slot {i}")
            station.save(mesh)
            count+=1
    if not bindings:
        raise RuntimeError("No Caldera material slots found")
    ue.log(f"CALDERA_RELIEF_READY {bindings} bindings, {count} updated meshes")


if __name__=="__main__":
    install()
