"""Blender background entry point. Run with -- [--no-export] [--render]."""
import argparse
import json
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import exterior
import interior
from concourse import LIGHTS
from station_geometry import Station, NEAR_PARTS

ART = HERE.parents[2] / "ArtSource" / "Greyline"
EXPORT = ART / "Export"


def finish(rgb, roughness, metallic=0.0, emission=0.0, texture=None):
    return dict(color=tuple(int(rgb[i:i+2],16)/255 for i in (0,2,4)),
                roughness=roughness, metallic=metallic, emission=emission, texture=texture)


PALETTE = {
    "concrete":finish("b7b6ac",.82,texture="concrete_wall_009"),
    "concrete_dark":finish("727a76",.85,texture="concrete_wall_009"),
    "floor":finish("8a908b",.67,texture="concrete_wall_009"),
    "painted":finish("427daa",.50,.39,texture="rusty_metal_sheet"),
    "steel":finish("606a6f",.40,.82), "dark":finish("26353b",.44,.58),
    "zinc":finish("97a3a4",.37,.78), "rubber":finish("252a2a",.79,.01),
    "orange":finish("db6834",.49,.21), "yellow":finish("dcb662",.52,.12),
    "cyan":finish("45f5ff",.27,.12,6.0), "warm":finish("ffd29b",.3,.05,4),
    "rust":finish("98694f",.80,.30,texture="rusty_metal_04"),
    "tread":finish("878981",.56,.65,texture="metal_plate"),
    "glass":finish("98b9bd",.12,.05), "ink":finish("1b282a",.64),
    "white":finish("d0d2c5",.54,.09), "blue":finish("477f95",.43,.3),
    "wood":finish("cfa777",.79,texture="weathered_brown_planks"), "canvas":finish("b5ac85",.88),
    "carrot":finish("cf672b",.71), "leaf":finish("788965",.72),
    "shop_floor":finish("979996",.76,texture="concrete_floor"),
    "hatch":finish("80867f",.54,.6,texture="metal_plate_02"),
    "olive":finish("888b61",.92,texture="rough_linen"),
    "enamel":finish("dbded0",.32,.16), "paper":finish("e6d9b9",.91),
    "brass":finish("bd8a47",.33,.69), "oxblood":finish("bd5544",.51,.23,texture="rusty_metal_sheet"),
    "patina":finish("53b5b2",.46,.34,texture="rusty_metal_sheet"), "signal":finish("ff6d17",.27,.05,3.5),
    "frost":finish("c5f3fb",.33,.03,2.7),
    "old_paint":finish("e3ae56",.63), "grease":finish("48433b",.52),
}


def linear(v):
    return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4


def build_material(name, spec):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    col = tuple(linear(v) for v in spec["color"]) + (1,)
    mat.diffuse_color = col
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = spec["roughness"]
    bsdf.inputs["Metallic"].default_value = spec["metallic"]
    if spec["emission"]:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = spec["emission"]
    if name == "glass":
        bsdf.inputs["Alpha"].default_value = .20
        bsdf.inputs["IOR"].default_value = 1.48
        mat.diffuse_color = col[:3]+(.2,)
        return mat
    if spec["texture"]:
        def sample(suffix, data=False):
            image = bpy.data.images.load(str(ART/"Textures"/(spec["texture"]+"_"+suffix+".jpg")),check_existing=True)
            if data:
                image.colorspace_settings.name = "Non-Color"
            node = nodes.new("ShaderNodeTexImage")
            node.image = image
            return node.outputs["Color"]
        mix = nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = {"concrete":.48,"olive":.94,"shop_floor":.49,
                                       "oxblood":.98,"patina":.97}.get(name,.71)
        links.new(sample("color"),mix.inputs[1])
        mix.inputs[2].default_value = col
        links.new(mix.outputs[0],bsdf.inputs["Base Color"])
        split = nodes.new("ShaderNodeSeparateColor")
        links.new(sample("orm",True),split.inputs[0])
        links.new(split.outputs["Green"],bsdf.inputs["Roughness"])
        links.new(split.outputs["Blue"],bsdf.inputs["Metallic"])
        split_n = nodes.new("ShaderNodeSeparateColor")
        links.new(sample("normaldx",True),split_n.inputs[0])
        invert = nodes.new("ShaderNodeMath")
        invert.operation = "SUBTRACT"
        invert.inputs[0].default_value = 1.0
        links.new(split_n.outputs["Green"],invert.inputs[1])
        combine = nodes.new("ShaderNodeCombineColor")
        for ch, src in (("Red",split_n.outputs["Red"]),("Green",invert.outputs[0]),("Blue",split_n.outputs["Blue"])):
            links.new(src,combine.inputs[ch])
        normal = nodes.new("ShaderNodeNormalMap")
        normal.inputs["Strength"].default_value = .7
        links.new(combine.outputs[0],normal.inputs["Color"])
        links.new(normal.outputs[0],bsdf.inputs["Normal"])
    elif not spec["emission"]:
        # Fine grain breaks up large painted panels without distributing rust everywhere.
        noise = nodes.new("ShaderNodeTexNoise")
        uv = nodes.new("ShaderNodeTexCoord")
        links.new(uv.outputs["UV"],noise.inputs["Vector"])
        noise.inputs["Scale"].default_value = 11 if name == "wood" else 34
        noise.inputs["Detail"].default_value = 2
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = tuple(v*.78 for v in col[:3])+(1,)
        ramp.color_ramp.elements[1].color = tuple(min(v*1.18,1) for v in col[:3])+(1,)
        links.new(noise.outputs["Fac"],ramp.inputs[0])
        links.new(ramp.outputs[0],bsdf.inputs["Base Color"])
    return mat


