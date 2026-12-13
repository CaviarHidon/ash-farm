"""Ash Farm preservation depot, exterior and architectural shell (centimetres)."""

import math

import station_retrofit


def _slab(s, group, material, x0, x1, y0, y1, z0, z1, thickness):
    """Plate pitched along Y; z0 and z1 describe its finished upper surface."""
    lower = [(x0, y0, z0 - thickness), (x1, y0, z0 - thickness),
             (x1, y1, z1 - thickness), (x0, y1, z1 - thickness)]
    upper = [(x, y, z + thickness) for x, y, z in lower]
    s.prism(group, material, lower + upper,
            [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def _block(s, group, material, x0, x1, y0, y1, z0, z1, bevel=0, solid=False):
    center = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    size = (x1 - x0, y1 - y0, z1 - z0)
    s.box(group, material, center, size, bevel=bevel)
    if solid:
        s.collider(group, center, size)


def _front_wall(s, x0, x1):
    # Impact-resistant plinth under the folded steel skin.
    _block(s, 'Shell', 'concrete', x0, x1, -600, -579, 0, 78, 1)
    _block(s, 'Shell', 'painted', x0, x1, -599, -581, 78, 430)
    _block(s, 'Shell', 'steel', x0, x1, -601, -579, 430, 452)
    s.collider('Shell', ((x0 + x1) / 2, -590, 226), (x1 - x0, 20, 452))
    for x in range(int(x0 + 23), int(x1 - 7), 31):
        _block(s, 'Shell', 'painted', x - 2, x + 2, -602, -598, 78, 430)
    for x in range(int(x0 + 30), int(x1 - 8), 120):
        for z in (18, 58):
            s.cyl('Shell', 'concrete_dark', (x, -600, z), (x, -601.3, z), 1.9, 8)
    _block(s, 'Shell', 'zinc', x0, x1, -604, -580, 77, 81)


def _side_walls(s):
    for sign in (-1, 1):
        outer = sign * 900
        inner = sign * 880
        a, b = sorted((outer, inner))
        _block(s, 'Shell', 'concrete', a, b, -580, 580, 0, 82, 1, True)
        _block(s, 'Shell', 'painted', a, b, -580, 140, 82, 292, 0, True)
        _block(s, 'Shell', 'concrete', a, b, 140, 580, 82, 292, 0, True)
        _block(s, 'Shell', 'steel', a, b, -580, 580, 407, 451, 0, True)
        for y0, y1 in ((-580, -443), (-145, 140), (441, 580)):
            _block(s, 'Shell', 'concrete' if y0 > 140 else 'painted',
                   a, b, y0, y1, 292, 407, 0, True)
        for y0, y1 in ((-443, -145), (140, 441)):
            glass_x = outer - sign * 6
            s.box('Shell', 'glass', (glass_x, (y0 + y1) / 2, 349),
                  (3, y1 - y0 - 7, 107))
            for yy in (y0, y0 + (y1 - y0) / 3, y0 + 2 * (y1 - y0) / 3, y1):
                s.box('Shell', 'steel', (outer - sign * 4, yy, 349), (12, 6, 118))
            for zz, width in ((292, 9), (344, 4), (407, 9)):
                s.box('Shell', 'zinc', (outer, (y0 + y1) / 2, zz),
                      (13, y1 - y0 + 7, width))
            s.collider('Shell', (glass_x, (y0 + y1) / 2, 349), (3, y1 - y0, 115))
        for y in range(-550, 140, 43):
            s.box('Shell', 'painted', (outer, y, 186), (5, 3, 202))
        for yy in (148, 290, 437, 574):
            s.box('Shell', 'concrete_dark', (outer, yy, 184), (2, 1.6, 200))
            for zz in (107, 253):
                s.cyl('Shell', 'concrete_dark', (outer, yy + 7, zz),
                      (outer + sign * 1.2, yy + 7, zz), 2.6, 10)
        for yy in (-567, -145, 140, 560):
            s.box('Shell', 'steel', (outer, yy, 224), (15, 12, 446), bevel=1)
        # Close the tapered gable below the roof, including the raised monitor end.
        for y0, y1, z0, z1 in ((-600, -80, 451, 504), (118, 600, 507, 451)):
            points = [(a, y0, 447), (b, y0, 447), (b, y1, 447), (a, y1, 447),
                      (a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)]
            s.prism('Shell', 'painted', points,
                    [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
                     (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        _block(s, 'Roof', 'steel', a, b, -80, 118, 448, 605)
        for yy in (-32, 10, 52):
            s.box('Roof', 'painted', (outer + sign * 2, yy, 549), (5, 24, 75))
    _block(s, 'Shell', 'concrete', -900, 900, 580, 600, 0, 80, 1, True)
    # The old cold-store wing is cast in concrete. Panel joints and form-tie holes
    # remain visible inside behind the seed banks and turnover rack.
    _block(s, 'Shell', 'concrete', -900, 900, 580, 600, 80, 452, 0, True)
    for xx in range(-900, 901, 180):
        for yy in (579.4, 600.6):
            s.box('Shell', 'concrete_dark', (xx, yy, 265), (1.6, 1.5, 364))
        if xx < 900:
            for off in (21, 159):
                for zz in (114, 262, 390):
                    s.cyl('Shell','concrete_dark',(xx+off,580,zz),(xx+off,578.7,zz),2,10)
    s.box('Shell','concrete_dark',(0,579.2,294),(1798,1.6,1.5))
    s.box('Shell','zinc',(0,600.5,450),(1804,8,8))


def _roof(s):
    # Two low sheds feed into a continuous raised ventilation/light monitor.
    roofs = ((-637, -80, 456, 512), (118, 634, 515, 456), (-97, 135, 621, 610))
    for y0, y1, z0, z1 in roofs:
        _slab(s, 'Roof', 'zinc', -924, 924, y0, y1, z0, z1, 9)
        for xx in range(-910, 924, 72):
            s.beam('Roof', 'steel', (xx, y0, z0 + 1), (xx, y1, z1 + 1), 2.4, 6)
        for xx in (-923, 923):
            s.beam('Roof', 'steel', (xx, y0, z0 - 5), (xx, y1, z1 - 5), 6, 15)
        for yy, zz in ((y0, z0), (y1, z1)):
            s.box('Roof', 'zinc', (0, yy, zz - 5), (1852, 6, 15))
    for xx in range(-900, 900, 180):
        s.box('Roof', 'glass', (xx + 90, -77, 560), (170, 5, 95))
        s.box('Roof', 'steel', (xx, -77, 560), (10, 15, 109))
        s.box('Roof', 'steel', (xx + 90, -79, 555), (173, 8, 4))
        # The north-side louvers have real gaps, a dark mesh backing and folded slats.
        s.box('Roof', 'dark', (xx + 90, 113, 555), (180, 4, 95))
        for zz in (522, 541, 560, 579):
            s.box('Roof', 'zinc', (xx + 90, 118, zz), (174, 14, 5), rot=(-16, 0, 0))
    for yy, zz in ((-80, 510), (-80, 608), (118, 513), (118, 600)):
        s.box('Roof', 'steel', (0, yy, zz), (1810, 13, 10))
    # Roof trusses are visible from the floor and remain with the removable roof.
    for xx in (-840, -495, -150, 195, 540, 848):
        for y0, y1, z0, z1 in ((-580, -83, 442, 493), (119, 580, 495, 442)):
            s.beam('Roof', 'steel', (xx, y0, z0), (xx, y1, z1), 10, 18)
            s.beam('Roof', 'steel', (xx, y0, z0 - 25), (xx, y1, z1 - 25), 7, 8)
            for i in range(4):
                t, u = i / 4, (i + 1) / 4
                s.beam('Roof', 'steel', (xx, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - 25),
                       (xx, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u), 4, 4)
    # Rainwater runs to service corners, leaving the doorways unobstructed.
    for yy in (-631, 627):
        s.box('Roof', 'steel', (0, yy, 445), (1830, 15, 12))
        for xx in ((-910, 855) if yy < 0 else (-855, 855)):
            # The old -855 downpipe ran through the solid precast portal.
            wall_y = -610 if yy < 0 else 610
            s.cyl('Shell', 'zinc', (xx, yy, 441), (xx, wall_y, 418), 5, 10)
            s.cyl('Shell', 'zinc', (xx, wall_y, 418), (xx, wall_y, 23), 5, 10)
            s.cyl('Shell', 'zinc', (xx, wall_y, 23), (xx, wall_y + (-11 if yy < 0 else 11), 12), 5, 10)
            for zz in (45, 185, 335):
                s.cyl('Shell', 'steel', (xx, wall_y, zz), (xx, wall_y, zz + 3), 6.4, 10)
                if xx == -910:
                    s.beam('Shell', 'steel', (xx, wall_y, zz+1), (-894, -595, zz+1), 3)


def _pedestrian_door(s):
    # Returns form a 120 cm-deep entrance. Door and hinge barrels share their pivot.
    for xx in (-725, -525):
        _block(s, 'Shell', 'concrete', xx - 10, xx + 10, -600, -480, 0, 254, 1, True)
        _block(s, 'Shell', 'steel', xx - 10, xx + 10, -490, -476, 0, 254)
    _block(s, 'Shell', 'concrete', -715, -535, -600, -479, 240, 259, 1, True)
    _block(s, 'Shell', 'painted', -715, -535, -599, -581, 259, 452, 0, True)
    s.pivot('PeopleDoor', (-719, -479, 0))
    _block(s, 'PeopleDoor', 'painted', -723, -715, -479, -303, 3, 238, 1.4, True)
    for zz in (23, 120, 215):
        s.cyl('PeopleDoor', 'zinc', (-719, -478, zz), (-719, -478, zz + 13), 3.8, 12)
    for yy in (-469, -315):
        s.box('PeopleDoor', 'steel', (-713, yy, 121), (4, 5, 224))
    for zz in (16, 100, 219):
        s.box('PeopleDoor', 'steel', (-713, -391, zz), (4.5, 156, 5))
    s.box('PeopleDoor', 'dark', (-713, -383, 172), (4, 54, 55), bevel=2)
    s.box('PeopleDoor', 'glass', (-710, -383, 172), (2, 46, 47))
    for yy in (-403, -390, -377, -364):
        s.box('PeopleDoor', 'zinc', (-707, yy, 172), (4, 2, 48))
    s.box('PeopleDoor', 'rubber', (-710, -381, 100), (5, 98, 6), bevel=2)
    for yy in (-358, -337):
        s.cyl('PeopleDoor', 'steel', (-715, yy, 111), (-700, yy, 111), 2.8, 10)
    s.cyl('PeopleDoor', 'zinc', (-700, -358, 111), (-700, -337, 111), 2.2, 14)
    # Recessed weather strip and the two brighter worn treads left by a working door.
    s.box('Shell', 'steel', (-625, -482, .28), (178, 12, .56), bevel=.17)
    for xx, length in ((-651, 39), (-601, 28)):
        s.box('Shell', 'zinc', (xx, -482, .60), (length, 6, .20), bevel=.09)
    s.box('Shell', 'dark', (-630, -583, 238), (75, 12, 4))
    s.box('Shell', 'warm', (-630, -583, 235), (67, 7, 2))


def _concrete_portal(s):
    # Three skewed precast sections. The forward arris leans back in plan, so the
    # left pier stands proud of the right and the approach opens towards the farm.
    def face_y(x):
        return -747 + (x + 850) * 0.055

    def casting(material, corners):
        cx = sum(p[0] for p in corners) / len(corners)
        cz = sum(p[1] for p in corners) / len(corners)
        front = [(x + (cx - x) * .014, face_y(x) - 1, z + (cz - z) * .014)
                 for x, z in corners]
        lip = [(x, face_y(x) + 2.2, z) for x, z in corners]
        back = [(x, -582, z) for x, z in corners]
        n = len(corners)
        faces = [tuple(range(n)), tuple(reversed(range(2 * n, 3 * n)))]
        for level in (0, n):
            for i in range(n):
                j = (i + 1) % n
                faces.append((level + j, level + i, level + n + i, level + n + j))
        s.prism('Shell', material, front + lip + back, faces)

    casting('concrete', [(-873, -4), (-748, -4), (-721, 273), (-852, 384)])
    casting('concrete_dark', [(-508, -4), (-417, -4), (-430, 345), (-529, 250)])
    casting('concrete', [(-721, 273), (-529, 250), (-430, 345), (-852, 384)])
    # Bounding boxes follow only the occupied lower parts of the angled piers.
    for x0, x1, z0, z1 in ((-861, -750, 0, 136), (-854, -739, 136, 239),
                            (-505, -423, 0, 136), (-514, -426, 136, 239),
                            (-731, -519, 278, 338)):
        xy = (x0 + x1) / 2
        y0 = face_y(xy) + 2
        s.collider('Shell', (xy, (y0 - 585) / 2, (z0 + z1) / 2), (x1 - x0, -585 - y0, z1 - z0))
    # The thin cold guide sits within a dark backing, continuous around the opening.
    guide = [(-775, 5), (-755, 196), (-730, 279), (-528, 256), (-509, 221), (-490, 5)]
    for p, q in zip(guide, guide[1:]):
        for material, width, recess in (('dark', 9, 2.1), ('cyan', 4.8, 6.8)):
            s.beam('Shell', material, (p[0], face_y(p[0]) - recess, p[1]),
                   (q[0], face_y(q[0]) - recess, q[1]), width, width * .62)
    for xx, zz in ((-829, 30), (-817, 131), (-798, 263), (-769, 313),
                   (-464, 36), (-453, 146), (-473, 272), (-632, 310), (-505, 315)):
        yy = face_y(xx)
        s.cyl('Shell', 'concrete_dark', (xx, yy - .6, zz), (xx, yy - 2.2, zz), 3.1, 12)
        s.cyl('Shell', 'steel', (xx, yy - 2.3, zz), (xx, yy - 3, zz), 1.3, 8)
    # Use stand-offs rather than letting the upright letters cut into a skewed sign.
    for xx in (-695, -569):
        s.cyl('Shell','steel',(xx,face_y(xx),322),(xx,-744,322),3,8)
    s.box('Shell', 'dark', (-632, -746, 322), (156, 7, 27), bevel=2)
    s.text('Shell', 'white', '01  /  INTAKE', (-632, -749.9, 322), 13)
    # Salvaged hand-painted station marker. The nameplate is level on
    # unequal stand-offs against the canted precast jamb.
    for x in (-842,-794):
        for z in (192,270):
            s.cyl('Shell','steel',(x,face_y(x)+.6,z),(x,-754,z),2.2,8)
    s.box('Shell','painted',(-818,-755,231),(61,3,93),bevel=.8)
    s.box('Shell','orange',(-818,-757,262),(57,1,19))
    s.text('Shell','ink','SECTOR',(-818,-757.9,262),8)
    s.text('Shell','white','04',(-818,-757.1,222),33)
    for x in (-842,-794):
        for z in (192,270):
            s.cyl('Shell','zinc',(x,-756,z),(x,-758.5,z),1.5,6)
    for x,z in guide[1:-1]:
        s.box('Shell','steel',(x,face_y(x)-6.5,z),(10,8,5),bevel=1)
    # A salvaged channel picks up the eave of the steel addition at the old jamb.
    # Raked flanges, a butt joint and a welded fishplate remain exposed on the road side.
    def jamb(x, h, front=0):
        xx = x - h*.044
        return xx, face_y(xx) - 7 - front, h

    for bottom, top, coat in ((5, 147, 'dark'), (149, 319, 'painted')):
        s.beam('Shell', coat, jamb(-449, bottom), jamb(-449, top), 17, 7)
        for dx in (-10,10):
            s.beam('Shell','steel',jamb(-449+dx,bottom,3),jamb(-449+dx,top,3),3.2,12)
    for yy in (-3.5, 3.5):
        s.beam('Shell','steel',jamb(-449,318,yy),
               (-430,-599+yy,386),8,11)
    for dx in (-7.5, 7.5):
        s.beam('Shell','rust',jamb(-449+dx,128,7),jamb(-449+dx,167,7),3,2.2)
    s.beam('Shell','rust',jamb(-449,128,7),jamb(-449,167,7),15,3)
    for h in (132, 162):
        for dx in (-4.6, 4.6):
            x, y, z = jamb(-449+dx,h,8.2)
            s.cyl('Shell','steel',(x,y,z),(x,y-2.2,z),1.65,6)
    for h in (69, 76):
        s.beam('Shell','orange',jamb(-456,h,6),jamb(-442,h+3,6),2.1,1.2)


def _loading_door(s):
    for xx in (408, 792):
        _block(s, 'Shell', 'concrete_dark', xx - 12, xx + 12, -607, -572, 0, 354, 2)
        s.box('Shell', 'zinc', (xx, -607, 178), (11, 8, 350))
        for zz in (20, 90, 160, 230, 300):
            s.cyl('Shell', 'steel', (xx, -611, zz), (xx, -614, zz), 2.8, 6)
    _block(s, 'Shell', 'steel', 420, 780, -600, -579, 340, 452, 0, True)
    s.pivot('Shutter', (600, -561, 396))
    s.cyl('Shutter', 'steel', (416, -563, 397), (784, -563, 397), 39, 24)
    for xx in (420, 490, 560, 640, 710, 780):
        s.cyl('Shutter', 'dark', (xx - 1.6, -563, 397), (xx + 1.6, -563, 397), 40, 24)
    for zz in range(347, 398, 8):
        s.box('Shutter', 'zinc', (600, -601, zz), (357, 7, 7.5), bevel=1)
    s.box('Shutter', 'rubber', (600, -601, 342), (358, 10, 4), bevel=1)
    s.box('Shell', 'painted', (600, -616, 407), (398, 38, 28), bevel=3)
    s.box('Shell', 'orange', (600, -635, 395), (395, 3, 4))
    for xx in (457, 743):
        s.box('Shell', 'dark', (xx, -640, 405), (35, 10, 16), bevel=2)
        s.box('Shell', 'warm', (xx, -646, 404), (27, 2, 9), bevel=1)
        for bx in (xx - 8, xx, xx + 8):
            s.box('Shell', 'steel', (bx, -648, 404), (2, 2, 12))
    s.text('Shell', 'white', '02   /   RECEIVING', (600, -637, 407), 13)
    for xx in (385, 815):
        s.box('Shell', 'steel', (xx, -660, 2), (21, 21, 8), bevel=1)
        s.cyl('Shell', 'orange', (xx, -660, 6), (xx, -660, 87), 6.5, 12)
        s.cyl('Shell', 'rubber', (xx, -660, 60), (xx, -660, 72), 6.8, 12)
        s.collider('Shell', (xx, -660, 44), (13, 13, 88))


def _loading_canopy(s):
    # Retrofitted folded steel roof; each contiguous plate has its own fold line and drip edge.
    folds = [(289, 10), (378, 23), (493, 3), (589, 22), (716, 3), (814, 23), (922, 7)]
    front, rear = -908, -595
    for i, ((x0, a), (x1, b)) in enumerate(zip(folds, folds[1:])):
        top = [(x0, front, 386 + a), (x1, front, 386 + b),
               (x1, rear, 420 + b), (x0, rear, 420 + a)]
        bottom = [(x, y, z - 4) for x, y, z in top]
        s.prism('Canopy', 'painted' if i in (1, 4) else 'zinc', bottom + top,
                [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
                 (2, 3, 7, 6), (3, 0, 4, 7)])
        s.beam('Canopy', 'steel', top[0], top[3], 3, 5)
        s.beam('Canopy', 'zinc', (x0, front, 380 + a), (x1, front, 380 + b), 5, 15)
        for t in (.27, .54, .80):
            xx = x0 + (x1 - x0) * t
            zz = a + (b - a) * t
            s.beam('Canopy', 'steel', (xx, front + 4, 386 + zz), (xx, rear - 4, 420 + zz), 1.5, 2)
        for xx,zz in ((x0+8,a),(x1-8,b)):
            s.cyl('Canopy', 'steel', (xx,front-1,380+zz),(xx,front-4,380+zz),1.4,6)
    # Front lattice truss plus two side trusses, open across the full cargo lane.
    for zz in (351, 383):
        s.beam('Canopy', 'steel', (317, -884, zz), (902, -884, zz), 9, 9)
    for i in range(10):
        x0 = 317 + 58.5 * i
        z0, z1 = (354, 380) if i % 2 == 0 else (380, 354)
        s.beam('Canopy', 'zinc', (x0, -884, z0), (x0 + 58.5, -884, z1), 5, 6)
    for xx in (337, 882):
        s.beam('Canopy', 'steel', (xx, -883, 351), (xx, -595, 383), 8, 10)
        s.beam('Canopy', 'steel', (xx, -883, 382), (xx, -595, 414), 8, 10)
        for j in range(5):
            yy = -882 + j * 57
            zz = 353 + j * 6.4
            u, v = (zz, zz + 35) if j % 2 == 0 else (zz + 29, zz + 6)
            s.beam('Canopy', 'steel', (xx, yy, u), (xx, yy + 57, v), 5, 5)
        # Flanged H-section columns with bolted base plates, gussets and field-welded patches.
        level = (-877 + 600) * 16 / 600
        s.box('Canopy', 'concrete_dark', (xx, -877, level + 8), (44, 45, 17), bevel=2)
        s.box('Canopy', 'rust', (xx, -877, level + 18), (36, 38, 4), bevel=.8)
        s.box('Canopy', 'steel', (xx, -877, 182), (5, 17, 345))
        for yy in (-887, -867):
            s.box('Canopy', 'painted', (xx, yy, 182), (19, 4, 345))
        for dx in (-12, 12):
            for dy in (-13, 13):
                s.cyl('Canopy','zinc',(xx+dx,-877+dy,level+20),(xx+dx,-877+dy,level+23),2.3,6)
            s.beam('Canopy', 'steel', (xx + dx, -877, 16), (xx, -877, 42), 4, 4)
        s.box('Canopy', 'zinc', (xx, -890, 74), (18, 3, 32), bevel=.7)
        for zz in (58, 90):
            s.box('Canopy', 'rust', (xx, -892, zz), (19, 2.5, 2))
        for zz in (108, 126):
            s.box('Canopy', 'orange', (xx, -890, zz), (19, 2, 7))
        s.beam('Canopy', 'steel', (xx,-877,285),(xx,-802,363),8,9)
        s.collider('Canopy', (xx, -877, 176),(21,24,352))
        s.collider('Canopy', (xx, -877, level+9),(44,45,18))
    s.box('Canopy', 'steel', (603, -911, 377), (635, 13, 9))
    s.box('Canopy', 'zinc', (603, -917, 382), (635, 3, 11))
    s.cyl('Canopy', 'zinc', (895,-910,376),(895,-880,342),4.5,10)
    s.cyl('Canopy', 'zinc', (895,-880,342),(895,-880,19),4.5,10)
    for z in (43,193,328):
        s.box('Canopy','steel',(889,-880,z),(18,12,3))
    # The previous sign hung behind the eave. Tie the new fascia to its truss.
    for xx in (346,544):
        s.beam('Canopy','steel',(xx,-884,352),(xx,-923,352),5)
    s.box('Canopy', 'dark', (445,-924,363),(211,6,33),bevel=1)
    s.box('Canopy', 'orange', (361,-928,363),(30,3,30))
    s.text('Canopy','ink','02',(361,-930,363),18)
    s.text('Canopy','white','RECEIVING',(464,-927.5,363),17)
    for xx in (450, 747):
        s.box('Canopy','steel',(xx,-786,396),(69,16,7),bevel=1)
        s.box('Canopy','warm',(xx,-786,392),(60,9,2))
        s.beam('Canopy','steel',(xx-25,-786,398),(xx-25,-786,405),3)
        s.beam('Canopy','steel',(xx+25,-786,398),(xx+25,-786,405),3)


def _freight_scale(s):
    # This low-profile scale follows the grade. Six removable plates have raised
    # lozenges, hand-lift holes, countersunk bolts and a narrow isolation joint.
    def z(y):
        return (y + 600) * 16 / 600
    x0, x1, y0, y1 = 455, 745, -1085, -766
    _slab(s,'Apron','steel',x0-5,x1+5,y0-5,y1+5,z(y0-5)+1.0,z(y1+5)+1.0,2)
    _slab(s,'Apron','rubber',x0-1.8,x1+1.8,y0-1.8,y1+1.8,z(y0-1.8)+1.15,z(y1+1.8)+1.15,1)
    for ix in range(2):
        for iy in range(3):
            a=x0+ix*(x1-x0)/2+1; b=x0+(ix+1)*(x1-x0)/2-1
            c=y0+iy*(y1-y0)/3+1; d=y0+(iy+1)*(y1-y0)/3-1
            _slab(s,'Apron','tread',a,b,c,d,z(c)+1.75,z(d)+1.75,.8)
            for xx in (a+5,b-5):
                for yy in (c+5,d-5):
                    s.cyl('Apron','steel',(xx,yy,z(yy)+1.8),(xx,yy,z(yy)+2.05),1.45,8)
            s.box('Apron','dark',((a+b)/2,d-6,z(d-6)+1.96),(10.5,2.2,.3),bevel=.6)
            for row in range(6):
                yy=c+12+row*15
                for col in range(9):
                    xx=a+8+col*15+(row%2)*3
                    direction=1 if (row+col)%2 else -1
                    # Each lozenge has four genuinely sloping, light-catching faces.
                    xy=[(xx-3.4,yy-direction*2.8),(xx+direction*.65,yy-.85),
                        (xx+3.4,yy+direction*2.8),(xx-direction*.65,yy+.85)]
                    verts=[(u,v,z(v)+1.76) for u,v in xy]+[(xx,yy,z(yy)+2.46)]
                    s.prism('Apron','zinc',verts,[(3,2,1,0),(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
    # The side pad protruded into the original farm. Stack pallets on a level
    # plinth between the service box and the cart bump rail, off both ramps.
    _slab(s,'Apron','concrete_dark',-289,-166,-762,-632,0,0,5)
    for layer in range(4):
        xx=-229+(layer%2)*3
        yy=-699+(layer%2)*2
        zz=layer*14
        for x in (xx-42,xx,xx+42):
            s.box('Pallets','wood',(x,yy,zz+1.5),(10,102,3),bevel=.7)
            for dy in (-40,0,40):
                s.box('Pallets','wood',(x,yy+dy,zz+5.25),(11,13,4.5),bevel=.5)
            s.box('Pallets','wood',(x,yy,zz+8.5),(11,102,2))
        for i in range(7):
            y=yy-44+i*14.6
            s.box('Pallets','wood',(xx,y,zz+11.75),(112,12,4.5),bevel=.6)
    s.collider('Pallets',(-227.5,-697,25.5),(123,130,61))


def _identity(s):
    # Wide, enamelled nameplate with a riveted frame and an original grain-in-a-vault emblem.
    s.box('Shell', 'steel', (-61, -608, 303), (558, 12, 124), bevel=3)
    s.box('Shell', 'dark', (-61, -616, 303), (548, 5, 114), bevel=2)
    for xx in (-324, 202):
        for zz in (255, 351):
            s.cyl('Shell', 'zinc', (xx, -618, zz), (xx, -622, zz), 2.2, 8)
    s.box('Shell', 'orange', (-210, -620, 303), (2, 3, 89))
    for a, b in (((-300, 327), (-267, 343)), ((-267, 343), (-234, 327)),
                 ((-299, 326), (-299, 290)), ((-235, 326), (-235, 290)),
                 ((-299, 290), (-267, 273)), ((-267, 273), (-235, 290)),
                 ((-267, 286), (-267, 331)), ((-267, 299), (-281, 313)),
                 ((-267, 309), (-252, 322))):
        s.beam('Shell', 'orange', (a[0], -620, a[1]), (b[0], -620, b[1]), 4, 3)
    s.text('Shell', 'white', 'GREYLINE', (-7, -620, 326), 38)
    s.text('Shell', 'cyan', 'PRESERVATION DEPOT', (-7, -620, 277), 16)
    # Horizontal belt and survey ticks give the damp plinth a service datum.
    for x0, x1 in ((-900, -730), (-515, 397), (805, 900)):
        _block(s, 'Shell', 'blue', x0, x1, -606, -601, 105, 119)
    for xx in (-490, -357, -179, 16, 160, 325):
        s.box('Shell', 'white', (xx, -607, 111), (2, 2, 8))
    for xx, drop in ((-338, 13), (214, 19), (370, 22), (-792, 14)):
        s.box('Shell', 'rust', (xx, -602, 77 - drop / 2), (2.2, 2.1, drop))


def _services(s):
    # A sealed electrical cabinet beside the intake, with two conduit runs to the canopy.
    for xx in (-355, -305):
        s.box('Shell', 'steel', (xx, -604, 165), (6, 10, 109))
    s.box('Shell', 'steel', (-330, -612, 165), (66, 18, 95), bevel=2)
    s.box('Shell', 'zinc', (-330, -623, 166), (60, 5, 87), bevel=1)
    s.box('Shell', 'yellow', (-330, -626, 184), (38, 1.5, 14))
    s.text('Shell', 'ink', 'LV-04', (-330, -628, 184), 7)
    for zz in (148, 153, 158):
        s.box('Shell', 'dark', (-332, -626, zz), (30, 2, 1.5))
    s.box('Shell', 'rubber', (-305, -627, 165), (3, 4, 13), bevel=1)
    for xx in (-343, -327):
        s.cyl('Shell', 'zinc', (xx, -610, 211), (xx, -610, 231), 2.3, 10)
        s.cyl('Shell', 'zinc', (xx, -610, 231), (xx - 14, -610, 245), 2.3, 10)
        s.cyl('Shell', 'zinc', (xx - 14, -610, 245), (xx - 14, -610, 285), 2.3, 10)
    # Recessed vehicle bay carries its own conspicuous dock number and rub strips.
    s.box('Shell', 'ink', (320, -606, 207), (94, 9, 114), bevel=2)
    s.box('Shell', 'yellow', (320, -612, 255), (88, 3, 10))
    s.text('Shell', 'white', '02', (320, -613, 217), 43)
    s.text('Shell', 'white', 'BAY', (320, -613, 171), 11)
    for xx in (400, 800):
        s.box('Shell', 'rubber', (xx, -612, 44), (19, 13, 72), bevel=3)
        for zz in (18, 68):
            s.cyl('Shell', 'zinc', (xx, -618, zz), (xx, -621, zz), 1.8, 8)
    # A weatherproof roof hatch sits on a curb following the rear shed's pitch.
    _slab(s, 'Roof', 'steel', -647, -463, 214, 341, 512, 497, 12)
    _slab(s, 'Roof', 'painted', -650, -460, 211, 344, 517, 502, 5)
    for xx in (-615, -496):
        s.cyl('Roof', 'zinc', (xx - 8, 216, 518), (xx + 8, 216, 518), 3.5, 10)
    s.beam('Roof', 'orange', (-579, 325, 508), (-579, 325, 516), 3)
    s.beam('Roof', 'orange', (-579, 325, 516), (-549, 325, 516), 3)
    s.beam('Roof', 'orange', (-549, 325, 516), (-549, 325, 508), 3)


def _front_repairs(s):
    # Clipped sheet edges and delaminated paint are modelled in relief, so they read
    # from both the vehicle approach and close to the inspection hatch.
    def skin(material, front, profile, thickness):
        n=len(profile)
        verts=[(x,front,z) for x,z in profile]+[(x,front+thickness,z) for x,z in profile]
        faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
        for i in range(n):
            j=(i+1)%n
            faces.append((j,i,n+i,n+j))
        s.prism('Shell',material,verts,faces)
    # One replaced bay, riveted over the corrugated skin after a repair to the old loading room.
    skin('rubber',-606.5,[(84,129),(247,129),(260,141),(260,228),(84,228)],4.5)
    skin('steel',-608.5,[(87,132),(245,132),(257,144),(257,225),(87,225)],2.2)
    skin('zinc',-610,[(92,217),(222,217),(228,222),(92,222)],1.6)
    for xx in (92,135,179,218,251):
        for zz in (139,218):
            if xx==251 and zz==139:
                continue
            s.cyl('Shell','dark',(xx,-607,zz),(xx,-610.2,zz),2.1,10)
            s.cyl('Shell','zinc',(xx,-610.2,zz),(xx,-611.7,zz),1.35,6)
    # A brace spans only the repaired corner: rough weld beads and a drip under its fixing.
    skin('rust',-610,[(229,146),(252,146),(252,171)],1.6)
    for xx,zz in ((230,147),(235,152),(240,157),(245,162),(250,167)):
        s.box('Shell','steel',(xx,-610.7,zz),(3.6,1.7,1.5),rot=(0,-26,0))
    for xx,zz,length,width,yy in ((97,218,52,3.3,-610.6),(100,186,42,1.7,-610.7),
                                  (244,146,13,3.6,-610.7),(251,129,44,3.8,-605),
                                  (247,129,70,1.9,-605.2)):
        skin('rust',yy,[(xx-.25,zz-length),(xx+width*.65,zz-length*.40),
                       (xx+width,zz),(xx-width*.35,zz)],.8)
    # Replaceable wear rail hits a handcart axle about 54 cm up. At the right jamb
    # the paint has worn through and two bolts have pulled the plate slightly forward.
    for a,b,offset in ((-163,34,0),(38,231,0),(235,386,2.6)):
        yy=-607-offset
        s.box('Shell','dark',((a+b)/2,yy+1,54),(b-a,10,20),bevel=1)
        s.box('Shell','painted',((a+b)/2,yy-4.4,54),(b-a-3,4,15),bevel=.8)
        for xx in (a+8,b-8):
            s.cyl('Shell','steel',(xx,yy-6.4,54),(xx,yy-8,54),2.5,6)
        for f,length,dz in ((.19,21,-2),(.49,48,1.3),(.77,25,3)):
            x=a+(b-a)*f-length/2
            # Chips taper to a feather edge and break apart before the next impact.
            z=54+dz
            skin('zinc',yy-6.8,[(x,z),(x+length*.50,z-.8),(x+length,z+.4),
                              (x+length*.64,z+2),(x+length*.22,z+1.6)],.55)
    # The cargo corner has a bolt-on scuff guard with a visibly renewed bottom edge.
    skin('steel',-611,[(800,25),(853,25),(853,82),(844,94),(800,94)],7)
    for zz in (36,81):
        for xx in (809,841):
            s.cyl('Shell','zinc',(xx,-611,zz),(xx,-613,zz),2.1,6)
    for offset in (0,5,10):
        skin('zinc',-611.8,[(805+offset,51+offset*.4),(824+offset,50+offset*.5),
                            (836+offset*.4,52+offset*.6),(816+offset*.4,53+offset*.4)],.6)


def _apron(s):
    # A six-metre receiving apron slopes to grade without a lip at the cargo threshold.
    _slab(s, 'Apron', 'concrete', 300, 900, -1200, -600, -16, 0, 16)
    _slab(s, 'Apron', 'concrete', -900, 300, -787, -600, -5, 0, 13)
    # Continue the pedestrian landing down to the road datum at -16 cm.
    # At its installed height the loading apron and this accessible ramp both meet grade.
    _slab(s, 'Apron', 'concrete', -764, -485, -953, -787, -16, -5, 12)
    for xx in (-756, -493):
        s.beam('Apron', 'zinc', (xx, -948, -15.1), (xx, -791, -4.8), 3, 1)
    for x0, x1, y0, y1, za in ((300, 900, -1200, -600, -16),
                              (-900, 300, -787, -600, -5)):
        for i in range(8):
            y = y0 + (y1 - y0) * (i + 0.5) / 8
            top = za * (1 - (i + 0.5) / 8)
            s.collider('Apron', ((x0 + x1) / 2, y, top - 7),
                       (x1 - x0, (y1 - y0) / 8, 14))
    for i in range(8):
        t = (i + .5) / 8
        top = -16 + 11*t
        s.collider('Apron', (-624.5, -953 + 166*t, top-6), (279, 166/8, 12))
    def surface(y):
        return (y + 600) * 16 / 600 + 0.45
    for xx in (352, 848):
        for yy in range(-1150, -680, 83):
            s.beam('Apron', 'yellow', (xx, yy, surface(yy)), (xx, yy + 45, surface(yy + 45)), 5, 0.45)
    for xx in (470, 600, 730):
        yy = -1140
        for sign in (-1, 1):
            s.beam('Apron', 'white', (xx + sign * 16, yy, surface(yy)),
                   (xx, yy + 16, surface(yy + 16)), 4, 0.5)
    for xx in (335, 865):
        s.beam('Apron', 'dark', (xx, -1178, surface(-1178)), (xx, -685, surface(-685)), 2, 0.35)
    # Trench drain across the entrance apron, separated into bolted removable grates.
    for xx in range(338, 885, 60):
        yy = -720
        zz = surface(yy) + 0.5
        s.box('Apron', 'steel', (xx, yy, zz), (55, 13, 1))
        for dx in (-20, -10, 0, 10, 20):
            s.box('Apron', 'dark', (xx + dx, yy, zz + 0.6), (3.5, 9, 0.4))


def _glazed_panel(s, group, axis, cross_pos, start, end, lights, sill, glazing_top, height):
    """Insulated knee panel, genuinely transparent lights and double-sided compression beads."""
    def panel(mat, along, normal, z, span, depth, tall, bevel=0):
        if axis == 'x':
            center, size = (along,cross_pos+normal,z), (span,depth,tall)
        else:
            center, size = (cross_pos+normal,along,z), (depth,span,tall)
        s.box(group,mat,center,size,bevel=bevel)
    length=end-start
    mid=(start+end)/2
    panel('concrete',mid,0,10,length,15,20,1)
    panel('painted',mid,0,(20+sill)/2,length,9,sill-20,1)
    panel('steel',mid,0,(height+glazing_top)/2,length,10,height-glazing_top)
    for level in (sill,glazing_top):
        panel('steel',mid,0,level,length,13,7)
    for k in range(lights+1):
        at=start+length*k/lights
        panel('painted',at,0,height/2,7,14,height)
    pane_height=glazing_top-sill-9
    for k in range(lights):
        a=start+length*k/lights+4
        b=start+length*(k+1)/lights-4
        along=(a+b)/2
        panel('glass',along,0,(sill+glazing_top)/2,b-a,.9,pane_height)
        # In order from the glass out: black gasket, thin removable metal bead.
        for normal in (-1,1):
            for level,edge in ((sill+5,1),(glazing_top-5,-1)):
                panel('rubber',along,normal*1.2,level+edge,b-a,1.6,3.1)
                panel('zinc',along,normal*2.5,level-edge,b-a,1.3,2)
            for pos,edge in ((a,1),(b,-1)):
                panel('rubber',pos+edge,normal*1.2,(sill+glazing_top)/2,2.8,1.6,pane_height)
                panel('zinc',pos-edge,normal*2.5,(sill+glazing_top)/2,2.2,1.3,pane_height)
        # Small repeated frost marks identify the pane without covering the sight line.
        for offset in (-8,0,8):
            panel('white',along+offset,-.7,144,3,.5,1.4)
    if axis=='x':
        center,size=(mid,cross_pos,height/2),(length+5,15,height)
    else:
        center,size=(cross_pos,mid,height/2),(15,length+5,height)
    s.collider(group,center,size)


def _glazed_rooms(s):
    # From the desk the eastern window looks straight across to the sorting bench.
    # The northern return allows a second sight line across the aisle into the cold store.
    group='DispatchWindows'
    _glazed_panel(s,group,'y',-300,-578,-375,2,83,233,260)
    _glazed_panel(s,group,'y',-300,-220,-149,1,83,233,260)
    _glazed_panel(s,group,'x',-149,-522,-300,2,83,233,260)
    s.box(group,'zinc',(-308,-478,85),(20,198,3),bevel=.6)

    group='SeedRoomEnvelope'
    # Two complete insulated walls meet the pre-existing outside walls. A sealed
    # suspended lid closes the room above the door and remains removable with the roof.
    _glazed_panel(s,group,'x',111,-880,-699,2,62,240,302)
    _glazed_panel(s,group,'x',111,-535,-300,2,62,240,302)
    _glazed_panel(s,group,'y',-300,111,245,1,62,240,302)
    _glazed_panel(s,group,'y',-300,408,581,2,62,240,302)
    for xx in (-699,-535):
        s.box(group,'steel',(xx,111,116),(8,17,232))
    s.box(group,'painted',(-617,111,266),(164,14,72))
    s.box(group,'rubber',(-617,111,230),(160,16,3))
    s.collider(group,(-617,111,266),(164,14,72))
    s.box(group,'ink',(-617,101.5,258),(123,5,22),bevel=1.2)
    s.text(group,'white','S01 / SEED VAULT',(-617,98,258),10)
    s.box('Roof','concrete',(-591,346,305),(582,474,7))
    for yy in (113,344,578):
        s.box(group,'steel',(-591,yy,299),(580,10,7))
    for xx in (-784,-596,-407):
        s.box('Roof','zinc',(xx,345,300),(3,462,3))
    # Hold-open glazed door on the human entry, actual hinge axis and through handle.
    group='SeedRoomDoor'
    # The leaf folds back against the corridor-side glazing to keep the sampling bench clear.
    s.pivot(group,(-700,100,0))
    for xx in (-706,-847):
        s.box(group,'painted',(xx,98,114),(6,6,224),bevel=.6)
    for zz in (6,77,222):
        s.box(group,'painted',(-776,98,zz),(148,6,7),bevel=.6)
    s.box(group,'painted',(-776,98,41),(137,4,65))
    s.box(group,'glass',(-776,98,149),(137,1,137))
    for x in (-709,-843):
        s.box(group,'rubber',(x,96,149),(3,2,139))
    for zz in (26,106,196):
        s.cyl(group,'zinc',(-700,100,zz),(-700,100,zz+10),3,10)
    s.box(group,'zinc',(-829,93,97),(20,9,3),bevel=.6)
    s.collider(group,(-776,98,114),(149,7,225))
    # The second door slides clear of the service opening into the rack aisle.
    group='SeedServiceDoor'
    s.pivot(group,(-287,409,0))
    s.box('SeedRoomEnvelope','steel',(-300,326.5,266),(14,163,72))
    s.collider('SeedRoomEnvelope',(-300,326.5,266),(14,163,72))
    s.box('SeedRoomEnvelope','zinc',(-291,406,229),(9,340,7))
    for yy in (413,565):
        s.box(group,'painted',(-288,yy,109),(6,6,214))
        s.cyl(group,'rubber',(-290,yy,225),(-285,yy,225),4.5,10)
        s.box(group,'steel',(-288,yy,219),(4,4,9))
    for zz in (5,85,215):
        s.box(group,'steel',(-288,489,zz),(6,156,6))
    s.box(group,'painted',(-288,489,45),(5,147,74))
    s.box(group,'glass',(-288,489,150),(1.2,147,122))
    s.box(group,'zinc',(-283,423,111),(4,4,26),bevel=.6)
    for z in (100,122):
        s.beam(group,'steel',(-288,414,z),(-283,423,z),3)
    s.collider(group,(-288,489,110),(7,156,214))


def _partitions(s):
    # The receiving/maintenance side remains an open industrial mesh enclosure.
    for xx in (300,):
        for y0, y1 in ((-573, -428), (-244, -148), (109, 235), (417, 575)):
            length = y1 - y0
            yy = (y0 + y1) / 2
            s.box('Partitions', 'concrete', (xx, yy, 16), (14, length, 32), bevel=1)
            s.box('Partitions', 'painted', (xx, yy, 69), (7, length - 3, 73))
            for z in (108, 191, 260):
                s.box('Partitions', 'steel', (xx, yy, z), (8, length, 6))
            for y in (y0, y1):
                s.box('Partitions', 'steel', (xx, y, 133), (10, 8, 266))
                s.box('Partitions', 'orange', (xx, y, 118), (11, 9, 8))
            for n in range(1, math.ceil(length / 13)):
                y = y0 + n * 13
                s.box('Partitions', 'zinc', (xx, y, 184), (2, 1.8, 146))
            for z in range(126, 255, 14):
                s.box('Partitions', 'zinc', (xx + 1, yy, z), (1.8, length - 6, 1.8))
            s.collider('Partitions', (xx, yy, 133), (14, length + 6, 266))


def _exhaust(s):
    # Wall-mounted rectangular intake and service flue, accessible from the rear.
    for xx in (580, 782):
        s.box('ServiceDuct', 'dark', (xx, 607, 260), (138, 17, 130), bevel=2)
        for zz in range(210, 316, 15):
            s.box('ServiceDuct', 'zinc', (xx, 617, zz), (127, 12, 5), rot=(18, 0, 0))
    xx, yy = 750, 656
    for zz in (115, 325, 455):
        s.beam('ServiceDuct', 'steel', (xx, 597, zz), (xx, yy, zz + 10), 9, 10)
        s.cyl('ServiceDuct', 'steel', (xx, yy, zz + 8), (xx, yy, zz + 14), 25, 16)
    s.cyl('ServiceDuct', 'zinc', (xx, 602, 110), (xx, yy, 110), 22, 16)
    s.cyl('ServiceDuct', 'zinc', (xx, yy, 107), (xx, yy, 541), 22, 16)
    for zz in (221, 364, 503):
        s.cyl('ServiceDuct', 'steel', (xx, yy, zz), (xx, yy, zz + 3), 23.5, 16)
    s.cyl('ServiceDuct', 'dark', (xx, yy, 540), (xx, yy, 556), 17, 16)
    s.cyl('ServiceDuct', 'zinc', (xx, yy, 558), (xx, yy, 562), 31, 16)
    for off in (-15, 15):
        s.cyl('ServiceDuct', 'steel', (xx + off, yy, 540), (xx + off, yy, 558), 1.5, 8)


def build(s):
    s.pivot('Shell', (0, 0, 0))
    _block(s, 'Shell', 'concrete_dark', -900, 900, -600, 600, -24, -4, 1)
    _block(s, 'Shell', 'shop_floor', -900, 900, -600, 600, -4, 0, 0)
    s.collider('Shell', (0, 0, -12), (1800, 1200, 24))
    for x0, x1 in ((-900, -715), (-535, 420), (780, 900)):
        _front_wall(s, x0, x1)
    _side_walls(s)
    _roof(s)
    _pedestrian_door(s)
    _concrete_portal(s)
    _loading_door(s)
    _loading_canopy(s)
    _identity(s)
    _services(s)
    _front_repairs(s)
    _apron(s)
    _freight_scale(s)
    _partitions(s)
    _glazed_rooms(s)
    _exhaust(s)
    station_retrofit.build(s)
    s.marker('PersonnelThreshold', (-625, -480, 0))
    s.marker('ReceivingThreshold', (600, -600, 0))
    s.marker('ReceivingApron', (600, -900, -8))
    s.marker('CrossAisleCenter', (0, -20, 0))
