"""Blender background. Basin coordinates are east, north, up in cm. Pivot at threshold level."""
from math import cos, sin, pi, tau
import json
from pathlib import Path
import sys

import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT/"Tools/M04/Warehouse"))
from build_station import (Station, PALETTE, collection, make_part, build_material,
                           bake_labels, export_part)
from build_basin import LAND


def arc(s, g, m, center, r, thick, depth, start=0, end=tau, n=40, flat=False):
    x, y, z = center
    def point(a):
        return (x+r*cos(a), y+r*sin(a), z) if flat else (x+r*cos(a), y, z+r*sin(a))
    for i in range(n):
        s.beam(g, m, point(start+(end-start)*i/n), point(start+(end-start)*(i+1)/n), thick, depth)


def chapel(s, west):
    g = "TideHouse" if west else "FluxHouse"
    lamp, inlay = ("cyan", "patina") if west else ("amber_arc", "rust")
    # Raised sill and two rails for the counterweighted portcullis.
    s.box(g, "concrete_dark", (0, 0, -85), (852, 752, 166), 6)
    for i in range(-2, 3):
        s.box(g, "shop_floor", (i*166, 0, -3), (165, 738, 6), 1)
    s.box(g, "tread", (0, -372, -4), (259, 102, 10), 2)
    s.box(g, "concrete", (0, 346, 217), (818, 44, 434), 4)
    for side in (-1, 1):
        x = side*392
        s.box(g, "ceramic", (x, 0, 217), (44, 686, 434), 4)
        s.box(g, "ceramic", (side*266, -340, 216), (292, 56, 432), 4)
        s.box(g, "dark", (side*124, -342, 253), (16, 73, 506), 3)
        s.box(g, "brass", (side*134, -385, 158), (8, 12, 316), 2)
        for y in (-346, 0, 339):
            s.box(g, "basalt", (x, y, 217), (86, 92, 546), 6)
            s.box(g, "brass", (x, y, 416), (94, 100, 20), 3)
            s.beam(g, "ceramic", (x, y, 445), (0, y, 626), 88, 46)
            s.beam(g, inlay, (x, y, 474), (0, y, 655), 92, 14)
            s.beam(g, "steel", (x*.87, y, 320), (x*.56, y, 508), 14, 20)
            s.beam(g, "basalt", (side*474, y, -126), (x, y, 333), 56, 63)
        # Sloping clerestory with narrow lit slots. Rain gutters also carry the power bus.
        for i in range(8):
            s.beam(g, "eclipse" if i not in (1, 6) else "glass",
                   (x, -300+86*i, 429), (0, -300+86*i, 610), 85, 18)
        for z in (190, 235, 280):
            s.beam(g, "brass", (x*.87, -299, z), (x*.87, 300, z), 9, 10)
        for i in range(5):
            a = i*28
            s.box(g, "basalt", (side*(187+a), -373, 199), (22, 18, 351-a), 3)
            s.box(g, lamp, (side*(187+a), -383, 216), (3, 4, 182-a), 1)
        s.box(g, "brass", (side*123, -40, .9), (4, 570, 2))
        for y in range(-210, 256, 55):
            s.box(g, lamp, (side*113, y, 1), (3, 24, 2))
        for j in range(3):
            y = -152 + 150*j
            if west:
                for r, m, low, high in ((57,"patina",14,228),(63,"steel",0,23),(63,"dark",203,227),
                                         (59,"brass",50,61),(59,"brass",176,187),(41,"zinc",225,251)):
                    s.cyl(g,m,(side*261,y,low),(side*261,y,high),r,20)
                s.cyl(g,"steel",(side*261,y,250),(side*261,y,314),14)
                s.box(g,lamp,(side*204,y,116),(3,7,86))
            else:
                s.box(g,"dark",(side*265,y,111),(110,127,222),7)
                for k in range(6):
                    s.box(g, "steel", (side*203,y,25+33*k), (18,116,25), 3)
                    s.box(g, "brass", (side*193,y,25+33*k), (3,101,4))
                    s.box(g, lamp, (side*191,y+40,25+33*k), (4,10,6))
                for k in (-1,1):
                    s.cyl(g,"brass",(side*265,y+32*k,220),(side*265,y+32*k,285),8)
        s.cyl(g, inlay, (side*261,-209,308),(side*261,277,308),24,18)
        s.cyl(g, "brass", (side*261,275,308),(0,275,308),17)
        s.beam(g, "eclipse", (x, 370, 436), (0,370,618), 42, 32)
    s.box(g, "basalt", (0, -340, 366), (240, 60, 150), 4)
    s.box(g, "eclipse", (0, -384, 343), (322, 36, 68), 5)
    s.text(g,"warm","01   /   T I D E" if west else "02   /   F L U X",(0,-404,342),32)
    s.box(g, "brass", (0, 0, 626), (32, 803, 24), 4)
    # Rose over the lintel. Echo the larger mechanism above the nave.
    for y, z, r in ((-368,475,82),(240,174,149)):
        s.cyl(g, "eclipse",(0,y,z),(0,y+44,z),r,40)
        for f,m in ((1,"brass"),(.83,lamp),(.6,inlay),(.24,lamp)):
            arc(s,g,m,(0,y-8,z),r*f,6,8)
        for k in range(12):
            a=k*tau/12
            s.beam(g,"brass",(.25*r*cos(a),y-13,z+.25*r*sin(a)),(r*cos(a+.36),y-13,z+r*sin(a+.36)),5)
    s.box(g,"eclipse",(0,207,56),(152,90,112),8)
    s.box(g,"brass",(0,209,102),(163,95,9),3)
    # A hollow crown on the skyline for navigation from the other wing.
    for side in (-1,1):
        s.beam(g, "brass", (side*110,0,586),(side*19,0,858),29)
    arc(s,g,lamp,(0,0,754),66,11,11)
    s.cyl(g,lamp,(0,0,712),(0,0,792),8)


