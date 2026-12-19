"""Raised terrain inserts for Caldera, in the basin's local east/north frame.
All patch and detail lengths below use metres. Survey and export boundaries use cm.
"""
from collections import defaultdict
from functools import lru_cache
import json
from math import ceil, cos, floor, hypot, pi, radians, sin, sqrt, tau
from pathlib import Path
from random import Random

import rim
import basin
import expedition
import trails
from station_geometry import Station
from warden import sweep

ROOT=Path(__file__).resolve().parents[2]
STEP=.68
SINK=.39
GRADE=.525
NAMES=("DeltaBanks","PrismRidge","SlagFields")

# East, north, half length and width, flow direction, crest height above grade.
# Keep the middle of each lens open for a walk from one end to the other.
SITES=(
    ((-94,-8,26,13,87,3.8),(-56,-16,20,10,57,2.1),(38,-54,23,14,86,2.8),
     (85,-4,26,13,5,3.5),(-28,62,20,10,83,2.7),(27,55,17,11,45,2.2)),
    ((157,170,23,17,5,5.9),(135,192,17,10,126,4.2),(23,222,39,13,4,4.6),
     (104,97,26,10,45,3.8),(46,145,16,11,54,3.3)),
    ((-69,-151,27,17,21,5.2),(-145,-176,29,12,17,4.1),(-168,-86,22,10,175,3.2),
     (-195,-116,19,10,90,3.6),(-73,-87,23,12,115,3.7),(-107,-164,15,12,16,4.3)),
)


class Ground(trails.Terrain):
    def __init__(self):
        super().__init__()
        folder=ROOT/"ArtSource/Caldera/Trails"
        self.loops=json.loads((folder/"patrols.json").read_text(encoding="utf-8"))["routes"]
        markers=json.loads((folder/"trails.json").read_text(encoding="utf-8"))["markers"]
        for e,n,z in markers.values():
            self.mark(e,n,225,225,20000)
        for points in self.loops:
            for e,n,_ in list(trails.samples(points))[::8]:
                self.mark(e,n,340,340,20000)
        for e,n,r in self.wildlife:
            self.mark(e,n,r,r,20000)
        for path in (*expedition.PATHS.values(),*expedition.CAUSEWAYS):
            for (e,n),(u,v) in zip(path,path[1:]):
                count=ceil(hypot(u-e,v-n)/125)
                for i in range(count+1):
                    self.mark(e+(u-e)*i/count,n+(v-n)*i/count,385,385,20000)
        # Existing low-lying root networks are left exposed. Their stems and
        # canopies, including those above the patrols, are in the survey grid.
        self.base=lru_cache(None)(lambda i,j:self.ground(i*STEP*100,j*STEP*100)/100)

    def clear(self,x,y,r):
        e,n=x*100,y*100
        if abs(n)<14600 and abs(e-basin.road(n))<625+100*r:
            return False
        if any(hypot(e-u,n-v)<rad+r*100 for u,v,rad,_ in expedition.SITES):
            return False
        return max(self.obstacles(e,n,100*r),default=-1e6)<self.ground(e,n)+6


def bend(t,k):
    return (.14,.06,.12)[k]*sin(5*t+.43)+.028*sin(13*t)


class Ridge:
    def __init__(self,k,site):
        self.k=k
        self.x,self.y,self.a,self.b,angle,self.height=site
        self.c,self.s=cos(radians(angle)),sin(radians(angle))

    def local(self,x,y):
        u=(x-self.x)*self.c+(y-self.y)*self.s
        v=(y-self.y)*self.c-(x-self.x)*self.s
        return u/self.a,v/self.b-bend(u/self.a,self.k)

    def xy(self,t,w):
        u,v=self.a*t,self.b*(w+bend(t,self.k))
        return self.x+self.c*u-self.s*v,self.y+self.s*u+self.c*v

    def profile(self,t,w):
        # A low channel between scalloped point bars, crossing terraces of
        # hard quartz, and a cooling basalt flow with rope-like ridges.
        r=t*t+w*w
        f=min(1.,(1-r)*2.12)
        rough=.038*sin(t*24+w*5)+.024*cos(t*43-w*11)
        if self.k==0:
            s=min(1,max(0,(abs(w)-.095)*2.64))
            q=.19+.78*s*s*(3-2*s)+.045*sin(w*47+3*t)+rough
        elif self.k==1:
            q=.56+.25*cos(w*6+t*3)+.11*sin(t*7-w*11)+.13*sin(w*19-t*9)+rough
        else:
            q=.48+.31*sin(w*6.8-t*3)+.092*cos(w*24+t*6)+.072*sin(t*14)+rough
        return self.height*q*f*(.94+.08*cos(t*6))-.24*(1-f)


