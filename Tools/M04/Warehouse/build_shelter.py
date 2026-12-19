"""Blender background exporter for the player-built Greyline FieldShelter.

Run blender -b --factory-startup --python-exit-code 1 --python build_shelter.py.
The pivot is on the ground below the centre of the floor. Dimensions are cm.
This is a recipe mesh, separate from the placed scenery in basin.json.
"""
from math import cos, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from station_geometry import Station

NAME = "FieldShelter"
RECIPE_SCALE = .35


class Bay:
    """One elevation and its right-hand corner, rotated in quarter turns."""

    def __init__(self, station, index):
        self.s = station
        self.i = index

    def at(self, x, y, z):
        return ((x,y,z), (-y,x,z), (-x,-y,z), (y,-x,z))[self.i]

    def box(self, mat, centre, size, bevel=0, rot=(0,0,0)):
        self.s.box(NAME, mat, self.at(*centre), size, bevel,
                   (rot[0],rot[1],rot[2]+90*self.i))

    def beam(self, mat, a, b, w, h=None):
        self.s.beam(NAME, mat, self.at(*a), self.at(*b), w, h)

    def pipe(self, mat, a, b, r, n=10):
        self.s.cyl(NAME, mat, self.at(*a), self.at(*b), r, n)

    def mesh(self, mat, points, faces):
        self.s.prism(NAME, mat, [self.at(*p) for p in points], faces)

    def label(self, mat, text, position, size, inside=False):
        face = ("front","right","back","left")[(self.i+2*inside)%4]
        self.s.text(NAME, mat, text, self.at(*position), size, face)


def portal(p):
    # Sand tray, replaceable rubber seals and chevrons around the opening.
    p.box("steel", (0,-152,3.5), (167,28,7))
    p.box("tread", (0,-151,7.3), (163,29,.6))
    for side in (-1,1):
        u = side*86
        p.box("rust", (u,-136,128), (10,23,246), 1.6)
        p.box("dark", (u,-149,128), (8,4,246))
        for z in (40,59,202,221):
            p.box("old_paint", (u,-151.45,z), (8,1,8), rot=(0,side*17,0))
        p.beam("old_paint", (side*24,-156,7.94), (0,-145,7.94), 5,.55)
        p.beam("rust", (side*93,-144,213), (side*93,-164,283), 4.2)
        p.beam("steel", (side*84,-134,249), (side*64,-134,268), 8)
        p.box("steel", (side*92,-157,269), (21,11,23), 1.8)
        p.box("warm", (side*92,-163,269), (11,3,14), 1.1)
        for z in (266,272):
            p.box("dark", (side*92,-165,z), (19,2,1.8))
    # Stowed roller shutter in a boxed steel head. A separate strip faces in.
    p.box("rust", (0,-137,271), (304,29,38), 2.3)
    p.pipe("steel", (-80,-122,265), (80,-122,265), 10, 16)
    p.box("warm", (0,-114,264), (102,4,4))
    p.box("dark", (0,-155,270), (160,12,28), 1.5)
    p.box("patina" if p.i%2 else "oxblood", (0,-161,270), (153,2,22))
    p.label("paper", ("SHELTER","EXIT   02","SHELTER","EXIT   01")[p.i], (0,-162.5,270), 15)
    for x in (-70,70):
        p.pipe("steel", (x,-162,270), (x,-164,270), 2.2, 6)


def armour(p):
    # The L-shaped corner is both weather screen and equipment locker.
    p.box("dark", (118,-118,31), (70,70,51), 2.8)
    p.box("rust", (118,-118,57), (70,70,6))
    p.box("rust", (120,-144,154), (61,14,201))
    p.box("steel", (144,-115,155), (14,54,201))
    p.box("rust", (118,-118,237), (68,68,32))
    p.box("olive", (113,-126,140), (47,20,161))
    p.box("hatch", (113,-105,66), (44,40,12))
    p.box("dark", (114,-107,213), (48,48,16))
    p.box("warm", (114,-95,204), (35,5,3))
    p.box("rust", (150,-150,150), (12,12,215), 1.6)
    p.box("steel", (119,-154,156), (48,6,186))
    p.box("patina" if p.i%2 else "oxblood", (119,-158,141), (44,3,121))
    for z in (72,209):
        p.box("dark", (119,-158,z), (44,4,16))
        for dz in (-4,0,4):
            p.box("rust", (119,-161,z+dz), (41,4,2), rot=(17,0,0))
    p.label("paper", ("04","02","04","01")[p.i], (118,-160.2,175), 19)
    # Riveted patch over the lower seam. The unpatched side retains a burst
    # of surface spall and radial fissures behind the split conduit.
    p.box("rust", (118,-160,111), (34,2.4,37), rot=(0,7,0))
    for dx in (-13,13):
        for dz in (-14,14):
            p.pipe("steel", (118+dx,-161,111+dz), (118+dx,-163,111+dz), 1.55, 6)
    p.box("rust", (153,-114,140), (5,39,161))
    n = 16
    for radius, depth, mat in ((16,156,"soot"),(7,156.6,"dark")):
        rim = []
        for i in range(n):
            t = tau*i/n
            r = radius*(1 if i%2 else .41)+sin(i*3.83)
            rim.append((depth,-115+r*cos(t),154+1.4*r*sin(t)))
        p.mesh(mat, [(depth,-115,154)]+rim, [(0,k+1,(k+1)%n+1) for k in range(n)])
    for a,b in (((159,-103,53),(159,-103,122)), ((159,-103,122),(164,-110,138)),
                ((159,-103,168),(159,-103,228))):
        p.pipe("steel",a,b,3)
    for z in (76,110,187,213):
        p.box("dark", (158,-103,z), (12,13,4))


