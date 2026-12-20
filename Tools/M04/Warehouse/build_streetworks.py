"""Blender -b --factory-startup --python-exit-code 2 --python build_streetworks.py"""
import hashlib
import json
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_architecture import PALETTE, LAND, FINISHES
from build_station import bake_labels, build_material, collection, export_part, make_part
from city_kit import City, SOURCE, MODULES


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
    # A partial export forces only named layers, but the manifest, reference
    # dimensions and world schedule must continue to describe the whole city.
    force=set(sys.argv[sys.argv.index("--")+1:]) if "--" in sys.argv else set()
    unknown=force-set(MODULES)
    if unknown:
        raise ValueError("Unknown Streetworks layers: "+str(sorted(unknown)))
    city=City().load()
    scales=city.projection_scales()
    scene=city.station
    bake_labels(scene)
    palette={**PALETTE,**LAND,**FINISHES}
    for key in ("old_paint","paper","tarmac","floor"):
        palette["spall_"+key]=palette[key]
    mats={key:build_material(key,palette[key]) for key in sorted({key for group in scene.groups.values() for key in group.slots})}
    SOURCE.mkdir(parents=True,exist_ok=True)
    coll=collection("Streetworks")
    manifest=SOURCE/"streetworks.json"
    previous={}
    if manifest.is_file():
        previous={g["name"]:g["profile"] for g in json.loads(manifest.read_text(encoding="utf8"))["groups"]}
    groups=[]
    updated=[]
    for name,g in sorted(scene.groups.items()):
        digest=hashlib.sha256(repr((g.vertices,g.faces,g.indices,g.slots,getattr(g,"face_uvs",{}))).encode())
        if hasattr(g,"coverage"):
            digest.update(repr(g.coverage).encode())
        projection=(1,1,1)
        if any(palette[key].get("texture") or key.startswith("spall_") for key in g.slots):
            projection=scales.get(name,projection)
        if projection!=(1,1,1):
            digest.update(repr(projection).encode())
        profile=digest.hexdigest()
        groups.append(dict(name=name,file=name+".fbx",layer=city.origins[name],materials=g.slots,
                           triangles=sum(len(f)-2 for f in g.faces),profile=profile))
        if city.origins[name] not in force and previous.get(name)==profile and (SOURCE/(name+".fbx")).exists():
            continue
        obj=make_part(name,g,(0,0,0),coll,mats,smooth=True,projection=projection)
        if hasattr(g,"coverage"):
            mesh=obj.data
            attr=mesh.color_attributes.new(name="Coverage",type="FLOAT_COLOR",domain="POINT")
            attr.data.foreach_set("color",[v for i in range(len(mesh.vertices))
                                           for v in (g.coverage.get(i,1.),0.,0.,1.)])
            mesh.color_attributes.active_color_index=0
        export_part(obj,[],SOURCE)
        updated.append(name)
        mesh=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)
    manifest.write_text(json.dumps(dict(units="cm",groups=groups),indent=2)+"\n",encoding="utf8")
    city.write()
    print("STREET_MODELS",len(groups),"changed",len(updated),"triangles",sum(g["triangles"] for g in groups))
    print("STREET_CHANGED"," ".join(updated))


if __name__=="__main__":
    main()
