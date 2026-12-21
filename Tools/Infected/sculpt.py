"""Centimetre-space modular sculpture. +X forward, +Y left, +Z up."""
from math import cos, sin, tau
from random import Random

from fauna_geo import ball, tube, shard, _skin
from station_geometry import Station

# Bind pose, in actor space at unit scale. Rotating a section only moves its children.
PIVOTS = {"Torso": ("", (0,0,93)), "Head": ("Torso", (5,0,151))}
for suffix,side in (("L",1),("R",-1)):
    PIVOTS["Arm"+suffix] = ("Torso",(2,21*side,141))
    PIVOTS["Forearm"+suffix] = ("Arm"+suffix,(7,24*side,110))
    # Hips track the actor directly so crouching the upper body leaves foot contact intact.
    PIVOTS["Thigh"+suffix] = ("",(0,10*side,93))
    PIVOTS["Shin"+suffix] = ("Thigh"+suffix,(3,11*side,51))

# Tunic, trousers, exposed skin, infection shell and silhouette weight.
KINDS = {
    "Walker": ("painted", "olive", "ceramic", "jade", 1.0),
    "Runner": ("oxblood", "rubber", "shale", "eclipse", .87),
    "Spitter": ("olive", "basalt", "ceramic", "jade", .96),
    "Brute": ("rubber", "olive", "shale", "eclipse", 1.19),
}


def signed_pow(v, power):
    return abs(v)**power if v>=0 else -abs(v)**power


