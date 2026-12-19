"""blender -b --python-exit-code 1 --python Tools/Caldera/build_warden.py -- --preview"""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"ArtSource/Caldera/Warden"
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE),str(ROOT/"Tools/M04/Warehouse")]
from build_station import Station, make_part, build_material, PALETTE, export_part, collection
from build_basin import LAND
import warden


def ue(p):
    return [round(float(a),4) for a in (p[0],-p[1],p[2])]


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = 'METRIC'
    OUT.mkdir(parents=True,exist_ok=True)
    s = Station()
    warden.build(s)
    coll = collection("Eclipse Warden")
    mats = {}
    parts = []
    for name,g in s.groups.items():
        pivot = s.pivots[name]
        for key in g.slots:
            if key not in mats:
                assert (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file(), key
                mats[key] = build_material(key,PALETTE[key] if key in PALETTE else LAND[key])
        obj = make_part(name,g,pivot,coll,mats,smooth=True)
        mesh = obj.data
        assert not mesh.validate(verbose=True), name
        mesh.calc_loop_triangles()
        assert all(t.area>1.e-12 for t in mesh.loop_triangles), name
        local = [ue(Vector(v)-Vector(pivot)) for v in g.vertices]
        bounds = [[extreme(axis) for axis in zip(*local)] for extreme in (min,max)]
        export_part(obj,[],OUT)
        if name.endswith("Ray"):
            obj.hide_render = obj.hide_viewport = True
        parts.append(dict(name=name,file=name+".fbx",pivot=ue(pivot),bounds=bounds,
                          materials=g.slots,triangles=len(mesh.loop_triangles)))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.region_3d.view_distance=10.5
            view.region_3d.view_rotation=Vector((10,2,-1)).to_track_quat("Z","Y")
            view.shading.color_type = 'MATERIAL'
    (OUT/"layout.json").write_text(json.dumps(dict(units="cm",axes="Unreal",groups=parts),indent=2)+"\n")
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Warden.blend"),compress=True)
    print("WARDEN_READY", [(p["name"],p["triangles"]) for p in parts])


def preview():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1560,840
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Caldera")
    scene.world.color = (.042,.057,.084)
    for point,color,size,power in [((4,3,6),(1,.80,.52),4,1100),
                                   ((-3,-4,4),(.38,.83,1),5,1950),
                                   ((-4,3,1),(1,.57,.23),2,1150),
                                   ((4,0,-4),(.42,.7,1),6,410)]:
        bpy.ops.object.light_add(type="AREA",location=point)
        light = bpy.context.object
        light.data.energy = power
        light.data.color = color
        light.data.size = size
        light.rotation_euler = (-Vector(point)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(14,3,-2))
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = (Vector((0,0,.09))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = 43
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath = str(OUT/"Warden.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    build()
    if "--preview" in sys.argv:
        preview()
