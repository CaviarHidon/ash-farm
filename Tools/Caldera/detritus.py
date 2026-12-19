"""Contact geometry for the Caldera crescent. Local metres, basin export in cm."""
from math import atan2, ceil, cos, hypot, pi, sin, tau
from random import Random

import build_overgrowth as growth
import rim
from station_geometry import Station
from warden import sweep

STONE = ("basalt", "ceramic", "rust", "dark")
FLESH = ("eclipse", "jade", "oxblood", "bone")


class ContactPass(growth.Colony):
    """Replay just the skeleton of the parasite with its original random stream."""
    def prism(self, group, mat, verts, faces):
        pass

    def stem(self, mat, path, widths, sides=6, axis=(1,0,0)):
        # Include a half-buried buttress only once. Petals never generate beds.
        if mat in growth.LIGHT:
            return
        for (x,y,z),width in zip(path,widths):
            if isinstance(width,tuple) or width<.13 or z>self.z(x,y)+.1:
                continue
            if all(hypot(x-u,y-v)>.7 for u,v in self.contacts):
                self.contacts.append((x,y))


class Detail(rim.Block):
    def prism(self, group, mat, verts, faces):
        self.name="RimFootings" if mat in STONE else "RimHyphae"
        if mat not in STONE+FLESH:
            raise ValueError(mat)
        # Preserve a 3 m aisle in each house and a 4 m clear band under
        # each bay. The parent class checks both hall paths and wildlife.
        if self.aisle is not None:
            x0,x1=self.aisle
            if min(p[0] for p in verts)<x1 and max(p[0] for p in verts)>x0:
                raise ValueError(("Aisle",self.e,self.n,mat))
        super().prism(group,mat,verts,faces)

    def ring_pair(self,mat,bottom,top):
        n=len(top)
        self.prism("",mat,bottom+top,
                    [tuple(reversed(range(n))),tuple(range(n,n*2))]+
                    [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])

    def stalk(self,m,pts,widths,sides=5):
        sweep(self,"",m,pts,widths,sides)


def stone_fan(s,x,y,r,count):
    """Fresh, angular fragments at a spalled corner, grading into dark gravel."""
    for i in range(count):
        t=(i+.3)/count
        a=i*2.4+s.r.uniform(-.39,.39)
        u,v=x+r*t*cos(a),y+r*t*sin(a)
        size=r*(.32-.24*t)*s.r.uniform(.53,1)
        bottom=[]
        top=[]
        n=5 if i<count/3 else 4
        for k in range(n):
            b=a+k*tau/n
            w=size*s.r.uniform(.76,1.16)
            dx,dy=w*cos(b),w*.66*sin(b)
            z=s.z(u+dx,v+dy)
            bottom.append((u+dx,v+dy,z-size*.52))
            dx,dy=.79*dx,.81*dy
            top.append((u+dx,v+dy,s.z(u+dx,v+dy)+size*(.35+.29*sin(b+.8))))
        s.ring_pair("ceramic" if i%3==0 else "basalt",bottom,top)


def spall(s,x,y,angle,h,scale=1):
    # A torn stone skin exposes the dark joint and two bent reinforcement
    # bars. The broken faces are recessed into the parent structure.
    def p(u,v,z):
        return (x+scale*(u*sin(angle)+v*cos(angle)),y+scale*(-u*cos(angle)+v*sin(angle)),z)
    outline=[(-.82,-.49),(.73,-.49),(.89,.21),(.34,.54),(-.61,.4),(-.86,.09)]
    z=s.z(x,y)
    s.ring_pair("basalt",[p(u,v,z-.94) for u,v in outline],
                [p(.92*u,.95*v,z+h+scale*.26*sin(8*u+2*v)) for u,v in outline])
    for i in range(3):
        offset=(i-1)*.52
        level=z+h+scale*(.24-.37*i)
        edge=[p(offset+.313*u,.23+v*.68,level+scale*(.07+.23*u)) for u,v in outline]
        s.ring_pair("ceramic",[p(offset+.35*u,.21+v*.67,level-scale*.73) for u,v in outline],edge)
    for i in (-1,1):
        a=s.r.uniform(-.26,.26)
        s.stalk("rust",[p(i*.18,.04,z+h+f*scale) if f<.4 else p(i*.27+a,.17,z+h+f*scale)
                        for f in (-.45,.34,.76-.13*i)],[.049,.04,.023])


