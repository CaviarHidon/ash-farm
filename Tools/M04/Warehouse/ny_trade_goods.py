"""Removable detail pass for the first fifteen new workshops, in bay metres."""
from math import cos, hypot, sin, tau

from ny_room_detail import _ledge, _rim, _vessel, _wire


def _stroke(p, mat, x, y, z, dx, dz, width):
    """Paint a narrow stroke on a surface facing the aisle."""
    t = width*.5/hypot(dx,dz)
    p.mesh(mat, [(x+dx*i+dz*k*t,y,z+dz*i-dx*k*t)
                 for i,k in ((0,1),(1,1),(1,-1),(0,-1))], [(0,1,2,3)])


def _disc(p, mat, x, y, z, r):
    p.mesh(mat, [(x+r*cos(i*tau/10),y+r*sin(i*tau/10),z) for i in range(10)],
           [tuple(range(10))])


def _band(p, mat, x, y, z, r, width):
    # Reuse the ten facets of the drum, only covering the visible arc.
    pts = [(x+r*cos(i*tau/10),y+r*sin(i*tau/10),z+d)
           for i in range(5,11) for d in (0,width)]
    p.mesh(mat,pts,[(i,i+2,i+3,i+1) for i in range(0,10,2)])


def _gauge(p,x,y,z,r,angle):
    _rim(p,"steel",x,y,z,r*1.23,r*.93,.021,8)
    _stroke(p,"oxblood",x,y-.026,z,r*.79*cos(angle),r*.79*sin(angle),.016)
    for i in range(5):
        a = .91*(i-2)
        _stroke(p,"ink",x+r*.68*sin(a),y-.023,z+r*.68*cos(a),
                r*.2*sin(a),r*.2*cos(a),.012)


def _bakery(p):
    for i,base in enumerate((.44,1.25)):
        _ledge(p,"dark",0,-1.421,base+.026,2.19,.342,.026)
        p.panel("zinc",0,-1.772,base+.033,2.16,.052)
        for x in (-.72,0,.72):
            # Rounded shoulder and three scored cuts on each long loaf.
            z = base+.026
            verts = [(x+k*w,-1.595+a*depth,z+h)
                     for w,depth,h in ((.32,.124,0),(.324,.128,.092),(.253,.082,.178))
                     for k,a in ((-1,-1),(1,-1),(1,1),(-1,1))]
            faces = [(j,j+1,j+5,j+4) for j in (0,1,4,5)]
            faces += [(3,0,4,7),(7,4,8,11),(8,9,10,11)]
            p.mesh("ochre" if i or x else "wood",verts,faces)
            for t in (-.14,0,.14):
                p.mesh("canvas",[(x+t+dx,-1.595+dy,z+.183) for dx,dy in
                                 ((-.046,-.076),(.01,-.042),(.046,.076),(-.011,.042))],
                       [(0,1,2,3)])
    for x in (-.94,.94):
        p.dial("steel",x,-1.434,1.114,.082)
        p.panel("paper",x,-1.441,1.114,.033,.104)
    for i in range(7):
        p.panel("ink",-.45+i*.15,-1.429,1.105,.095,.035)


def _coffee(p):
    for i,x in enumerate((-.65,.05)):
        _gauge(p,x,-.8,1.6,.092,1.87-i)
        _disc(p,"enamel",x,-.9,.931,.155)
        _disc(p,"soot",x,-.9,1.124,.088)
        _rim(p,"ceramic",x+.109,-.906,1.026,.067,.045,.013,8)
        _ledge(p,"steel",x,-.813,1.334,.051,.126,.092)
    for h in (1.09,1.71):
        _band(p,"dark",.89,-.47,h,.266,.043)
    _vessel(p,-1.248,-.528,.92,.123,.363,"olive")
    _ledge(p,"brass",.89,-.719,1.35,.082,.236,.078)


