"""Blender -b --factory-startup --python-exit-code 1 -P Tools/Caldera/build_foundry.py -- --preview

The smelter king. Parts share a bind pose in centimetres, +X forward. Mesh
origins are the physical joints used by AEclipseFoundry in Unreal.
"""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/"ArtSource/Caldera/Foundry"
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT/"Tools/M04/Warehouse")]
from build_station import Station, make_part, build_material, PALETTE, export_part, collection
from build_basin import LAND
from warden import sweep, pod, arc


BODY = "Foundry_Body"


def stack(s):
    # The back carries a scorched bell mouth bound with two twisting flues.
    x = -97
    for low,high,r,R,m in ((315,424,127,105,"rust"),(416,455,114,95,"brass"),
                            (446,572,89,63,"basalt"),(552,589,74,93,"rust"),
                            (585,611,101,102,"brass"),(608,628,94,93,"dark"),
                            (625,633,79,78,"signal"),(632,637,59,56,"fault_warm")):
        sweep(s,BODY,m,[(x,0,low),(x,0,high)],[r,R],20)
    for i in range(10):
        a = tau*i/10
        path = [(x+r*cos(a+t),r*sin(a+t),z)
                for r,t,z in ((108,0,412),(98,.22,453),(89,.55,497),(77,.94,541),(79,1.21,582))]
        sweep(s,BODY,"brass" if i%2 else "dark",path,[14,14,12,11,10],8)
        hot = [(x+1.09*(u-x),v*1.09,w) for u,v,w in path[1:]]
        sweep(s,BODY,"signal",hot,[2.4,4,2.8,1.7],6)
        # Individual firebrick fins and a chipped refractory lip around the flue.
        for j in range(2):
            u=a+j*tau/20
            d=8*sin(5.31*(i*2+j))
            sweep(s,BODY,"rust" if (i+j)%3 else "basalt",
                  [(x+r*cos(u),r*sin(u),z) for r,z in ((77,568),(94,585),(98,611+d),(95,619+d))],
                  [(12,7),(15,9),(14,8),(12,5)],6,(-sin(u),cos(u),0))
            s.cyl(BODY,"dark",(x+87*cos(u),87*sin(u),622),(x+87*cos(u),87*sin(u),633),5.5,6)
        p = (x+91*cos(a),91*sin(a),606)
        q = (x+114*cos(a),114*sin(a),631+16*cos(3*a))
        t = (x+119*cos(a),119*sin(a),663+21*cos(3*a))
        sweep(s,BODY,"dark",[p,q,t],[19,14,2],7)
    for sign in (-1,1):
        path = [(-124,104*sign,361),(-149,108*sign,403),(-181,123*sign,451),(-209,133*sign,502)]
        sweep(s,BODY,"dark",path,[46,42,35,42],12)
        for i in range(3):
            a = Vector(path[2]).lerp(Vector(path[3]),i*.37)
            s.cyl(BODY,"brass",a,a+Vector((-5,2*sign,9)),41+i*2,12)
        s.cyl(BODY,"signal",path[-1],(-211,134*sign,506),31,12)
    g = "Foundry_Plume"
    s.pivot(g,(x,0,636))
    for i in range(9):
        a = tau*i/9
        path = [(x+r*cos(a+t),r*sin(a+t),z) for r,t,z in
                ((41,0,633),(49,.31,652),(35,.73,671),(27,1.2,707+23*cos(4*a)))]
        sweep(s,g,"signal" if i%3 else "fault_warm",path,[12,14,7,.4],6)
        pod(s,g,"fault_amber",(x+59*cos(a),59*sin(a),689+24*sin(3*a)),(2.8,2.8,8),8)
    sweep(s,g,"fault_warm",[(x,0,634),(x,0,672),(x-14,5,724)],[37,26,.8],9)