def leads(s,x,y,z,top,direction=1):
    """Cables escape a broken saddle, hanging in offset bights against a pier."""
    top=max(z+1.84,top)
    s.box("rust",x,y+.04,top,.69,.52,.19,.025)
    s.box("dark",x,y-.178,top-.11,.41,.18,.17)
    for i in (0,1):
        dx=(i-.5)*.26
        k=(1-.24*i)*direction
        t=s.r.uniform(-.13,.13)
        path=[(x+dx,y-.21,top-.09),(x+dx,y-.34,top-.5),
              (x+dx-.21*k,y-.47,z+1.31),(x+dx-.08*k,y-.58,z+.62+t),
              (x+dx+.26*k,y-.59,z+.45+t),(x+dx+.54*k,y-.49,z+.61+t),
              (x+dx+.58*k,y-.34,z+1.24),(x+dx+.35*k,y+.36,z+1.56)]
        s.stalk("dark" if not i else "rust",path,[.042 if not i else .03]*len(path))
    s.box("rust",x+direction*.36,y+.02,z+1.5,.49,.51,.12)
    for side in (-1,1):
        s.pipe("dark",(x+side*.28,y-.3,top),(x+side*.28,y-.19,top),.057,6)


def thread(s,x,y,a,length,r,material,branch=False):
    """Shallow, tapering ridge draped over the same terrain triangles as Main.
    Each side is sampled individually and returns beneath the sand at its tip.
    """
    steps=max(3,ceil(length/.31))
    phase=s.r.uniform(0,tau)
    def at(t):
        offset=length*(.074*sin(5*t+phase)+.028*sin(10*t-phase))*t
        return (x+length*t*cos(a)-offset*sin(a),y+length*t*sin(a)+offset*cos(a))
    verts=[]
    faces=[]
    for i in range(steps+1):
        t=i/steps
        u,v=at(t)
        w=r*(1-.93*t)*(.94+.13*cos(i*2.1))
        for j in (-1,0,1):
            e,n=u-w*j*sin(a),v+w*j*cos(a)
            lift=.65*w if j==0 and i<steps else -.023
            verts.append((e,n,s.z(e,n)+lift))
        if i:
            for j in (0,1):
                k=3*(i-1)+j
                faces.append((k,k+3,k+4,k+1))
    s.prism("",material,verts,faces)
    if branch:
        for side,cut in ((-1,.31),(1,.54)):
            thread(s,*at(cut),a+side*s.r.uniform(.44,1.01),
                   length*s.r.uniform(.31,.59),r*.41,"jade")


def pore(s,x,y,r,ripe):
    z=s.z(x,y)
    a=s.r.uniform(0,tau)
    dx,dy=.45*r*cos(a),.45*r*sin(a)
    s.stalk("jade",[(x,y,z-r*.57),(x+dx*.4,y+dy*.4,z+r*.83),
                    (x+dx,y+dy,z+r*1.52)],[r*.76,r,r*.65],5)
    s.stalk("oxblood" if ripe else "bone",[(x+dx,y+dy,z+r*1.49),
            (x+dx,y+dy,z+r*1.78),(x+dx*1.2,y+dy*1.2,z+r*1.94)],
            [r*.67,r*.8,r*.38],5)


def bed(s,x,y,angle,r,arms=4):
    """A low lobed mantle divides into buried capillaries and small spore cups."""
    start=[]
    lip=[]
    for j in range(9):
        a=angle+j*tau/9
        w=r*s.r.uniform(.71,1.16)
        e,n=x+w*cos(a),y+w*sin(a)
        start.append((e,n,s.z(e,n)-r*.42))
        e,n=x+.56*w*cos(a),y+.56*w*sin(a)
        lip.append((e,n,s.z(e,n)+r*(.31+.11*cos(a*3))))
    s.ring_pair("eclipse",start,lip)
    for i in range(arms):
        a=angle+(i/(arms-1)-.5)*1.86+s.r.uniform(-.11,.11)
        thread(s,x,y,a,r*s.r.uniform(2.7,4.34),r*s.r.uniform(.16,.32),
               "jade" if i%3==1 else "eclipse",i%2==0)
        if i%2==0:
            for j in range(2 if i==0 else 1):
                w=r*(.61+j*.31)
                pore(s,x+w*cos(a),y+w*sin(a),r*s.r.uniform(.1,.18),i%3==0)


def wall_roots(s,x,y,z,height,dx):
    # Descending tendrils branch off an existing structural stem or pier.
    for i in range(3):
        side=(i-1)*.31
        path=[(x+.14*side,y+.42,z+height),(x+side,y-.14,z+.71*height),
              (x+side*1.4+dx,y-.21,z+.42*height),
              (x+.8*side,y-.37,z+.15*height),(x+side,y-.29,z-.31)]
        s.stalk("jade" if i==1 else "eclipse",path,[.13,.17,.122,.086,.033],6)
        if i:
            a,b,c=path[2]
            s.stalk("bone",[(a,b,c),(a+.16*side,b-.22,c-.04),
                            (a+.39*side,b-.24,c-.29)],[.072,.048,.009])


