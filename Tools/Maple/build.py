"""blender -b -t 4 --factory-startup --python-exit-code 1 -P Tools/Maple/build.py"""
import sys
import json
from pathlib import Path
import bpy

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"Tools/Maple"),str(ROOT/"Tools/M04/Warehouse")]
import house, garden, garage, hearth, workrooms, companions
from joinery import Part, Interior
from ny_maple import FLOORS

folder=ROOT/"Saved/Maple"
folder.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system="METRIC"
solids=Part()
parts=[]
f,u=FLOORS
for build,offset in (
        (house.shell,(0,0,0)),(house.roof,(0,0,0)),(house.grounds,(0,0,0)),
        (garden.garden,(0,0,0)),(garage.garage,(0,0,0)),
        (hearth.living,(0,0,f)),(house.dining,(0,0,f)),(workrooms.kitchen,(-4.88,6.73,f)),
        (hearth.bedroom,(0,0,u)),(companions.pets,(0,0,u)),(workrooms.study,(-4.88,6.73,u)),
        (companions.closet,(-.73,6.73,u)),(workrooms.bath,(1.72,6.73,u))):
    builder=Part if build in (house.shell,house.roof,house.grounds,garden.garden,garage.garage) else Interior
    obj=builder(solids,offset)
    build(obj)
    if build==garden.garden:
        assert not any(-4.99<x<4.99 and 0<y<12 and f<z<6.5 for x,y,z in obj.verts), "Foliage inside house"
    parts.append(obj.export("Maple"+build.__name__.title(),folder))
parts.append(solids.export("MapleCollision",folder))
(folder/"parts.json").write_text(json.dumps(parts,indent=2))
print("MAPLE_READY",len(parts))