def hull(s):
    s.pivot(BODY,(0,0,245))
    pod(s,BODY,"dark",(-12,0,238),(214,197,127),24)
    # Interleaved cast-metal plates grow wider toward the shoulder sockets.
    for i,(x,w,h) in enumerate(((-161,138,98),(-96,193,128),(-29,222,140),(35,213,135),(88,165,115))):
        z = 254+7*cos(i*1.2)
        sweep(s,BODY,"rust" if i%2 else "basalt",
              [(x+56,0,z),(x+22,0,z+14),(x-31,0,z+22),(x-56,0,z+16)],
              [(.66*w,.83*h),(.91*w,.93*h),(w,h),(.73*w,.8*h)],18,(0,1,0))
        sweep(s,BODY,"brass",[(x-21,0,z+22),(x-30,0,z+22),(x-39,0,z+21)],
              [(w*.99,h*.99),(w+3,h+3),(.93*w,.98*h)],18,(0,1,0))
        sweep(s,BODY,"signal",[(x-14,0,z+20),(x-19,0,z+20)],
              [(w*.99,h*1.006),(w,h*1.007)],18,(0,1,0))
        for sign in (-1,1):
            spur = [(x+14,sign*(w-44),z+35),(x-24,sign*(w+14),z+49),
                    (x-59,sign*(w+31),z+79),(x-101,sign*(w+43),z+109)]
            sweep(s,BODY,"dark",spur,[33,31,19,1],8)
            # A socket at the base avoids coincident spike faces along the tip.
            sweep(s,BODY,"brass",[Vector(spur[1]).lerp(Vector(spur[2]),t) for t in (0,.2,.41)],
                  [34,34,27],8)
            for j in range(3):
                a = .26+j*.28
                p = (x-29,sign*(w+3)*cos(a),z+22+(h+3)*sin(a))
                pod(s,BODY,"brass",p,(8,11,10),8)
    # Ringed heart behind the mandibles and raised compound eyes.
    pod(s,BODY,"basalt",(132,0,247),(81,136,126),20)
    for x,r,w,m in ((172,102,18,"rust"),(184,89,11,"brass"),(192,77,7,"signal"),(194,70,6,"dark")):
        arc(s,BODY,m,x,245,r,w)
    g = "Foundry_Heart"
    s.pivot(g,(204,0,245))
    pod(s,g,"signal",(204,0,245),(29,64,65),24)
    pod(s,g,"fault_amber",(218,0,245),(23,50,53),22)
    pod(s,g,"fault_warm",(232,0,245),(16,31,38),16)
    for i in range(12):
        angle = tau*i/12
        p = (184,100*cos(angle),245+100*sin(angle))
        s.cyl(BODY,"brass",p,(202,*p[1:]),8,6)
        path = [(x,r*cos(angle+t),245+r*sin(angle+t)) for x,r,t in
                ((192,78,0),(221,59,.08),(239,42,.24))]
        sweep(s,BODY,"dark",path,[8,8,2.7],7)
        # Deep shutter lips cast a broken shadow across the exposed furnace.
        vane=[(x,r*cos(angle+t),245+r*sin(angle+t)) for x,r,t in
                ((189,91,.16),(217,66,.18),(238,49,.29),(242,40,.40))]
        sweep(s,BODY,"rust",vane,[(14,7),(11,7),(8,5),.72],7,(0,-sin(angle),cos(angle)))
        s.cyl(BODY,"dark",(199,*p[1:]),(205,*p[1:]),4.8,6)
    for sign in (-1,1):
        sweep(s,BODY,"basalt",[(97,82*sign,298),(129,116*sign,348),(137,122*sign,386)],[32,28,19],9)
        for mat,x,r in (("dark",142,36),("brass",158,30),("signal",173,22),("fault_warm",180,10)):
            pod(s,BODY,mat,(x,122*sign,383),(15,r,r*.94),16)
        # Protective hoods and compound eye facets under the scorched brows.
        for i in range(7):
            a=tau*i/7
            pod(s,BODY,"dark",(185,122*sign+14*cos(a),383+11*sin(a)),(4,5,5),7)
        sweep(s,BODY,"basalt",[(141,95*sign,383),(150,109*sign,411),
              (157,130*sign,410),(168,153*sign,391),(172,158*sign,369)],
              [13,(21,13),(19,14),11,1.8],8)
        for i in range(3):
            z=286-36*i
            sweep(s,BODY,"rust",[(114,110*sign,z),(175,121*sign,z+7),
                  (213,105*sign,z-9),(242,69*sign,z-27)],[29,31,22,2],8)
        sweep(s,BODY,"brass",[(94,48*sign,166),(154,58*sign,141),(219,43*sign,136),
              (258,19*sign,169)],[21,24,17,1],8)
        sweep(s,BODY,"dark",[(85,110*sign,351),(114,146*sign,413),
              (109,172*sign,459),(81,201*sign,491)],[28,26,17,.8],8)
    stack(s)


