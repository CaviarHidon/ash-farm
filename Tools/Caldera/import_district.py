"""Optional batch entry. Set ASHFARM_CALDERA_PARTS to a comma-separated subset when iterating."""
import os
from pathlib import Path
import runpy
import unreal

root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))/"Tools/Caldera"
parts = ("sanctum","warden","rim","relays","drifter","blight","citadels","overgrowth","courts",
         "oracle","foundry","masonry","detritus","territories","trails","sentries","landforms","motes","surfaces")
for key in os.environ.get("ASHFARM_CALDERA_PARTS",",".join(parts)).split(","):
    if key not in parts:
        raise ValueError(key)
    runpy.run_path(str(root/("import_"+key+".py")),run_name="__main__")
unreal.log("CALDERA_BATCH_READY")
