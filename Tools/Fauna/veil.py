"""Veil, the basin's eclipse ray. Joint coordinates are centimetres in rest pose."""
from math import cos, sin, tau

from fauna_geo import ball, loft, shard, tube
from station_geometry import add, mul, sub


def whisker(s, key, mat, points, widths, thickness=.35, n=8):
    """Broad at the root, with a sharpened, leaf-like cross section."""
    tube(s, key, mat, points, [(w, w*thickness) for w in widths], n)


def ripple(path, radii):
    """Round flexible tissue between controls while keeping all attachment points."""
    knots = [(*p, r) for p, r in zip(path, radii)]
    positions, widths = [], []
    for i, (a, b) in enumerate(zip(knots, knots[1:])):
        left = mul(sub(b, knots[max(i-1, 0)]), .5)
        right = mul(sub(knots[min(i+2, len(knots)-1)], a), .5)
        for t in (0, 1/3, 2/3):
            u = 1-t
            q = add(add(mul(a, u*u*(1+2*t)), mul(b, t*t*(1+2*u))),
                    sub(mul(left, u*u*t), mul(right, t*t*u)))
            positions.append(q[:3])
            widths.append(q[3])
    return positions+[path[-1]], widths+[radii[-1]]


def veil_wing(s, sign, side, distal):
    key = ('Tip' if distal else 'Wing')+side
    # Span, leading and trailing edges, ridge height, thickness and trailing droop.
    # Both lobes overlap around the flexion line at span 645.
    if distal:
        s.pivot(key, (-58, sign*645, 109))
        rows = [(617, 101, -241, 110, 26, -65), (679, 51, -258, 111, 37, -88),
                (781, -51, -310, 96, 30, -103), (878, -174, -375, 69, 24, -97),
                (960, -303, -464, 34, 16, -78), (1035, -440, -539, -12, 11, -37),
                (1100, -602, -611, -36, 3, -7)]
    else:
        s.pivot(key, (63, sign*155, 11))
        rows = [(91, 292, -282, 11, 59, -45), (190, 322, -295, 18, 81, -83),
                (290, 318, -268, 51, 74, -114), (392, 285, -231, 79, 66, -119),
                (492, 232, -207, 105, 54, -109), (581, 155, -218, 114, 47, -98),
                (672, 51, -261, 110, 36, -89)]

    chord = (0, .095, .24, .42, .62, .85, 1)
    relief = (0, .63, 1, .93, .65, .27, 0)
    contour = list(zip(chord, relief)) + list(zip(chord, [-r*.72 for r in relief]))[-2:0:-1]

    def pos(i, u, height, lift=0):
        y, front, back, z, h, sag = rows[i]
        return (front+(back-front)*u, y*sign, z+h*height+sag*u+lift)

    rings = [[pos(j, u, h) for u, h in contour] for j in range(len(rows))]
    finish = ['jade', 'ink', 'eclipse', 'ink', 'eclipse', 'geode',
              'ink', 'eclipse', 'geode', 'eclipse', 'ink', 'jade']
    mesh = s.groups[key]
    n = len(contour)
    mesh.vertices.extend(p for loop in rings for p in loop)

    def surface(mat, face):
        if mat not in mesh.slots:
            mesh.slots.append(mat)
        mesh.faces.append(tuple(face if sign == 1 else face[::-1]))
        mesh.indices.append(mesh.slots.index(mat))

    for j in range(len(rows)-1):
        for i in range(n):
            a, b = j*n+i, j*n+(i+1) % n
            surface(finish[i], [a, a+n, b+n, b])
    surface('ink', list(range(n)))
    surface('ink', list(range(n*(len(rows)-1), n*len(rows)))[::-1])

    # Two vascular trees follow the curved upper and lower surfaces. Each split
    # is anchored to a rib so it stays on that membrane as the terminal lobe flexes.
    for face in (1, -1):
        def vein(i, j):
            return pos(i, chord[j], relief[j]*(1 if face == 1 else -.72), face*1.3)

        trace = [vein(i, 2) for i in range(7)]
        tube(s, key, 'lilac' if distal else 'aether', trace,
             [3.5, 4.3, 3.7, 3, 2.6, 2, .55] if distal else [4, 6.5, 5.5, 4, 4, 3, 2], n=6)
        for i in (1, 3, 5):
            width = (4.4-i*.45) * (.65 if distal else 1)
            points = [vein(i, 2), vein(i, 3), vein(i+1, 4), vein(i+1, 5)]
            tube(s, key, 'aether', points, [width, width*.86, width*.51, .42], n=6)
            tube(s, key, 'lilac', [points[1], vein(i, 4), vein(i, 5)],
                 [width*.85, width*.55, .45], n=6)
            if i < 5:
                ball(s, key, 'aether', points[1], (width*2.2, width*1.38, width), n=7, rings=4)
        for i in range(1, 5):
            tube(s, key, 'jade' if i % 2 else 'geode',
                 [vein(i, 0), vein(i, 1), vein(i, 2), vein(i+1, 3)],
                 [2, 10 if distal else 16, 6, 1], n=6)
    # Deep cuts between trailing barbs keep the outline legible from below.
    for i in range(1, 6):
        y, _, b, z, _, sag = rows[i]
        length = 308-i*37 if distal else 160+i*18
        reach = 111-i*8 if distal else 63+i*7
        a = pos(i, .55, -.22)
        p = (b-7, sign*(y+reach*.34), z+sag-3)
        q = (b-length*.56, sign*(y+reach*.73), z+sag-23)
        tip = (b-length, sign*(y+reach), z+sag+13-14*(i % 2))
        w = (63-i*5 if distal else 69-i*2)
        whisker(s, key, 'eclipse' if i % 2 else 'ink', [a, p, q, tip],
                [w*.75, w, w*.5, .83], .29, 6)
        tube(s, key, 'geode' if i % 2 else 'jade', [add(p, (0, 0, -w*.22)),
             add(q, (0, 0, -w*.12)), tip], [w*.14, w*.11, .69], n=6)
        tube(s, key, 'lilac' if i % 2 else 'aether', [add(p, (0, 0, -w*.315)),
             add(q, (0, 0, -w*.2)), tip], [2.4, 1.7, .23], n=5)


