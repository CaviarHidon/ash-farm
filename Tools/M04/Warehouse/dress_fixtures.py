"""Poly Haven street equipment. All source meshes and textures are CC0.

Rebuild from the repository root, with Blender 5:
    blender -b --factory-startup -P Tools/M04/Warehouse/dress_fixtures.py -- CACHE OUTPUT
The cache follows the 1k glTF layout of https://api.polyhaven.com/files/<id>.
Source pages: https://polyhaven.com/a/<id> and https://polyhaven.com/license
"""
from math import atan2, degrees, hypot
from pathlib import Path


ASSETS = {
    "Hydrant": "fire_hydrant",
    "Water": "water_manhole_cover",
    "Cabinet": "utility_box_01",
    "Utility": "utility_box_02",
    "Dustbin": "metal_trash_can",
    "Bench": "painted_wooden_bench",
    "Barrier": "concrete_road_barrier_02",
    "Compressor": "exterior_aircon_unit",
    "Breaker": "power_box_01",
    "Drum": "Barrel_01",
    "Dolly": "hand_truck",
}
PREFIX = "TradeFixture"
VIEWS = {
    "TradePlug": ((716.14,-489.77,1.15),(714.56,-489.11,.529)),
    "TradeWater": ((672.9,-551.24,1.13),(673.29,-549.97,.014)),
    "TradePlant": ((711.46,-503.83,4.83),(708.98,-502.18,4.34)),
    "TradeDispatch": ((619.3,-478.62,1.68),(617.32,-473.5,1.15)),
}


def _existing(city):
    """Replace at a surveyed socket, or attach to one of its opaque surfaces."""
    from city_kit import INSTANCE
    import ny_plan

    simple = {"CityHydrant":"Hydrant","StreetSewer":"Water","SignalControl":"Cabinet",
              "WalkBasket":"Dustbin","WalkBench":"Bench"}
    stairs = {"HouseBrickStairs","HouseTinStairs"}
    for key in list(city.records):
        source, reach = key
        if source not in simple and source not in stairs and source!="PublicCompressor":
            continue
        kept = bytearray()
        for index,row in enumerate(INSTANCE.iter_unpack(city.records[key])):
            y,x,z,dy,dx,_,_,_,sz,sy = row
            p = (x/100-ny_plan.ORIGIN[0],y/100-ny_plan.ORIGIN[1],z/100-ny_plan.ORIGIN[2])
            yaw = degrees(atan2(dy,dx))
            sx = hypot(dx,dy)
            def local(u,v,h):
                return p[0]+dx*u-dy*v,p[1]+dy*u+dx*v,p[2]+sz*h
            keep = False
            if source in stairs:
                # Rear wall is solid. The access hatch and step are on the front,
                # the louvres on the sides. Leave the two side vent banks intact.
                city.place(PREFIX+"Compressor",local(.29,1.655,1.16),yaw+180,reach=89)
                if index%2==0:
                    city.place(PREFIX+"Breaker",local(-.83,1.655,1.24),yaw+180,reach=56)
                keep = True
            elif source=="PublicCompressor":
                # Ward cladding is 124 mm proud of the datum, between h=.257 and 1.347.
                city.place(PREFIX+"Compressor",local(0,-.124,.274),yaw,
                           scale=(1.1*sx,1.1*sy,1.1*sz),reach=reach/100)
            else:
                # Vary fittings by block. Keep the original sewer and wire baskets
                # as alternatives, and retain all electrical manholes.
                near = hypot(x,y)<19500
                if not near and (source=="CityHydrant" and index%3==0 or
                                 source=="StreetSewer" and index%3!=0 or
                                 source=="WalkBasket" and index%3==0):
                    keep = True
                else:
                    city.place(PREFIX+simple[source],p,yaw,(sx,sy,sz),reach/100)
            raw = INSTANCE.pack(*row)
            if keep:
                kept.extend(raw)
            else:
                city.seen.remove((source,raw))
        if kept:
            city.records[key] = kept
        else:
            del city.records[key]


def _frontages(city):
    """Use only the service strip along the kerb, never the pedestrian lane."""
    from city_municipal import frontages,point
    from random import Random
    import ny_curve
    import ny_plan

    clear = city.curb_clearance
    parcels = ny_plan.lots()[1]
    sizes = {"Utility":.61,"Dolly":.61,"Drum":.48,"Dustbin":.60,
             "Bench":.77,"Hydrant":.47,"Barrier":.98,"Cabinet":.52}
    options = {
        "depot":("Dolly","Barrier","Drum"), "market":("Dolly","Dustbin"),
        "station":("Utility","Dustbin","Bench"), "park":("Bench","Dustbin"),
        "hospital":("Utility","Cabinet"), "police":("Barrier","Cabinet"),
        "school":("Bench","Dustbin"), "fire":("Hydrant","Barrier"),
    }
    local = ("Utility","Bench","Dolly","Dustbin","Cabinet","Hydrant","Drum","Barrier")
    for lot,path,corner in frontages():
        if corner or len(path)!=2:
            continue
        length = ny_curve.length(path)
        if length<18:
            continue
        mid,yaw = point(path,length/2,0)
        dx,dy = mid[0]+ny_plan.ORIGIN[0],mid[1]+ny_plan.ORIGIN[1]
        # Concentrate the salvage handcarts and service equipment on the
        # streets facing the reserve. Less frequent installations elsewhere.
        near = abs(dx)<62 and -112<dy<80
        rng = Random(round(mid[0]*137+mid[1]*331+19*yaw))
        choices = options.get(parcels[lot][2])
        if not near and (not choices or rng.random()>.25):
            continue
        choices = choices or local
        for name in rng.sample(choices,2 if near else 1):
            radius = sizes[name]
            for t in (.28,.74,.49,.17,.83):
                pos,yaw = point(path,t*length,.67)
                if clear.open(pos,radius+.31):
                    city.place(PREFIX+name,(*pos,.105),yaw,reach=62)
                    clear.mark(pos,radius+1.65)
                    break


