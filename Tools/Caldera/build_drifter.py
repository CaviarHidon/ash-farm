"""Blender -b --python-exit-code 1 -P Tools/Caldera/build_drifter.py -- --preview"""
import json
from math import sin, cos, pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"ArtSource/Caldera/Drifter"
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE),str(ROOT/"Tools/M04/Warehouse")]
from build_station import Station, make_part, build_material, PALETTE, export_part, collection
from build_basin import LAND
from warden import sweep, pod, skin
from build_warden import ue


def mantle(s):
    body = 'Drifter_Mantle'
    s.pivot(body,(0,0,0))
    sweep(s,body,'eclipse',[(x,0,z) for x,z in
          [(-92,-8),(-68,-7),(-43,-4),(-15,0),(17,4),(53,6),(80,3),(94,1),(101,0)]],
          [(10,7),(19,13),(36,22),(47,28),(55,32),(53,26),(39,19),(20,12),(4,4)],14,(0,1,0))
    # Back ridges taper to the stalk of the caudal fin.
    for i in range(3):
        x,z = 61-34*i,23-2*i
        sweep(s,body,'geode',[(x+24,0,z-8),(x,0,z+6),(x-25,0,z+7),(x-46,0,z+15)],
              [(12,6),(19,9),(9,6),.42],7,(0,1,0))
    for k in (-1,1):
        # Two swept cephalic paddles feed spores into the ventral brood pouches.
        sweep(s,body,'geode',[(54,32*k,6),(79,k*39,5),(97,k*38,2),
              (119,k*34,-6),(131,k*27,-16)],[(17,13),(13,8),(10,8),(7,5),.55],9,(0,1,0))
        sweep(s,body,'bone',[(77,47*k,5),(105,44*k,4),(128,36*k,-7),(137,24*k,-13)],
              [5,3,1.7,.3],6)
        pod(s,body,'amber_arc',(84,35*k,-5),(8,5,5.4),10)
        sweep(s,body,'eclipse',[(88,34*k,0),(83,39*k,1),(77,42*k,-4),
              (72,42*k,-10)],[3,4.5,3,.48],7)
        # Tapered, off-axis pouches and overlapping membrane folds.
        for i in range(4):
            x,y,z = 50-33*i,(25-i*2)*k,-15-7*sin(i*pi/3)
            r = 15-i*1.15+1.5*sin(i*2+k)
            sweep(s,body,'sunset',[(x+4,y,z+9),(x,y,z),(x-2,y,z-.66*r),
                  (x-6,y-k*3,z-1.13*r),(x-12,y-k*4,z-1.53*r)],
                  [.5*r,r,.94*r,.61*r,1.4],10)
            pod(s,body,'amber_arc',(x-6,y-k*3,z-r*1.11),(r*.54,r*.47,r*.36),8)
            sweep(s,body,'geode',[(x+5,16*k,4),(x+6,y+.58*k*r,z+3),
                  (x+4,y+.83*k*r,z-6),(x-7,y+.51*k*r,z-r*1.06),
                  (x-13,y-3*k,z-r*1.5)],[(8,5),(12,8),(10,6),(5,3),.8],7)
            sweep(s,body,'bone',[(x+14,15*k,15),(x+13,y+12*k,-5),(x+11,y+7*k,z),
                   (x+7,y+4*k,z-r*.88),(x-9,y-6*k,z-r*1.5)],
                  [3.5,3.1,2.2,1.7,.32],6)
            # Narrow gill folds cap the ventral seam next to the keel.
            sweep(s,body,'eclipse',[(x+8,k*8,-17),(x+2,9*k,z-r*.71),
                  (x-11,12*k,z-r*1.26)],[(6,5),(4,7),.5],6)
        for i in range(3):
            x = 61-24*i
            sweep(s,body,'bone',[(x+9,k*18,20),(x,k*33,23),(x-16,k*45,17),
                  (x-23,k*59,7)], [2.3,3,2,.4],6)
    tail = 'Drifter_Tail'
    s.pivot(tail,(-77,0,-6))
    sweep(s,tail,'eclipse',[(-71,0,-6),(-106,0,-9),(-135,0,-2),(-162,0,8),(-184,0,12)],
          [(13,10),(8,7),(7,5),(4,4),1.5],8,(0,1,0))
    for k in [-1,1]:
        sweep(s,tail,'geode',[(-103,2*k,-8),(-142,19*k,-6),(-175,32*k,2),
              (-194,37*k,1)],[(5,13),(4,13),(3,4),.6],6,(0,0,1))
        sweep(s,tail,'bone',[(-149,1*k,4),(-176,5*k,12),(-202,11*k,9),(-237,15*k,-3),
              (-264,k*29,-10)], [3.3,2.1,1.6,1.1,.5],6)
        pod(s,tail,'amber_arc',(-263,29*k,-10),(8,3,3),8)