def photophore(s):
    """A tilted ventral organ. Nested lobes shelter a recessed, eclipsed pupil."""
    key = 'Body'
    c, d = cos(.45), sin(.45)

    def organ(r, angle, depth):
        u, v = r*cos(angle), r*sin(angle)
        return (63+c*u+d*depth, -v, -101+d*u-c*depth)

    # Ordered from basal tissue to the aperture. The lip curls back towards
    # the thorax inside the two concentric luminous bands.
    profile = [(99, -89), (163, -23), (156, 9), (139, 30), (130, 34), (119, 33),
               (105, 42), (91, 44), (82, 40), (76, 38), (60, 24), (40, 34), (23, 38)]
    hues = ['ink', 'eclipse', 'jade', 'aether', 'ink', 'eclipse', 'geode',
            'lilac', 'jade', 'ink', 'geode', 'eclipse']
    n = 48
    loops = [[organ(r, i*tau/n, h) for i in range(n)] for r, h in profile]
    for j, (a, b) in enumerate(zip(loops, loops[1:])):
        for i in range(n):
            mat = 'ink' if j in (3, 7) and i % 12 == j else hues[j]
            k = (i+1) % n
            s.prism(key, mat, [a[i], a[k], b[k], b[i]], [(0, 1, 2, 3)])
    for loop, h, forward in ((loops[0], -93, False), (loops[-1], 38, True)):
        fan = [(i, (i+1) % n, n) for i in range(n)]
        s.prism(key, 'ink', loop+[organ(0, 0, h)], fan if forward else [f[::-1] for f in fan])
    for i in range(12):
        angle = i*tau/12
        tube(s, key, 'jade' if i % 2 else 'eclipse',
             [organ(173, angle-.07, -17), organ(150, angle, 16),
              organ(142, angle+.19, 26), organ(134, angle+.33, 30)],
             [15, 17, 9, .9], n=6)
        tube(s, key, 'lilac' if i % 2 else 'aether',
             [organ(112, angle, 39), organ(101, angle+.15, 44), organ(93, angle+.19, 44)],
             [.75, 3.7, .45], n=6)
    for sign in (-1, 1):
        tube(s, key, 'aether', [organ(33, sign*1.57, 38), organ(15, sign*1.57, 40),
                                organ(0, 0, 41)], [.5, 4, 5], n=7)


