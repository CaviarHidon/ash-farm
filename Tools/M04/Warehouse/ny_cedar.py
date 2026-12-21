"""South-facing Cedar house on the west half of a Brooklyn residential lot."""

LOT = (15, -10)
SEED = 29092
X, Y, Z = 731., -384., .15
DOOR = 3.22
FLOORS = (.36, 3.51)


def steps():
    """Solid porch and treads, in metres relative to the front wall centre."""
    for lo, hi, top in ((-1.72, 0., FLOORS[0]), (-2.04, -1.72, .24), (-2.36, -2.04, .12)):
        yield (DOOR, (lo + hi) / 2, top / 2), (2.7, hi - lo, top)
