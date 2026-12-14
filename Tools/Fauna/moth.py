"""Mirror moth. Paired membrane panels with vein fans, long tails and ocelli."""
from math import cos, sin, tau
from fauna_geo import ball, tube, loft, shard
from station_geometry import add, mul, sub, cross, dot


def eyespot(s, name, side, x, y, z, r):
    # A charcoal iris around an amber pupil. Set a glint off-axis.
    for h, size, slot in [(0,1,"eclipse"),(.28,.84,"bone"),(.49,.75,"geode"),
                          (.65,.58,"lilac"),(.83,.46,"ink"),(1,.16,"amber_arc")]:
        ball(s,name,slot,(x,y*side,z+h),(r*size,r*size*.84,.38),n=14,rings=4)
    ball(s,name,"aether",(x+r*.26,(y-r*.21)*side,z+.98),(.53,.53,.32),n=8,rings=4)


def membrane(s,name,side,base,outline,fore):
    # Triangulated fan with real thickness and scalloped tips. The outer
    # binding, inner field and raised veins are separate facets on both sides.
    def w(p):
        return p[0],side*p[1],p[2]
    def facet(slot,a,b,c,d):
        top = [w(v) for v in (a,b,c,d)]
        if dot(cross(sub(top[1],top[0]),sub(top[2],top[0])),(0,0,1)) < 0:
            top.reverse()
        verts=top+[add(v,(0,0,-.4)) for v in top]
        s.prism(name,slot,verts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    for i,(a,b) in enumerate(zip(outline,outline[1:])):
        def sample(p,t):
            return add(base,mul(sub(p,base),t))
        bands=[(.013,.41,"eclipse"),(.41,.71,"jade" if fore else "geode"),
               (.71,.82,"patina" if i%3 else "bone"),(.82,.89,"blue" if fore else "jade"),
               (.89,.96,"eclipse"),(.96,1,"aether" if i in (1,5,9) else "ink")]
        for start,end,slot in bands:
            facet(slot,sample(a,start),sample(a,end),sample(b,end),sample(b,start))
        if i%2==0:
            tube(s,name,"ink",[w(add(v,(0,0,.16))) for v in (base,a)],[.54,.18],5)
            tube(s,name,"frost",[w(add(sample(a,f),(0,0,.31))) for f in (.49,.72)],[.27,.15],5)


def build(s):
    s.pivot("Body",(0,0,0))
    s.pivot("Head",(9,0,1))
    s.pivot("Tail",(-6,0,0))
    loft(s,"Body","ink",[(-9,0,0,1.9,2.4),(-4,0,0,4.2,4),(4,0,1,5.8,5),(11,0,2,3.5,3)])
    ball(s,"Body","straw",(6,0,2),(6,5.8,5.4))
    ball(s,"Head","bark",(12.9,0,2),(4.7,4.9,4.4))
    loft(s,"Tail","eclipse",[(-26,0,-3,.5,.6),(-17,0,-1,3.6,3),(-8,0,0,3.6,3.5),(-5,0,0,2.7,2.8)])
    for i in range(5):
        r=3.9-.14*i
        ball(s,"Tail","old_paint" if i%2==0 else "jade",(-9-i*2.6,0,-i*.33),(1.6,r,r),n=10,rings=4)
    shard(s,"Tail","aether",(-22,0,-2),(-29,0,-4),2.2)
    for side,key in ((1,"L"),(-1,"R")):
        wing="Wing"+key
        lower="Tip"+key
        s.pivot(wing,(5,3*side,2))
        s.pivot(lower,(-3,3*side,.6))
        membrane(s,wing,side,(6,1.6,2.2),
            [(20,12,3),(28,25,3),(32,44,4),(30,52,5),(27,59,6),(22,54,5),
             (16,56,5),(11,51,5),(3,52,4),(0,46,4),(-7,43,4),(-11,33,3),(-10,22,3),(-9,12,2.2)],True)
        membrane(s,lower,side,(-3,1.6,0),
            [(4,25,1),(1,36,1),(-4,44,1.3),(-10,43,1.5),(-14,46,1.8),(-19,42,1.6),
             (-24,43,2),(-30,36,2),(-27,31,1.6),(-30,25,1.3),(-24,19,.6),(-18,12,.2)],False)
        eyespot(s,wing,side,12,34,4.9,6.8)
        eyespot(s,lower,side,-16,26,2.1,5.3)
        tube(s,lower,"patina",[(-21,side*34,1),(-34,side*34,1.8),(-48,side*35,2),(-62,side*41,6)],
             [(4,1),(2.5,.75),(1.5,.5),(.25,.3)],8)
        shard(s,lower,"lilac",(-53,side*38,4),(-63,side*42,6),1.6,.53)
        ball(s,"Head","ink",(14,side*3.7,2.3),(3.2,2.4,3.1))
        ball(s,"Head","amber_arc",(16.25,side*4.6,3.1),(.8,.9,1.2))
        tube(s,"Head","bone",[(14,side*2,5),(19,side*4,11),(24,side*9,14),(26,side*15,15)],
             [.48,.44,.35,.14],6)
        for i in range(6):
            shard(s,"Head","straw",(19+i,side*(4+i),11+i*.65),(18+i,side*(6+i),14+i*.65),.49)
        for i in range(3):
            x=6-4*i
            tube(s,"Body","bark",[(x,side*2,-1),(x+3,side*5,-4),(x+2-i*3,side*8,-9)],
                 [.72,.52,.28],5)
