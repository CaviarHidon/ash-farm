"""Starbough stag. The rack is a removable child of Head for the fawn rig."""
from fauna_geo import ball, loft, shard, tube
from station_geometry import add, mul, sub


def _rack(s):
    part = "Antlers"
    s.pivot(part, (93, 0, 175))
    for d in (-1, 1):
        def p(x, y, z):
            return x, d*y, z

        # The forward brow tine, backward beam and inward-curving palm are
        # separated in both elevations. Keep the lowest fork above the ear.
        tube(s, part, "bark", [p(94,7,167), p(93,10,176), p(91,14,182),
                               p(84,22,188), p(76,32,192), p(66,40,199),
                               p(55,44,209), p(47,45,219), p(39,45,226)],
             [5.4, 5.9, 5.4, 4.7, 4.2, 3.8, 3.4, 2.9, 2.3], 9)
        tube(s, part, "jade", [p(94,9,174), p(93,10,176), p(92,12,178)],
             [6.1, 7.2, 6.1], 9)
        tines = [
            (p(91,14,182), p(103,17,187), p(111,20,196), p(115,20,209)),
            (p(81,26,190), p(87,35,198), p(88,39,211), p(94,36,225)),
            (p(66,40,199), p(69,47,213), p(72,47,229), p(81,42,244)),
            (p(55,44,209), p(56,46,223), p(57,42,239), p(64,34,254)),
            (p(47,45,219), p(43,55,226), p(42,61,234), p(44,64,244)),
            (p(41,45,224), p(35,44,231), p(30,39,241), p(29,31,249)),
        ]
        for j, (base, bend, stem, point) in enumerate(tines):
            tip = add(stem, mul(sub(point, stem), .62))
            tube(s, part, "jade", [base, bend, stem, tip], [3.4, 2.8, 1.96, .78], 7)
            shard(s, part, "aether", add(stem, mul(sub(point, stem), .54)),
                  point, 1.12, .98, 6)
            if j in (1, 2, 3):
                ball(s, part, "aether", add(bend, (0, d*2.3, 0)),
                     (1.05, 1, 1.6), n=6, rings=4)


def _head(s):
    h = "Head"
    s.pivot(h, (84,0,148))
    loft(s, h, "bark", [(74,0,154,7,8), (82,0,157,13,14), (94,0,158,16,17),
                        (104,0,157,14,15), (114,0,151,10,11),
                        (128,0,141,8,8.5), (136,0,138,7,6)])
    loft(s, h, "white", [(88,0,147,9,8), (100,0,145,12,9), (113,0,141,9,7),
                         (126,0,135,8,5), (136,0,134,6,3)], 10)
    ball(s, h, "ink", (136,0,139), (6.6,8,5.5), (0,19,0), 10, 6)
    loft(s, h, "ink", [(118,0,137,7.5,.75), (129,0,134,8.3,.86),
                       (138,0,133,5.7,.46)], 8)
    # The narrow blaze and paired tear lines continue the tapered antler motif.
    tube(s, h, "white", [(96,0,172), (104,0,170), (113,0,161), (126,0,149)],
         [(4,3), (3.1,3.8), 2.2, .57], 8)
    for d in (-1, 1):
        def p(x, y, z):
            return x, d*y, z

        # Broad, forward-facing ear cups. The dark inner folds face +X.
        tube(s, h, "bark", [p(83,10,160), p(78,20,164), p(72,30,169),
                            p(67,37,175), p(65,40,179)],
             [3.5, (4.3,7.4), (3.9,7.8), (2.2,4.7), .34], 9)
        tube(s, h, "white", [p(85,14,162), p(81,21,165), p(75,30,170), p(68,38,177)],
             [1.5, (2.4,5.3), (2.3,5.2), .4], 8)
        tube(s, h, "bark", [p(84,16,162), p(83,22,165), p(76,32,172)],
             [.8, (1.7,3.7), .3], 7)
        rot = (0, -8, -d*19)
        ball(s, h, "ink", p(104,13,158), (6,3.7,4.8), rot, 10, 6)
        ball(s, h, "amber_arc", p(105,16,158), (3.57,1.46,2.8), rot, 10, 6)
        ball(s, h, "ink", p(105.5,17.2,158), (2.58,.64,1.18), rot, 8, 4)
        ball(s, h, "white", p(106.6,17.2,159.1), (.64,.57,.65), n=6, rings=4)
        tube(s, h, "white", [p(91,14,163), p(101,15,164), p(109,13,162), p(117,9,155)],
             [1.6, 2.3, 1.85, .46], 7)
        tube(s, h, "ink", [p(108,14,156), p(111,12,151), p(118,9,144)],
             [2.1, 1.48, .48], 7)
        tube(s, h, "white", [p(92,13,152), p(99,14,151), p(110,11,146)],
             [2, 1.92, .3], 7)
        ball(s, h, "bark", p(139,6.25,139), (2.24,.98,1.45), (0,-23,-d*36), 8, 4)


