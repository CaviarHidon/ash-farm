"""Rustwing kite. Forked rudder, swept wrists and ember-tipped flight feathers."""
from crane import _feather, _surface
from fauna_geo import ball, loft, shard, tube
from station_geometry import add, mul, sub


def _body(s):
    b = "Body"
    s.pivot(b, (0,0,0))
    loft(s, b, "carrot", [(-27,0,1,4,4), (-19,0,1,6.8,6), (-9,0,-.2,9,9),
                          (4,0,-.6,11,11), (12,0,.7,10.2,10),
                          (19,0,1.9,8,7.7), (22,0,2,6,6)], 14)
    loft(s, b, "bark", [(-26,0,3,3,3), (-13,0,5,7,4.9), (1,0,6,10,5.7),
                        (15,0,7,7,4), (18,0,6,4,3)], 10)
    for d in (-1,1):
        for i in range(3):
            _feather(s, b, (13-i*2,d*(3+i*2),9-i), (-20-i*3,d*(4+i*4),7-i),
                     4, -d*1.8, ("bark","carrot","bark","carrot"), 1.43)
            shard(s, b, "bark", (11-i*5,d*6,-7.2-i*.68),
                  (3-i*5,d*4,-11+i*.49), 1.4, 1.15, 6)
        # Folded feet under the flank, talons facing aft.
        tube(s, b, "carrot", [(-3,d*5,-5), (-9,d*6,-7), (-16,d*5,-6.4)],
             [3.5, (3.7,4.1), 2.3], 8)
        tube(s, b, "ochre", [(-14,d*5,-6.9), (-19,d*4,-6.76), (-21,d*4,-6.51)],
             [1.54, 1.04, 1.74], 7)
        for j in (-1,0,1):
            y = d*(4+1.3*j)
            tube(s, b, "bark", [(-20,d*(4+.7*j),-6.51), (-23,y,-6.58),
                                (-24,y,-7.78), (-23,y,-8.9)],
                 [.81, .71, .48, .09], 6)


def _head(s):
    h = "Head"
    s.pivot(h, (15,0,2))
    loft(s, h, "white", [(9,0,1,5,6), (14,0,2,9,9), (21,0,3,9.2,9.2),
                         (27,0,3,8.6,8.5), (32,0,2,6.1,6.7), (34,0,1,3.8,4.2)])
    loft(s, h, "ink", [(27,0,-.4,3.9,2.8), (33,0,-1.1,4.5,2.7),
                       (38,0,-1.6,2.4,1.21)], 9)
    tube(s, h, "old_paint", [(29,0,3), (34,0,2.3), (38,0,1.1), (40,0,-1.4)],
         [(4.7,3.9), (4.36,3.8), (3.2,2.8), (1.9,1.45)], 9)
    tube(s, h, "ink", [(38,0,1.05), (40.5,0,-1), (40.41,0,-3.85), (38.6,0,-6.2)],
         [2.66, 2.13, 1.12, .13], 8)
    for d in (-1,1):
        def p(x, y, z):
            return x, d*y, z

        # Tapered dark mask and a brow pushed forward over the eye.
        tube(s, h, "ink", [p(11,8,1), p(20,8.4,2), p(27,7.8,3.7), p(33,4.8,3)],
             [.35, (1.92,2.5), (2,3.6), .81], 8)
        rot = (0,-11,-d*28)
        ball(s, h, "old_paint", p(28,9,3.55), (2.1,1.31,2.13), rot, 10, 6)
        ball(s, h, "ink", p(28.4,9.84,3.48), (1.42,1.08,1.53), rot, 9, 5)
        ball(s, h, "white", p(29,10.53,4.16), (.45,.39,.42), n=6, rings=4)
        ball(s, h, "ink", p(34.8,4.15,2.66), (1.11,.38,.62), (0,21,-d*19), 7, 4)
        tube(s, h, "white", [p(13,6,6), p(22,7,8), p(27,8,6.72), p(32,6,4.8)],
             [.53, 2.12, 1.77, .82], 7)
        for i in range(3):
            shard(s, h, "white", p(21,4.2+i*1.6,8-i*3.1),
                  p(5+i*2,7+i*1.9,13-i*5.4), 2.54, 3, 6)


