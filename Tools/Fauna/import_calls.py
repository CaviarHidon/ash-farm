"""Import the original creature voices into the same cooked folder as their rigs."""
from pathlib import Path
import unreal

source = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
source = source / "ArtSource/Fauna/Frontier/Calls"
tasks = []
for name in ("S_MawWarn", "S_MawRoar", "S_VeilHum"):
    path = source / (name + ".wav")
    if not path.is_file():
        raise RuntimeError("Missing voice " + str(path))
    task = unreal.AssetImportTask()
    task.filename = str(path)
    task.destination_path = "/Game/0_/Fauna"
    task.destination_name = name
    task.automated = True
    task.replace_existing = True
    task.save = True
    tasks.append(task)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for task in tasks:
    clip = unreal.load_asset(task.destination_path + "/" + task.destination_name)
    if not isinstance(clip, unreal.SoundWave) or not task.get_editor_property("imported_object_paths"):
        raise RuntimeError("Failed to import " + task.filename)
    unreal.log("ASHFARM_CALL " + clip.get_name() + " " + str(clip.get_editor_property("duration")))
