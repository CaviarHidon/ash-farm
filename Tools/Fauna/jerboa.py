"""Lantern-tail jerboa. Centimetres, +X towards the nose, toes at Z=0.

The long hind feet support the crouch. The small forepaws are held off the
ground, and the counterweight is swept to one side to read from above.
"""
from math import cos, sin, tau

from fauna_geo import ball, loft, shard, tube


def _colour(s, part, count, strips, colour):
    """Colour the last form's side quads without seams or overlapping decals."""
    g = s.groups[part]
    first = len(g.indices) - count*strips - 2
    for row in range(strips):
        for i in range(count):
            mat = colour(row, i)
            if mat not in g.slots:
                g.slots.append(mat)
            g.indices[first + row*count + i] = g.slots.index(mat)


def _shell(s, part, rings, colour):
    n = len(rings[0])
    vertices = [v for ring in rings for v in ring]
    faces = []
    for j in range(len(rings)-1):
        for i in range(n):
            a, b = n*j+i, n*j+(i+1)%n
            faces.append((a, b, b+n, a+n))
    faces.extend((tuple(reversed(range(n))), tuple(range(len(vertices)-n, len(vertices)))))
    s.prism(part, colour(0, 0), vertices, faces)
    _colour(s, part, n, len(rings)-1, colour)


def _body(s):
    s.pivot("Body", (0, 0, 0))
    # Broad pelvis tapering up into the neck. The pale bib wraps farther
    # around the ribs than the throat, breaking the outline in side view.
    profile = ((6, -5, 3, 4), (8, -5, 8, 8.8), (12, -4.7, 11.6, 10.8),
               (17, -3.8, 12.9, 11.5), (21, -2.5, 12.2, 10.6),
               (24.6, -.7, 10.6, 9.3), (27.8, 1.2, 9, 8.4),
               (30, 3.1, 7, 6.8), (31.7, 5, 4.4, 5))
    def pelt(j, i):
        a = min(i, 19-i)
        belly = (4, 4, 4, 3, 3, 3, 2, 2)[j]
        if a < belly:
            return "paper"
        if a < belly+1:
            return "straw"
        if a >= (9, 9, 8, 9, 8, 9, 8, 8)[j]:
            return "bark"
        return "carrot" if a >= 7 else "ochre"
    _shell(s, "Body", [[(cx+rx*cos(tau*i/20), ry*sin(tau*i/20), z) for i in range(20)]
                       for z, cx, rx, ry in profile], pelt)
    for d in (-1, 1):
        for j, (x, y, z) in enumerate(((-11, 5.2, 23), (-8.4, 6, 25), (-5.3, 6, 27))):
            shard(s, "Body", "ochre" if j == 1 else "carrot",
                  (x, d*y, z), (x-5, d*(y+1.6), z-2.6), 1.55, 1.9)
        for j in range(3):
            shard(s, "Body", "paper" if j != 1 else "straw",
                  (7.7, d*(2.1+j*1.8), 23.6), (9.7-j*.7, d*(2+j*2.5), 19+j*.4), 1.55, 1.1)


def _ear(s, part, d):
    # The ear cup has a recessed front, two rolled rims and a convex back.
    pivot = (5, d*6.2, 36.6)
    s.pivot(part, pivot)
    section = ((-.18, 0), (.24, .44), (.92, .67), (1, .82), (.35, 1),
               (-.46, .92), (-.86, .57), (-1, 0), (-.86, -.57), (-.46, -.92),
               (.35, -1), (1, -.82), (.92, -.67), (.24, -.44))
    rows = ((35, 5.2, 5.7, 1.7, 1.9), (38, 4.9, 6.8, 2.75, 2.6),
            (41, 4.3, 8, 3.7, 3.05), (45, 3.6, 9.8, 4.8, 3.25),
            (49, 2.6, 11.6, 5.1, 3), (52.5, 1.4, 13.1, 4.25, 2.5),
            (54.6, .4, 14, 2.85, 1.7), (55.7, -.5, 14.4, 1.25, .8))
    rings = [[(x+.92*a*h-d*.39*b*w, d*y+d*.39*a*h+.92*b*w, z)
              for a,b in section] for z,x,y,w,h in rows]
    def lining(j, i):
        a = min(i, 13-i)
        if j == 6:
            return "bark"
        if a < 2:
            return "carrot" if a == 1 or j >= 4 else "bark"
        if a < 4:
            return "paper" if j < 5 else "straw"
        if a == 4 or j == 5:
            return "bark"
        return "ochre"
    _shell(s, part, rings, lining)
    # Fine outer guard hairs and a luminous fleck on the rear of each pinna.
    for j in range(3):
        shard(s, part, "paper", (5.45, d*(6.6+j*.95), 38.8),
              (5.8-j*.22, d*(7.7+j*1.3), 42.7-j*.9), .61, .42)
    tube(s, part, "aether", [(-.18, d*9.2, 47.8), (-.43, d*10.3, 49),
                             (-.69, d*11.4, 50.3)], [.08, .37, .10], n=6)


