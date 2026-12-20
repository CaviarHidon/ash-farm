"""Check Streetworks source faces against walk routes and glazed openings.

Run with Python -B. Select individual layers with --modules city_railworks ...
Use the same packed 10-float instances and 9-float panes as FarmStreetworks.
The only file written is the JSON report. No FBX, Blender or UE is required.
"""
import argparse
from collections import Counter, defaultdict
from copy import copy
from itertools import product
import json
from math import floor, hypot
from pathlib import Path

import city_kit
import lost_city
import ny_architecture
import ny_clearance as clearance
import ny_glazing
from station_geometry import add, cross, dot, mul, sub, unit


REPORT = city_kit.ROOT/"Saved/Streetworks/audit-test.json"


def xyz(p):
    return [round(v,4) for v in p]


def center(p):
    return clearance.local(city_kit.ue(p))


def intersects(a,b):
    return (a[0]<=b[1] and a[1]>=b[0] and a[2]<=b[3] and a[3]>=b[2]
            and a[4]<=b[5] and a[5]>=b[4])


def extent(p,q):
    return (p[0]-q[0],p[0]+q[0],p[1]-q[1],p[1]+q[1],p[2]-q[2],p[2]+q[2])


def transform(row):
    # MakeFromXZ preserves the first axis. Undo both UE's XY permutation
    # and the FBX Y reversal before taking the cross product in city space.
    p = center(row[:3])
    x,z = city_kit.ue(row[3:6]),city_kit.ue(row[6:9])
    y = unit(cross(z,x))
    return p,x,mul(y,row[9]),mul(unit(cross(x,y)),hypot(*z))


def point(t,v):
    p,x,y,z = t
    a,b,c = v
    return (p[0]+a*x[0]+b*y[0]+c*z[0],
            p[1]+a*x[1]+b*y[1]+c*z[1],
            p[2]+a*x[2]+b*y[2]+c*z[2])


class Model:
    def __init__(self,mesh):
        self.vertices = [mul(v,.01) for v in mesh.vertices]
        self.faces = [(mesh.slots[m],f) for m,f in zip(mesh.indices,mesh.faces)]
        box = clearance.bounds(self.vertices)
        self.mid = tuple((a+b)*.5 for a,b in zip(box[::2],box[1::2]))
        self.half = tuple((b-a)*.5 for a,b in zip(box[::2],box[1::2]))

    def box(self,t):
        a,b,c = self.half
        return extent(point(t,self.mid),tuple(a*abs(x)+b*abs(y)+c*abs(z)
                                              for x,y,z in zip(*t[1:])))


def voxels(box):
    # Index entire window banks, including both endpoints of long rows.
    return product(*(range(floor(a/5),floor(b/5)+1) for a,b in zip(box[::2],box[1::2])))


class Opening:
    __slots__ = ("index","p","u","v","normal","across","up","cols","rows","peak","depth","box")

    def __init__(self,index,row):
        self.index = index
        self.p = center(row[:3])
        kind,self.cols,self.rows,_ = row[9:]
        self.peak = kind==1
        self.depth = .0047 if self.peak else .006
        u,v = mul(city_kit.ue(row[3:6]),.01),mul(city_kit.ue(row[6:9]),.01)
        self.normal = unit(cross(u,v))
        self.u,self.v = mul(u,1/self.cols),mul(v,1/self.rows)
        # Convert to units of a single cell of this bank, just as the
        # MakeFromXY frame in FFarmWindowScene::Build does.
        self.across = mul(unit(u),self.cols/hypot(*u))
        self.up = mul(cross(self.normal,unit(u)),self.rows/hypot(*v))
        self.box = extent(self.p,tuple((abs(a)+abs(b))*.5+self.depth for a,b in zip(u,v)))

    def check(self,vertices,faces):
        # Work in dimensionless U,V and signed metres normal to the glass.
        # A facade attachment in front of a pane is not an intrusion.
        p,u,v,n = self.p,self.across,self.up,self.normal
        dx,dy,dn = self.cols*.5-dot(p,u), self.rows*.5-dot(p,v), -dot(p,n)
        depths = [dot(q,n)+dn for q in vertices]
        if min(depths)>self.depth or max(depths)<-self.depth:
            return
        cells = set()
        for material,face in faces:
            if all(depths[i]>self.depth for i in face) or all(depths[i]<-self.depth for i in face):
                continue
            poly = [(dot(vertices[i],u)+dx,dot(vertices[i],v)+dy,depths[i]) for i in face]
            poly = clearance.clip(poly,2,-self.depth,1)
            if not poly:
                continue
            poly = clearance.clip(poly,2,self.depth,-1)
            if not poly:
                continue
            a,b,c,d,_,_ = clearance.bounds(poly)
            for col in range(max(0,floor(a)),min(self.cols,floor(b)+1)):
                for row in range(max(0,floor(c)),min(self.rows,floor(d)+1)):
                    if (col,row) in cells:
                        continue
                    # build_glazing.frame has a 92.5% clear seal. PeakLite
                    # uses the triangular aperture of FarmGlazing::Trace.
                    if self.peak:
                        cut = [(x,y,z,2*(x-col-.5)+y-row-.5,-2*(x-col-.5)+y-row-.5)
                               for x,y,z in poly]
                        limits = ((1,row+.04,1),(3,.46,-1),(4,.46,-1))
                    else:
                        cut = poly
                        limits = ((0,col+.0375,1),(0,col+.9625,-1),
                                  (1,row+.0375,1),(1,row+.9625,-1))
                    for axis,lim,side in limits:
                        cut = clearance.clip(cut,axis,lim,side)
                        if not cut:
                            break
                    if cut:
                        cells.add((col,row))
                        q = add(p,add(mul(self.u,col+.5-self.cols*.5),
                                      mul(self.v,row+.5-self.rows*.5)))
                        x,y,_ = (sum(a)/len(cut) for a in list(zip(*cut))[:3])
                        at = add(q,add(mul(self.u,x-col-.5),mul(self.v,y-row-.5)))
                        yield dict(opening=self.index,col=col,row=row,material=material,
                                   pane_center_m=xyz(q),at_m=xyz(at))


