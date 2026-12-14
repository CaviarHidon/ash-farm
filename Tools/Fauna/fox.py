"""Ember-eared fox. All sections and joint anchors are in rest-pose centimetres."""
from math import cos, sin, tau

from fauna_geo import ball, tube
from station_geometry import add, sub, mul, outward


def skin(s, part, rows, coat, upright=False):
    """Continuous rings, with paired flank markings painted into the topology."""
    mesh = s.groups[part]
    n = 12
    base = len(mesh.vertices)

    def face(mat, *ids):
        if mat not in mesh.slots:
            mesh.slots.append(mat)
        mesh.faces.append(tuple(base + i for i in ids))
        mesh.indices.append(mesh.slots.index(mat))

    for j, (x, y, z, a, b) in enumerate(rows):
        for k in range(n):
            u, v = a*sin(k*tau/n), b*cos(k*tau/n)
            mesh.vertices.append((x+u, y+v, z) if upright else (x, y+u, z+v))
        if not j:
            continue
        palette = coat[j-1]
        for i in range(n):
            a = (j-1)*n + i
            b = (j-1)*n + (i+1) % n
            mat = palette if isinstance(palette, str) else palette[min(i, n-i-1)]
            face(mat, a, a+n, b+n, b)
    for ring, ids in ((0, range(n)), (-1, reversed(range(n)))):
        mat = coat[ring]
        face(mat if isinstance(mat, str) else mat[-1 if ring else 0],
             *((len(rows)-1 if ring else 0)*n+i for i in ids))


def plume(s, part, mat, start, tip, side, height):
    """A swept, ridged guard hair or scale, with its broad face toward height."""
    axis = sub(tip, start)
    shoulder = add(start, mul(axis, .32))
    verts = [sub(start, mul(side, .55)), add(start, mul(side, .55)),
             add(shoulder, side), tip, sub(shoulder, side),
             add(shoulder, height), sub(shoulder, mul(height, .65))]
    faces = []
    c = add(start, mul(axis, .37))
    for i in range(5):
        for j in (5, 6):
            faces.append(outward(verts, [i, (i+1) % 5, j], c))
    s.prism(part, mat, verts, faces)


def pinna(s, part, sign):
    # The ear has a real hollow. Four coloured ramps surround the central cup.
    root = (42, sign*6.4, 80)
    s.pivot(part, root)
    rim = [(-4, -2), (3, -2), (8, 3), (11, 10), (11.6, 18),
           (10.4, 24), (9.1, 26), (6.6, 24.4), (1, 19), (-3.6, 12), (-5, 5)]
    mid = (3.5, 10)

    def pin(u, h, depth):
        return (root[0]+depth-.32*u-.118*h, sign*(6.4+u), 80+h)

    rings = []
    for factor, depth in [(.6, -3.6), (1, .8), (.89, 2.05), (.76, 1.7), (.49, -.7)]:
        rings.append([pin(mid[0]+factor*(u-mid[0]), mid[1]+factor*(h-mid[1]), depth)
                      for u, h in rim])
    n = len(rim)
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            k = (i+1) % n
            crown = 4 <= i <= 7
            mat = (('ink' if crown else 'bark'), 'ink', 'enamel',
                   ('oxblood' if crown else 'bark'))[j]
            verts = [a[i], a[k], b[k], b[i]]
            s.prism(part, mat, verts, [(0, 1, 2, 3) if sign > 0 else (3, 2, 1, 0)])
    for ring, depth, normal, mat in [(rings[0], -5.3, -1, 'carrot'),
                                     (rings[-1], -1.6, 1, 'oxblood')]:
        fan = [(n, i, (i+1) % n) for i in range(n)]
        s.prism(part, mat, ring+[pin(*mid, depth)],
                fan if normal*sign > 0 else [f[::-1] for f in fan])
    # Swept sensory vanes recessed within the bowl.
    for i in range(3):
        u, h = -.4+2.25*i, 4.4+.38*i
        tube(s, part, 'aether' if i == 1 else 'amber_arc',
             [pin(u, h, .85), pin(u+.45, h+3.8, -.18),
              pin(u+1.7, h+7.1, -.26), pin(u+2.9, h+9.2, .06)],
             [.19, .33, .24, .05], n=6)
    plume(s, part, 'enamel', pin(0, 1, 2), pin(3, 6, 1),
          (0, 1.8, 0), (.95, 0, 0))


