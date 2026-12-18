from pathlib import Path
import unreal as ue
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
assert root==Path(r'D:\AshFarm\AshFarm-warzone').resolve()
source=root/'ArtSource/Combat/QuaterniusAssaultRifle.fbx'
folder='/Game/0_/Combat'
ue.EditorAssetLibrary.make_directory(folder)
options=ue.FbxImportUI()
options.automated_import_should_detect_type=False
options.mesh_type_to_import=ue.FBXImportType.FBXIT_STATIC_MESH
options.import_mesh=True; options.import_materials=False; options.import_textures=False; options.import_animations=False; options.import_as_skeletal=False
options.static_mesh_import_data.combine_meshes=True
options.static_mesh_import_data.convert_scene=True
options.static_mesh_import_data.convert_scene_unit=True
options.static_mesh_import_data.auto_generate_collision=True
item=ue.AssetImportTask(); item.filename=str(source); item.destination_path=folder; item.destination_name='SM_AssaultRifle'; item.automated=True; item.save=True; item.replace_existing=True; item.options=options; item.factory=ue.FbxFactory()
ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([item])
mesh=ue.EditorAssetLibrary.load_asset(folder+'/SM_AssaultRifle.SM_AssaultRifle')
assert mesh
ue.EditorAssetLibrary.save_loaded_asset(mesh,False)
(root/'combat-rifle-import.txt').write_text(str(mesh.get_bounds()),encoding='utf-8')
ue.log('COMBAT_RIFLE_READY')
