"""Blender 4.3 background build. Append -- --preview for the studio views."""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FOLDER = ROOT / "ArtSource/Rover"
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent/"M04/Warehouse")]
from build_station import Station, make_part, build_material, PALETTE, bake_labels, export_part, collection
from build_basin import LAND
import truck


def ue(point):
    return [round(a,4) for a in (point[0], -point[1], point[2])]


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    FOLDER.mkdir(parents=True,exist_ok=True)
    s = Station()
    truck.build(s)
    bake_labels(s)
    coll = collection("Greyline 06")
    mats = {}
    spec = dict(units="cm", axes="Unreal", groups=[],
                eye=[1,-36,150], wheel_radius=41, rear_axle=-116, front_axle=116, track=170)
    for name,g in s.groups.items():
        pivot = s.pivots[name]
        for key in g.slots:
            if not (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file():
                raise RuntimeError("Missing Greyline material "+key)
            if key not in mats:
                mats[key] = build_material(key,PALETTE[key] if key in PALETTE else LAND[key])
        obj = make_part(name,g,pivot,coll,mats,{"tread":50,"olive":56},smooth=True)
        mesh = obj.data
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid faces on "+name)
        mesh.calc_loop_triangles()
        if any(t.area<=1.e-12 for t in mesh.loop_triangles):
            raise RuntimeError("Degenerate triangle on "+name)
        local = [ue(tuple(a-b for a,b in zip(v,pivot))) for v in g.vertices]
        bounds = [[extreme(axis) for axis in zip(*local)] for extreme in (min,max)]
        if name.startswith("Rover_Wheel"):
            assert abs(max((x*x+z*z)**.5 for x,y,z in local)-41)<.01
            assert abs(bounds[0][2]+41)<.01
        else:
            assert 181<bounds[1][0]<183 and -183<bounds[0][0]<-180
            assert max(bounds[1][1],-bounds[0][1])<=104.01
            assert 198<bounds[1][2]<202
        export_part(obj,[],FOLDER)
        spec["groups"].append(dict(name=name,file=name+".fbx",pivot=ue(pivot),
            bounds=bounds,materials=g.slots,triangles=len(mesh.loop_triangles)))
        if name.startswith("Rover_Wheel"):
            rear = obj.copy()
            rear.name = name+"_rear"
            rear.location.x = -1.16
            coll.objects.link(rear)
    bpy.ops.object.select_all(action="DESELECT")
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_distance = 5.4
            space.region_3d.view_location = (0,0,1)
            space.region_3d.view_rotation = Vector((5,7,3)).to_track_quat("Z","Y")
            space.shading.color_type = "MATERIAL"
    (FOLDER/"layout.json").write_text(json.dumps(spec,indent=2)+"\n",encoding="utf8")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER/"Rover.blend"),compress=True)
    print("ROVER_EXPORT_OK", [(r["name"],r["triangles"]) for r in spec["groups"]])


def preview():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1100,716
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (.33,.39,.47)
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,0))
    bpy.context.object.data.materials.append(build_material("dirt",PALETTE["grease"]))
    for point,color,size,power in [((4,3,6),(1,.87,.68),5,850),
                                   ((-3,-3,4),(.57,.78,1),3,500),
                                   ((-3,5,3),(1,.7,.46),3,320)]:
        bpy.ops.object.light_add(type="AREA",location=point)
        light = bpy.context.object
        light.data.energy = power
        light.data.color = color
        light.data.size = size
        light.rotation_euler = (Vector((0,0,1))-Vector(point)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.clip_start=.04
    scene.render.image_settings.file_format='PNG'
    for pose,point,target,lens in [("Front",(5.32,6.37,3.33),(0,0,.99),60),
                                   ("Rear",(-5.5,-6.6,3.8),(0,0,1.),60),
                                   ("Seat",(.01,.36,1.50),(4,.36,.6),17)]:
        cam.location = point
        cam.rotation_euler = (Vector(target)-Vector(point)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens = lens
        scene.render.filepath = str(FOLDER/(pose+".png"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    build()
    if "--preview" in sys.argv:
        preview()
