"""Lays out the "River bend" map and writes godot/scenes/river_bend.tscn.

Run from the repo root (needs numpy and Pillow, and Godot must import after it):
    python3 tools/make_map.py

Positions are in meters and match the approved map sketch: x goes right, z comes
towards the camera, and the whole map is about 145 by 87 meters. The camp comes
from camp_layout.json, because Daampie approved it. The rest is scattered here.
CAREFUL: this overwrites changes made to the map in Godot.
"""
import json
import math
import os
import random

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.join(HERE, "..", "godot")
rnd = random.Random(7)

# The painted ground: from this corner, this big, 10 pixels per meter.
FROM, SIZE, PER_METER = (-24, -50), (196, 128), 10
# Where the player can go. The part up to CAMP_EAST and from CAMP_NORTH is the camp.
WEST, EAST, NORTH, SOUTH = 1.0, 146.0, -24.0, 63.0
CAMP_EAST, CAMP_NORTH = 31.5, 40.5


def curve(points):
    """A smooth line through the points, as many small steps."""
    q = [points[0], *points, points[-1]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(14):
            t = k / 14
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                    + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [points[-1]]


ROAD = curve([(180, 45), (158, 49), (142, 51.5), (128, 55.8), (113, 54.4), (101, 54), (91, 54.08), (87, 54.3), (76, 54.9), (72, 55.12), (58, 55.6), (45, 58), (33, 56.6), (27.5, 58.8), (23, 59.2)])
# The main path, up to the stepping stones and on from the other side.
MAIN_WEST = curve([(15.6, 53.2), (13.2, 50.2), (13.6, 47.5), (10.2, 45.2), (10.8, 41.5), (13.4, 38), (13.6, 32), (10.2, 25), (16.5, 17), (22, 14.8), (28, 11.8), (34, 13.4), (40, 15), (45.5, 13.2), (50, 9.8), (57, 9.4), (63.2, 12.1)])
MAIN_EAST = curve([(68.8, 15.8), (72, 17.6), (77, 16.6), (82, 14), (88, 14.4), (94, 12.9), (100, 13.6), (106, 18), (109, 23), (112, 28), (107.5, 36), (104.6, 44.5), (105.6, 51.2)])
TO_LAKE = curve([(16.5, 17), (13.5, 11), (9, 6), (13.4, 0), (13.8, -6), (8.4, -12), (9.6, -18), (12.4, -24), (18, -32), (32, -37), (50, -41)])
TO_TOWER = curve([(106, 18), (111, 11.5), (117, 8), (124, 6.4), (129, 1), (128.4, -6), (133, -12), (137, -19), (139, -27), (146, -34), (152, -40)])
TO_CAVE = curve([(112, 28), (117, 31), (123, 30.4), (129, 34), (135, 34.4), (141, 31), (147, 30.6), (158, 31), (176, 28)])
PATHS = [MAIN_WEST, MAIN_EAST, TO_LAKE, TO_TOWER, TO_CAVE]
# A faint trail from the camp, for people who look around. It fades out before the meadow.
FAINT = [curve([(18, 52.4), (21.5, 50.2), (24.2, 48.6), (24.6, 44.6), (27, 41.5), (30, 39.5), (34, 38.4)])]
RIVER = curve([(88, -60), (89, -46), (90.5, -34), (91, -24), (86, -16), (80, -10), (78, -4), (73, 3), (66, 14), (60.5, 22), (62, 29), (68, 35), (70.5, 42), (75, 47.5), (81.5, 51.5), (81, 58), (84, 66), (88, 74), (90, 84)])
LAKE = (82, -50, 28, 12)
# The river lies lower than the ground: half its width, and the heights of the water and the bed.
RIVER_HALF, WATER, BED = 2.9, -1.4, -2.0
STONES = [(66 + 0.84 * k + a, 14 + 0.54 * k + b) for k, a, b in ((-2.75, 0, 0), (-1.65, 0.05, 0.12), (-0.55, -0.05, -0.1), (0.55, 0.05, 0.1), (1.65, 0, -0.12), (2.75, 0, 0.05))]
STONE_TOP = WATER + 0.22
BRIDGE, BRIDGE_TURN, BRIDGE_LONG = (81.45, 54.6), 3.12, 11.0
BRIDGE_HALF = 2.65  # From the middle to the outside of its rails.
CLEARING = (15.0, 54.2, 9.6, 6.6)  # middle x, middle z, half width, half depth

TENT, FIRE, CAR = (9.6, 52.2), (15.2, 54.6), (22.0, 58.6)
STORE, COFFEE, SHELTER, SIGN = (113.0, 48.0), (97.2, 7.3), (30.2, 6.9), (134.0, 49.0)
# Small sights, away from the paths.
MEADOW, GIANT, RING, CANOE = (44, 37), (40.0, -9.5), (108.0, -12.5), (74.6, 37.4)
PRINTS = (75.9, 15.7)
SIGHTS = [(*MEADOW, 6.5), (*RING, 4.6), (GIANT[0], GIANT[1] + 1.5, 4.5)]  # Kept free of logs and rocks.
# Open grass: x, z, size.
GLADES = [(27.5, 50.5, 2.4), (5, 45.5, 1.9), (20.5, 44.2, 1.8), (-6, 50, 2.5), (*MEADOW, 6.8), (GIANT[0], GIANT[1] + 1.5, 4.6), (*RING, 5.4),
          (SHELTER[0], SHELTER[1] + 1.4, 4.4), (COFFEE[0], COFFEE[1] + 2.7, 4.6), (STORE[0], 51.2, 5.0), (SIGN[0], SIGN[1] + 0.4, 2.4),
          (36, 62, 2), (21, 31, 2.4), (47, 25, 2.6), (32, 24, 1.8), (53, 47, 2.4), (57, -2, 2.6), (26, -14, 2.2), (55, -16, 2.0), (4, 18, 2),
          (69, -9, 2.2), (98, -2, 1.8), (121, -9, 2.4), (92, 27, 2.6), (84, 37, 1.8), (96, 42, 2.2), (124, 17, 2.4), (137, 12, 2.2),
          (126, 42, 2.6), (117, 38, 1.8), (140, -4, 2), (99, 60, 2.6), (124, 61, 2.2), (62, 60, 2), (78, 24, 2.2)]

# No grass stands here, because of the camp things: x, z, how far.
TRAMPLED = [(TENT[0], TENT[1], 1.9), (TENT[0] + 1.2, TENT[1] + 1.4, 1.0), (TENT[0] - 0.9, TENT[1] + 1.9, 0.7), (15.4, 49.6, 1.0), (14.9, 49.9, 0.7), (16.1, 50.0, 0.7), (7.2, 56.5, 0.9), (6.4, 56.9, 0.7), (8.0, 56.1, 0.7),
            (9.6, 57.6, 1.0), (18.6, 56.4, 0.65), (12.75, 51.2, 0.6), (13.15, 53.8, 0.6), (15, 56.9, 0.8), (14.3, 56.9, 0.5), (15.8, 56.9, 0.5), (17.7, 53.9, 0.7), (17.6, 54.6, 0.5), (17.9, 53.2, 0.5)]
# Worn earth where he often stands: in front of the wood rack, the chopping block and the box.
WORN = [(9.5, 57.7, 0.8), (7.5, 57.2, 0.45), (15.1, 50.35, 0.85)]

# --- Ground ---------------------------------------------------------------

def to_line(xs, zs, line):
    best = np.full(xs.shape, 1e9)
    line = line[::3] + [line[-1]]  # Fewer steps look the same and are much faster.
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        dx, dz = bx - ax, bz - az
        t = np.clip(((xs - ax) * dx + (zs - az) * dz) / max(dx * dx + dz * dz, 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(xs - ax - t * dx, zs - az - t * dz))
    return best


def wobble_at(xs, zs):
    return 0.28 * np.sin(xs * 1.1 + np.sin(zs * 0.9)) + 0.2 * np.sin(zs * 1.7 + xs * 0.6)


def river_at(xs, zs):
    """How far inside the river (or lake) a spot is, in meters. Below 0 is dry."""
    river = RIVER_HALF + 0.5 * wobble_at(xs, zs) - to_line(xs, zs, RIVER)
    lx, lz, lw, ld = LAKE
    return np.maximum(river, (1 - np.hypot((xs - lx) / lw, (zs - lz) / ld)) * ld + wobble_at(xs, zs))


def bank_at(xs, zs):
    """How wide the slope to the water is: mostly gentle, in some spots steep and rocky,
    and always short next to the road, so the bridge can reach the other side."""
    wide = 4.1 + 1.7 * np.sin(xs * 0.21 + 1.7 * np.sin(zs * 0.16) + 0.6) + 0.5 * np.sin(zs * 0.63 + 1)
    near_stones = np.clip(1 - np.hypot(xs - 66, zs - 14) / 9, 0, 1)
    wide = np.clip(wide * (1 - near_stones) + 4.6 * near_stones, 2.0, 5.6)
    beside = np.clip((to_line(xs, zs, ROAD) - 3.2) / 6, 0, 1)
    return 1.9 + (wide - 1.9) * beside


def slope_at(xs, zs):
    """-1 at the top of the slope, 0 where the water starts, and in the water the meters from there."""
    river = river_at(xs, zs)
    return np.where(river < 0, river / bank_at(xs, zs), river)


SLOPE = ((-1.0, 0.0), (-0.72, WATER * 0.16), (-0.22, WATER * 0.86), (0.0, WATER), (1.1, BED))


def make_heights():
    """Tables with a value every quarter meter, to look things up quickly."""
    n = 4
    xs, zs = np.meshgrid(FROM[0] + np.arange(SIZE[0] * n + 1) / n, FROM[1] + np.arange(SIZE[1] * n + 1) / n)
    slope = slope_at(xs, zs)
    table = {"height": np.interp(slope, *zip(*SLOPE)), "slope": slope, "river": to_line(xs, zs, RIVER), "road": to_line(xs, zs, ROAD),
             "path": np.minimum.reduce([to_line(xs, zs, p) for p in PATHS]), "faint": np.minimum.reduce([to_line(xs, zs, p) for p in FAINT])}
    return table


def look(name, x, z):
    t = TABLE[name]
    fx, fz = min(max((x - FROM[0]) * 4, 0), t.shape[1] - 1.001), min(max((z - FROM[1]) * 4, 0), t.shape[0] - 1.001)
    i, j = int(fx), int(fz)
    fx, fz = fx - i, fz - j
    return float((t[j, i] * (1 - fx) + t[j, i + 1] * fx) * (1 - fz) + (t[j + 1, i] * (1 - fx) + t[j + 1, i + 1] * fx) * fz)


def paint_mask():
    w, h = SIZE[0] * PER_METER, SIZE[1] * PER_METER
    xs, zs = np.meshgrid(FROM[0] + (np.arange(w) + 0.5) / PER_METER, FROM[1] + (np.arange(h) + 0.5) / PER_METER)
    wobble = wobble_at(xs, zs)
    path = np.full(xs.shape, -9.0)
    for line in PATHS:
        path = np.maximum(path, 0.85 + 0.6 * wobble - to_line(xs, zs, line))
    for line in FAINT:
        path = np.maximum(path, 0.42 + 0.7 * wobble - to_line(xs, zs, line))
    # Trampled earth around the fire, in front of the tent and under the car.
    for x, z, r in ((*FIRE, 2.3), (TENT[0] + 0.8, TENT[1] + 2.9, 1.3), (12.4, 54.8, 1.2), (COFFEE[0] + 0.8, COFFEE[1] + 3.4, 1.7), (SHELTER[0], SHELTER[1] + 0.6, 1.6), (STORE[0] - 6.8, 51.4, 1.4)):
        path = np.maximum(path, r + wobble - np.hypot(xs - x, (zs - z) * 1.15))
    for x, z, r in WORN:
        path = np.maximum(path, r + 0.9 * wobble - np.hypot(xs - x, (zs - z) * 1.3))
    path = np.maximum(path, 2.5 + 1.2 * wobble - np.hypot((xs - CAR[0]) * 0.8, (zs - CAR[1]) * 1.25))
    cx, cz, rx, rz = CLEARING
    a = np.arctan2((zs - cz) / rz, (xs - cx) / rx)
    edge = 1 + 0.1 * np.sin(a * 3 + 1) + 0.07 * np.sin(a * 7) + 0.04 * np.sin(a * 13 + 2)
    camp = (edge - np.hypot((xs - cx) / rx, (zs - cz) / rz)) * rz
    glades = np.full(xs.shape, -9.0)
    for x, z, r in GLADES:
        glades = np.maximum(glades, r + 2 * wobble - np.hypot(xs - x, (zs - z) * 1.3))
    camp = np.maximum(camp, glades)
    # Just before the bridge the road gets as wide as its deck.
    wider = np.clip((BRIDGE_LONG / 2 + 5.5 - np.abs(xs - BRIDGE[0])) / 4.5, 0, 1)
    wider = wider * wider * (3 - 2 * wider)
    road = 2.15 + 0.6 * wider + 0.25 * wobble * (1 - 0.7 * wider) - to_line(xs, zs, ROAD)
    # The parking spot in front of the store.
    road = np.maximum(road, np.minimum(5.2 - np.abs(xs - STORE[0]), 1.1 - np.abs(zs - 52.2)) + 0.3 * wobble)
    river = river_at(xs, zs)
    channels = [np.clip(0.5 + c / 6, 0, 1) * 255 for c in (path, camp, road, river)]
    Image.fromarray(np.stack(channels, -1).astype(np.uint8), "RGBA").save(os.path.join(GODOT, "assets/textures/ground_mask.png"))


def make_ground():
    """The ground with the river dug into it, as flat triangles. It is only cut up
    finely near the water. The lines where the bank starts and ends are cut exactly."""
    lines, block = [line for line, _ in SLOPE], 4
    nx, nz = SIZE
    gx, gz = np.meshgrid(FROM[0] + np.arange(nx + 1.0), FROM[1] + np.arange(nz + 1.0))
    f = slope_at(gx, gz)
    fine = np.zeros((nz // block + 2, nx // block + 2), bool)  # One extra block on each side.
    for j in range(nz // block):
        for i in range(nx // block):
            fine[j + 1, i + 1] = f[max(0, j * block - 1):(j + 1) * block + 2, max(0, i * block - 1):(i + 1) * block + 2].max() > -1.7
    # Pull corners that almost touch a line onto it, so there are no splinters.
    dx = (slope_at(gx + 0.05, gz) - slope_at(gx - 0.05, gz)) / 0.1
    dz = (slope_at(gx, gz + 0.05) - slope_at(gx, gz - 0.05)) / 0.1
    steep = np.maximum(dx * dx + dz * dz, 0.04)
    moved = np.zeros(f.shape, bool)
    for line in lines:
        close = (np.abs(f - line) < 0.24 * np.sqrt(steep)) & ~moved
        gx, gz = gx + close * (line - f) * dx / steep, gz + close * (line - f) * dz / steep
        f, moved = np.where(close, line, f), moved | close

    def cut(triangle, line):
        """Cuts a triangle in up to three where it crosses the line."""
        if not min(p[2] for p in triangle) < line - 1e-6 or not max(p[2] for p in triangle) > line + 1e-6:
            return [triangle]
        low, high = [], []
        for a, b in zip(triangle, triangle[1:] + triangle[:1]):
            if a[2] <= line:
                low.append(a)
            if a[2] >= line:
                high.append(a)
            if (a[2] - line) * (b[2] - line) < 0:
                a, b = sorted((a, b))
                # Look for the exact spot, or the shore would look like a saw.
                low_t, high_t, rising = 0.02, 0.98, b[2] > a[2]
                for _ in range(8):
                    t = (low_t + high_t) / 2
                    below = look("slope", a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) < line
                    low_t, high_t = (t, high_t) if below == rising else (low_t, t)
                p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, line)
                low.append(p)
                high.append(p)
        return [[part[0], part[k], part[k + 1]] for part in (low, high) for k in range(1, len(part) - 1)]

    triangles = []
    corner = lambda i, j: (gx[j, i], gz[j, i], f[j, i])
    for j in range(nz // block):
        for i in range(nx // block):
            i0, j0 = i * block, j * block
            if fine[j + 1, i + 1]:
                for b in range(j0, j0 + block):
                    for a in range(i0, i0 + block):
                        q = [corner(a, b), corner(a, b + 1), corner(a + 1, b + 1), corner(a + 1, b)]
                        k = (a + b) % 2
                        for t in ([q[k], q[k + 1], q[k + 2]], [q[k], q[k + 2], q[(k + 3) % 4]]):
                            pieces = [t]
                            for line in lines:
                                pieces = [c for piece in pieces for c in cut(piece, line)]
                            triangles += pieces
                continue
            # A flat block. Next to a fine one its side gets the same corners.
            around = []
            for (a, b), (sa, sb), (oj, oi) in (((0, 0), (0, 1), (0, -1)), ((0, block), (1, 0), (1, 0)),
                                               ((block, block), (0, -1), (0, 1)), ((block, 0), (-1, 0), (-1, 0))):
                around += [corner(i0 + a + sa * n, j0 + b + sb * n) for n in (range(block) if fine[j + 1 + oj, i + 1 + oi] else (0,))]
            middle = (gx[j0, i0] + block / 2, gz[j0, i0] + block / 2, -9.0)
            triangles += [[middle, a, b] for a, b in zip(around, around[1:] + around[:1])]

    points, index, faces, normals = [], {}, [], []
    for t in triangles:
        v = []
        for x, z, inside in t:
            key = (round(x, 3), round(float(np.interp(inside, *zip(*SLOPE))), 3), round(z, 3))
            v.append(index.setdefault(key, len(index)))
            if len(index) > len(points):
                points.append(key)
        a, b, c = (np.array(points[k]) for k in v)
        n = np.cross(b - a, c - a)
        if np.linalg.norm(n) > 1e-5:
            normals.append(n / np.linalg.norm(n))
            faces.append(v)
    assert all(n[1] > 0 for n in normals)
    with open(os.path.join(GODOT, "assets/models/ground.obj"), "w") as out:
        out.write("# Made by tools/make_map.py\n")
        out.writelines("v %g %g %g\n" % p for p in points)
        out.writelines("vn %.3f %.3f %.3f\n" % tuple(n) for n in normals)
        out.writelines("f " + " ".join(f"{k + 1}//{i + 1}" for k in face) + "\n" for i, face in enumerate(faces))
    print(len(faces), "triangles of ground")


def along_river(x, z):
    """Where a spot is in the stream: how far to the side of its middle, and how far down the river."""
    best, walked = (1e9, 0, 0), 0.0
    for (ax, az), (bx, bz) in zip(RIVER, RIVER[1:]):
        dx, dz = bx - ax, bz - az
        long = math.hypot(dx, dz) or 1e-9
        t = min(1, max(0, ((x - ax) * dx + (z - az) * dz) / long ** 2))
        away = math.hypot(x - ax - t * dx, z - az - t * dz)
        if away < best[0]:
            best = (away, math.copysign(away, (x - ax) * dz - (z - az) * dx), walked + t * long)
        walked += long
    return best[1], best[2]


def make_water():
    """The surface of the water, only where the river and the lake are. Its UVs follow the
    stream in meters, so everything in water.gdshader floats down the river."""
    step, points, index, faces = 2, [], {}, []
    for j in range(0, SIZE[1], step):
        for i in range(0, SIZE[0], step):
            square = [(FROM[0] + i + a, FROM[1] + j + b) for a, b in ((0, 0), (0, step), (step, step), (step, 0))]
            if max(look("slope", x + a, z + b) for x, z in square for a in (-1, 0, 1) for b in (-1, 0, 1)) < -0.1:
                continue
            for p in square:
                if p not in index:
                    index[p] = len(points) + 1
                    # A bit of everything around it, so the stream has no kinks in its bends.
                    near_by = [along_river(p[0] + r * math.cos(k * math.tau / 8), p[1] + r * math.sin(k * math.tau / 8)) for r in (1.2, 2.6) for k in range(8)]
                    points.append((*p, *(sum(q[n] for q in near_by) / len(near_by) for n in (0, 1))))
            a, b, c, d = (index[p] for p in square)
            faces += [(a, b, c), (a, c, d)]
    with open(os.path.join(GODOT, "assets/models/water.obj"), "w") as out:
        out.write("# Made by tools/make_map.py\nvn 0 1 0\n")
        out.writelines("v %g 0 %g\n" % p[:2] for p in points)
        out.writelines("vt %.3f %.3f\n" % p[2:] for p in points)
        out.writelines("f " + " ".join(f"{k}/{k}/1" for k in f) + "\n" for f in faces)
    print(len(faces), "triangles of water")


def paint_foam():
    """Where the water breaks: around the rocks and the stepping stones, and a tail behind them. 4 pixels per meter."""
    n = 4
    foam = np.zeros((SIZE[1] * n, SIZE[0] * n))
    rocks = [(x, z, (0.7 if prop == "rock_a" else 0.42) * size) for prop, x, z, _, size, _, y in small if prop.startswith("rock") and y < WATER + 0.1 and look("slope", x, z) > 0]
    for x, z, r in rocks + [(x, z, 0.5) for x, z in STONES]:
        k = min(range(len(RIVER) - 1), key=lambda i: math.dist(RIVER[i], (x, z)))
        (ax, az), (bx, bz) = RIVER[k], RIVER[k + 1]
        long = math.dist((ax, az), (bx, bz)) or 1
        dx, dz = (bx - ax) / long, (bz - az) / long
        i0, j0 = int((x - FROM[0] - 4) * n), int((z - FROM[1] - 4) * n)
        js, is_ = np.mgrid[max(0, j0):min(foam.shape[0], j0 + 8 * n), max(0, i0):min(foam.shape[1], i0 + 8 * n)]
        px, pz = FROM[0] + (is_ + 0.5) / n - x, FROM[1] + (js + 0.5) / n - z
        down, side = px * dx + pz * dz, np.abs(px * dz - pz * dx)
        ring = 1 - np.abs(np.hypot(down, side) - r + 0.05) / 0.26 - 0.3 * (down > 0)
        tail = np.where(down > 0, (1 - np.abs(side - r * 0.9 - 0.16 * down) / 0.24) * np.clip(1 - down / 3.4, 0, 1), 0)
        foam[js, is_] = np.maximum(foam[js, is_], np.clip(np.maximum(ring, tail), 0, 1))
    Image.fromarray((foam * 255).astype(np.uint8), "L").save(os.path.join(GODOT, "assets/textures/river_foam.png"))


def paint_noise():
    """Soft clouds that repeat without a seam, for the mist."""
    n = 256
    g = np.random.default_rng(3)
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n))
    f[0, 0] = 1
    wave = np.fft.fft2(g.normal(size=(n, n))) / f ** 1.9 * (f < 40)
    v = np.real(np.fft.ifft2(wave))
    v = (v - v.min()) / (v.max() - v.min())
    Image.fromarray((v * 255).astype(np.uint8), "L").save(os.path.join(GODOT, "assets/textures/mist_noise.png"))


def paint_dew():
    """A tile of 4.8 by 4.8 meters with drops of dew. Red is the drop, green is its own number."""
    n, cells = 512, 16
    g, px = np.random.default_rng(5), n // cells
    tile = np.zeros((n, n, 3))
    ys, xs = np.mgrid[0:px, 0:px] + 0.5
    for j in range(cells):
        for i in range(cells):
            x, y, r = g.uniform(8, px - 8), g.uniform(8, px - 8), g.uniform(2.2, 3.6)
            part = tile[j * px:(j + 1) * px, i * px:(i + 1) * px]
            part[..., 1] = g.uniform()
            if g.uniform() < 0.3:
                part[..., 0] = np.clip((r - np.hypot(xs - x, ys - y)) / 1.4, 0, 1)
    Image.fromarray((tile * 255).astype(np.uint8), "RGB").save(os.path.join(GODOT, "assets/textures/dew_drops.png"))


# --- Props ----------------------------------------------------------------
# Name: (shape, size, height of its middle). Models without a shape have no collision.
PROPS = {
    "pine_a": ("cylinder", (0.38, 3), 1.5), "pine_b": ("cylinder", (0.34, 3), 1.5), "pine_c": ("cylinder", (0.42, 3), 1.5),
    "pine_small": ("cylinder", (0.22, 2), 1), "rock_a": ("cylinder", (0.66, 1.2), 0.6), "rock_b": None,
    "stump": ("cylinder", (0.42, 1), 0.5), "fallen_log": ("box", (3.3, 1, 0.6), 0.5),
    "bush_a": None, "bush_berry": None, "fern": None, "mushrooms": None,
    "old_log": ("box", (3.0, 1, 0.6), 0.5), "rock_pile": ("cylinder", (0.8, 1.2), 0.6), "mushrooms_tan": None, "flowers": None, "reeds": None,
    "tent": ("box", (3.0, 2.4, 2.9), 1.2), "car": ("box", (3.7, 1.8, 1.7), 0.9), "log_bench": ("box", (1.9, 0.8, 0.5), 0.4),
    "wood_pile": ("box", (1.9, 1, 1.1), 0.5), "wood_rack": ("box", (1.9, 1, 1.1), 0.5), "chopping_block": ("cylinder", (0.38, 1), 0.5), "camp_chair": ("box", (0.7, 1, 0.6), 0.5),
    "bear_box": ("box", (1.34, 1.2, 0.76), 0.6), "cooler": ("box", (0.76, 0.8, 0.5), 0.4), "lantern": ("box", (0.6, 0.9, 0.54), 0.45), "barrier": ("box", (2.6, 2, 0.5), 1),
    "sock_line": None, "fire_pit": ("cylinder", (0.9, 1), 0.5),
    "store": ("box", (9.0, 4, 5.4), 2), "coffee_shop": None, "open_spot": ("box", (1.8, 1.6, 0.3), 0.8),
    "forest_sign": ("box", (4.6, 2.6, 0.6), 1.3), "picnic_shelter": None, "picnic_table": ("box", (2.1, 0.9, 1.9), 0.45),
    "bridge": ("box", (11.0, 0.5, 5.0), -0.22), "bridge_rail": ("box", (11.4, 2, 0.4), 1), "pine_giant": ("cylinder", (1.75, 5), 2.5), "standing_stone": ("cylinder", (0.55, 2), 1), "canoe": ("box", (4.4, 1, 0.9), 0.4), "step_stone": None,
    "rockslide": ("box", (8.0, 4, 2.6), 2), "fallen_tree": ("box", (9.0, 3, 1.6), 1.5), "brambles": ("box", (7.4, 3, 1.8), 1.5),
}

# Props where he can do something: the script for it, and how close he has to be.
SPOTS = {"pine_small": ("chop_tree", 1.7), "wood_rack": ("wood_rack", 2.1), "bush_berry": ("berry_bush", 1.7), "bear_box": ("bear_box", 2.0)}
# Models that are apart from the rest, because they can disappear.
EXTRA = {"bush_berry": "berries"}
# These have their own scene, made by hand.
HANDMADE = ["bear_box", "bridge_rail", "tent", "store", "coffee_shop", "rock_pile", "picnic_shelter", "sock_line", "rockslide"]


# Too small to miss their shadow, and there are a lot of them.
NO_SHADOW = ["flowers", "mushrooms", "mushrooms_tan", "reeds"]


def write_props():
    for name, shape in PROPS.items():
        if name in HANDMADE or name == "open_spot":
            continue
        lines = ["[gd_scene format=3]\n", f'[ext_resource type="PackedScene" path="res://assets/models/{name}.glb" id="Model"]\n']
        if name in SPOTS:
            lines.append(f'[ext_resource type="Script" path="res://scripts/{SPOTS[name][0]}.gd" id="Spot"]\n')
        if name in EXTRA:
            lines.append(f'[ext_resource type="PackedScene" path="res://assets/models/{EXTRA[name]}.glb" id="Extra"]\n')
        root = "Node3D"
        if shape:
            root = "StaticBody3D"
            kind, size, _ = shape
            if kind == "box":
                lines.append(f'[sub_resource type="BoxShape3D" id="Shape"]\nsize = Vector3{size}\n')
            else:
                lines.append(f'[sub_resource type="CylinderShape3D" id="Shape"]\nradius = {size[0]}\nheight = {float(size[1])}\n')
        title = "".join(p.capitalize() for p in name.split("_"))
        lines.append(f'[node name="{title}" type="{root}"]\n')
        lines.append('[node name="Model" parent="." instance=ExtResource("Model")]\n')
        if name in NO_SHADOW:
            lines.append(f'[node name="{name}" parent="Model" index="0"]\ncast_shadow = 0\n')
        if name in EXTRA:
            lines.append(f'[node name="{EXTRA[name].capitalize()}" parent="." instance=ExtResource("Extra")]\n')
        if shape:
            lines.append(f'[node name="Collision" type="CollisionShape3D" parent="."]\nposition = Vector3(0, {shape[2]}, 0)\nshape = SubResource("Shape")\n')
        if name in NO_SHADOW:
            lines.append('[editable path="Model"]\n')
        if name in SPOTS:
            lines.append(f'[node name="Spot" type="Node3D" parent="."]\nscript = ExtResource("Spot")\nreach = {SPOTS[name][1]}\n')
        with open(os.path.join(GODOT, "scenes/props", name + ".tscn"), "w") as f:
            f.write("\n".join(lines))


# --- Layout ---------------------------------------------------------------

def footprint(prop, x, z, turn, size=1.0):
    """The spot, or for long things a row of spots, that a prop stands on."""
    shape = PROPS.get(prop)
    if not shape or shape[0] != "box" or shape[1][0] < 2.5:
        return [(x, z)]
    half = shape[1][0] / 2 * size - 0.3
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    n = max(2, math.ceil(half))
    wide = shape[1][2] / 2 * size if shape[1][2] > 1.5 else 0
    return [(x + c * half * k / n + s * w, z - s * half * k / n + c * w) for k in range(-n, n + 1) for w in ((-wide, 0, wide) if wide else (0,))]


def near(p, line):
    return min(math.dist(p, q) for q in line)


def in_clearing(x, z, extra=0.0):
    cx, cz, rx, rz = CLEARING
    return ((x - cx) / (rx + extra)) ** 2 + ((z - cz) / (rz + extra)) ** 2 < 1


def clumps(x, z):
    return (math.sin(x * 0.31 + 1.3 * math.sin(z * 0.23 + 2)) + math.sin(z * 0.42 + 1.1 * math.sin(x * 0.19 + 4) + 1)) / 2


def in_camp(x, z):
    return x < CAMP_EAST and z > CAMP_NORTH


def in_glade(x, z, part):
    return any(math.hypot(x - a, (z - b) * 1.3) < r * part for a, b, r in GLADES)


def in_way(x, z, path, faint, road, slope):
    """Is this spot too close to a path, the road, the water or a building?"""
    return (look("path", x, z) < path or look("faint", x, z) < faint or look("road", x, z) < road or look("slope", x, z) > slope
            or abs(x - STORE[0]) < 6.4 and -3.4 < z - STORE[1] < 5.5 or abs(x - COFFEE[0]) < 4.2 and -3 < z - COFFEE[1] < 5
            or abs(x - SHELTER[0]) < 3.4 and -2.6 < z - SHELTER[1] < 3.4 or abs(x - SIGN[0]) < 3 and -1 < z - SIGN[1] < 2
            or math.hypot(x - GIANT[0], z - GIANT[1]) < 3.2 or math.hypot(x - CANOE[0], z - CANOE[1]) < 2.8)


with open(os.path.join(HERE, "camp_layout.json")) as f:
    saved = json.load(f)
camp, forest, small = ([(*p, 0.0) for p in saved[k]] for k in ("camp", "forest", "small"))
places = []


def put(group, prop, x, z, turn=0.0, size=1.0, lean=0.0, y=None):
    """Without a height it stands on the ground, a bit sunk in where that slopes."""
    if y is None:
        y = min(0.0, look("height", x, z) * 1.02)
    group.append((prop, x, z, turn, size, lean, y))


def lay_out():
    # Buildings and other big things, all a little crooked.
    put(places, "store", *STORE, -4)
    put(places, "log_bench", STORE[0] + 6.1, 50.9, 76)
    put(places, "wood_pile", STORE[0] - 5.6, STORE[1] + 0.2, 82)
    put(places, "coffee_shop", *COFFEE, 5)
    # Nothing stands here, but nothing grows here either: the way to the coffee.
    put(places, "open_spot", COFFEE[0] + 3.7, COFFEE[1] + 3.3, -8)
    put(places, "log_bench", COFFEE[0] - 3.3, COFFEE[1] + 3.6, 28)
    put(places, "stump", COFFEE[0] - 1.4, COFFEE[1] + 4.0, 10, 0.8)
    put(places, "picnic_shelter", *SHELTER, 7)
    put(places, "picnic_table", SHELTER[0], SHELTER[1] + 0.1, 11)
    put(places, "forest_sign", *SIGN, -5)
    put(places, "bridge", *BRIDGE, BRIDGE_TURN, y=0.0)
    for side in (-1, 1):
        away = math.radians(BRIDGE_TURN)
        put(places, "bridge_rail", BRIDGE[0] + math.sin(away) * 2.5 * side, BRIDGE[1] + math.cos(away) * 2.5 * side, BRIDGE_TURN + 90 - 90 * side, y=0.0)
    for i, (x, z) in enumerate(STONES):
        put(places, "step_stone", x, z, i * 67, 1.0 + 0.1 * math.sin(i * 2), y=STONE_TOP)
    put(places, "rockslide", 12.0, -22.4, 12)
    put(places, "fallen_tree", 137.6, -22.7, -9, 1.05)
    put(places, "brambles", 145.0, 30.9, 84)
    put(places, "barrier", 145.1, 49.3, 86)
    put(places, "barrier", 145.2, 52.4, 95)
    # The small sights.
    put(places, "pine_giant", *GIANT, 12)
    put(places, "canoe", *CANOE, 62, 1.0, 5)
    for i in range(7):
        t = math.tau * i / 7 + 0.35
        put(places, "standing_stone", RING[0] + math.cos(t) * 3.6, RING[1] + math.sin(t) * 2.9, i * 83, (1.0, 0.8, 1.12, 0.9, 0.72, 1.05, 0.86)[i], (3, -5, 2, 6, -3, -4, 5)[i])

    big = [q for p in forest + camp + places for q in footprint(*p[:5])]
    # A thicker row right behind the buildings, so nobody walks out of sight.
    for (a, b), row in ((STORE, ((-4, -4.4, "pine_c", 1.05), (-1.2, -5, "pine_a", 1.1), (1.8, -4.3, "pine_c", 1.15), (4.7, -4.1, "pine_b", 1.2), (6.8, -1.4, "pine_a", 1.0))),
                        (COFFEE, ((-3.2, -3.5, "pine_a", 1.1), (-0.4, -4.1, "pine_c", 1.1), (2.6, -3.3, "pine_b", 1.15))),
                        (SHELTER, ((-4.2, -2.2, "pine_b", 1.0), (3.2, -3.2, "pine_c", 1.0)))):
        for x, z, name, size in row:
            put(forest, name, a + x, b + z, rnd.uniform(0, 360), size, rnd.uniform(-2, 2))
            big.append((a + x, b + z))
    crowd = Crowd(big)
    exits = ((12.0, -22.4), (137.6, -22.7), (144, 31), (143, 51), (132, 51))
    for _ in range(110000):
        x, z = rnd.uniform(-21, 167), rnd.uniform(-44, 75)
        if in_camp(x, z) or in_way(x, z, 1.9, 1.4, 3.1, -0.75) or in_glade(x, z, 0.85):
            continue
        # Trees just in front of a path or an exit would hide it from the camera.
        if look("path", x, z - 2.4) < 1.5 or look("path", x, z - 4) < 0.9:
            continue
        # The bridge and the sights stay in view too.
        if any(abs(x - a) < wide and -1 < z - b < deep for a, b, wide, deep in ((*BRIDGE, 7.5, 7.5), (*GIANT, 4.5, 8), (*RING, 5, 8), (*CANOE, 3, 5), (*SHELTER, 4, 7), (*COFFEE, 5, 8), (*SIGN, 3, 5))):
            continue
        if any(math.hypot(x - a, z - b - 1.5) < 5 for a, b in exits):
            continue
        open_ = WEST < x < EAST and NORTH < z < SOUTH
        room = 2.75 + 2.1 * max(0, clumps(x, z) + 0.3) if open_ else 2.3
        if crowd.near(x, z, room):
            continue
        name = rnd.choices(["pine_a", "pine_b", "pine_c", "pine_small"], [4, 4, 3, 2 if open_ else 1])[0]
        size = rnd.uniform(0.85, 1.3) * (0.85 if z > SOUTH - 2 else 1)
        put(forest, name, x, z, rnd.uniform(0, 360), size, rnd.uniform(-3, 3))
        crowd.add(x, z)

    for p in small:
        for q in footprint(*p[:5]):
            crowd.add(*q)

    def scatter(name, count, gap, low, high, slope=-0.35):
        """`slope` says how far down the river bank it may stand: 0 is at the water."""
        made = 0
        for _ in range(count * 120):
            if made == count:
                return
            x, z = rnd.uniform(-10, 156), rnd.uniform(-34, 66)
            turn, size = rnd.uniform(0, 360), rnd.uniform(low, high)
            spots = footprint(name, x, z, turn, size)
            if name != "fern" and any(math.hypot(x - a, (z - b) * 1.3) < r for a, b, r in SIGHTS):
                continue
            if any(in_camp(*p) or in_way(*p, 1.3, 0.9, 2.7, slope) or crowd.near(*p, gap) for p in spots):
                continue
            put(small, name, x, z, turn, size)
            for p in spots:
                crowd.add(*p)
            made += 1

    scatter("fallen_log", 24, 1.7, 0.85, 1.1, -1.05)
    scatter("old_log", 24, 1.7, 0.85, 1.15, -1.05)
    # Rocks tumble down where the bank is steep.
    made = 0
    for _ in range(9000):
        x, z = rnd.uniform(50, 100), rnd.uniform(NORTH - 8, SOUTH + 3)
        if made < 46 and -0.95 < look("slope", x, z) < 0.1 and bank_at(np.array([x]), np.array([z]))[0] < 3.1 and not in_way(x, z, 1.4, 0.9, 3.3, 9) and not crowd.near(x, z, 1.0):
            put(small, rnd.choices(("rock_a", "rock_b", "rock_pile"), (4, 5, 2))[0], x, z, rnd.uniform(0, 360), rnd.uniform(0.7, 1.3))
            crowd.add(x, z)
            made += 1
    scatter("rock_pile", 32, 1.5, 0.75, 1.2)
    scatter("rock_a", 72, 1.35, 0.6, 1.4)
    scatter("rock_b", 104, 0.95, 0.7, 1.4, -0.1)
    scatter("stump", 42, 1.2, 0.7, 1.0, -0.9)
    scatter("bush_a", 290, 1.25, 0.7, 1.25, -0.5)
    scatter("bush_berry", 40, 1.3, 0.8, 1.0, -0.6)
    scatter("mushrooms", 60, 0.7, 0.9, 1.5, -0.8)
    scatter("mushrooms_tan", 60, 0.7, 0.9, 1.4, -0.8)
    # Wildflowers in the open spots, most of all in the meadow. Reeds along the river.
    for x, z, r in GLADES:
        meadow = (x, z) == MEADOW
        for _ in range(420 if meadow else 40):
            t, away = rnd.uniform(0, math.tau), rnd.uniform(0.1, 1.05) ** 0.6 * r
            a, b = x + math.cos(t) * away, z + math.sin(t) * away / 1.3
            if rnd.random() < 0.2 and not in_camp(a, b) and not in_way(a, b, 1.3, 0.9, 2.7, -0.5) and not crowd.near(a, b, 0.62 if meadow else 0.7):
                put(small, "flowers", a, b, rnd.uniform(0, 360), rnd.uniform(0.8, 1.3))
                crowd.add(a, b)
    scatter("fern", 600, 0.95, 0.8, 1.4, -0.4)
    for i in range(14, len(RIVER) - 6):
        (x, z), (a, b) = RIVER[i], RIVER[i + 1]
        length, side = math.dist((x, z), (a, b)) or 1, rnd.choice((-1, 1)) * rnd.uniform(2.35, 2.75)
        x, z = x - (b - z) / length * side, z + (a - x) / length * side
        if NORTH - 12 < z < SOUTH + 8 and rnd.random() < 0.5 and look("road", x, z) > 3.8 and near((x, z), STONES) > 1.9 and not crowd.near(x, z, 0.8):
            put(small, "reeds", x, z, rnd.uniform(0, 360), rnd.uniform(0.85, 1.25), 0, max(WATER - 0.12, look("height", x, z)))
            crowd.add(x, z)
    # Rocks that stick out of the water.
    for i in range(14, len(RIVER) - 6, 4):
        (x, z), (a, b) = RIVER[i], RIVER[i + 1]
        length = math.dist((x, z), (a, b)) or 1
        side = rnd.uniform(-1.6, 1.6)
        x, z = x - (b - z) / length * side, z + (a - x) / length * side
        if NORTH - 12 < z < SOUTH + 8 and look("road", x, z) > 4 and near((x, z), STONES) > 2.6 and rnd.random() < 0.6:
            put(small, "rock_b" if rnd.random() < 0.6 else "rock_a", x, z, rnd.uniform(0, 360), rnd.uniform(0.8, 1.2), 0, WATER - 0.12)


# Small things that the dice put in a bad spot, found by testing: from here to there.
MOVED = {
    (73.47, 49.95): (72.9, 48.8), (81.51, -4.72): (79.9, -5.3), (83.04, -17.6): (84.8, -16.6),  # He got stuck for good between these rocks and the steep bank.
    (4.93, 61.6): (2.1, 59.8),  # A stump inside a fallen log.
    (119.77, 49.71): (120.0, 49.0),  # A rock inside the bench at the store.
}


def move_some():
    for i, (prop, x, z, turn, size, lean, y) in enumerate(small):
        for (a, b), (c, d) in MOVED.items():
            if math.hypot(x - a, z - b) < 0.03:
                small[i] = (prop, c, d, turn, size, lean, max(WATER - 0.12, min(0.0, look("height", c, d) * 1.02)))


def on_prints(x, z):
    """The mud with the big footprints, in scenes/clues.tscn. Nothing grows there."""
    return abs(x - PRINTS[0]) < 2.9 and abs(z - PRINTS[1]) < 1.8


class Crowd:
    """Remembers where things stand, in squares of 5 meters, to find neighbours quickly."""

    def __init__(self, spots):
        self.squares = {}
        for spot in spots:
            self.add(*spot)

    def add(self, x, z):
        self.squares.setdefault((int(x // 5), int(z // 5)), []).append((x, z))

    def near(self, x, z, gap):
        i, j = int(x // 5), int(z // 5)
        return any(math.dist((x, z), q) < gap for a in (i - 1, i, i + 1) for b in (j - 1, j, j + 1) for q in self.squares.get((a, b), ()))


def basis(turn, size, lean=0.0):
    """Rows of the rotation matrix: turned around y, then tipped over sideways."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    lc, ls = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    ry = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    rz = np.array([[lc, -ls, 0], [ls, lc, 0], [0, 0, 1]])
    return rz @ ry * size


def grass_spots():
    spots = [(x, 0.0, z, turn, size) for x, z, turn, size in saved["grass"]]
    for _ in range(30000):
        if len(spots) >= 5200:
            break
        x, z = rnd.uniform(-12, 158), rnd.uniform(-36, 66)
        slope = look("slope", x, z)
        if in_camp(x, z) or in_way(x, z, 1.0, 0.4, 2.4, -0.12):
            continue
        # Grass likes open spots, the river banks and the edges of the paths.
        edge = in_glade(x, z, 1.2) or slope > -1.4 or look("path", x, z) < 1.8
        if rnd.random() < (0.9 if edge else 0.25):
            spots.append((x, look("height", x, z), z, rnd.uniform(0, 360), rnd.uniform(0.75, 1.5)))
    # None of it grows through the camp things.
    return [s for s in spots if all(math.dist((s[0], s[2]), (x, z)) > r for x, z, r in TRAMPLED)]


def river_blocks():
    """Boxes that keep you out of the water, except on the stones and the bridge."""
    blocks = []
    for (ax, az), (bx, bz) in zip(RIVER, RIVER[1:]):
        x, z = (ax + bx) / 2, (az + bz) / 2
        if z < NORTH - 3 or z > SOUTH + 3 or near((x, z), STONES) < 2.15:
            continue
        turn, long = math.atan2(-(bz - az), bx - ax), math.dist((ax, az), (bx, bz)) + 0.5
        corners = []
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            u, v = i * long / 2, j * (RIVER_HALF - 0.05)
            corners.append((x + u * math.cos(turn) + v * math.sin(turn), z - u * math.sin(turn) + v * math.cos(turn)))
        beside = [on_bridge(p)[1] for p in corners]
        if min(beside) > BRIDGE_HALF or max(beside) < -BRIDGE_HALF:
            blocks.append((corners, False))
            continue
        # At the bridge, a block is cut off along the rails, so nothing sticks out over
        # the deck. Below the deck the whole block stays.
        blocks.append((corners, True))
        for side in (-1, 1):
            part = beyond_rail(corners, side)
            if part:
                blocks.append((part, False))
    return blocks


def on_bridge(p):
    """How far along the bridge a point is, and how far beside its middle."""
    a = math.radians(BRIDGE_TURN)
    dx, dz = p[0] - BRIDGE[0], p[1] - BRIDGE[1]
    return dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a)


def beyond_rail(corners, side):
    """The part of a shape on the outside of one of the rails."""
    out = []
    for a, b in zip(corners, corners[1:] + corners[:1]):
        fa, fb = (on_bridge(p)[1] * side - BRIDGE_HALF for p in (a, b))
        if fa >= 0:
            out.append(a)
        if fa * fb < 0:
            t = fa / (fa - fb)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out if len(out) > 2 and max(on_bridge(p)[1] * side for p in out) > BRIDGE_HALF + 0.05 else None


def number(v):
    return f"{v:.4g}" if abs(v) < 1 else f"{v:.3f}".rstrip("0").rstrip(".")


def write_scene():
    out = ["[gd_scene format=3]\n"]
    for name in [p for p in PROPS if p != "open_spot"]:
        out.append(f'[ext_resource type="PackedScene" path="res://scenes/props/{name}.tscn" id="{name}"]')
    out += ['[ext_resource type="PackedScene" path="res://scenes/props/campfire.tscn" id="campfire"]',
            '[ext_resource type="PackedScene" path="res://scenes/clues.tscn" id="clues"]',
            '[ext_resource type="PackedScene" path="res://scenes/glimpse.tscn" id="glimpse"]',
            '[ext_resource type="Script" path="res://scripts/halos.gd" id="halos"]',
            '[ext_resource type="Script" path="res://scripts/firelight.gd" id="firelight"]',
            '[ext_resource type="Script" path="res://scripts/ground.gd" id="ground_script"]',
            '[ext_resource type="Script" path="res://scripts/mist.gd" id="mist_script"]',
            '[ext_resource type="Script" path="res://scripts/forest.gd" id="forest_script"]',
            '[ext_resource type="Shader" path="res://assets/materials/ground.gdshader" id="ground"]',
            '[ext_resource type="Shader" path="res://assets/materials/mist.gdshader" id="mist"]',
            '[ext_resource type="Texture2D" path="res://assets/textures/ground_mask.png" id="mask"]',
            '[ext_resource type="Texture2D" path="res://assets/textures/mist_noise.png" id="noise"]',
            '[ext_resource type="Texture2D" path="res://assets/textures/dew_drops.png" id="dew_drops"]',
            '[ext_resource type="Shader" path="res://assets/materials/water.gdshader" id="water"]',
            '[ext_resource type="ArrayMesh" path="res://assets/models/ground.obj" id="ground_mesh"]',
            '[ext_resource type="ArrayMesh" path="res://assets/models/water.obj" id="water_mesh"]',
            '[ext_resource type="Texture2D" path="res://assets/textures/water_paint.png" id="water_paint"]',
            '[ext_resource type="Texture2D" path="res://assets/textures/river_foam.png" id="river_foam"]',
            '[ext_resource type="ArrayMesh" path="res://assets/models/grass.res" id="grass"]',
            '[ext_resource type="Texture2D" path="res://assets/textures/ground_paint.png" id="ground_paint"]\n']
    area = f"shader_parameter/mask = ExtResource(\"mask\")\nshader_parameter/mask_from = Vector2{FROM}\nshader_parameter/mask_size = Vector2{SIZE}\n"
    middle = (FROM[0] + SIZE[0] / 2, FROM[1] + SIZE[1] / 2)
    out.append(f'[sub_resource type="ShaderMaterial" id="GroundMat"]\nrender_priority = 10\nshader = ExtResource("ground")\nshader_parameter/dew_drops = ExtResource("dew_drops")\nshader_parameter/paint = ExtResource("ground_paint")\n{area}')
    out.append(f'[sub_resource type="ShaderMaterial" id="WaterMat"]\nrender_priority = 11\nshader = ExtResource("water")\nshader_parameter/paint = ExtResource("water_paint")\nshader_parameter/breaks = ExtResource("river_foam")\n{area}')
    out.append('[sub_resource type="WorldBoundaryShape3D" id="Bottom"]\nplane = Plane(0, 1, 0, -4)\n')
    out.append(f'[sub_resource type="ShaderMaterial" id="MistMat"]\nshader = ExtResource("mist")\nshader_parameter/noise = ExtResource("noise")\nshader_parameter/map_edge = Vector4({WEST}, {NORTH}, {EAST}, {SOUTH})\n{area}')
    # As big as what the camera sees. It moves along with the camera.
    out.append('[sub_resource type="PlaneMesh" id="MistMesh"]\nmaterial = SubResource("MistMat")\nsize = Vector2(56, 36)\nsubdivide_width = 27\nsubdivide_depth = 17\n')
    out.append('[sub_resource type="BoxMesh" id="Dash"]\nmaterial = SubResource("DashMat")\nsize = Vector3(1.3, 0.02, 0.13)\n')
    out.insert(-1, '[sub_resource type="StandardMaterial3D" id="DashMat"]\nalbedo_color = Color(0.72, 0.56, 0.2, 1)\nroughness = 1.0\nspecular_mode = 2\n')
    out.append(f'[sub_resource type="BoxShape3D" id="WallLong"]\nsize = Vector3({EAST - WEST + 2}, 6, 1)\n')
    out.append(f'[sub_resource type="BoxShape3D" id="WallShort"]\nsize = Vector3(1, 6, {SOUTH - NORTH + 2})\n')
    # The grass, in squares, so the phone only draws the ones in view.
    tiles = {}
    spots = grass_spots()
    for spot in (p for p in spots if not on_prints(p[0], p[2])):
        tiles.setdefault((int(spot[0] // 20), int(spot[2] // 20)), []).append(spot)
    for i, tile in enumerate(tiles.values()):
        buffer = []
        for x, y, z, turn, size in tile:
            for row, pos in zip(basis(turn, size), (x, y, z)):
                buffer += [number(v) for v in row] + [number(pos)]
        out.append(f'[sub_resource type="MultiMesh" id="Grass{i}"]\ntransform_format = 1\ninstance_count = {len(tile)}\n'
                   f'mesh = ExtResource("grass")\nbuffer = PackedFloat32Array({", ".join(buffer)})\n')

    out.append('[node name="RiverBend" type="Node3D"]\n')
    out.append('[node name="Ground" type="StaticBody3D" parent="."]\nscript = ExtResource("ground_script")\n')
    out.append(f'[node name="Mesh" type="MeshInstance3D" parent="Ground"]\nmaterial_override = SubResource("GroundMat")\ncast_shadow = 0\nmesh = ExtResource("ground_mesh")\n')
    out.append(f'[node name="WaterSurface" type="MeshInstance3D" parent="."]\nposition = Vector3(0, {WATER}, 0)\nmaterial_override = SubResource("WaterMat")\ncast_shadow = 0\nmesh = ExtResource("water_mesh")\n')
    out.append('[node name="Collision" type="CollisionShape3D" parent="Ground"]\nshape = SubResource("Bottom")\n')
    out.append(f'[node name="Mist" type="MeshInstance3D" parent="."]\nphysics_interpolation_mode = 2\nposition = Vector3({middle[0]}, 0.3, {middle[1]})\ncast_shadow = 0\nmesh = SubResource("MistMesh")\nscript = ExtResource("mist_script")\n')
    out.append('[node name="Grass" type="Node3D" parent="."]\n')
    for i in range(len(tiles)):
        out.append(f'[node name="Square{i + 1}" type="MultiMeshInstance3D" parent="Grass"]\ncast_shadow = 0\nmultimesh = SubResource("Grass{i}")\n')
    out.append('[node name="RoadLines" type="Node3D" parent="."]\n')
    walked, n = 0.0, 0
    for a, b in zip(ROAD, ROAD[1:]):
        walked += math.dist(a, b)
        if walked > 2.9 and 25 < b[0] < 170 and abs(b[0] - BRIDGE[0]) > BRIDGE_LONG / 2 + 2.0:
            walked, n = 0.0, n + 1
            turn = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
            m = basis(turn, 1)
            out.append(f'[node name="Dash{n}" type="MeshInstance3D" parent="RoadLines"]\ntransform = Transform3D({", ".join(number(v) for v in m.flatten())}, {number(b[0])}, 0.005, {number(b[1])})\ncast_shadow = 0\nmesh = SubResource("Dash")\n')
    # Nobody can see these walls. They run along the thick forest at the edges.
    out.append('[node name="Edges" type="StaticBody3D" parent="."]\n')
    cx, cz = (WEST + EAST) / 2, (NORTH + SOUTH) / 2
    for name, x, z, shape in (("North", cx, NORTH - 0.5, "Long"), ("South", cx, SOUTH + 0.5, "Long"), ("West", WEST - 0.5, cz, "Short"), ("East", EAST + 0.5, cz, "Short")):
        out.append(f'[node name="{name}" type="CollisionShape3D" parent="Edges"]\nposition = Vector3({x}, 3, {z})\nshape = SubResource("Wall{shape}")\n')
    # The river, and low rails so you stay on the stepping stones.
    out.insert(out.index('[node name="RiverBend" type="Node3D"]\n'), f'[sub_resource type="BoxShape3D" id="Rail"]\nsize = Vector3({math.dist(STONES[0], STONES[-1]) + 0.6:.2f}, 4, 0.4)\n')
    out.insert(out.index('[node name="RiverBend" type="Node3D"]\n'), f'[sub_resource type="BoxShape3D" id="Beside"]\nsize = Vector3({math.dist(STONES[0], STONES[-1]) - 0.4:.2f}, 4, 2.4)\n')
    out.append('[node name="Water" type="StaticBody3D" parent="."]\n')
    for i, (corners, low) in enumerate(river_blocks()):
        points = ", ".join(f"{x:.2f}, {y}, {z:.2f}" for y in ((-4, -0.75) if low else (-2, 4)) for x, z in corners)
        out.insert(out.index('[node name="RiverBend" type="Node3D"]\n'), f'[sub_resource type="ConvexPolygonShape3D" id="Water{i}"]\npoints = PackedVector3Array({points})\n')
        out.append(f'[node name="Block{i + 1}" type="CollisionShape3D" parent="Water"]\nshape = SubResource("Water{i}")\n')
    # A flat floor just under the tops of the stones. Its ends disappear into the banks.
    (ax, az), (bx, bz) = STONES[0], STONES[-1]
    turn, long = math.atan2(-(bz - az), bx - ax), math.dist(STONES[0], STONES[-1])
    for name, side, away, shape in (("StonesNorth", -1, 1.2, "Rail"), ("StonesSouth", 1, 1.2, "Rail"), ("BesideNorth", -1, 2.3, "Beside"), ("BesideSouth", 1, 2.3, "Beside")):
        x = (ax + bx) / 2 + math.sin(turn) * side * away
        z = (az + bz) / 2 + math.cos(turn) * side * away
        out.append(f'[node name="{name}" type="CollisionShape3D" parent="Water"]\nposition = Vector3({x:.2f}, 1, {z:.2f})\nrotation_degrees = Vector3(0, {math.degrees(turn):.1f}, 0)\nshape = SubResource("{shape}")\n')
    out.insert(out.index('[node name="RiverBend" type="Node3D"]\n'), f'[sub_resource type="BoxShape3D" id="Walk"]\nsize = Vector3({long + 2.2:.2f}, 0.6, 2.4)\n')
    out.append(f'[node name="StonesFloor" type="CollisionShape3D" parent="Water"]\nposition = Vector3({(ax + bx) / 2:.2f}, {STONE_TOP - 0.29:.2f}, {(az + bz) / 2:.2f})\nrotation_degrees = Vector3(0, {math.degrees(turn):.1f}, 0)\nshape = SubResource("Walk")\n')
    # Nothing grows through the ends of the bridge rails.
    at_rail = lambda p: 5.2 < abs(on_bridge(p[1:3])[0]) < 7.5 and 2.2 < abs(on_bridge(p[1:3])[1]) < 3.7
    small[:] = [p for p in small if (p[0].startswith("rock") or not at_rail(p)) and not on_prints(*p[1:3])]
    places[:] = [p for p in places if p[0] != "open_spot"]
    for title, group in (("Camp", camp), ("Places", places), ("Forest", forest), ("Small", small)):
        out.append(f'[node name="{title}" type="Node3D" parent="."]\n' + ('script = ExtResource("forest_script")\n' if title == "Forest" else ""))
        count = {}
        for prop, x, z, turn, size, lean, y in group:
            count[prop] = count.get(prop, 0) + 1
            name = "".join(p.capitalize() for p in prop.split("_")) + (str(count[prop]) if sum(g[0] == prop for g in group) > 1 else "")
            m = basis(turn, size, lean)
            out.append(f'[node name="{name}" parent="{title}" instance=ExtResource("{prop}")]\ntransform = Transform3D({", ".join(number(v) for v in m.flatten())}, {number(x)}, {number(y)}, {number(z)})\n')
    out.append(f'[node name="Campfire" parent="Camp" instance=ExtResource("campfire")]\nposition = Vector3({FIRE[0]}, 0, {FIRE[1]})\n')
    out.append('[node name="LanternLight" type="OmniLight3D" parent="Camp"]\nposition = Vector3(12.75, 1.1, 51.4)\n'
               'light_color = Color(1, 0.8, 0.45, 1)\nlight_energy = 1.0\nomni_range = 3.2\nscript = ExtResource("firelight")\nflicker = 0.08\nspeed = 3.0\n')
    out.append('[node name="Glow" type="MultiMeshInstance3D" parent="Camp/LanternLight"]\nscript = ExtResource("halos")\nplaces = PackedVector3Array(0, -0.45, -0.2)\nsize = 2.4\n')
    # What Squatchie left behind. This scene is made by hand, and stands where the map stands.
    out.append('[node name="Clues" parent="." instance=ExtResource("clues")]\n')
    out.append('[node name="Glimpse" parent="." instance=ExtResource("glimpse")]\n')
    for name, (x, z), front, energy, glow in (("StoreLight", STORE, 3.6, 2.2, 10.0), ("CoffeeLight", COFFEE, 2.9, 1.5, 10.0), ("ShelterLight", SHELTER, 1.5, 1.0, 5.0)):
        out.append(f'[node name="{name}" type="OmniLight3D" parent="Places"]\nposition = Vector3({x}, 1.7, {z + front})\n'
                   f'light_color = Color(1, 0.74, 0.4, 1)\nlight_energy = {energy}\nomni_range = 6.5\n'
                   f'script = ExtResource("firelight")\nflicker = 0.0\nnight_reach = 1.5\nnight_energy = 2.0\n')
        out.append(f'[node name="Glow" type="MultiMeshInstance3D" parent="Places/{name}"]\nscript = ExtResource("halos")\nplaces = PackedVector3Array(0, 0.4, 0)\nsize = {glow}\nstrength = 0.2\n')
    with open(os.path.join(GODOT, "scenes/river_bend.tscn"), "w") as f:
        f.write("\n".join(out))
    print(len(forest), "trees,", len(small), "small things,", len(spots), "tufts of grass")


TABLE = make_heights()
paint_mask()
make_ground()
paint_noise()
paint_dew()
write_props()
lay_out()
move_some()
make_water()
paint_foam()
write_scene()
