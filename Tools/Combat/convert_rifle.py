from pathlib import Path
import bpy
root=Path(r'D:\AshFarm\AshFarm-warzone')
src=root/'ArtSource/Combat/quaternius_assault_rifle.glb'
out=root/'ArtSource/Combat/QuaterniusAssaultRifle.fbx'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
for o in bpy.context.scene.objects:
    o.select_set(o.type=='MESH')
bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_tspace=False,bake_anim=False,path_mode='STRIP',mesh_smooth_type='FACE',colors_type='LINEAR')
print('RIFLE_FBX',out)
