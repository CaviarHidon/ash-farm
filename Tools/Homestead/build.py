"""Blender 4.3+ background entry point for the living quarter."""
from pathlib import Path
import json
import sys
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent/"M04/Warehouse")]
import annex
import home
import court
from build_station import (PALETTE, Station, build_material, collection, bake_labels,
                           make_part, export_part)

FOLDER = HERE.parents[1] / "ArtSource/Homestead"
MODULES = ((home, (1550,1680,12)), (annex, (-3110,1520,32)), (court, (0,0,0)))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = "METRIC"
    FOLDER.mkdir(parents=True,exist_ok=True)
    mats = {}
    spec = dict(units="cm", groups=[], markers={}, lights=[])
    for kit, offset in MODULES:
        def basin(point):
            return tuple(a+b for a,b in zip(offset,point))
        s = Station()
        kit.build(s)
        bake_labels(s)
        coll = collection(kit.__name__)
        for name, geo in s.groups.items():
            for key in geo.slots:
                if key not in mats:
                    mats[key] = build_material(key, PALETTE[key])
            pivot = (0,0,0)
            if kit == court:
                pivot = (800,1400,0) if name == "Terrace" else (-3000,700,0)
            obj = make_part(name,geo,pivot,coll,mats,smooth=True)
            obj.location = Vector(basin(pivot))/100
            # Collision boxes live in station space; export_part subtracts its
            # supplied object's origin from the boxes, not the render vertices.
            proxies = [dict(center=basin(b["center"]),size=b["size"]) for b in s.collisions[name]]
            export_part(obj, proxies, FOLDER)
            spec["groups"].append(dict(name=name,file=name+".fbx",pivot=basin(pivot),
                materials=geo.slots,hulls=len(proxies),triangles=sum(len(f)-2 for f in geo.faces)))
        for key, xyz in s.markers.items():
            spec["markers"][key] = basin(xyz)
            marker = bpy.data.objects.new(key, None)
            marker.location = Vector(basin(xyz))/100
            marker.empty_display_type="ARROWS"
            marker.empty_display_size=.18
            coll.objects.link(marker)
        for i, (x,y,z,flux,temp,radius) in enumerate(kit.LIGHTS):
            name = kit.__name__ + "_%02d"%i
            pos = basin((x,y,z))
            spec["lights"].append(dict(name=name,loc=pos,lumens=flux,kelvin=temp,radius=radius,
                                       switched=(kit==home and y>-415)))
            lamp = bpy.data.lights.new(name,"POINT")
            lamp.energy = flux*.055
            lamp.color = (1,.62,.33) if temp<3600 else (1,.92,.84)
            lamp.shadow_soft_size=.15
            obj=bpy.data.objects.new(name,lamp)
            obj.location=Vector(pos)/100
            coll.objects.link(obj)
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_distance = 38
            area.spaces.active.region_3d.view_location = (-7,12,2)
            area.spaces.active.region_3d.view_rotation=Vector((-6,-30,12)).to_track_quat("Z","Y")
            area.spaces.active.shading.color_type = "MATERIAL"
    (FOLDER/"layout.json").write_text(json.dumps(spec,indent=2)+"\n",encoding="utf-8")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(FOLDER/"Homestead.blend"), compress=True)
    print("HOMESTEAD_READY",len(spec["groups"]),"parts",len(spec["lights"]),"lights")


if __name__=="__main__":
    build()
