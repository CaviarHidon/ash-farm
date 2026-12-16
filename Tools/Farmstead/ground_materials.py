"""Build isolated instance-compatible variants. Original Greyline and vendor materials stay intact."""
import unreal as u

lib = u.EditorAssetLibrary
edit = u.MaterialEditingLibrary
out = "/Game/0_/Farmstead/"
names = ["gravel"]
for name in names:
    src = "/Game/0_/Warehouse/Greyline/Materials/M_"+name
    dest = out+"M_"+name
    mat = lib.load_asset(dest) if lib.does_asset_exist(dest) else lib.duplicate_asset(src, dest)
    assert mat
    if not isinstance(mat,u.Material):
        u.log("FARM_INSTANCE "+name)
        continue
    edit.set_material_usage(mat, u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    edit.recompile_material(mat)
    assert lib.save_loaded_asset(mat, False)
# Low saturation pigments for the courtyard, faded lane paint and sparse dry scrub.
for name, rgb, glow in [
    ("slate", (.195,.165,.138), (0,0,0)),
    ("silt", (.294,.241,.193), (0,0,0)),
    ("chalk", (.64,.49,.282), (0,0,0)),
    ("straw", (.32,.195,.069), (0,0,0)),
    ("wetstone", (.064,.054,.042), (0,0,0))]:
    path = out+"M_"+name
    mat = lib.load_asset(path) if lib.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_"+name, out.rstrip("/"), u.Material, u.MaterialFactoryNew())
    edit.delete_all_material_expressions(mat)
    for y, color, prop in [(0,rgb,u.MaterialProperty.MP_BASE_COLOR), (220,glow,u.MaterialProperty.MP_EMISSIVE_COLOR)]:
        node = edit.create_material_expression(mat,u.MaterialExpressionConstant3Vector,-380,y)
        node.set_editor_property("constant",u.LinearColor(*color,1))
        edit.connect_material_property(node,"",prop)
    rough = edit.create_material_expression(mat,u.MaterialExpressionConstant,-380,450)
    rough.set_editor_property("r", .18 if name == "wetstone" else .88)
    edit.connect_material_property(rough,"",u.MaterialProperty.MP_ROUGHNESS)
    edit.set_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    edit.recompile_material(mat)
    assert lib.save_loaded_asset(mat, False)
u.log("FARM_READY")
