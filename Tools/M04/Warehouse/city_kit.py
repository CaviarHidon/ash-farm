"""Reusable street components in metres, with a compact UE instance schedule.

Models use the same local axes as lost_city.District. FBX changes Y to -Y,
while Main swaps authored X and Y. Store the transformed X/Z axes, including
their lengths. The engine reconstructs the remaining axis without Euler angles.
"""
from collections import defaultdict
from importlib import import_module
from math import cos, dist, hypot, isfinite, radians, sin
from pathlib import Path
import re
from struct import Struct

import ny_plan
from station_geometry import Station, add, cross, dot, mul, sub, unit


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "ArtSource/Greyline/Streetworks"
OUTPUT = ROOT / "Content/0_/Streetworks/Districts.bin"
MODULES = ("city_pavement", "city_municipal", "city_crossings", "city_railworks",
           "city_stationworks", "city_houseworks", "city_marketworks", "city_gridworks",
           "city_skyline", "city_causeway", "city_reserve", "city_farmstead", "city_lamps",
           "city_airside", "city_boroughs", "city_furniture", "city_ballparks",
           "city_officeworks", "city_highways", "city_parks", "city_enclosure",
           "city_storefronts", "city_overhead", "city_streetlife", "city_publicwalls",
           "city_apronworks", "city_roadwork", "city_glasshouse", "city_roofing",
           "city_viaduct")
DRESS = ("dress_facades", "dress_roads", "dress_fixtures")
HEADER = Struct("<4sIII")
BATCH = Struct("<HHI")
INSTANCE = Struct("<10f")
PANE = Struct("<9f")


def cm(p):
    return tuple(v*100.0 for v in p)


def ue(p):
    x,y,z = p
    return y,x,z


class Model:
    """Local mesh in metres. Origin, pivot and zero height are all model-local."""

    def __init__(self, station, name):
        self.s = station
        self.group = name

    def block(self, mat, p, size, rot=(0,0,0), bevel=0):
        if min(size)<=0:
            raise ValueError((self.group, "size", size))
        self.s.box(self.group, mat, cm(p), cm(size), bevel*100, rot)

    def beam(self, mat, a, b, width, depth=None):
        self.s.beam(self.group, mat, cm(a), cm(b), width*100, None if depth is None else depth*100)

    def tube(self, mat, a, b, radius, sides=8):
        self.s.cyl(self.group, mat, cm(a), cm(b), radius*100, sides)

    def surface(self, mat, verts, faces):
        self.s.prism(self.group, mat, [cm(p) for p in verts], faces)

    def mapped(self, mat, verts, uv):
        g = self.s.groups[self.group]
        if not hasattr(g,"face_uvs"):
            g.face_uvs = {}
        g.face_uvs[len(g.faces)] = uv
        self.surface(mat, verts, [tuple(range(len(verts)))])

    def strip(self, mat, a, b, w):
        x,y,_ = sub(b,a)
        d = mul((-y,x,0), .5*w/hypot(x,y))
        self.surface(mat,[sub(a,d),sub(b,d),add(b,d),add(a,d)],[(0,1,2,3)])

    def sign(self, mat, text, p, height, face="front", yaw=0):
        self.s.text(self.group, mat, text, cm(p), height*100, face, yaw)


