"""Collapsed burrow and a fruiting bunchgrass clump. Local origin is at soil level."""
from math import tau, cos, sin, degrees
from random import Random
from fauna_geo import ball, shard, tube


def build(s):
    rng = Random(3329)
    den = "Den"
    # The entrance faces +X. A dark throat is raised above terrain in the bank.
    ball(s,den,"grease",(0,0,-.6),(54,43,7),n=16,rings=6)
    ball(s,den,"rubber",(6,0,3),(32,30,6),n=16,rings=6)
    ball(s,den,"ink",(-5,0,8),(23,25,11),(0,19,0),16,6)
    for i in range(17):
        a = tau*i/17
        r = rng.uniform(31,40)
        x, y = r*cos(a)-3, r*sin(a)
        height = (1-cos(a))*6+rng.uniform(3,7)
        ball(s,den,rng.choice(["bark","bone","grease","ochre"]),
             (x,y,height*.49),(rng.uniform(10,16),11,height),
             (rng.uniform(-20,20),-14,degrees(a)),8,4)
    for i in range(27):
        a = tau*i/27
        r = rng.uniform(42,56)
        ball(s,den,rng.choice(["bone","ochre","bark"]),
             (r*cos(a),r*sin(a),1),(rng.uniform(2,7),rng.uniform(2,6),rng.uniform(2,4)),
             (0,0,degrees(a)),6,3)
    for i in range(39):
        a = tau*i/39
        c, d = cos(a), sin(a)
        r = rng.uniform(4,15)
        h = rng.uniform(12,26)
        b = rng.uniform(8,21)
        tube(s,"Grass",rng.choice(["brush","straw","leaf","ochre"]),
             [(r*c,r*d,-3),((r+b*.3)*c,(r+b*.3)*d,h*.75),((r+b)*c,(r+b)*d,h)],
             [(.86,.66),(1.54,.68),.08],5)
    for i in range(9):
        a = tau*i/9
        c,d = cos(a),sin(a)
        h = rng.uniform(23,32)
        r = rng.uniform(8,19)
        tube(s,"Grass","brush",[(6*c,6*d,-3),(r*c,r*d,h)],
             [.46,.31],6)
        for j in range(3):
            k = r+j-1
            tip = (k*c+(-1)**j*d*1.5,k*d-(-1)**j*c*1.5,h+j*1.3)
            ball(s,"Grass","old_paint",tip,(1.45,1.33,2.73),(21*c,13*d,0),6,4)
            shard(s,"Grass","straw",tip,((k+3)*c,(k+3)*d,h+6+j),.5,.4,4)
