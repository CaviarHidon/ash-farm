"""Run with Blender -b --factory-startup -P build.py [-- --preview]."""
import json
from math import cos, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "ArtSource/Jetpack"
sys.path.insert(0, str(HERE.parent / "M04/Warehouse"))
sys.dont_write_bytecode = True
from build_station import PALETTE, Station, bake_labels, build_material, collection, export_part, make_part

BODY, PLUME = "Jetpack_Frame", "Jetpack_Plume"
# Coordinates are in cm. +X is the wearer's forward direction. The harness
# mounts at (0,0,0) and Blender's +Y becomes Unreal's left during FBX import.
EXIT = (-13.5,13.5,-22.)


def skin(s, group, material, centre, rings, n=16):
    """Loft a capped profile bottom-to-top about a vertical axis."""
    x,y,z = centre
    verts = [(x+r*cos(i*tau/n), y+r*sin(i*tau/n), z+h)
             for h,r in rings for i in range(n)]
    k = len(verts)-n
    faces = [tuple(reversed(range(n))), tuple(range(k,len(verts)))]
    for j in range(0,k,n):
        for i in range(n):
            a,b = j+i,j+(i+1)%n
            faces.append((a,b,b+n,a+n))
    s.prism(group,material,verts,faces)


def frame(s):
    s.pivot(BODY,(0,0,0))

    def box(mat,at,size,bevel=.3,rot=(0,0,0)):
        s.box(BODY,mat,at,size,bevel,rot)

    def rod(mat,a,b,r,n=10):
        s.cyl(BODY,mat,a,b,r,n)

    # Curved padded saddle against the spine. A short raised rescue handle and
    # exposed frame rails leave daylight between the twin pressure vessels.
    box("rubber",(-2.5,0,.5),(4.6,21,32),1.6)
    box("steel",(-5.3,0,1),(3.8,24,35),1.5)
    box("dark",(-10,0,0),(9.6,13.8,31),1.6)
    box("orange",(-15,0,3),(3.9,11.2,26),1.5)
    box("ink",(-17,0,8),(1,9,11))
    box("steel",(-17.6,0,10),(.9,8.7,6.7))
    s.text(BODY,"enamel","J7",(-18.12,0,10),3.7,"left")
    for i in range(5):
        box("ink",(-17.55,0,3.3-i*1.48),(1,8.6,.94),.16)
        box("steel",(-18,0,3.25-i*1.48),(.66,7.9,.51),.09,(0,-21,0))
    box("dark",(-16.7,0,-8),(4.4,10.3,7),1.2)
    box("ink",(-19,0,-8),(.6,8.6,4))
    for i in range(5):
        box("cyan" if i<4 else "steel",(-19.36,-3.1+i*1.56,-8),(.39,.94,2.3),.06)
    box("steel",(-10,0,-14.6),(10.3,13,3.2),.6)
    rod("dark",(-7,-5,21),(-7,5,21),1.1)
    rod("rubber",(-7,-3.9,21),(-7,3.9,21),1.36)
    for d in (-1,1):
        box("rubber",(-1.6,d*7.8,3),(3.1,5.4,26),1.1)
        rod("dark",(-6.5,d*5,12),(-7,d*5,21),1.08)
        rod("steel",(-5,d*9,-15),(-5,d*9,18),1.42)
        for z in (-11,12):
            box("dark",(-8,d*10,z),(5,17,4.6),.7)
            box("orange",(-7,d*18,z),(4,2.9,5),.65)
            rod("zinc",(-7,d*19,z),(-7,d*19.9,z),1,6)
        for z in (-6.8,13):
            rod("zinc",(-16,d*4.4,z),(-17.3,d*4.4,z),.47,6)

        # Coaxial shrouds, heat breaks and a recessed white-hot throat.
        x,y = EXIT[0],d*EXIT[1]
        def shroud(mat,*rings):
            skin(s,BODY,mat,(x,y,0),rings,20)
        shroud("dark",(-21.9,6.35),(-21.4,6.95),(-16,5.4),(-14.5,5.4),
               (-10,6.8),(12,6.8),(15,5.9),(16,4))
        shroud("orange",(-8.7,6.9),(-7.6,7.62),(9.1,7.62),(11.5,6.9))
        shroud("steel",(11.1,7),(12,7.44),(14.7,7.44),(15.7,6.2),(16.2,5.2))
        shroud("ink",(15.8,4.8),(16.38,4.8))
        shroud("zinc",(16.3,2.4),(17.4,2.3),(17.65,1.6))
        shroud("steel",(-21.92,6.9),(-21.26,7.16),(-20.6,7.16),(-20.5,6.84))
        shroud("ink",(-22,5.9),(-21.85,5.9))
        shroud("frost",(-22.02,4.7),(-21.95,4.7))
        shroud("steel",(-15.6,6.1),(-14.7,6.6),(-11.3,7.6),(-9,7.6),(-8.2,6.8))
        shroud("cyan",(-16.25,5.62),(-15.52,5.62))
        shroud("cyan",(10.4,7.26),(11.2,7.26))
        for z in (-7.5,6.8):
            shroud("dark",(z,7.78),(z+2.05,7.78))
            shroud("zinc",(z+.72,7.88),(z+1.22,7.88))
        # Fan vanes around the pressure cap and independent heat shields
        # over the flaring lower bell.
        for i in range(10):
            a = i*tau/10
            box("steel",(x+3.35*cos(a),y+3.35*sin(a),16.54),
                (2.45,.42,.43),.06,(0,0,i*36+18))
            box("dark",(x+6.36*cos(a),y+6.36*sin(a),-18.65),
                (.72,1.5,4.9),.15,(0,-16,i*36))
        for sign in (-1,1):
            rod("dark",(x-5.5,y+sign*5.4,-8.4),(x-5.5,y+sign*5.4,9.5),.63)
        # A keyed inspection panel, dash of paint and a fluted orange fairing.
        box("dark",(x-7.5,y,.58),(1.3,6.4,11.4),.64)
        box("steel",(x-8.23,y,.58),(.68,5.7,10.4),.25)
        box("ink",(x-8.69,y,1.1),(.58,4.65,7.3),.22)
        for j in range(3):
            box("cyan",(x-9.07,y,3.05-j*1.92),(.31,2.91,.61),.1)
        for k in (-1,1):
            rod("zinc",(x-8.2,y+1.84*k,-3.6),(x-8.8,y+1.84*k,-3.6),.41,6)
        # The rear cable feeds into the central regulator.
        a,b,c = (-13,d*4,14),(-15,d*6,18),(-15,d*10,15)
        rod("orange",a,b,.83)
        rod("orange",b,c,.83)
        rod("dark",a,(-14,d*5,16),1.03)
        rod("zinc",(-15,d*9,15.8),c,1.1)