class Figure:
    def __init__(self, kind):
        self.kind = kind
        self.jacket,self.pants,self.skin,self.husk,self.mass = KINDS[kind]
        self.walker = kind=="Walker"
        self.runner = kind=="Runner"
        self.spitter = kind=="Spitter"
        self.brute = kind=="Brute"
        self.mesh = Station()
        self.rng = Random("Greyline/"+kind)

    def part(self, name):
        self.name = name
        self.mesh.pivot(name,PIVOTS[name][1])

    def orb(self, mat, p, r, rot=(0,0,0), n=10, rings=6):
        ball(self.mesh,self.name,mat,p,r,rot,n,rings)

    def tube(self, mat, path, radii, n=8):
        if isinstance(radii,(float,int)):
            radii = [radii]*len(path)
        tube(self.mesh,self.name,mat,path,radii,n)

    def spine(self, mat, start, end, size, depth=None):
        shard(self.mesh,self.name,mat,start,end,size,depth,7)

    def box(self, mat, p, size, bevel=.22, rot=(0,0,0)):
        self.mesh.box(self.name,mat,p,size,bevel,rot)

    def bolt(self, mat, p, r=.58):
        x,y,z = p
        self.mesh.cyl(self.name,mat,(x-.51,y,z),(x+.25,y,z),r,6)

    def loft(self, mat, rows, n=16, power=1, crease=0):
        """Ascending sections (z, centre X, centre Y, depth radius, width radius).
        Small asymmetric ripples preserve tailoring under glancing light.
        """
        loops = []
        for j,(z,x,y,rx,ry) in enumerate(rows):
            loop = []
            for i in range(n):
                a = tau*i/n
                k = crease*(.57*sin(5*a+j*.73)+.43*sin(3*a-j*1.14))
                loop.append((x+(rx+k)*signed_pow(cos(a),power),
                             y+(ry+k)*signed_pow(sin(a),power),
                             z+(.0 if j in (0,len(rows)-1) else k*1.78)))
            loops.append(loop)
        _skin(self.mesh,self.name,mat,loops)

    def crown(self, x, y, z, direction, size, n=5):
        """Colonies grow along a seam. Outer scales curl away from the core."""
        for i in range(n):
            t = i/(n-1)
            p = (x+size*(.52-t),y+direction*size*t*.46,z+size*.51*t)
            r = size*(.32-.12*t)
            end = (p[0]-size*(.49+t*.54),p[1]+direction*size*(.59+.25*sin(i*3.1)),
                   p[2]+size*(.41+.7*t))
            self.spine(self.husk,p,end,r,r*.75)
            self.orb(self.husk,p,(r*1.41,r,r*1.6),(10,22,10),8,5)
            if i%2==0:
                self.orb("sunset",(p[0]+r*.92,p[1]+direction*r*.29,p[2]+r*.36),
                         (r*.44,r*.45,r*.69),(0,-26,0),7,4)

    def infection(self):
        # A branching, raised seam passes behind the damaged side of the brow,
        # continuing down the hollow cheek and under the lower jaw.
        d = -1 if self.spitter else 1
        self.tube(self.husk,[(2,3*d,173),(7,4.27*d,173.62),(10,4.23*d,171.67),
                             (13.39,3.37*d,168.83),(14.43,2*d,165.97),
                             (15.24,.61*d,164.31)],[.41,1.22,.93,.58,.32,.14])
        self.tube(self.husk,[(8.98,5.74*d,170.45),(12.47,4.91*d,169.21),
                             (13.25,4.53*d,167.07),(13.28,5.32*d,164.83),
                             (11.52,6.53*d,162.1),(12.95,6.13*d,159.55),
                             (12.27,5.72*d,157.52),(13.47,3.82*d,154.84)],
                  [.44,1,.65,1.05,.51,.73,.41,.13])
        self.tube("soot",[(13.74,-3.49*d,166.56),(13.23,-4.42*d,165.14),
                           (11.71,-6.04*d,163.31),(10.98,-6.89*d,160.37),
                           (12.97,-5.51*d,156.71)],[.11,.41,.66,.46,.12],6)
        for i in range(3):
            self.spine(self.husk,(10.12-i*1.63,(5.37+i*.72)*d,166.71+i*1.51),
                       (7.4-i*2.7,(9.91+i*1.04)*d,168.22+i*3.13),1.81-i*.22)
        self.orb(self.husk,(10.4,6.4*d,165.41),(2.84,1.64,2.77),(0,32,0))
        for i in range(3):
            self.orb("sunset",(12.25-i*1.61,(7.36+i*.31)*d,165.81+i*.81),
                     (.38,.37,.62),(0,-31,0),7,4)

    def face(self):
        self.part("Head")
        # From mandible to occiput. A hollow below each cheekbone and a deep
        # orbital band keep the expression readable across the day/night cycle.
        self.loft(self.skin,[
            (149.8,6,0,5.3,4.7),(150.8,8,0,6.6,5.1),(152.1,8.3,0,7.37,5.9),
            (154,7.3,0,7.53,6.52),(156.8,6.72,0,7.34,6.31),
            (159,6.22,0,8.58,7.29),(160.3,6.2,0,8.73,7.86),
            (162.4,5.22,0,8.85,7.42),(164.5,5.86,0,9.42,7.8),
            (166.7,5.52,0,9.62,7.99),(169.9,5.13,0,8.79,7.76),
            (172.7,4.89,0,7.35,6.1),(174.4,5.21,0,4.16,4.21),
            (174.98,5.44,0,1.51,1.22)],24,.91)
        self.loft(self.skin,[(157.61,14.31,0,1.32,1.47),(158.8,15.38,0,2.1,1.59),
                            (159.7,15.72,0,1.68,1.32),(162.36,14.76,0,1.55,1.07),
                            (164.5,14.1,0,1.17,1.47)],12)
        for d in (-1,1):
            self.orb(self.skin,(4.61,d*7.42,159.42),(1.88,1.19,3.04),(d*14,7,0))
            self.orb("soot",(5.42,d*8.15,159.18),(1,.57,1.67))
            self.orb(self.skin,(15,d*1.54,158.68),(1.4,.87,.82))
            self.orb("soot",(16.2,d*1.38,158.21),(.44,.67,.34))
            self.orb("soot",(13.31,d*3.53,162.37),(1.42,2.84,2.16),(d*9,-12,-d*24))
            self.orb(self.skin,(13.72,d*3.62,164.07),(1.47,3.39,1.14),(d*15,1,-d*23))
            self.orb("sunset",(14.14,d*3.45,162.17),(.69,1.5,.7),(d*11,0,-d*31))
            self.orb(self.skin,(12.54,d*5.19,159.4),(1.29,2.49,1.4),(d*22,0,-d*34))
            self.tube("soot",[(14,d*2,157.41),(13.79,d*3.18,156.43),
                             (13.58,d*4.02,154.6)], [.08,.32,.11],6)
        # Recessed mouth with uneven, chipped enamel and a jaw partly engulfed
        # by a dark mineral growth. No exposed wound geometry.
        if not self.brute:
            self.infection()
        if self.spitter:
            self.loft(self.husk,[(146.6,12.4,0,2.18,4.74),(149.1,14.2,0,3.81,7.18),
                                  (152.8,14.52,0,3.65,7.4),(156.83,13.2,0,2.7,5.45)],16)
            self.orb("soot",(17.2,0,152.5),(1.9,5.82,4.1),(0,-18,0))
            self.orb("leaf",(18.52,0,152.44),(.86,3.63,2.51),(0,-18,0))
            for d in (-1,1):
                self.tube(self.husk,[(6,6*d,160),(11,7*d,157),(15,6.72*d,152),
                                     (20,5.1*d,150),(22.91,2.73*d,150.5)],[2.5,2.79,2.36,1.13,.14])
            self.crown(3,5,166,1,6)
            self.crown(1,-5.7,165,-1,4.2)
            self.orb("leaf",(3.53,1.2,171.58),(6.47,5.68,6.24),(0,-14,0))
            self.crown(4,4,173,1,4.71)
            return
        self.orb("soot",(14.4,0,155.21),(1.22,4.24,2.13),(0,-6,0))
        for i in range(-4,5):
            if i not in (-3,2):
                self.spine(self.skin,(15.29-i*i*.034,.82*i,156.94-.039*i*i),
                           (15.64-i*i*.029,.82*i,155.5+.31*sin(i*4)),.48,.33)
        if self.walker:
            self.crown(5,5.94,166,1,6.8)
            self.crown(9,-6.51,156,-1,2.79,4)
            # Remnant of a torn hood hangs around the neck.
            self.orb("soot",(1.58,-.8,170.51),(7.98,7.86,4.86),(5,-24,0),14,7)
            for i in range(7):
                x = 1.87-i*.87
                self.spine("soot",(x,-6.02,169.5),(x-2.1,-7.12,160+i),1.75,1.32)
        elif self.runner:
            self.crown(3,2.81,171,1,7)
            self.crown(3,-3.62,168,-1,5.75)
            for d in (-1,1):
                self.tube(self.husk,[(12.6,4.28*d,163),(5.4,7.62*d,165),
                                     (-4,9.02*d,167),(-13.5,10.43*d,170)],
                          [1,2.41,1.43,.04])
                self.spine(self.husk,(9,6.67*d,158.4),(1.56,10.8*d,151),1.82)
        else:
            # Visor cutout, rolled rim, riveted flanges and vented chin guard.
            self.loft("painted",[(164.58,4.28,0,11.31,9.39),(166.2,4.4,0,12.6,10.88),
                                 (171,4.49,0,11.47,10.52),(175,4.19,0,8.63,8.23),
                                 (176.43,4,0,4,5.52)],18,.72)
            self.loft("rubber",[(164.61,5.72,0,11.98,10.75),
                                (165.87,5.72,0,12.52,11.17)],18,.71)
            self.box("steel",(15.99,0,168.9),(1.57,9.52,5.93),.48,(0,-14,0))
            for i in range(3):
                self.box("rubber",(16.84,(i-1)*2.27,168.77),(.85,1.38,4.17),.25,(0,-14,0))
            self.box("steel",(14.18,0,154.11),(6.37,13.69,9.42),1.36,(0,-7,0))
            for j in range(4):
                self.box("rubber",(17.79-j*.19,0,151.44+j*1.74),(.43,9.15,1.01),.16,(0,-7,0))
            for d in (-1,1):
                self.box("painted",(6,9.21*d,160.1),(10.2,3.29,12.74),1.25)
                self.box("painted",(12.17,7.69*d,155.31),(7.81,3.66,6.37),.84,(0,17,-d*23))
                self.bolt("steel",(11.19,d*9.39,162))
            self.crown(1,8.17,168,1,7.63)

    def boots(self,d):
        y = d*11.7
        # The sole sits exactly on z=0. Toe and heel meet at a shallow waist.
        self.loft("rubber",[(0,5.54,y,13.54,5.29),(1.14,5.54,y,13.87,5.98),
                            (3.17,5.54,y,13.97,6.13),(3.86,5.54,y,13.12,5.78)],14,.59)
        self.loft("rubber",[(3.1,5.71,y,13.28,5.81),(6.81,5.61,y,13.22,5.7),
                            (8.3,4.39,y,11.81,5.49),(10,1.34,y,8.74,5.57),
                            (13.21,0,y,6.95,5.32),(16.74,.19,y,7.12,5.53),
                            (19.8,.24,y,7.32,5.92)],14,.7,.21)
        accent = "painted" if self.brute else self.pants
        self.loft(accent,[(14.74,0,y,7.54,5.93),(15.32,0,y,7.93,6.22),
                          (18.71,0,y,8.33,6.87)],12,.78)
        for i in range(3):
            self.box(accent,(8.74+i*2.35,y,10.87-i*.81),(1.18,7.36,.98),.22,(0,16,d*9))
        if self.brute:
            self.box("painted",(15.53,y,6.06),(8.44,11.37,5.2),1.18,(0,3,0))

    def legs(self,d,suffix):
        m = self.mass
        self.part("Thigh"+suffix)
        self.loft(self.pants,[(45.67,3,11*d,4.75*m,4.43*m),(48.36,3.44,11*d,6.89*m,6.58*m),
                  (52,3.03,11*d,7.55*m,6.69*m),(54,3.44,11*d,6.99*m,6.27*m),
                  (57.51,3.1,10.8*d,7.9*m,7.04*m),(64,3.1,10.71*d,8.77*m,7.65*m),
                  (72,2.23,10.71*d,9.93*m,8.47*m),(82,.32,10*d,11.63*m,9.56*m),
                  (90,0,9.41*d,11.27*m,9.68*m),(96,0,9*d,10.26*m,8.32*m),
                  (99,0,9*d,7.43*m,6.33*m)],16,.91,.39)
        if not self.runner:
            self.box(self.pants,(1.8,d*(10.7+8.68*m),72.81),(12,4.19,13.51),1.14,(0,-7,0))
            self.box("rubber",(1.89,d*(10.7+10.55*m),77.5),(12.47,1.39,4.82),.46,(0,-7,0))
            self.box("rubber",(1.85,d*(10.7+10.78*m),70.4),(2.62,1.02,8.42),.35)
        for i in range(3):
            z = 55.73+i*3.87
            self.tube(self.pants,[(7.63*m,5.71*d,z),(3+8.71*m,10.32*d,z+1.61),
                                 (4+5.71*m,16.42*d,z+.1)],
                      [.19,.76,.32],6)
        self.tube(self.pants,[(8.36*m,16.6*d,84),(11.41*m,13.33*d,76.91),
                             (10.73*m,13.14*d,65.96)],[.23,.69,.15],6)
        if self.brute or d==1:
            self.loft("rubber",[(60.21,3,11*d,9.44*m,8.43*m),
                                 (63.66,3,11*d,9.74*m,8.78*m)],16,.86)
            self.box(self.pants,(3+9.32*m,d*11.41,62),(1.3,4.19,3.09),.21)
        self.part("Shin"+suffix)
        self.loft(self.pants,[(15.37,0,11.83*d,6.11*m,5.58*m),(18,0,11.72*d,7.29*m,6.28*m),
                  (20.36,0,11.72*d,7.96*m,6.52*m),(24,0,11.72*d,6.12*m,5.92*m),
                  (27,0,11.72*d,6.81*m,5.95*m),(34.25,.04,11.38*d,8.07*m,7.14*m),
                  (41.19,1,11.14*d,8.39*m,7.29*m),(46.55,2.15,11*d,7.25*m,6.55*m),
                  (51,3,11*d,7.1*m,6.39*m),(54.24,3,11*d,6.08*m,5.79*m),
                  (56.36,3,11*d,4.3*m,4.7*m)],14,.96,.29)
        self.boots(d)
        if self.walker or self.spitter:
            self.loft(self.pants,[(20.5,0,11.74*d,8.18*m,6.88*m),
                                  (23.3,0,11.74*d,6.89*m,6.29*m),
                                  (25.7,0,11.74*d,7.62*m,6.28*m),
                                  (27.7,0,11.74*d,6.9*m,5.97*m)],14,.9,.42)
            self.tube("rubber",[(4.9,d*17.27,43.72),(6.14,d*16.36,35.04),(4,d*16.82,24.51)],
                      [.38,.41,.29],6)
        if self.brute or (d==-1 and not self.runner):
            self.orb("rubber",(3+6*m,d*11,50.43),(4.1,6.75,7.25))
            if self.brute:
                self.box("painted",(3+9*m,d*11,50.48),(4.1,12.74,11.3),1.23)
                self.box("painted",(10,d*11.63,34.61),(3.24,11.89,17.92),.69,(0,8,0))
                for i in (-1,1):
                    self.box("rubber",(11.5,d*11.63+3.46*i,34.41),(1.03,1.25,15.2),.36,(0,8,0))
                    self.bolt("rubber",(16,d*11.63+i*3.66,52.46),.71)
                self.loft("rubber",[(31.66,.25,11.74*d,9.82,8.9),
                                    (35.17,.25,11.74*d,10.17,9.18)],14)
        if self.runner:
            self.spine(self.husk,(-4,14*d,34),(-12,16*d,51),3.12)
            self.spine(self.husk,(-4,14*d,30),(-11,15*d,40),2.37)

    def hand(self,d):
        # The thumb crosses inwards, the knuckles fan along X and the fingers
        # curl towards the palm. Hard shells grow from the runner's distal pads.
        skin = "rubber" if self.brute or self.spitter else self.skin
        m = self.mass
        y = 25.76*d
        self.loft(skin,[(70.87,22,y,3.94*m,1.52*m),(73,21.64,y,4.96*m,2.4*m),
                         (77.6,20.23,y,4.7*m,2.41*m),(80.9,18.58,y,3.74*m,2.85*m),
                         (84.72,17.74,y,3.46*m,3.17*m)],12,.86)
        for i in range(4):
            x = 21.64+(1.5-i)*2.21*m
            t = (1,.87,1.2,2.66)[i]*1.3
            extent = (3.4-i)*.54
            path = [(x,y,73),(x+extent*.54,y-.34*d,69.2+t),
                    (x+extent,y-1.42*d,65.53+t),(x+extent-.52,y-3.12*d,63.41+t)]
            self.tube(skin,path,[1.32*m,1.16*m,.96*m,.65*m],7)
            if self.runner or self.brute:
                self.spine(self.husk,path[-2],(x+extent-1,y-4.77*d,60.2+t),1.02)
        self.tube(skin,[(23.1,y,78.74),(25.57,y-1.12*d,76.94),(27.1,y-3.61*d,74),
                        (27.38,y-4.01*d,71.88)],[2.3*m,1.83*m,1.38*m,.92*m])
        if self.brute:
            self.box("painted",(21.8,y+2.42*d,74.55),(11.72,3.12,8.06),1.11,(0,-15,0))

    def arms(self,d,suffix):
        m = self.mass
        y = d*24
        self.part("Arm"+suffix)
        self.loft(self.jacket,[
            (105.8,7.37,y,4.12*m,4.32*m),(108.83,7,y,5.61*m,5.67*m),
            (112.51,6.8,y,6.21*m,6.1*m),(116.33,5,y,6.68*m,6.36*m),
            (122.8,4,23.71*d,7.1*m,6.97*m),(128.7,2.04,23.44*d,7.64*m,6.65*m),
            (133.16,1.94,22.58*d,7.15*m,6.81*m),(137.88,2,21.79*d,8.68*m,7.87*m),
            (141.78,1.9,21*d,8.93*m,7.59*m),(146.4,1.87,20.71*d,6.25*m,6.51*m),
            (149.63,2,19.86*d,2.07*m,2.3*m)],14,.94,.33)
        if self.walker:
            self.loft("old_paint",[(124.91,3.72,23.8*d,7.86,7.38),
                                    (127.7,2.82,23.4*d,8.18,7.24)],14)
            self.box("olive",(9.17,25.81*d,135.66),(2,8.72,8.13),.71,(0,-8,17*d))
            self.box("painted",(10.46,25.61*d,137.46),(1.17,7.65,2.35),.38,(0,-8,17*d))
            if d==1:
                self.crown(1,27,136,1,7)
        if self.runner:
            self.crown(1,d*24,140,d,7 if d==1 else 4)
            self.loft("rubber",[(116.8,4.82,y,6.24,5.97),(121,4.5,y,6.36,6.21)],12)
        if self.spitter:
            self.orb(self.husk,(.6,d*24.37,141),(8.44,7.11,8.74))
            for z in (136,141,145):
                self.orb("leaf",(4.1,d*28,z),(4.1,3.31,3.87))
        if self.brute:
            self.loft("painted",[(134,2,24.26*d,13.07,11.44),(136,1.21,24.32*d,13.43,11.68),
                      (146,1.53,23.4*d,12.76,11.52),(150,1,22.44*d,10.36,10.76),
                      (152,1,22*d,6.76,8.79)],12,.66)
            self.loft("steel",[(133.4,2,24.26*d,13.68,11.78),
                             (135.76,2,24.26*d,13.78,11.95)],12,.67)
            for i in range(3):
                self.box("old_paint",(14.52,20.84*d+i*2.7*d,141.65),(1.2,1.31,7.58),.16,
                         (d*17,-3,0))
            for i in (-1,1):
                self.bolt("steel",(14.18,24.53*d+i*6,137.51),.89)
            if d==-1:
                self.crown(0,-26,149,-1,12)
                self.crown(6,-32,145,-1,7)
        self.part("Forearm"+suffix)
        sleeve = self.skin if self.runner else self.jacket
        self.loft(sleeve,[
            (79.92,18.84,25.9*d,3.92*m,3.49*m),(83.3,17.97,25.74*d,4.27*m,3.78*m),
            (85.78,16.91,25.71*d,4.02*m,3.72*m),(88,16.2,25.53*d,4.84*m,4.66*m),
            (94.6,13.75,25.26*d,5.43*m,5.29*m),(101,10.98,24.47*d,6.53*m,6*m),
            (105.34,8.84,y,6.22*m,6.37*m),(110,7,y,6.06*m,5.47*m),
            (113.71,6.16,y,4.71*m,4.73*m),(115.29,5.85,y,2.94*m,2.71*m)],14,.93,.21)
        self.loft("rubber",[(79.48,18.9,25.9*d,4.61*m,4.34*m),
                    (83.27,18,25.76*d,4.98*m,4.37*m)],12)
        if self.walker or self.spitter:
            self.loft("rubber",[(94.2,14.4,25.33*d,5.95,5.59),
                                (95.92,13.61,25.33*d,6.21,6.12)],12)
            for i in range(3):
                self.tube(sleeve,[(10.23-i,20.78*d,100+i*2.7),(17.92-i,24.78*d,99+i*2.42),
                                  (12-i,30.29*d,101+i*2.87)],[.21,.84,.19],6)
        if self.runner:
            self.tube(self.husk,[(7,25*d,111),(11,28.31*d,104),(13.8,29.12*d,95),
                                  (19.8,27.5*d,78)],[4.8,5.15,3.63,.88])
            for i in range(3):
                self.spine(self.husk,(10+i*3,29*d,104-i*6),
                           (-4+i*5,d*(38-i),115-i*7),3.29-i*.48)
        if self.brute:
            self.loft("painted",[(81,19,25.76*d,6.08,6.29),(86,17.6,25.76*d,7.11,7.89),
                                 (100,11.74,y,9.21,9.37),(106,9.16,y,9.42,9.3)],12,.71)
            self.loft("steel",[(102,11,y,9.69,9.72),(105.4,9.57,y,10.09,9.77)],12,.69)
            for i in range(3):
                self.box("rubber",(22.69,25*d+(i-1)*3,92),(2,1.5,15),.41,(0,-21,0))
        self.hand(d)

    def collar(self,mat):
        self.loft(mat,[(138.12,1.61,0,10.93,13.42),(142.72,1.5,0,12.25,15.88),
                      (145.36,-.21,0,11.06,13.37),(147.57,-1,0,11.23,12.9),
                      (149.44,-1,0,10.32,10.53),(150.2,-1.34,0,10.88,10.51)],16,.88,.86)
        for i in range(3):
            self.tube(mat,[(6,-12.07,142.91+2*i),(11.09,-7.12,141.62+2*i),
                      (13.77-i,0,141.23+2*i),(11.76-i,7.84,143.63+2*i),
                      (7.14,12.19,145.5+2*i)],[.84,1.04,1.37,1.1,.69])

    def walker_vest(self):
        # Reflective strips and a diagonal webbing strap follow the front curve.
        for d in (-1,1):
            self.tube("old_paint",[(11.21,d*9.67,118.21),(13.14,d*10.1,128.51),
                         (13.07,d*10.24,136.32),(10.56,d*10.72,141.35),
                         (3.42,d*11.26,145.88),(-7.23,d*11.38,142.67),
                         (-10.23,d*10.1,131.37),(-8.97,d*9.2,118.45)],
                      [(1.74,1.02)]*8)
            self.box("olive",(13.15,d*9.89,123.7),(3.1,9.26,8.22),.86,(-d*7,8,-d*17))
            self.box("painted",(14.49,d*9.93,126.24),(1.63,9.72,3.27),.56,(-d*7,8,-d*17))
        self.loft("old_paint",[(114.92,1.28,0,11.44,17.69),
                                (117.34,1.37,0,11.87,17.99)],18,.86)
        self.tube("rubber",[(3,14,145),(12,11,140),(15.94,7.02,134),
                      (16.15,2,128),(13.62,-4,120),(10.5,-11,110),(5.4,-15.31,102)],
                  [(2.16,1.17)]*7)
        self.box("old_paint",(16.67,4.7,131.72),(1.47,5.81,4.95),.39,(-35,0,0))
        self.box("rubber",(17.43,4.74,131.72),(.71,3.76,2.73),.16,(-35,0,0))
        self.collar("olive")
        self.crown(-5,9.73,145,1,6)
        self.crown(6,-10.03,141,-1,6.12)
        self.tube("rubber",[(12,8.1,140),(16.76,9.03,130.3),(16.91,10.26,124),
                            (13.47,12.27,117.21),(6.16,16.91,110.72),
                            (3.77,17.33,104.1)],.41)
        for j in range(4):
            self.box("old_paint",(15.52,-10.92+j*1.14,126.32),(.72,.57,1.51),
                     .15,(0,0,19))

    def runner_wrap(self):
        self.collar("rubber")
        for d in (-1,1):
            self.tube(self.husk,[(1.56,7.15*d,143),(10.18,9.13*d,139.72),
                                (13.06,5.58*d,135),(14.26,2.74*d,129.87),
                                (10.02,5.87*d,118.73)], [2.83,2.84,3.19,1.85,.19])
            for i in range(3):
                self.tube(self.husk,[(2,16.16*d,130.23-i*4),
                        (9,12.74*d,129.78-i*4),(13.7-i*.59,4.41*d,124.4-i*5)],
                          [1.73,1.66,.22])
        # Torn weather shell and a swept dorsal fan give a distinct side profile.
        for i in range(6):
            self.spine(self.husk,(-7.61,0,143-i*5.73),(-26.1+i*2.2,(-1)**i*3,156.1-i*7),4.39-i*.38)
        for i in range(6):
            y = (i-2.5)*5.35
            self.spine(self.jacket,(-8.1+.018*y*y,y,108),
                       (-13.36-i*.76,y*1.1,76+self.rng.uniform(-5,12)),4.36,1.33)

    def pod(self,p,r):
        x,y,z = p
        self.orb(self.husk,p,(r*.86,r,r*1.39),(12,-23,-10),13,7)
        self.orb("leaf",(x+.27*r,y,z+.08*r),(r*.93,r*.9,r*1.31),(10,-23,-10),14,8)
        for d in (-1,1):
            self.tube(self.husk,[(x+.42*r,y,z-1.12*r),(x+1.12*r,y+d*.46*r,z-.42*r),
                                 (x+.87*r,y+d*.57*r,z+.27*r),(x+.11*r,y,z+1.22*r)],
                       [r*.14,r*.09,r*.076,r*.15],6)
        self.orb("sunset",(x+1.18*r,y,z-.3*r),(r*.14,r*.14,r*.25),(0,-18,0),7,4)

    def colony(self):
        self.collar(self.husk)
        # One dominant inflated reservoir and satellite vesicles. Thin veins
        # trace the path from the breathing assembly to the throat.
        for d in (-1,1):
            self.pod((4,13.19*d,145.3),7.42 if d==1 else 6.29)
            self.pod((-5,15.19*d,147),10 if d==1 else 8.86)
            self.pod((10.67,12*d,132.39),5.24)
            self.pod((-9.35,16.59*d,135.17),6.02)
            self.tube(self.husk,[(-8,d*11.17,126.9),(5,d*15.3,121.5),
                        (13.29,11.76*d,124.71),(16.4,d*6.37,133.7),(11,d*4.29,145)],
                    [2.21,2.03,1.67,1.12,.87])
        self.pod((-12.03,1.07,144.12),12.13)
        self.pod((11.73,1.75,138.39),7.86)
        self.crown(-12.15,4,150,1,10)
        for d in (-1,1):
            self.tube(self.husk,[(2,18*d,147),(10.1,20.5*d,151),
                       (15.22,17.85*d,148.57),(17.82,14.73*d,139.26),
                       (16.15,9.3*d,130),(13.36,5.4*d,121),(11.91,3.51*d,114.02)],
                      [1.71,1.92,1.37,1.1,.93,.67,.21])
            self.pod((11.78,13*d,150.82),3.48)
            self.pod((8.16,14*d,157.37),2.52)
        self.box("rubber",(-12.27,0,120.64),(12,23.61,25.32),2.71)
        for i in range(4):
            self.box("olive",(-18.21,0,113.1+i*3.71),(1.73,18.4,1.82),.57)

    def armor(self):
        self.collar("rubber")
        # Overlapping plate courses on a dark carrier with a repaired centre seam.
        for d in (-1,1):
            self.box("painted",(14.5,d*10.78,134),(6.21,19.92,19.8),1.42,
                     (-d*8,-7,-d*16))
            self.box("steel",(17.73,d*9.83,141.17),(1.9,15.71,3.87),.6,
                     (-d*8,-7,-d*16))
            self.box("painted",(-12.79,d*10,131),(6.12,18.4,25.32),1.47,(0,4,d*15))
            for j in range(3):
                self.box("steel",(13.69+j*.65,d*8.94,109.9+j*5.78),
                         (5.5,16.81,6.79),1.1,(d*7,-7,-d*12))
            for z in (128.77,139.41):
                self.bolt("rubber",(19.61,d*4.59,z),.93)
            for j in range(3):
                self.box("rubber",(17.84,d*11.87,128.36+j*2.84),
                         (1.68,9.22,1.12),.37,(-d*11,-10,-d*16))
            self.tube("rubber",[(14,d*11.22,142),(9,d*11.1,148.42),
                                (-1.68,d*12.61,150.07),(-9.01,d*13.8,146.52),
                                (-13.6,d*10.64,138.3)],1.74)
            self.box("painted",(9.32,d*14.23,94),(4.98,13.12,15.4),1.1,
                      (d*4,-12,-d*27))
        self.box("rubber",(19.42,0,133.18),(3.37,5.52,21.73),.82,(0,-4,0))
        for i in range(3):
            self.box("old_paint",(21.32-i*.19,0,130.01+i*3.21),
                     (1.38,4.37,1.43),.24,(0,-4,0))
        self.crown(-12,10,140,1,11.9)
        self.crown(11,14,139,1,5.7)

    def body(self):
        m = self.mass
        self.part("Torso")
        self.loft(self.pants,[(84.21,0,0,7.74*m,12.47*m),(88,0,0,10.57*m,16.42*m),
                          (94,0,0,11.67*m,17.33*m),(101,0,0,10.74*m,16.56*m),
                          (105,0,0,9.92*m,15.73*m)],16,.85,.39)
        self.loft(self.jacket,[
            (100,0,0,10.02*m,15.92*m),(104,.37,0,11.21*m,16.88*m),
            (107,.82,0,10.76*m,16.21*m),(110,.92,0,11.91*m,17.17*m),
            (114,1.18,0,10.71*m,16.92*m),(121,1.41,0,11.79*m,18.02*m),
            (128.4,1.51,0,12.42*m,19.39*m),(134.12,1.4,0,12.23*m,20.08*m),
            (140.1,1.16,0,10.21*m,20.03*m),(144.3,1.39,0,8.14*m,18.23*m),
            (147.56,2,0,7.83*m,10.41*m),(148.66,2.52,0,5.63*m,6.89*m)],18,.86,.49)
        self.loft(self.skin,[(142.1,2.33,0,7.81,6.31),(149,4.14,0,6.72,5.85),
                            (154,5.61,0,6.33,5.62),(158.36,5.82,0,4.21,4.51)],14)
        self.loft("rubber",[(98.32,0,0,11.82*m,17.11*m),
                             (104.22,.21,0,11.71*m,17.51*m)],18,.87)
        self.box("old_paint",(11.63*m,1.31,101.27),(1.83,7.17,4.72),.54)
        if not self.brute:
            for i in range(4):
                self.tube(self.jacket,[(6.41*m,-13.47*m,106.27+i*3.06),
                         (11.26*m,-7.34*m,106.91+i*3.01),
                         (12.52*m,1.66,107.11+i*2.84),(9.82*m,12.69*m,109.86+i*2.81)],
                          [.29,.98,.79,.11])
        for d in (-1,1):
            for i in range(2):
                self.box("rubber",(10.47*m-i*2.23,d*(7.51+i*6.32)*m,99.81),
                         (4.72,5.75,9.52),.61,(0,8,-d*(22+i*12)))
        if self.walker:
            self.walker_vest()
        elif self.runner:
            self.runner_wrap()
        elif self.spitter:
            self.colony()
        else:
            self.armor()

    def build(self):
        self.body()
        self.face()
        for d,suffix in ((1,"L"),(-1,"R")):
            self.legs(d,suffix)
            self.arms(d,suffix)
        return self.mesh
