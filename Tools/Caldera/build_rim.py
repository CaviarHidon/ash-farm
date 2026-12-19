"""Build with Blender -b --factory-startup --python-exit-code 1 -P Tools/Caldera/build_rim.py."""
import json
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"ArtSource/Caldera/Rim"
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT/"Tools"/p) for p in ("M04/Warehouse", "Fauna", "Caldera")]
from build_station import build_material, PALETTE, collection, export_part, make_part
from build_basin import LAND
import rim


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    OUT.mkdir(parents=True, exist_ok=True)
    station = rim.build()
    coll = collection("Caldera rim")
    materials, groups = {}, []
    for name, geo in station.groups.items():
        for key in geo.slots:
            if key not in materials:
                if not (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file():
                    raise RuntimeError("Missing Greyline material "+key)
                materials[key] = build_material(key, {**PALETTE, **LAND}[key])
        obj = make_part(name, geo, (0,0,0), coll, materials,
                        {"ceramic":420, "basalt":480, "rust":370, "concrete_dark":420})
        mesh = obj.data
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid mesh "+name)
        mesh.calc_loop_triangles()
        if any(t.area <= 1e-12 for t in mesh.loop_triangles):
            raise RuntimeError("Degenerate faces on "+name)
        bounds = [[round(f(c),3) for c in zip(*((x,-y,z) for x,y,z in geo.vertices))]
                  for f in (min,max)]
        groups.append(dict(name=name, materials=geo.slots, triangles=len(mesh.loop_triangles),
                           file=name+".fbx", bounds=bounds))
        export_part(obj, [], OUT)
    (OUT/"rim.json").write_text(json.dumps(dict(groups=groups, units="cm", axes="FBX import before yaw"),
                                          indent=2)+"\n", encoding="utf-8")
    (OUT/"plan.json").write_text(json.dumps(station.plan,indent=2)+"\n", encoding="utf-8")
    print("ASHFARM_RIM_EXPORT", [(g["name"],g["triangles"]) for g in groups])


if __name__ == "__main__":
    build()
