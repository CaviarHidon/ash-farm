"""Blender background export for the city detail tiles. No gameplay collision."""
from pathlib import Path
import argparse
import sys
import json
import bpy

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_basin import LAND
from facade_finishes import brick_finishes, finishes
from build_station import (ART,PALETTE,Station,bake_labels,build_material,
                           collection,export_part,finish,make_part)
import ny_architecture
import ny_glazing


FINISHES = {
    **brick_finishes(finish),
    "sash":finish("ffe9db",.47,texture="NY_print"),
    "street_print":finish("fff7ed",.67,emission=.22,texture="NY_print")
}
FINISHES.update(finishes(finish))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--tiles",nargs="+")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
    scene=Station()
    scene.glazing=ny_glazing.Schedule()
    ny_architecture.build(scene)
    bake_labels(scene)
    palette={**PALETTE,**LAND,**FINISHES}
    mats={key:build_material(key,palette[key]) for key in sorted({key for group in scene.groups.values() for key in group.slots})}
    dest=ART/"Architecture"
    dest.mkdir(parents=True,exist_ok=True)
    coll=collection("Architecture")
    groups=[]
    selected=set(args.tiles or scene.groups)
    if not selected<=scene.groups.keys():
        raise ValueError("Invalid tile name")
    for name,g in sorted(scene.groups.items()):
        pivot=scene.pivots[name]
        tris=sum(len(f)-2 for f in g.faces)
        groups.append(dict(name=name,file=name+".fbx",position=list(pivot),
                           materials=g.slots,triangles=tris))
    manifest_path=dest/"architecture.json"
    if args.tiles:
        previous=json.loads(manifest_path.read_text(encoding="utf-8"))
        old={g["name"]:g for g in previous["groups"]}
        if set(old)!=set(scene.groups) or previous["tile_metres"]!=ny_architecture.TILE:
            raise ValueError("Tile layout changed. Rebuild all architecture tiles.")
        for spec in groups:
            name=spec["name"]
            if name not in selected and (old[name]!=spec or not (dest/spec["file"]).is_file()):
                raise ValueError(f"Missing or changed tile {name}. Include it in --tiles or rebuild all.")
    for spec in groups:
        name=spec["name"]
        if name not in selected:
            continue
        obj=make_part(name,scene.groups[name],spec["position"],coll,mats)
        export_part(obj,[],dest)
        print("TILE_READY",name,spec["triangles"],flush=True)
        mesh=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)
    manifest=dict(units="cm",tile_metres=ny_architecture.TILE,groups=groups,materials=FINISHES)
    manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    ny_glazing.finish(scene)
    print("ARCHITECTURE_READY",len(groups),sum(g["triangles"] for g in groups))


if __name__=="__main__":
    main()
