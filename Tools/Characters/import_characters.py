from pathlib import Path
import unreal as ue

root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
assert root==Path(r'D:\AshFarm\AshFarm-character-integrated').resolve()
source=root/'ArtSource/Characters'
dest='/Game/0_/Characters'
lib=ue.EditorAssetLibrary
lib.make_directory(dest)
assets=ue.AssetToolsHelpers.get_asset_tools()

def import_one(name):
    ui=ue.FbxImportUI()
    ui.automated_import_should_detect_type=False
    ui.mesh_type_to_import=ue.FBXImportType.FBXIT_SKELETAL_MESH
    ui.import_mesh=True; ui.import_as_skeletal=True; ui.import_materials=False; ui.import_textures=False; ui.import_animations=False
    ui.skeleton=ue.EditorAssetLibrary.load_asset('/Game/Characters/Mannequins/Meshes/SK_Mannequin.SK_Mannequin')
    if not ui.skeleton: raise RuntimeError('Manny skeleton missing')
    data=ui.skeletal_mesh_import_data
    data.convert_scene=True; data.convert_scene_unit=True
    task=ue.AssetImportTask()
    task.filename=str(source/(name+'.fbx')); task.destination_path=dest; task.destination_name='SK_'+name
    task.automated=True; task.save=True; task.replace_existing=True; task.replace_existing_settings=True; task.options=ui; task.factory=ue.FbxFactory()
    assets.import_asset_tasks([task])
    mesh=lib.load_asset(dest+'/SK_'+name+'.SK_'+name)
    if not mesh: raise RuntimeError('Missing imported '+name)
    lib.save_loaded_asset(mesh,False)
    return mesh

report=[]
for name in ('Astronaut_CC0','SWAT_CC0'):
    mesh=import_one(name)
    report.append(name+'|'+str(mesh.get_bounds()))
(root/'ArtSource/Characters/import-report.txt').write_text('\n'.join(report),encoding='utf-8')
ue.log('CHARACTERS_IMPORTED '+str(len(report)))