def fin(s,k):
    g = 'Drifter_Fin'+('L' if k>0 else 'R')
    s.pivot(g,(10,k*36,0))

    def point(t,u,h=0):
        f = sin(t*pi)
        e = 35+186*t
        z = 37*t*t-13*f+sin(u*pi)*(12-5*t)-u*(17-13*t)
        return (68-66*t-65*t*t+7*f-u*(144-38*t)*(1-t**2),e*k,z+h)

    # Perforated purple skin and a thin translucent web. Opposite sides
    # use mirrored winding, so the belly reads clearly from the road.
    sections = 24
    for a,b,material in [(0,.32,'eclipse'),(.32,.88,'glass'),(.88,1,'geode')]:
        verts=[]
        faces=[]
        for i in range(sections+1):
            t = i/(sections+.3)
            for j in range(4):
                u = (a+(b-a)*j/3)*(1-.115*sin(pi*6*t)**2)
                verts.append(point(t,u))
                if i*j:
                    v = i*4+j
                    face = (v-5,v-1,v,v-4)
                    faces.append(face if k>0 else face[::-1])
        if material=='glass':
            # Two-sided material. A second coincident layer doubles its opacity.
            s.prism(g,material,[(x,y,z-.5) for x,y,z in verts],faces)
        else:
            skin(s,g,verts,[(x,y,z-1.2) for x,y,z in verts],faces,material,material)

    sweep(s,g,'eclipse',[point(t/12,0) for t in range(13)],
          [13-12.2*t/12 for t in range(13)],8)
    sweep(s,g,'bone',[point(t/12,0,-9+8*t/12) for t in range(13)],
          [4.7-4.2*t/12 for t in range(13)],7)
    for i in range(7):
        end = (i+.66)/7.8
        spine = [point(end*(.62+.38*u),u) for u in [.06,.35,.59,.87,1.18]]
        sweep(s,g,'geode',spine,[8,6.7,5,3,.48],7)
        sweep(s,g,'bone',[(x,y,z-d) for (x,y,z),d in zip(spine,(5,5,4,2,0))],
              [3,2.4,2,1,.32],5)
        sweep(s,g,'geode',[point(end*.79,.5),point(end*.93+.028,.62),
                           point(end+.07,.79)],[3,1.84,.4],6)
        sweep(s,g,'geode',[point(end*.76,.38,-2),point(end*.84,.565,-3),
              point(end*.92+.043,.77,-2)],[1.6,1.15,.42],5)
        pod(s,g,'amber_arc',point(end*.72,.22,-5.7),(4.3,2.3,1.7),8)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = 'METRIC'
    OUT.mkdir(parents=True,exist_ok=True)
    s = Station()
    mantle(s)
    for k in (-1,1):
        fin(s,k)
    coll = collection("Tide Drifter")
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
        parts.append(dict(name=name,file=name+".fbx",pivot=ue(pivot),bounds=bounds,
                          materials=g.slots,triangles=len(mesh.loop_triangles)))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.region_3d.view_distance=5.7
            view.region_3d.view_rotation=Vector((5,2,-4)).to_track_quat("Z","Y")
            view.shading.color_type = 'MATERIAL'
    (OUT/"layout.json").write_text(json.dumps(dict(units="cm",axes="Unreal",groups=parts),indent=2)+"\n")
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Drifter.blend"),compress=True)
    print("DRIFTER_READY", [(p["name"],p["triangles"]) for p in parts])


def preview():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 10
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1300,850
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (.14,.22,.32)
    for point,color,size,power in [((4,3,6),(1,.80,.52),4,1100),
                                   ((-3,-4,4),(.38,.83,1),5,1450),
                                   ((-4,3,1),(1,.57,.23),2,720),
                                   ((4,0,-4),(.71,.82,1),5,460)]:
        bpy.ops.object.light_add(type="AREA",location=point)
        light = bpy.context.object
        light.data.energy = power
        light.data.color = color
        light.data.size = size
        light.rotation_euler = (-Vector(point)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(3.9,2.6,-5.3))
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = (Vector((-.33,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = 50
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath = str(OUT/"Drifter.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    build()
    if "--preview" in sys.argv:
        preview()
