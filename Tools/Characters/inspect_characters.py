from pathlib import Path
import bpy
import json

root=Path(r'D:\AshFarm\AshFarm-character-integrated')
result=[]
for name in ('Astronaut_CC0','SWAT_CC0'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(root/'ArtSource/Characters'/(name+'.glb')))
    armatures=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    bones=[]
    for a in armatures:
        bones.extend([b.name for b in a.data.bones])
    result.append({'name':name,'armatures':len(armatures),'meshes':len(meshes),'bones':bones,'mesh_names':[m.name for m in meshes]})
    print(name,'armatures',len(armatures),'meshes',len(meshes),'bones',len(bones))
(root/'ArtSource/Characters/inspection.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