def _tail(s):
    s.pivot("Tail", (-19,0,1))
    for d in (-1,1):
        for j in range(6):
            # The elongated outer rectrices leave a deep V between the lobes.
            t = j/5
            base = (-18-t*3, d*(.42+4*t), 1.58-t)
            point = (-47-29*t*t, d*(1.4+20*t), 2.62-6.1*t)
            tip = "ink" if j>=4 else "carrot"
            shaft = "amber_arc" if j==5 else "carrot"
            _feather(s, "Tail", base, point, 4.13, d*t*1.95,
                     ("ink","carrot",tip,shaft), 1.16, -t)


def _airfoil(s, part, d, controls):
    # Feather vanes overlap this closed, cambered surface across the elbow.
    outline = [(1,0), (.92,-.84), (.63,-1), (.23,-.8), (0,-.61),
               (.2,.3), (.6,1), (.88,.84)]
    rows = [[(back+u*(front-back), d*y, z+h*v) for u,v in outline]
            for y,front,back,z,h in controls]
    if d<0:
        rows.reverse()
    _surface(s, part, rows, lambda j,i: "ink" if i in (0,7) else "carrot")


def _wing(s, side, d):
    p,t = "Wing"+side, "Tip"+side
    s.pivot(p, (9,d*8,3))
    s.pivot(t, (15,d*60,9))
    _airfoil(s, p, d, [(5,16,-17,3,5.6), (17,14,-22,4,5), (31,10,-25,5,4.1),
                        (41,12,-22,6,3.35), (58,20,-14,9,3), (64,17,-10,9.41,2.43)])
    for j in range(10):
        f = j/9
        arc = 4*f*(1-f)
        x, y, z = 7-6*arc+4*f, 9+48*f, 3+6*f
        _feather(s, p, (x,d*y,z-1.1), (-37-5*arc+5*f,d*(y+7),z-3.4),
                 5.48, 1.67*d, ("carrot","white","ink","carrot"), 1.28)
        _feather(s, p, (x+2,d*y,z+3.3-f), (-23-6*arc+5*f,d*(y+10),z+1.72),
                 5.43, 1.64*d, ("carrot","carrot","carrot","ink"), 1.39)
    _airfoil(s, t, d, [(54,17,-10,8,2.54), (62,20,-13,9,2.73),
                        (73,16,-12,9.6,2.13), (84,10,-6,10.4,1.61), (92,3,-3,11,1)])
    # Fingered wing tips sweep well aft of the wrist. Broad light windows on
    # both surfaces mark the kink in each wing even against a backlit sky.
    fan = [(-32,68), (-34,76), (-36,86), (-37,97), (-35,106),
           (-29,114), (-20,120), (-10,118), (-1,112), (6,101)]
    for j,(tx,ty) in enumerate(fan):
        root = (-9+2.54*j,d*(56+1.17*j),7.49+.15*j)
        tip = (tx,d*ty,7+6*j/9)
        bow = -d*(1.12+.34*j)
        _feather(s, t, root, tip, 5.51, bow, ("carrot","white","ink","carrot"),
                 1.39, 1.33+.25*j)
        mid = add(root, mul(sub(tip,root), .57))
        for k in (-1,1):
            _feather(s, t, add(root,(0,0,k*1.72)), add(mid,(0,0,k*1.83+1)),
                     4.73, bow*.47, ("carrot","white","white","carrot"), 1.09)
    for j in range(3):
        x,y = 14-5*j, 70-2*j
        for k in (-1,1):
            ball(s, t, "amber_arc", (x,d*y,9.3+k*2.42), (1.21,3.14,.94),
                 rot=(0,0,18*d), n=7, rings=4)


def build(s):
    _body(s)
    _head(s)
    _tail(s)
    _wing(s, "L", 1)
    _wing(s, "R", -1)
