"""Blender background build. Add -- --preview for a posed studio test only."""
import json
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "ArtSource/Infected"
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE),str(HERE.parent/"Fauna"),str(HERE.parent/"M04/Warehouse")]
from build_station import PALETTE, build_material, collection, export_part, make_part
from build_basin import LAND
from sculpt import Figure, KINDS, PIVOTS


def ue(v):
    return [round(x,4) or 0 for x in (v[0],-v[1],v[2])]


def build(preview=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.preferences.filepaths.save_version = 0
    palette = {**PALETTE,**LAND}
    materials, models = {}, {}
    spec = dict(units="cm",axes="Unreal",joints={},groups=[])
    if not preview:
        OUT.mkdir(exist_ok=True,parents=True)
    for part,(parent,p) in PIVOTS.items():
        anchor = PIVOTS[parent][1] if parent else (0,0,0)
        spec["joints"][part] = dict(parent=parent,pivot=ue(p),relative=ue(Vector(p)-Vector(anchor)))
    for kind in KINDS:
        coll = collection(kind)
        parts = models[kind] = {}
        model = Figure(kind).build()
        assert set(model.groups)==set(model.pivots)==set(PIVOTS)
        for part,(_,pivot) in PIVOTS.items():
            name = kind+"_"+part
            g = model.groups[part]
            for key in g.slots:
                if key not in materials:
                    if not (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file():
                        raise RuntimeError("Missing Greyline material "+key)
                    materials[key] = build_material(key,palette[key])
            obj = parts[part] = make_part(name,g,pivot,coll,materials,
                                         {k:42 if k=="olive" else 61 for k in g.slots},smooth=True)
            mesh = obj.data
            if mesh.validate(verbose=True):
                raise RuntimeError("Invalid faces on "+name)
            mesh.calc_loop_triangles()
            if any(tri.area<1e-12 for tri in mesh.loop_triangles):
                raise RuntimeError("Degenerate triangles on "+name)
            local = [ue(Vector(v)-Vector(pivot)) for v in g.vertices]
            bounds = [[extreme(axis) for axis in zip(*local)] for extreme in (min,max)]
            if part.startswith("Shin"):
                assert abs(bounds[0][2]+pivot[2])<.001, "Foot contact: "+name
            if not preview:
                export_part(obj,[],OUT)
            spec["groups"].append(dict(name=name,file=name+".fbx",materials=g.slots,
                                       pivot=ue(pivot),bounds=bounds,triangles=len(mesh.loop_triangles)))
        print("INFECTED_MODEL",kind,sum(len(obj.data.loop_triangles) for obj in parts.values()),
              "triangles",sum(len(obj.material_slots) for obj in parts.values()),"slots")
    if not preview:
        (OUT/"layout.json").write_text(json.dumps(spec,indent=2)+"\n",encoding="utf-8")
    return models


def studio(models):
    # Compose the same shoulder, elbow, knee and neck hierarchy as the game.
    for i,(kind,parts) in enumerate(models.items()):
        root = bpy.data.objects.new(kind+"Root",None)
        bpy.context.scene.collection.objects.link(root)
        root.location = (0,(i-1.5)*1.19,0)
        root.rotation_euler.z = radians((17,-30,29,-17)[i])
        root.scale = (1.28,)*3 if kind=="Brute" else (1,)*3
        tilt = (-12,-34,-10,-8)[i]
        drop = (.03,.11,.015,.03)[i]
        for part,(parent,p) in PIVOTS.items():
            anchor = PIVOTS[parent][1] if parent else (0,0,0)
            obj = parts[part]
            obj.parent = parts.get(parent,root)
            obj.location = (Vector(p)-Vector(anchor))*.01
            d = 1 if part.endswith("L") else -1
            if part=="Torso":
                obj.rotation_euler.y = radians(-tilt)
                obj.location.z -= drop
            elif part=="Head":
                obj.rotation_euler.y = radians(tilt*.69)
                obj.rotation_euler.x = radians((9,0,-13,0)[i])
            elif part.startswith("Thigh"):
                obj.location.z -= drop
                obj.rotation_euler.y = radians(-((13,32,8,12)[i]+d*(12,23,9,10)[i]))
            elif part.startswith("Shin"):
                obj.rotation_euler.y = radians((25,56,17,22)[i])
            elif part.startswith("Arm"):
                obj.rotation_euler.y = radians(tilt-(8,4,0,0)[i]+d*(24,56,15,12)[i])
                obj.rotation_euler.x = radians(d*(9,13,16,19)[i])
            elif part.startswith("Forearm"):
                obj.rotation_euler.y = radians(-(18,26,17,18)[i])
        bpy.context.view_layer.update()
        lowest = min((obj.matrix_world @ vertex.co).z
                     for part,obj in parts.items() if part.startswith("Shin")
                     for vertex in obj.data.vertices)
        root.location.z -= lowest
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.max_bounces = 3
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 7
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (.23,.26,.33)
    bpy.ops.mesh.primitive_plane_add(size=90)
    bpy.context.object.data.materials.append(bpy.data.materials["rubber"])
    target = Vector((0,0,1.076))
    for pos,col,watts in [((3.41,-2.61,4.27),(1,.81,.62),475),
                          ((-1.32,1,3.8),(.61,.79,1),592),
                          ((4.1,2.1,1.2),(.46,.69,1),126)]:
        bpy.ops.object.light_add(type="AREA",location=pos)
        lamp = bpy.context.object
        lamp.data.size = 3.13
        lamp.data.color = col
        lamp.data.energy = watts
        lamp.rotation_euler = (target-Vector(pos)).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add(location=(6.3,0,1.45))
    camera = scene.camera = bpy.context.object
    camera.rotation_euler = (target-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 5.08
    scene.render.filepath = str(ROOT/"Saved/InfectedStudio/Lineup.png")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    if "--preview" in sys.argv:
        studio(build(preview=True))
    else:
        build()
