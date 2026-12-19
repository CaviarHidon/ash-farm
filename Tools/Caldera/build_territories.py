"""Blender -b --factory-startup --python-exit-code 1 -P Tools/Caldera/build_territories.py -- --preview"""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/"ArtSource/Caldera/Territories"
sys.dont_write_bytecode=True
sys.path[:0]=[str(HERE),str(ROOT/"Tools/M04/Warehouse"),str(ROOT/"Tools/Fauna")]
from build_station import collection,build_material,make_part,export_part,PALETTE
from build_basin import LAND
import territories


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
    OUT.mkdir(parents=True,exist_ok=True)
    s=territories.build()
    coll=collection("Caldera | District workshops")
    groups,mats=[],{}
    for name,g in s.groups.items():
        for key in g.slots:
            if key not in mats:
                assert (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file(),key
                mats[key]=build_material(key,PALETTE[key] if key in PALETTE else LAND[key])
        obj=make_part(name,g,(0,0,0),coll,mats,
                      {"basalt":340,"ceramic":340,"rust":225,"patina":218},smooth=True)
        mesh=obj.data
        assert not mesh.validate(verbose=True),name
        mesh.calc_loop_triangles()
        assert all(t.area>1.e-12 for t in mesh.loop_triangles),name
        bounds=[[round(f(c),3) for c in zip(*((x,-y,z) for x,y,z in g.vertices))] for f in (min,max)]
        groups.append(dict(name=name,file=name+".fbx",materials=g.slots,bounds=bounds,
                           triangles=len(mesh.loop_triangles)))
        export_part(obj,[],OUT)
    (OUT/"layout.json").write_text(json.dumps(dict(units="cm",axes="FBX bounds before yaw; sites east, north, up",
                 groups=groups,stations=s.stations),indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print("ASHFARM_TERRITORIES_READY",[(g["name"],g["triangles"]) for g in groups])
    if "--preview" in sys.argv:
        preview(s,coll,mats)


def preview(s,coll,mats):
    import build_relays
    from station_geometry import Station
    base=Station()
    build_relays.lectern(base)
    for mat in base.groups["Votive"].slots:
        if mat not in mats:
            mats[mat]=build_material(mat,PALETTE[mat] if mat in PALETTE else LAND[mat])
    # The terrain patch and lectern appear only in the contact-sheet views.
    for i,(_,x,y,z,sign,_,_) in enumerate(territories.SITES):
        obj=make_part("Desk"+str(i),base.groups["Votive"],(0,0,0),coll,mats)
        obj.location=Vector((x,y,z))/100
        obj.rotation_euler.z=3.14159265 if sign>0 else 0
        verts,faces=[],[]
        for a in range(-20,21):
            for b in range(-20,21):
                u,v=x+a*87,y+b*87
                verts.append((u,v,s.survey.ground(u,v)))
                if a>-20 and b>-20:
                    k=len(verts)-1
                    faces.append((k-42,k-1,k,k-41))
        base.prism("Soil","basalt",verts,faces)
    make_part("Soil",base.groups["Soil"],(0,0,0),coll,mats,{"basalt":500},smooth=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=4
    scene.cycles.use_denoising=True
    scene.render.resolution_x,scene.render.resolution_y=720,820
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new("Sky")
    scene.world.color=(.43,.54,.73)
    bpy.ops.object.light_add(type="SUN")
    sun=bpy.context.object
    sun.data.energy,sun.data.color,sun.data.angle=4.2,(1,.79,.58),.065
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.data.lens=37
    cam.data.clip_end=52
    for i,(_,x,y,z,sign,_,_) in enumerate(territories.SITES):
        sun.rotation_euler=Vector((-53,-36*sign,-48)).to_track_quat("-Z","Y").to_euler()
        center=Vector((x,y,z))/100
        cam.location=center+Vector((-13*sign,30*sign,6))
        cam.rotation_euler=(center+Vector((0,0,10))-cam.location).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath=str(OUT/f"Site{i}.png")
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    build()
