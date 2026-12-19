"""Generate WildRanges.inl from the same meshes and triangle heights as Main.

Run 'python -B Tools/Fauna/ranges.py' from AshFarm after changing basin or city geometry.
Each survey uses its own local frame. Only the exported UE centres use world cm.
"""
from collections import defaultdict
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Tools/M04/Warehouse"))
import basin
import city_ranges
import ny_plan
from station_geometry import Station

# Keep the order stable. Each entry identifies a potential family, not an animal.
ANCHORS = (
    ("Ram", "Prism Gate East", 48, 145),
    ("Moth", "Prism Gate West", -17, 174),
    ("Stag", "Prism Gate Rise", 28, 199),
    ("Jerboa", "North Wash", -7, 98),
    ("Fox", "North Bar", 34, 110),
    ("Crane", "Gate Narrows", 8, 255),
    ("Armadillo", "Ark Salt Bed", -142, -20),
    ("Stag", "Ark Slope", -175, -65),
    ("Jerboa", "Ark Vale", -120, -68),
    ("Kite", "Ark Ridge", -218, -51),
    ("Moth", "Ark East Trail", -87, -44),
    ("Ram", "Crystal Pit North", 119, -93),
    ("Moth", "Crystal Pit West", 94, -128),
    ("Maw", "Crystal Pit Rim", 138, -153),
    ("Armadillo", "East Salt Flat", 108, -55),
    ("Crane", "Crystal Pit Skies", 176, -116),
    ("Stag", "North Approach", -165, 240),
    ("Fox", "Checkpoint West", -207, 206),
    ("Jerboa", "Checkpoint East", -123, 188),
    ("Maw", "South Approach", -165, 148),
    ("Kite", "City Pass", -223, 148),
    ("Ram", "Turbine Hill", 156.65, -77.35),
    ("Armadillo", "Turbine Salt Pan", 161, 8),
    ("Moth", "Turbine Foothills", 213, -11),
    ("Veil", "East Gap", 216, 158),
    ("Fox", "East Wash", 129, 51),
    ("Kite", "East Viaduct", 165, 125),
    ("Crane", "West Viaduct", -150, 91),
    ("Jerboa", "Old Granary", -94, 32),
    ("Maw", "Cooling Tower", -54, -108),
    ("Fox", "Reactor Hill", 7, -121),
    ("Armadillo", "South Salt Flat", 42, -98),
    ("Veil", "South Rift", -77, -211),
    ("Stag", "West Mesa", -306.2, -180.03),
    ("Ram", "NW Pass", -355.57, 219.07),
    ("Crane", "NW Canyon", -339, 328),
    ("Maw", "North Mesa", -138, 378),
    ("Veil", "North Cliffs", 75, 340),
    ("Stag", "NE Pass", 360, 360),
    ("Kite", "NE Ridge", 342, 148),
    ("Jerboa", "NE Shingle", 261, 382.5),
    ("Ram", "East Ridge", 362.39, -234.06),
    ("Veil", "SE Gorge", 351, -62),
    ("Moth", "South Salt Vale", 159, -316),
    ("Kite", "South Gap", 23, -351),
    ("Armadillo", "SW Salt Wash", -195, -357),
    ("Maw", "SW Ledge", -369, -363),
    ("Crane", "West Pass", -368, -6),
    ("Fox", "SE Wash", 325.5, -334.5),
    ("Veil", "West Rift", -292, 97),
)


