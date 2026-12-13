"""Blender 4.3 background exporter for the environment. Run after build_station.py."""
import json
from pathlib import Path
import sys

import bpy
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import basin
from build_station import (ART, PALETTE, Station, bake_labels, build_material, collection,
                           export_part, finish, make_part)


LAND = {
    'alluvium': finish('dbc59e', .91, texture='dirt_aerial_03'),
    'gravel': finish('e8ccac', .9, texture='dry_ground_rocks'),
    'tarmac': finish('aca395', .87, texture='worn_asphalt'),
    'sandstone': finish('c69771', .90, texture='cliff_side'),
    'shale': finish('886d5e', .92, texture='cliff_side'),
    'basalt': finish('51504f', .95, texture='cliff_side'),
    'straw': finish('c89e61', .93), 'brush': finish('736943', .96),
    'bone': finish('b09a79', .87), 'bark': finish('554137', .9), 'ochre': finish('c29651', .85)
}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    folder = ART / 'Basin'
    folder.mkdir(parents=True,exist_ok=True)
    s = Station()
    basin.build(s)
    bake_labels(s)
    palette = {**PALETTE, **LAND}
    mats = {key:build_material(key, palette[key]) for key in sorted({m for g in s.groups.values() for m in g.slots})}
    coll = collection('Basin')
    groups = []
    for name,g in s.groups.items():
        obj = make_part(name,g,(0,0,0),coll,mats,{'alluvium':2250, 'sandstone':500,'shale':500,'basalt':500})
        if name.startswith('Basin'):
            # FBX takes linear vertex data. UE reads it with VertexColorImportOption.REPLACE.
            mesh = obj.data
            mesh.polygons.foreach_set("use_smooth", [True]*len(g.faces))
            color = mesh.color_attributes.new(name="Soil", type="FLOAT_COLOR", domain="POINT")
            color.data.foreach_set("color",[channel for x,y,_ in g.vertices for channel in basin.paint(x,y)])
            mesh.color_attributes.active_color_index = 0
        export_part(obj,[],folder)
        groups.append(dict(name=name,file=name+'.fbx',materials=g.slots))
    (folder/'basin.json').write_text(json.dumps(dict(units="cm",groups=groups,materials=LAND),indent=2),
                                     encoding='utf-8')
    print(f'BASIN_READY {len(groups)} meshes')


if __name__ == '__main__':
    main()
