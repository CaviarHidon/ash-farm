"""Check the generated New York street mesh without Blender or an editor.

Run python -B Tools/M04/Warehouse/ny_clearance.py. This checks the geometry
before FBX and before text baking. verify_expedition.py independently checks
Pawn collision on the imported map, including the farm and the lower approach.
"""
import argparse
from collections import defaultdict
import json
from math import floor, hypot
from pathlib import Path

import lost_city
import ny_access
import ny_housing
import ny_curve
import ny_lanes
import ny_verges
import ny_plan as plan
import ny_transit
from station_geometry import Station


REPORT = Path(__file__).resolve().parents[3] / "ArtSource/Greyline/Checks/ny_clearance.json"
RADIUS, STEP, HEIGHT = .42, .20, 1.92
TILE = 12
EPS = .0001


def local(point):
    return tuple(c/100-o for c,o in zip(point, plan.ORIGIN))


def bounds(points):
    x,y,z = zip(*points)
    return min(x), max(x), min(y), max(y), min(z), max(z)


def tiles(box):
    for i in range(floor(box[0]/TILE), floor(box[1]/TILE)+1):
        for j in range(floor(box[2]/TILE), floor(box[3]/TILE)+1):
            yield i,j


def clip(poly, axis, limit, side):
    """Sutherland-Hodgman clip against one half-space of the swept volume."""
    out = []
    prev = poly[-1]
    for point in poly:
        a = side*(prev[axis]-limit)
        b = side*(point[axis]-limit)
        if (a<0) != (b<0):
            t = a/(a-b)
            out.append(tuple(u+(v-u)*t for u,v in zip(prev,point)))
        if b>=0:
            out.append(point)
        prev = point
    return out


class Segment:
    """A continuous upright, 84 cm wide sweep along a straight or sloping path."""
    def __init__(self, a, b):
        self.a = a
        x,y,z = a
        u,v,w = b
        self.length = hypot(u-x,v-y)
        self.dx, self.dy = (u-x)/self.length, (v-y)/self.length
        self.grade = (w-z)/self.length
        self.box = (min(x,u)-RADIUS, max(x,u)+RADIUS, min(y,v)-RADIUS, max(y,v)+RADIUS,
                    min(z,w)-STEP, max(z,w)+HEIGHT)
        self.spans = []
        self.obstacle = None

    def frame(self, point):
        x,y,z = point[0]-self.a[0], point[1]-self.a[1], point[2]-self.a[2]
        along = self.dx*x+self.dy*y
        return along, self.dx*y-self.dy*x, z-along*self.grade

    def at(self, distance):
        return [round(x+distance*u,3) for x,u in zip(self.a,(self.dx,self.dy,self.grade))]

    def test(self, group, material, poly):
        # Convert the route to a flat interval on the local U axis. The two
        # vertical limits now follow the grade even on a station access ramp.
        a,b,c,d,e,f = bounds(poly)
        if (b<0 or a>self.length or c>RADIUS or d<-RADIUS or e>HEIGHT or f<-STEP):
            return
        if f>STEP+EPS and not self.obstacle:
            cut = poly
            for axis,limit,side in ((0,0,1),(0,self.length,-1),(1,-RADIUS,1),
                                    (1,RADIUS,-1),(2,STEP+EPS,1),(2,HEIGHT,-1)):
                cut = clip(cut,axis,limit,side)
                if not cut:
                    break
            if cut:
                self.obstacle = dict(reason="obstruction", group=group, material=material,
                                     at_m=self.at(min(p[0] for p in cut)))
        if c>0 or d<0 or e>STEP:
            return
        # A short landing can cross one large level pavement face. Bound the
        # polygon to this segment before testing vertical agreement at its ends.
        for axis,limit,side in ((0,0,1),(0,self.length,-1),(2,-STEP,1),(2,STEP,-1)):
            poly = clip(poly,axis,limit,side)
            if not poly:
                return
        # The projected winding of a top face is positive. Intersect that face
        # with the centreline to obtain the interval supported by this surface.
        if sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(poly,poly[1:]+poly[:1]))<=0:
            return
        section = []
        for (u,v,z),(s,t,w) in zip(poly,poly[1:]+poly[:1]):
            if v==0 and abs(z)<=STEP:
                section.append(u)
            if v*t<0:
                ratio = v/(v-t)
                if abs(z+ratio*(w-z))<=STEP:
                    section.append(u+ratio*(s-u))
        if section:
            self.spans.append((min(section),max(section)))

    def issue(self):
        if self.obstacle:
            return self.obstacle
        if abs(self.grade)>1:
            return dict(reason="grade over 45 degrees",at_m=self.at(0))
        end = 0.
        for start,stop in sorted(self.spans):
            if start>end+EPS:
                break
            end = max(end,stop)
        if end<self.length-EPS:
            return dict(reason="missing centreline support",at_m=self.at(end))


