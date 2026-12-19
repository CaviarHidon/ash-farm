"""Build isolated instance-compatible variants. Original Greyline and vendor materials stay intact."""
import unreal as u

lib = u.EditorAssetLibrary
edit = u.MaterialEditingLibrary
out = "/Game/0_/Farmstead/"
names = "bone steel dark concrete concrete_dark rust oxblood zinc wood warm glass leaf olive brass canvas paper rubber painted alluvium tread leaves crops".split()
for name in names:
    src = "/Game/0_/Warehouse/Greyline/Materials/M_"+name
    if name=="leaves":
        src="/Game/PolygonFarm/Materials/Misc/Mat_PolygonFarm_Leaves"
    if name=="crops":
        src="/Game/PolygonFarm/Materials/Mat_PolygonFarm_01_A"
    dest = out+"M_"+name
    mat = lib.load_asset(dest) if lib.does_asset_exist(dest) else lib.duplicate_asset(src, dest)
    assert mat
    if not isinstance(mat,u.Material):
        u.log("FARM_INSTANCE "+name)
        continue
    edit.set_material_usage(mat, u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    edit.recompile_material(mat)
    assert lib.save_loaded_asset(mat, False)
# Keep the shared team's lights untouched. Lower luminance for broad window panes.
for name, rgb, glow in [("pane", (.32,.125,.025), (.62,.245,.046)),
                        ("cell", (.033,.066,.112), (0,0,0)),
                        ("channel", (.055,.131,.154), (.008,.014,.018)),
                        ("moist", (.069,.033,.019), (0,0,0)),
                        ("tilled", (.148,.083,.046), (0,0,0))]:
    path = out+"M_"+name
    mat = lib.load_asset(path) if lib.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_"+name, out.rstrip("/"), u.Material, u.MaterialFactoryNew())
    edit.delete_all_material_expressions(mat)
    for y, color, prop in [(0,rgb,u.MaterialProperty.MP_BASE_COLOR), (220,glow,u.MaterialProperty.MP_EMISSIVE_COLOR)]:
        node = edit.create_material_expression(mat,u.MaterialExpressionConstant3Vector,-380,y)
        node.set_editor_property("constant",u.LinearColor(*color,1))
        edit.connect_material_property(node,"",prop)
    edit.set_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    edit.recompile_material(mat)
    assert lib.save_loaded_asset(mat, False)
u.log("FARM_READY")