class City:
    def __init__(self):
        self.station = Station()
        self.models = {}
        self.records = defaultdict(bytearray)
        self.origins = {}
        self.module = ""
        self.seen = set()
        self.panes = {}

    def model(self, name):
        if name in self.models or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,62}",name):
            raise ValueError(f"Duplicate or invalid street model {name}")
        self.origins[name] = self.module
        self.models[name] = Model(self.station,name)
        return self.models[name]

    def _record(self, name, p, x, z, width, reach):
        if name not in self.models:
            raise KeyError(name)
        if not 10<=reach<=350 or min(hypot(*x),hypot(*z),width)<=0:
            raise ValueError((name,p,x,z,width,reach))
        values = (*ue(ny_plan.world(*p)),*ue(x),*ue(z),width)
        if not all(map(isfinite,values)):
            raise ValueError((name,values))
        row = INSTANCE.pack(*values)
        # A length of shared curb or the end of a transfer platform may be
        # reached independently from both sides of a parcel boundary.
        key = name,row
        if key in self.seen:
            return
        self.seen.add(key)
        self.records[name,round(100*reach)].extend(row)

    def place(self, name, center, yaw=0, scale=(1,1,1), reach=90):
        angle = radians(yaw)
        if isinstance(scale,(float,int)):
            scale=(scale,)*3
        if min(scale)<=0:
            raise ValueError((name,scale))
        self._record(name,center,(cos(angle)*scale[0],sin(angle)*scale[0],0),
                     (0,0,scale[2]),scale[1],reach)

    def pane(self,center,across,up):
        """One frameless breakable light with its own key, axes in metres."""
        if min(hypot(*across),hypot(*up))<.05 or abs(dot(unit(across),unit(up)))>.0001:
            raise ValueError((center,across,up))
        row=(*ue(ny_plan.world(*center)),*ue(cm(across)),*ue(cm(up)))
        if not all(map(isfinite,row)):
            raise ValueError(row)
        self.panes[PANE.pack(*row)]=self.module

    def aligned(self, name, a, b, scale_y=1, scale_z=1, reach=90):
        """Place a centred 1 m X-axis extrusion, preserving its transverse section."""
        x = sub(b,a)
        if dist(a,b)<.001 or scale_z<=0:
            raise ValueError((name,a,b))
        transverse = cross((0,0,1) if hypot(x[0],x[1])>.0001 else (0,1,0),x)
        z = mul(unit(cross(x,transverse)),scale_z)
        self._record(name,mul(add(a,b),.5),x,z,scale_y,reach)

    def load(self, modules=MODULES):
        for name in modules:
            self.module = name
            start = len(self.seen)
            import_module(name).build(self)
            print("STREET_LAYER",name,len(self.seen)-start,"placements",flush=True)
        self.module = ""
        return self

    def projection_scales(self):
        """Project long shared sections at typical installed dimensions.

        Gutters, membrane laps and poles are authored as one metre sections.
        Repeating a single tile over their full span stretches metal grain
        and pores. Leave nearly unit sized parts and custom UVs alone.
        """
        from statistics import median
        scales=defaultdict(list)
        for (name,reach),data in self.records.items():
            for row in INSTANCE.iter_unpack(data):
                scales[name].append((hypot(*row[3:6]),row[9],hypot(*row[6:9])))
        def axis(v):
            return 1 if .65<=v<=1.55 else max(.125,round(v*8)/8)
        return {name:tuple(axis(median(values)) for values in zip(*rows))
                for name,rows in scales.items()}

    def write(self, path=OUTPUT):
        if path.resolve()==OUTPUT.resolve():
            missing=set(MODULES)-set(self.origins.values())
            if missing:
                raise ValueError("Refusing to replace the world with a subset. Missing "+str(sorted(missing)))
            # Imported models have their own FBX and materials. Apply them only
            # after the procedural meshes and the curb reservations are final.
            installed=set(self.origins.values()).intersection(DRESS)
            if not installed:
                self.load(DRESS)
            elif installed!=set(DRESS):
                raise ValueError("Partial imported street schedule")
            if sum(len(rows) for rows in self.records.values())!=len(self.seen)*INSTANCE.size:
                raise ValueError("Instance count does not match the street schedule")
        path.parent.mkdir(parents=True,exist_ok=True)
        temporary = path.with_suffix(".tmp")
        with temporary.open("wb") as out:
            out.write(HEADER.pack(b"AFS2",len(self.records),len(self.seen),len(self.panes)))
            for (name,reach),data in sorted(self.records.items()):
                out.write(BATCH.pack(len(name),reach,len(data)//INSTANCE.size))
                out.write(name.encode("ascii"))
                out.write(data)
            out.writelines(self.panes)
        temporary.replace(path)
        print("STREET_SCHEDULE",len(self.records),len(self.seen),len(self.panes),"panes",path.stat().st_size,flush=True)


if __name__=="__main__":
    City().load().write()