def head(s):
    key = 'Head'
    s.pivot(key, (225, 0, 4))
    loft(s, key, 'eclipse', [(164, 0, 15, 115, 59), (251, 0, 14, 193, 83),
                              (320, 0, 2, 212, 95), (391, 0, -5, 180, 81),
                              (450, 0, -19, 130, 67), (493, 0, -38, 70, 34),
                              (519, 0, -60, 11, 9)], n=14)
    whisker(s, key, 'ink', [(250, 0, 87), (362, 0, 88), (455, 0, 37), (526, 0, -64)],
            [42, 78, 47, 2], .43)
    tube(s, key, 'lilac', [(276, 0, 115), (363, 0, 122), (400, 0, 107), (474, 0, 43),
                           (509, 0, -18)], [1, 7, 6, 4, .4], n=7)
    # An arched lower jaw and the two cheek scythes frame the mouth.
    whisker(s, key, 'ink', [(247, 0, -44), (321, 0, -86), (405, 0, -122), (498, 0, -110)],
            [100, 120, 75, 3], .32)
    for sign in (1, -1):
        def p(x, y, z):
            return (x, y*sign, z)

        # Curled, open coronet. The fissures stop short of the matte tips.
        for j in range(3):
            base = p(318-24*j, 58+55*j, 65-j*12)
            bend = p(273-67*j, 91+89*j, 154-j*26)
            arc = p(318-52*j, 116+101*j, 225-j*28)
            tip = p(448-49*j, 85+155*j, 279-j*34)
            tube(s, key, 'ink' if j != 1 else 'eclipse', [base, bend, arc, tip],
                 [(43, 50), (31, 40), (17, 26), (1.1, 1.7)], n=7)
            tube(s, key, 'jade' if j != 1 else 'geode',
                 [add(base, p(12, 22, 0)), add(bend, p(0, 26, 0)),
                  add(arc, p(0, 17, 0)), tip], [17, 14, 9, .7], n=6)
            tube(s, key, 'aether' if j != 1 else 'lilac',
                 [add(base, p(16, 32, 0)), add(bend, p(0, 39, 2)),
                  add(arc, p(3, 25, 2)), add(mul(add(arc, tip), .5), p(0, 14, 0))],
                 [1, 4, 3.8, .3], n=6)
        tube(s, key, 'jade', [p(263, 192, 38), p(359, 201, 33), p(422, 161, 29),
                              p(478, 88, 11), p(510, 32, -28)],
             [4, 22, 19, 11, 1.6], n=6)
        tube(s, key, 'geode', [p(490, 30, -108), p(414, 53, -130), p(313, 89, -96),
                               p(239, 94, -65)], [2, 19, 24, 5], n=6)
        tube(s, key, 'lilac', [p(479, 32, -116), p(411, 60, -144), p(309, 104, -110),
                               p(242, 97, -67)], [.5, 4.5, 3, .8], n=6)
        for j, (x, y, z, r, yaw) in enumerate([(462, 110, -24, 28, 37),
                                                 (406, 168, -15, 20, 56),
                                                 (362, 194, -13, 14, 74)]):
            ctr = p(x, y, z)
            n = p(cos(yaw*tau/360), sin(yaw*tau/360), -.18)
            for mat, shift, radii in [('ink', 0, (.85, 1.54, 1.18)),
                                      ('aether' if j == 0 else 'lilac', .54, (.55, 1.19, .72)),
                                      ('ink', .91, (.26, .28, .76))]:
                ball(s, key, mat, add(ctr, mul(n, shift*r)), mul(radii, r),
                     rot=(sign*16, 10, sign*yaw), n=11, rings=6)
        tube(s, key, 'ink', [p(298, 142, -31), p(352, 202, -82),
                             p(445, 199, -146), p(550, 128, -126)],
             [(41, 45), (36, 31), (21, 17), (1.4, 1.4)], n=7)
        tube(s, key, 'lilac', [p(326, 207, -76), p(346, 235, -86),
                               p(442, 215, -151), p(487, 185, -143)], [1, 4, 3, .4], n=6)
        for i in range(5):
            x, y = 383+22*i, 98-12*i
            shard(s, key, 'bone', p(x, y, -57), p(x+16, y-5, -94-7*(i % 2)), 10, 7)
            shard(s, key, 'jade', p(x-8, y-9, -113), p(x+3, y-10, -86), 8, 6)


