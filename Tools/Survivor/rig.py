"""Export a local fitting guide from the player's own animation rig."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
stage=root/'Saved'/'Survivor'
stage.mkdir(exist_ok=True)
skin=u.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')
task=u.AssetExportTask()
task.object=skin
task.automated=True
task.prompt=False
task.replace_identical=True
task.filename=str(stage/'Guide.fbx')
task.exporter=u.SkeletalMeshExporterFBX()
task.options=u.FbxExportOption()
task.options.level_of_detail=False
task.options.collision=False
assert u.Exporter.run_asset_export_task(task)
u.log("Exported local rig guide")
