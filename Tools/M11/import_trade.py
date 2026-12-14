"""Import only M11's catalogue. Run in the editor after compiling AshFarmEditor."""
import csv
from pathlib import Path
import unreal as ue

root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
source = root / "Content/0_/Data/TradeItems.csv"
folder = "/Game/0_/Data"
path = folder + "/DT_TradeItems"
with source.open(encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.DictReader(stream))
keys = {r["Name"] for r in rows}
assert rows and len(keys) == len(rows) and all(r["Name"] == r["ResourceId"] for r in rows)
schema = ue.load_object(None, "/Script/AshFarm.TradeItemConfig")
assert schema, "Rebuild AshFarmEditor before running the importer"
lib = ue.EditorAssetLibrary
if lib.does_asset_exist(path):
    table = lib.load_asset(path)
    assert table.get_editor_property("row_struct") == schema, "Unexpected DataTable schema"
else:
    factory = ue.DataTableFactory()
    factory.set_editor_property("struct", schema)
    table = ue.AssetToolsHelpers.get_asset_tools().create_asset(
        "DT_TradeItems", folder, ue.DataTable, factory)
assert table and ue.DataTableFunctionLibrary.fill_data_table_from_csv_file(table, str(source))
assert set(map(str, ue.DataTableFunctionLibrary.get_data_table_row_names(table))) == keys
table.get_editor_property("asset_import_data").scripted_add_filename(str(source), 0, "Trade definitions")
assert lib.save_loaded_asset(table, False)
ue.log(f"ASHFARM_M11_CATALOGUE {len(rows)} items")