def _mill(p):
    # Open intake chute above the shaft, fed through the timber box.
    for x in (-.438,.438):
        p.panel("steel",x,-1.611,2.172,.1,.414)
        for z in (2.062,2.293):
            p.dial("brass",x,-1.62,z,.022)
    p.panel("ink",0,-1.618,2.171,.58,.167)
    for i in range(5):
        p.panel("zinc",0,-1.631,2.106+.031*i,.55,.012)
    vertices = [(a*w,-1+b*w,z) for w,z in ((.19,1.731),(.554,1.962))
                for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    p.mesh("rust",vertices,[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
    for h,r in ((.735,.889),(.941,.92),(1.099,.92)):
        _band(p,"steel",0,-1,h,r,.06)
    for i in range(14):
        t=i*tau/14
        p.mesh("gravel",[(r*cos(t+s),-1+r*sin(t+s),1.198)
                         for r,s in ((.253,.09),(.839,.24),(.839,.29),(.253,.15))],
               [(0,1,2,3)])
    _ledge(p,"steel",1.34,-1.245,1.7,.135,.234,.158)
    p.beam("rust",(1.34,-1.36,1.684),(1.34,-1.36,1.965),.086)


def _preserves(p):
    for i,x in enumerate((-.96,0,.96)):
        _ledge(p,"steel",x,-.445,1.877,.285,.109,.069)
        _band(p,"brass",x,-.5,.987,.397,.039)
        _band(p,"grease",x,-.5,1.641,.397,.037)
        for j in range(i+1):
            p.panel("ink",x+.083*(j-i/2),-.91,1.397,.046,.117)
        _vessel(p,x-.224,-.973,.92,.097,.256,("patina","olive","oxblood")[i])


def _ice(p):
    for i,x in enumerate((-.94,0,.94)):
        p.panel("ink",x,-.97,.572,.707,.35)
        for j in range(5):
            p.panel("face_zinc",x,-.982,.437+.067*j,.675,.027)
        p.panel("dark",x,-.976,1.76,.514,.261)
        for k in range(i+1):
            p.panel("paper",x+.108*(k-i/2),-.99,1.76,.043,.147)
        for z in (.855,1.658):
            _ledge(p,"steel",x-.397,-.944,z,.153,.098,.123)
        # Frost runs down unevenly below the door seals.
        for j in range(6):
            u=x-.345+j*.137
            p.mesh("ceramic",[(u-.071,-.98,2.078),(u+.013,-.996,1.96+.07*sin(j*3+i)),
                              (u+.071,-.98,2.078)],[(0,1,2)])
        for z in (.967,1.508):
            _ledge(p,"brass",x+.29,-.954,z,.088,.084,.046)


def _tailor(p):
    for x,z in ((.34,1.68),(-.14,1.68),(.82,.92),(1.105,.92)):
        p.d.tube("oxblood" if x>0 else "painted",p.at(x,-.514,z),
                 p.at(x,-.514,z+.236),.091,8)
        _disc(p,"paper",x,-.514,z+.239,.114)
    _wire(p,"canvas",[(-.14,-.61,1.883),(-.298,-.748,1.647),(-.528,-.742,1.49),
                      (-.52,-.533,.953)],.009)
    _rim(p,"grease",.34,-.824,1.34,.165,.118,.035,8)
    _ledge(p,"zinc",-.52,-.426,.962,.112,.236,.032)
    for j in range(9):
        p.mat("paper",-.899+j*.058,-.966,.939,.012,.058 if j%2 else .094)


def _cobbler(p):
    # Rounded toe caps and laminated soles follow the 16 degree lasts.
    for row,z in enumerate((.2,.76,1.32)):
        for i in range(5):
            x=.51*(i-2)
            pts=[(x+.961*u+.276*v,-.57-.276*u+.961*v,z+h)
                 for v,h,w in ((-.396,.019,.094),(-.366,.153,.12),(-.182,.193,.124))
                 for u in (-w,w)]
            p.mesh("grease" if (i+row)%2 else "rust",pts,
                   [(0,1,3,2),(2,3,5,4),(0,2,4),(1,5,3)])
            p.mesh("rubber",pts[:2]+[(a,b,c-.048) for a,b,c in pts[:2]],[(2,3,1,0)])
            if row==1:
                for k in (0,1):
                    _stroke(p,"paper",x-.129,-.823,z+.198+k*.043,.146,.016,.016)
        _ledge(p,"wood",0,-.48,z,2.69,.473,.047)
        for x in (-.76,.76):
            p.panel("old_paint",x,-.96,z-.024,.22,.037)


def _barber(p):
    _ledge(p,"wood",0,-.044,.968,2.276,.497,.1)
    for i,x in enumerate((-.897,-.65,.808)):
        _vessel(p,x,-.293,.968,.106,.271+.064*i,("patina","ceramic","olive")[i])
    for x in (-.238,.238):
        p.beam("steel",(x,-2.036,1.269),(x,-2.1,1.627),.044)
    p.box("rubber",0,-2.078,1.577,.663,.207,.19)
    for i in range(3):
        x = (i-1)*.19
        for j in range(2):
            p.dial("brass",x,-2.063-.038*j,.976+.23*j,.033)
    p.panel("dark",0,-2.207,1.575,.546,.058)


def _clocks(p):
    for x in (-1.02,0,1.02):
        _rim(p,"brass",x,-.448,1.77,.394,.345,.025,12)
        for j in range(12):
            a=j*tau/12
            r=.269 if j%3==0 else .303
            _stroke(p,"ink",x+r*sin(a),-.448,1.77+r*cos(a),
                    (.332-r)*sin(a),(.332-r)*cos(a),.027 if j%3==0 else .014)
        p.dial("brass",x,-.481,1.77,.038)
        for k in (-.23,.23):
            p.panel("rust",x+k,-.452,.858,.021,.816)
            p.panel("brass",x+k,-.463,.558,.068,.249)


def _optics(p):
    for i in range(4):
        x=.69*(i-1.5)
        _ledge(p,"face_wood",x,-.32,.986,.531,.409,.066)
        for s in (-1,1):
            u=x+s*.132
            _stroke(p,"face_zinc",u-.075,-.074,1.583,.104,.12,.017)
            _rim(p,"dark",u,-.66,1.107,.113,.09,.026,8)
            p.panel("brass",u,-.672,1,.058,.032)
        p.panel("brass",x,-.676,1.116,.085,.028)
    _ledge(p,"grease",0,-.097,2.08,2.865,.208,.068)
    for i in range(5):
        p.panel("ink",0,-.124,2.439-i*.071,.862-i*.114,.05)


def _cycles(p):
    for x in (-.79,.79):
        p.dial("grease",x,-.487,1,.409)
        for i in range(16):
            a=i*tau/16
            _stroke(p,"zinc",x,-.495,1,.433*cos(a),.433*sin(a),.009)
        p.dial("brass",x,-.561,1,.047)
    _rim(p,"steel",0,-.617,.87,.175,.121,.023,12)
    _stroke(p,"dark",-.79,-.577,1.037,.79,-.003,.02)
    _stroke(p,"dark",-.79,-.577,.966,.78,-.257,.02)
    p.beam("brass",(-.113,-.649,.714),(.113,-.649,1.026),.037)
    for side in (-1,1):
        p.box("rubber",.113*side,-.656,.87+.156*side,.172,.118,.053)
    p.beam("steel",(.51,-.28,1.976),(.51,-.732,1.976),.054)
    p.box("rubber",.51,-.726,1.976,.095,.239,.084)


def _tires(p):
    for i in range(2):
        x=i*1.29-.65
        for j in range(3+i):
            z=j*.39
            _band(p,"ink",x,-.76,z+.117,.626,.067)
            for k in range(5):
                def tread(t,h):
                    u,v=(5+k)*tau/10,(6+k)*tau/10
                    return (x+.632*((1-t)*cos(u)+t*cos(v)),
                            -.76+.632*((1-t)*sin(u)+t*sin(v)),z+h)
                p.mesh("grease", [tread(t,h) for t,h in
                                  ((.206,.045),(.366,.045),(.788,.317),(.628,.317))],
                       [(0,1,2,3)])
        _disc(p,"ink",x,-.76,.39*(i+3)-.014,.41)
        _disc(p,"grease",x,-.76,.39*(i+3)-.009,.29)
        p.panel("old_paint",x,-1.363,.631,.224,.084)


def _batteries(p):
    for row in range(2):
        z=.94*row
        for i in range(4):
            x=.74*(i-1.5)
            _ledge(p,"dark",x+.18,-.423,z+.94,.117,.127,.14)
            p.panel("ink",x-.074,-.821,z+.47,.083,.024)
            p.panel("ink",x-.074,-.826,z+.47,.024,.082)
            p.panel("ink",x+.074,-.821,z+.47,.083,.024)
            p.panel("steel",x,-.818,z+.719,.635,.066)
            if row and i<3:
                _wire(p,"rubber",[(x+.18,-.49,1.856),(x+.196,-.55,2.013),
                                  (x+.36,-.597,2.068),(x+.55,-.545,2.019),
                                  (x+.56,-.49,1.858)],.042)
    _ledge(p,"rust",0,-.04,2.291,3.11,.55,.076)


def _welding(p):
    for s in (-1,1):
        x=s*.39
        _gauge(p,x,-.68,1.8,.113,1.32+.84*s)
        for h in (.118,1.189,1.46):
            _band(p,"steel",x,-.56,h,.335,.051)
        p.panel("paper",x,-.893,.883,.249,.322)
        for i in range(3):
            p.panel("oxblood" if i==0 else "ink",x,-.906,.951-i*.066,.197,.041)
        _wire(p,"rubber",[(s*1.053,-1.4,.242),(s*1.14,-1.463,.023),
                          (s*.803,-1.568,.021),(s*.656,-1.3,.025),(s*.417,-1.255,.125)],.047)
    p.beam("steel",(-.884,-.9,1.214),(.884,-.9,1.214),.041)
    for s in (-1,1):
        p.beam("rust",(s*.882,-.91,1.214),(s*.882,-.02,1.214),.048)


def _tools(p):
    for z in (.696,1.481,2.028):
        _ledge(p,"rust",0,-.269,z,2.782,.031,.062)
    for i in range(7):
        x=.37*(i-3)
        _ledge(p,"steel",x,-.261,1.582+.055*(i%3),.152,.157,.046)
        p.panel("grease",x,-.425,1.647+.055*(i%3),.061,.143)
        p.panel("oxblood" if i%2 else "painted",x,-.374,1.08-.055*(i%3),.063,.174)
        p.panel("paper",x,-.298,.818,.248,.112)
        for j in range(i%3+1):
            p.panel("ink",x-.067+.067*j,-.305,.818,.023,.068)
        for z in (.834,1.183,1.594,1.916):
            p.panel("ink",x-.161,-.285,z,.029,.029)


_GOODS = (_bakery, _coffee, _mill, _preserves, _ice, _tailor, _cobbler, _barber,
          _clocks, _optics, _cycles, _tires, _batteries, _welding, _tools)


def dress(style,p,q):
    """Work on the entry-facing bay. Keep the cross aisle and cot untouched."""
    _GOODS[style-10](p)
