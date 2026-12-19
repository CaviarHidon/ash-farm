"""blender -b --factory-startup --python-exit-code 1 -P Tools/Caldera/build_blight.py"""
import json
from pathlib import Path
from math import hypot
import sys
import bpy

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"ArtSource/Caldera/Blight"
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT/"Tools"/p) for p in ("M04/Warehouse","Fauna","Caldera")]
from build_station import build_material, PALETTE, collection, export_part, make_part, finish
from build_basin import LAND
import blight


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    OUT.mkdir(parents=True,exist_ok=True)
    s = blight.build()
    coll = collection("Spore tide")
    palette = {**PALETTE,**LAND,"current":finish("ff4d3f",.35,.2,3.3)}
    mats = {m:build_material(m,palette[m]) for m in sorted({k for geo in s.groups.values() for k in geo.slots})}
    parts=[]
    for name,geo in s.groups.items():
        obj=make_part(name,geo,(0,0,0),coll,mats,smooth=True)
        mesh=obj.data
        if blight.CURRENT in geo.slots:
            # U is a phase coordinate, not a repeating per-face texture. Increasing time pushes
            # the wave away from the sanctuary and up the entire 04 ramp into the city.
            slot=geo.slots.index(blight.CURRENT)
            uv=mesh.uv_layers.active.data
            for poly in mesh.polygons:
                if poly.material_index!=slot:
                    continue
                for loop in poly.loop_indices:
                    e,n,z=geo.vertices[mesh.loops[loop].vertex_index]
                    uv[loop].uv=((hypot(e,n)+.65*z)/2840,0.)
        if mesh.validate(verbose=True):
            raise RuntimeError(name+" validation")
        mesh.calc_loop_triangles()
        count=len(mesh.loop_triangles)
        if any(p.area <= 1.e-12 for p in mesh.loop_triangles):
            raise RuntimeError(name+" collapsed triangle")
        print("BLIGHT",name,count)
        export_part(obj,[],OUT)
        parts.append(dict(name=name,materials=geo.slots,triangles=count,file=name+".fbx"))
    (OUT/"blight.json").write_text(json.dumps(parts,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    build()