def windows():
    data = ny_glazing.OUTPUT.read_bytes()
    rows = int.from_bytes(data[4:8],"little")
    if data[:4]!=b"AFGL" or len(data)!=8+rows*ny_glazing.RECORD.size:
        raise ValueError("Invalid glazing schedule")
    grid = defaultdict(list)
    counts = Counter()
    for i,record in enumerate(ny_glazing.RECORD.iter_unpack(memoryview(data)[8:])):
        # 2/3 are bricks, 16+ use moving warehouse-component pivots.
        if record[9] in (2,3) or record[9]>=16:
            continue
        opening = Opening(i,record)
        counts[record[9]] += opening.rows*opening.cols
        for key in voxels(opening.box):
            grid[key].append(opening)
    return grid,counts


def route_hit(seg,vertices,faces):
    # Preserve Segment.test's continuous swept volume and actual grade. A
    # temporary segment ensures repeated tests cannot modify floor support
    # or inherit an earlier model's first obstruction.
    local = [seg.frame(q) for q in vertices]
    a,b,c,d,e,f = clearance.bounds(local)
    if (a>seg.length or b<0 or c>clearance.RADIUS or d<-clearance.RADIUS or
            e>clearance.HEIGHT or f<=clearance.STEP+clearance.EPS):
        return
    test = copy(seg)
    test.spans = []
    test.obstacle = None
    for material,face in faces:
        test.test("Streetworks",material,[local[i] for i in face])
        if test.obstacle:
            return dict(material=material,at_m=test.obstacle["at_m"])


PANE_FACES = [("glass",face) for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),
                                         (1,2,6,5),(2,3,7,6),(3,0,4,7))]


def street_pane(row):
    # AddPane uses kind 8. Build applies MakeFromXY and the full dimensions
    # (no sash trim) to a unit cube with a thickness of 1.2 cm. Up can be
    # horizontal on a shelter roof. Preserve all six faces for edge contacts.
    p = center(row[:3])
    u,v = city_kit.ue(row[3:6]),city_kit.ue(row[6:9])
    n = unit(cross(u,v))
    t = p,mul(u,.01),mul(cross(n,unit(u)),hypot(*v)*.01),n
    return [point(t,(x,y,z)) for z in (-.006,.006)
            for x,y in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]