def feeler(s, sign, side):
    key = 'Tendril'+side
    root = (218, sign*169, -46)
    s.pivot(key, root)
    path = [root, (228, sign*228, -126), (156, sign*280, -229),
            (57, sign*292, -293), (-105, sign*284, -313),
            (-211, sign*309, -357), (-272, sign*362, -430)]
    radii = [25, 21, 13, 9, 7, 5, 3]
    tube(s, key, 'ink', *ripple(path, radii), n=8)
    lights = [add(pt, (0, sign*r*.88, -r*.34)) for pt, r in zip(path, radii)]
    tube(s, key, 'aether', *ripple(lights, [2, 4.7, 3.6, 3.1, 2.5, 1.7, .9]), n=6)
    for j in range(1, 4):
        q = path[j]
        r = radii[j]
        ball(s, key, 'jade', q, (r*1.37, r*1.4, r*1.3), n=7, rings=4)
        shard(s, key, 'geode', q, add(q, (-82, sign*43, -14)), 12, 15)
    q = path[-1]
    ball(s, key, 'lilac', q, (12, 10, 25), rot=(0, 31, 0), n=8, rings=5)
    for d in (-1, 1):
        tube(s, key, 'jade', [path[-2], add(q, (20, d*17, 16)),
                              add(q, (-10, d*17, -21)), add(q, (-45, d*7, -38))],
             [3, 7.2, 5, .8], n=6)


def tail(s):
    s.pivot('Tail', (-326, 0, 0))
    path = [(-268, 0, 5), (-438, 0, -5), (-602, 0, 7), (-770, 0, 44),
            (-913, 0, 53), (-1030, 0, 32), (-1152, 0, 8)]
    tube(s, 'Tail', 'eclipse', path, [(76, 63), (56, 35), (29, 24), (19, 16),
                                    (15, 11), (9, 7), (1, .7)], n=10)
    for sign in (-1, 1):
        tube(s, 'Tail', 'aether', [add(q, (0, sign*w, -h)) for q, w, h in
                                    zip(path, (56, 41, 24, 16, 13, 7, 1), (42, 23, 14, 8, 5, 4, 0))],
             [1, 6.6, 4.7, 3, 2.5, 2, .45], n=6)
        whisker(s, 'Tail', 'ink', [path[4], (-976, sign*47, 51),
                (-1063, sign*83, 80), (-1110, sign*104, 129)], [10, 39, 21, 1], .52)
        tube(s, 'Tail', 'lilac', [path[4], (-977, sign*51, 36),
             (-1064, sign*82, 69), (-1110, sign*104, 129)], [.45, 4, 3, .45], n=6)


def build(s):
    s.pivot('Body', (0, 0, 0))
    loft(s, 'Body', 'ink',
         [(-410, 0, -8, 39, 25), (-328, 0, -2, 116, 56),
          (-222, 0, 0, 169, 83), (-105, 0, 1, 215, 99),
          (14, 0, 4, 246, 116), (132, 0, 9, 240, 123),
          (219, 0, 11, 210, 97), (305, 0, -3, 148, 45)], n=16)
    photophore(s)
    for i in range(7):
        x, z = 200-i*76, 98+29*cos((i-1)*.6)-i*4
        w = 103-8*i
        whisker(s, 'Body', 'eclipse' if i % 2 else 'ink',
                [(x, 0, z-26), (x-33, 0, z), (x-137, 0, z+24)],
                [w*.73, w, 2], .45)
        shard(s, 'Body', 'jade', (x-19, 0, z+8), (x-123, 0, z+78-i*5), 19, 26)
    for sign, side in ((1, 'L'), (-1, 'R')):
        for i in range(5):
            x, y = 75-i*70, sign*(181-i*13)
            tube(s, 'Body', 'jade' if i % 2 else 'geode',
                 [(x, y*.32, 85), (x-24, y, 37), (x-76, y-7*sign, -60),
                  (x-176, y*.69, -112)], [20, 47, 29, 1.6], n=7)
            tube(s, 'Body', 'lilac', [(x-70, y*1.14, -39),
                 (x-77, y*1.08, -67), (x-130, y*.85, -97)], [1.1, 5, .4], n=6)
        # Paired branchial fans taper into the keel immediately behind the moon.
        for i in range(4):
            x = -80-55*i
            tube(s, 'Body', 'geode', [(x, sign*132, -70+i*6),
                 (x-41, sign*82, -104+i*11), (x-114, sign*3, -91+i*11)],
                 [20, 23, 5], n=6)
            tube(s, 'Body', 'aether' if i == 0 else 'lilac',
                 [(x-8, sign*139, -86+i*6), (x-40, sign*93, -124+i*11),
                  (x-84, sign*39, -111+i*11), (x-114, sign*3, -93+i*11)],
                 [.6, 4.1, 1.7, .35], n=6)
        veil_wing(s, sign, side, False)
        veil_wing(s, sign, side, True)
        feeler(s, sign, side)
    head(s)
    tail(s)