def build(city):
    """Run once after municipal furniture and streetlife have reserved space."""
    import ny_plan
    import dress_buildings

    for name in ASSETS:
        city.model(PREFIX+name)
    _existing(city)
    _frontages(city)
    dress_buildings.populate(city)
    # Flank the south loading gate outside the sliding leaves. The 94 m
    # yard boundary, 3.5 m vehicle opening and rail drive stay unobstructed.
    # These sit on the common road apron in both farm layouts.
    for side in (-1,1):
        city.place(PREFIX+"Barrier",(side*6.65-ny_plan.ORIGIN[0],
                                    -93.58-ny_plan.ORIGIN[1],-.019),yaw=180 if side<0 else 0,reach=93)


def _source(cache, key):
    import hashlib
    import json
    import urllib.request

    def fetch(path, url, info=None):
        path = path.resolve()
        if not path.is_relative_to(cache) or not url.startswith(
                ("https://api.polyhaven.com/", "https://dl.polyhaven.org/")):
            raise ValueError((path,url))
        if not path.is_file():
            req = urllib.request.Request(url, headers={"User-Agent": "AshFarm/1.0 (UE5 street fixtures)"})
            with urllib.request.urlopen(req, timeout=90) as response:
                body = response.read()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
        if info and (path.stat().st_size != info["size"] or
                     hashlib.md5(path.read_bytes()).hexdigest() != info["md5"]):
            raise ValueError(f"Unexpected Poly Haven file: {path}")

    manifest = cache / (key+".json")
    fetch(manifest, "https://api.polyhaven.com/files/"+key)
    files = json.loads(manifest.read_bytes())["gltf"]["1k"]["gltf"]
    model = cache/key/Path(files["url"]).name
    fetch(model, files["url"], files)
    for filename, info in files["include"].items():
        fetch(model.parent/filename, info["url"], info)
    return model


def convert(cache, output):
    """Prepare one centred mesh per kit part. The back of each wall mount is Y=0."""
    import bpy
    from mathutils import Matrix

    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    if not bpy.app.background:
        raise RuntimeError("Run conversion in a dedicated background Blender process")
    for name, key in ASSETS.items():
        path = _source(Path(cache).resolve(), key)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(path))
        bpy.ops.object.select_all(action="DESELECT")
        # Files with multiple colourways are display lineups. Keep the worn
        # machine and all its moving parts, never the clean duplicate.
        suffix = {"Hydrant": "_aged", "Dustbin": "_rust", "Compressor": "_rusted"}.get(name,"")
        parts = [o for o in bpy.context.scene.objects if o.type=="MESH" and suffix in o.name]
        if not parts:
            raise ValueError((key,suffix))
        for obj in parts:
            transform = obj.matrix_world.copy()
            obj.parent = None
            obj.matrix_world = transform
            obj.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        if len(parts)>1:
            bpy.ops.object.join()
        obj = bpy.context.object
        obj.name = obj.data.name = PREFIX+name
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        lo = tuple(map(min,zip(*obj.bound_box)))
        hi = tuple(map(max,zip(*obj.bound_box)))
        x,y,z = (lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]
        if name in ("Compressor","Breaker"):
            y = hi[1]-.009   # countersink the bracket screws into masonry
        if name=="Water":
            z = hi[2]-.024   # only 24 mm of relief above the asphalt
        obj.data.transform(Matrix.Translation((-x,-y,-z)))
        obj.data.update()
        # Blender may duplicate the same rust material when joining lid and handles.
        if name=="Dustbin":
            for face in obj.data.polygons:
                face.material_index = 0
            bpy.ops.object.material_slot_remove_unused()
        bpy.ops.export_scene.gltf(filepath=str(output/(obj.name+".glb")),export_format="GLB",
                                  use_selection=True,export_yup=True,export_keep_originals=False,
                                  export_image_format="AUTO",export_animations=False)
        print("FIXTURE",obj.name,len(obj.data.loop_triangles),tuple(round(h-l,3) for l,h in zip(lo,hi)))


if __name__ == "__main__":
    import sys
    convert(*sys.argv[sys.argv.index("--")+1:])
