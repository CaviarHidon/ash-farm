"""Adapt the two Poly Haven CC0 facade kits to the actual Greyline shop bays.

Blender -b --factory-startup --python-exit-code 1 -P dress_facades.py -- CACHE OUTPUT
CACHE/Urban and CACHE/Factory hold the 2k glTF downloads and their textures.
"""
from math import atan2, degrees
from pathlib import Path

KITS = {
    "Urban": ("modular_urban_apartments_facade", {
        "Dentils": "crown_standard_standard_01",
        "Capital": "crown_pier_pedestal_01",
        "Flute": "wall_pier_standard_01",
        "Plinth": "dado_pier_pedestal_01",
        "Stone": "base_standard_01",
    }),
    "Factory": ("modular_factory_facade", {
        "Coping": "crown_standard_standard_01",
        "Keystone": "crown_pier_pedestal_01",
        "Brick": "wall_pier_standard_01",
        "Belt": "cornice01_standard_standard_01",
        "Lintel": "cornice02_standard_standard_01",
        "Foot": "dado_pier_pedestal_01",
    }),
}
PREFIX = "TradeFacade"
VIEWS = {
    "Row": ((586,-323,2.1),(596,-310,6.4)),
    "Approach": ((567,-334,1.76),(578,-310,4.1)),
    "TradeValley": ((360,-55,3.2),(391,-36,-3.7)),
    "TradeShops": ((588,-315.7,1.67),(592,-310.5,1.97)),
}


def convert(cache, output):
    import bpy
    from mathutils import Matrix
    if not bpy.app.background:
        raise RuntimeError("Use a dedicated Blender process")
    output=Path(output).resolve()
    output.mkdir(exist_ok=True, parents=True)
    for folder,(asset,parts) in KITS.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        src=Path(cache)/folder/(asset+"_2k.gltf")
        bpy.ops.import_scene.gltf(filepath=str(src.resolve()))
        for label,name in parts.items():
            bpy.ops.object.select_all(action="DESELECT")
            obj=bpy.data.objects[name]
            obj.parent=None
            obj.matrix_world=Matrix.Identity(4)
            obj.data=obj.data.copy()
            x=[v.co.x for v in obj.data.vertices]
            obj.data.transform(Matrix.Translation((-(min(x)+max(x))*.5,0,0)))
            obj.select_set(True)
            bpy.context.view_layer.objects.active=obj
            obj.name=PREFIX+label
            bpy.ops.export_scene.gltf(filepath=str(output/(obj.name+".glb")),export_format="GLB",
                export_image_format="AUTO",use_selection=True,export_animations=False,export_yup=True)


def build(city):
    import lost_city
    import ny_access
    from ny_architecture import _Elevation
    import ny_plan
    import ny_northstreet

    for _,parts in KITS.values():
        for name in parts:
            city.model(PREFIX+name)

    class Front(ny_access._Surveyor):
        def shopfront(self,kind,style,x,y,w,h,z,blown,old_sign,wall):
            if kind=="house" or w<7.5:
                return
            # Ground-floor masonry has a clear outer pier beside each display.
            # Leave the middle, numbering, vents and the breach exactly as built.
            front=y-h*.5
            urban=(style+round(x))%3!=1
            for sign in (-1,1):
                u=x+sign*(w*.5-.28)
                def put(name,bottom,out,scale):
                    city.place(PREFIX+name,self.point((u,front-out,bottom)),self.yaw,scale,68)
                put("Flute" if urban else "Brick",.61,.024,(1.42,1.64,.81))
                put("Plinth" if urban else "Foot",.135,.036,(1.3,1.1,.92 if urban else .66))
                put("Foot" if urban else "Plinth",3.01,.04,(1.23,1.25,.33 if urban else .46))
            if urban:
                # A recessed stone apron, stopping short of the door's reveal.
                span=w*.5-2.48
                for sign in (-1,1):
                    u=x+sign*(1.82+span*.5)
                    city.place(PREFIX+"Stone",self.point((u,front-.061,.145)),
                               self.yaw,(span/3,.63,.79),56)

        def masonry(self,a,b,base,roof,wall,pitch,side,residential):
            if base not in (3.6,3.85) or not 2.9<=pitch<=3.7:
                return
            near=ny_northstreet.local(self.lot)
            if side!=0 and not (near and side in (1,3)):
                return
            e=_Elevation(a,b)
            if e.w<7.2 or roof-base<2.95:
                return
            yaw=self.yaw+degrees(atan2(e.s,e.c))
            def put(key,u,z,out,sx=1,sy=1,sz=1,reach=88):
                city.place(PREFIX+key,self.point(e.at(u,z,out)),yaw,(sx,sy,sz),reach)
            urban=side==0 and (base==3.85 or round(a[0]+a[1])%3!=0)
            # Individual 3 m sections keep the sculpted stone teeth in scale.
            n=max(2,round(e.w/3))
            step=e.w/n
            for j in range(n):
                u=(j+.5)*step
                if urban:
                    put("Dentils",u,roof-.39,.12,step/3,1.14,.9,144)
                else:
                    put("Coping",u,roof-.216,.125,step/3,1.25,1.35,125)
                put("Belt",u,base+.01,.16,step/3,1.42,1.22)
            for sign in (-1,1):
                u=e.w/2+sign*(e.w/2-.38)
                if urban:
                    put("Capital",u,roof-.39,.155,.95,1.1,.9,135)
                else:
                    put("Keystone",u,roof-.218,.15,1,1.3,1.36,112)
            # Window openings run from .206 to .794 of one storey. The old
            # projecting header ends another 19 cm above the exposed glass.
            bays=max(1,round(e.w/4.6)) if residential else (4 if base==3.85 else 5)
            for i in range(min(4,round((roof-base)/pitch))):
                z=base+i*pitch
                for j in range(bays):
                    put("Lintel",(j+.5)*e.w/bays,z+.794*pitch+.272,.135,e.w/bays*.85/3,1.45,1.05,64)
                if side==0 and (near or urban):
                    for j in range(1,bays):
                        put("Brick" if urban else "Flute",j*e.w/bays,z+.195,.119,
                            1.52,1.5,(pitch-.59)/3,82)

    cells,parcels=ny_plan.lots()
    lots={p:v for p,v in parcels.items() if v[2] in ("block","tenement")}
    lost_city.buildings(city,cells,lots,Front)


if __name__=="__main__":
    import sys
    convert(*sys.argv[sys.argv.index("--")+1:])