def legs(s,sign,suffix):
    for i,(name,x,y,h,u,v,w,z) in enumerate((("Fore",59,152,203,86,205,368,281),
                                            ("Mid",-46,154,196,-68,-74,427,317),
                                            ("Rear",-139,124,191,-261,-366,336,293))):
        g="Foundry_"+name+suffix
        hip=(x,sign*y,h)
        knee=(u,sign*(w-77),z)
        ankle=(v,sign*(w-9),78)
        foot=(v-18,sign*w,-1)
        s.pivot(g,hip)
        a,b,c = Vector(hip), Vector(knee), Vector(ankle)
        sweep(s,g,"dark",[a,a.lerp(b,.47),b],[45,51,38],10)
        sweep(s,g,"rust",[a.lerp(b,t) for t in (.12,.24,.72,.79)],[49,59,59,48],9)
        sweep(s,g,"brass",[a.lerp(b,t) for t in (.25,.29,.34)],[59,62,58],9)
        pod(s,g,"dark",knee,(54,54,53),14)
        for mat,r,dis in (("brass",39,48),("dark",30,56),("signal",21,60)):
            s.cyl(g,mat,b+Vector((0,sign*(dis-16),0)),b+Vector((0,sign*dis,0)),r,10)
        # The recessed knee pivot is held by four hex-head pins.
        for j in range(4):
            a=tau*(j+.5)/4
            pin=b+Vector((31*cos(a),sign*46,31*sin(a)))
            s.cyl(g,"dark",pin,pin+Vector((0,sign*7,0)),5.4,6)
        s.cyl(g,"dark",b+Vector((0,sign*59,0)),b+Vector((0,sign*63,0)),13,10)
        sweep(s,g,"basalt",[b,b.lerp(c,.27),b.lerp(c,.65),c],[40,48,35,19],10)
        for sign_x in (-1,1):
            path = [b.lerp(c,t)+Vector((sign_x*d,sign*d*.52,0))
                    for t,d in ((.22,39),(.42,36),(.69,29),(.88,22))]
            sweep(s,g,"brass" if sign_x<0 else "signal",path,[4,7,6,3],6)
        sweep(s,g,"rust",[b.lerp(c,t) for t in (.11,.21,.31)],[38,54,45],10)
        sweep(s,g,"brass",[b.lerp(c,t) for t in (.73,.78)],[38,36],10)
        sweep(s,g,"dark",[b,b+Vector((-15,sign*38,55)),b+Vector((-37,sign*71,104))],
              [27,19,1],7)
        pod(s,g,"brass",ankle,(31,28,30),12)
        # Flexible overlapping greaves telescope over the bend at the ankle.
        for j in range(3):
            t=.78+j*.056
            sweep(s,g,"dark" if j%2==0 else "rust",[b.lerp(c,t+u) for u in (0,.02,.057)],
                  [35-j*3,37-j*3,34-j*3],9)
        sweep(s,g,"dark",[ankle,(v+6,sign*(w+14),41),foot],[26,31,7],8)
        sweep(s,g,"brass",[ankle,(v-25,sign*(w-24),48),(v-54,sign*(w-27),11)],[18,14,1],7)


