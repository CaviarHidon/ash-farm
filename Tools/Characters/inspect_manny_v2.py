from pathlib import Path
import unreal as ue
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
for path in ('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple.SKM_Manny_Simple','/Game/Characters/Mannequins/Meshes/SK_Mannequin.SK_Mannequin'):
    obj=ue.EditorAssetLibrary.load_asset(path)
    ue.log('MANNY_PROBE path='+path+' obj='+str(obj))
    if not obj: continue
    try:
        skel=obj.get_editor_property('skeleton')
        ue.log('MANNY_SKELETON '+str(skel))
        if skel:
            ref=skel.get_editor_property('reference_skeleton')
            names=ref.get_editor_property('raw_bone_names')
            out=root/'ArtSource/Characters'/(path.split('/')[-1].split('.')[0]+'-bones.txt')
            out.write_text('\n'.join(str(n) for n in names),encoding='utf-8')
            ue.log('MANNY_BONES_WRITTEN '+str(len(names)))
    except Exception as e:
        ue.log_error('MANNY_PROBE_ERROR '+repr(e))
