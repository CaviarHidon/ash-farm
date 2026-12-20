"""Centimetre-space mesh primitives and the export contract for Greyline."""
from collections import defaultdict
from itertools import product
from math import cos, radians, sin, sqrt, tau

# Eye-level hardware: round the grips, gauges and pipework without
# subdividing distant landscape props or changing hexagonal fasteners.
NEAR_PARTS = {"PeopleDoor", "RegistrationCounter", "SortingBench", "PalletJack",
              "DockReadout", "SeedSamplingBench", "CompressorSkid", "MaintenanceBench"}


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(a, k):
    return tuple(x * k for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def unit(a):
    return mul(a, 1 / sqrt(dot(a, a)))


def outward(vertices, face, centre):
    a, b, c = (vertices[i] for i in face[:3])
    return face if dot(cross(sub(b, a), sub(c, a)), sub(a, centre)) >= 0 else face[::-1]


class Geometry:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.slots = []
        self.indices = []

    def append(self, material, vertices, faces):
        if material not in self.slots:
            self.slots.append(material)
        offset = len(self.vertices)
        self.vertices.extend(vertices)
        self.faces.extend(tuple(offset+i for i in face) for face in faces)
        self.indices.extend([self.slots.index(material)] * len(faces))


class Station:
    def __init__(self):
        self.groups = defaultdict(Geometry)
        self.pivots = {}
        self.markers = {}
        self.collisions = defaultdict(list)
        self.labels = []

    def pivot(self, group, xyz):
        self.pivots[group] = tuple(xyz)

    def marker(self, name, xyz):
        if name in self.markers:
            raise ValueError("Duplicate marker: " + name)
        self.markers[name] = tuple(xyz)

    def collider(self, group, center, size):
        if min(size) <= 0:
            raise ValueError("Invalid collision box in " + group)
        self.collisions[group].append(dict(center=tuple(center), size=tuple(size)))

    def text(self, group, mat, text, center, height, face='front', yaw=0):
        self.labels.append((group, mat, str(text), tuple(center), height, face, yaw))

    def prism(self, group, mat, verts, faces):
        self.groups[group].append(mat, [tuple(v) for v in verts], [tuple(f) for f in faces])

    def box(self, group, mat, center, size, bevel=0, rot=(0, 0, 0)):
        half = mul(size, 0.5)
        if min(half) <= 0:
            raise ValueError(f"{group}: invalid box {size}")
        b = min(bevel, min(half)*0.46)
        signs = list(product((-1, 1), repeat=3))
        vertices, faces, indices = [], [], {}
        for sign in signs:
            for axis in range(3 if b > 0 else 1):
                indices[sign, axis] = len(vertices)
                vertices.append(tuple(sign[j]*(half[j] - (b if j != axis else 0)) for j in range(3)))
        for axis in range(3):
            for side in (-1, 1):
                sub_axes = [j for j in range(3) if j != axis]
                face = []
                for a, c in ((-1,-1), (1,-1), (1,1), (-1,1)):
                    sign = [side]*3
                    sign[sub_axes[0]], sign[sub_axes[1]] = a, c
                    face.append(indices[tuple(sign), axis if b else 0])
                faces.append(face)
        if b:
            for sign in signs:
                faces.append([indices[sign, j] for j in range(3)])
                for axis in range(3):
                    if sign[axis] == -1:
                        end = tuple(1 if j == axis else sign[j] for j in range(3))
                        p,q = [j for j in range(3) if j != axis]
                        faces.append([indices[sign,p],indices[sign,q],indices[end,q],indices[end,p]])
        faces = [outward(vertices, f, (0,0,0)) for f in faces]
        if any(rot):
            ax, ay, az = map(radians, rot)
            sx, sy, sz, cx, cy, cz = sin(ax),sin(ay),sin(az),cos(ax),cos(ay),cos(az)
            def rotate(v):
                x,y,z = v
                y,z = cx*y-sx*z,sx*y+cx*z
                x,z = cy*x+sy*z,-sy*x+cy*z
                return (cz*x-sz*y,sz*x+cz*y,z)
            vertices = [rotate(v) for v in vertices]
        self.prism(group, mat, [add(center,v) for v in vertices], faces)

    def beam(self, group, mat, start, end, width, depth=None):
        direction = unit(sub(end,start))
        side = unit(cross(direction, (0,0,1) if abs(direction[2]) < .99 else (0,1,0)))
        up = cross(direction, side)
        rings = []
        for base in (start,end):
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
                rings.append(add(add(base,mul(side,a*width/2)),mul(up,b*(width if depth is None else depth)/2)))
        self.prism(group,mat,rings,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])

    def cyl(self, group, mat, start, end, radius, sides=12):
        if group in NEAR_PARTS and sides > 6:
            sides = max(sides, 16 if radius < 5 else 28)
        direction = unit(sub(end,start))
        a = unit(cross(direction,(0,0,1) if abs(direction[2]) < .99 else (0,1,0)))
        b = cross(direction, a)
        verts = [add(add(p,mul(a,radius*cos(tau*i/sides))),mul(b,radius*sin(tau*i/sides)))
                 for p in (start,end) for i in range(sides)]
        faces = [tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
        faces.extend((i,(i+1)%sides,sides+(i+1)%sides,sides+i) for i in range(sides))
        self.prism(group,mat,verts,faces)