def bake_labels(station):
    # Bake letter contours into the delivery meshes. No system font needed at runtime.
    for group,mat,caption,centre,height,face,yaw in station.labels:
        c,s = cos(radians(yaw)),sin(radians(yaw))
        curve = bpy.data.curves.new("Sign", type="FONT")
        curve.body, curve.align_x, curve.align_y = caption,"CENTER","CENTER"
        curve.size = height/73
        curve.resolution_u = 3
        obj = bpy.data.objects.new("Sign",curve)
        bpy.context.collection.objects.link(obj)
        evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        geo = evaluated.to_mesh()
        verts = []
        for vertex in geo.vertices:
            x,y,z = vertex.co * 100
            coords = {"front":(x,-z,y),"back":(-x,z,y),"left":(-z,-x,y),
                      "right":(z,x,y),"top":(x,y,z),"floor":(x,y,z)}[face]
            if yaw:
                u,v,h = coords
                coords = c*u-s*v,s*u+c*v,h
            verts.append(tuple(a+b for a,b in zip(centre,coords)))
        # The font tessellator emits collinear triangles on some straight strokes.
        # Discard those before FBX calculates tangent bases for the lettering.
        station.prism(group,mat,verts,[list(p.vertices) for p in geo.polygons if p.area > 2e-7])
        evaluated.to_mesh_clear()
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(curve)


def make_part(name, geo, pivot, coll, materials, tiles=None, smooth=False, projection=(1,1,1)):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple((v[i]-pivot[i])/100 for i in range(3)) for v in geo.vertices],[],geo.faces)
    mesh.update()
    if smooth or name in NEAR_PARTS:
        # Round profiles share normals while folds, panel joints and the end
        # caps of pipes retain hard edges.
        from math import radians
        mesh.polygons.foreach_set("use_smooth", [True]*len(geo.faces))
        mesh.set_sharp_from_angle(angle=radians(42))
    for slot in geo.slots:
        mesh.materials.append(materials[slot])
    mesh.polygons.foreach_set("material_index",geo.indices)
    uv = mesh.uv_layers.new(name="UV0")
    # Project by face normal at constant physical scale across all modular pieces.
    # Rebase tiled building textures by whole repeats per face. At the far
    # end of the Bronx half precision otherwise collapses narrow UV islands.
    local_tiles = name in {"NY_Brooklyn","NY_Queens","NY_Midtown","NY_Downtown",
                           "NY_Bronx","NY_Harlem","Starport","Relics"}
    face_uvs = getattr(geo,"face_uvs",{})
    local_tiles = local_tiles or name=="NY_Erosion" or name.startswith("NY_Fit_")
    for poly in mesh.polygons:
        if poly.index in face_uvs:
            coords = face_uvs[poly.index]
            assert len(poly.loop_indices)==len(coords)
            for loop,coord in zip(poly.loop_indices,coords):
                uv.data[loop].uv = coord
            continue
        # The continuous height field needs shared XY UVs even on steep ridges.
        axis = 2 if name.startswith("Basin") else max(range(3),key=lambda i:abs(poly.normal[i]))
        first,second = ((1,2),(0,2),(0,1))[axis]
        key = geo.slots[poly.material_index]
        tile = (tiles or {}).get(key, {"tread":50,"olive":56,"shop_floor":395,"hatch":108}.get(key,200))
        # Painted lettering has no texture. Give narrow strokes enough UV space
        # to survive half-float quantisation on long building walls.
        if key == "ink" and len(poly.loop_indices) == 3:
            for loop, coord in zip(poly.loop_indices, ((0,0),(1,0),(0,1))):
                uv.data[loop].uv = coord
            continue
        u0 = v0 = 0
        if local_tiles:
            origin = geo.vertices[mesh.loops[poly.loop_start].vertex_index]
            u0,v0 = round(origin[first]*projection[first]/tile),round(origin[second]*projection[second]/tile)
        for loop in poly.loop_indices:
            v = geo.vertices[mesh.loops[loop].vertex_index]
            uv.data[loop].uv = (v[first]*projection[first]/tile-u0,v[second]*projection[second]/tile-v0)
    obj = bpy.data.objects.new(name,mesh)
    obj.location = Vector(pivot)/100
    coll.objects.link(obj)
    return obj


