"""Author the observatory medusa. Run Blender -b -P Tools/Caldera/build_oracle.py -- --preview."""
from math import cos, sin, tau, pi, radians
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector, Euler

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"ArtSource/Caldera/Oracle"
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE),str(ROOT/"Tools/M04/Warehouse")]
from build_station import Station, make_part, build_material, PALETTE, export_part, collection
from build_basin import LAND
from build_warden import ue
from warden import arc, pod, sweep


def polar(r,a,z):
    return (r*cos(a),r*sin(a),z)


def rib(s,g,m,profile,widths,n=7):
    a = profile[0][1]
    sweep(s,g,m,[polar(*p) for p in profile],widths,n,(-sin(a),cos(a),0))


def orbit(s,g,m,r,z,d,start=0,span=tau):
    steps=max(4,round(span*r/23))
    sweep(s,g,m,[polar(r,start+span*i/steps,z) for i in range(steps+1)],
          [d]*(steps+1),7,(0,0,1))


def bell(s):
    g='Oracle_Bell'
    s.pivot(g,(0,0,0))
    # The dark endoskeleton is visible through the slots in the carapace.
    sweep(s,g,'eclipse',[(0,0,z) for z in (70,95,138,183,217)],
          [94,236,209,136,41],24)
    for r,z,d,m in [(227,94,13,'jade'),(146,87,8,'brass'),(116,82,3,'aether'),
                    (78,215,8,'brass'),(55,227,4,'lilac')]:
        orbit(s,g,m,r,z,d)
    for i in range(16):
        a=i*tau/16
        f=i%2
        drop=10*sin(a*3+1)+6*cos(a*7)
        # Radial mantle plates arch out over a second layer of soft gills.
        rib(s,g,'geode' if f else 'jade',
            [(21,a,213),(107,a,204),(207,a,173),(272,a,122),(306+12*f,a,83),
             (281+27*f,a,37-32*f+drop)],
            [(10,13),(25,27),(44,29),(55,24),(57,18),.8],9)
        rib(s,g,'eclipse',
            [(94,a,209),(166,a,193),(231,a,167),(276,a,128),(305,a,86)],
            [9,16,18,12,2],7)
        rib(s,g,'brass',[(47,a,225),(119,a,224),(194,a,198),(268,a,150),
                         (308,a,100),(311+8*f,a,68),(283+26*f,a,37-32*f+drop)],
            [6,10,8,9,6,4,.5])
        rib(s,g,'aether' if f else 'lilac',
            [(90,a,230),(132,a,228),(205,a,201),(272,a,152),(313,a,104),(322,a,83)],
            [1,2,3,2.5,1.7,.43])
        rib(s,g,'eclipse',[(124,a,83),(220,a,71),(265,a,51),(274,a,20-11*f)],
            [(18,21),(41,16),(32,14),.6])
        rib(s,g,'aether',[(132,a,76),(177,a,56),(239,a,46),(272,a,27-11*f)],
            [1,3.7,3,.7])
        # Raised folds shade the soft tissue between the rigid lobes.
        for side in (-1,1):
            t=a+side*.09
            rib(s,g,'jade',[(130,a,77),(171,t,61),(221,t+.026*side,55),
                       (255,t+.033*side,46),(275,t,20-12*f+drop*.4)],
                [(5,6),(9,8),(12,9),(10,6),.7],6)
            rib(s,g,'eclipse',[(184,t,189),(241,t,151),(285,t,117),
                  (303+10*f,t,83),(290+12*f,t,55+drop*.61)],
                  [3.3,6,5,5,.48],6)
        opening=a+pi/16
        pod(s,g,'brass',polar(258,opening,84),(15,15,14),10)
        pod(s,g,'lilac',polar(258,opening,72),(8,8,9),10)
        # The apex is a crown of spiralling chalices with broken tips.
        if f:
            rib(s,g,'brass',[(37,a,195),(63,a+.12,236),(92,a+.29,264),
                             (83,a+.42,309),(56,a+.57,340)],
                [(21,16),(17,11),(12,13),(9,8),.45])
            rib(s,g,'jade',[(57,a,202),(112,a+.15,233),(144,a+.33,274)],
                [(14,16),(23,13),.62])
    pod(s,g,'lilac',(0,0,270),(42,42,75),16)
    orbit(s,g,'brass',55,247,5)
    orbit(s,g,'brass',94,274,4)


