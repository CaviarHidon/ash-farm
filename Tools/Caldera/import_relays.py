"""UE Python commandlet. Only imports the seven Caldera service meshes."""
import json
from pathlib import Path
import sys
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
sys.path.insert(0, str(root/"Tools/M04/Warehouse"))
import import_station as station


def install():
    folder = root/"ArtSource/Caldera/Relays"
    groups = json.loads((folder/"layout.json").read_text(encoding="utf8"))
    keys = {k for g in groups for k in g["materials"]}
    materials = {k: station.load(station.PACKAGE+"/Materials/M_"+k) for k in keys}
    station.import_meshes(groups, materials, scenery=True, source=folder, folder=station.PACKAGE+"/Caldera")
    unreal.log("CALDERA_RELAYS_READY")


if __name__ == "__main__":
    install()
