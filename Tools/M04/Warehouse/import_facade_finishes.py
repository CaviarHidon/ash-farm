"""UE editor import for the isolated building finishes.

Run build_facade_maps.py in regular Python first. In the editor execute this
module before an assets-only import_architecture run, after any Caldera
import_surfaces.rebind. No map, print atlas, shared prop or ground is rebuilt.
"""
import sys
from pathlib import Path

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(ROOT/"Tools/M04/Warehouse"))
try:
    import import_station as station
    from facade_finishes import brick_finishes, finishes
finally:
    sys.path.pop(0)

EDIT, LIB = station.MAT, station.LIB
CITY = station.PACKAGE+"/Materials"
FARM = "/Game/0_/Farmstead"
CALDERA = station.PACKAGE+"/Caldera"


def _finish(rgb,roughness,metallic=0,texture=None):
    return dict(color=tuple(channel/255 for channel in bytes.fromhex(rgb)),
                roughness=roughness, metallic=metallic, texture=texture)


def _asset(folder,name,cls,factory):
    path = folder+"/"+name
    if LIB.does_asset_exist(path):
        asset = station.load(path)
    else:
        asset = station.TOOLS.create_asset(name,folder,cls,factory())
    if not isinstance(asset,cls):
        raise RuntimeError("Missing or incompatible material "+path)
    return asset


def material(folder,key,spec,maps):
    """UE tangent-space maps. The second, oblique scale hides tile boundaries."""
    mat = _asset(folder,"M_"+key,ue.Material,ue.MaterialFactoryNew)
    mat.set_editor_property("used_with_instanced_static_meshes",True)
    EDIT.delete_all_material_expressions(mat)

    def node(kind,x,y,**props):
        op = EDIT.create_material_expression(mat,getattr(ue,"MaterialExpression"+kind),x,y)
        for prop,value in props.items():
            op.set_editor_property(prop,value)
        return op

    def wire(src,dst,pin):
        op,out = src if isinstance(src,tuple) else (src,"")
        if not EDIT.connect_material_expressions(op,out,dst,pin):
            raise RuntimeError(f"{key} connection failed at {dst}.{pin}")

    def result(src,channel):
        op,out = src if isinstance(src,tuple) else (src,"")
        if not EDIT.connect_material_property(op,out,getattr(ue.MaterialProperty,"MP_"+channel)):
            raise RuntimeError(key+"/"+channel)

    def pair(kind,a,b,x,y):
        op = node(kind,x,y)
        wire(a,op,"A")
        if isinstance(b,(float,int)):
            op.set_editor_property("const_b",float(b))
        else:
            wire(b,op,"B")
        return op

    def sample(slug,kind,uv,x,y):
        image = maps[slug,kind]
        sampler = {"color":"COLOR","normaldx":"NORMAL","orm":"MASKS"}[kind]
        if kind=="color" and not image.get_editor_property("srgb"):
            sampler = "LINEAR_COLOR"
        op = node("TextureSample",x,y,texture=image,
                  sampler_type=getattr(ue.MaterialSamplerType,"SAMPLERTYPE_"+sampler))
        wire(uv,op,"UVs")
        return op

    def vector(rgb,x,y):
        return node("Constant3Vector",x,y,constant=ue.LinearColor(*rgb,1))

    world = node("WorldPosition",-2950,0)

    def projected(a,b,scale,y):
        # Coordinates in centimetres. Unlike a cube UV, the repeat interval
        # stays constant across narrow battens and an entire shed wall.
        axes = []
        for i,v in enumerate((a,b)):
            t = y+240*i
            axis = vector([c/scale for c in v],-2650,t)
            axes.append(pair("DotProduct",world,axis,-2380,t))
        return pair("AppendVector",*axes,-2060,y+110)

    if folder==FARM:
        # The farms use fixed axis-aligned modular walls. Lay the timber on
        # its side to follow the original horizontal siding. An oblique axis
        # also gives roof panels both texture dimensions on shallow slopes.
        if key=="face_wood":
            # Eight boards per tile. The cottage lap centres are at world
            # Z = 16 + 26 * j, putting the first joint at 3 cm.
            repeat = 8 * 26
            uv = projected((0,0,-1),(1,1,0),repeat,-30)
            uv = pair("Add",uv,3./repeat,-1860,85)
        else:
            uv = projected((1,.94,.04),(.37,-.38,-1),172,-30)
    else:
        # The baked district UVs include the actual brick bond and must not
        # drift relative to the courses, lintels and exposed side returns.
        uv = node("TextureCoordinate",-1990,95)
    slug = spec["texture"]
    colour = sample(slug,"color",uv,-1670,-187)
    orm = sample(slug,"orm",uv,-1670,244)
    normal = sample(slug,"normaldx",uv,-1670,678)
    pigment = [.29+.71*station.srgb_to_linear(c) for c in spec["color"]]
    albedo = pair("Multiply",(colour,"RGB"),vector(pigment,-1380,-55),-1090,-205)
    # Mild, seam-free weathering. Both city brick tints retain the same
    # joint alignment. Using a different scale for mineral dust avoids a
    # visible checkerboard across the upper floors of large offices.
    cloud_uv = projected((.81,.62,-.183),(.22,-.38,-.915),1317,-831)
    cloud = sample("Face_cast","color",cloud_uv,-1660,-695)
    haze = pair("Multiply",(cloud,"R"),.62,-1335,-678)
    weight = pair("Add",haze,.78,-1080,-675)
    result(pair("Multiply",albedo,weight,-591,-215),"BASE_COLOR")
    result((orm,"R"),"AMBIENT_OCCLUSION")
    # Avoid pinprick white highlights at a grazing angle on the steel folds.
    floor = .34 if slug=="Face_metal" else .52
    result(pair("Max",(orm,"G"),floor,-765,175),"ROUGHNESS")
    result((orm,"B"),"METALLIC")
    result((normal,"RGB"),"NORMAL")
    EDIT.recompile_material(mat)
    station.save(mat)
    return mat


