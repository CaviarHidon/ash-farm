"""Former commercial streets on the bed of the river, in ny_plan metres.

Models are CC0 1.0 from https://tevy.dev/models/<slug>. Rebuild the seven
GLBs with unpack_buildings.mjs (pinned versions, checksums and commands there).
Run python -B Tools/M04/Warehouse/dress_buildings.py to resurvey the sites.
No occupied lot, entrance, glass, or existing demolition is replaced.
"""
from math import cos, hypot, radians, sin
from pathlib import Path


PREFIX = "TradeBlock"
ASSETS = {
    "Flat": "apartment-block",
    "Shop": "corner-shop-block",
    "Tenant": "mixed-tenant-block",
    "Ruin": "ruined-apartment-shell",
    "Fuel": "abandoned-fuel-station",
    "Shack": "scrap-shanty",
    "Tower": "roof-water-tower",
}
VIEWS = {
    "TradeBlockCourt": ((367,-52,-4.9), (393,-30,-2.2)),
    "TradeBlockPump": ((408,-40,-7.61), (395,-52,-7.35)),
    "TradeBlockShop": ((381,-14,-7.7), (370,11.5,-4.6)),
    "TradeBlockRuin": ((375,-235,-6.38), (359,-214,-3.3)),
}

# Slabs are inset into the lowest point of the original triangulated ground.
# Origins correspond to the model pivot, not the bounding-box centre. In
# particular the ruin spills debris to the right and out into the foreground.
SITES = (
    # Old port below Brooklyn. Leave a continuous walk between the pumps
    # and the apartments and a second across the front of the corner shop.
    ("Flat", 393,-30,-9.62,0),
    ("Shop", 370,11.5,-9.62,0),
    ("Ruin", 433.5,-4.5,-9.0,0),
    ("Fuel", 395,-51,-9.62,180),
    ("Tenant", 411,-70,-9.62,180),
    ("Shack", 414,-55,-9.62,-90),
    ("Shack", 351,8,-9.62,90),
    ("Ruin", 359,-214,-8.61,0),
    # South freight yards. The 04 ramp, observation walks and approaches
    # to both tunnel portals retain the full width of their reservations.
    ("Shop", 434,-406,-9.05,0),
    ("Shack", 439,-387,-9.08,90),
    ("Shack", 440,-456,-9.04,180),
    ("Flat", 519,-532,-9.62,180),
    ("Shack", 495,-524,-9.19,90),
    ("Shack", 535,-552,-9.22,-90),
    ("Flat", 1012,-527,-9.36,0),
    ("Tenant", 1032,-553,-9.62,-90),
    ("Shack", 1016,-545,-9.06,180),
    ("Shack", 988,-518,-8.97,90),
    # Beyond the rail bridges and on the former west bank.
    ("Shop", 451,415,-9.04,90),
    ("Tenant", 425,457,-9.30,0),
    ("Shack", 425,417,-9.29,90),
    ("Shop", 1205,-182,-8.72,180),
    ("Tenant", 1195,-151,-9.02,0),
    ("Shack", 1192,-131,-8.92,180),
    ("Flat", 917,1144,-9.62,0),
    ("Shop", 918,1119,-9.62,180),
    ("Tenant", 891,1166,-9.62,90),
    ("Shack", 892,1151,-9.62,90),
    ("Ruin", -68,806,-9.53,180),
    ("Shack", -40,823,-9.12,180),
    ("Ruin", -70,632,-8.45,0),
)

# Measured top caps, in their own local orientations. The 4.3 by 5.1 m
# footprint includes the projecting ladder. Check again after roof rebuilds.
TOWERS = (
    (533.2082,-258.0756,16.0908,5.3713),
    (710.7921,-14.278,22.6372,12.0234),
    (688.7818,253.0168,22.69,-2.9169),
    (1021.5544,132.8663,19.59,16.898),
    (886.2784,267.1364,22.4271,-177.0696),
    (1093.2146,621.9958,22.5662,-182.6152),
    (250,1337,19.8357,0),
    (684.6337,1540.1309,19.59,-7.5646),
)