def _eye(s, d):
    # Eyes set outboard for lateral vision. The narrow honey iris and two
    # offset glints remain distinct when viewed from the farm camera.
    r = (0, -6, d*48)
    def lens(mat, xyz, size, n=12, rings=6):
        x,y,z = xyz
        ball(s, "Head", mat, (x, d*y, z), size, r, n=n, rings=rings)
    lens("bark", (15.35, 8.05, 34.05), (1.95, 3.96, 3.51))
    lens("ink", (15.85, 8.6, 34.14), (1.85, 3.36, 3.18))
    lens("old_paint", (16.35, 9.15, 34), (1.5, 2.92, 2.78))
    lens("ink", (16.65, 9.46, 34.23), (1.46, 2.72, 2.59))
    lens("white", (17.9, 9.82, 35.38), (.45, .79, .74), 8, 4)
    lens("aether", (16.42, 10.98, 33.49), (.21, .32, .27), 8, 4)
    tube(s, "Head", "paper", [(11.8, d*9.1, 36.2), (13.8, d*8.9, 37.4),
                               (16, d*7.9, 37.6), (17.8, d*6.1, 36.8)],
         [.45, .72, .62, .12], n=7)


def _head(s):
    s.pivot("Head", (5, 0, 27.5))
    # Long taper into the whisker pads. The upper eye stripe runs back to
    # the ear while cheek pouches bulge beneath it.
    rows = [(-1.65, 0, 32.5, .45, .53), (-.8, 0, 32.5, 3.4, 3.6), (1.4, 0, 32.8, 7.1, 6.3),
            (5.1, 0, 32.65, 9.7, 8.1), (9.2, 0, 32.4, 10.5, 8.85),
            (13.2, 0, 32.2, 10.1, 8.15), (16.6, 0, 31.9, 8.4, 6.55),
            (19.6, 0, 31, 5.9, 4.55), (22.4, 0, 30.2, 3.65, 2.8),
            (23.9, 0, 30, 1.8, 1.5)]
    loft(s, "Head", "ochre", rows, n=20)
    def stripe(j, i):
        # Fold both sides about the vertical plane and count from the chin.
        a = min((i-15)%20, (14-i)%20)
        if a < (5 if j < 7 else 6):
            return "paper"
        if a < 7:
            return "bark"
        if a == 7:
            return "straw"
        if a == 9 and j < 5:
            return "carrot"
        return "ochre"
    _colour(s, "Head", 20, len(rows)-1, stripe)
    for d in (-1, 1):
        ball(s, "Head", "paper", (12.5, d*7.25, 29.35),
             (6.7, 4.55, 4.13), (0, -2, d*-18), n=14)
        for j in range(3):
            shard(s, "Head", "paper" if j else "straw", (11, d*10.3, 31-j*1.25),
                  (5-j*.75, d*(12.4-j*.55), 30.4-j*2), 1.4, 1.35)
        _eye(s, d)
        ball(s, "Head", "paper", (20.5, d*2.4, 29.1), (3.35, 2.55, 2.35), n=10, rings=6)
        tube(s, "Head", "bark", [(23.51, 0, 29.42), (23.39, d*1.18, 28.42),
                                 (22.69, d*2.55, 28.58)], [.14, .16, .055], n=5)
        for j in range(3):
            x,z = 21.8-.73*j, 28.9+.87*j
            tube(s, "Head", "canvas", [(x, d*4.1, z), (x+.75, d*7.2, z+.38*j),
                 (x-1.4, d*12.5, z+.6*j-.3), (x-4-j, d*(17+j), z+1.45*j-1.6)],
                 [.16, .135, .105, .045], n=5)
    ball(s, "Head", "ink", (23.94, 0, 30.6), (1.3, 2.1, 1.18), n=10, rings=5)
    ball(s, "Head", "bone", (24.72, .21, 31.28), (.25, .7, .16), n=8, rings=4)
    for d in (-1, 0, 1):
        shard(s, "Head", "carrot" if not d else "ochre", (10.2, d*1.5, 40.2),
              (5.2, d*3.7, 42.9-abs(d)*1.4), 1.5, 1.03)


def _forepaw(s, part, d):
    p = (5.85, d*6.55, 23.6)
    s.pivot(part, p)
    tube(s, part, "ochre", [p, (5.8, d*8.1, 21.35), (4.4, d*8.7, 18.9),
         (6.5, d*7.7, 18.1), (9.1, d*5.4, 17.6), (11, d*3.5, 18.15)],
         [2.5, 2.57, 2.18, 1.97, 1.62, 1.14], n=9)
    _colour(s, part, 9, 5, lambda j,i: "paper" if j >= 3 else "straw" if j == 2 else "ochre")
    ball(s, part, "paper", (11.24, d*2.98, 18.12), (1.84, 1.49, 1.35), n=9, rings=5)
    for j in (-1, 0, 1):
        tube(s, part, "bone", [(11.8, d*(2.87+.74*j), 18.36),
             (13.28-.18*abs(j), d*(2.32+.81*j), 18.1), (13.57-.2*abs(j), d*(2.02+.91*j), 17.12)],
             [.48, .43, .185], n=6)


