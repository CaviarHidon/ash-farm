"""Blender -b --factory-startup --python-exit-code 1 -P Tools/Caldera/build_trails.py.
For the gameplay routes alone, use Python with --routes-only.
"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"ArtSource/Caldera/Trails"
INCLUDE = ROOT/"Source/AshFarm/Private/TerritoryPatrols.inl"
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT/"Tools"/p) for p in ("M04/Warehouse","Fauna","Caldera")]
import trails


def write_routes(loops,records):
    assert len(loops)==6 and all(len(p)==24 for p in loops)
    spec=dict(units="cm",axes="basin-local east, north, up",routes=loops,stats=records)
    (OUT/"patrols.json").write_text(json.dumps(spec,indent=2)+"\n",encoding="utf-8")
    lines=["// Generated with Tools/Caldera/build_trails.py. Basin-local north, east, up in cm.",
           "static const FVector Routes[6][24] = {"]
    for points in loops:
        lines.append("    {")
        lines.extend(f"        FVector({n}, {e}, {z})," for e,n,z in points)
        lines.append("    },")
    lines.append("};")
    text="\n".join(lines)+"\n"
    if not INCLUDE.exists() or INCLUDE.read_text(encoding="utf-8")!=text:
        INCLUDE.write_text(text,encoding="utf-8")


def export(station):
    import bpy
    from build_station import build_material, PALETTE, collection, export_part, make_part
    from build_basin import LAND
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
    coll=collection("Territory trails")
    name="TerritoryTrails"
    geo=station.groups[name]
    materials={}
    for key in geo.slots:
        if not (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file():
            raise RuntimeError("Missing Greyline material "+key)
        materials[key]=build_material(key,{**PALETTE,**LAND}[key])
    obj=make_part(name,geo,(0,0,0),coll,materials,{"ceramic":200,"basalt":210,"rust":120})
    mesh=obj.data
    if mesh.validate(verbose=True):
        raise RuntimeError("Invalid mesh "+name)
    mesh.calc_loop_triangles()
    if any(t.area<=1e-12 for t in mesh.loop_triangles):
        raise RuntimeError("Degenerate faces on "+name)
    bounds=[[round(f(c),3) for c in zip(*((x,-y,z) for x,y,z in geo.vertices))]
            for f in (min,max)]
    assert len(mesh.loop_triangles)<115000
    group=dict(name=name,materials=geo.slots,triangles=len(mesh.loop_triangles),
               file=name+".fbx",bounds=bounds)
    export_part(obj,[],OUT)
    spec=dict(groups=[group],units="cm",axes="FBX import before yaw",markers=station.markers)
    (OUT/"trails.json").write_text(json.dumps(spec,indent=2)+"\n",encoding="utf-8")
    print("ASHFARM_TRAILS_EXPORT",group["triangles"])


def build():
    OUT.mkdir(parents=True,exist_ok=True)
    terrain=trails.Terrain()
    loops=[trails.route(terrain,p,i) for i,p in enumerate(trails.LOOPS)]
    if "--routes-only" not in sys.argv:
        station=trails.trail_art(terrain,loops)
        records=trails.validate(terrain,loops)
        import avenues
        avenues.build(station,terrain.ground)
        export(station)
    else:
        records=trails.validate(terrain,loops)
    write_routes(loops,records)
    print("TERRITORY_PATROLS_READY",records)


if __name__=="__main__":
    build()
