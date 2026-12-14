"""One-time conversion of the two source meshes to UE 5.8 with an isolated skeleton."""
import unreal
lib = unreal.EditorAssetLibrary
source = "/Game/PolygonFarm/Meshes/Characters/"
target = "/Game/0_/Workers/"


def clone(asset, name):
    dest = target + name
    if lib.does_asset_exist(dest):
        raise RuntimeError("Refusing to overwrite " + dest)
    result = lib.duplicate_asset(source + asset, dest)
    assert result
    return result


rig = clone("SK_Chr_Scarecrow_01_Skeleton", "SKEL_Field")
for gender in ("Male", "Female"):
    farmer = clone("SK_Chr_Farmer_" + gender + "_01", "SK_Field_" + gender)
    farmer.call_method("SetSkeleton", args=(rig,))
    assert farmer.get_editor_property("skeleton") == rig
    assert lib.save_loaded_asset(farmer, False)
assert lib.save_loaded_asset(rig, False)
unreal.log("GREYLINE_CONVERTED")
