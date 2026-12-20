"""Connected residential streets. Indices identify intersections, never world positions.

Keep the rail and expedition alignments fixed. Between them, neighbouring streets
share a drift and change direction over several parcels. The same sampled lines
drive the curbs, the buildings, the atlas, and the pedestrian checks.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from math import cos, dist, pi, sin
from random import Random

import ny_plan as plan


def rim(lot):
    i,j = lot
    corners = (lot,(i+1,j),(i+1,j+1),(i,j+1))
    return tuple(zip(corners,corners[1:]+corners[:1]))


def key(a,b):
    return (a,b) if a<b else (b,a)


def _protected():
    import ny_transit
    fixed = set()
    def lock(path):
        for (x,y),(u,v) in zip(path,path[1:]):
            if x!=u and y!=v:
                continue
            n = abs(u-x)+abs(v-y)
            for k in range(n):
                def at(t):
                    return (x+(u-x)*t//n,y+(v-y)*t//n)
                fixed.add(key(at(k),at(k+1)))
    for path in ny_transit.LINES.values():
        lock(path)
    for name,path in plan.paths().items():
        if name.startswith("NY_Farm") or name=="NY_Approach":
            continue
        lock([(round((x/100-plan.ORIGIN[0])/plan.DX),
               round((y/100-plan.ORIGIN[1])/plan.DY)) for x,y,_ in path])
    return fixed


def _thin(roads,free):
    # Merge side and rear yards. Every building keeps at least one long
    # frontage. Protect the last two arms of each junction, then reconnect
    # components if a circuit has been severed from the main network.
    kept = set(roads)
    degree = Counter(p for edge in roads for p in edge)
    scores = []
    for a,b in sorted(free):
        i,j = a
        horizontal = a[1]==b[1]
        # Different neighbourhoods have different prevailing axes.
        weave = sin(.56*i+.34*j)+cos(.75*j-.29*i)
        score = Random(27417+1271*i+31*j+int(horizontal)).random()
        score += (.025+.18*weave) * (1 if horizontal else -1)
        scores.append((score,a,b))
    for score,a,b in sorted(scores):
        if min(degree[a],degree[b])<=2 or (score>.59 and max(degree[a],degree[b])<4):
            continue
        i,j = a
        if j==b[1] and any(((i,v),(i+1,v)) not in kept for v in (j-1,j+1)):
            continue
        kept.remove((a,b))
        degree[a]-=1
        degree[b]-=1
    roots = {p:p for p in degree}
    def root(a):
        while a!=roots[a]:
            roots[a]=roots[roots[a]]
            a=roots[a]
        return a
    for a,b in sorted(kept):
        roots[root(a)]=root(b)
    for _,a,b in reversed(sorted(scores)):
        if root(a)!=root(b):
            kept.add((a,b))
            roots[root(a)]=root(b)
    return kept


@lru_cache(maxsize=1)
def layout():
    import ny_housing
    cells,parcels = plan.lots()
    roads = plan.roads(parcels)
    housing = {k for k,(_,_,kind) in parcels.items()
               if kind=="block" and cells[k] in ny_housing.STOCK}
    shared = Counter(key(a,b) for lot in housing for a,b in rim(lot))
    protected = _protected()
    local = {edge for edge,n in shared.items() if n==2} - protected
    tour = {key(a,b) for lot in ny_housing.TOUR for a,b in rim(lot)}
    free = local-{rim(p)[0] for p in ny_housing.TOUR}
    kept = _thin(roads,local-{rim(p)[0] for p in ny_housing.TOUR})
    fixed = {p for edge in kept-free for p in edge}
    fixed.update(p for edge in tour for p in edge)
    nodes = {}
    for i,j in {p for edge in roads for p in edge}:
        x,y = plan.metres((i,j))
        if (i,j) not in fixed:
            # Bend the streets in broad ribbons, then stagger the landings.
            # More variation across the ribbon than along its normal keeps
            # each pair of neighbouring streets far enough apart to build on.
            r = Random(65191+1499*i+19*j)
            x += 8.8*sin(.94*j+.21*i)+3.5*cos(.39*j-.43*i)+r.uniform(-1.9,1.9)
            y += 6.9*sin(.93*i-.18*j)+2.9*cos(.31*j+.47*i)+r.uniform(-1.6,1.6)
        nodes[i,j]=(x,y)
    # Where a street turns into a perpendicular lane, cut the corner and
    # feed the same diagonal tangent to both spans. Keep station ramps fixed.
    links=defaultdict(list)
    for a,b in sorted(kept):
        links[a].append(b)
        links[b].append(a)
    elbows={}
    for p,g in links.items():
        if len(g)!=2 or p in fixed:
            continue
        a,b=g
        if a[0]!=b[0] and a[1]!=b[1]:
            elbows[p]=g
    original=nodes.copy()
    for p,(a,b) in elbows.items():
        nodes[p]=tuple(.76*z+.12*(u+v) for z,u,v in zip(original[p],original[a],original[b]))
    # Give streets at the edge of the district a sweeping inside curb. The
    # other bank, a fixed civic apron or the lip of the valley, stays put.
    fixed_lots = {k for k,(w,h,t) in parcels.items() if w*h>1 or t=="plaza"}
    reserved=set()
    for i,j in fixed_lots:
        w,h,_=parcels[i,j]
        for x in range(i,i+w):
            for y in range(j,j+h):
                reserved.update(key(a,b) for a,b in rim((x,y)))
    for e in shared:
        if e not in protected and e not in reserved and e not in tour and shared[e]==1:
            free.add(e)
    return kept,free,nodes,housing,elbows


def node(a):
    return layout()[2][a]


def width(a,b):
    """Half-width of the travelled strip in metres, excluding the curb."""
    kept,free = layout()[:2]
    e=key(a,b)
    if e not in kept:
        return 0.
    if e not in free:
        return 5.
    (i,j),(u,v)=e
    return (3.15,3.65,4.15,3.35,4.5)[(j+i//4 if i!=u else 2*i+j//5)%5]


def _slope(a,b):
    # Derivative normal to a street at its first intersection. The previous
    # span sets the arriving direction at a through junction.
    kept,free,nodes=layout()[:3]
    i,j=a
    u,v=b
    k=(2*i-u,2*j-v)
    axis=int(i!=u)
    if key(k,a) in kept:
        if key(k,a) not in free:
            return 0.
        return (nodes[b][axis]-nodes[k][axis])*.5
    return (nodes[b][axis]-nodes[a][axis])*.8


@lru_cache(maxsize=None)
def line(a,b):
    """Shared road centre or garden partition, ordered from a to b."""
    if b<a:
        return line(b,a)[::-1]
    kept,free,nodes,housing,elbows=layout()
    x,y=nodes[a]
    u,v=nodes[b]
    if (a,b) not in free or (a,b) not in kept:
        return ((x,y),(u,v))
    i,j=a
    across = i!=b[0]
    r=Random(82361+i*7151+j*419+int(across))
    # Three alignments: a long sweep, a reverse bend and a diagonal offset.
    # Blending out at both ends lets adjacent spans share a tangent.
    sweep = r.uniform(1.6,4.3)*r.choice((-1,1))
    reverse = 0.
    choice = r.random()
    if choice<.29:
        reverse,sweep = sweep*.79,sweep*.23
    elif choice<.5:
        sweep *= .24
    neighbour=(i,j-1) if across else (i-1,j)
    apron = a not in housing or neighbour not in housing
    if apron:
        sweep = (1 if a in housing else -1)*r.uniform(1.8,4.5)
        reverse=0.
    chord = (v-y) if across else (u-x)
    m,n = _slope(a,b)-chord,-_slope(b,a)-chord
    if apron:
        m=n=0.
    import ny_housing
    if a in ny_housing.TOUR or neighbour in ny_housing.TOUR:
        m=n=0.
        sweep*=.43
        reverse*=.43
    start=(u-x,v-y+m) if across else (u-x+m,v-y)
    end=(u-x,v-y+n) if across else (u-x+n,v-y)
    def tangent(p,q):
        before=next(k for k in elbows[p] if k!=q)
        return tuple(.42*(v-u) for u,v in zip(nodes[before],nodes[q]))
    if a in elbows:
        start=tangent(a,b)
    if b in elbows:
        end=tuple(-v for v in tangent(b,a))
    if a in elbows or b in elbows:
        sweep*=.43
        reverse*=.27
    result=[]
    for k in range(13):
        t=k/12
        bend = sin(pi*t)**2*(sweep+reverse*sin(2*pi*t))
        def at(z,k,lo,hi):
            return z+(k-z)*t*t*(3-2*t)+t*(1-t)*((1-t)*lo-t*hi)
        result.append((at(x,u,start[0],end[0])+(0 if across else bend),
                       at(y,v,start[1],end[1])+(bend if across else 0)))
    result[0],result[-1]=nodes[a],nodes[b]
    return tuple(result)


def links():
    return sorted(layout()[0])


def walks():
    """Connected on-road walks through the four different housing districts."""
    tours = {
        "Brooklyn": ((19,-6),(20,-6),(20,-7),(21,-7)),
        "Queens": ((15,12),(15,11),(16,11),(16,10),(17,10)),
        "Harlem": ((4,30),(4,29),(5,29),(5,30)),
        "Bronx": ((16,39),(17,39),(17,38),(18,38),(18,39)),
    }
    for name,path in tours.items():
        points=[node(path[0])]
        for a,b in zip(path,path[1:]):
            assert key(a,b) in layout()[0]
            points.extend(line(a,b)[1:])
        yield "NY_Lanes_"+name,[plan.world(x,y) for x,y in points]


def survey():
    kept,free,nodes,housing,elbows=layout()
    all_edges={key(a,b) for p in housing for a,b in rim(p)}
    degree=Counter(p for e in kept for p in e)
    shared={p for e in free for p in e}
    curved = kept & free
    # Count the actual geometry, including a tolerance for barely displaced
    # roads. A camera should never find a run of four identical street boxes.
    def straight(a,b):
        axis=int(a[1]==b[1])
        return key(a,b) in kept and all(abs(p[axis]-plan.metres(a)[axis])<1.
                                         for p in line(a,b))
    regular={lot for lot in housing if all(straight(*edge) for edge in rim(lot))}
    squares=sum({(i+1,j),(i,j+1),(i+1,j+1)}<=regular for i,j in regular)
    assert not squares,"Four adjacent unbroken residential street boxes"
    assert all(any(key(a,b) in kept for a,b in rim(p)[::2]) for p in housing)
    assert all(line(a,b)[0]==nodes[a] and line(a,b)[-1]==nodes[b] for a,b in kept)
    assert min(degree.values())>=2
    return dict(residential_edges_before=len(all_edges),removed=len(all_edges-kept),
                residential_lots=len(housing),straight_sided_lots=len(regular),
                intact_2x2_grids=squares,
                curved=len(curved),rounded_turns=len(elbows),
                offset_junctions=sum(nodes[p]!=plan.metres(p) for p in shared),
                t_junctions=sum(degree[p]==3 for p in shared),
                through_junctions=sum(degree[p]==4 for p in shared),
                length_m=round(sum(dist(x,y) for e in kept for x,y in zip(line(*e),line(*e)[1:])),1))