class Field:
    def __init__(self,ground,k):
        self.g,self.k=ground,k
        self.ridges=[Ridge(k,site) for site in SITES[k]]
        self.tiles={}
        self.z={}
        for ridge in self.ridges:
            a,b=ridge.a,ridge.b
            w=a*abs(ridge.c)+b*1.2*abs(ridge.s)
            h=a*abs(ridge.s)+b*1.2*abs(ridge.c)
            for i in range(floor((ridge.x-w)/STEP),ceil((ridge.x+w)/STEP)+1):
                for j in range(floor((ridge.y-h)/STEP),ceil((ridge.y+h)/STEP)+1):
                    t,v=ridge.local(i*STEP,j*STEP)
                    if t*t+v*v>=1:continue
                    if not ground.clear(i*STEP,j*STEP,1.31):continue
                    z=ground.base(i,j)+ridge.profile(t,v)
                    if z>self.z.get((i,j),-1e4):
                        self.z[i,j]=z
                        self.tiles[i,j]=ridge
        # Min-plus slope limiter in the two grid axes. Propagate the original
        # edge heights inwards instead of lifting any path or foundation.
        index=sorted(self.z)
        for di,dj in ((1,0),(0,1)):
            for sign in (-1,1):
                for i,j in index[::sign]:
                    self.z[i,j]=min(self.z[i,j], self.at(i-sign*di,j-sign*dj)+STEP*GRADE)
        self.cells={(i+u,j+v) for i,j in index for u,v in ((0,0),(-1,0),(-1,-1),(0,-1))}
        self.walk=self.walks()

    def at(self,i,j):
        return self.z.get((i,j),self.g.base(i,j)-SINK)

    def top(self,x,y):
        i,j=floor(x/STEP),floor(y/STEP)
        u,v=x/STEP-i,y/STEP-j
        h=(self.at(i,j)*(1-max(u,v))+self.at(i+1,j+1)*min(u,v)+
           self.at(i+1,j)*max(0,u-v)+self.at(i,j+1)*max(0,v-u))
        return max(h,self.g.ground(100*x,100*y)/100)

    def walks(self):
        tracks=[]
        for r in self.ridges:
            # Search several parallel lines, including a walk down the dry bed.
            best=[]
            for w in (0,-.12,.12,-.22,.22):
                path=[]
                for i in range(-48,49):
                    x,y=r.xy(i/50,w)
                    z=self.top(x,y)
                    if z>self.g.ground(100*x,100*y)/100+.06 and self.g.clear(x,y,1.38):
                        path.append((x,y,z))
                        if len(path)>len(best):best=path[:]
                    else:path=[]
            tracks.append(best)
        return tracks

    def material(self,i,j,grade):
        r=self.tiles.get((i,j))
        if not r:return ("gravel","shale","basalt")[self.k]
        t,w=r.local(i*STEP,j*STEP)
        streak=sin(w*23+t*5)+.57*cos(t*16+w*9)+.25*sin(i+j)
        if self.k==0:
            if abs(w)<.14+.027*streak:return "gravel"
            return "sandstone" if grade>.27 or streak>1 else "dune_sand"
        if self.k==1:
            if grade>.51:return "basalt"
            return "gravel" if streak>.77 else "shale"
        return "shale" if streak>1.18 else "basalt"

    def emit(self,station):
        name=NAMES[self.k]
        geo=station.groups[name]
        indices={}
        maxgrade=0.
        for i,j in sorted(self.cells):
            quad=[]
            for p in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)):
                if p not in indices:
                    indices[p]=len(geo.vertices)
                    geo.vertices.append((p[0]*STEP*100,p[1]*STEP*100,self.at(*p)*100))
                quad.append(indices[p])
            a,b,c,d=(geo.vertices[p][2] for p in quad)
            grade=max(hypot(a-b,c-b),hypot(a-d,c-d))/(100*STEP)
            maxgrade=max(grade,maxgrade)
            m=self.material(i,j,grade)
            if m not in geo.slots:geo.slots.append(m)
            geo.faces.extend([(quad[0],quad[1],quad[2]),(quad[0],quad[2],quad[3])])
            geo.indices.extend((geo.slots.index(m),)*2)
        print(name,len(self.cells),"cells, peak grade",round(maxgrade,3))
        assert maxgrade<.75

