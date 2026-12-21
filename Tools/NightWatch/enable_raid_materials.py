"""Run once in UE Python after reimporting the original Greyline materials."""
from pathlib import Path
import json
import unreal


def prepare_raid_materials():
    project = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
    layout = json.loads((project/"ArtSource/Infected/layout.json").read_text(encoding="utf8"))
    keys = {slot for group in layout["groups"]
            if group["name"].startswith(("Walker_", "Runner_", "Brute_"))
            for slot in group["materials"]}
    usage = "used_with_instanced_static_meshes"
    library = unreal.EditorAssetLibrary
    changed = []
    for key in sorted(keys):
        path = "/Game/0_/Warehouse/Greyline/Materials/M_" + key
        material = library.load_asset(path)
        if not isinstance(material, unreal.Material):
            raise RuntimeError("Missing infected material " + path)
        if material.get_editor_property(usage):
            continue
        # Persist the instancing vertex factory for cooked targets. The
        # original material graph, shading model and parameters stay intact.
        material.set_editor_property(usage, True)
        unreal.MaterialEditingLibrary.recompile_material(material)
        if not material.get_editor_property(usage) or not library.save_loaded_asset(material, False):
            raise RuntimeError("Could not enable instancing on " + path)
        changed.append(key)
    unreal.log("NIGHT_RAID_MATERIALS checked=%d changed=%s" % (len(keys), changed))


prepare_raid_materials()
