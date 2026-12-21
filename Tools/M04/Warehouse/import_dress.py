"""UE PythonScript commandlet. Install only the CC0 assets, their actors and the look."""
import json
import os
from pathlib import Path
import sys
import unreal as ue

root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
try:
    import import_station as imp
    import dress_buildings
    import ny_plan
finally:
    sys.path.pop(0)

ART=imp.ART/"StreetDress"
FOLDER="/Game/0_/Streetworks"
FINISH=FOLDER+"/Finishes"
M=imp.MAT
P=ue.MaterialProperty
S=ue.MaterialSamplerType
C=ue.TextureCompressionSettings


def maps(files):
    data={}
    for key,file in files.items():
        name=Path(file).stem
        path=FINISH+"/"+name
        kind=key.split("_")[0]
        if not imp.LIB.does_asset_exist(path) or os.getenv("ASHFARM_DRESS_RELOAD"):
            imp.TOOLS.import_asset_tasks([imp.import_task(ART/file,FINISH,name)])
        tex=imp.load(path)
        tex.set_editor_property("compression_settings",{"Base":C.TC_DEFAULT,"Normal":C.TC_NORMALMAP,
                                                         "Masks":C.TC_MASKS}[kind])
        tex.set_editor_property("srgb",kind=="Base")
        if kind=="Normal":
            # glTF tangent space is +Y. Unreal samples a DirectX normal.
            tex.set_editor_property("flip_green_channel",True)
        imp.save(tex)
        data[key]=tex
    return data


