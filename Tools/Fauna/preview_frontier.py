"""The crossing. Offline cover for the frontier rigs, with no changes to the game assets."""
from math import cos, radians, sin, tau
from random import Random

import bpy
from mathutils import Matrix, Vector

from build_station import Station, build_material, collection, finish, make_part
from fauna_geo import ball, tube


def face(item, point):
    item.rotation_euler = (Vector(point)-item.location).to_track_quat('-Z', 'Y').to_euler()


def light(name, source, point, color, watts, size, sun=False):
    lamp = bpy.data.lights.new(name, 'SUN' if sun else 'AREA')
    lamp.energy, lamp.color = watts, color
    if sun:
        lamp.angle = size
    else:
        lamp.shape, lamp.size = 'DISK', size
    obj = bpy.data.objects.new(name, lamp)
    obj.location = source
    face(obj, point)
    bpy.context.scene.collection.objects.link(obj)


def place(models):
    # All five rigs retain their exported scale. The ledge is 91 cm above the flats.
    frames = [
        ('Maw', (-2.64, 12.3, 0), [('Z', -26)]),
        ('Veil', (6.05, 36, 9.18), [('Z', -119), ('Y', -22), ('X', -14)]),
        ('Crane', (-4.73, 13.5, 5.52), [('Z', -45), ('Y', -4), ('X', -11)]),
        ('Moth', (2.57, 6.84, 1.7), [('Z', -12), ('X', 71), ('Z', 114)]),
        ('Armadillo', (.79, 5, .91), [('Z', -151)])]
    for species, position, rotations in frames:
        pose = Matrix.Translation(position)
        for axis, degrees in rotations:
            pose = pose @ Matrix.Rotation(radians(degrees), 4, axis)
        for part in models[species].objects:
            part.matrix_world = pose @ part.matrix_world


def backdrop():
    """Stretch the cloud field horizontally above the distant mineral shelf."""
    mat = bpy.data.materials.new("Afterglow")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    def node(name):
        return nodes.new("ShaderNode"+name)

    coord = node("TexCoord")
    scale = node("VectorMath")
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (4, 32, 1)
    links.new(coord.outputs["Generated"], scale.inputs[0])
    noise = node("TexNoise")
    noise.inputs["Scale"].default_value = 2
    noise.inputs["Detail"].default_value = 6
    noise.inputs["Roughness"].default_value = .64
    links.new(scale.outputs[0], noise.inputs["Vector"])
    split = node("SeparateXYZ")
    links.new(coord.outputs["Generated"], split.inputs[0])
    mix = node("Math")
    mix.operation = 'MULTIPLY_ADD'
    mix.inputs[1].default_value = .062
    links.new(noise.outputs["Fac"], mix.inputs[0])
    links.new(split.outputs["Y"], mix.inputs[2])
    gradient = node("ValToRGB")
    gradient.color_ramp.interpolation = 'EASE'
    stops = gradient.color_ramp.elements
    stops[0].color, stops[1].color = (1, .31, .08, 1), (.008, .012, .024, 1)
    for pos, rgb in [(.52, (1.4, .35, .12)), (.552, (3, 1.16, .40)),
                     (.573, (1.58, .53, .26)), (.6, (.65, .27, .28)),
                     (.642, (.18, .24, .41)), (.674, (.055, .12, .23)),
                     (.705, (.014, .04, .1))]:
        stops.new(pos).color = (*rgb, 1)
    links.new(mix.outputs[0], gradient.inputs[0])
    emit = node("Emission")
    links.new(gradient.outputs[0], emit.inputs[0])
    links.new(emit.outputs[0], nodes.get("Material Output").inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=230, location=(0, 150, 0), rotation=(radians(90), 0, 0))
    sky = bpy.context.object
    sky.data.materials.append(mat)
    sky.visible_shadow = sky.visible_diffuse = sky.visible_glossy = False