class Survey(Station):
    """Stream primitives through a spatial index of candidate walk segments."""
    def __init__(self):
        super().__init__()
        self.grid = defaultdict(list)
        self.routes = defaultdict(dict)
        self.faces = 0
        self.low, self.high = 0, 0

    def route(self, category, name, points):
        path = [Segment(a,b) for a,b in zip(points,points[1:])]
        self.routes[category].setdefault(name,[]).append(path)
        for segment in path:
            self.low = min(self.low,segment.box[4])
            self.high = max(self.high,segment.box[5])
            for key in tiles(segment.box):
                self.grid[key].append(segment)

    def prism(self, group, mat, verts, faces):
        self.faces += len(faces)
        points = [local(v) for v in verts]
        box = bounds(points)
        a,b,c,d,e,f = box
        if e>self.high or f<self.low:
            return
        for seg in {s for key in tiles(box) for s in self.grid.get(key,())}:
            x,u,y,v,z,w = seg.box
            if b<x or a>u or d<y or c>v or f<z or e>w:
                continue
            transformed = [seg.frame(p) for p in points]
            for face in faces:
                seg.test(group,mat,[transformed[i] for i in face])

    def report(self):
        groups, failures, access = {}, [], {}
        for category, entries in self.routes.items():
            passed, length = 0, 0
            for name, candidates in entries.items():
                problems = []
                for path in candidates:
                    issue = next(filter(None,(s.issue() for s in path)),None)
                    if issue:
                        problems.append(issue)
                        continue
                    passed += 1
                    length += sum(s.length for s in path)
                    if len(candidates)>1 and problems:
                        access[name] = [s.at(0) for s in path]+[path[-1].at(path[-1].length)]
                    break
                else:
                    failures.append(dict(category=category,name=name,issues=problems))
            groups[category] = dict(total=len(entries), passed=passed, clear_length_xy_m=round(length,2))
        return dict(passed=not failures, frame="ny_plan local XYZ in metres", faces=self.faces,
                    method="Continuous upright rectangular clearance and projected centreline floor intervals",
                    limits="Source geometry before FBX and text baking. Exterior and ground-floor routes. See UE Pawn sweeps separately.",
                    width_m=2*RADIUS, height_m=HEIGHT, floor_tolerance_m=STEP,
                    groups=groups,
                    confirmed={key:list(self.routes[key]) for key in ("bridges","platforms","tunnels")
                               if groups[key]["passed"]==groups[key]["total"]},
                    alternative_crossings_m=access, failures=failures)