def claw(s, sign, suffix):
    g = "Foundry_Grip"+suffix
    j = "Foundry_Jaw"+suffix
    heavy = suffix=="R"
    scale = 1.15 if heavy else .78
    arm = [(94,141*sign,230),(142,221*sign,187),(193,300*sign,202),(267,304*sign,211)]
    s.pivot(g,arm[0])
    s.pivot(j,(278,304*sign,239))
    sweep(s,g,"dark",arm,[48,54,51,45],12)
    sweep(s,g,"brass",[(137,212*sign,192),(149,228*sign,192),(161,244*sign,195)],[55,65,58],10)
    pod(s,g,"rust",(192,299*sign,205),(66,71,71),14)
    for mat,x,w in (("dark",355,45),("brass",367,38),("signal",378,26)):
        s.cyl(g,mat,(194,(x-16)*sign,205),(194,x*sign,205),w,12)
    def p(x,y,z):
        return 278+x*scale, sign*(304+y*scale), 239+z*scale
    sweep(s,g,"rust",[p(*a) for a in ((-85,0,-16),(-12,5,-33),(57,7,-53),(108,0,-68),(152,-21,-66))],
          [(48*scale,46*scale),(84*scale,85*scale),(79*scale,62*scale),
           (51*scale,36*scale),(21*scale,21*scale)],12,(0,1,0))
    # Heavy hammer claw has a flattened striking shoe; the other claw is a tong.
    if heavy:
        s.box(g,"dark",p(51,4,-103),(182,161,33),9)
        for i in range(6):
            s.box(g,"brass",p(-6+i*22,4,-117),(15,148,15),3)
        for i in range(3):
            s.box(g,"brass",p(-5+i*33,80-i*4,-46),(21,22,88),4,(0,-11,0))
    for i in range(4):
        x=47+i*36
        sweep(s,g,"brass" if i%2 else "dark",[p(x,3,-47),p(x+7,0,-19),p(x-4,-5,-8-i*3)],
              [19*scale,13*scale,1],7)
    sweep(s,g,"dark",[p(114,-9,-68),p(149,-21,-47),p(155,-25,-18)],
          [37*scale,24*scale,1],8)
    for side in (-1,1):
        s.cyl(g,"dark",p(0,side*53,0),p(0,side*84,0),41*scale,12)
        s.cyl(g,"brass",p(0,side*82,0),p(0,side*91,0),32*scale,12)
        s.cyl(g,"signal",p(0,side*89,0),p(0,side*93,0),18*scale,12)
        s.cyl(g,"dark",p(0,side*92,0),p(0,side*97,0),11*scale,8)
        for notch in range(6):
            a=notch*tau/6
            x,z=24*cos(a),24*sin(a)
            s.cyl(g,"dark",p(x,side*90,z),p(x,side*94,z),3.7*scale,6)
        # Short, swept serrations. Stagger the wear on the two leading edges.
        for notch in range(5):
            q=notch/4
            start=(43+89*q,side*(62-34*q),-50-14*q)
            tip=(58+91*q,side*(58-28*q),-17-8*sin(2*notch+sign))
            sweep(s,g,"rust",[p(*start),p(59+81*q,side*(65-33*q),-38-6*q),p(*tip)],
                  [12*scale,10*scale,.88],6)
    shell = [(0,0,0),(25,7,57),(78,7,79),(131,-6,60),(175,-18,2)]
    sweep(s,j,"basalt" if heavy else "rust",[p(*u) for u in shell],
          [(49*scale,36*scale),(62*scale,49*scale),(52*scale,47*scale),
           (37*scale,33*scale),(3*scale,3*scale)],12,(0,1,0))
    for side in (-1,1):
        sweep(s,j,"brass",[p(*u) for u in ((0,39*side,19),(37,52*side,74),
              (87,48*side,88),(138,21*side,63),(176,-17,4))],[6,11,9,7,2],7)
    for i in range(4):
        x = 34+27*i
        h = 108+11*cos(i*1.47)
        sweep(s,j,"rust",[p(x,0,h-48),p(x-7,6,h),p(x-18,7,h+28)],
              [19*scale,16*scale,.8],7)
        sweep(s,j,"signal",[p(x,0,63),p(x-1,0,39),p(x-6,-2,21-i*3)],[9*scale,7*scale,1],7)
        for side in (-1,1):
            h=74-3*i*i
            sweep(s,j,"rust",[p(x-7,side*34,h+18),p(x,side*(57-i*4),h+5),
                  p(x+8,side*(56-i*4),h-19),p(x+15,side*27,h-39)],
                  [11*scale,9*scale,6*scale,.85],6)


