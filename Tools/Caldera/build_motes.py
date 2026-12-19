"""Blender background. Animated by one vertex material per territory, never individual Actors."""
import json
from pathlib import Path
from random import Random
import sys
import bpy

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"ArtSource/Caldera/Motes"
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT/"Tools"/p) for p in ("M04/Warehouse","Fauna","Caldera")]
from build_station import collection, export_part, make_part, build_material, finish
from station_geometry import Station
from territories import SITES


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
    OUT.mkdir(parents=True,exist_ok=True)
    parts=[]
    s=Station()
    rand=Random(471)
    group=collection("Entrances")
    for kind,name in enumerate(("SiltWind","LensDust","ForgeEmbers")):
        material=build_material(name,finish(("e8bf83","90dcee","ff6b20")[kind],.48))
        phases=[]
        for _,e,n,z,sign,run,low in SITES[2*kind:2*kind+2]:
            for j in range(156):
                side=(-1 if j%2 else 1)
                x=e+side*rand.uniform(145,662)
                t=rand.random()
                y=n+sign*(395+t*(run-235))
                h=z+(low-z)*t+rand.uniform(55,260 if kind!=1 else 600)
                r=rand.uniform(.38,1.58)
                length=(3.,1.45,3.8)[kind]*r
                p=[(x-r,y,h),(x,y-r,h),(x+r,y,h),(x,y+r,h),
                   (x,y,h+length),(x,y,h-length)]
                s.prism(name,name,p,[(k,(k+1)%4,4) for k in range(4)]+[((k+1)%4,k,5) for k in range(4)])
                phases.extend([(rand.random(),rand.random())]*6)
        geo=s.groups[name]
        obj=make_part(name,geo,(0,0,0),group,{name:material})
        mesh=obj.data
        assert not mesh.validate(verbose=True) and len(mesh.vertices)==len(phases)
        for loop in mesh.loops:
            mesh.uv_layers.active.data[loop.index].uv=phases[loop.vertex_index]
        export_part(obj,[],OUT)
        parts.append(dict(name=name,file=name+".fbx",materials=[name],motion=True,triangles=len(geo.faces)))
    (OUT/"layout.json").write_text(json.dumps(parts,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    build()