def routes(scene):
    cells,parcels,edges = plan.network()
    import ny_maple, ny_villa, ny_cedar
    doors,layouts = ny_access.entrances()
    # Check the original city and detail geometry all the way to the new steps.
    scene.route("residential_approaches","Maple 13,-7",
                [(ny_maple.X+1.65,ny_maple.Y+y,z) for y,z in
                 ((-12.,0.),(-7.,.106),(-3.,.15),(-1.92,.63),(-.05,.63))])
    scene.route("residential_approaches","Villa 11,-4",
                [(ny_villa.X+ny_villa.DOOR,ny_villa.Y+y,z) for y,z in
                 ((-16.,0.),(-10.,.106),(-3.2,.15),(-1.92,.69),(-.05,.69))])
    front=ny_lanes.line(*ny_lanes.rim(ny_cedar.LOT)[0])
    door=(ny_cedar.X+ny_cedar.DOOR,ny_cedar.Y)
    road=ny_curve.frame(front,ny_verges.nearest(front,door))[:2]
    scene.route("residential_approaches","Cedar 15,-10",
                [(*road,0.),(door[0],door[1]-7.25,.106),(door[0],door[1]-2.36,ny_cedar.Z),
                 (door[0],door[1]-1.56,ny_cedar.Z+ny_cedar.FLOORS[0]),
                 (*door,ny_cedar.Z+ny_cedar.FLOORS[0])])
    def ident(p):
        return tuple(round(v,5) for v in p[:2])
    streets={ident(ny_verges.doorstep(h)):ny_lanes.rim(lot)[h.frontage]
             for lot,g in ny_housing.inventory()[0].items() for h in g if not h.ruined}
    def project(p,q):
        # Project a fixed public entrance or a park path onto its facing curb.
        line=ny_lanes.line(*p)
        return (*ny_curve.frame(line,ny_verges.nearest(line,q))[:2],0.)
    for name,points in doors.items():
        scene.route("entrances",name,points)
        kind = name.split()[-1].split("_")[0]
        if kind in ("row","house"):
            edge=streets[ident(points[-2])]
            assert ny_lanes.width(*edge)>0
            line=ny_lanes.line(*edge)
            length=ny_curve.length(line)
            s=ny_verges.nearest(line,points[0])
            for shift in (0,-3,3,-6,6):
                if 0<=s+shift<=length:
                    start=(*ny_curve.frame(line,s+shift)[:2],0.)
                    scene.route("residential_approaches",name,[start,points[0]])
        elif kind in ("tower","tenement"):
            x,y,z = points[0]
            street = floor(y/plan.DY)*plan.DY
            for offset in (0,-4,4,-8,8):
                i,j=floor((x+offset)/plan.DX),round(street/plan.DY)
                path = [project(((i,j),(i+1,j)),(x+offset,street))]
                if offset:
                    curb = min(y-.1,street+7.18)
                    path += [(x+offset,curb,z),(x,curb,z)]
                scene.route("residential_approaches",name,path+[points[0]])

    def ground(point):
        return (*plan.metres(point),0.)

    for a,b in edges:
        scene.route("streets", f"{a}-{b}", [(x,y,0.) for x,y in ny_lanes.line(a,b)])
    for name,(a,b,_) in plan.BRIDGES.items():
        scene.route("bridges",name,[ground(a),ground(b)])
    scene.route("avenues","Broadway",list(map(ground,plan.BROADWAY)))
    scene.route("approach","04",list(map(local,plan.APPROACH[1:])))
    for name,path in plan.paths().items():
        if name.startswith("NY_Tunnel_"):
            scene.route("tunnels",name,list(map(local,path)))
    for line,stop,path in ny_transit.ramps():
        # Include the short walk across the street from its checked centreline.
        x,y,z = path[0]
        start = (round(x/plan.DX)*plan.DX,y,z) if x==path[1][0] else (x,round(y/plan.DY)*plan.DY,z)
        scene.route("platforms",f"{line} {stop}",[start]+path)
    # Fixed stops on exterior aprons in metres from the serving street. For
    # every candidate, only the street crossing changes. The goal stays fixed.
    forecourt = {"station":7.48, "cityhall":7.48, "theatre":9, "hospital":9.5,
                 "police":9.5, "school":9.5, "shelter":9.5, "fire":11.5,
                 "waste":9, "water":9, "power":9, "airport":16.5, "market":17,
                 "park":11, "stadium":17, "depot":13, "times":11, "tenement":8.76,
                 "empire":8.25, "chrysler":8.25, "wtc":9, "flatiron":7.46}
    for (i,j),(w,h,kind) in sorted(parcels.items()):
        if kind in ("block","plaza","farm"):
            continue
        name = f"{cells[i,j]} {kind} {i},{j}"
        # The airport is approached from landside, avoiding the runway.
        x,y = plan.metres((i+w/2,j+h if kind=="airport" else j))
        if kind in ("waste","water","power"):
            x -= 9
        elif kind=="depot":
            x -= 6.6
        elif kind=="fire":
            x += 1.85
        direction = -1 if kind=="airport" else 1
        sidewalk = y+7*direction
        goal = (x,y+forecourt[kind]*direction,.106)
        for offset in (0,-5,5,-10,10,-15,15):
            if i*plan.DX+6 <= x+offset <= (i+w)*plan.DX-6:
                col,row=floor((x+offset)/plan.DX),round(y/plan.DY)
                path = [project(((col,row),(col+1,row)),(x+offset,y)),(x+offset,sidewalk,.106)]
                if offset:
                    path.append((x,sidewalk,.106))
                scene.route("frontages",name,path+[goal])
        if kind=="park":
            cx,cy = plan.metres((i+w/2,j+h/2))
            # Each arm must reach its own curb. The pedestrian may cross the
            # road beside a support pier and turn back onto the axial walk.
            for side,dx,dy in (("N",0,1),("E",1,0),("S",0,-1),("W",-1,0)):
                distance = (w*plan.DX if dx else h*plan.DY)/2
                ex,ey = cx+distance*dx,cy+distance*dy
                curb = (ex-6.7*dx,ey-6.7*dy,.106)
                for off in (0,-5,5,-10,10,-15,15):
                    q=(ex+off*dy,ey+off*dx)
                    col,row=floor(q[0]/plan.DX),floor(q[1]/plan.DY)
                    path=[project(((col,row),(col+abs(dy),row+abs(dx))),q)]
                    if off:
                        path.append((curb[0]+off*dy,curb[1]+off*dx,.106))
                    scene.route("park_walks",name+" "+side,path+[curb,(cx,cy,.106)])
    return layouts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=REPORT)
    args = parser.parse_args()
    scene = Survey()
    layouts = routes(scene)
    lost_city.build(scene,None)
    # Inspect the render-only tiles too. Wires and signs can visibly cut
    # across a passage even when their UE collision is intentionally off.
    import ny_architecture
    ny_architecture.build(scene)
    import ny_maple, ny_villa, ny_cedar
    porch=lost_city.District(scene,"Maple")
    for (x,y,z),size in ny_maple.approach():
        porch.block("stone",(ny_maple.X+x,ny_maple.Y+y,ny_maple.Z+z),size)
    for (x,y,z),size in ny_villa.steps():
        porch.block("stone",(ny_villa.X+x,ny_villa.Y+y,ny_villa.Z+z),size)
    for (x,y,z),size in ny_cedar.steps():
        porch.block("stone",(ny_cedar.X+x,ny_cedar.Y+y,ny_cedar.Z+z),size)
    result = scene.report()
    result["housing"] = ny_housing.survey()
    result["street_layout"] = ny_lanes.survey()
    result["room_layouts"] = dict(sorted(layouts.items()))
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("NY_CLEARANCE", result["groups"])
    if result["failures"]:
        print(*result["failures"][:8],sep="\n")
        raise SystemExit(f"{len(result['failures'])} blocked routes, see {args.out}")


if __name__=="__main__":
    main()
