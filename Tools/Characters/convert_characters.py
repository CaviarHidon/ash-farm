from pathlib import Path
import bpy

root=Path(r'D:\AshFarm\AshFarm-character-integrated')
out=root/'ArtSource/Characters'
for name in ('Astronaut_CC0','SWAT_CC0'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(out/(name+'.glb')))
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.context.scene.objects:
        if obj.type in {'MESH','ARMATURE'}:
            obj.select_set(True)
    bpy.context.view_layer.objects.active=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    target=out/(name+'.fbx')
    bpy.ops.export_scene.fbx(
        filepath=str(target),use_selection=True,object_types={'MESH','ARMATURE'},
        add_leaf_bones=False,primary_bone_axis='Y',secondary_bone_axis='X',
        axis_forward='-Y',axis_up='Z',apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=True,
        bake_anim=False,path_mode='COPY',embed_textures=True,
        mesh_smooth_type='FACE',colors_type='LINEAR')
    print('CHARACTER_FBX',name,target)
