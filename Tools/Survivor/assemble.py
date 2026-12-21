"""Blender 4.3 background build. Export only our dressed character and its skin."""
import json
from pathlib import Path
import sys
from math import sin, cos, sqrt
from mathutils.bvhtree import BVHTree
import bpy
import bmesh
sys.dont_write_bytecode=True
from mathutils import Vector as V, kdtree

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from portrait import portrait, gloves, palette
from tailor import dress

project=here.parents[1]
stage=project/'Saved/Survivor'
source=project/'ArtSource/Survivor'
source.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(stage/'Guide.fbx'),use_anim=False)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
guide=next(o for o in bpy.data.objects if o.type=='MESH')
assert arm.name=='root' and len(arm.data.bones)==88


def swap(p):
    return V((-p.y,-p.x,p.z))


bones={b.name:swap(b.head_local) for b in arm.data.bones}
assert 158<bones['head'].z<167 and bones['hand_r'].y>40
(stage/'bones.json').write_text(json.dumps({n:list(p) for n,p in bones.items()}))
tree=kdtree.KDTree(len(guide.data.vertices))
for v in guide.data.vertices:
    tree.insert(swap(v.co),v.index)
tree.balance()


def bind(p):
    influences={}
    for _,idx,distance in tree.find_n(p,5):
        for w in guide.data.vertices[idx].groups:
            joint=guide.vertex_groups[w.group].name
            influences[joint]=influences.get(joint,0)+w.weight/(.95+distance*distance)
    weights=sorted(influences.items(),key=lambda x:-x[1])[:4]
    total=sum(w for j,w in weights)
    return [(j,w/total) for j,w in weights if w/total>.001]


dress(bones)
portrait(source,bones)
gloves(bones)
bpy.context.view_layer.update()
vertices,faces,weights,slots,colours,shading,uvs=[],[],[],[],[],[],[]
base=['Jacket','Woven','Waxed','Metal','Complexion','Optic','Haircut','Visor']
colour_table={key:tuple((int(val[i:i+2],16)/255)**2.2 for i in (0,2,4)) for key,val in palette.items()}
for obj in sorted(bpy.context.scene.objects,key=lambda o:bool(o.get('visor'))):
    if obj.type!='MESH' or obj==guide:
        continue
    mesh=obj.data
    offset=len(vertices)
    joint=obj.get('joint')
    tint=mesh.color_attributes.get('Tint')
    points=[obj.matrix_world@v.co for v in mesh.vertices]
    vertices.extend(map(swap,points))
    if joint:
        assert joint in bones,joint
        weights.extend([[(joint,1.)]]*len(points))
    else:
        weights.extend(bind(p) for p in points)
    for f in mesh.polygons:
        name=mesh.materials[f.material_index].name
        kind={'Jacket':'Jacket','Steel':'Metal','Brass':'Metal','Skin':'Complexion',
              'Wax':'Waxed','Rubber':'Waxed','Leather':'Waxed','Eye':'Optic','Pupil':'Optic',
              'Gunmetal':'Metal','Patina':'Metal','Signal':'Waxed','Shell':'Waxed',
              'Carbon':'Waxed','Crease':'Complexion','Scar':'Complexion','Lid':'Complexion','Iris':'Optic','Flick':'Haircut','Hair':'Haircut','Brow':'Haircut'}.get(name,'Woven')
        if name in ('DawnGold','MoonGold'):
            kind='Metal'
        if name in ('Blush','Petal','Ink','Kohl'):
            kind='Complexion'
        if name in ('Tourmaline','TealGem'):
            kind='Optic'
        if obj.get('visor'):
            kind='Visor'
        slots.append(base.index(kind))
        faces.append([offset+i for i in reversed(f.vertices)])
        shading.append(f.use_smooth)
        axis=max(range(3),key=lambda n:abs(f.normal[n]))
        for i in reversed(f.vertices):
            p=points[i]
            # Separate dye wear and fine-grain texture. Keep wear in the local UV frame.
            tone=colour_table[name]
            if tint:
                tone=tuple(c*v for c,v in zip(tone,tint.data[i].color[:3]))
            patina=1.
            if kind in ('Woven','Waxed','Jacket'):
                patina+=.015*sin(.97*p.z+.46*p.x)*sin(.5*p.y-.54*p.z)+.012*cos(.52*p.z+.31*p.y)
                patina-=max(0,1-p.z/40)*.28
            colours.append((*[c*patina for c in tone],1.))
            uvs.append((p[(axis+1)%3]/22.,p[(axis+2)%3]/22.))
    bpy.data.objects.remove(obj,do_unlink=True)

