"""Run with Unreal's PythonScript commandlet. Only writes /Game/0_/Fauna."""
from pathlib import Path
import json
import os
import unreal as ue


ART = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())) / "ArtSource/Fauna"
edition = os.environ.get("ASHFARM_FAUNA_SET")
if edition in ("Frontier", "Ranges"):
    ART = ART / edition
DEST = "/Game/0_/Fauna"
LIB = ue.EditorAssetLibrary


def load(path):
    asset = LIB.load_asset(path)
    if not asset:
        raise RuntimeError("Asset not found " + path)
    return asset


def run():
    spec = json.loads((ART/"rig.json").read_text(encoding="utf8"))
    keys = {name for row in spec["meshes"] for name in row["slots"]}
    materials = {key: load("/Game/0_/Warehouse/Greyline/Materials/M_" + key) for key in keys}
    ue.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    options = ue.FbxImportUI()
    options.automated_import_should_detect_type = False
    options.mesh_type_to_import = ue.FBXImportType.FBXIT_STATIC_MESH
    options.import_mesh = True
    options.import_as_skeletal = False
    options.import_materials = False
    options.import_textures = False
    options.import_animations = False
    data = options.static_mesh_import_data
    data.combine_meshes = True
    data.convert_scene = True
    data.convert_scene_unit = True
    data.force_front_x_axis = False
    data.transform_vertex_to_absolute = True
    data.auto_generate_collision = False
    if edition == "Ranges":
        data.normal_import_method = ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    data.set_editor_property("generate_lightmap_u_vs", False)
    tasks = []
    for row in spec["meshes"]:
        path = ART / "Export" / (row["name"] + ".fbx")
        if not path.is_file():
            raise RuntimeError("Missing source " + str(path))
        task = ue.AssetImportTask()
        task.filename = str(path)
        task.destination_path = DEST
        task.destination_name = "SM_" + row["name"]
        task.automated = True
        task.save = False
        task.replace_existing = True
        task.replace_existing_settings = True
        task.options = options
        task.factory = ue.FbxFactory()
        tasks.append(task)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for row, task in zip(spec["meshes"], tasks):
        name = task.destination_name
        mesh = load(DEST + "/" + name)
        if not task.get_editor_property("imported_object_paths"):
            raise RuntimeError("FBX import failed " + name)
        slots = mesh.get_editor_property("static_materials")
        if len(slots) != len(row["slots"]):
            raise RuntimeError("Slot mismatch " + name)
        for i, slot in enumerate(slots):
            key = str(slot.material_slot_name)
            if key not in materials:
                key = str(slot.imported_material_slot_name)
            mesh.set_material(i, materials[key])
        if not LIB.save_loaded_asset(mesh, False):
            raise RuntimeError("Cannot save " + name)
    ue.log("ASHFARM_FAUNA_READY %d meshes" % len(tasks))


run()
