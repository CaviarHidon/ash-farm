"""Refresh only the borough shell and trim that contained the old west ruin."""
import json
import sys
from pathlib import Path

import unreal as ue

root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
sys.path.insert(0, str(root / "Tools/M04/Warehouse"))
import import_station as imp
import ny_architecture
import ny_cedar
import ny_housing


def reimport(category, name):
    src = imp.ART / category
    spec = json.loads((src / (category.lower() + ".json")).read_text(encoding="utf8"))
    group = next(g for g in spec["groups"] if g["name"] == name)
    materials = {m: imp.load(imp.PACKAGE + "/Materials/M_" + m) for m in group["materials"]}
    mesh = imp.load(imp.PACKAGE + "/Meshes/SM_" + name)
    for slot in mesh.get_editor_property("static_materials"):
        materials.setdefault(str(slot.material_slot_name), slot.material_interface)
    imp.import_meshes([group], materials, scenery=True, source=src)
    ue.log("CEDAR_SITE " + name)


unit = next(u for u in ny_housing.inventory()[0][ny_cedar.LOT] if u.seed == ny_cedar.SEED)
assert unit.ruined and (ny_cedar.LOT, unit.seed) in ny_housing.RESTORED
reimport("Basin", "NY_Brooklyn")
reimport("Architecture", ny_architecture.tile(unit.x, unit.y)[0])