def field_fittings(p):
    # Each locker has a mechanical pressure gauge and a cut-off lever. Stay
    # behind the edge of the roof and keep the existing service numbers clear.
    p.box("dark", (119,-156,232), (42,5,27), 1)
    p.pipe("steel", (113,-157,232), (113,-162,232), 10.5, 16)
    p.pipe("paper", (113,-162,232), (113,-162.6,232), 8.1, 16)
    for i in range(7):
        a = (i-3)*tau/10
        p.beam("oxblood" if i==6 else "dark",
               (113+5.8*sin(a),-163,232+5.8*cos(a)),
               (113+7.7*sin(a),-163,232+7.7*cos(a)),.86)
    a = (-.9,.35,-.38,1.26)[p.i]
    p.beam("dark", (113,-163.5,232), (113+6*sin(a),-163.5,232+6*cos(a)), 1.25)
    p.pipe("rust", (132,-158,227), (132,-162,227), 4, 8)
    p.beam("old_paint", (132,-163,227), (135,-163,240), 3)
    # Hinges, recessed toe grille and lock on the removable service panel.
    for z in (91,183):
        p.pipe("steel",(142,-159,z-6),(142,-159,z+6),2.3,8)
    p.box("dark",(102,-161,148),(5,3,19))
    p.box("steel",(103,-164,148),(3,4,12))
    p.box("hatch",(118,-154,31),(57,4,33))
    for z in range(21,42,5):
        p.box("steel",(118,-157,z),(51,4,2),rot=(21,0,0))
    # Armoured cable run on the return wall. The cut conduit terminates at
    # the junction box above the damaged section.
    p.box("steel",(155,-112,236),(9,44,23),1)
    p.box("olive",(161,-112,236),(4,39,19))
    for y in (-127,-97):
        p.pipe("dark",(162,y,236),(165,y,236),2,6)
    p.pipe("dark",(152,-125,245),(152,-125,284),3.5)
    for z in (254,277):
        p.box("rust",(152,-125,z),(11,13,4))
    for z in (56,188):
        p.beam("rust", (157,-141,z),(157,-115,z+31),4)


def survival_kit(p):
    # All controls face the aisle. Leave the centre free in both directions.
    if p.i == 0:
        p.box("paper", (113,-105,151), (41,24,72), 2)
        for w,h,y in ((25,8,-92),(8,25,-91)):
            p.box("oxblood", (113,y,158), (w,2,h))
        p.label("dark","AID",(113,-92,129),9,True)
        p.box("olive", (113,-101,83), (38,23,22), 2)
        for x in (102,124):
            p.box("dark", (x,-101,83), (5,24,23))
        p.box("steel", (113,-88,84), (8,3,10))
    elif p.i == 1:
        # Two manifolded drinking-water cylinders and an enamelled tap.
        for x in (102,124):
            p.pipe("patina", (x,-103,72), (x,-103,152), 10, 14)
            p.pipe("steel", (x,-103,152), (x,-103,162), 4)
        for z in (89,137):
            p.box("rust", (113,-92,z), (45,5,6))
        p.pipe("steel", (99,-103,161), (127,-103,161), 4)
        p.pipe("steel", (113,-103,161), (113,-86,161), 3)
        p.pipe("steel", (113,-86,153), (113,-86,163), 3)
        p.box("old_paint", (113,-86,166), (16,4,4))
        p.label("paper","H2O",(113,-115,185),10,True)
    elif p.i == 2:
        # Emergency receiver and glowing frequency scale.
        p.box("dark", (113,-102,137), (44,31,72), 1.7)
        p.box("patina", (113,-86,151), (36,2,23))
        for k in range(7):
            x = 100+k*4
            p.box("warm" if k==2 else "paper", (x,-84,151), (1,1,13 if k%2==0 else 7))
        for x in (102,124):
            p.pipe("rust", (x,-87,119), (x,-81,119), 6)
        p.box("steel", (113,-103,83), (40,25,22))
        for k in range(5):
            p.box("dark", (113,-90,77+k*3), (31,2,1.5))
        p.label("paper","RADIO",(113,-115,189),8,True)
    else:
        p.box("rust", (113,-103,105), (43,25,65))
        for x in (98,113,128):
            p.pipe("olive", (x,-99,139), (x,-99,181), 6.7)
            for z in (143,175):
                p.pipe("steel", (x,-99,z), (x,-99,z+4), 7.2)
        p.box("steel", (113,-99,137), (45,17,7))
        p.box("steel", (113,-99,182), (45,17,7))
        p.pipe("dark", (113,-99,183), (113,-99,206), 6)
        p.pipe("dark", (113,-91,107), (113,-87,107), 16, 16)
        for j in range(-2,3):
            p.box("steel", (113,-86,107+j*5), (29,3,2))


