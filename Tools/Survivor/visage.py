"""Original cel portrait. All distances in centimetres, relative to the eye line."""
from math import sin, cos, sqrt, exp, pi
from mathutils import Vector as V
from portrait import TAU, build, bead, form, strand, palette

# Height, half breadth, front, nape. A smooth chin and an uninterrupted brow
# carry the graphic eyes from front view to profile without a face billboard.
PROFILE=[
    (-10.19,.25,1.09,.48),(-10.02,1.04,1.44,-1.25),(-9.67,1.94,1.75,-3.88),
    (-8.92,3.16,1.83,-6.73),(-7.89,4.52,2.02,-10.36),(-6.73,5.49,2.24,-12.62),
    (-5.08,6.21,2.27,-14.85),(-3.38,6.84,2.24,-16.21),(-1.65,7.17,2.16,-17.06),
    (0.,7.28,2.18,-17.48),(2.36,7.30,2.48,-17.60),(4.10,7.12,2.47,-17.43),
    (6.,6.78,1.83,-16.57),(7.7,6.15,.39,-15.56),(9.,5.21,-.94,-13.44),
    (10.,3.85,-2.58,-11.47),(10.7,2.24,-4.40,-9.47),(11.01,.48,-6.27,-7.46)]
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))


def spl(table,x):
    for i in range(len(table)-1):
        a,b=table[i:i+2]
        if x<=b[0]:
            prev,nxt=table[max(0,i-1)],table[min(len(table)-1,i+2)]
            h=b[0]-a[0]
            t=max(0.,(x-a[0])/h)
            u=1.-t
            return tuple((u*u*(1+2*t)*a[j]+t*t*(1+2*u)*b[j]+t*u*h*(
                          u*(b[j]-prev[j])/(b[0]-prev[0])-t*(nxt[j]-a[j])/(nxt[0]-a[0])))
                         for j in range(1,len(a)))
    return table[-1][1:]


def bell(x):
    return exp(-x*x)


def mix(a,b,t):
    t=min(1.,max(0.,t))
    return tuple(f*(1-t)+g*t for f,g in zip(a,b))


def face_x(y,z,profile=None):
    w,front,back=profile or spl(PROFILE,z)
    u=abs(y)
    across=min(1.,u/w)
    # Flatten the cheek plane, bring the tip of the nose to a small point.
    depth=(front-back)*.5*(1-sqrt(max(0.,1.-across**2.38)))
    tip=.846*bell((z+3.72)/.68)*bell(u/.608)
    bridge=(.42+.42*bell((z+2.63)/1.12))*bell((z+1.97)/2.25)*bell(u/.65)
    cheek=.21*bell((u-3.73)/2.27)*bell((z+2.51)/1.56)
    hollow=-.139*bell((u-3.25)/2.03)*bell((z-.1)/1.32)
    lip=bell(u/1.53)*(.144*bell((z+6.06)/.27)+.16*bell((z+6.65)/.3)-.091*bell((z+7.41)/.29))
    return front-depth+(tip+bridge+cheek+hollow+lip)*(1-across**8)


def sculpt(o):
    points,faces,tones=[],[],[]
    n=112
    levels=99
    for j in range(levels):
        z=-10.19+(11.01+10.19)*j/(levels-1)
        w,f,b=section=spl(PROFILE,z)
        for k in range(n):
            a=TAU*k/n
            # More samples over the bridge than around the back of the skull.
            a-=.58*sin(a)
            y=w*sin(a)
            x=face_x(y,z,section) if cos(a)>=0 else (f+b+(f-b)*cos(a))*.5
            u=abs(y)
            points.append(o+V((x,y,z)))
            blush=.38*bell((u-4.1)/1.83)*bell((z+2.32)/1.1)+.22*bell(u/.9)*bell((z+3.89)/.63)
            tint=mix((.94,.676,.55),(.96,.382,.328),blush)
            tint=mix(tint,(.708,.312,.26),.46*bell((u-3.34)/2.0)*bell((z-.84)/.78))
            tint=mix(tint,(.97,.416,.351),.63*bell(u/1.96)*bell((z+6.25)/.56))
            tint=mix(tint,(.50,.26,.24),.66*min(1,max(0,(.68-x)*.49)))
            tones.append(tint)
            if j:
                v=(j-1)*n+k
                vn=(j-1)*n+(k+1)%n
                faces.append((v,vn,vn+n,v+n))
    faces.extend([tuple(range(n-1,-1,-1)),tuple(range(len(points)-n,len(points)))])
    build('Pearl complexion','Skin',points,faces,'head',tones)
    return points,faces