def face(s):
    s.pivot('Head', (39, 0, 68))
    tawny = ('carrot', 'carrot', 'ochre', 'ochre', 'enamel', 'enamel')
    mask = ('carrot', 'ochre', 'ink', 'bark', 'enamel', 'enamel')
    jaw = ('ochre', 'ochre', 'enamel', 'enamel', 'enamel', 'enamel')
    skin(s, 'Head', [(34, 0, 73, 4, 4), (39, 0, 74, 9, 9.5),
                     (45, 0, 74, 11.1, 10.7), (50, 0, 74, 10.2, 9.6),
                     (54, 0, 73.7, 8.3, 7.6), (57, 0, 72, 5.8, 5.1),
                     (61, 0, 71, 4.3, 3.8), (66, 0, 71, 2.65, 2.55)],
         [tawny, tawny, tawny, mask, mask, jaw, jaw])
    ball(s, 'Head', 'ink', (66, 0, 72), (1.85, 3, 1.75), n=10, rings=5)
    for sign, side in ((1, 'L'), (-1, 'R')):
        pinna(s, 'Ear'+side, sign)
        ball(s, 'Head', 'rubber', (67.33, sign*1.38, 72.1), (.45, .75, .56), n=7, rings=4)
        # Almond eyes face obliquely forward, with dark canthi and a narrow pupil.
        rotation = (sign*14, -4, sign*53)
        normal = (.593, sign*.784, .18)
        socket = (53.27, sign*7.35, 76.1)
        for mat, d, radii in [('ink', 0, (1, 3.1, 1.64)),
                              ('old_paint', .69, (.65, 1.65, 1.35)),
                              ('ink', 1.09, (.34, .52, 1.19))]:
            ball(s, 'Head', mat, add(socket, mul(normal, d)), radii, rot=rotation, n=10, rings=6)
        ball(s, 'Head', 'aether', add(add(socket, mul(normal, 1.36)), (0, 0, .55)),
             (.23, .23, .23), n=6, rings=4)
        tube(s, 'Head', 'ink', [(55.2, sign*6.0, 75.3), (52, sign*9, 76.6),
                                (49, sign*10.3, 77.8), (46, sign*10.85, 78.2)],
             [.38, .95, .73, .08], n=7)
        tube(s, 'Head', 'enamel', [(55, sign*4.2, 78.4), (52, sign*7, 79.2),
                                   (50, sign*8.3, 79.9)],
             [.09, .88, .18], n=7)
        plume(s, 'Head', 'enamel', (51, sign*7.65, 71.4), (35, sign*15, 69),
              (0, 0, 3.34), (0, sign*2.96, 0))
        plume(s, 'Head', 'ochre', (50, sign*9.1, 75), (35, sign*14.6, 73.4),
              (0, 0, 2.2), (0, sign*2.25, 0))
        plume(s, 'Head', 'bone', (48, sign*7.9, 68), (37, sign*11.45, 63.2),
              (0, 0, 2.7), (0, sign*2, 0))
        tube(s, 'Head', 'ink', [(55, sign*6.84, 70.8), (58, sign*5.04, 69.8),
                                (62, sign*3.75, 69.52), (66, sign*2.42, 69.95),
                                (66.1, 0, 70.31)],
             [.12, .51, .47, .31, .22], n=6)


def limbs(s, sign, side):
    front, hind = 'F'+side, 'B'+side
    a, b = 8.55*sign, 9.1*sign
    s.pivot(front, (25, a, 53))
    s.pivot(front+'L', (20, a, 32))
    s.pivot(hind, (-24, b, 51))
    s.pivot(hind+'L', (-17, b, 33))
    skin(s, front, [(20, a, 29.2, 2.4, 2.6), (20, a, 33, 4.9, 3.6),
                    (23, a, 41, 6.3, 4.9), (25, a, 51, 7.7, 5.8),
                    (23, a*.94, 57, 6, 4.5), (21, a*.92, 61, 1.9, 1.8)],
         ['ochre', 'carrot', 'carrot', 'ochre', 'ochre'], True)
    skin(s, hind, [(-17, b, 29.9, 3.2, 2.9), (-18, b, 35, 6.65, 4.4),
                   (-22.7, b, 44, 10.2, 6), (-24, b, 50, 10.1, 6),
                   (-25, b*.8, 56, 7.5, 4.5), (-25, b*.68, 60.2, 3.6, 2.65)],
         ['ochre', 'carrot', 'carrot', 'ochre', 'ochre'], True)
    skin(s, front+'L', [(25.3, a, 2, 2.9, 2.45), (23.1, a, 8.1, 2.25, 2.08),
                        (23.8, a, 11.5, 2.52, 2.24), (23.3, a, 20.2, 2.46, 2.17),
                        (22, a, 25.4, 3.27, 3), (20, a, 31.4, 4, 3.36),
                        (20, a, 34.7, 2, 2)],
         ['ink', 'ink', 'ink', 'bark', 'ochre', 'ochre'], True)
    skin(s, hind+'L', [(-28, b, 2, 2.8, 2.25), (-31, b, 11.8, 2, 1.9),
                       (-32.2, b, 16, 2.8, 2.58), (-30.6, b, 18.8, 3.6, 2.72),
                       (-25, b, 24.2, 5.15, 3.25), (-20.3, b, 30.2, 5.76, 3.87),
                       (-17.2, b, 35, 3.8, 3.22)],
         ['ink', 'ink', 'bark', 'bark', 'ochre', 'ochre'], True)
    for leg, x, y in ((front+'L', 25, a), (hind+'L', -28, b)):
        skin(s, leg, [(x+1, y, 0, 4.1, 3.2), (x+1.1, y, 1.72, 4.78, 3.5),
                      (x+.4, y, 3.55, 3.88, 3.2), (x-1, y, 5, 2.49, 2.4)],
             ['ink', 'ink', 'ink'], True)
        for i in (-1, 0, 1):
            ball(s, leg, 'bark', (x+4.5-.7*abs(i), y+2.04*i, 1.35),
                 (2.45, 1.21, 1.3), n=8, rings=4)


