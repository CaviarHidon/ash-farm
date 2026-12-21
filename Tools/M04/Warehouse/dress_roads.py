"""Fit Grab3D Urban Street Kit modules to Main's existing street survey.

Blender -b --factory-startup --python-exit-code 1 -P dress_roads.py -- CACHE OUTPUT
Use Saved/StreetDress/Models for OUTPUT. CACHE may start empty. The three
original models and embedded maps are CC0 1.0, https://grab3d.com/kits/urban-street/
"""
from collections import defaultdict
from hashlib import sha256
from math import atan2, degrees, dist, sin
from pathlib import Path
import sys


SOURCES = {
    "road-segment": ("TradeRoadDeck", "dcecb2e71d02587e9e62af237838832e084d14c9a6c2e590caa6591781f55467"),
    "road-intersection-4way": ("TradeRoadCross", "6c66d9bd37faeabbe44767e9f308027a6ba36ff61f1280ddd83f48ed1c763687"),
    "road-t-junction": ("TradeRoadTee", "36e4c45bf1a23fc89b6e00e533e54354abf40ac21c3ef43a95a89e79b6daf5bd"),
}
VIEWS = {
    "TradeRoadNorth": ((590.4,-316.45,1.34),(600.4,-313.66,.46)),
    "TradeRoadJunction": ((581.4,-316.3,4.2),(573.0,-321.4,.85)),
    "TradeRoadFlags": ((596.5,-315.5,.83),(598.5,-314.14,.095)),
}

# Keep the last 31.25 cm of the 5 m half-carriageway for the old gutters.
# A 1.1 mm wearing course sits below the lowest 1.6 mm repair and the 4 mm
# lane paint. The city plate at zero continues to carry all road collision.
SCALE = 1.25
HALF = 3.75*SCALE
END = 5.9*SCALE
TOP = .0011


def _streets(city):
    import ny_lanes as lanes
    import ny_plan as plan
    links = defaultdict(set)
    roads = []
    for a,b in lanes.links():
        line = lanes.line(a,b)
        # Keep irregular ribbons and broken lanes on the original surface.
        if len(line) != 2 or lanes.width(a,b) != 5:
            continue
        assert line == (plan.metres(a),plan.metres(b))
        roads.append((a,b))
        links[a].add((b[0]-a[0],b[1]-a[1]))
        links[b].add((a[0]-b[0],a[1]-b[1]))

    def deck(x,y,yaw,length):
        city.place("TradeRoadDeck",(x,y,TOP),yaw,(length/10,SCALE,1),reach=76)

    # A tee has its branch on +Y before rotation. At a bend or transition
    # use just the centre square, leaving the old corner beyond the mouth.
    turns = {(0,-1):0,(1,0):90,(0,1):180,(-1,0):270}
    for node,arms in links.items():
        x,y = plan.metres(node)
        if len(arms) < 3:
            deck(x,y,90 if (0,1) in arms else 0,2*HALF)
            continue
        tee = len(arms) == 3
        yaw = turns[next(iter(turns.keys()-arms))] if tee else 0
        city.place("TradeRoadTee" if tee else "TradeRoadCross",(x,y,TOP),
                   yaw,(SCALE,SCALE,1),reach=76)

    for a,b in roads:
        x,y = plan.metres(a)
        u,v = plan.metres(b)
        dx,dy = b[0]-a[0],b[1]-a[1]
        start,stop = (END if len(links[n])>=3 else HALF for n in (a,b))
        span = dist((x,y),(u,v))-start-stop
        count = round(span/10)
        for k in range(count):
            s = start+span*(k+.5)/count
            deck(x+dx*s,y+dy*s,90*dy,span/count)


