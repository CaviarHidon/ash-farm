"""Blender -b --factory-startup --python-exit-code 1 -P Tools/Caldera/build_sanctum.py [-- --preview]."""
import json
from math import hypot
from pathlib import Path
import sys

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"ArtSource/Caldera/Sanctum"
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT/"Tools"/p) for p in ("M04/Warehouse", "Caldera")]
from build_station import build_material, PALETTE, collection, export_part, make_part
from build_basin import LAND
import sanctum


def verify(s):
    # Conservative per-face box tests. Exclude the flush mosaic and everything below it.
    geo = s.groups[sanctum.HALL]
    wheel = s.groups[sanctum.WHEEL]
    wheel_floor = sanctum.HUB[2]-max(hypot(x, z) for x, y, z in wheel.vertices)
    wheel_depth = max(abs(y) for x, y, z in wheel.vertices)
    for face in geo.faces:
        (x0, x1), (y0, y1), (z0, z1) = [(min(c), max(c)) for c in zip(*(geo.vertices[i] for i in face))]
        if z1<=4:
            continue
        for x, y, z in ((1430, 930, 1500), (600, 1000, 1200), (3110, 400, 700),
                        (4000, wheel_depth+10, 15000)):
            if z==15000 and z1<wheel_floor:
                continue
            if x0<x and x1>-x and y0<y and y1>-y and z0<z:
                raise ValueError(f"Clearance {x,y,z} intersects {x0,x1,y0,y1,z0,z1}")
        if y1>1000 and z0<1500:
            raise ValueError("North approach obstructed")
        if x0<48 and y1>-556 and y0<-445 and z0<226:
            raise ValueError(f"WestRoad capsule obstructed at {x0,y1,z0}")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    OUT.mkdir(parents=True, exist_ok=True)
    station = sanctum.build()
    verify(station)
    coll = collection("Caldera | Eclipse Works")
    materials, groups = {}, []
    for name, geo in station.groups.items():
        for key in geo.slots:
            if key not in materials:
                if not (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file():
                    raise RuntimeError("Missing Greyline material "+key)
                materials[key] = build_material(key, {**PALETTE, **LAND}[key])
        obj = make_part(name, geo, (0,0,0), coll, materials,
                        {"ceramic":420, "basalt":550, "rust":370, "concrete_dark":420}, smooth=True)
        mesh = obj.data
        if mesh.validate(verbose=True):
            raise RuntimeError("Invalid mesh "+name)
        mesh.calc_loop_triangles()
        if any(t.area <= 1e-12 for t in mesh.loop_triangles):
            raise RuntimeError("Degenerate faces on "+name)
        bounds = [[round(f(c),3) for c in zip(*((x,-y,z) for x,y,z in geo.vertices))]
                  for f in (min,max)]
        group = dict(name=name, materials=geo.slots, triangles=len(mesh.loop_triangles),
                     file=name+".fbx", bounds=bounds)
        if name==sanctum.WHEEL:
            group["motion"] = dict(axis=[0,1,0], position=sanctum.HUB)
            obj.location = Vector(sanctum.HUB)/100
        groups.append(group)
        export_part(obj, [], OUT)
    (OUT/"sanctum.json").write_text(json.dumps(dict(groups=groups, units="cm", axes="FBX import before yaw, motion in E/N/Z"),
                                               indent=2)+"\n", encoding="utf-8")
    print("ASHFARM_SANCTUM_EXPORT", [(g["name"],g["triangles"]) for g in groups])


def preview():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (.33, .41, .53)
    bpy.ops.mesh.primitive_plane_add(size=500, location=(0,0,-.014))
    bpy.context.object.data.materials.append(build_material("dust", LAND["sandstone"]))
    bpy.ops.object.light_add(type="SUN", location=(53,36,48))
    sun = bpy.context.object
    sun.rotation_euler = Vector((-53,-36,-48)).to_track_quat("-Z","Y").to_euler()
    sun.data.energy, sun.data.color, sun.data.angle = 4.2, (1,.79,.58), .065
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.clip_end = 900
    for name, size, point, target, lens in (
        ("Front", (850,1150), (22,139,27), (0,0,60), 36),
        ("Arch", (1100,775), (-6,35,2), (2,0,17), 16),
        ("Crossing", (1100,775), (-1,14,8), (5,-1,4), 16)):
        scene.render.resolution_x, scene.render.resolution_y = size
        cam.location = point
        cam.rotation_euler = (Vector(target)-Vector(point)).to_track_quat("-Z","Y").to_euler()
        cam.data.lens = lens
        scene.render.filepath = str(OUT/(name+".png"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    build()
    if "--preview" in sys.argv:
        preview()