def _torso(s):
    b, neck = "Body", "Neck"
    s.pivot(b, (0,0,0))
    loft(s, b, "ochre", [(-78,0,108,9,11), (-68,0,103,22,22), (-53,0,101,28,27),
                         (-35,0,100,23,24), (-15,0,98,22,26), (8,0,96,26,31),
                         (33,0,97,30,34), (51,0,101,29,33), (65,0,102,22,28),
                         (73,0,105,12,19)], 16)
    loft(s, b, "white", [(-46,0,85,13,7), (-22,0,82,18,11), (7,0,80,22,17),
                         (31,0,80,25,19), (55,0,83,19,14), (64,0,95,11,11)])
    tube(s, b, "bark", [(-73,0,117), (-58,0,125), (-26,0,123), (5,0,125),
                        (28,0,129), (53,0,130)], [(5,3),(11,5),(7,3),(8,4),(13,6),(15,8)])
    # The pale rump patch shows below a short, dark flag tail.
    ball(s, b, "white", (-71,0,106), (10,20,17), n=10, rings=6)
    s.pivot("Tail", (-73,0,115))
    tube(s, "Tail", "white", [(-72,0,114), (-81,0,112), (-88,0,103), (-89,0,92)],
         [5, (7,6), (6,4), .75], 8)
    tube(s, "Tail", "bark", [(-73,0,118), (-84,0,115), (-91,0,106), (-90,0,96)],
         [5, (7.4,5.1), (5,3), .66], 8)

    s.pivot(neck, (52,0,105))
    tube(s, neck, "bark", [(42,0,103), (53,0,115), (64,0,127), (74,0,140), (85,0,155)],
         [(23,24), (25,28), (20,23), (15,17), (13,12)], 14)
    tube(s, neck, "white", [(68,0,95), (80,0,109), (86,0,127), (93,0,142)],
         [(9,6), (13,8), (9,6), (6,5)], 10)
    for d in (-1,1):
        # Constellation dapples follow the changing width of the rib cage.
        for j,(x,y,z,r) in enumerate([(29,27,110,3.4), (19,23,114,2.2), (13,25,105,2.7),
                                      (2,24,102,2), (-4,21,110,3.3), (-13,18,113,1.7),
                                      (-22,21,105,2.2), (-29,21,108,1.8)]):
            ball(s, b, "aether" if j in (2,4,7) else "white", (x,y*d,z), (r,2.2,r*.8),
                 (0,24,0), 7, 4)
        for j in range(4):
            x = 73-7*j
            z = 146-5*j
            shard(s, neck, "bark", (x,d*7,z), (x-23,d*10,z+4-j), 7, 9, 7)
        # Long, broken ruff below the jaw.
        for j in range(3):
            shard(s, neck, "white" if j==0 else "bark",
                  (83-j*5,d*(5+j*4),114+j*5), (76-j*5,d*(6+j*5),80+j*5), 6,6,7)


def _limb(s, front, d):
    upper = ("F" if front else "B")+("L" if d==1 else "R")
    lower = upper+"L"
    y = 18*d
    if front:
        hip, knee = (52,y,100), (53,y,53)
        tube(s, upper, "ochre", [(47,y,117), hip, (45,y,80), (48,y,69), knee],
             [(9,10), (14,19), (9,11), 6.6, 4.7], 10)
        ball(s, upper, "ochre", (50,d*22,101), (15,11,24), (0,-16,0), 10, 6)
        tube(s, upper, "bark", [(57,d*27,111), (59,d*30,100), (53,d*26,83)],
             [2.8, 3.3, .67], 7)
    else:
        hip, knee = (-54,y,103), (-71,y,48)
        tube(s, upper, "ochre", [(-56,y,113), hip, (-44,y,80), (-49,y,71), knee],
             [(9,11), (13,18), (11,15), 9, 5.3], 10)
        ball(s, upper, "ochre", (-53,y,99), (21,14,27), (0,-20,0), 12, 7)
        tube(s, upper, "bark", [(-66,d*26,107), (-62,d*31,98), (-50,d*29,84)],
             [3, 3.7, .62], 7)
    s.pivot(upper, hip)
    s.pivot(lower, knee)
    # Exactly +/-8 cm from each sole centre along X for the Ram gait solver.
    x = 57 if front else -54
    ankle = (x-6,y,11)
    ball(s, lower, "bark", knee, (6,5.5,7), n=8, rings=6)
    tube(s, lower, "bark", [knee, (x-10,y,23), ankle], [4.8, 3, 4.3], 8)
    ball(s, lower, "bark", ankle, (5,4.5,5), n=8, rings=4)
    shard(s, lower, "ink", (x-10,y,17), (x-14,y,11), 2.2, 2.2)
    for side in (-1,1):
        toe = y+side*2.6
        tube(s, lower, "ink", [(x-6,toe,11), (x,toe,5), (x,toe,0)],
             [(2.3,4), (2.6,6.55), (2.45,8)], 8)


def build(s):
    _torso(s)
    _head(s)
    _rack(s)
    for d in (-1,1):
        _limb(s, True, d)
        _limb(s, False, d)