def _walks(city):
    from city_pavement import frontages
    import ny_aprons as apron
    cuts = apron.landings()
    for lot,path,turn in frontages():
        if turn or len(path)!=2:
            continue
        a,b = path
        length = dist(a,b)
        yaw = degrees(atan2(b[1]-a[1],b[0]-a[0]))
        # No tiles across a sloping curb, its flared sides or the adjacent
        # tactile paving. Preserve both the gutter and the rear score line.
        margin = 1.68
        start = margin
        openings = cuts.get((a,b),())
        for stop in (*[s-apron.FLARE-.025 for s in openings],length-margin):
            span = stop-start
            if span >= 3:
                n = max(1,round(span/5))
                for k in range(n):
                    s = start + (k+.5)*span/n
                    p = apron.point(a,b,s)
                    city.place("TradeRoadWalk",(*p,0),yaw,(span/n/5,1,1),reach=48)
            start = max(start,stop+2*(apron.FLARE+.025))


def _dry_quarter(city):
    """Two abandoned commercial streets, sunk into the flat alluvial bench."""
    from dress_buildings import SITES
    from random import Random
    import ny_desert

    class Survey:
        def surface(self,*args):
            pass

    ground = ny_desert._terrain(Survey())
    rng = Random(214)
    # Limits measured from the actual lower storey, ignoring balcony overhangs.
    for key,front,depth,width,half in (("Flat",7.15,1.85,5.5,15),("Shop",9.2,2.05,6,10.5)):
        _,x,y,z,yaw = next(row for row in SITES if row[0]==key)
        curb = y-front-depth
        centre = curb-width/2
        floor = ground(x,centre)
        assert yaw==0 and abs(floor-z-.02)<.001
        # The grade rises into both ends of the shop road. Extend the thin
        # asphalt beneath the actual sand instead of capping a raised slab.
        lo,hi = (x-18,x+20) if key=="Flat" else (x-16,x+17)
        count = round((hi-lo)/9)
        step = (hi-lo)/count
        for k in range(count):
            u = lo+(k+.5)*step
            city.place("TradeRoadDeck",(u,centre,floor+.003),0,(step/10,width/7.5,1),reach=128)

        def flags(a,b,length,angle,depth):
            n = round(length/5)
            scale = depth/(1.566-.213)
            for j in range(n):
                t = length*(j+.5)/n
                u,v = (a+t,b-.213*scale) if angle==0 else (a+.213*scale,b+t)
                # Embed the bottom of each 50 mm flag. The relief above
                # the player collision is only 34 mm, falling into the drifts.
                city.place("TradeRoadWalk",(u,v,floor-.080),angle,
                           (length/n/5,scale,1),reach=91)

        a = x-half if key=="Flat" else x-10
        flags(a,curb,half*2,0,depth)
        if key=="Shop":
            flags(x+11,curb+depth,16,90,1.95)
        else:
            # West return next to the first apartment window.
            flags(x-15,curb,15,90,1.75)

        # Reuse the same sand, gravel and flaking paint as the reserve road.
        # End banks cross the exposed cut at an angle to break the silhouette.
        def detail(name,u,v,h,angle,scale):
            if name in city.models:
                city.place(name,(u,v,floor+h),angle,scale,reach=86)
        for j in range(5):
            u = x+(j-2)*5.4
            if j!=1:
                detail("LineStop",u,centre,.005,0,(rng.uniform(1.1,2.2),.42,1))
        detail("PavementCut2",x+4,centre+1.57,.003,6,(.75,.65,1))
        # The skirts run under the desert. Set the banks at the exposed
        # intersection of terrain and asphalt, not at the buried mesh ends.
        exposed=[lo+.1*i for i in range(round((hi-lo)*10)+1)
                 if ground(lo+.1*i,centre)<floor+.003]
        for u,angle in ((min(exposed),78),(max(exposed),104)):
            for s in (-1,1):
                detail("ReserveDrift"+str(rng.randrange(5)),u+.21*s,centre+1.53*s,
                       .006,angle,(.97,2.57,1.38))
        edge=curb-width
        for j in range(7):
            u=exposed[0]+(exposed[-1]-exposed[0])*j/6
            detail("ReserveDrift"+str((j+2)%5),u,edge+.11*sin(j*2.5),
                   .004,(-1)**j*6,(1.23,1.56,.95))
        for j in range(8):
            u = rng.uniform(lo+1,hi-1)
            v = curb-rng.uniform(.12,.48) if j%2 else curb-width+rng.uniform(.15,.83)
            detail("ReserveDrift"+str(j%5),u,v,.003,rng.uniform(-14,14),
                   (rng.uniform(.5,1.22),rng.uniform(.8,1.57),.72))