def cells(low, high):
    return range(int(low // 2000), int(high // 2000) + 1)


class Survey(Station):
    """Index obstacle boxes, including small non-colliding rocks and branches."""
    def __init__(self):
        super().__init__()
        self.grid = defaultdict(list)
        self.offset = (0, 0, 0)
        ground = self.ground = basin.landscape(self)
        basin.highway(self, ground)
        basin.relics.build(self, ground)
        basin.scrub.build(self, ground, basin.clear)
        basin.expedition.talus(self, ground, basin.clear)
        for module in (basin.refraction_gate, basin.ark_wreck, basin.crystal_garden,
                       basin.causeway,):
            module.build(self, ground)
        # The approach alone is authored in world cm. Store its boxes in the
        # same local coordinates as the surrounding terrain and wildlife.
        self.offset = ny_plan.BASIN_OFFSET
        basin.lost_city.approach(self)
        self.offset = (0, 0, 0)
        basin.expedition.wayfinding(self, ground)
        # Swept bounds of the pivot-relative rotors and orbiting shards.
        self.mark(1200, 16700, 4300, 650, 9500)
        self.mark(18468, -980, 600, 3000, ground(18840, -980) + 7100)
        self.mark(13140, -12840, 2400, 2400, 3000)

    def prism(self, group, mat, verts, faces):
        if group.startswith("Basin") or group in ("GateRotor", "TurbineRotor"):
            return
        x, y, z = zip(*verts)
        left, right, front, back = min(x), max(x), min(y), max(y)
        ox, oy, oz = self.offset
        self.mark((left+right)/2-ox, (front+back)/2-oy,
                  (right-left)/2, (back-front)/2, max(z)-oz)

    def mark(self, x, y, w, h, top):
        for i in cells(x-w, x+w):
            for j in cells(y-h, y+h):
                self.grid[i, j].append((x, y, w, h, top))

    def obstacles(self, x, y, radius):
        for i in cells(x-radius, x+radius):
            for j in cells(y-radius, y+radius):
                for u, v, w, h, top in self.grid[i, j]:
                    if abs(x-u) <= radius+w and abs(y-v) <= radius+h:
                        yield top


# Full length 960 cm, side offset up to 270 cm. Reserve space for burrows
# and forage just beyond either endpoint. Yaw is measured in UE coordinates.
def level(ground, x, y, z, yaw):
    dx, dy = sin(radians(yaw)), cos(radians(yaw))
    def inside(along, side):
        return abs(ground(x + along*dx + side*dy, y + along*dy - side*dx) - z) <= 54
    # Reject steep slopes cheaply, then verify the full corridor. With the
    # 0.49 per-axis slope limit, the 20 cm grid misses at most 9.8 cm of
    # relief, keeping every possible trail in the runtime +/-65 cm trace.
    if not all(inside(u, v) for u in (480, -480, 0) for v in (270, -270, 0)):
        return False
    return all(inside(u, v) for u in range(-480, 481, 20) for v in range(-270, 271, 20))


def candidates(a, b):
    # Reproducible sunflower search. Prefer the nearest sufficiently flat clearing.
    for index in range(2600):
        angle, radius = index * 2.39996323, 85 * sqrt(index)
        yield round(a*100 + radius*cos(angle)), round(b*100 + radius*sin(angle))


def locate(survey, kind, a, b, occupied):
    radius = {"Crane": 2200, "Kite": 2200, "Veil": 4100, "Moth": 330}.get(kind, 725)
    for x, y in candidates(a, b):
        if max(abs(x), abs(y)) + radius > 40500 or hypot(x, y) < 8500 + radius:
            continue
        if any(hypot(x-u, y-v) < 3600 for u, v in occupied):
            continue
        z = round(survey.ground(x, y))
        if kind in ("Crane", "Kite", "Veil"):
            # Terrain is slope limited. Sample a conservative square enclosing
            # the entire flock, allowing clearance even during a Veil dive.
            samples = range(-radius, radius+1, 200)
            peak = max(survey.ground(x+i, y+j) for i in samples for j in samples)
            top = max(peak, max(survey.obstacles(x, y, radius), default=peak))
            return x, y, round(top + (2850 if kind == "Veil" else 1350)), 0
        if next(survey.obstacles(x, y, radius), None) is not None:
            continue
        if kind == "Moth":
            # They fly low during rain. Include the outermost 196 cm orbit.
            samples = range(-200, 201, 20)
            if all(survey.ground(x+i, y+j) <= z+30 for i in samples for j in samples):
                return x, y, z + 165, 0
        else:
            for yaw in range(0, 180, 5):
                if level(survey.ground, x, y, z, yaw):
                    return x, y, z, yaw
    raise ValueError(f"No safe path for {kind} near {a}, {b}")


def verify_coverage(sites):
    # Sample every two metres up to the inner caldera. Keep the original
    # 130 m coverage guarantee even with the larger runtime arrival radius.
    axis = range(-42000, 42001, 200)
    for y in axis:
        spans = [(x, 13000**2 - (y-v)**2) for x, v in sites if abs(y-v) <= 13000]
        for x in axis:
            if not any((x-u)**2 <= span for u, span in spans):
                raise ValueError(f"No habitat within 130 m of author coordinates {x}, {y}")


def main():
    survey = Survey()
    sites = []
    lines = ["// Generated by Tools/Fauna/ranges.py. UE world coordinates in cm, yaw in degrees."]
    for ident, (kind, name, a, b) in enumerate(ANCHORS, 101):
        x, y, z, yaw = locate(survey, kind, a, b, sites)
        sites.append((x, y))
        east, north, alt = map(round, ny_plan.basin_world(x, y, z))
        lines.append(f'RANGE({ident}, {kind}, "{name}", {north}, {east}, {alt}, {yaw})')
    verify_coverage(sites)
    city = city_ranges.city_sites(city_ranges.CitySurvey(survey.ground))
    city_ranges.verify_city(city,sites)
    lines.append("// New York, dry channels and the 04 approach.")
    for ident,(kind,name,x,y,z,yaw) in sorted(city.items()):
        east,north,alt = map(round,ny_plan.world(x,y,z))
        lines.append(f'RANGE({ident}, {kind}, "{name}", {north}, {east}, {alt}, {yaw})')
    path = ROOT / "Source/AshFarm/Private/WildRanges.inl"
    content = "\n".join(lines) + "\n"
    if not path.exists() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8")
    print(f"Verified {len(sites)} basin and {len(city)} city habitats in {path.name}")


if __name__ == "__main__":
    main()