def _caldera(maps):
    # Only the three non-colliding architecture overlays. Keep M_Relic and
    # its original children intact for terrain, creatures and moving parts.
    # Inherit their three-scale pigment and dust, override relief and ORM.
    settings = {"basalt":("Face_stone",.85,.84),
                "concrete_dark":("Face_cast",.87,.82),
                "ceramic":("Face_cast",.71,.69),
                "steel":("Face_metal",.71,.51)}
    finishes_by_slot = {}
    for key,(slug,relief,roughness) in settings.items():
        parent = station.load(CALDERA+"/MI_Relic_"+key)
        instance = _asset(CALDERA,"MI_Facade_"+key,ue.MaterialInstanceConstant,
                          ue.MaterialInstanceConstantFactoryNew)
        EDIT.set_material_instance_parent(instance,parent)
        for name,channel in (("Relief","normaldx"),("Packed","orm")):
            tex = maps[slug,channel]
            EDIT.set_material_instance_texture_parameter_value(instance,name,tex)
            if EDIT.get_material_instance_texture_parameter_value(instance,name)!=tex:
                raise RuntimeError("Caldera map "+key+"/"+name)
        for name,value in (("Height",relief),("Roughness",roughness)):
            EDIT.set_material_instance_scalar_parameter_value(instance,name,value)
            if abs(EDIT.get_material_instance_scalar_parameter_value(instance,name)-value)>.0001:
                raise RuntimeError("Caldera parameter "+key+"/"+name)
        EDIT.update_material_instance(instance)
        station.save(instance)
        finishes_by_slot[key] = instance
    bound = 0
    for name in ("MasonryRelays","MasonryNave","MasonryCourts"):
        mesh = station.load(CALDERA+"/SM_"+name)
        slots = list(mesh.get_editor_property("static_materials"))
        changed = False
        for slot in slots:
            key = str(slot.material_slot_name)
            if key not in finishes_by_slot or (name=="MasonryRelays" and key=="ceramic"):
                continue  # Keep the white dial faces on the relay gauges.
            bound += 1
            if slot.material_interface!=finishes_by_slot[key]:
                slot.set_editor_property("material_interface",finishes_by_slot[key])
                changed = True
        if changed:
            mesh.set_editor_property("static_materials",slots)
            for i,slot in enumerate(slots):
                if mesh.get_material(i)!=slot.material_interface:
                    raise RuntimeError("Caldera slot "+name+"/"+str(i))
            station.save(mesh)
    if not bound:
        raise RuntimeError("Caldera exterior slots missing")
    return bound


def refresh_siding():
    """Refresh only the cottage siding graph using the installed texture set."""
    specs = finishes(_finish)
    maps = station.texture_assets({k:specs[k] for k in ("face_wood","face_concrete")},
                                  reuse=True)
    material(FARM,"face_wood",specs["face_wood"],maps)
    ue.log("FACADE_SIDING_PASS")


def main():
    specs = finishes(_finish)
    brick = brick_finishes(_finish)
    maps = station.texture_assets({**specs,**brick})
    for key,spec in {**specs,**brick}.items():
        material(CITY,key,spec,maps)
    for key,spec in specs.items():
        material(FARM,key,spec,maps)
    bound = _caldera(maps)
    ue.log(f"FACADE_FINISHES_PASS {len(maps)} maps / {len(specs)*2+len(brick)} "
           f"materials / {bound} Caldera slots")


if __name__=="__main__":
    main()