def build(city):
    for name,_ in SOURCES.values():
        city.model(name)
    city.model("TradeRoadWalk")
    _streets(city)
    _walks(city)
    _dry_quarter(city)


def _source(cache,slug,digest):
    path = cache/(slug+".glb")
    if path.exists():
        data = path.read_bytes()
    else:
        from urllib.request import urlopen
        with urlopen(f"https://grab3d.com/dl/{slug}/{slug}.glb",timeout=60) as response:
            data = response.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected Grab3D revision of "+slug)
    if not path.exists():
        path.write_bytes(data)
    return path


def convert(cache,output):
    """Blender only. Retain source UVs, relief, normals and roughness."""
    import bpy
    import bmesh
    from mathutils import Matrix
    if not bpy.app.background:
        raise RuntimeError("Convert in a dedicated background Blender process")
    cache,output = Path(cache).resolve(),Path(output).resolve()
    cache.mkdir(parents=True,exist_ok=True)
    output.mkdir(parents=True,exist_ok=True)

    def part(key,drop):
        obj = bpy.data.objects[slug+"_"+key]
        mat = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        mesh = obj.data
        mesh.transform(mat)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if drop(*v.co)],context='VERTS')
        bm.to_mesh(mesh)
        bm.free()
        return obj

    def export(name,parts):
        bpy.ops.object.select_all(action='DESELECT')
        for obj in parts:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        if len(parts)>1:
            bpy.ops.object.join()
        obj = bpy.context.object
        obj.name = obj.data.name = name
        # Warm the cool aggregate a little and dull the new concrete.
        for mat in obj.data.materials:
            nodes = mat.node_tree.nodes
            base = next(n for n in nodes if n.type=='BSDF_PRINCIPLED').inputs["Base Color"]
            socket = base.links[0].from_socket
            mix = nodes.new("ShaderNodeMix")
            mix.data_type = 'RGBA'
            mix.blend_type = 'MULTIPLY'
            mix.inputs[0].default_value = 1
            mix.inputs[7].default_value = ((.74,.64,.56,1) if name=="TradeRoadWalk"
                                           else (1,.90,.78,1))
            mat.node_tree.links.new(socket,mix.inputs[6])
            mat.node_tree.links.new(mix.outputs[2],base)
            mat.use_backface_culling = True
        bpy.ops.export_scene.gltf(filepath=str(output/(name+".glb")),use_selection=True,
                                  export_format="GLB",export_yup=True,export_texcoords=True,
                                  export_normals=True,export_materials='EXPORT')
        print(name,len(obj.data.polygons),"faces",flush=True)

    for slug,(name,digest) in SOURCES.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(_source(cache,slug,digest)))
        bpy.context.view_layer.update()
        # Remove buried end walls at tile joins. New York's broken paint,
        # patches, grates and sand stay in their original positions.
        export(name,[part("asphalt",lambda x,y,z:z<-.001)])
        if slug != "road-segment":
            continue
        # Use one bank of stones, five metres of the original ten. Inset
        # granite along the old curb, leave the sawn outer edge exposed.
        pieces = []
        for key in ("curb","paving_slabs"):
            obj = part(key,lambda x,y,z:x<0 or y<0)
            for vert in obj.data.vertices:
                x,y,z = vert.co
                vert.co = (x-2.5,.213+(y-3.75)*.63,.114+(z-.15)*.81)
            obj.data.update()
            pieces.append(obj)
        export("TradeRoadWalk",pieces)


if __name__=="__main__":
    convert(*sys.argv[sys.argv.index("--")+1:])
