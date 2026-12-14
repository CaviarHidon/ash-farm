"""Offline diorama for the creature field guide. Geometry is the exported rig at 1:1 scale."""
from math import tau, cos, sin, radians
from random import Random
import bpy
from mathutils import Vector, Matrix
from build_station import Station, collection, make_part, finish, build_material
from fauna_geo import ball, shard, tube


def face(obj,at):
    obj.rotation_euler = (Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()


def light(name, xyz, energy, color, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.color, data.shape, data.size = energy, color, "DISK", size
    obj = bpy.data.objects.new(name, data)
    obj.location = xyz
    face(obj,(0,0,.8))
    bpy.context.scene.collection.objects.link(obj)


def sky(mats):
    """High desert at first light, with a mineral moon and two orbital dust bands."""
    mat = bpy.data.materials.new("Sky")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    emit = nodes.new("ShaderNodeEmission")
    coords = nodes.new("ShaderNodeTexCoord")
    xyz = nodes.new("ShaderNodeSeparateXYZ")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (.84,.39,.16,1)
    ramp.color_ramp.elements[1].color = (.012,.023,.074,1)
    for pos, col in [(.39,(1.9,.64,.28,1)),(.47,(.93,.40,.29,1)),
                     (.53,(.19,.25,.38,1)),(.61,(.021,.073,.146,1)),
                     (.69,(.009,.021,.065,1))]:
        ramp.color_ramp.elements.new(pos).color = col
    links.new(coords.outputs["Generated"],xyz.inputs[0])
    links.new(xyz.outputs["Y"],ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"],emit.inputs["Color"])
    links.new(emit.outputs["Emission"],nodes.get("Material Output").inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=22,location=(0,15,-.7),rotation=(radians(90),0,0))
    plane = bpy.context.object
    plane.data.materials.append(mat)
    for ray in ("shadow","diffuse","glossy","transmission"):
        setattr(plane,"visible_"+ray,False)


def render_group(models, mats, art):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 8
    scene.render.resolution_x, scene.render.resolution_y = 1600,960
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - High Contrast"
    scene.view_settings.exposure = .07
    world = bpy.data.worlds.new("Twilight")
    world.use_nodes = True
    world.node_tree.nodes.get("Background").inputs["Color"].default_value = (.11,.21,.39,1)
    scene.world = world
    bpy.context.view_layer.update()
    for kind, x,y,z,a in [("Ram",-1.44,.61,.115,-28), ("Fox",.24,-.75,.005,-53),
                          ("Jerboa",1.33,-1.49,.008,222)]:
        pose = Matrix.Translation((x,y,z)) @ Matrix.Rotation(radians(a),4,'Z')
        for obj in models[kind].objects:
            obj.matrix_world = pose @ obj.matrix_world
    den = bpy.data.objects["Den"]
    den.location = (1.87,-.23,0)
    den.rotation_euler[2] = -1.9
    grass = bpy.data.objects["Grass"]
    grass.location = (1.91,-.82,0)
    deck = collection("Dawn shelf")
    rng = Random(882)
    for x,y,k in [(-2.61,-.5,1.4),(-2,-.65,.74),(-1.59,-1.77,.59),
                  (-.57,.61,.71),(-.38,.65,.82),(.89,-2.4,.44),
                  (2.38,-.62,1.5),(1.89,.52,.86),(2.24,.18,.79),
                  (-.71,1.02,1),(-2.78,.89,.71),(-1.79,-.32,.54),
                  (-1.15,-2.27,.88),(-1.72,-2.42,.65),(-1.79,-2.31,.86),
                  (.16,-2.41,.57),(-.69,-2.52,.72)]:
        tuft = grass.copy()
        tuft.location = (x,y,-.012)
        tuft.rotation_euler[2] = rng.random()*tau
        tuft.scale = (k,k,k)
        deck.objects.link(tuft)
    for name,rgb,emission in [("Loess","554339",0),("Blue slate","343844",0),
                              ("Slate","43404a",0),("Ridge","483349",.23),
                              ("Dusk","a66563",.54),("Quartz","4fabb3",.21),
                              ("Planet","303551",.48),("Rim","ffbb89",2.7),
                              ("Dust","ffe0bb",1.7)]:
        mats[name] = build_material(name,finish(rgb,.84,0,emission))
    sky(mats)
    geo = Station()
    geo.box("Terrace","Loess",(0,-120,-10),(900,600,20))
    ball(geo,"Outcrop","Blue slate",(-146,61,-11),(134,87,20),n=14,rings=7)
    for i in range(14):
        a=tau*i/14
        ball(geo,"Outcrop","Slate",(-144+105*cos(a),61+52*sin(a),1),
             (42,26,11),(rng.uniform(-9,12),0,rng.uniform(-27,27)),8,4)
    tube(geo,"Outcrop","Slate",[(-145,62,-8),(-145,62,8),(-145,62,11.5)],
         [(98,147),(91,129),(82,113)],11)
    for _ in range(1120):
        x,y=rng.uniform(-340,340),rng.uniform(-320,180)
        r=rng.uniform(.43,1.85)
        if abs(x)>186 or y>50 or y<-160:
            r *= rng.uniform(1,5)
        ball(geo,"Grit",rng.choice(["Loess","Slate","Blue slate","grease","bark"]),
             (x,y,-.17),(r*1.4,r,r*.79),(5,7,rng.uniform(-180,180)),6,3)
    for x,y,z in [(-297,72,57),(-267,80,42),(244,89,58),(276,29,103),(297,37,64),
                  (185,126,32),(-112,139,43),(-89,148,19),(210,-174,28),(-196,-191,48)]:
        for j in range(4):
            a = rng.uniform(-.68,.68)
            h = z*rng.uniform(.3,1.1)
            dx=x+rng.uniform(-15,15)
            tube(geo,"Crystals","Blue slate" if j else "Quartz",
                 [(dx,y,-6),(dx+h*a*.8,y+6,h*.81),(dx+h*a,y+8,h)],
                 [h*.23,h*.17,.27],5)
    for j in range(2):
        for i in range(63):
            x = -825+i*27
            y = 1050-j*490+rng.uniform(-28,28)
            h = (-105 if j==0 else -58)+rng.uniform(0,34)+.23*abs(x)
            h += 60*sin(.009*x-2.1*j)**8
            v = rng.uniform(-29,35)
            tube(geo,"Mesas","Dusk" if j==0 else "Ridge",
                 [(x,y,-340),(x+v,y,h-100),(x+1.37*v,y,h)],
                 [137,56,rng.uniform(1,18)],6)
    centre = Vector((271,890,142))
    ball(geo,"Satellite","Planet",centre,(80,80,80),n=52,rings=24)
    for r,w in ((80.5,.89),(84,.25),(88,.15)):
        points = [tuple(centre+Vector((r*cos(i*tau/144),-3,r*sin(i*tau/144)))) for i in range(145)]
        tube(geo,"Orbit","Rim",points,[w]*len(points),6)
    for r,w in ((148,.72),(145,.21),(154,.29)):
        points = [tuple(centre+Vector((r*cos(i*tau/144),r*sin(i*tau/144),
                            -r*.34*cos(i*tau/144)+r*.13*sin(i*tau/144)))) for i in range(145)]
        tube(geo,"Orbit","Dust",points,[w]*len(points),5)
    for i in range(174):
        x,y,z=rng.uniform(-430,430),rng.uniform(-150,320),rng.uniform(4,310)
        if abs(x)<160 and y<60:
            continue
        d=rng.uniform(.08,.34)
        ball(geo,"Motes","Dust",(x,y,z),(d,d,d),n=5,rings=3)
    for name,g in geo.groups.items():
        item=make_part(name,g,(0,0,0),deck,mats)
        if name in ("Mesas","Satellite","Orbit","Motes"):
            item.visible_shadow=item.visible_diffuse=item.visible_glossy=False
        if name=="Satellite":
            for face_ in item.data.polygons:
                face_.use_smooth=True
    light("Dawn",(3.2,2.75,3.1),1270,(1,.36,.12),1.3)
    light("Bounce",(1.8,-3.8,4.1),411,(1,.81,.69),3.7)
    light("Cold rim",(-3.7,1.3,2.4),530,(.22,.65,1.0),1.45)
    bpy.ops.object.camera_add(location=(0,-8.3,2.59))
    camera = bpy.context.object
    face(camera,(0,0,.87))
    camera.data.lens = 53
    camera.data.dof.use_dof = True
    camera.data.dof.focus_distance = 8.3
    camera.data.dof.aperture_fstop = 2.1
    scene.camera = camera
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(art/"Fauna.png")
    bpy.ops.render.render(write_still=True)
