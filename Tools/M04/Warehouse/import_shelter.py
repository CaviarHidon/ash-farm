"""Import the player-built shelter and its recipe without replacing Main."""
from pathlib import Path
import sys
import unreal as ue

root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0,str(root/"Tools/M04/Warehouse"))
try:
    import import_station as imp
finally:
    sys.path.pop(0)


def run():
    package = imp.PACKAGE
    materials = {path.rsplit("/M_",1)[1].split(".")[0]:imp.load(path)
                 for path in imp.LIB.list_assets(package+"/Materials") if "/M_" in path}
    mesh = imp.import_meshes([dict(name="FieldShelter",file="FieldShelter.fbx")],
                             materials,scenery=True)["FieldShelter"]
    # Inherit selection, damage, stock, footprint and protection from M06.
    # Only the actual metalwork and furnishings should block a walking pawn.
    asset = package+"/BP_FieldShelter"
    if imp.LIB.does_asset_exist(asset):
        bp = imp.load(asset)
    else:
        factory = ue.BlueprintFactory()
        factory.set_editor_property("parent_class",ue.FarmBuilding)
        bp = imp.TOOLS.create_asset("BP_FieldShelter",package,ue.Blueprint,factory)
    ue.BlueprintEditorLibrary.compile_blueprint(bp)
    defaults = ue.get_default_object(bp.generated_class())
    comp = defaults.get_editor_property("building_mesh")
    defaults.modify()
    comp.modify()
    comp.set_static_mesh(mesh)
    comp.set_collision_profile_name("BlockAllDynamic")
    comp.set_collision_enabled(ue.CollisionEnabled.QUERY_ONLY)
    bp.modify()
    ue.BlueprintEditorLibrary.compile_blueprint(bp)
    imp.save(bp)
    table = imp.load("/Game/0_/Data/DT_Buildings")
    source = root/"Content/0_/Data/Buildings.csv"
    library = ue.DataTableFunctionLibrary
    assert library.fill_data_table_from_csv_file(table,str(source))
    assert "Shelter" in map(str,library.get_data_table_row_names(table))
    imp.save(table)
    ue.log("ASHFARM_FIELD_SHELTER "+library.export_data_table_to_csv_string(table))


if __name__=="__main__":
    run()