def strip(name,mat,n,m,point):
    verts,quads,tints=[],[],[]
    for i in range(n+1):
        for j in range(m+1):
            p,tint=point(i/n,j/m)
            verts.append(p)
            if tint is not None:
                tints.append(tint)
            if i*j:
                k=i*(m+1)+j
                quads.append((k-m-2,k-1,k,k-m-1))
    return build(name,mat,verts,quads,'head',tints or None)


def eyes(o,s):
    def edge(t):
        u=1.216+4.32*t
        upper=spl([(0,-.37),(.24,.313),(.55,.744),(.80,.74),(1,.438)],t)[0]
        lower=spl([(0,-.404),(.24,-.863),(.55,-.955),(.8,-.592),(1,.413)],t)[0]
        return u,upper,lower

    def lens(u,z,h=0.):
        t=(u-1.216)/4.32
        _,top,bot=edge(t)
        v=(z-bot)/(top-bot)
        bulge=.30*max(0,sin(pi*t)*sin(pi*v))
        return o+V((face_x(u,z)+.048+bulge+h,s*u,z))

    def sclera(t,v):
        u,top,bot=edge(t)
        z=bot+(top-bot)*v
        shade=.84*v**3+.19*(2*t-1)**4
        return lens(u,z),mix((1.,.956,.922),(.37,.35,.526),shade)
    strip('Eye white','Eye',34,12,sclera)
    # Both iris and pupil terminate at the lids. No globe protrudes in profile.
    cx,cz=3.09,.061
    def inset(u0,z0,rx,rz,h,paint,tag,n=35,m=18):
        def point(t,v):
            a=-.999+t*1.998
            u=u0+rx*a
            _,top,bot=edge((u-1.216)/4.32)
            reach=rz*sqrt(max(0,1-a*a))
            hi,lo=min(z0+reach,top),max(z0-reach,bot)
            z=lo+v*(hi-lo)
            return lens(u,z,h),paint(a,(z-z0)/rz)
        strip(tag,'Iris',n,m,point)

    def jewel(a,b):
        r=sqrt(a*a+b*b)
        jade=mix((.022,.07,.15),(.015,.605,.619),-.86*b+.27)
        jade=mix(jade,(.44,1,.81),bell((r-.758)/.16)*max(0,-b)*.92)
        jade=mix(jade,(.983,.76,.258),bell((r-.51)/.118)*max(0.,-b+.09))
        return mix(jade,(.009,.015,.045),(r-.836)*9)
    inset(cx,cz,1.046,1.132,.025,jewel,'Lagoon iris',46,24)
    inset(cx,cz+.071,.433,.621,.05,lambda a,b:(.008,.014,.045),'Pupil',18,12)
    for du,dz,r in [(-.338,.255,.153),(-.531,.084,.049),(.39,-.45,.068),(.53,-.39,.036)]:
        inset(cx+du*s,cz+dz,r,r*.81,.079,lambda a,b:(1.,1.,1.),'Skylight',9,6)

    def pen(title,mat,path,size,n=27,depth=.077):
        def draw(t,v):
            u,z,width=spl(path,t)
            dz=size*width*(v-.5)
            return o+V((face_x(u,z+dz)+depth,s*u,z+dz)),None
        strip(title,mat,n,2,draw)

    pen('Eyelid crease','Crease',[(0,1.59,.42,.06),(.35,2.75,1.109,.76),
        (.63,3.84,1.366,.94),(1,5.01,1.019,.02)],.055)
    def lash(t,v):
        u,z,_=edge(t)
        w=.026+.211*sin(pi*t*.86)+.076*t
        dz=(v-.32)*w
        return lens(u,z+dz,.094),None
    strip('Swept lash','Ink',38,3,lash)
    pen('Outer lash','Ink',[(0,4.79,.735,.55),(.53,5.4,.595,1.05),(1,5.953,.911,.021)],.317,15,.133)
    pen('Lash tip','Kohl',[(0,5.16,.785,.22),(.45,5.436,.796,.64),(1,5.64,1.024,.02)],.185,10,.165)
    def liner(t,v):
        u,_,z=edge(.08+t*.92)
        dz=(v-.46)*(.106*t**1.42+.018)
        return lens(u,z+dz,.061),None
    strip('Lower rim','Kohl',27,1,liner)
    pen('Lower shadow','Scar',[(0,1.84,-1.09,.04),(.58,3.27,-1.31,1),(1,4.64,-.98,.02)],.126)
    pen('Brow','Brow',[(0,1.228,1.656,.21),(.155,1.806,1.765,1.02),
          (.656,4.13,2.296,.81),(.79,4.77,2.306,.59),(1,5.756,1.955,.02)],.269,28,.061)
    pen('Brow silver','Flick',[(0,1.41,1.785,.03),(.33,2.42,2.057,.78),(1,4.721,2.404,.01)],.056,18,.072)
    if s==-1:
        u=4.68
        bead('Beauty mark','Kohl',o+V((face_x(u,-1.565)+.035,s*u,-1.565)),(.041,.075,.068),steps=8,lat=5)