def build(s):
    s.pivot('Body', (0, 0, 0))
    # The abdomen tucks up between the rib cage and the powerful hindquarters.
    flank = ('bark', 'ochre', 'carrot', 'ochre', 'straw', 'enamel')
    chest = ('bark', 'ochre', 'carrot', 'ochre', 'enamel', 'enamel')
    skin(s, 'Body', [(-37, 0, 51, 3.5, 5.4), (-32, 0, 51, 9.75, 10),
                     (-24, 0, 51, 12, 11.5), (-13, 0, 50.7, 10.2, 10.2),
                     (-5, 0, 49.4, 9.65, 11.4), (7, 0, 48.3, 12.6, 14.6),
                     (17, 0, 48.85, 13.52, 16.3), (26, 0, 49.61, 12.43, 15.44),
                     (32, 0, 50.9, 9.71, 12.49), (36, 0, 52, 3.1, 6.2)],
         [flank]*5 + [chest]*4)
    skin(s, 'Body', [(28, 0, 41, 6.2, 5.8), (26.8, 0, 54, 11.5, 10.25),
                     (32.5, 0, 63, 11.65, 11.31), (38.2, 0, 69, 10.41, 10.11),
                     (40, 0, 75, 6.2, 6)],
         [('ochre', 'enamel', 'enamel', 'ochre', 'carrot', 'ochre')]*4, True)
    for i in range(4):
        plume(s, 'Body', 'enamel' if i%2 == 0 else 'canvas',
              (44-2.35*i, 0, 66-5*i), (42.6-2.3*i, 0, 53-5*i),
              (0, 7.52-i*.49, 0), (4.22, 0, 0))
    # Overlapping dorsal guard plates follow the ridge down to the hips.
    for i, (x, z) in enumerate([(34, 70), (29, 65.7), (22, 63.8), (14, 62.9),
                                 (6, 61.5), (-3, 59.55), (-11, 59.9), (-19, 61.1)]):
        plume(s, 'Body', 'ink' if i % 2 == 0 else 'bark', (x, 0, z),
              (x-15, 0, z+(1.6 if i < 2 else 3.53)), (0, 5.9, 0), (0, 0, 3.62))
    for sign, side in ((1, 'L'), (-1, 'R')):
        limbs(s, sign, side)
        for i, (x, y, z) in enumerate([(34, 6.63, 67), (26, 7.3, 61.5),
                                       (17, 8, 60), (8, 7.6, 58.6)]):
            plume(s, 'Body', 'ink' if i % 2 else 'jade', (x, sign*y, z),
                  (x-13, sign*(y+6.5), z-4.83), (0, sign*2.67, -2.81),
                  (0, sign*2.57, 2.9))
        for i in range(3):
            tube(s, 'Body', 'aether', [(31.7-3.1*i, sign*9.91, 64.85-2*i),
                                        (29.8-3.52*i, sign*11.48, 63.45-2*i),
                                        (27.1-3.96*i, sign*12.39, 62.1-2*i)],
                 [.12, .39, .09], n=6)
    s.pivot('Tail', (-33, 0, 53))
    brush = ('bark', 'carrot', 'carrot', 'ochre', 'straw', 'bone')
    skin(s, 'Tail', [(-100, 3, 30.5, .54, .63), (-96, 3.57, 28, 3.9, 4.5),
                     (-88.26, 4.43, 26, 7.26, 8.61), (-83.35, 4.79, 25.41, 8.48, 10.47),
                     (-76, 5.11, 26.1, 9.69, 11.56), (-67, 5, 28, 9.66, 12),
                     (-57, 3.52, 33.8, 9.2, 11.38), (-49, 2.2, 42.78, 7.1, 10.4),
                     (-41, .76, 49.84, 6.72, 8.23), (-33, 0, 53, 5, 6.16),
                     (-30, 0, 53.5, 3, 3)],
         ['enamel', 'enamel', 'canvas', 'ink']+[brush]*6)
    for sign in (-1, 1):
        for i, (x, z) in enumerate([(-49, 46), (-57, 37.3), (-67, 31)]):
            y = 3+i+sign*(6.5+i)
            plume(s, 'Tail', 'ochre', (x, y, z), (x-14.8, y+sign*2, z-2),
                  (0, 0, 3.75), (0, sign*1.85, 1))
    face(s)