def collection(name):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def export_part(obj, boxes, directory=EXPORT):
    from station_geometry import Station
    bpy.ops.object.select_all(action="DESELECT")
    original = obj.location.copy()
    obj.location = (0,0,0)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    proxies = []
    for i,box in enumerate(boxes):
        s = Station()
        name = f"UCX_{obj.name}_{i:02d}"
        s.box(name,"dark",box["center"],box["size"])
        g=s.groups[name]
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(v)/100-original for v in g.vertices],[],g.faces)
        proxy=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(proxy)
        proxy.select_set(True)
        proxies.append(proxy)
    bpy.ops.export_scene.fbx(filepath=str(directory/(obj.name+".fbx")),use_selection=True,
        object_types={"MESH"},use_mesh_modifiers=True, add_leaf_bones=False,
        axis_forward="-Y", axis_up="Z",apply_unit_scale=True,apply_scale_options="FBX_SCALE_UNITS",
        use_tspace=False,bake_anim=False,path_mode="STRIP",mesh_smooth_type="FACE",colors_type='LINEAR')
    for proxy in proxies:
        mesh=proxy.data
        bpy.data.objects.remove(proxy,do_unlink=True)
        bpy.data.meshes.remove(mesh)
    obj.location=original


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--render",action="store_true")
    parser.add_argument("--no-export",action="store_true")
    parser.add_argument("--parts",nargs="+",help="Only overwrite these FBX files during an incremental export")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    EXPORT.mkdir(parents=True,exist_ok=True)
    station=Station()
    exterior.build(station)
    interior.build(station)
    bake_labels(station)
    materials={name:build_material(name,spec) for name,spec in PALETTE.items()}
    structure,fixtures,stock=map(collection,("01 | Building","02 | Fixtures","03 | Inventory display"))
    groups = []
    for name,geo in station.groups.items():
        pivot=station.pivots.get(name,(0,0,0))
        coll=stock if name.startswith("Stock_") else structure if name in {"Shell","Roof","Canopy","Shutter","Apron","Partitions","PeopleDoor","ServiceDuct"} else fixtures
        obj=make_part(name,geo,pivot,coll,materials)
        groups.append(dict(name=name,file=name+".fbx",pivot=pivot,materials=geo.slots,collision=station.collisions[name]))
        if not args.no_export and (not args.parts or name in args.parts):
            export_part(obj,station.collisions[name])
    anchors=collection("04 | Gameplay anchors")
    for name,xyz in station.markers.items():
        marker=bpy.data.objects.new("Anchor_"+name,None)
        marker.location=Vector(xyz)/100
        marker.empty_display_type="ARROWS"
        marker.empty_display_size=.20
        anchors.objects.link(marker)
    lighting = collection("05 | Interior practicals")
    lights = []
    for name,loc,aim,lumens,kelvin,radius,width,height,_ in LIGHTS:
        light = bpy.data.lights.new(name, "AREA")
        light.shape = 'RECTANGLE'
        light.size, light.size_y = width/100, height/100
        light.energy = lumens*1.6
        light.color = (1,.63,.36) if kelvin < 4500 else (.66,.85,1)
        light.use_custom_distance, light.cutoff_distance = True, radius/100
        obj = bpy.data.objects.new(name,light)
        lighting.objects.link(obj)
        obj.location = Vector(loc)/100
        obj.rotation_euler = (Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        lights.append(dict(name=name, loc=loc, aim=aim, lumens=lumens, kelvin=kelvin,
                           radius=radius, width=width, height=height))
    doc=dict(units="cm",groups=groups,markers=station.markers,materials=PALETTE,lights=lights)
    (EXPORT/"station.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding="utf-8")
    for view in bpy.context.screen.areas:
        if view.type=="VIEW_3D":
            view.spaces.active.region_3d.view_distance=25
            view.spaces.active.region_3d.view_location=(0,-1,2)
            view.spaces.active.region_3d.view_rotation=Vector((12,-21,8)).to_track_quat("Z","Y")
            view.spaces.active.shading.color_type="MATERIAL"
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(ART/"Greyline.blend"),compress=True)
    print(f"GREYLINE: {len(groups)} mesh groups, {len(station.labels)} inscriptions, {len(station.markers)} markers")
    if args.render:
        import render_station
        render_station.render(ART)


if __name__=="__main__":
    main()