def horizon(s, rng):
    # Dust rim and two orbital streams. The inner arc passes behind the satellite.
    x, y, z = -1480, 11000, 2870
    ball(s, "Moon", "Umbra", (x, y, z), (756, 756, 756), n=56, rings=28)
    for r, w in [(760, 9), (796, 2.2), (841, 1.4)]:
        angles = [tau*i/160 for i in range(161)]
        tube(s, "Halo", "Rim", [(x+r*cos(a), y-100, z+r*sin(a)) for a in angles],
             [w*(1+.6*sin(a)) for a in angles], n=6)
    for r, w in [(1340, 6), (1380, 2.4), (1420, 1)]:
        angles = [tau*i/172 for i in range(173)]
        tube(s, "Halo", "Orbit", [(x+r*cos(a), y+r*sin(a), z+r*(.29*cos(a)+.14*sin(a)))
                                   for a in angles], [w]*len(angles), n=5)
    for _ in range(410):
        x, y, z = rng.uniform(-7000, 7000), 12700, rng.uniform(1640, 5420)
        r = rng.uniform(1.5, 6.3)
        ball(s, "Halo", "Starlight", (x, y, z), (r, r, r), n=5, rings=3)
    for j, (mat, depth) in enumerate([("Ochre haze", 9500), ("Rose haze", 7500),
                                       ("Ash haze", 5350), ("Slate haze", 3600)]):
        for i in range(-38, 39):
            x = i*depth*.016
            y = depth+rng.uniform(-170, 170)
            h = (abs(i)*.002 + .037 + .027*cos(i*.43+j) + .064*cos(i*.29-j)**8)
            height = h*depth-j*78+rng.uniform(-90, 70)
            r = rng.uniform(.023, .058)*depth
            dx = rng.uniform(-.42, .55)*r
            tube(s, "Mesas", mat, [(x, y, -800), (x+dx, y, height-1.1*r),
                                    (x+1.25*dx, y, height)], [r*2, r*.87, r*.24], n=6)
        for x in (-.58, -.29, .11, .18, .54):
            w = rng.uniform(42, 128)
            h = rng.uniform(.08, .154)*depth
            x = x*depth+rng.uniform(-150, 150)
            tube(s, "Mesas", mat, [(x, depth, -300), (x+h*.17, depth, h*.81),
                                   (x+h*.27, depth+20, h)], [w*1.9, w*.64, 2.5], n=5)


def landscape(s, rng):
    s.box("Flat", "Cinder", (0, 1780, -40), (5400, 3500, 80))
    tube(s, "Shelf", "Basalt", [(161, 526, -30), (136, 513, 74), (127, 502, 91)],
         [(183, 184), (132, 145), (86, 112)], n=11)
    for i in range(17):
        a = tau*i/17
        ball(s, "Shelf", rng.choice(["Basalt", "Strata", "Cinder"]),
             (122+126*cos(a), 503+92*sin(a), 68), (32, 29, rng.uniform(13, 23)),
             (rng.uniform(-14, 12), -4, rng.uniform(0, 180)), n=8, rings=4)
    for i in range(1300):
        if i < 370:
            x, y, z = rng.uniform(31, 192), rng.uniform(431, 522), 91
            if ((x-127)/106)**2+((y-502)/81)**2 > .95:
                continue
            r = rng.uniform(.3, 2.1)
        else:
            x, y, z = rng.uniform(-980, 1020), rng.uniform(695, 2320), 0
            r = rng.uniform(.6, 9)
            if abs(x) > 559 or y > 1670 or y < 843:
                r *= rng.uniform(1.8, 9)
        ball(s, "Shale", rng.choice(["Strata", "Basalt", "Cinder", "Shale"]),
             (x, y, z-r*.16), (r*1.5, r, .68*r),
             (rng.uniform(-7, 15), -5, rng.uniform(-160, 160)), n=6, rings=3)
    for x, y, base, h in [(-481, 858, 0, 164), (-380, 745, 0, 87),
                          (-226, 705, 0, 33), (251, 509, 67, 75),
                          (201, 502, 81, 34), (155, 514, 91, 13),
                          (718, 1488, 0, 161), (328, 1789, 0, 123),
                          (72, 1677, 0, 147), (-856, 1643, 0, 420)]:
        for i in range(7):
            px, py = x+rng.uniform(-.45, .45)*h, y+rng.uniform(-.25, .25)*h
            dz = h*(1 if i == 0 else rng.uniform(.23, .92))
            dx = rng.uniform(-.36, .58)*dz
            mat = rng.choice(["Quartz", "Basalt", "Basalt", "Shale"])
            tube(s, "Quartz", mat, [(px, py, base-18), (px+dx*.82, py+5, base+dz*.83),
                                    (px+dx, py+8, base+dz)], [dz*.204, dz*.105, .3], n=5)
            if mat == "Quartz":
                tube(s, "Quartz", "Glint", [(px, py-dz*.17, base-1),
                     (px+dx*.82, py+5-dz*.093, base+dz*.83), (px+dx, py+8, base+dz)],
                     [.16, dz*.012, .14], n=5)
    for i in range(490):
        y = rng.uniform(330, 2300)
        x, z = rng.uniform(-.63, .63)*y, rng.uniform(8, 245)
        r = rng.uniform(.17, .73)
        ball(s, "Dust", "Orbit" if i % 3 else "Rim", (x, y, z),
             (r*1.67, r, r), rot=(0, -19, 0), n=5, rings=3)
    for _ in range(470):
        x, y = rng.uniform(52, 229), rng.uniform(415, 605)
        if x < 141 and y < 533:
            continue
        r = rng.uniform(.5, 3.4)
        if y > 543 or x > 162:
            r *= rng.uniform(1.1, 5)
        z = 91 if ((x-127)/105)**2+((y-502)/78)**2 < 1 else 83
        ball(s, "Chips", rng.choice(["Basalt", "Shale", "Strata", "Cinder"]),
             (x, y, z-.25*r), (1.44*r, r, .83*r), (0, -9, rng.uniform(0, 180)), n=6, rings=3)
    for x, y, h in [(205, 463, 57), (155, 512, 22), (194, 521, 44),
                    (95, 558, 27), (156, 449, 18), (-144, 721, 58)]:
        z = 0 if x < 0 else 86
        for j in range(11):
            dx, dy = rng.uniform(-.51, .51)*h, rng.uniform(-.22, .22)*h
            dz = h*rng.uniform(.29, .98)
            tube(s, "Fronds", rng.choice(["Strata", "Quartz", "Shale"]),
                 [(x+dx*.6, y+dy, z-5), (x+dx, y+dy, z+dz*.65),
                  (x+1.32*dx+4, y+dy+3, z+dz)], [h*.12, h*.08, .24], n=5)
            if j % 3 == 0:
                ball(s, "Dust", "Orbit", (x+1.32*dx+4, y+dy+3, z+dz),
                     (.83, .83, 1.34), n=6, rings=4)
    for i in range(110):
        x, y = rng.uniform(-1770, 1770), rng.uniform(2210, 3060)
        w = rng.uniform(71, 246)
        ball(s, "Shore", rng.choice(["Shale", "Strata", "Cinder"]),
             (x, y, -17), (w*1.6, w, .53*w), (0, 9, rng.uniform(0, 180)), n=7, rings=4)