def expression(o):
    def path(name,mat,notes,n,thickness,d):
        def point(t,v):
            y,z,w=spl(notes,t)
            z+=w*(v-.5)*thickness
            return o+V((face_x(y,z)+d,y,z)),None
        strip(name,mat,n,3,point)
    path('Upper lip','Lid',[(0,-1.927,-6.09,.12),(.107,-1.55,-6.196,1.23),
         (.43,-.34,-6.296,.71),(.58,.21,-6.30,.58),(.8,1.025,-6.227,.94),(1,1.908,-5.99,.07)],43,.108,.037)
    path('Lower lip','Scar',[(0,-1.32,-6.42,.025),(.51,-.17,-6.619,.99),(1,1.15,-6.432,.012)],28,.124,.045)
    path('Lower lip sheen','Eye',[(0,-.57,-6.596,.025),(.64,-.13,-6.631,.87),(1,.31,-6.57,.025)],14,.071,.064)
    for s in (-1,1):
        path('Nostril','Crease',[(0,s*.19,-4.098,.02),(.54,s*.395,-4.083,.98),
            (1,s*.588,-4.001,.03)],11,.077,.029)


def fittings(o,bones):
    # The neck follows the driver's clavicle blend at its base.
    rows=[]
    for z,dx,w,d in [(146.,-.65,5.35,5.82),(150.,-1.44,5.06,5.25),
            (154.,-1.32,4.57,4.76),(158.,-1.03,4.08,4.33),(163.,-.25,4.62,4.96)]:
        rows.append([V((dx+d*cos(a),w*sin(a),z)) for a in [TAU*k/32 for k in range(32)]])
    neck=form('Neck','Skin',rows,'neck_01')
    del neck['joint']
    colour=neck.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
    for d,v in zip(colour.data,neck.data.vertices):
        d.color=(*mix((.863,.535,.417),(.562,.273,.217),(v.co.z-150)/8),1.)
    for s in (-1,1):
        e=o+V((-6.36,s*7.25,-1.72))
        def local(x,y,z):
            return e+V((x,s*y,z))
        bead('Auricle','Blush',e,(1.13,1.041,2.39),steps=24,lat=12)
        bead('Ear shell','Petal',local(.66,.51,.17),(.51,.597,1.56),steps=16)
        arc=[]
        for i in range(24):
            a=TAU*i/24
            c=local(.946-.38*cos(a),.46+.88*cos(a)+.21*sin(a),1.99*sin(a))
            arc.append([c+V((.195*cos(b),.225*s*cos(a)*sin(b),.201*sin(a)*sin(b))) for b in [TAU*j/8 for j in range(8)]])
        form('Helix','Blush',arc,loop=True)
        bead('Stud','DawnGold',local(1.01,.44,-1.61),(.306,.332,.38),steps=9)
        bead('Opal','Tourmaline',local(1.22,.501,-1.61),(.159,.221,.24),steps=9)
        if s==1:
            continue
        def drop(x,y,z,r,h,m):
            rings=[]
            for t,k in [(.95,.077),(.27,1),(-.11,.83),(-1.,.041)]:
                rings.append([local(x+r*k*cos(a),y+r*k*sin(a),z+h*t) for a in [i*TAU/6 for i in range(6)]])
            gem=form('Pendulum',m,rings)
            for f in gem.data.polygons:
                f.use_smooth=False
        drop(.92,.57,-2.83,.267,1.29,'MoonGold')
        drop(.92,.57,-4.79,.459,1.562,'Tourmaline')
        drop(.92,.57,-3.679,.471,.623,'DawnGold')
        drop(.92,.57,-6.52,.155,.665,'MoonGold')


def meridian(bones):
    from hair import crop
    from respirator import respirator
    import bpy
    palette.update(Blush='f6c0a2',Petal='cc796f')
    o=bones['head']+V((6.6,0,4.68))
    points,patch=sculpt(o)
    for sign in (-1,1):
        eyes(o,sign)
    expression(o)
    fittings(o,bones)
    crop(o,points,patch)
    # All removable pieces share one section, including the straps.
    before=set(bpy.context.scene.objects)
    respirator(o+V((.44,0,-.34)))
    for piece in set(bpy.context.scene.objects)-before:
        piece['visor']=True
