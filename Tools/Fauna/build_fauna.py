"""Blender background build of the static joint meshes and UE pivots.
Run with -- --preview to render only. No map edits in either mode.
"""
from pathlib import Path
import json
import sys
import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ART = ROOT / "ArtSource/Fauna"
INL = ROOT / "Source/AshFarm/Private/FaunaRig.inl"
FRONTIER = "--frontier" in sys.argv
RANGES = "--ranges" in sys.argv
if RANGES:
    if FRONTIER or "--preview" in sys.argv:
        raise ValueError("Use --ranges alone. Preview these rigs in Main PIE.")
    ART = ART / "Ranges"
    INL = INL.with_name("RangeRig.inl")
if FRONTIER:
    ART = ART / "Frontier"
    INL = INL.with_name("FrontierRig.inl")
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent/"M04/Warehouse")]
from build_station import Station, build_material, make_part, export_part, collection
from build_basin import LAND, PALETTE
import ram
import fox
import jerboa
import patches


def ue_pivot(p):
    return [round(v, 5) or 0 for v in (p[0],-p[1],p[2])]


def scene(render):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.preferences.filepaths.save_version = 0
    folder = ART / "Export"
    folder.mkdir(parents=True, exist_ok=True)
    colors = {**PALETTE, **LAND}
    materials = {}
    calls = []
    models = {}
    spec = dict(units="cm", axes="Unreal", meshes=[])
    species = (("Ram",ram),("Fox",fox),("Jerboa",jerboa),("Habitat",patches))
    if FRONTIER:
        import armadillo, crane, moth, maw, veil
        species = (("Armadillo",armadillo),("Crane",crane),("Moth",moth),("Maw",maw),("Veil",veil))
    if RANGES:
        import stag, kite
        species = (("Stag",stag),("Kite",kite))
    for kind,module in species:
        s = Station()
        module.build(s)
        if kind != "Habitat":
            limbs = {"WingL","WingR"} if kind in ("Crane","Veil","Moth","Kite") else {"FL","FR","BL","BR"}
            assert ({"Body","Head"} | limbs) <= s.groups.keys()
            assert set(s.groups) == set(s.pivots)
        models[kind] = coll = collection(kind)
        for key,g in s.groups.items():
            for slot in g.slots:
                if slot not in materials:
                    materials[slot] = build_material(slot, colors[slot])
            name = key if kind=="Habitat" else kind+"_"+key
            pivot = s.pivots.get(key,(0,0,0))
            ue = ue_pivot(pivot)
            if kind!="Habitat":
                calls.append(f"PART({kind},{key},{ue[0]},{ue[1]},{ue[2]})")
            obj = make_part(name,g,pivot,coll,materials,{slot:48 for slot in g.slots},smooth=RANGES)
            mesh = obj.data
            if mesh.validate(verbose=True):
                raise RuntimeError(name+" contains invalid faces")
            mesh.calc_loop_triangles()
            bad = [tri.index for tri in mesh.loop_triangles if tri.area<=1e-13]
            if bad:
                raise RuntimeError(f"{name} has degenerate triangles {bad[:5]}")
            spec["meshes"].append(dict(name=name,pivot=ue,slots=g.slots,
                                        triangles=len(mesh.loop_triangles)))
            if not render:
                export_part(obj,[],folder)
        print(kind, "parts",len(s.groups),"triangles",
              sum(len(obj.data.loop_triangles) for obj in coll.objects))
    if render:
        if FRONTIER:
            from preview_frontier import render_group
        else:
            from preview import render_group
        render_group(models,materials,ART)
        return
    # Partition the editable Blender scene into individual species at their own origins.
    bpy.ops.object.select_all(action="DESELECT")
    for name, coll in models.items():
        coll.hide_viewport = coll.hide_render = name != ("Maw" if FRONTIER else "Stag" if RANGES else "Ram")
    bpy.ops.wm.save_as_mainfile(filepath=str(ART/"Fauna.blend"),compress=True)
    (ART/"rig.json").write_text(json.dumps(spec,indent=2)+"\n",encoding="utf8")
    code = "\n".join(calls)+"\n"
    if not INL.exists() or INL.read_text(encoding="ascii") != code:
        INL.write_text(code,encoding="ascii")
    print("FAUNA_EXPORT_OK",len(spec["meshes"]))


if __name__=="__main__":
    scene("--preview" in sys.argv)