def house(s,contacts):
    s.aisle=(-1.5,1.5)
    # The infected corner follows the overgrowth generator, even if the
    # house order changes. The opposite jamb keeps its surviving wiring.
    x,y=contacts[0]
    side=1 if x>0 else -1
    bed(s,x+side*.38,y-.36,-pi/2+side*.49,.63)
    wall_roots(s,x,-4.04,s.z(x,-4.04),2.25,.24*side)
    spall(s,-x,-4.07,-pi/2,s.r.uniform(.65,1.16),.91)
    leads(s,-x,-4.2,s.z(-x,-4.2),s.high(4,4)+2.35,side)
    stone_fan(s,-x-side*.19,-4.54,1.25,11)
    stone_fan(s,x+side*.63,2.86,1.08,6)


def hall(s,contacts,western):
    h=s.high(7,8)
    for x,y in contacts:
        side=1 if x>0 else -1
        # Preserve both lamp lines and the separate survey terminal apron.
        bed(s,x,y,-.17 if x>0 else pi+.17,.69,6)
    for side in (-1,1):
        x=5.4*side
        y=-8.34
        z=s.z(x,y)
        wall_roots(s,x,y,z,h-z+1.21,-.17*side)
        stone_fan(s,x,y-.42,1.02,22)
        spall(s,x-.46*side,y+.17,-pi/2,1.18,.84)
        leads(s,x-.52*side,-8.07,z,h+1.61,side)
        # Inner parapet sockets, insulated wire and old chisel scars.
        for v in (-3.5,1.6):
            u=x-.63*side
            spall(s,u,v,pi if side>0 else 0,.67,.75)
            stone_fan(s,u-.43*side,v,.94,13)
            if v<0:
                bed(s,u,v,pi if side>0 else 0,.59,5)
        for i in range(2):
            u=x-.83*side
            pts=[(u,v,h+3.81-1.11*sin((v+7)*pi/7)-.21*i) for v in range(-7,1)]
            s.stalk("rust" if i else "dark",pts,[.043]*len(pts))
        # Half-collapsed dressed stones close the side facing the rock face.
        for i in range(3):
            u=x+side*.67
            v=-1+1.21*i
            spall(s,u,v,0 if side>0 else pi,1.78-i*.44,.84)
            stone_fan(s,u+.62*side,v,.93,10)


def tower(s,contacts,height):
    for x,y in contacts:
        a=atan2(y,x)
        bed(s,x,y,a,1.45,9)
        stone_fan(s,x+.74*cos(a),y+.74*sin(a),1.6,22)
    for j in range(8):
        a=j*tau/8
        x,y=6.79*cos(a),6.79*sin(a)
        spall(s,x,y,a,s.r.uniform(.79,1.86),1.37)
        stone_fan(s,x*1.13,y*1.13,1.63,19)
        if j%2:
            bed(s,x*1.1,y*1.1,a,.98,5)
        if j==6:
            leads(s,x,y,s.z(x,y),s.high(5,5)+height*.13)


def drain(s,contacts,h):
    for j in range(3):
        a=-pi/2+j*.48
        x,y=4.34*cos(a),4.34*sin(a)
        spall(s,x,y,a,1.61-.33*j,.95)
        stone_fan(s,x*1.11,y*1.11,.97,11)
    bed(s,1.58,-4.2,-pi/2,.67)
    leads(s,0,-4.35,s.z(0,-4.35),h-.82)


def arcade(s,contacts,index,sign,h0,h1):
    s.aisle=(rim.PITCH/2-2,rim.PITCH/2+2)
    x,h=(rim.PITCH,h1) if sign>0 else (0,h0)
    y=-2.83
    z=s.z(x,y)
    stone_fan(s,x-.74*sign,y-.39,1.33,11)
    spall(s,x-.42*sign,y,-pi/2,s.r.uniform(.74,1.43))
    if index%2==0:
        leads(s,x,-2.58,z,h-2,-sign)
        stone_fan(s,x+2.7*sign,.14,.91,12)
    else:
        bed(s,x,y-.19,-pi/2,.83,4)
        wall_roots(s,x,y,z,h-3-z,-.16*sign)
    if index in (rim.BREACH,rim.BREACH+1):
        dx=-sign if index==rim.BREACH else sign
        stone_fan(s,x+dx*3.91,-1.14,1.34,18)
        bed(s,x+dx*2.87,-1.05,-pi/2,.82,5)


def build():
    source,plots=growth.anchors()
    s=Station()
    s.survey,s.keepouts,s.passage=source.survey,source.keepouts,source.passage
    s.random=Random(31823)
    s.plots=len(plots)
    handlers={growth.house:house,growth.hall:hall,growth.arcade:arcade,
              growth.drain:drain,growth.tower:tower}
    for fn,xy,angle,args in plots:
        contact=ContactPass(source,"",xy,angle)
        contact.contacts=[]
        fn(contact,*args)
        detail=Detail(s,"",xy,angle)
        detail.aisle=None
        handlers[fn](detail,contact.contacts,*args)
    assert set(s.groups["RimFootings"].slots)==set(STONE)
    assert set(s.groups["RimHyphae"].slots)==set(FLESH)
    return s


if __name__=="__main__":
    for name,g in build().groups.items():
        print(name,sum(len(f)-2 for f in g.faces),"triangles")
