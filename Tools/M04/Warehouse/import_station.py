"""Run in the UE editor Python console or the PythonScript commandlet.

Imports ArtSource/Greyline and installs the station on Main. Set
ASHFARM_STATION_ASSETS_ONLY=1 to import meshes and materials in a content-only host.
ASHFARM_STATION_MAP_ONLY=1 installs the existing Blueprint on the team's Main map.
"""
import json
import os
from pathlib import Path

import unreal as ue


PROJECT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
ART = Path(os.environ.get("ASHFARM_STATION_ART", PROJECT / "ArtSource" / "Greyline"))
PACKAGE = "/Game/0_/Warehouse/Greyline"
MAIN = "/Game/0_/Maps/Main"
BP_PATH = PACKAGE + "/BP_Warehouse"
LABEL = "M04_Greyline_Warehouse"
GROUND_LABEL = "M04_Greyline_ServiceGround"
PLACEHOLDER = "Warehouse_M05_01"
LIB = ue.EditorAssetLibrary
MAT = ue.MaterialEditingLibrary
TOOLS = ue.AssetToolsHelpers.get_asset_tools()


def ue_position(value):
    # Measured using the same FBX options and an asymmetric (37,89,17) cm probe.
    return ue.Vector(value[0], -value[1], value[2])


def import_task(file, folder, name, options=None):
    task = ue.AssetImportTask()
    task.filename = str(file)
    task.destination_path = folder
    task.destination_name = name
    task.automated = True
    task.save = False
    task.replace_existing = True
    task.replace_existing_settings = True
    if options:
        task.options = options
        task.factory = ue.FbxFactory()
    return task


def save(asset):
    if not LIB.save_loaded_asset(asset, False):
        raise RuntimeError("Could not save " + asset.get_path_name())


def load(path):
    asset = LIB.load_asset(path)
    if not asset:
        raise RuntimeError("Missing asset " + path)
    return asset


def texture_assets(materials, reuse=False):
    textures = {}
    for slug in sorted({m["texture"] for m in materials.values() if m.get("texture")}):
        for kind in ("color", "normaldx", "orm"):
            name = "T_" + slug + "_" + kind
            source = ART / "Textures" / (slug + "_" + kind + ".jpg")
            if not source.is_file():
                raise RuntimeError("Missing texture source " + str(source))
            folder = PACKAGE + "/Textures"
            if reuse and LIB.does_asset_exist(folder + "/" + name):
                textures[slug, kind] = load(folder + "/" + name)
                continue
            TOOLS.import_asset_tasks([import_task(source, folder, name)])
            tex = load(folder + "/" + name)
            compression = {"color": ue.TextureCompressionSettings.TC_DEFAULT,
                           "normaldx": ue.TextureCompressionSettings.TC_NORMALMAP,
                           "orm": ue.TextureCompressionSettings.TC_MASKS}
            tex.set_editor_property("compression_settings", compression[kind])
            tex.set_editor_property("srgb", kind == "color")
            save(tex)
            textures[slug, kind] = tex
    return textures


def srgb_to_linear(x):
    return x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4