def rings(station,name,mat,layers):
    n=len(layers[0])
    faces=[tuple(reversed(range(n))),tuple(range((len(layers)-1)*n,len(layers)*n))]
    for j in range(len(layers)-1):
        for i in range(n):
            a,b=j*n+i,j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    station.prism(name,mat,[tuple(100*v for v in p) for layer in layers for p in layer],faces)


def scree(s,f,rng,x,y,rise,extent,material):
    """Split, leaning clasts with individual strike and weathering."""
    angle=rng.uniform(0,tau)
    n=rng.choice((5,6,7))
    dx,dy=extent*cos(angle)*.21,extent*sin(angle)*.21
    outline=[]
    for i in range(n):
        u=angle+i*tau/n
        w=extent*rng.uniform(.73,1.04)
        outline.append((w*cos(u),w*sin(u)))
    # Embed the lower rim below the slope even on the downhill side.
    levels=[]
    for z,scale,shift in ((-.23,1,0),(.46,.93,.12),(.91,.67,.95)):
        loop=[]
        for i,(a,b) in enumerate(outline):
            e=x+scale*a+shift*dx
            v=y+scale*b+shift*dy
            h=f.top(e,v)
            loop.append((e,v,h+rise*(z+.082*sin(4*i))-.1*(z<0)))
        levels.append(loop)
    rings(s,NAMES[f.k],material,levels)


def crystal(s,f,rng,x,y,w,height,angle,live):
    """Six-sided shards with an oblique termination and a recessed seam."""
    name=NAMES[1]
    dx,dy=cos(angle)*height*.28,sin(angle)*height*.28
    z=f.top(x,y)
    def ring(rad,lift,lean,cut=0):
        points=[]
        for i in range(6):
            a=angle+i*tau/6
            points.append((x+lean*dx+w*rad*cos(a),y+lean*dy+w*rad*sin(a),
                           z+lift+cut*w*cos(a-angle)))
        return points
    base=ring(.82,-w-.29,0)
    shoulder=ring(1,height*.23,.21)
    edge=ring(.89,height*.77,.82,.33)
    cap=ring(.87,height*.79,.845,.33)
    tip=ring(.12,height,1,.1)
    rings(s,name,"jade",[base,shoulder,edge])
    rings(s,name,"fault_cyan" if live else "patina",[edge,cap])
    rings(s,name,"patina" if live else "jade",[cap,tip])


def reeds(s,f,rng,x,y,r):
    """Reeds surviving in abandoned irrigation pockets."""
    n=NAMES[0]
    for i in range(10):
        a=i*2.39
        u,v=cos(a),sin(a)
        e,b=x+.27*r*u,y+.27*r*v
        h=f.top(e,b)
        w=rng.uniform(.44,1.09)*r
        sweep(s,n,"straw" if i%3 else "brush",
              [(100*e,100*b,100*h-14),(100*e+8*u,100*b+6*v,100*h+55*w),
               (100*e+31*u+24*w,100*b+17*v,100*h+98*w)],
              [(3.3,1.5),(2.8,1.3),(.55,.35)],4)
        if i%4==0:
            s.cyl(n,"bone",(100*e+8*u,100*b+6*v,100*h+55*w),
                  (100*e+15*u+8*w,100*b+10*v,100*h+72*w),2.58,5)


