"""Small mesh builder in local metres. Consolidate by finish, preserving colour per vertex."""
from math import sin,cos,radians,pi,tau
from mathutils import Vector, Euler
import bpy
import bmesh

COLORS = dict(wood="965f3a", oak="bb8756", walnut="66402c", cream="e2d3b9",
    ivory="f9f2db", sage="898d72", olive="545939", linen="dbc5a6", rust="9a5130",
    brass="c69347", iron="393433", black="1d2020", steel="9a9d97",glass="ffffff",
    mirror="ccd7d6",glow="ffcf86",fire="ff7221",stone="aa967e",marble="e3d9c5",
    rug="ceb194",leaf="606d31",leather="83502f",lawn="788041",shingle="615958",
    paint="e4d4ba",plaster="e4d7c1", plank="a66c46")
FAMILIES = dict(oak="wood",walnut="wood",cream="paint",ivory="paint",sage="plaster",
                olive="linen",brass="metal",steel="metal",iron="metal",
                rust="paint",black="paint",leather="leather")
FACES=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
CUBE=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]


def transform(rot):
    return Euler(tuple(map(radians,rot if isinstance(rot,(tuple,list)) else (0,0,rot)))).to_matrix()


def shade(mat):
    m,_,tint=mat.partition("#")
    family=FAMILIES.get(m,m) or "paint"
    value=tint or COLORS[m]
    return family,tuple((int(value[i:i+2],16)/255.)**2.2 for i in (0,2,4))+(1.,)