def moving(s):
    g="SluiceDoor"
    s.box(g,"eclipse",(0,0,148),(232,18,296),5)
    for k in (-1,1):
        for j in range(5):
            x=k*(13+22*j)
            s.box(g,"steel",(x,0,150),(20,24,267),3)
        s.box(g,"brass",(k*98,0,149),(8,32,290),2)
        for y in (-18,18):
            for z in (20,284):
                s.beam(g,"brass",(0,y,z),(k*99,y,150),9,9)
            arc(s,g,"brass",(0,y,142),49,12,9)
            arc(s,g,"fault_amber",(0,y*1.4,142),39,5,5)
            s.box(g,"warm",(0,y*1.5,142),(7,4,40))
    g="Valve"
    arc(s,g,"orange",(0,0,0),46,8,9)
    s.cyl(g,"brass",(0,-7,0),(0,60,0),12,16)
    for k in range(5):
        a=k*tau/5
        s.beam(g,"steel",(0,0,0),(46*cos(a),0,46*sin(a)),7,8)
    s.cyl(g,"warm",(0,-9,45),(0,-24,45),6)
    for g, m, r in (("Pulse","signal",260),("Ward","cyan",125)):
        for k in range(12):
            a=k*tau/12
            arc(s,g,m,(0,0,0),r,6,2,a,a+.47,8,True)
            arc(s,g,m,(0,0,0),r*.91,2,2,a+.04,a+.44,7,True)
            s.beam(g,m,(.82*r*cos(a),.82*r*sin(a),0),(1.04*r*cos(a),1.04*r*sin(a),0),5,2)


def lectern(s):
    g="Votive"
    for z, h, r, m in ((-34,47,63,"basalt"),(13,8,59,"brass"),(21,67,39,"eclipse"),
                       (85,8,50,"brass"),(93,10,47,"dark"),(103,5,35,"cyan")):
        s.cyl(g,m,(0,0,z),(0,0,z+h),r,12)
    for i in range(8):
        a=i*tau/8
        s.cyl(g,"brass",(43*cos(a),43*sin(a),18),(33*cos(a),33*sin(a),88),4,8)
    arc(s,g,"brass",(0,0,143),45,5,7)
    arc(s,g,"warm",(0,0,143),37,2,3)
    for z in (114,172):
        for i in (-1,1):
            s.beam(g,"cyan",(0,0,z),(19*i,0,143),6,5)
    s.cyl(g,"warm",(0,-8,143),(0,8,143),8,10)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
    out=ROOT/"ArtSource/Caldera/Relays"
    out.mkdir(parents=True,exist_ok=True)
    s=Station()
    chapel(s,True)
    chapel(s,False)
    moving(s)
    lectern(s)
    bake_labels(s)
    palette={**PALETTE,**LAND}
    mats={k:build_material(k,palette[k]) for k in sorted({m for geo in s.groups.values() for m in geo.slots})}
    coll=collection("Relays")
    parts=[]
    for name, geo in s.groups.items():
        obj=make_part(name,geo,(0,0,0),coll,mats)
        export_part(obj,[],out)
        parts.append(dict(name=name,file=name+".fbx",materials=geo.slots))
    (out/"layout.json").write_text(json.dumps(parts,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