def make_material(key, spec, textures):
    name = "M_" + key
    folder = PACKAGE + "/Materials"
    path = folder + "/" + name
    mat = LIB.load_asset(path) if LIB.does_asset_exist(path) else TOOLS.create_asset(
        name, folder, ue.Material, ue.MaterialFactoryNew())
    if not mat:
        raise RuntimeError("Could not create " + path)
    MAT.delete_all_material_expressions(mat)
    if key == "glass":
        mat.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property("two_sided", True)

    def node(cls, x, y):
        return MAT.create_material_expression(mat, cls, x, y)

    def scalar(value, x, y):
        e = node(ue.MaterialExpressionConstant, x, y)
        e.set_editor_property("r", value)
        return e

    def connect(source, output, dest, pin):
        if not MAT.connect_material_expressions(source, output, dest, pin):
            raise RuntimeError("Invalid material connection: " + key + "/" + pin)

    def prop(source, output, dest):
        if not MAT.connect_material_property(source, output, dest):
            raise RuntimeError("Invalid material property: " + key + "/" + str(dest))

    def sampled(kind, sampler, y):
        e = node(ue.MaterialExpressionTextureSample, -860, y)
        # UE can detect desaturated fabric as linear on import.
        if kind == "color" and not textures[slug, kind].get_editor_property("srgb"):
            sampler = ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
        e.set_editor_property("texture", textures[slug, kind])
        e.set_editor_property("sampler_type", sampler)
        return e

    color = node(ue.MaterialExpressionConstant3Vector, -850, -280)
    slug = spec.get("texture")
    tint = [srgb_to_linear(v) for v in spec["color"][:3]]
    if key == "sidereal":
        # Opaque, depth-tested sphere and ring, lit by their baked atmospheric colours.
        mat.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
        mat.set_editor_property("two_sided", False)
        mat.set_editor_property("is_sky", False)
        stars = node(ue.MaterialExpressionVertexColor, -450, 30)
        prop(stars, "", ue.MaterialProperty.MP_EMISSIVE_COLOR)
        MAT.recompile_material(mat)
        save(mat)
        return mat
    if key == "alluvium":
        # UV0 covers 22.5 m. A non-integer ratio keeps the pebbles out of phase with larger marks.
        attr = node(ue.MaterialExpressionVertexColor, -1360, -570)
        uv = node(ue.MaterialExpressionTextureCoordinate, -1540, 450)
        uv.set_editor_property("u_tiling", 8.65)
        uv.set_editor_property("v_tiling", 8.65)

        def layer(kind, sampler, y):
            soil = sampled(kind, sampler, y)
            rock = node(ue.MaterialExpressionTextureSample, -860, y+245)
            rock.set_editor_property("texture", textures["dry_ground_rocks", kind])
            rock.set_editor_property("sampler_type", sampler)
            connect(uv, "", rock, "UVs")
            blend = node(ue.MaterialExpressionLinearInterpolate, -490, y)
            connect(soil, "RGB", blend, "A")
            connect(rock, "RGB", blend, "B")
            connect(attr, "R", blend, "Alpha")
            return blend

        color.set_editor_property("constant", ue.LinearColor(.95,1.11,1.34,1))
        light = node(ue.MaterialExpressionMultiply, -530, -280)
        connect(attr, "G", light, "A")
        connect(color, "", light, "B")
        base = node(ue.MaterialExpressionMultiply, -220, -180)
        connect(layer("color", ue.MaterialSamplerType.SAMPLERTYPE_COLOR, 0), "", base, "A")
        connect(light, "", base, "B")
        prop(base, "", ue.MaterialProperty.MP_BASE_COLOR)
        normal = node(ue.MaterialExpressionNormalize, -200, 520)
        connect(layer("normaldx", ue.MaterialSamplerType.SAMPLERTYPE_NORMAL, 510), "", normal, "")
        prop(normal, "", ue.MaterialProperty.MP_NORMAL)
        packed = layer("orm", ue.MaterialSamplerType.SAMPLERTYPE_MASKS, 1020)
        for channel, dest in (("r",ue.MaterialProperty.MP_AMBIENT_OCCLUSION),
                              ("g",ue.MaterialProperty.MP_ROUGHNESS)):
            mask = node(ue.MaterialExpressionComponentMask, -210, 960 if channel == "r" else 1170)
            for c in "rgba":
                mask.set_editor_property(c, c==channel)
            connect(packed, "", mask, "")
            prop(mask, "", dest)
        MAT.recompile_material(mat)
        save(mat)
        return mat
    if slug:
        strength = {"concrete":.48,"olive":.94,"shop_floor":.49,
                    "oxblood":.98,"patina":.97}.get(key,.71)
        tint = [1 - strength + strength * v for v in tint]
    color.set_editor_property("constant", ue.LinearColor(*tint, 1))
    base = color
    if slug:
        base = node(ue.MaterialExpressionMultiply, -360, -190)
        connect(sampled("color", ue.MaterialSamplerType.SAMPLERTYPE_COLOR, -50), "RGB", base, "A")
        connect(color, "", base, "B")
        prop(sampled("normaldx", ue.MaterialSamplerType.SAMPLERTYPE_NORMAL, 190), "RGB", ue.MaterialProperty.MP_NORMAL)
        orm = sampled("orm", ue.MaterialSamplerType.SAMPLERTYPE_MASKS, 410)
        prop(orm, "R", ue.MaterialProperty.MP_AMBIENT_OCCLUSION)
        prop(orm, "G", ue.MaterialProperty.MP_ROUGHNESS)
        prop(orm, "B", ue.MaterialProperty.MP_METALLIC)
    else:
        prop(scalar(spec["roughness"], -350, 90), "", ue.MaterialProperty.MP_ROUGHNESS)
        prop(scalar(spec["metallic"], -350, 220), "", ue.MaterialProperty.MP_METALLIC)
    prop(base, "", ue.MaterialProperty.MP_BASE_COLOR)
    if key == "glass":
        prop(scalar(.20, -310, 330), "", ue.MaterialProperty.MP_OPACITY)
    if spec.get("emission", 0) > 0:
        emission = node(ue.MaterialExpressionMultiply, -180, -470)
        connect(base, "", emission, "A")
        connect(scalar(spec["emission"], -510, -485), "", emission, "B")
        prop(emission, "", ue.MaterialProperty.MP_EMISSIVE_COLOR)
    MAT.recompile_material(mat)
    save(mat)
    return mat