def roof(p):
    # Four folded roof cassettes with standing seams around a fan plinth.
    corners = [(-167,-167,291),(167,-167,291),(57,-57,321),(-57,-57,321)]
    p.mesh("rust" if p.i==3 else "steel",
           [(x,y,z-6) for x,y,z in corners]+corners,
           [(3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6)])
    for x in (-162,-108,-54,0,54,108):
        p.beam("rust",(x,-166,291),(x*57/167,-57,321),4,4)
    p.box("dark",(0,-163,286),(326,8,9))
    p.box("old_paint",(0,-167.5,286),(188,2,3))
    if p.i in (0,2):
        p.box("oxblood",(0,-108,308),(88,65,2),rot=(15.26,0,0))
        for w,d,z in ((44,14,310),(14,44,311)):
            p.box("paper",(0,-108,z),(w,d,1.2),rot=(15.26,0,0))


def fan(p):
    p.box("hatch",(0,0,317),(115,115,10))
    p.pipe("rust",(0,0,321),(0,0,337),46,24)
    p.pipe("dark",(0,0,336),(0,0,338),41,24)
    for k in range(8):
        t = tau*k/8
        p.box("steel",(22*cos(t),22*sin(t),339),(33,13,3),rot=(0,0,45*k+18))
    p.pipe("rust",(0,0,337),(0,0,342),10,12)
    for x in (-30,-20,-10,0,10,20,30):
        length = (44**2-x*x)**.5
        p.beam("dark",(x,-length,343),(x,length,343),2.5)
    for y in (-29,29):
        p.box("steel",(0,y,341),(68,4,8))
    # A caged amber beacon above the street-facing corner.
    p.pipe("dark",(44,-44,321),(44,-44,334),10)
    p.pipe("amber_arc",(44,-44,334),(44,-44,351),7)
    for i in range(4):
        angle = tau*i/4
        x,y = 44+8*cos(angle), -44+8*sin(angle)
        p.box("steel",(x,y,343),(1.6,1.6,20))
    p.pipe("dark",(44,-44,352),(44,-44,356),9)


def build():
    station = Station()
    front = Bay(station,0)
    front.box("tread",(0,0,4),(306,306,8),1.4)
    front.box("hatch",(0,0,8.3),(121,121,.67))
    for i in range(4):
        p = Bay(station,i)
        portal(p)
        armour(p)
        field_fittings(p)
        survival_kit(p)
        roof(p)
    fan(front)
    return station


def verify(g):
    # A clear cross, including the full height above the raised hatch.
    for x,y,z in g.vertices:
        assert max(abs(x),abs(y))<=169 and 0<=z<358, (x,y,z)
    for face in g.faces:
        xs,ys,zs = zip(*(g.vertices[i] for i in face))
        if max(zs)<=9 or min(zs)>=244:
            continue
        assert all(min(coords)>=78 or max(coords)<=-78 for coords in (xs,ys)), face


def main():
    import bpy
    from mathutils import Matrix
    from build_basin import LAND
    from build_station import (ART, PALETTE, bake_labels, build_material,
                               collection, export_part, make_part)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    station = build()
    bake_labels(station)
    g = station.groups[NAME]
    verify(g)
    palette = {**PALETTE, **LAND}
    materials = {name:build_material(name,palette[name]) for name in g.slots}
    obj = make_part(NAME,g,(0,0,0),collection(NAME),materials,smooth=True)
    # AFarmBuilding::Configure applies the same scale to every recipe mesh.
    # Compensate after world-scale UV projection, keeping the texel size intact.
    obj.data.transform(Matrix.Scale(1 / RECIPE_SCALE,4))
    folder = ART / "Basin"
    folder.mkdir(exist_ok=True, parents=True)
    export_part(obj, [], folder)
    print(NAME, "cm", [(min(axis),max(axis)) for axis in zip(*g.vertices)],
          "triangles", sum(len(f)-2 for f in g.faces), "slots", g.slots)


if __name__ == "__main__":
    main()
