"""Import only the player lodge props. Run after lodge.py, with the editor closed."""
import sys
from pathlib import Path
import unreal as ue

root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(root / "Tools/M04/Warehouse"))
from import_station import import_meshes

folder = "/Game/0_/Farmstead"
names = "wood rust brass bone dark olive oxblood zinc leaf warm canvas paper cell slate steel".split()
materials = {key: ue.load_asset(folder+"/M_"+key) for key in names}
assert all(materials.values())
meshes = import_meshes([dict(name="Lodge", file="SM_Lodge.fbx")], materials,
                       source=root/"Saved/Lodge", folder=folder, smooth=True)
ue.log("LODGE_OK "+str(meshes["Lodge"].get_bounding_box()))
