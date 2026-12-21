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
import ny_cedar
import ny_maple
import ny_villa


# Select the original unit, not its whole block. Cedar shares its lot with
# a standing tenement. Keep all three historic rolls in the damage pool.
RESTORED = frozenset((site.LOT, site.SEED) for site in (ny_maple, ny_villa, ny_cedar))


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


def _original_housing():
    """Keep the previous losses and their neighbours in precisely the same places."""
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
    return homes,historic


def farm_neighbourhood(lot):
    i,j = lot
    return 10 <= i < 16 and -14 <= j < -6


# Photographed stoops, roof fittings and street corners outside the farm.
_KEEP = {(10,-6),(19,-7),(2,27),(11,12),(26,21),(8,28),(14,10),(4,33),
         (12,37),(0,11),(0,22),(7,24),(5,25),(0,21),(1,12),(1,11)}


def _office_heights(cells,parcels):
    """Replay the original podium and damage rolls before selecting low offices."""
    import ny_access
    import ny_blocks

    class Profile(ny_access._Surveyor):
        def office(self,area,x,y,w,h,base,u,v,a,b,z,floors,collapse):
            self.height = z

    for lot,(_,_,kind) in sorted(parcels.items()):
        if kind!="block" or cells[lot] in STOCK:
            continue
        i,j=lot
        survey=Profile(None,"NY_"+cells[lot])
        survey.lot=lot
        x,y=plan.metres((i+.5,j+.5))
        ny_blocks._tower(survey,Random(7761+453*i+j),x,y,plan.DX-18,plan.DY-18,cells[lot])
        yield lot,survey.height


def _distribute(candidates,quota):
    """Balance neighbouring 4×4 street groups before taking a second unit on a lot."""
    areas=defaultdict(list)
    for priority,lot,n in candidates:
        areas[lot[0]//4,lot[1]//4].append((priority,lot,n))
    shares={k:len(rows)*quota for k,rows in areas.items()}
    occupied=set()
    def cost(row):
        rank,(i,j),n=row
        adjacent=sum((i+a,j+b) in occupied for a,b in ((1,0),(-1,0),(0,1),(0,-1)))
        return (i,j) in occupied,adjacent,rank,i,j,n
    for _ in range(quota):
        # Neighbourhood with the greatest outstanding share first, then
        # the least adjacent new damage. Prefer a lower building on ties.
        key=max(areas,key=shares.get)
        selected=min(areas[key],key=cost)
        _,lot,n=selected
        areas[key].remove(selected)
        occupied.add(lot)
        shares[key]-=len(candidates)
        if not areas[key]:
            del areas[key]
        yield lot,n


@lru_cache(maxsize=1)
def _damage():
    cells,parcels=plan.lots()
    homes,historic=_original_housing()
    before=Counter()
    candidates=defaultdict(list)
    offices=dict(_office_heights(cells,parcels))
    for lot,(_,_,kind) in sorted(parcels.items()):
        district=cells[lot]
        if kind in ("park","farm","plaza"):
            continue
        if lot in homes:
            group=homes[lot]
            for n,unit in enumerate(group):
                if unit.ruined:
                    continue
                before[district]+=1
                if not farm_neighbourhood(lot) and lot not in _KEEP:
                    # Scatter losses across both small homes and apartments.
                    rank=(any(u.ruined for u in group),
                          unit.floors*.07+Random(unit.seed+109).random())
                    candidates[district].append((rank,lot,n))
        else:
            # Historic rows contain three separate homes. Count each public
            # or landmark campus once, without outbuildings and service doors.
            before[district]+=3 if kind=="tenement" else 1
            if lot in offices and lot not in _KEEP and offices[lot]<70:
                candidates[district].append((offices[lot],lot,None))

    fallen=set()
    cumulative=assigned=0
    districts={}
    for district,count in sorted(before.items()):
        cumulative+=count
        quota=round(cumulative/3)-assigned
        assert quota<=len(candidates[district]),district
        for lot,n in _distribute(candidates[district],quota):
            if n is None:
                fallen.add(lot)
            else:
                homes[lot][n]=replace(homes[lot][n],ruined=True)
        assigned+=quota
        districts[district]=dict(before=count,removed=quota,standing=count-quota)
    assert assigned==round(sum(before.values())/3)
    report=dict(before=sum(before.values()),removed=assigned,standing=sum(before.values())-assigned,
                removed_offices=len(fallen),removed_homes=assigned-len(fallen),
                districts=districts)
    return ({lot:tuple(units) for lot,units in homes.items()},historic),frozenset(fallen),report


def inventory():
    return _damage()[0]


def fallen_offices():
    return _damage()[1]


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
    report=_damage()[2]
    assert losses==round(total/5)+report["removed_homes"]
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
    # Keep the seeded historical damage roll stable for every other building.
    for lot,seed in RESTORED:
        assert any(h.seed==seed and h.ruined for h in homes[lot])
        by_district[cells[lot]]-=1
    restored=len(RESTORED)
    shapes["gable"]+=restored
    return dict(total=total, historic=historic, destroyed=losses-restored, standing=total-losses+restored,
                restored_from_original_losses=restored,
                city_buildings=report,
                nearby_pairs=len(gaps),minimum_projected_gap_m=round(min(gaps),3),
                destroyed_by_district=dict(sorted(by_district.items())),
                standing_nonhistoric_shapes=dict(sorted(shapes.items())))


if __name__=="__main__":
    import json
    print(json.dumps(survey(),indent=2))