mesh=bpy.data.meshes.new('SK_Survivor')
mesh.from_pydata(vertices,[],faces)
for key in base:
    mesh.materials.append(bpy.data.materials.get(key) or bpy.data.materials.new(key))
for f,s,smooth in zip(mesh.polygons,slots,shading):
    f.material_index=s
    f.use_smooth=smooth
attr=mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='CORNER')
attr.data.foreach_set('color',[c for t in colours for c in t])
mesh.uv_layers.new(name='Weave').data.foreach_set('uv',[c for t in uvs for c in t])
avatar=bpy.data.objects.new('SK_Survivor',mesh)
bpy.context.collection.objects.link(avatar)
avatar.parent=arm
modifier=avatar.modifiers.new(name='Surveyor',type='ARMATURE')
modifier.object=arm
groups={b.name:avatar.vertex_groups.new(name=b.name) for b in arm.data.bones}
for i,w in enumerate(weights):
    for joint,amount in w:
        groups[joint].add([i],amount,'REPLACE')
bm=bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.update()

# Bake only short-range contact shading. Daylight, artificial lights and
# the character shadow all remain live in UE. Distances are in centimetres.
bvh=BVHTree.FromPolygons([v.co for v in mesh.vertices],
                         [p.vertices[:] for p in mesh.polygons if base[p.material_index]!='Visor'])
rays=[]
for i in range(24):
    a=i*2.39996323
    r=sqrt((i+.5)/24.)
    rays.append(V((cos(a)*r,sin(a)*r,sqrt(1-r*r))))
occlusion=[]
for v in mesh.vertices:
    direction=v.normal
    if direction.length<.5:
        occlusion.append(0.)
        continue
    basis=direction.to_track_quat('Z','Y')
    start=v.co+direction*.06
    dark=0.
    for ray in rays:
        distance=bvh.ray_cast(start,basis@ray,5.6)[-1]
        if distance is not None:
            dark+=1-distance/5.6
    occlusion.append(dark/len(rays))
tints=mesh.color_attributes['Tint'].data
for polygon in mesh.polygons:
    kind=base[polygon.material_index]
    for loop in polygon.loop_indices:
        vertex=mesh.loops[loop].vertex_index
        factor=1-occlusion[vertex]*(.11 if kind in ('Complexion','Optic') else .51)
        if kind in ('Jacket','Woven','Waxed'):
            p=mesh.vertices[vertex].co
            # Sun fading, small scale dye variation and darker grit at the hem.
            factor*=.925+.04*cos(1.52*p.x+2*p.z)*sin(1.31*p.y+p.x)
        old=tints[loop].color
        tints[loop].color=(old[0]*factor,old[1]*factor,old[2]*factor,1.)
bpy.data.objects.remove(guide,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
avatar.select_set(True)
bpy.context.view_layer.objects.active=avatar
print('SURVIVOR',len(mesh.vertices),sum(len(f.vertices)-2 for f in mesh.polygons),len(mesh.materials),avatar.dimensions)
bpy.ops.export_scene.fbx(filepath=str(source/'SK_Survivor.fbx'),use_selection=True,
                        object_types={'ARMATURE','MESH'},add_leaf_bones=False,
                        axis_forward='-Y',axis_up='Z',use_mesh_modifiers=False,
                        mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False)

if '--portrait' in sys.argv:
    # Preview without the optional mask. FBX above includes every section.
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if base[f.material_index]=='Visor'],context='FACES')
    bm.to_mesh(mesh)
    bm.free()
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='STUDIO'
    sc.display.shading.color_type='VERTEX'
    sc.display.shading.show_cavity=False
    sc.display.shading.cavity_type='BOTH'
    sc.render.resolution_percentage=100
    arm.hide_render=True
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    for shot,pos,look,lens,w,h in [('Face',(.37,-1.05,1.78),(0,0,1.64),75,800,760),
                                    ('Direct',(0,-1.32,1.71),(0,-.04,1.677),110,800,810),
                                    ('Profile',(-1.19,-.39,1.71),(0,-.04,1.67),110,820,800),
                                    ('Field',(-1.84,-4.53,1.52),(0,0,.923),86,810,1060)]:
        cam.location=pos
        cam.rotation_euler=(V(look)-V(pos)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        sc.render.resolution_x,sc.render.resolution_y=w,h
        sc.render.filepath=str(stage/(shot+'.png'))
        bpy.ops.render.render(write_still=True)