def underside(s):
    g='Oracle_Lower'
    s.pivot(g,(0,0,-173))
    for r,z,d,m in [(137,-71,13,'eclipse'),(148,-82,5,'brass'),(129,-92,4,'aether'),
                    (118,-105,3,'lilac')]:
        orbit(s,g,m,r,z,d)
    for i in range(12):
        a=i*tau/12
        # Oblique ribs clasp the underside behind the sight line.
        rib(s,g,'brass',[(61,a-.25,4),(79,a-.15,-16),(111,a-.07,-48),(140,a,-86)],
            [5,7,4,7])
        # Inner petals flare, leaving the nadir aperture open to the player.
        rib(s,g,'geode',[(133,a,-76),(156,a+.13,-95),(175,a+.22,-119),
                         (170,a+.28,-146),(136,a+.33,-172)],
            [(27,13),(42,22),(38,25),(28,14),.7])
        rib(s,g,'brass',[(132,a,-81),(160,a+.10,-98),(191,a+.21,-131),
                         (184,a+.27,-157),(152,a+.37,-199)],
            [(17,7),(23,15),(20,11),(11,9),.5])
        pod(s,g,'amber_arc',polar(194,a+.21,-132),(7,7,11),8)
        rib(s,g,'aether',[(130,a,-86),(131,a+.12,-121),(153,a+.25,-149),
                          (138,a+.34,-171)],[1,4,3,.43])
        a+=pi/12
        rib(s,g,'eclipse',[(158,a,-84),(189,a,-117),(218,a,-172),
                           (216,a,-214),(194,a,-238+12*cos(a*5))],
            [9,(20,12),(16,8),(6,5),.4])
        rib(s,g,'lilac',[(190,a,-122),(226,a,-173),(220,a,-208)],[.6,4,.3])
    plate=s.groups[g]
    plate.vertices=[(x,y,z-81) for x,y,z in plate.vertices]


def lens(s):
    g='Oracle_Lens'
    s.pivot(g,(0,0,0))
    pod(s,g,'jade',(0,0,0),(98,111,111),24)
    for x,r,w,m in [(0,112,8,'brass'),(26,107,3,'aether'),(56,92,8,'brass'),
                    (66,90,3,'lilac'),(75,82,5,'eclipse')]:
        arc(s,g,m,x,0,r,w)
    pod(s,g,'eclipse',(69,0,0),(33,84,84),24)
    pod(s,g,'aether',(85,0,0),(21,60,60),24)
    pod(s,g,'geode',(101,0,0),(13,52,52),32)
    for i in range(12):
        a=i*tau/12
        arc(s,g,'brass',93,0,68,4,a+.035,a+.468)
        sweep(s,g,'brass',[(x,r*cos(a),r*sin(a)) for x,r in
                           [(76,86),(92,76),(102,62 if i%3 else 51)]],[7,5,.6],6)
        sweep(s,g,'jade',[(x,r*cos(a+t),r*sin(a+t)) for x,r,t in
              [(87,70,.12),(102,57,.29),(109,40,.5),(112,26,.72)]],
              [3.5,5,4,.46],6)
        pod(s,g,'brass',(95,76*cos(a+.23),76*sin(a+.23)),(3.8,4.6,4.6),7)
        if i%3==0:
            sweep(s,g,'aether',[(114,r*cos(a),r*sin(a)) for r in [4,14,45]],
                  [9,7,.45],6)
    pod(s,g,'frost',(112,0,0),(11,14,14),14)
    # The sight line has two faint flanking filaments.
    g='Oracle_Beam'
    s.pivot(g,(0,0,0))
    sweep(s,g,'fault_amber',[(0,0,0),(13,0,0),(89,0,0),(100,0,0)],[2.6,1.2,.8,.27],7)
    for k in (-1,1):
        sweep(s,g,'lilac',[(0,k*6,0),(31,k*3,0),(97,0,0)],[1.5,.65,.18],5)


def dial(s,outer):
    g='Oracle_Outer' if outer else 'Oracle_Inner'
    s.pivot(g,(0,0,0))
    r=399 if outer else 365
    for i in range(8):
        a=i*pi/4
        orbit(s,g,'brass',r,0,7,a+.03,.725)
        orbit(s,g,'jade' if outer else 'geode',r-14,0,4,a+.042,.701)
        span=.415 if (i==3 and not outer) or (i==6 and outer) else .64
        for side in (-1,1):
            orbit(s,g,'aether' if outer else 'lilac',r,side*6,1.8,a+.061,span)
            for t in (.074,.694):
                u=a+t
                rib(s,g,'brass',[(r-17,u,0),(r-7,u,side*6),(r+3,u,side*8),
                                 (r+8,u,side*2)],[(5,4),(5,4),(4,3),2.5],6)
        for j in range(1,6):
            u=a+j*pi/24
            rib(s,g,'brass',[(r-8,u,0),(r+4,u,0),(r+(19 if j==3 else 12),u,0)],
                [1.8,3.1,.5],5)
        pod(s,g,'brass',polar(r,a,0),(12,12,18),8)
        if i%2==0:
            pod(s,g,'amber_arc' if outer else 'aether',polar(r,a,-14),(9,9,12),8)
            rib(s,g,'brass',[(r,a,11),(r+7,a,26),(r+21,a,43)],[6,4,.4],6)
        else:
            # Suspended miniature astrolabes glide along the meridian.
            rib(s,g,'geode',[(r,a,-43),(r,a,-15),(r,a,0),(r,a,23),(r,a,51)],
                [.4,12,16,11,.4])
            orbit(s,g,'brass',r+8,0,3,a-.065,.13)
            pod(s,g,'lilac',polar(r+12,a,0),(9,9,9),8)


