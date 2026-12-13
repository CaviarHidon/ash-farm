"""Check the generated station's collision geometry without Blender or Unreal."""

import argparse
import heapq
import itertools
import json
import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import exterior
import interior
from station_geometry import Station


RADIUS, HEIGHT, GRID = 42, 192, 10
MAX_STEP, BIN = 5, 120


def bounds(box):
    center, size = box["center"], box["size"]
    return tuple(center[i] - size[i] / 2 for i in range(3)) + tuple(
        center[i] + size[i] / 2 for i in range(3))


def gap(a0, a1, b0, b1):
    return max(0, b0 - a1, a0 - b1)


class WalkSpace:
    def __init__(self, station):
        self.floors = []
        self.obstacles = []
        self.nearby = defaultdict(list)
        for group, boxes in station.collisions.items():
            for box in boxes:
                b = bounds(box)
                if group in ("Shell", "Apron") and b[5] <= 0.001:
                    self.floors.append(b)
                    continue
                self.obstacles.append(b)
                # Each point's bin contains everything its capsule can hit on a 10 cm edge.
                margin = RADIUS + GRID
                for ix in range(math.floor((b[0] - margin) / BIN), math.floor((b[3] + margin) / BIN) + 1):
                    for iy in range(math.floor((b[1] - margin) / BIN), math.floor((b[4] + margin) / BIN) + 1):
                        self.nearby[ix, iy].append(b)

    @lru_cache(maxsize=None)
    def ground(self, x, y):
        return max((b[5] for b in self.floors if b[0] <= x <= b[3] and b[1] <= y <= b[4]),
                   default=None)

    @lru_cache(maxsize=None)
    def passable(self, a, b):
        ax, ay = a
        bx, by = b
        za, zb = self.ground(ax, ay), self.ground(bx, by)
        if za is None or zb is None or abs(za - zb) > MAX_STEP:
            return False
        # Axis segment of the capsule swept along the edge. Enclosing its two floor
        # heights conservatively handles the 2 cm steps of the dock ramp colliders.
        x0, x1 = sorted((ax, bx))
        y0, y1 = sorted((ay, by))
        z0, z1 = min(za, zb) + RADIUS, max(za, zb) + HEIGHT - RADIUS
        for left, front, bottom, right, back, top in self.nearby[ax // BIN, ay // BIN]:
            dx = gap(x0, x1, left, right)
            dy = gap(y0, y1, front, back)
            dz = gap(z0, z1, bottom, top)
            if dx * dx + dy * dy + dz * dz < RADIUS * RADIUS - 0.0001:
                return False
        return True

    def grid_anchor(self, point):
        x, y = point
        if not self.passable(point, point):
            raise ValueError(f"Standing capsule is obstructed at {point}")
        candidates = itertools.product((math.floor(x / GRID) * GRID, math.ceil(x / GRID) * GRID),
                                       (math.floor(y / GRID) * GRID, math.ceil(y / GRID) * GRID))
        for node in sorted(set(candidates), key=lambda p: math.dist(point, p)):
            if self.passable(point, node):
                return node
        raise ValueError(f"Cannot connect {point} to the walk grid")

    def route(self, start, goal, indoor):
        first, last = self.grid_anchor(start), self.grid_anchor(goal)
        queue = [(0, 0, first)]
        best = {first: 0}
        previous = {}
        while queue:
            _, dist, here = heapq.heappop(queue)
            if here == last:
                grid_path = [here]
                while here != first:
                    here = previous[here]
                    grid_path.append(here)
                path = [(*xy, self.ground(*xy)) for xy in [start, *reversed(grid_path), goal]]
                return dist + math.dist(start, first) + math.dist(goal, last), corners(path)
            if best[here] < dist:
                continue
            for dx, dy in ((GRID, 0), (-GRID, 0), (0, GRID), (0, -GRID)):
                there = (here[0] + dx, here[1] + dy)
                if indoor and there[1] < -600:
                    continue
                new_dist = dist + GRID
                if new_dist >= best.get(there, math.inf) or not self.passable(here, there):
                    continue
                best[there] = new_dist
                previous[there] = here
                priority = new_dist + abs(there[0] - last[0]) + abs(there[1] - last[1])
                heapq.heappush(queue, (priority, new_dist, there))
        raise ValueError(f"No {RADIUS * 2} x {HEIGHT} cm capsule route from {start} to {goal}")

    def door_aperture(self, point):
        x, y = point
        floor = self.ground(x, y)
        slice_boxes = [b for b in self.obstacles if b[1] <= y <= b[4]]
        mid_height = [b for b in slice_boxes if b[2] <= floor + HEIGHT / 2 <= b[5]]
        left = max(b[3] for b in mid_height if b[3] <= x)
        right = min(b[0] for b in mid_height if b[0] >= x)
        opening_top = min(b[2] for b in slice_boxes if b[0] <= x <= b[3] and b[2] > floor)
        return right - left, opening_top - floor


def corners(path):
    """Shorten flat, straight runs; retain both sides of every floor-height change."""
    result = []
    for point in path:
        if result and point == result[-1]:
            continue
        if len(result) >= 2:
            a, b = result[-2:]
            if a[2] == b[2] == point[2]:
                ux, uy = b[0]-a[0], b[1]-a[1]
                vx, vy = point[0]-b[0], point[1]-b[1]
                if abs(ux*vy - uy*vx) < 0.000001 and ux*vx + uy*vy > 0:
                    result.pop()
        result.append(point)
    return result


def check_layout(routes_path=None):
    station = Station()
    exterior.build(station)
    interior.build(station)
    space = WalkSpace(station)
    points = {name: tuple(xyz[:2]) for name, xyz in station.markers.items()}

    # Front-of-shelf standing points follow each fixture's exported collision geometry.
    for point, group in (("SeedCabinet", "CarrotSeedCabinet"), ("StockRack", "TurnoverRack")):
        b = bounds(station.collisions[group][0])
        points[point] = ((b[0] + b[3]) / 2, b[1] - RADIUS - 30)
    x, y = points["PersonnelThreshold"]
    points["PersonnelApron"] = x, y - 222

    print(f"Capsule {RADIUS * 2} x {HEIGHT} cm, grid {GRID} cm. Clear openings (width x height):")
    for name in ("PersonnelThreshold", "ReceivingThreshold"):
        width, height = space.door_aperture(points[name])
        print(f"  {name}: {width:.0f} x {height:.0f} cm")
        if width < RADIUS * 2 or height < HEIGHT:
            raise ValueError(f"{name} cannot pass the test capsule")

    walks = [
        ("PersonnelApron", "PersonnelThreshold", False),
        ("PersonnelThreshold", "Access", True),
        ("Access", "CrossAisleCenter", True),
        ("CrossAisleCenter", "Sample", True),
        ("Sample", "SeedCabinet", True),
        ("CrossAisleCenter", "SeedCabinet", True),
        ("CrossAisleCenter", "StockRack", True),
        ("CrossAisleCenter", "Repair", True),
        ("Repair", "Workbench", True),
        ("ReceivingApron", "ReceivingThreshold", False),
        ("ReceivingThreshold", "Weighing", True),
        ("Weighing", "Sorting", True),
        ("Sorting", "StockRack", True),
        ("Access", "RadioDesk", True),
        ("RadioDesk", "CrossAisleCenter", True),
        ("Sorting", "WashStation", True),
        ("WashStation", "Weighing", True),
        ("Sample", "Observation", True),
        ("Observation", "SeedCabinet", True),
        ("Weighing", "Quarantine", True),
        ("Quarantine", "Repair", True),
        ("Repair", "Manifold", True),
        ("Manifold", "StockRack", True),
        ("CrossAisleCenter", "Drying", True),
        ("Drying", "StockRack", True),
    ]
    # Terminal and access zone can diverge when the desk moves or its query point is retuned.
    if points["Terminal"] != points["Access"]:
        walks.append(("Access", "Terminal", True))
    validated_routes = []
    for start, goal, indoor in walks:
        length, path = space.route(points[start], points[goal], indoor)
        print(f"  {start} -> {goal}: {length / 100:.2f} m")
        validated_routes.append({"from": start, "to": goal, "points": path})
    print(f"PASS: {len(walks)} route segments on generated collision boxes.")
    if routes_path:
        report = {"units": "cm", "frame": "author_xyz", "z_reference": "feet",
                  "radius_cm": RADIUS, "half_height_cm": HEIGHT / 2, "routes": validated_routes}
        Path(routes_path).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--routes", metavar="PATH", help="write validated route corners in author-space centimetres")
    check_layout(parser.parse_args().routes)
