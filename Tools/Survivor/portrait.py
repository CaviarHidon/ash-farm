"""The surveyor. Coordinates in centimetres, X forward, Y to wearer's right."""
from math import sin, cos, pi

import bpy
from mathutils import Vector as V
from mathutils.geometry import interpolate_bezier

TAU = 2*pi
palette = dict(Jacket='1c3454',Pants='1d223c',Leather='433449',Rubber='212234',
               Strap='37344b',Canvas='85a59e',Steel='bacdd3',Brass='d7a057',Orange='e89942',
               Scarf='165862',ScarfHem='e8b565',Skin='ffffff',Hair='9daec2',Flick='596576',
               Brow='343443',Eye='ffffff',Iris='ffffff',Glove='252944',Wax='242338',
               Crease='a35c5c',Scar='f4b89d',Lid='743e4b',Shell='283350',Carbon='151525',
               Gunmetal='5e6889',Ivory='fff1d2',Patina='cea464',Signal='3fccbf',
               Mantle='288782',Ink='261f32',Kohl='402a3a',TealGem='36ded2',
               DawnGold='d79d5a',MoonGold='ffe29a',Tourmaline='18b7c7')


def build(name, material, vertices, polygons, joint, colours=None):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],polygons)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj['joint']=joint
    mesh.materials.append(bpy.data.materials.get(material) or bpy.data.materials.new(material))
    for f in mesh.polygons:
        f.use_smooth=True
    if colours is not None:
        tint=mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
        for c,d in zip(colours,tint.data):
            d.color=(*c,1)
    return obj


def form(name,m,rows,joint='head',loop=False):
    n=len(rows[0])
    faces=[]
    for i in range(len(rows) if loop else len(rows)-1):
        j=(i+1)%len(rows)
        for s in range(n):
            t=(s+1)%n
            faces.append((i*n+s,i*n+t,j*n+t,j*n+s))
    if not loop:
        faces.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))])
    return build(name,m,[p for row in rows for p in row],faces,joint)


def bead(name,m,centre,r,joint='head',steps=12,lat=8):
    rows=[]
    for k in range(lat):
        b=pi*((k+.08)/(lat-.84)-.5)
        rows.append([V(centre)+V((r[0]*cos(a)*cos(b),r[1]*sin(a)*cos(b),r[2]*sin(b)))
                     for a in [TAU*i/steps for i in range(steps)]])
    return form(name,m,rows,joint)


def strand(name,m,points,width,depth,normal=(0,0,1),joint='head',steps=7,sides=6):
    path=interpolate_bezier(*[V(p) for p in points],steps)
    rows=[]
    for i,p in enumerate(path):
        tangent=(path[min(i+1,steps-1)]-path[max(0,i-1)]).normalized()
        side=tangent.cross(V(normal)).normalized()
        up=side.cross(tangent)
        q=i/(steps-1)
        size=(.31+.69*sin(pi*(.23+q*.77)))*(1-.94*q**4)
        rows.append([p+size*(width*side*cos(a)+depth*up*sin(a)) for a in [TAU*k/sides for k in range(sides)]])
    return form(name,m,rows,joint)


def portrait(assets,bones):
    from visage import meridian
    meridian(bones)


def gloves(bones):
    for side in ('_r','_l'):
        joint='hand'+side
        hand=bones[joint]
        knuckles=[bones[n+'_01'+side] for n in ('index','middle','ring','pinky')]
        mid=sum(knuckles,V((0,0,0)))/4
        u=(knuckles[-1]-knuckles[0]).normalized()
        n=u.cross((mid-hand).normalized()).normalized()
        rows=[]
        for t,w,h in [(-.36,3.23,2.3),(.19,4,2.58),(.75,4.8,2.16),(1,4.45,1.93),(1.14,3.93,1.4)]:
            rows.append([hand+(mid-hand)*t+u*w*cos(a)+n*h*sin(a) for a in [TAU*i/14 for i in range(14)]])
        form('Gauntlet','Wax',rows,joint)
        for digit,radius in zip(('index','middle','ring','pinky','thumb'),(1.13,1.2,1.11,.97,1.43)):
            names=[digit+'_0'+str(i)+side for i in (1,2,3)]
            p=[bones[k] for k in names]
            p.append(p[-1]+(p[-1]-p[-2])*.91)
            for i,b in enumerate(names):
                a=p[i]
                d=p[i+1]-a
                strand('Glove','Glove' if i!=2 else 'Wax',[a-d*.58,a+d*.14,a+d*.77,a+d*1.16],
                       radius,radius,u,b,6,8)
                bead('Knuckle','Glove',a,(radius,)*3,b,8,5)
                if i==2:
                    bead('Finger pad','Wax',a+d*.94,(radius*.82,)*3,b,8,6)