def clinker(s,f,rng,x,y,w,h,live):
    name=NAMES[2]
    base=f.top(x,y)
    phase=rng.uniform(0,tau)
    def ring(rad,level):
        return [(x+rad*w*cos(a),y+rad*w*sin(a),base+level+.19*w*sin(3*a+phase))
                for a in (phase+i*tau/6 for i in range(6))]
    foot=ring(1,-w-.14)
    fracture=ring(.96,.44*h)
    crust=ring(.97,.44*h+.024)
    tip=ring(.88,h)
    rings(s,name,"basalt",[foot,fracture])
    rings(s,name,"sunset" if live else "soot",[fracture,crust])
    rings(s,name,"basalt",[crust,tip,ring(.73,h+.08*w)])


def decorate(s,field,rng):
    # Work in coherent outcrops. Leave one side of the main walking axis
    # quieter and keep every branch, boulder and stratum clear of the track.
    k=field.k
    name=NAMES[k]
    routes=[point for track in field.walk for point in track]
    groups=[]
    for ridge in field.ridges:
        for i in range(7):
            r=rng.uniform(.59,1.16)
            for _ in range(34):
                t=rng.uniform(-.79,.79)
                side=1 if i%3 else -1
                w=side*rng.uniform(.26,.64)
                x,y=ridge.xy(t,w)
                z=field.top(x,y)
                if z<field.g.ground(100*x,100*y)/100+.46:continue
                if not field.g.clear(x,y,r*2.6):continue
                if any(hypot(x-u,y-v)<r*2.4+1.4 for u,v,h in routes):continue
                if any(hypot(x-u,y-v)<(r+radius)*1.78 for u,v,radius in groups):continue
                break
            else:
                continue
            groups.append((x,y,r))
            if k==0:
                scree(s,field,rng,x,y,r*.54,r,"sandstone")
                for j in range(3):
                    a=tau*j/3
                    scree(s,field,rng,x+r*cos(a),y+r*sin(a),.22*r,.53*r,"shale")
                if i%3!=1:
                    reeds(s,field,rng,x-r*.58,y-r*.88,r)
            elif k==1:
                scree(s,field,rng,x,y,.81*r,1.45*r,"basalt")
                for j in range(7):
                    a=2.399*j
                    u,v=x+.92*r*cos(a),y+.92*r*sin(a)
                    crystal(s,field,rng,u,v,r*rng.uniform(.16,.3),
                            r*(2.85-.31*j),a+.27,j==0 or j==2)
            else:
                for j in range(8):
                    a=tau*j/7
                    u,v=(x,y) if j==7 else (x+.73*r*cos(a),y+.73*r*sin(a))
                    clinker(s,field,rng,u,v,.369*r,
                            r*(rng.uniform(.52,1.08) if j!=7 else 1.29),j<2)
            for j in range(10):
                a=j*2.4
                d=r*rng.uniform(.88,1.81)
                w=r*rng.uniform(.085,.29)
                scree(s,field,rng,x+d*cos(a),y+d*sin(a),w*.73,w,
                      rng.choice((("sandstone","shale"),("basalt","shale"),("basalt","soot"))[k]))
    print(name,len(groups),"outcrops")


def build():
    s=Station()
    s.views={}
    s.walks={}
    ground=Ground()
    rng=Random(311337)
    taken=set()
    for k,name in enumerate(NAMES):
        field=Field(ground,k)
        if field.cells & taken:
            raise RuntimeError("Intersecting landforms: "+name)
        taken.update(field.cells)
        field.emit(s)
        decorate(s,field,rng)
        tracks=[p for p in field.walk if len(p)>=12]
        s.walks[name]=[[[round(100*v) for v in pt] for pt in path] for path in tracks]
        main=tracks[0]
        x,y,z=main[len(main)//2]
        camera=main[len(main)//4]
        s.views[name]=dict(eye=[round(camera[0]*100),round(camera[1]*100),round(camera[2]*100+174)],
                           focus=[round(x*100),round(y*100),round(z*100+80)])
    # Look along the slopes towards the palace and blast furnace. The midpoint
    # of each walk lies below the crest and hides the mineral formations.
    s.views["PrismRidge"]=dict(eye=[17700,16240,2720],focus=[15500,17120,1770])
    s.views["SlagFields"]=dict(eye=[-5260,-16700,2010],focus=[-7350,-14950,1540])
    return s


if __name__=="__main__":
    city=build()
    print(city.views)
    for name,g in city.groups.items():
        print(name,sum(len(f)-2 for f in g.faces),"triangles")