def _hindleg(s, part, d):
    s.pivot(part, (-6, d*8.2, 17.5))
    # Muscular upper thigh, folded shin, long suspended heel and splayed toes.
    rows = [(-14.85, d*7.6, 15, .45, .66), (-14.3, d*8, 15, 1.7, 3.4), (-12, d*8.6, 15.4, 4.4, 7.2),
            (-8, d*9.2, 15.6, 5.65, 9), (-4.5, d*9.55, 15.3, 6, 9.4),
            (-.5, d*9.8, 14.55, 5.45, 8.5), (3, d*9.9, 13.9, 4.35, 6.25),
            (5.7, d*9.5, 13.4, 2.6, 3.85), (6.6, d*9.4, 13, 1.55, 1.8), (6.93, d*9.35, 12.95, .49, .61)]
    loft(s, part, "ochre", rows, n=16)
    def hip(j, i):
        a = min((i-12)%16, (11-i)%16)
        if a < 2:
            return "paper"
        if (j, a) in ((2, 6), (2, 7), (3, 5), (3, 6), (4, 4), (4, 5), (5, 3)):
            return "paper"
        if a == 2 or j >= 6:
            return "straw"
        return "carrot" if j < 3 else "ochre"
    _colour(s, part, 16, len(rows)-1, hip)
    tube(s, part, "straw", [(3, d*10.2, 13.9), (-2, d*11.55, 9.6), (-7.6, d*11.7, 6.3),
         (-11.25, d*11.6, 4.4)], [3.35, 3.55, 2.71, 2.22])
    loft(s, part, "paper", [(-13.3, d*11.6, 4.3, 1, 1.15), (-11, d*11.6, 3.9, 2.33, 2.42),
         (-6.7, d*11.4, 3.3, 2.36, 2.16), (1.4, d*10.52, 2.1, 2.5, 2.08),
         (6, d*10.2, 1.75, 2.95, 1.75), (8.1, d*10.31, 1.6, 2.61, 1.58)])
    for j in (-1, 0, 1):
        tip = 13.45 - abs(j)*1.65
        width = 10.36+2.26*j
        loft(s, part, "bone", [(6.7, d*(10.28+j*1.62), 1.58, 1, 1.13),
             (8.56, d*(10.28+j*1.89), 1.39, 1.19, 1.39),
             (tip-1.55, d*width, 1.1, 1.02, 1.1), (tip, d*width, .82, .64, .68)], n=8)
        shard(s, part, "bark", (tip-.25, d*width, .95), (tip+1.14, d*(width+.26*j), .27), .67, .62)


def _tail(s):
    # The dark terminal fan silhouettes a cyan core in both daylight and dusk.
    points = [(-13, 0, 15.1), (-18, 0, 13.1), (-23, -.75, 10.2), (-28, -2.1, 8.1),
              (-34, -3.7, 7.7), (-40, -4.7, 9.2), (-46, -4.5, 12.6),
              (-50, -3.25, 15.3), (-52.7, -1.9, 16.8), (-54, -1.15, 17.3), (-59, 2.15, 18.45)]
    s.pivot("Tail", points[0])
    tube(s, "Tail", "bark", points, [3, 2.26, 1.61, 1.27, 1.14, 1.06, 1.27, 1.58, 1.71, 1.82, 1.7], n=10)
    def tail_stripe(j, i):
        if j == 8:
            return "aether"
        if j >= 7:
            return "ink"
        if i in (0, 4, 5, 9):
            return "paper"
        return "carrot" if j < 2 else "bark"
    _colour(s, "Tail", 10, len(points)-1, tail_stripe)
    start = (-54, -1.05, 17.36)
    for i in range(9):
        a = tau*i/9
        k = 4.8 if i%2 else 5.5
        tip = (-66.4+k*.52*cos(a)+1.1*(i%2), 6.9+k*.86*cos(a), 19.2+k*sin(a))
        mid = (-59.2+1.34*cos(a), 2.6+2.2*cos(a), 18.95+2.55*sin(a))
        tube(s, "Tail", "jade" if i%3 == 1 else "ink", [start, mid, tip], [1.2, 1.57, .09], n=6)
    tube(s, "Tail", "aether", [(-57.7, 1.6, 18.4), (-62.1, 4, 19.5),
         (-66, 6.9, 19.55), (-71, 9.4, 19)], [1.05, 2.95, 2.28, .12], n=9)
    for j in (-1, 1):
        shard(s, "Tail", "paper", (-61.6, 4, 19.6+j*2.15),
              (-68.7, 8.7, 19.6+j*2.9), .9, .96)


def build(s):
    _body(s)
    _head(s)
    _tail(s)
    for suffix, d in (("L", 1), ("R", -1)):
        _ear(s, "Ear"+suffix, d)
        _forepaw(s, "F"+suffix, d)
        _hindleg(s, "B"+suffix, d)
