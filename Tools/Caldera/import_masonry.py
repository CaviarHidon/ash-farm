"""Import non-blocking architectural fittings. Existing doors and floors retain collision."""
import json
from pathlib import Path
import sys

import unreal as ue

ROOT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
import import_station as station


def install():
    folder = ROOT/"ArtSource/Caldera/Masonry"
    groups = json.loads((folder/"layout.json").read_text(encoding="utf8"))["groups"]
    assert {g["name"] for g in groups} == {"MasonryNave", "MasonryRelays", "MasonryCourts"}
    materials = {key: station.load(station.PACKAGE+"/Materials/M_"+key)
                 for key in {slot for g in groups for slot in g["materials"]}}
    meshes = station.import_meshes(groups,materials,source=folder,folder=station.PACKAGE+"/Caldera",
                                   smooth=True)
    for g in groups:
        mesh = meshes[g["name"]]
        bounds = mesh.get_bounding_box()
        for actual, expected in zip((bounds.min, bounds.max), g["bounds"]):
            if (actual-ue.Vector(*expected)).length() > .5:
                raise RuntimeError("Unexpected import axes on "+g["name"])
    ue.log("ASHFARM_MASONRY_READY %d non-blocking overlays" % len(meshes))


if __name__=="__main__":
    install()