def import_meshes(groups, materials, scenery=False, source=None, folder=None, smooth=False):
    # Legacy FBX puts each combined mesh into the verified x,-y,z coordinate system.
    ue.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    options = ue.FbxImportUI()
    options.automated_import_should_detect_type = False
    options.mesh_type_to_import = ue.FBXImportType.FBXIT_STATIC_MESH
    options.import_mesh = True
    options.import_as_skeletal = False
    options.import_animations = False
    options.import_materials = False
    options.import_textures = False
    data = options.static_mesh_import_data
    data.combine_meshes = True
    data.convert_scene = True
    data.convert_scene_unit = True
    data.force_front_x_axis = False
    data.transform_vertex_to_absolute = True
    data.auto_generate_collision = False
    if scenery:
        data.set_editor_property("vertex_color_import_option",ue.VertexColorImportOption.REPLACE)
        data.set_editor_property("generate_lightmap_u_vs",False)
    if smooth:
        data.normal_import_method = ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        data.set_editor_property("generate_lightmap_u_vs",False)
        data.one_convex_hull_per_ucx = True
    folder = folder or PACKAGE + "/Meshes"
    source = source or ART / ("Basin" if scenery else "Export")
    tasks = [import_task(source / group["file"], folder, "SM_" + group["name"], options) for group in groups]
    TOOLS.import_asset_tasks(tasks)
    meshes = {}
    for group in groups:
        mesh = load(folder + "/SM_" + group["name"])
        slots = mesh.get_editor_property("static_materials")
        if not slots:
            raise RuntimeError("No material slots on " + group["name"])
        # Commit one slot array per mesh. set_material for every slot forces
        # UE to rebuild distance fields repeatedly on large architectural parts.
        for slot in slots:
            key = str(slot.material_slot_name)
            if key not in materials:
                key = str(slot.imported_material_slot_name)
            if key not in materials:
                raise RuntimeError("Unmapped FBX material on " + group["name"] + ": " + key)
            slot.set_editor_property("material_interface", materials[key])
        mesh.set_editor_property("static_materials", slots)
        if scenery and "motion" not in group and group["name"] not in ("Scrub", "Meridian"):
            body = mesh.get_editor_property("body_setup")
            body.set_editor_property("collision_trace_flag",ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        save(mesh)
        meshes[group["name"]] = mesh
    return meshes


def create_blueprint(spec, meshes):
    if LIB.does_asset_exist(BP_PATH):
        bp = load(BP_PATH)
    else:
        factory = ue.BlueprintFactory()
        factory.set_editor_property("parent_class", ue.AshFarmWarehouse)
        bp = TOOLS.create_asset("BP_Warehouse", PACKAGE, ue.Blueprint, factory)
    if not bp:
        raise RuntimeError("Could not create warehouse Blueprint")
    bp.modify()
    ue.BlueprintEditorLibrary.compile_blueprint(bp)
    default = ue.get_default_object(bp.generated_class())
    default.modify()
    parts, boxes = [], []
    for group in spec["groups"]:
        part = ue.AshFarmStationPart()
        part.set_editor_property("part_id", group["name"])
        part.set_editor_property("mesh", meshes[group["name"]])
        part.set_editor_property("location", ue_position(group["pivot"]))
        parts.append(part)
        for solid in group.get("collision", []):
            box = ue.AshFarmStationBlocker()
            box.set_editor_property("part_id", group["name"])
            box.set_editor_property("center", ue_position(solid["center"]))
            box.set_editor_property("extent", ue.Vector(*[v / 2 for v in solid["size"]]))
            boxes.append(box)
    default.set_editor_property("station_parts", parts)
    default.set_editor_property("station_blockers", boxes)
    default.set_editor_property("station_markers", {ue.Name(k): ue_position(p) for k, p in spec["markers"].items()})
    default.rebuild_station_layout()
    save(bp)
    return bp


def main_actors():
    return list(ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors())


def farm_snapshot(actors):
    def ref(obj):
        return obj.get_path_name() if obj else None

    result = {}
    for actor in actors:
        details = ()
        if isinstance(actor, ue.PlantBed):
            details = (actor.get_editor_property("bed_id"), str(actor.get_editor_property("seed_row")),
                       actor.get_editor_property("plant_on_begin_play"), ref(actor.get_editor_property("plant_config_table")),
                       ref(actor.get_editor_property("debug_harvest_receiver")))
        elif isinstance(actor, ue.HandPump):
            details = (ref(actor.get_editor_property("debug_target_bed")),)
        elif actor.get_name() == "Floor_0":
            details = tuple(str(tag) for tag in actor.get_editor_property("tags"))
        elif not (isinstance(actor, (ue.M03HarvestReceiver, ue.PlayerStart)) or
                  actor.get_actor_label() == "FarmNavBounds_M05"):
            continue
        p, rot, scale = actor.get_actor_location(), actor.get_actor_rotation(), actor.get_actor_scale3d()
        result[actor.get_name()] = (actor.get_actor_label(), ref(actor.get_class()),
                                    (p.x, p.y, p.z, rot.pitch, rot.yaw, rot.roll, scale.x, scale.y, scale.z), details)
    return result


def install_indoor_lighting(editor, station, lights):
    """Only maintain the practicals owned by this station, including during a re-import."""
    prefix = "GL_Interior_"
    pose = station.get_actor_transform()
    keep = ue.AttachmentRule.KEEP_WORLD
    owned = {a.get_actor_label(): a for a in main_actors()
             if isinstance(a, ue.RectLight) and a.get_attach_parent_actor() == station
             and a.get_actor_label().startswith(prefix)}
    for light in lights:
        label = prefix + light["name"]
        loc = pose.transform_location(ue_position(light["loc"]))
        target = pose.transform_location(ue_position(light["aim"]))
        rot = ue.MathLibrary.find_look_at_rotation(loc, target)
        actor = owned.pop(label, None)
        if actor is None:
            actor = editor.spawn_actor_from_class(ue.RectLight, loc, rot)
            actor.set_actor_label(label)
            actor.set_folder_path("Greyline/Interior")
        comp = actor.get_component_by_class(ue.RectLightComponent)
        comp.set_mobility(ue.ComponentMobility.MOVABLE)
        actor.set_actor_location_and_rotation(loc, rot, False, True)
        if actor.get_attach_parent_actor() != station:
            actor.attach_to_actor(station, "", keep, keep, keep, False)
        comp.set_editor_property("intensity_units", ue.LightUnits.LUMENS)
        comp.set_editor_property("source_width", float(light["width"]))
        comp.set_editor_property("source_height", float(light["height"]))
        comp.set_editor_property("use_temperature", True)
        comp.set_editor_property("temperature", float(light["kelvin"]))
        comp.set_editor_property("attenuation_radius", float(light["radius"]))
        comp.set_editor_property("cast_shadows", True)
        comp.set_editor_property("volumetric_scattering_intensity", .58)
        comp.set_editor_property("intensity", float(light["lumens"]))
        comp.set_editor_property("max_draw_distance", 3600.0)
        comp.set_editor_property("max_distance_fade_range", 650.0)
    for obsolete in owned.values():
        editor.destroy_actor(obsolete)


def install_on_main(bp):
    world = ue.EditorLoadingAndSavingUtils.load_map(MAIN)
    if not world:
        raise RuntimeError("Could not load Main")
    actors = main_actors()
    beds = [a for a in actors if isinstance(a, ue.PlantBed)]
    wells = [a for a in actors if isinstance(a, ue.HandPump)]
    receivers = [a for a in actors if isinstance(a, ue.M03HarvestReceiver)]
    if (len(beds), len(wells), len(receivers)) != (6, 1, 1):
        raise RuntimeError("Main must load the six existing beds, original well and original M03 receiver")
    previous_farm = farm_snapshot(actors)
    editor = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    matches = [a for a in actors if a.get_actor_label() == LABEL]
    if len(matches) > 1 or (matches and matches[0].get_class() != bp.generated_class()):
        raise RuntimeError("The named station is ambiguous")
    # Replace only the original native M05 stand-in. Never delete a teammate's custom warehouse.
    others = [a for a in actors if isinstance(a, ue.AshFarmWarehouse) and a not in matches]
    if others and (len(others) != 1 or others[0].get_actor_label() != PLACEHOLDER or
                   others[0].get_class() != ue.AshFarmWarehouse.static_class()):
        raise RuntimeError("Unexpected warehouse on Main. Check its references before replacing it.")
    # The entrance faces -X toward the farm. The apron overlaps the original floor.
    position, facing = ue.Vector(1520, -1760, 16), ue.Rotator(yaw=90)
    station = matches[0] if matches else editor.spawn_actor_from_class(bp.generated_class(), position, facing)
    if not station:
        raise RuntimeError("Station did not spawn")
    station.set_actor_label(LABEL)
    station.set_actor_location_and_rotation(position, facing, False, True)
    station.rebuild_station_layout()
    if not station.get_components_by_tag(ue.StaticMeshComponent, "Shell"):
        raise RuntimeError("Warehouse layout not constructed; Main was not saved")
    # The new pedestrian ramp crosses the old edge. Underlap Floor_0 without
    # ever taking its construction traces or its FarmGround tag.
    grounds = [a for a in actors if a.get_actor_label() == GROUND_LABEL]
    if len(grounds) > 1:
        raise RuntimeError("Duplicate service ground")
    floor = next((a for a in actors if a.get_name() == "Floor_0"), None)
    if not floor:
        raise RuntimeError("Original Main floor missing")
    ground_pos = ue.Vector(1240, -1760, floor.get_actor_location().z - .6)
    ground = grounds[0] if grounds else editor.spawn_actor_from_class(ue.StaticMeshActor, ground_pos)
    ground.set_actor_label(GROUND_LABEL)
    ground.set_actor_location(ground_pos, False, True)
    ground.static_mesh_component.set_static_mesh(floor.static_mesh_component.static_mesh)
    ground.set_actor_scale3d(ue.Vector(2.4, 2.12, floor.get_actor_scale3d().z))
    for i in range(floor.static_mesh_component.get_num_materials()):
        ground.static_mesh_component.set_material(i, floor.static_mesh_component.get_material(i))
    if others and not editor.destroy_actor(others[0]):
        raise RuntimeError("Could not replace the M05 stand-in")
    if os.environ.get("ASHFARM_INTERIOR_ONLY") != "1" and (ART / "Basin" / "basin.json").is_file():
        install_basin(editor, floor, ground)
    lights = json.loads((ART / "Export" / "station.json").read_text(encoding="utf-8-sig")).get("lights", [])
    install_indoor_lighting(editor, station, lights)
    if farm_snapshot(main_actors()) != previous_farm:
        raise RuntimeError("Farm references changed while replacing the warehouse. Main was not saved.")
    if not ue.EditorLoadingAndSavingUtils.save_map(world, MAIN):
        raise RuntimeError("Saving Main failed")
    if not ue.EditorLoadingAndSavingUtils.load_map(MAIN):
        raise RuntimeError("Could not reopen saved Main")
    persisted = main_actors()
    if farm_snapshot(persisted) != previous_farm:
        raise RuntimeError("Saved Main differs in the preexisting farm setup")
    stations = [a for a in persisted if isinstance(a, ue.AshFarmWarehouse)]
    if (len(stations) != 1 or stations[0].get_actor_label() != LABEL or
            stations[0].get_class() != bp.generated_class() or
            not stations[0].get_components_by_tag(ue.StaticMeshComponent, "Shell")):
        raise RuntimeError("Saved Main did not restore the assembled station")
    fixtures = [a for a in persisted if isinstance(a, ue.RectLight)
                and a.get_actor_label().startswith("GL_Interior_") and a.get_attach_parent_actor() == stations[0]]
    if len(fixtures) != len(lights):
        raise RuntimeError("Main did not preserve the warehouse light attachments")
    ue.log("ASHFARM_GREYLINE_INTERIOR lights=%d" % len(fixtures))


def basin_spec():
    return json.loads((ART / "Basin" / "basin.json").read_text(encoding="utf-8"))


def install_basin(editor, floor, ground):
    # Preserve the template's collision, build area and all existing references.
    # Only the terrain is drawn. No grid, overlap or exposed slab edges.
    for support in (floor, ground):
        support.static_mesh_component.set_visibility(False, False)
        support.static_mesh_component.set_editor_property("cast_shadow", False)
    actors = main_actors()
    for group in basin_spec()["groups"]:
        name = group["name"]
        label = "Greyline_" + name
        mesh = load(PACKAGE + "/Meshes/SM_" + name)
        existing = [a for a in actors if a.get_actor_label() == label]
        if len(existing)>1 or (existing and not isinstance(existing[0],ue.StaticMeshActor)):
            raise RuntimeError("Conflicting scenery actor " + label)
        motion = group.get("motion")
        kind = ue.GreylineMovingMesh if motion else ue.StaticMeshActor
        x,y,z = motion["position"] if motion else (0,0,0)
        loc = ue.Vector(y,x,z)
        actor = existing[0] if existing else editor.spawn_actor_from_class(kind, loc)
        if actor.get_class() != kind.static_class():
            raise RuntimeError("Unexpected scenery class for " + label)
        actor.set_actor_label(label)
        actor.set_folder_path("Greyline/Basin/Motion" if motion else "Greyline/Basin")
        actor.set_actor_location_and_rotation(loc,ue.Rotator(yaw=90),False,True)
        comp = actor.static_mesh_component
        comp.set_static_mesh(mesh)
        comp.set_collision_profile_name("NoCollision")
        if motion:
            comp.set_mobility(ue.ComponentMobility.MOVABLE)
            actor.set_editor_property("local_axis",ue_position(motion["axis"]))
            actor.set_editor_property("degrees_per_second",float(motion["speed"]))
            actor.set_editor_property("lift_cm",float(motion["lift"]))
            actor.set_editor_property("period_seconds",float(motion["period"]))
        elif name not in ("Scrub","Meridian"):
            # Hit the actual surface for right-click travel. Only Floor_0 has FarmGround.
            comp.set_collision_profile_name("BlockAll")
        if name in ("Meridian","Meteors"):
            comp.set_editor_property("cast_shadow",False)
    install_site_lights(editor,actors)
    tune_light(actors)


def install_site_lights(editor,actors):
    # Recessed floodlights below the decks. Short falloffs keep the fields unchanged.
    rigs = (
        ("ArkCore",(-16150,-5000,615),(-15400,-5000,248),1720,690,145,175,255),
        ("ArkPort",(-13900,-5550,484),(-13800,-4990,295),1240,350,255,128,55),
        ("ArkStarboard",(-14770,-4450,493),(-14800,-5070,240),1090,378,96,218,255),
        ("Meteor", (13030,-12730,260),(12700,-12400,-320),1720,1450,191,108,255),
        ("Relief",(-17400,16090,1640),(-17300,15910,1200),860,232,121,245,255),
        ("Lift",(-16200,23600,2590),(-16200,22700,1200),2120,1580,255,151,78),
        ("Gate", (1200,16700,1280),(1200,16700,618),1800,960,82,201,255),
    )
    for name,(x,y,z),(u,v,w),radius,lumens,r,g,b in rigs:
        label = "GL_Site_" + name
        loc = ue.Vector(y,x,z)
        angle = ue.MathLibrary.find_look_at_rotation(loc,ue.Vector(v,u,w))
        actor = next((a for a in actors if a.get_actor_label()==label), None)
        if not actor:
            actor = editor.spawn_actor_from_class(ue.RectLight,loc,angle)
            actor.set_actor_label(label)
            actor.set_folder_path("Greyline/Basin/Light")
        comp = actor.get_component_by_class(ue.RectLightComponent)
        comp.set_mobility(ue.ComponentMobility.MOVABLE)
        actor.set_actor_location_and_rotation(loc,angle,False,True)
        comp.set_editor_property("intensity_units",ue.LightUnits.LUMENS)
        comp.set_editor_property("light_color",ue.Color(r,g,b,255))
        for key,value in dict(intensity=lumens,attenuation_radius=radius,
                              source_width=250,source_height=86,max_draw_distance=7400,
                              max_distance_fade_range=1900,volumetric_scattering_intensity=.6).items():
            comp.set_editor_property(key,float(value))


def tune_light(actors):
    for actor in actors:
        comp = actor.root_component
        if actor.get_name()=="DirectionalLight_0":
            actor.set_actor_rotation(ue.Rotator(pitch=-14,yaw=35),False)
            comp.set_editor_property("intensity",5.1)
            comp.set_editor_property("temperature",4940.)
            comp.set_editor_property("light_source_angle",2.1)
        elif actor.get_name()=="SkyLight_0":
            comp.set_editor_property("intensity",1.85)
            comp.set_editor_property("light_color",ue.Color(160,200,255,255))
        elif actor.get_name()=="SkyAtmosphere_0":
            comp.set_editor_property("mie_scattering_scale",.0036)
            comp.set_editor_property("rayleigh_scattering_scale",.049)
            comp.set_editor_property("sky_luminance_factor",ue.LinearColor(.47,.66,1.36,1.))
        elif actor.get_name()=="ExponentialHeightFog_0":
            actor.set_actor_location(ue.Vector(0,0,15),False,True)
            comp.set_editor_property("fog_density",.045)
            comp.set_editor_property("fog_height_falloff",.24)
            comp.set_editor_property("start_distance",1880.)
            comp.set_editor_property("fog_inscattering_luminance",ue.LinearColor(.18,.225,.39,1))
        elif actor.get_name()=="PostProcessVolume_2":
            settings = actor.get_editor_property("settings")
            settings.set_editor_property("vignette_intensity",.23)
            actor.set_editor_property("settings",settings)


def run():
    if os.environ.get("ASHFARM_STATION_MAP_ONLY") == "1":
        install_on_main(load(BP_PATH))
        ue.log("ASHFARM_GREYLINE_MAP_READY")
        return
    spec = json.loads((ART / "Export" / "station.json").read_text(encoding="utf-8-sig"))
    if spec["units"] != "cm" or not spec["groups"]:
        raise ValueError("The station manifest must contain centimetre assets")
    for folder in [PACKAGE, PACKAGE + "/Meshes", PACKAGE + "/Materials", PACKAGE + "/Textures"]:
        LIB.make_directory(folder)
    if os.environ.get("ASHFARM_STATION_LAYOUT_ONLY") == "1":
        meshes = {g["name"]: load(PACKAGE + "/Meshes/SM_" + g["name"]) for g in spec["groups"]}
        install_on_main(create_blueprint(spec, meshes))
        ue.log("ASHFARM_GREYLINE_LAYOUT_READY meshes=%d" % len(meshes))
        return
    basin = basin_spec() if (os.environ.get("ASHFARM_INTERIOR_ONLY") != "1" and
                             (ART / "Basin" / "basin.json").is_file()) else {}
    palette = {**spec["materials"], **basin.get("materials",{})}
    parts = set(os.environ.get("ASHFARM_STATION_PARTS","").split())
    textures = texture_assets(palette, reuse=bool(parts))
    materials = {}
    refresh = set(os.environ.get("ASHFARM_REFRESH_MATERIALS", "").split())
    for key,mat in palette.items():
        path = PACKAGE + "/Materials/M_" + key
        if parts and key not in refresh and LIB.does_asset_exist(path):
            materials[key] = load(path)
        else:
            materials[key] = make_material(key,mat,textures)
    def importing(g):
        return not parts or g["name"] in parts or not LIB.does_asset_exist(PACKAGE + "/Meshes/SM_" + g["name"])
    meshes = import_meshes([g for g in spec["groups"] if importing(g)], materials, smooth=True)
    for group in spec["groups"]:
        if group["name"] not in meshes:
            meshes[group["name"]] = load(PACKAGE + "/Meshes/SM_" + group["name"])
    if basin:
        import_meshes([g for g in basin["groups"] if importing(g)], materials, scenery=True)
    if os.environ.get("ASHFARM_STATION_ASSETS_ONLY") != "1":
        if parts and not parts.intersection(meshes):
            install_on_main(load(BP_PATH))
        else:
            install_on_main(create_blueprint(spec, meshes))
    ue.log("ASHFARM_GREYLINE_READY meshes=%d materials=%d textures=%d" %
           (len(meshes), len(materials), len(textures)))


if __name__ == "__main__":
    run()
