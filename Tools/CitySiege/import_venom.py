"""Prepare the two independent luminous surfaces of the Spire Viper."""
import unreal as ue

folder='/Game/0_/Warehouse/Greyline/Materials'
assets=ue.AssetToolsHelpers.get_asset_tools()
edit=ue.MaterialEditingLibrary
library=ue.EditorAssetLibrary
for key,emit,reflect in [('M_ViperLime',(1.12,3.45,.052),(.295,.62,.008)),
                         ('M_ViperBile',(.19,.77,.004),(.13,.34,.019))]:
    asset=folder+'/'+key
    if library.does_asset_exist(asset):
        mat=library.load_asset(asset)
        edit.delete_all_material_expressions(mat)
    else:
        mat=assets.create_asset(key,folder,ue.Material,ue.MaterialFactoryNew())
    for p,c,y in ((ue.MaterialProperty.MP_EMISSIVE_COLOR,emit,25),(ue.MaterialProperty.MP_BASE_COLOR,reflect,-225)):
        value=edit.create_material_expression(mat,ue.MaterialExpressionConstant3Vector,-445,y)
        value.set_editor_property('constant',ue.LinearColor(*c,1.))
        assert edit.connect_material_property(value,'',p)
    gloss=edit.create_material_expression(mat,ue.MaterialExpressionConstant,-210,22)
    gloss.set_editor_property('r',.22)
    assert edit.connect_material_property(gloss,'',ue.MaterialProperty.MP_ROUGHNESS)
    edit.recompile_material(mat)
    assert library.save_loaded_asset(mat,False)
    ue.log('SPIRE '+asset)