def surface(key,spec,textures):
    name="M_"+key
    path=FINISH+"/"+name
    mat=imp.load(path) if imp.LIB.does_asset_exist(path) else imp.TOOLS.create_asset(
        name,FINISH,ue.Material,ue.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    mat.set_editor_property("two_sided",spec["two_sided"])
    mat.set_editor_property("used_with_instanced_static_meshes",True)
    def node(cls,x,y,**options):
        v=M.create_material_expression(mat,cls,x,y)
        for option,value in options.items():
            v.set_editor_property(option,value)
        return v
    def link(v,out,target,pin):
        if not M.connect_material_expressions(v,out,target,pin):
            raise RuntimeError((key,out,pin))
    def use(v,out,attr):
        if not M.connect_material_property(v,out,attr):
            raise RuntimeError((key,out,attr))
    def sample(kind,sampler,y):
        return node(ue.MaterialExpressionTextureSample,-1130,y,texture=textures[spec[kind]],sampler_type=sampler)
    tint=list(spec["tint"])
    if key.startswith("TradeFacade"):
        tint=[v*f for v,f in zip(tint,(.76,.68,.56))]
    color=node(ue.MaterialExpressionConstant3Vector,-1120,-220,constant=ue.LinearColor(*tint,1.))
    if spec["color"]:
        mix=node(ue.MaterialExpressionMultiply,-750,-330)
        link(sample("color",S.SAMPLERTYPE_COLOR,-535),"RGB",mix,"A")
        link(color,"",mix,"B")
        color=mix
    if spec["vertex"]:
        mix=node(ue.MaterialExpressionMultiply,-490,-340)
        link(color,"",mix,"A")
        link(node(ue.MaterialExpressionVertexColor,-755,-118),"",mix,"B")
        color=mix
    if key.startswith("TradeBlock") and spec["color"]:
        # Preserve the supplier's atlas and layer fine mineral/oxide grain on
        # top of the large, otherwise blurry walls. No baked-in lighting.
        chalk=key.startswith(("TradeBlockRuin","TradeBlockFuel","TradeBlockShack"))
        slug="worn_asphalt" if chalk else "concrete_floor"
        tile=node(ue.MaterialExpressionTextureCoordinate,-1220,-850,coordinate_index=1)
        grain=node(ue.MaterialExpressionTextureSample,-970,-850,
            texture=imp.load(imp.PACKAGE+"/Textures/T_"+slug+"_color"),sampler_type=S.SAMPLERTYPE_COLOR)
        link(tile,"",grain,"UVs")
        value=node(ue.MaterialExpressionMultiply,-630,-810,const_b=11.5 if chalk else 1.58)
        link(grain,"R",value,"A")
        variation=node(ue.MaterialExpressionAdd,-407,-785,const_b=.29 if chalk else .365)
        link(value,"",variation,"A")
        blend=node(ue.MaterialExpressionMultiply,-180,-490)
        link(color,"",blend,"A")
        link(variation,"",blend,"B")
        color=blend
    use(color,"",P.MP_BASE_COLOR)
    if spec["normal"]:
        use(sample("normal",S.SAMPLERTYPE_NORMAL,36),"RGB",P.MP_NORMAL)
    packed=sample("orm",S.SAMPLERTYPE_MASKS,380) if spec["orm"] else None
    if spec["ao"]:
        use(packed,"R",P.MP_AMBIENT_OCCLUSION)
    for attr,factor,channel,y in ((P.MP_ROUGHNESS,spec["rough"],"G",382),
                                  (P.MP_METALLIC,spec["metal"],"B",576)):
        if not packed or factor==0:
            use(node(ue.MaterialExpressionConstant,-655,y,r=float(factor)),"",attr)
        elif factor==1:
            use(packed,channel,attr)
        else:
            mix=node(ue.MaterialExpressionMultiply,-655,y,const_b=float(factor))
            link(packed,channel,mix,"A")
            use(mix,"",attr)
    M.recompile_material(mat)
    imp.save(mat)
    return mat


def shop_lights(editor,actors):
    """Match the existing warm lintel strips at the farm's neighbouring shops."""
    from math import sin, cos, radians
    lamps={a.get_actor_label():a for a in actors if a.actor_has_tag("GreylineTradeLight")}
    sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
    try:
        import ny_access
        doors,_=ny_access.entrances()
    finally:
        sys.path.pop(0)
    placed=0
    for name,path in doors.items():
        kind=name.split()[-1]
        if not kind.startswith("row_"):
            continue
        door,inside=path[-2:]
        x,y,z=door
        if abs(x-624)>93 or abs(y+380)>124:
            continue
        yaw,_=ny_access.door_frame(kind,door,inside)
        theta=radians(yaw)
        # Aim away from the entrance. Emit from below the lamp, not from
        # inside the roof. Fade before the player reaches the next cross street.
        u,v,h=ny_plan.world(x+.34*sin(theta),y-.34*cos(theta),2.635)
        loc=ue.Vector(v,u,h)
        label=f"GL_ShopThreshold_{round(x*100)}_{round(y*100)}"
        light=lamps.pop(label,None) or editor.spawn_actor_from_class(ue.RectLight,loc)
        light.set_actor_label(label)
        light.set_folder_path("Greyline/New York/Shop lights")
        light.set_editor_property("tags",["GreylineTradeLight"])
        comp=light.get_component_by_class(ue.RectLightComponent)
        comp.set_mobility(ue.ComponentMobility.MOVABLE)
        light.set_actor_location_and_rotation(loc,ue.Rotator(pitch=-61,yaw=180-yaw),False,True)
        comp.set_editor_property("light_color",ue.Color(r=255,g=203,b=146,a=255))
        comp.set_editor_property("intensity_units",ue.LightUnits.LUMENS)
        comp.set_editor_property("cast_shadows",True)
        for prop,val in dict(intensity=495,source_width=152,source_height=6,attenuation_radius=475,
                             max_draw_distance=3600,max_distance_fade_range=1100,
                             volumetric_scattering_intensity=.18,indirect_lighting_intensity=.52).items():
            comp.set_editor_property(prop,float(val))
        placed+=1
    if lamps:
        raise RuntimeError("Review retired shop lights: "+str(list(lamps)))
    ue.log(f"DRESS_SHOP_LIGHTS {placed}")


def install():
    world=ue.EditorLoadingAndSavingUtils.load_map(imp.MAIN)
    editor=ue.get_editor_subsystem(ue.EditorActorSubsystem)
    before=imp.main_actors()
    original=imp.farm_snapshot(before)
    if not world or not original:
        raise RuntimeError("Expected populated Main")
    imp.tune_light(before)
    shop_lights(editor,before)
    sites=(*dress_buildings.SITES,*(("Tower",*row) for row in dress_buildings.TOWERS))
    existing={a.get_actor_label():a for a in before if a.actor_has_tag("GreylineTradeBlock")}
    for key,x,y,z,angle in sites:
        name=dress_buildings.PREFIX+key
        label=f"Greyline_{name}_{x:g}_{y:g}"
        mesh=imp.load(FOLDER+"/SM_"+name)
        u,v,h=ny_plan.world(x,y,z)
        loc=ue.Vector(v,u,h)
        actor=existing.pop(label,None) or editor.spawn_actor_from_class(ue.StaticMeshActor,loc)
        actor.set_actor_label(label)
        actor.set_folder_path("Greyline/New York/Dry Valley")
        actor.set_editor_property("tags",["GreylineTradeBlock"])
        actor.set_actor_location_and_rotation(loc,ue.Rotator(yaw=90-angle),False,True)
        comp=actor.static_mesh_component
        comp.set_static_mesh(mesh)
        comp.set_collision_profile_name("BlockAll")
        comp.set_editor_property("cast_shadow",True)
        comp.set_cull_distance(36000. if key=="Shack" else 72000.)
    if existing:
        raise RuntimeError("Review obsolete valley placements: "+str(list(existing)))
    if original!=imp.farm_snapshot(imp.main_actors()):
        raise RuntimeError("Farm actor changed while placing blocks")
    if not ue.EditorLoadingAndSavingUtils.save_map(world,imp.MAIN):
        raise RuntimeError("Cannot save Main")
    ue.log(f"DRESS_MAP {len(sites)} static meshes")


def main():
    manifest=json.loads((ART/"dress.json").read_text(encoding="utf8"))
    selected=set(os.getenv("ASHFARM_DRESS_MESHES","").split())
    if selected:
        rows=[g for g in manifest["groups"] if g["name"] in selected]
        if len(rows)!=len(selected):
            raise ValueError("Unknown mesh name")
        mats={k:imp.load(FINISH+"/M_"+k) for g in rows for k in g["materials"]}
        imp.import_meshes(rows,mats,scenery=True,source=ART,folder=FOLDER,smooth=True)
        ue.log("DRESS_READY "+str(sorted(selected)))
        return
    if not os.getenv("ASHFARM_DRESS_MAP_ONLY"):
        textures=maps(manifest["textures"])
        ue.log(f"DRESS_MAPS {len(textures)}")
        mats={k:surface(k,v,textures) for k,v in manifest["materials"].items()}
        ue.log(f"DRESS_MATERIALS {len(mats)}")
        if not os.getenv("ASHFARM_DRESS_FINISH_ONLY"):
            meshes=imp.import_meshes(manifest["groups"],mats,scenery=True,source=ART,folder=FOLDER,smooth=True)
            for g in manifest["groups"]:
                mesh=meshes[g["name"]]
                size=mesh.get_bounds().box_extent
                expected=[(b-a)*50 for a,b in zip(*g["bounds_m"])]
                if any(abs(a-b)>.2 for a,b in zip(expected,(size.x,size.y,size.z))):
                    raise RuntimeError((g["name"],expected,str(size)))
            ue.log(f"DRESS_MESHES {len(meshes)}")
    if not os.getenv("ASHFARM_DRESS_FINISH_ONLY"):
        install()
    ue.log("DRESS_READY")


if __name__=="__main__":
    main()