def ue(p):
    return [round(float(a),4) for a in (p[0],-p[1],p[2])]


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    OUT.mkdir(parents=True,exist_ok=True)
    s = Station()
    hull(s)
    for sign, suffix in ((1,"L"),(-1,"R")):
        legs(s,sign,suffix)
        claw(s,sign,suffix)
    coll = collection("Caldera | Smelter King")
    mats, parts = {}, []
    for name,g in s.groups.items():
        pivot = s.pivots[name]
        for key in g.slots:
            if key not in mats:
                assert (ROOT/f"Content/0_/Warehouse/Greyline/Materials/M_{key}.uasset").is_file(), key
                mats[key] = build_material(key,PALETTE[key] if key in PALETTE else LAND[key])
        obj = make_part(name,g,pivot,coll,mats,{"basalt":198,"rust":121},smooth=True)
        mesh = obj.data
        assert not mesh.validate(verbose=True), name
        mesh.calc_loop_triangles()
        assert all(t.area>1.e-12 for t in mesh.loop_triangles), name
        local = [ue(Vector(v)-Vector(pivot)) for v in g.vertices]
        bounds = [[extreme(axis) for axis in zip(*local)] for extreme in (min,max)]
        export_part(obj,[],OUT)
        parts.append(dict(name=name,file=name+".fbx",pivot=ue(pivot),bounds=bounds,
                          materials=g.slots,triangles=len(mesh.loop_triangles)))
    x,y,z = zip(*(v for g in s.groups.values() for v in g.vertices))
    assert 800<max(y)-min(y)<1000 and min(z)>=-6 and 674<max(z)<750, (max(y)-min(y),min(z),max(z))
    (OUT/"layout.json").write_text(json.dumps(dict(units="cm",axes="Unreal",groups=parts),indent=2)+"\n")
    print("ASHFARM_FOUNDRY_READY",len(parts),sum(p["triangles"] for p in parts),max(y)-min(y),max(z))


def preview():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_x,scene.render.resolution_y = 1190,890
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Furnace")
    scene.world.color = (.073,.089,.11)
    bpy.ops.mesh.primitive_plane_add(size=100)
    bpy.context.object.data.materials.append(build_material("slate",LAND["basalt"]))
    for point,color,size,power in [((7,4,10),(1,.86,.64),5,2700),((-7,4,9),(.45,.72,1),6,3300),
                                   ((1,-8,6),(1,.43,.23),4,3100),((7,0,3),(.51,.58,.74),4,580)]:
        bpy.ops.object.light_add(type="AREA",location=point)
        light = bpy.context.object
        light.data.energy,light.data.color,light.data.size=power,color,size
        light.rotation_euler=(Vector((0,0,2.5))-Vector(point)).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add(location=(14.5,6.4,6.1))
    cam=scene.camera=bpy.context.object
    cam.rotation_euler=(Vector((.3,0,3.1))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=43
    scene.render.filepath=str(OUT/"Foundry.png")
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    build()
    if "--preview" in sys.argv:
        preview()
