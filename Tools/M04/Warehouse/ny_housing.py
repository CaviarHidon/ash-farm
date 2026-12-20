"""Residential footprints, neighbourhoods and war damage in ny_plan metres.

Plan the whole street before drawing any geometry. The FBX, door survey, light
rigs, detail tiles and atlas must all agree even if one half of a lot is gone.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache
from math import cos, sin, radians
from random import Random

import ny_plan as plan
import ny_frontage


@dataclass(frozen=True)
class Home:
    x: float
    y: float
    w: float
    h: float
    floors: int  # above the walk-in ground floor
    wall: str
    style: str
    seed: int
    detached: bool = False
    ruined: bool = False
    yaw: float = 0.
    frontage: int = 0


# Each four-by-three group of streets favours one family of related silhouettes.
# Neighbouring wings alternate setbacks even when they share a cornice line.
STOCK = {
    "Brooklyn": (("mansard","corner","terrace"), ("wing","gable","mansard"),
                 ("sawtooth","terrace","corner"), ("court","wing","terrace")),
    "Harlem": (("corner","mansard","court"), ("terrace","corner","wing"),
               ("mansard","court","terrace")),
    "Bronx": (("court","wing","corner"), ("split","court","wing"),
              ("wing","split","terrace")),
    "Queens": (("hip","gable","corner"), ("gambrel","wing","gable"),
               ("terrace","sawtooth","split"), ("gable","hip","mansard")),
}
HEIGHTS = {"Harlem":(4,8), "Bronx":(3,7), "Queens":(2,5), "Brooklyn":(3,6)}
DETACHED = ("gable","hip","gambrel","sawtooth")

# These frontages are the ten furnished stops in ny_views.INTERIORS. On double
# lots the original east unit was positioned *after* rolling west window damage.
# Pin its centre line and depth so a new roof cannot move the doorway or signage.
TOUR = {(12,-7), (12,-8), (14,-9), (11,-11), (14,-10),
        (10,-11), (11,-9), (14,-11), (13,-8)}
EAST_UNIT = {
    (10,-11): (-417.925838,14.564549), (11,-9): (-341.119090,19.994524),
    (12,-8): (-301.675050,17.847918), (12,-7): (-261.190400,19.580795),
    (14,-11): (-422.269048,17.213049), (14,-9): (-336.572314,17.562028),
}


def _parcel(lot, district):
    i,j = lot
    x,y = plan.metres((i+.5,j+.5))
    w,h = plan.DX-14,plan.DY-14
    seed = 7761+453*i+j
    r = Random(seed)
    neighbourhood = i//4+2*(j//3)
    stock = STOCK[district]
    styles = stock[neighbourhood % len(stock)]
    detached = district=="Queens" and r.random()<.32
    if detached:
        styles = tuple(DETACHED[(neighbourhood+n)%4] for n in range(3))
        spans = ((0,.5),(.5,1))
    else:
        single = r.random()<.37
        split = r.uniform(.41,.59)
        spans = ((0,1),) if single else ((0,split),(split,1))
    start_style = Random(seed*73).choices(range(3), weights=(6,3,1))[0]
    for index,(left,right) in enumerate(spans):
        unit_seed = 2*seed+index
        if index:
            r = Random(unit_seed)
        if detached:
            u,v = x+(2*index-1)*w*.245, y+r.uniform(-.02,.07)*h
            width,depth = .36*w, 2*r.uniform(.23,.31)*h
            floors = r.randrange(2)
            wall = r.choice(("concrete","sandstone","canvas","rust","wood"))
        else:
            u = x+w*(left+right-1)*.5
            width,depth = w*(right-left)-1.2,h*r.uniform(.55,.79)
            v = y-h/2+depth/2+r.uniform(1.7,h-depth-.6)
            if index and lot in EAST_UNIT:
                v,depth = EAST_UNIT[lot]
            floors = r.randint(*HEIGHTS[district])
            wall = r.choice(("shale","rust","concrete_dark","sandstone","concrete","oxblood"))
        yield Home(u,v,width,depth,floors,wall,styles[(start_style+index)%3],unit_seed,detached)


@lru_cache(maxsize=1)
def inventory():
    """Count buildings, not parcels. Keep all three shops in historic rows."""
    cells,parcels = plan.lots()
    homes = {}
    candidates = defaultdict(list)
    historic = 0
    for lot,(_,_,kind) in sorted(parcels.items()):
        district = cells[lot]
        if kind=="tenement":
            historic += 3
        if kind!="block" or district not in STOCK:
            continue
        homes[lot] = list(_parcel(lot,district))
        if lot not in TOUR:
            homes[lot] = ny_frontage.place(lot,homes[lot])
            for n,unit in enumerate(homes[lot]):
                # A shared impact and an individual roll allow both empty blocks
                # and intact homes next to a single collapsed party wall.
                impact = Random(unit.seed//2+11743).random()
                score = .32*impact + .68*Random(unit.seed+31337).random()
                candidates[district].append((score,lot,n))
    total = historic + sum(map(len,homes.values()))
    losses = round(total/5)
    available = sum(map(len,candidates.values()))
    assigned = 0
    cumulative = 0
    for district,units in sorted(candidates.items()):
        cumulative += len(units)
        quota = round(losses*cumulative/available)-assigned
        for _,lot,n in sorted(units)[:quota]:
            homes[lot][n] = replace(homes[lot][n],ruined=True)
        assigned += quota
    assert assigned==losses
    return {lot:tuple(units) for lot,units in homes.items()},historic


def _separation(home,other):
    # Separating axes of both oriented rectangles, in city metres.
    def axes(h):
        c,s=cos(radians(h.yaw)),sin(radians(h.yaw))
        return ((c,s),(-s,c))
    def projection(h,axis):
        (a,b),(c,d)=axes(h)
        x,y=axis
        return .5*(h.w*abs(x*a+y*b)+h.h*abs(x*c+y*d))
    return max(abs((home.x-other.x)*x+(home.y-other.y)*y)
               -projection(home,(x,y))-projection(other,(x,y))
               for x,y in axes(home)+axes(other))


def survey():
    """Validate the housing stock and report the denominator used by the atlas."""
    homes,historic = inventory()
    cells,_ = plan.lots()
    units = [u for group in homes.values() for u in group]
    losses = sum(u.ruined for u in units)
    total = len(units)+historic
    assert losses==round(total/5)
    assert not any(u.ruined for lot in TOUR for u in homes[lot])
    gaps=[]
    for lot,group in homes.items():
        assert len({u.style for u in group})==len(group)
        i,j=lot
        for u in group:
            c,s = cos(radians(u.yaw)),sin(radians(u.yaw))
            for a,b,k in ny_frontage.limits(lot):
                assert a*u.x+b*u.y-.5*(abs(a*c+b*s)*u.w+abs(b*c-a*s)*u.h)>k+.75,(lot,u)
            for x in range(i-1,i+2):
                for y in range(j-1,j+2):
                    for other in homes.get((x,y),()):
                        if u.seed<other.seed:
                            gaps.append(_separation(u,other))
                            assert gaps[-1]>1.,(lot,u,other)
    by_district = Counter(cells[lot] for lot,group in homes.items() for u in group if u.ruined)
    shapes = Counter(u.style for u in units if not u.ruined)
    assert set(by_district)==set(STOCK)
    assert set(shapes)=={style for stock in STOCK.values() for row in stock for style in row}
    return dict(total=total, historic=historic, destroyed=losses, standing=total-losses,
                nearby_pairs=len(gaps),minimum_projected_gap_m=round(min(gaps),3),
                destroyed_by_district=dict(sorted(by_district.items())),
                standing_nonhistoric_shapes=dict(sorted(shapes.items())))


if __name__=="__main__":
    import json
    print(json.dumps(survey(),indent=2))