def render_group(models, mats, art):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.cycles.samples = 14
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.sample_clamp_indirect = 3
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1080
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - High Contrast"
    scene.view_settings.exposure = -.28
    world = bpy.data.worlds.new("After the storm")
    world.use_nodes = True
    world.node_tree.nodes.get("Background").inputs["Color"].default_value = (.17, .265, .46, 1)
    scene.world = world
    bpy.context.view_layer.update()
    place(models)
    backdrop()
    for name, rgb, glow in [
        ("Cinder", "654339", 0), ("Basalt", "24303e", 0), ("Shale", "354355", 0),
        ("Strata", "433b46", 0), ("Quartz", "286878", .16), ("Glint", "6ed5d5", 1.65),
        ("Umbra", "3e3f5f", .64), ("Rim", "ffbd76", 4.5), ("Orbit", "ffdaa6", 2.4),
        ("Starlight", "ccd6ee", 2.4), ("Ochre haze", "ffb375", .86),
        ("Rose haze", "d07459", .83), ("Ash haze", "a65449", .59),
        ("Slate haze", "5a3e51", .49)]:
        mats[name] = build_material(name, finish(rgb, .86, 0, glow))
    s = Station()
    rng = Random(294)
    horizon(s, rng)
    landscape(s, rng)
    setting = collection("The crossing")
    for key, mesh in s.groups.items():
        obj = make_part(key, mesh, (0, 0, 0), setting, mats)
        if key in ("Moon", "Halo", "Dust", "Mesas"):
            obj.visible_shadow = obj.visible_diffuse = obj.visible_glossy = False
        if key == "Moon":
            for face_ in obj.data.polygons:
                face_.use_smooth = True
    light("Sun", (-4, 10, 4), (0, 0, 0), (1, .48, .22), 4.1, .14, True)
    light("West", (-7, 14, 6), (-2, 12, 2), (1, .36, .11), 4300, 3.3)
    light("East", (5, 11, 7), (-3, 12, 2), (.22, .62, 1), 3190, 4.1)
    light("Ice", (5, 22, 3), (6, 36, 10), (.58, .73, 1), 14200, 8)
    light("Bounce", (2.5, 3.3, 6), (0, 10, 1), (1, .84, .69), 896, 5)
    light("Edge", (-2.7, 5.6, 2.8), (1, 5, 1), (.43, .72, 1), 334, 2)
    bpy.ops.object.camera_add(location=(0, 0, 2.05))
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = (radians(92.5), 0, 0)
    cam.data.lens, cam.data.clip_end = 32, 300
    scene.use_nodes = True
    nodes, links = scene.node_tree.nodes, scene.node_tree.links
    glow = nodes.new("CompositorNodeGlare")
    glow.glare_type, glow.quality = "FOG_GLOW", "MEDIUM"
    glow.threshold, glow.mix, glow.size = 1.6, -.76, 7
    links.new(nodes.get("Render Layers").outputs[0], glow.inputs[0])
    links.new(glow.outputs[0], nodes.get("Composite").inputs[0])
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = str(art/"Fauna.png")
    bpy.ops.render.render(write_still=True)