def scan(city,scene):
    grid,counts = windows()
    print("GLAZING",sum(counts.values()),"panes",flush=True)
    hits = defaultdict(list)
    suspects = []
    models = {}
    checked = Counter()

    def nearby(box):
        segments = set()
        if box[5]>scene.low and box[4]<=scene.high:
            segments = {seg for key in clearance.tiles(box) for seg in scene.grid.get(key,())
                        if box[5]>seg.box[4]+2*clearance.STEP+clearance.EPS and intersects(box,seg.box)}
        candidates = {w for key in voxels(box) for w in grid.get(key,()) if intersects(w.box,box)}
        checked["segment_pairs"] += len(segments)
        checked["opening_pairs"] += len(candidates)
        return segments,candidates

    def probe(vertices,faces,details,segments,candidates):
        for seg in segments:
            result = route_hit(seg,vertices,faces)
            if result:
                hits[seg].append({**details,**result})
        for opening in sorted(candidates,key=lambda w:w.index):
            for hit in opening.check(vertices,faces):
                suspects.append({**details,**hit})

    for (name,reach),data in sorted(city.records.items()):
        if name not in models:
            models[name] = Model(city.station.groups[name])
        model = models[name]
        for i,row in enumerate(city_kit.INSTANCE.iter_unpack(data)):
            t = transform(row)
            box = model.box(t)
            checked["instances"] += 1
            segments,candidates = nearby(box)
            if not (segments or candidates):
                continue
            checked["instances_after_pruning"] += 1
            vertices = [point(t,v) for v in model.vertices]
            details = dict(model=name,module=city.origins[name],reach_cm=reach,
                           batch_index=i,location_m=xyz(t[0]),ue_cm=xyz(row[:3]))
            probe(vertices,model.faces,details,segments,candidates)
    if checked["instances"]!=len(city.seen):
        raise ValueError("Instance count does not match packed records")
    # Probe the *existing* opening index only. New panes do not become
    # targets for their own shelter's posts, roof gaskets or neighbouring glass.
    checked["street_panes"] = len(city.panes)
    previous = len(suspects)
    for i,(packed,module) in enumerate(city.panes.items()):
        row = city_kit.PANE.unpack(packed)
        vertices = street_pane(row)
        segments,candidates = nearby(clearance.bounds(vertices))
        if not (segments or candidates):
            continue
        checked["street_panes_after_pruning"] += 1
        details = dict(model="StreetPane",module=module,pane_index=i,
                       location_m=xyz(center(row[:3])),ue_cm=xyz(row[:3]))
        probe(vertices,PANE_FACES,details,segments,candidates)
    checked["street_pane_suspects"] = len(suspects)-previous
    print("STREETWORKS",dict(checked),"window suspects",len(suspects),flush=True)
    return hits,dict(checked),dict(panes=sum(counts.values()),by_kind=dict(counts),suspects=suspects)


def classify(scene,hits):
    mandatory,optional,baseline = [],[],[]
    groups = {}
    for category,entries in scene.routes.items():
        summary = dict(total=len(entries),passed=0,variants=0,viable_before=0,viable_after=0)
        for name,routes in entries.items():
            blocked,clear,initial = [],[],[]
            summary["variants"] += len(routes)
            for index,path in enumerate(routes):
                problem = next(filter(None,(s.issue() for s in path)),None)
                if problem:
                    initial.append(dict(variant=index,issue=problem))
                    continue
                summary["viable_before"] += 1
                issues = [dict(segment=i,**hit) for i,s in enumerate(path) for hit in hits.get(s,())]
                if issues:
                    blocked.append(dict(variant=index,issues=issues))
                else:
                    summary["viable_after"] += 1
                    clear.append(index)
            if clear:
                summary["passed"] += 1
            if blocked:
                record = dict(category=category,name=name,blocked=blocked,
                              surviving_variants=clear,preexisting_blocked=[v["variant"] for v in initial])
                (optional if clear else mandatory).append(record)
            elif not clear:
                baseline.append(dict(category=category,name=name,issues=initial))
        groups[category] = summary
    return dict(groups=groups,total=sum(g["total"] for g in groups.values()),
                passed=sum(g["passed"] for g in groups.values()),mandatory=mandatory,
                optional=optional,baseline_failures=baseline)


def audit(modules):
    city = city_kit.City().load(modules)
    scene = clearance.Survey()
    clearance.routes(scene)
    hits,checks,glass = scan(city,scene)
    # Rebuild source obstacles AND floor intervals for every candidate, not
    # just the first successful route in a previous ny_clearance report.
    print("Checking base route alternatives",flush=True)
    lost_city.build(scene,None)
    ny_architecture.build(scene)
    routes = classify(scene,hits)
    return dict(passed=routes["total"]==routes["passed"],modules=list(modules),
                models=len(city.models),checks=checks,routes=routes,glass=glass,
                coordinates="ny_plan metres, UE centimetres. Indices are zero-based.",
                method="Packed Streetworks transforms, source faces, frameless panes, continuous ny_clearance sweeps. "
                       "Only viable base alternatives count. Optional routes retain another clear path.",
                limits="Visual intersections before text baking. Streetworks has no Pawn collision. "
                       "Glass flags are advisory for world-space Windows.bin panes before breakage. "
                       "Pane-to-own-frame, warehouse components and runtime farm windows are excluded.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modules",nargs="+",default=city_kit.MODULES)
    parser.add_argument("--out",type=Path,default=REPORT)
    args = parser.parse_args()
    result = audit(args.modules)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    routes = result["routes"]
    print("STREET_AUDIT",routes["passed"],"/",routes["total"],"mandatory",len(routes["mandatory"]),
          "optional",len(routes["optional"]),"window suspects",len(result["glass"]["suspects"]),args.out)
    if not result["passed"]:
        raise SystemExit(1)


if __name__=="__main__":
    main()
