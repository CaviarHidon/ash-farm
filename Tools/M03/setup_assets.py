"""Reimport M03's CSV and configure the existing Main map.

Run in UE 5.8.4 with PythonScriptPlugin and EditorScriptingUtilities enabled.
This explicitly saves DT_Plants and Main; it does not save vendor assets.
"""
import pathlib
import unreal

root = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
csv_path = root / 'Content' / '0_' / 'Data' / 'Plants.csv'
table_path = '/Game/0_/Data/DT_Plants'
table = unreal.load_asset(table_path) if unreal.EditorAssetLibrary.does_asset_exist(table_path) else None
if not table:
    factory = unreal.DataTableFactory()
    factory.set_editor_property('struct', unreal.load_object(None, '/Script/AshFarm.PlantConfig'))
    table = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        'DT_Plants', '/Game/0_/Data', unreal.DataTable, factory)
assert table, 'Could not create the plant DataTable'
assert unreal.DataTableFunctionLibrary.fill_data_table_from_csv_file(table, str(csv_path)), 'CSV import failed'
assert set(map(str, unreal.DataTableFunctionLibrary.get_data_table_row_names(table))) == {'Carrot', 'Cabbage', 'Potato', 'Corn', 'Beet'}
table.get_editor_property('asset_import_data').scripted_add_filename(str(csv_path), 0, 'Plant definitions')
assert unreal.EditorAssetLibrary.save_loaded_asset(table), 'DataTable save failed'

world = unreal.EditorLoadingAndSavingUtils.load_map('/Game/0_/Maps/Main')
assert world
subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = subsystem.get_all_level_actors()
beds = sorted([a for a in actors if isinstance(a, unreal.PlantBed)], key=lambda a: a.get_editor_property('bed_id'))
assert len(beds) == 6, 'Expected the existing six M01 beds'
receivers = [a for a in actors if isinstance(a, unreal.M03HarvestReceiver)]
assert len(receivers) <= 1, 'Unexpected duplicate M03 receiver'
receiver = receivers[0] if receivers else subsystem.spawn_actor_from_class(
    unreal.M03HarvestReceiver, beds[0].get_actor_location() + unreal.Vector(0, 0, 150))
receiver.set_actor_label('M03_收获测试接收器_非正式仓库')
for bed in beds:
    index = bed.get_editor_property('bed_id')
    bed.set_editor_property('plant_config_table', table)
    bed.set_editor_property('seed_row', 'Carrot' if index % 2 == 0 else 'Cabbage')
    bed.set_editor_property('plant_on_begin_play', index in (0, 1))
    bed.set_editor_property('debug_harvest_receiver', receiver)
    bed.set_editor_property('debug_growth_seconds', 10.0)
assert unreal.EditorLoadingAndSavingUtils.save_map(world, '/Game/0_/Maps/Main'), 'Main save failed'
unreal.log('ASHFARM_M03_ASSETS_READY: DT_Plants, six original beds, one test receipt sink')