class Part:
    def __init__(self,solids=None,offset=(0,0,0)):
        self.offset=Vector(offset)
        self.solids=solids
        self.verts=[]
        self.faces=[]
        self.colors=[]
        self.slots=[]
        self.ids=[]
        self.rounds={}
        self.smooth=[]

    def mesh(self,mat,vertices,faces,bevel=0,smooth=False):
        key,col=shade(mat)
        if key not in self.slots:
            self.slots.append(key)
        i=len(self.verts)
        self.verts.extend(Vector(v)+self.offset for v in vertices)
        self.colors.extend([col]*(len(self.verts)-i))
        count=len(self.faces)
        self.faces.extend(tuple(i+k for k in face) for face in faces)
        self.ids.extend([self.slots.index(key)]*(len(self.faces)-count))
        self.smooth.extend([smooth]*(len(self.faces)-count))
        if bevel:
            self.rounds.setdefault(round(bevel,4),[]).extend(range(i,len(self.verts)))

    def solid(self,center,size):
        self.solids.box("black",self.offset+Vector(center),size)

    def box(self,mat,center,size,bevel=0,rot=0):
        r=transform(rot)
        p=Vector(center)
        vertices=[p+r@Vector((x*size[0]/2,y*size[1]/2,z*size[2]/2)) for x,y,z in CUBE]
        self.mesh(mat,vertices,FACES,min(bevel,min(size)*.48))

    def rod(self,mat,start,end,r,r2=None,n=10):
        a,b=map(Vector,(start,end))
        if (b-a).length<.00001: return
        R=(b-a).normalized().to_track_quat("Z","Y").to_matrix()
        circle=[R@Vector((cos(tau*i/n),sin(tau*i/n),0)) for i in range(n)]
        self.mesh(mat,[a+r*v for v in circle]+[b+(r if r2 is None else max(.0004,r2))*v for v in circle],
                  [tuple(reversed(range(n))),tuple(range(n,2*n))]+
                  [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])

    def ell(self,mat,center,radii,rot=0,n=12,rings=7):
        a,b,c=radii
        p=Vector(center)
        R=transform(rot)
        verts=[p+R@Vector((0,0,-c)),p+R@Vector((0,0,c))]
        faces=[]
        for j in range(1,rings):
            h=pi*j/rings
            k=len(verts)
            for i in range(n):
                t=tau*i/n
                verts.append(p+R@Vector((a*sin(h)*cos(t),b*sin(h)*sin(t),-c*cos(h))))
                s=k+i
                u=k+(i+1)%n
                if j==1: faces.append((0,u,s))
                else: faces.append((s-n,u-n,u,s))
                if j==rings-1: faces.append((s,u,1))
        self.mesh(mat,verts,faces,smooth=True)

    motif_spacing=.28

    def bevel_segments(self,amount):
        return 5 if amount>.024 else 2

    def carpet(self,center,size):
        x,y,z=center
        w,d=size[:2]
        self.box("rug",(x,y,z+.006),(w,d,.012))
        for k,mat in enumerate(("linen#614337","linen#c59d6b","linen#725645","linen#a8754d","linen#594437")):
            m=(.014,.028,.055,.16,.18)[k]
            t=(.026,.008,.022,.012,.007)[k]
            for s in (-1,1):
                self.box(mat,(x+s*(w/2-m),y,z+.013),(t,d-2*m,.002))
                self.box(mat,(x,y+s*(d/2-m),z+.013),(w-2*m,t,.002))
        # Alternating small kilim diamonds and a recessed octagonal medallion.
        def motif(f,h,u,v,mm):
            vertices=[(f,h,z+.0145)]
            for i in range(16):
                a=pi*i/8
                r=.55 if i%2 else 1.
                vertices.append((f+u*r*cos(a),h+v*r*sin(a),z+.0145))
            self.mesh(mm,vertices,[(0,i+1,(i+1)%16+1) for i in range(16)])
        for s in (-1,1):
            for i in range(1,int(w/.15)-1):
                motif(x-w/2+.075+i*.15,y+s*(d/2-.106),.067,.044,"linen#83543a" if i%2 else "linen#596049")
            for i in range(1,int(d/.15)-1):
                motif(x+s*(w/2-.106),y-d/2+.075+i*.15,.044,.067,"linen#705b49" if i%2 else "linen#764231")
        nx,ny=max(1,int((w-.4)/self.motif_spacing)),max(1,int((d-.4)/self.motif_spacing))
        for i in range(nx):
            for j in range(ny):
                motif(x+(w-.4)*((i+.5)/nx-.5),y+(d-.4)*((j+.5)/ny-.5),
                      .098,.091,"linen#a88667" if (i+j)%2 else "linen#b39271")

    def export(self,name,folder):
        from build_station import export_part
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts,[],self.faces)
        for key in self.slots:
            mesh.materials.append(bpy.data.materials.get(key) or bpy.data.materials.new(key))
        mesh.polygons.foreach_set("material_index",self.ids)
        mesh.polygons.foreach_set("use_smooth",self.smooth)
        c=mesh.color_attributes.new(name="Finish",type="FLOAT_COLOR",domain="POINT")
        c.data.foreach_set("color",[v for p in self.colors for v in p])
        mesh.color_attributes.active_color_index=0
        if self.rounds:
            bm=bmesh.new()
            bm.from_mesh(mesh)
            bm.verts.ensure_lookup_table()
            verts=list(bm.verts)
            for amount,group in self.rounds.items():
                if amount<=.0001: continue
                vs=[verts[i] for i in group]
                edges={e for v in vs for e in v.link_edges}
                bmesh.ops.bevel(bm,geom=vs+list(edges),offset=amount,segments=self.bevel_segments(amount),
                                profile=.5,affect="EDGES",clamp_overlap=False)
            bm.to_mesh(mesh)
            bm.free()
        mesh.update()
        # Smooth curved pieces without rounding off the plane of a door or a tabletop.
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bm.normal_update()
        for edge in bm.edges:
            if edge.is_manifold and edge.calc_face_angle()<.75:
                for face in edge.link_faces:
                    face.smooth=True
            else:edge.smooth=False
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        mesh.color_attributes.active_color_index=0
        uv=mesh.uv_layers.new(name="Surface")
        vs=mesh.vertices
        for poly in mesh.polygons:
            n=poly.normal
            axis=max(range(3),key=lambda i: abs(n[i]))
            s,t=[(1,2),(0,2),(0,1)][axis]
            key=self.slots[poly.material_index]
            k=dict(wood=1.05,plank=.74,stone=1.25,shingle=1.2,linen=1.18,rug=1.2,lawn=.3).get(key,.55)
            for idx,v in zip(poly.loop_indices,poly.vertices):
                p=vs[v].co
                uv.data[idx].uv=(p[s]*k,p[t]*k)
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        print("MAPLE_EXPORT",name,len(mesh.vertices),sum(len(f.vertices)-2 for f in mesh.polygons),self.slots,flush=True)
        export_part(obj,[],folder)
        return dict(name=name,file=name+".fbx",materials=self.slots)


class Interior(Part):
    """Spend detail on the silhouettes seen from the walking camera.

    This is only used on visual room meshes. The independent collision
    builder, exterior architecture and distant facades keep their defaults.
    """
    motif_spacing=.43

    def bevel_segments(self,amount):
        if amount<.015:return 1
        return 2 if amount<.045 else 3

    def box(self,mat,center,size,bevel=0,rot=0):
        # A two-segment bevel on every book or cupboard trim costs more
        # than the book itself. Preserve rounded upholstery and large edges.
        if bevel<=.004 or (min(size)<.02 and bevel<.01):
            bevel=0
        super().box(mat,center,size,bevel,rot)

    def rod(self,mat,start,end,r,r2=None,n=10):
        radius=max(r,r2 or 0)
        limit=5 if radius<.009 else 7 if radius<.022 else 10 if radius<.06 else 18
        super().rod(mat,start,end,r,r2,min(n,limit))

    def ell(self,mat,center,radii,rot=0,n=12,rings=7):
        radius=max(radii)
        sides,bands=(8,4) if radius<.045 else (10,5) if radius<.10 else (16,8)
        super().ell(mat,center,radii,rot,min(n,sides),min(rings,bands))
