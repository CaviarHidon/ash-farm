"""Blender -b --factory-startup --python-exit-code 1 -P Tools/Caldera/build_masonry.py

Append -- --preview for studio lighting from the existing gameplay camera marks.
"""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"ArtSource/Caldera/Masonry"
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT/"Tools/M04/Warehouse")]
from build_station import Station, build_material, collection, export_part, make_part, PALETTE
from build_basin import LAND
import masonry


def build(export=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    OUT.mkdir(parents=True,exist_ok=True)
    s = masonry.build()
    coll = collection("Caldera | Architectural fittings")
    groups, mats = [], {}
    for name,g in s.groups.items():
        for key in g.slots:
            if key not in mats:
                assert (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file(),key
                mats[key]=build_material(key,PALETTE[key] if key in PALETTE else LAND[key])
        obj=make_part(name,g,(0,0,0),coll,mats,
                      {"basalt":390,"ceramic":350,"rust":165,"patina":157},smooth=True)
        mesh=obj.data
        assert not mesh.validate(verbose=True),name
        mesh.calc_loop_triangles()
        assert all(t.area>1.e-12 for t in mesh.loop_triangles),name
        bounds = [[round(f(c),3) for c in zip(*((x,-y,z) for x,y,z in g.vertices))]
                  for f in (min,max)]
        groups.append(dict(name=name,file=name+".fbx",materials=g.slots,bounds=bounds,
                           triangles=len(mesh.loop_triangles)))
        if export:
            export_part(obj,[],OUT)
    if export:
        (OUT/"layout.json").write_text(json.dumps(dict(units="cm",axes="FBX before yaw",groups=groups),
                                                     indent=2)+"\n",encoding="utf-8")
    print("ASHFARM_MASONRY_READY",[(g["name"],g["triangles"]) for g in groups])
    if "--preview" in sys.argv or not export:
        preview(coll,mats)


def preview(coll,mats):
    import build_relays
    import build_citadels
    import sanctum
    import courts
    # For local visual inspection only. No changes to the original source meshes.
    base=Station()
    build_relays.chapel(base,True)
    build_relays.chapel(base,False)
    build_relays.moving(base)
    build_relays.lectern(base)
    old=sanctum.build()
    old.groups.update(base.groups)
    old.groups.update(courts.build().groups)
    works=build_citadels.Works()
    build_citadels.planetarium(works)
    build_citadels.furnace(works)
    old.groups.update(works.groups)
    for name,g in old.groups.items():
        for key in g.slots:
            if key not in mats:
                mats[key]=build_material(key,PALETTE[key] if key in PALETTE else LAND[key])
        obj=make_part(name,g,(0,0,0),coll,mats)
        obj.location=Vector({"TideHouse":(-1280,1870,5),"FluxHouse":(1280,1870,0),
              "Valve":(-1280,2017,147),"SluiceDoor":(-1280,1530,5),"SunWheel":sanctum.HUB,
              "Votive":(-375,590,4)}.get(name,(0,0,0)))/100
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=4
    scene.cycles.use_denoising=True
    scene.render.resolution_x,scene.render.resolution_y=920,580
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new("Sky")
    scene.world.color=(.51,.57,.61)
    bpy.ops.object.light_add(type="SUN")
    sun=bpy.context.object
    sun.rotation_euler=Vector((-53,36,-48)).to_track_quat("-Z","Y").to_euler()
    sun.data.energy,sun.data.color,sun.data.angle=4.2,(1,.79,.58),.065
    for pos,energy,color in (((-12.8,18.6,2.8),326,(.76,.92,1)),
                             ((-12.8,14.19,2.15),100,(1,.59,.28)),
                             ((-3.75,5.90,1.58),52,(.36,.88,1))):
        bpy.ops.object.light_add(type="POINT",location=pos)
        lamp=bpy.context.object.data
        lamp.energy, lamp.color, lamp.shadow_soft_size=energy,color,.32
    bpy.ops.mesh.primitive_plane_add(size=700,location=(0,0,-.02))
    bpy.context.object.data.materials.append(build_material("dust",LAND["sandstone"]))
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.data.lens=19
    for name,point,target in (("Room",(-1280,1792,187),(-1280,2040,152)),
                              ("Door",(-1280,1305,182),(-1280,1600,136)),
                              ("Altar",(-170,590,190),(-375,590,113)),
                              ("Nave",(323,4680,360),(0,0,2460)),
                              ("Ramp",(9100,14720,384),(9100,16300,1060)),
                              ("Dome",(3300,4900,4200),(9100,17800,5200)),
                              ("Spire",(-2400,2300,4700),(-14500,-12500,8000))):
        cam.location=Vector(point)/100
        cam.rotation_euler=(Vector(target)-Vector(point)).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath=str(OUT/(name+".png"))
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    build(export="--preview-only" not in sys.argv)