def exhaust(s):
    # One nozzle-local mesh is instanced twice by AGreylineJetpack.
    s.pivot(PLUME,EXIT)
    skin(s,PLUME,"cyan",EXIT,[(-38,.14),(-26,1.35),(-18,1.62),(-14,2.63),
                              (-8,2.1),(-3,3.86),(.45,4.44)],14)
    skin(s,PLUME,"frost",EXIT,[(-15,.18),(-9,2.76),(-4.5,3.48),(.4,4.62)],14)
    for i in range(7):
        a = tau*i/7
        x,y,z = EXIT
        tip = (x+3.64*cos(a),y+3.64*sin(a),z)
        skin(s,PLUME,"cyan",tip,[(-12-i%4*3,.09),(-4,.56),(.25,.9)],6)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = "METRIC"
    OUT.mkdir(exist_ok=True, parents=True)
    s = Station()
    frame(s)
    exhaust(s)
    bake_labels(s)
    coll = collection("Greyline J7")
    groups = []
    materials = {key:build_material(key,PALETTE[key])
                 for key in sorted({m for g in s.groups.values() for m in g.slots})}
    for name,g in s.groups.items():
        obj = make_part(name,g,s.pivots[name],coll,materials,smooth=True)
        if obj.data.validate(verbose=True):
            raise ValueError("Invalid geometry on "+name)
        obj.data.calc_loop_triangles()
        if any(tri.area<1e-12 for tri in obj.data.loop_triangles):
            raise ValueError("Degenerate triangle on "+name)
        export_part(obj,[],OUT)
        groups.append(dict(name=name,file=name+".fbx",materials=g.slots,
                           triangles=len(obj.data.loop_triangles)))
        if name==PLUME:
            twin = obj.copy()
            twin.location.y *= -1
            coll.objects.link(twin)
    bpy.ops.object.select_all(action="DESELECT")
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            space=area.spaces.active
            space.region_3d.view_distance=1.15
            space.region_3d.view_location=(-.1,0,-.12)
            space.region_3d.view_rotation=Vector((-6,3,2)).to_track_quat("Z","Y")
            space.shading.color_type="MATERIAL"
    (OUT/"layout.json").write_text(json.dumps(dict(groups=groups,exit_cm=EXIT),indent=2)+"\n",encoding="utf8")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Jetpack.blend"),compress=True)
    print("JETPACK_EXPORT_OK",groups)


def preview():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 10
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 760,930
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color=(.085,.118,.15)
    for point,color,size,power in [((-.64,.46,.95),(1,.85,.64),1.,48),
                                   ((-.32,-1,.33),(.51,.71,1.),.88,39),
                                   ((.9,.4,.5),(.58,.84,1.),.8,57)]:
        bpy.ops.object.light_add(type="AREA",location=point)
        light=bpy.context.object
        light.data.energy=power
        light.data.color=color
        light.data.size=size
        light.rotation_euler=(-Vector(point)).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add(location=(-1.65,.79,.49))
    cam=scene.camera=bpy.context.object
    cam.rotation_euler=(Vector((-.1,0,-.18))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=64
    scene.render.filepath=str(OUT/"Jetpack.png")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    build()
    if "--preview" in sys.argv:
        preview()