def streamer(s):
    g='Oracle_Stream'
    s.pivot(g,(0,0,0))
    chain=[(0,0,0),(25,4,-47),(60,17,-90),(74,33,-147),(69,38,-205),
           (47,25,-260),(42,6,-301),(49,-10,-345),(81,-14,-389),(107,3,-413)]
    sweep(s,g,'jade',chain,[13,15,12,11,8,7,6,5,3,.5],8)
    sweep(s,g,'lilac',[(x+10-i*.87,y-2,z) for i,(x,y,z) in enumerate(chain)],
          [2.4,3.1,2.8,2,1.8,2.2,1.6,1.2,.9,.3],6)
    for i in [2,4,6,8]:
        x,y,z=chain[i]
        sweep(s,g,'brass',[(x,y,z+12),(x,y,z+5),(x,y,z-2),(x,y,z-7)],
              [11-i*.68,15-i*.78,14-i*.78,10-i*.7],8)
        sweep(s,g,'geode',[(x,y,z+12),(x+17,y+7,z),(x+23,y+14,z-41),(x+17,y+16,z-58)],
              [5,11,7,.3],6)
        pod(s,g,'lilac',(x+18,y+6,z-5),(6,6,10),8)
        sweep(s,g,'geode',[(x-4,y,z+11),(x-16,y-3,z+2),(x-22,y+3,z-27-i)],
              [4,7,.4],6)
    sweep(s,g,'lilac',[chain[-3],(66,-33,-369),(94,-43,-405),(137,-33,-438)],
          [1.5,2,1.4,.32],5)


def pose(objects,coll):
    # Match the game bind pose, including the alternating length of the eight arms.
    for name,rot in [('Outer',(12,-11,0)),('Inner',(-14,-9,10)),('Lens',(0,21,5))]:
        objects['Oracle_'+name].rotation_euler=Euler(tuple(map(radians,rot)),'XYZ')
    for i in range(8):
        arm=objects['Oracle_Stream']
        if i:
            arm=arm.copy()
            coll.objects.link(arm)
        a=(i+.5)*tau/8
        arm.location=Vector(polar(145,a,-152))/100
        arm.rotation_euler=Euler((.08*cos(3*a),-.09*sin(3*a),a),'XYZ')
        arm.scale=(1,1,.79 if i%2==0 else .65)
    beam=objects['Oracle_Beam']
    beam.hide_render=beam.hide_viewport=True


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.scene.unit_settings.system='METRIC'
    OUT.mkdir(parents=True,exist_ok=True)
    s=Station()
    bell(s)
    underside(s)
    lens(s)
    dial(s,True)
    dial(s,False)
    streamer(s)
    coll=collection("Oracle of the Split Dome")
    objects,mats={},{}
    parts=[]
    for name,g in s.groups.items():
        pivot=s.pivots[name]
        for key in g.slots:
            if key not in mats:
                assert (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file(), key
                mats[key]=build_material(key,PALETTE[key] if key in PALETTE else LAND[key])
        obj=objects[name]=make_part(name,g,pivot,coll,mats,smooth=True)
        mesh=obj.data
        assert not mesh.validate(verbose=True), name
        mesh.calc_loop_triangles()
        assert all(t.area>1.e-12 for t in mesh.loop_triangles),name
        local=[ue(Vector(v)-Vector(pivot)) for v in g.vertices]
        bounds=[[extreme(axis) for axis in zip(*local)] for extreme in (min,max)]
        export_part(obj,[],OUT)
        parts.append(dict(name=name,file=name+".fbx",pivot=ue(pivot),bounds=bounds,
                          materials=g.slots,triangles=len(mesh.loop_triangles)))
    pose(objects,coll)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.region_3d.view_distance=12.5
            view.region_3d.view_location=(0,0,-.8)
            view.region_3d.view_rotation=Vector((10,1,-4)).to_track_quat("Z","Y")
            view.shading.color_type='MATERIAL'
    (OUT/"layout.json").write_text(json.dumps(dict(units="cm",axes="Unreal",groups=parts),indent=2)+"\n")
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Oracle.blend"),compress=True)
    print("ORACLE_READY",[(p["name"],p["triangles"]) for p in parts])


def preview():
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=10
    scene.cycles.use_denoising=True
    scene.render.resolution_x,scene.render.resolution_y=1140,1140
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new("Vault")
    scene.world.color=(.044,.055,.079)
    for point,color,size,power in [((5,3,7),(1,.8,.52),4,1100),
                                   ((-3,-4,4),(.38,.83,1),5,1900),
                                   ((-4,3,1),(1,.57,.23),2,930),
                                   ((4,0,-4),(.5,.73,1),5,490)]:
        bpy.ops.object.light_add(type="AREA",location=point)
        light=bpy.context.object
        light.data.energy,light.data.color,light.data.size=power,color,size
        light.rotation_euler=(-Vector(point)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(13.4,1.7,-4.3))
    cam=scene.camera=bpy.context.object
    cam.rotation_euler=(Vector((0,0,-.81))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=47
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(OUT/"Oracle.png")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    build()
    if "--preview" in sys.argv:
        preview()
