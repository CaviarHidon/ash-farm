"""Blender -b --factory-startup --python-exit-code 1 -P build_dress.py

The checked-in FBX files, packed texture channels and manifest suffice to
reimport on another workstation. No changes to the original city FBX files.
"""
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from
import sys
import bpy

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT/"Saved/StreetDress/Models"
ART = ROOT/"ArtSource/Greyline/StreetDress"
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from build_station import export_part
from dress_buildings import fix_uv


def weather_uv(mesh):
    """Metric projection for a second layer of close-up surface grain."""
    import numpy as np
    uv=mesh.uv_layers.new(name="Weathering",do_init=False)
    xyz=np.empty((len(mesh.vertices),3),dtype=np.float32)
    mesh.vertices.foreach_get("co",xyz.ravel())
    index=np.empty(len(mesh.loops),dtype=np.int32)
    mesh.loops.foreach_get("vertex_index",index)
    normals=np.empty((len(mesh.polygons),3),dtype=np.float32)
    mesh.polygons.foreach_get("normal",normals.ravel())
    axis=np.repeat(abs(normals).argmax(axis=1),3)
    # All input faces are triangles. Preserve a common vertical origin on
    # adjacent walls, including the parts of broken floors that have no atlas.
    x,y,z=xyz[index].T
    pairs=np.column_stack((np.where(axis==0,y,x),np.where(axis==2,y,z)))
    uv.data.foreach_set("uv",(pairs/2.7).ravel())
    mesh.uv_layers.active_index=0
    mesh.update()


def unpack(path, materials, textures):
    data=path.read_bytes()
    size=unpack_from("<I",data,12)[0]
    doc=json.loads(data[20:20+size])
    start=28+size
    def image(ref,kind):
        if not ref:
            return None
        i=doc["textures"][ref["index"]]["source"]
        item=doc["images"][i]
        view=doc["bufferViews"][item["bufferView"]]
        i=start+view.get("byteOffset",0)
        pixels=data[i:i+view["byteLength"]]
        digest=sha256(pixels).hexdigest()[:14]
        key=kind+"_"+digest
        if key not in textures:
            suffix={"image/jpeg":".jpg","image/png":".png"}[item["mimeType"]]
            file="T_Dress_"+key+suffix
            (ART/file).write_bytes(pixels)
            textures[key]=file
        return key

    colored={p["material"] for mesh in doc["meshes"] for p in mesh["primitives"]
             if "COLOR_0" in p["attributes"]}
    keys={}
    for i,mat in enumerate(doc["materials"]):
        p=mat["pbrMetallicRoughness"]
        base=p.get("baseColorFactor",[1,1,1,1])[:3]
        orm=p.get("metallicRoughnessTexture")
        ao=mat.get("occlusionTexture")
        spec=dict(color=image(p.get("baseColorTexture"),"Base"),
            normal=image(mat.get("normalTexture"),"Normal"),
            orm=image(orm,"Masks"),tint=base,metal=p.get("metallicFactor",1),
            rough=p.get("roughnessFactor",1),vertex=i in colored,
            ao=bool(ao and orm and ao["index"]==orm["index"]),
            two_sided=mat.get("doubleSided",False))
        if ao and not spec["ao"]:
            raise ValueError("Separate AO requires a new input: "+path.name)
        key=next((k for k,v in materials.items() if v==spec),None)
        if not key:
            key=path.stem+"Slot"+str(i)
            materials[key]=spec
        keys[mat["name"]]=key
    return keys


def main():
    if not bpy.app.background:
        raise RuntimeError("Run in a dedicated Blender process")
    ART.mkdir(parents=True,exist_ok=True)
    groups=[]
    materials={}
    textures={}
    for path in sorted(SOURCE.glob("Trade*.glb")):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        keys=unpack(path,materials,textures)
        bpy.ops.import_scene.gltf(filepath=str(path))
        obj,=[o for o in bpy.context.scene.objects if o.type=="MESH"]
        bpy.context.view_layer.objects.active=obj
        obj.name=path.stem
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        if path.stem.startswith("TradeBlock"):
            print("DRESS_UV",path.stem,fix_uv(obj.data))
            weather_uv(obj.data)
        for mat in obj.data.materials:
            mat.name=keys[mat.name]
        bounds=[[round(f(axis),5) for axis in zip(*obj.bound_box)] for f in (min,max)]
        export_part(obj,[],ART)
        group=dict(name=path.stem,file=path.stem+".fbx",materials=[m.name for m in obj.data.materials],
                   bounds_m=bounds,triangles=len(obj.data.loop_triangles))
        if not path.stem.startswith("TradeBlock"):
            group["motion"]=True  # use surveyed collision instead of the visual skin
        groups.append(group)
        print("DRESS_FBX",group["name"],group["triangles"],bounds,flush=True)
    manifest=dict(groups=groups,materials=materials,textures=textures)
    (ART/"dress.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf8")
    print("DRESS_EXPORT",len(groups),len(materials),len(textures),flush=True)


if __name__=="__main__":
    main()