def fix_uv(mesh):
    """Give collapsed atlas triangles a tangent frame before the FBX export.

    Work per corner, never moving the shared vertices. The source models use
    the 0..1 tile. Near its upper end the half-precision UV spacing in UE is
    1/2048, or one texel on the largest of these atlases. Preserve both ends
    of a long line and open it at its third corner. For a single swatch,
    sample a tiny triangle at its centre instead.
    """
    import numpy as np

    if len(mesh.loops)!=3*len(mesh.polygons):
        raise ValueError(f"Expected a triangulated glTF mesh: {mesh.name}")
    layer=mesh.uv_layers.active or mesh.uv_layers.new()
    uv=np.empty(len(mesh.loops)*2,dtype=np.float32)
    layer.data.foreach_get("uv",uv)
    triangles=uv.reshape((-1,3,2))

    def bad(a):
        u=a[:,1]-a[:,0]
        v=a[:,2]-a[:,0]
        return np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])<1e-10

    def broken(a):
        return bad(a) | bad(a.astype(np.float16).astype(np.float32))

    mask=broken(triangles)
    if not mask.any():
        return 0
    step=1/2048
    p=triangles[mask].copy()
    if p.min()<0 or p.max()>1:
        raise ValueError(f"Unexpected atlas coordinates: {mesh.name}")
    span=np.ptp(p,axis=1)
    lines=span.max(axis=1)>=step
    rows=np.flatnonzero(lines)
    axis=span[lines].argmax(axis=1)
    order=p[rows,:,axis].argsort(axis=1)
    middle=order[:,1]
    # Test both signs. A one-texel change can round back onto the same
    # diagonal if the two fixed endpoints are quantised independently.
    for direction in (1,-1):
        q=p[rows].copy()
        q[np.arange(len(rows)),middle,1-axis]+=direction*step
        use=broken(p[rows]) & ~broken(q)
        p[rows[use]]=q[use]
    dots=~lines
    corner=np.round(p[dots].mean(axis=1)/step-.5)*step
    p[dots]=np.clip(corner,0,1-step)[:,None,:]+step*np.array([[0,0],[1,0],[0,1]])
    if broken(p).any() or np.max(np.abs(p-triangles[mask]))>step*1.75:
        raise ValueError(f"Cannot preserve UV swatches: {mesh.name}")
    triangles[mask]=p
    layer.data.foreach_set("uv",uv)
    mesh.update()
    if mesh.name.startswith(("TradeBlockFuel","TradeBlockRuin")):
        # Some rebar and canopy strips are several metres long but only
        # millimetres wide. At their acute tips MikkTSpace rounds the
        # projected angle to zero in float32. Use a bevel normal just at
        # those corners, preserving positions, outline and collision.
        def vectors(items,key):
            result=np.empty(3*len(items),dtype=np.float32)
            items.foreach_get(key,result)
            return result.reshape((-1,3))

        indices=np.empty(len(mesh.loops),dtype=np.int32)
        mesh.loops.foreach_get("vertex_index",indices)
        points=vectors(mesh.vertices,"co")[indices].astype(float)
        xyz=points.reshape((-1,3,3))
        a=np.roll(xyz,1,axis=1).reshape((-1,3))-points
        b=np.roll(xyz,-1,axis=1).reshape((-1,3))-points
        lengths=np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)
        tips=np.flatnonzero(np.sum(a*b,axis=1)>.99999968*lengths)
        normals=vectors(mesh.loops,"normal")
        along=xyz.mean(axis=1)[tips//3]-points[tips]
        along/=np.linalg.norm(along,axis=1)[:,None]
        bevel=vectors(mesh.polygons,"normal")[tips//3]+2.1*along
        normals[tips]=bevel/np.linalg.norm(bevel,axis=1)[:,None]
        mesh.normals_split_custom_set(normals.tolist())
        mesh.update()
    return int(mask.sum())


def build(city):
    """Audit proxy only. import_dress.py places the collision actors in Main."""
    for key in ASSETS:
        city.model(PREFIX+key)
    for key,x,y,z,angle in SITES:
        city.place(PREFIX+key,(x,y,z),angle,reach=215 if key=="Shack" else 350)
    for x,y,z,angle in TOWERS:
        city.place(PREFIX+"Tower",(x,y,z),angle,reach=280)


def populate(city):
    """Reuse the fixture pass after its meshes and the valley walks are ready."""
    def put(key,x,y,z,angle=0):
        city.place("TradeFixture"+key,(x,y,z),angle,reach=82)

    # West service wall. The narrow gaps between the -4.1, 0 and 4.1 m
    # window axes take the mounting plates. Keep the cornice at 3.95 m clear.
    for x,y,z,angle in ((393,-30,-9.62,0),(519,-532,-9.62,180),
                        (1012,-527,-9.36,0),(917,1144,-9.62,0)):
        s=1 if angle==0 else -1
        for key,offset,height in (("Compressor",-2.04,2.45),("Breaker",2.17,1.42),
                                  ("Compressor",2.03,5.18),("Compressor",-2.04,8.39)):
            put(key,x-s*15,y+s*offset,z+height,angle-90)

    # Narrow furnishings sit beside the curb. The shop's diagonal entrance
    # and the middle of the walk remain clear, including the blind corner.
    walk=-9.566
    for key,x,y,yaw in (
        ("Hydrant",379.05,-38.63,0),("Dustbin",380.45,-38.55,13),
        ("Bench",385.13,-38.57,180),("Dolly",398.9,-38.47,-8),
        ("Cabinet",405.5,-38.62,178),("Hydrant",407.11,-38.68,0),
        ("Utility",376.72,-27.16,90),("Drum",377.47,-28.45,43),
        ("Dustbin",361.18,.65,-6),("Dolly",363.52,.72,18),
        ("Bench",370.77,.65,180),("Hydrant",375.96,.62,7),
        ("Cabinet",380.43,6.75,90),("Dustbin",380.41,8.1,98),
    ):
        put(key,x,y,walk,yaw)

    # Old fuel apron. Keep the concrete stops outside the drive-in aisle
    # and place salvage on the west side of the shuttered kiosk.
    for key,x,y,yaw in (
        ("Barrier",383.78,-45.28,8),("Barrier",385.47,-45.12,2),
        ("Barrier",403.82,-45.47,-17),("Barrier",405.65,-46.27,-31),
        ("Drum",405.95,-48.72,24),("Drum",406.41,-49.38,73),
        ("Dolly",405.98,-51.41,81),("Utility",406.09,-53.8,94),
        ("Dustbin",383.9,-50.58,-95),("Drum",383.68,-51.47,38),
        ("Cabinet",383.93,-53.81,-94),("Dolly",383.81,-55.05,-82),
        ("Water",396.41,-43.66,31),
    ):
        put(key,x,y,-9.613,yaw)

    # The sloping edge of the damaged block is higher than the old port.
    # Use surveyed minima under each foot rather than the buried floor.
    put("Barrier",350,-224,-8.62,8)
    put("Barrier",351.88,-223.91,-8.60,-3)
    put("Drum",348,-222,-8.58,27)
    put("Barrier",371,-221,-8.34,-68)


def _verify_roofs():
    """Repeat the original street survey, including the rooftop service pass."""
    from random import Random
    import city_houseworks as houses

    class Service:
        def __init__(self,cap):
            self.cap=cap
            self.centres=[]

        def place(self,name,p,*args):
            if p[2]>=self.cap-.1:
                self.centres.append(p[:2])

    slabs=houses._survey()
    for x,y,z,angle in TOWERS:
        seats=[]
        for u in slabs:
            if not u.caps or u.overhang or u.damaged or abs(u.yaw-angle)>.001:
                continue
            top,plan=max(u.caps,key=lambda pair:pair[0])
            if abs(top-z)>.001:
                continue
            c,s=cos(radians(angle)),sin(radians(angle))
            i=u.x+c*(x-u.x)+s*(y-u.y)
            j=u.y-s*(x-u.x)+c*(y-u.y)
            if not houses._fits(plan,i,j,2.67,3.46):
                continue
            if any(abs(i-a)<w/2+3 and abs(j-b)<h/2+3.5 and base+height>z+.061
                   for _,a,b,base,w,h,height in u.solids):
                continue
            r=Random(round(u.x*493+u.y*1247))
            survey=Service(z)
            houses._street_wall(survey,u,r)
            houses._roof(survey,u,r)
            if not any(abs(x-a)<4.94 and abs(y-b)<5.59 for a,b in survey.centres):
                seats.append(u.lot)
        if len(seats)!=1:
            raise ValueError(("Rooftop support or clearance changed",x,y,z,seats))
    print(len(TOWERS),"roof seats checked")


def verify():
    """Check the actual model extents against the ground and clearance map."""
    import json
    import ny_desert
    import ny_plan
    import ny_transit

    class Survey:
        def __init__(self):
            self.boxes=[]

        def surface(self,material,verts,faces):
            if material!="alluvium":
                xs,ys,_=zip(*verts)
                self.boxes.append((min(xs),max(xs),min(ys),max(ys)))

        def beam(self,material,a,b,*args):
            self.surface(material,[a,b],())

    survey=Survey()
    ground=ny_desert._terrain(survey)
    ny_desert.build(survey)
    for a,b,*_ in (*ny_plan.BRIDGES.values(),*ny_plan.TUNNELS.values()):
        x,y=ny_plan.metres(a)
        u,v=ny_plan.metres(b)
        survey.boxes.append((x-15,u+15,y-15,v+15))
    survey.boxes.append((657,687,-1110,-560))
    for path in ny_transit.LINES.values():
        for a,b in zip(path,path[1:]):
            x,y=ny_plan.metres(a)
            u,v=ny_plan.metres(b)
            survey.boxes.append((min(x,u)-4,max(x,u)+4,min(y,v)-4,max(y,v)+4))
    root=Path(__file__).resolve().parents[3]
    wildlife=[]
    for line in (root/"Source/AshFarm/Private/WildRanges.inl").read_text("utf-8").splitlines():
        if line.startswith("RANGE("):
            b,a,z,_=(float(v.rstrip(")"))/100 for v in line.split(",")[-4:])
            wildlife.append((a-ny_plan.ORIGIN[0],b-ny_plan.ORIGIN[1],z,line.split(",")[1].strip()))
    manifest=json.loads((root/"ArtSource/Greyline/StreetDress/dress.json").read_bytes())
    bounds={g["name"]:g["bounds_m"] for g in manifest["groups"]}
    for key,x,y,z,angle in SITES+tuple(("Tower",*p) for p in TOWERS):
        (l,s,_),(r,t,h)=bounds[PREFIX+key]
        co,si=cos(radians(angle)),sin(radians(angle))
        ix,iy=zip(*((co*i-si*j,si*i+co*j) for i in (l,r) for j in (s,t)))
        l,r,s,t=min(ix),max(ix),min(iy),max(iy)
        l,r,s,t=l+x,r+x,s+y,t+y
        for a,b,c,d in survey.boxes:
            if a<r and b>l and c<t and d>s:
                raise ValueError((key,x,y,"overlap",a,b,c,d))
        survey.boxes.append((l-1,r+1,s-1,t+1))
        for i,j,k,kind in wildlife:
            # Same full-flight safety envelopes as Tools/Fauna/city_ranges.py.
            dx,dy=max(l-i,i-r,0),max(s-j,j-t,0)
            if kind in ("Crane","Kite","Veil"):
                radius,margin=(49,28.5) if kind=="Veil" else (22,13.5)
                if max(dx,dy)<radius and k<z+h+margin:
                    raise ValueError((key,x,y,"flight",i,j,k))
            elif key!="Tower" and hypot(dx,dy)<17:
                raise ValueError((key,x,y,"wildlife",i,j,k))
        if key=="Tower":
            continue
        heights=[]
        for i in range(41):
            for j in range(41):
                u,v=l+(r-l)*i/40,s+(t-s)*j/40
                assert ny_desert._distance(u,v)>25
                heights.append(ground(u,v)-z)
        print(key,x,y,"foundation depth",round(min(heights),3),round(max(heights),3))
        assert 0<=min(heights)<=max(heights)<.6
    _verify_roofs()


if __name__=="__main__":
    verify()
