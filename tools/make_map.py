"""Lays out the "River bend" map and writes godot/scenes/river_bend.tscn.

Run from the repo root (needs numpy and Pillow, and Godot must import after it):
    python3 tools/make_map.py

Positions are in meters and match the approved map sketch: x goes right, z comes
towards the camera, and the whole map is about 84 by 45 meters. The camp comes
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
FROM, SIZE, PER_METER = (-22, -4), (128, 80), 10
# Where the player can go. The part up to CAMP_EAST and from CAMP_NORTH is the camp.
WEST, EAST, NORTH, SOUTH = 1.0, 84.0, 18.5, 63.0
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


ROAD = curve([(108, 49.5), (97, 52), (84, 51), (72, 55.2), (62, 53.2), (56.5, 53.75), (52, 54.02), (41, 54.68), (37.5, 54.9), (33, 56.6), (27.5, 58.8), (23, 59.2)])
# The main path, up to the stepping stones and on from the other side.
MAIN_WEST = curve([(15.6, 53.2), (13.2, 50.2), (13.6, 47.5), (10.2, 45.2), (10.8, 41.5), (13.4, 38), (17, 35), (21.5, 32.8), (28, 29), (34.4, 27.2)])
MAIN_EAST = curve([(41.4, 30.2), (47, 32), (53, 34.2), (60, 35.5), (62, 41), (58, 46), (58.8, 51.6)])
TO_LAKE = curve([(13.4, 38), (7.5, 31), (9, 24.5), (12, 19), (17, 13.5), (24, 11), (31, 7.5)])
TO_TOWER = curve([(60, 35.5), (66, 29), (73, 25.5), (77, 18.5), (79, 14), (83, 9), (88, 4)])
TO_CAVE = curve([(61.8, 40), (68, 39.5), (76, 41.8), (85, 40.6), (92, 40.5), (104, 38)])
PATHS = [MAIN_WEST, MAIN_EAST, TO_LAKE, TO_TOWER, TO_CAVE]
# Two faint trails to the water, for people who look around.
FAINT = [curve([(18, 52.4), (21.5, 50.2), (24.2, 48.6), (24.6, 44.6), (27, 41.5), (30, 39.5)]),
         curve([(47, 32), (44.5, 37), (47.4, 42.6)])]
RIVER = curve([(48, 2), (50, 15), (42, 21), (38, 28.5), (31, 33.5), (37, 40), (39, 46.5), (47, 50), (46, 58), (53, 72), (54, 78)])
LAKE = (46, -2, 17, 9)
STONES = [(34.9, 27.3), (36.0, 27.85), (37.15, 28.3), (38.3, 28.8), (39.4, 29.3), (40.55, 29.75)]
BRIDGE, BRIDGE_TURN, BRIDGE_LONG = (46.5, 54.35), 3.43, 9.0
# The river lies lower than the ground: half its width, and the heights of the water and the bed.
RIVER_HALF, WATER, BED = 2.9, -0.75, -1.35
CLEARING = (15.0, 54.2, 9.6, 6.6)  # middle x, middle z, half width, half depth

TENT, FIRE, CAR = (9.6, 52.2), (15.2, 54.6), (22.0, 58.6)
STORE, COFFEE, SHELTER = (66.2, 48.0), (56.6, 28.9), (17.6, 27.8)
# Open grass: x, z, size.
GLADES = [(27.5, 50.5, 2.4), (5, 45.5, 1.9), (20.5, 44.2, 1.8), (-6, 50, 2.5), (36, 62, 2), (17.8, 29.2, 4.2), (56.5, 31.6, 4.4),
          (66, 51.2, 5.0), (75, 33.5, 2.6), (52, 44.5, 2.4), (7, 35.5, 2.2), (28, 24.5, 2.4), (72, 60, 2.6), (47, 25.5, 1.8), (78, 47, 2.2), (26.5, 36.2, 1.8)]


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
    for x, z, r in ((*FIRE, 2.3), (TENT[0] + 0.8, TENT[1] + 2.9, 1.3), (12.4, 54.8, 1.2), (57.4, 32.3, 1.7), (17.6, 28.4, 1.6), (59.4, 51.4, 1.4)):
        path = np.maximum(path, r + wobble - np.hypot(xs - x, (zs - z) * 1.15))
    path = np.maximum(path, 2.5 + 1.2 * wobble - np.hypot((xs - CAR[0]) * 0.8, (zs - CAR[1]) * 1.25))
    cx, cz, rx, rz = CLEARING
    a = np.arctan2((zs - cz) / rz, (xs - cx) / rx)
    edge = 1 + 0.1 * np.sin(a * 3 + 1) + 0.07 * np.sin(a * 7) + 0.04 * np.sin(a * 13 + 2)
    camp = (edge - np.hypot((xs - cx) / rx, (zs - cz) / rz)) * rz
    glades = np.full(xs.shape, -9.0)
    for x, z, r in GLADES:
        glades = np.maximum(glades, r + 2 * wobble - np.hypot(xs - x, (zs - z) * 1.3))
    camp = np.maximum(camp, glades)
    road = 2.15 + 0.25 * wobble - to_line(xs, zs, ROAD)
    # The parking spot in front of the store.
    road = np.maximum(road, np.minimum(5.2 - np.abs(xs - STORE[0]), 1.1 - np.abs(zs - 52.2)) + 0.3 * wobble)
    river = river_at(xs, zs)
    channels = [np.clip(0.5 + c / 6, 0, 1) * 255 for c in (path, camp, road, river)]
    Image.fromarray(np.stack(channels, -1).astype(np.uint8), "RGBA").save(os.path.join(GODOT, "assets/textures/ground_mask.png"))


def make_ground():
    """The ground with the river dug into it, as flat triangles. It is only cut up
    finely near the water. The lines where the bank starts and ends are cut exactly."""
    top, bottom, block = -0.3, 1.05, 4
    nx, nz = SIZE
    gx, gz = np.meshgrid(FROM[0] + np.arange(nx + 1.0), FROM[1] + np.arange(nz + 1.0))
    f = river_at(gx, gz)
    fine = np.zeros((nz // block + 2, nx // block + 2), bool)  # One extra block on each side.
    for j in range(nz // block):
        for i in range(nx // block):
            fine[j + 1, i + 1] = f[max(0, j * block - 1):(j + 1) * block + 2, max(0, i * block - 1):(i + 1) * block + 2].max() > -1.2
    # Pull corners that almost touch a line onto it, so there are no splinters.
    dx = (river_at(gx + 0.05, gz) - river_at(gx - 0.05, gz)) / 0.1
    dz = (river_at(gx, gz + 0.05) - river_at(gx, gz - 0.05)) / 0.1
    steep = np.maximum(dx * dx + dz * dz, 0.25)
    for line in (top, bottom):
        close = np.abs(f - line) < 0.3
        gx, gz = gx + close * (line - f) * dx / steep, gz + close * (line - f) * dz / steep
        f = np.where(close, line, f)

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
                t = (line - a[2]) / (b[2] - a[2])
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
                            triangles += [c for part in cut(t, top) for c in cut(part, bottom)]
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
            deep = min(max((inside - top) / (bottom - top), 0), 1)
            key = (round(x, 3), round(BED * deep, 3), round(z, 3))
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


# --- Props ----------------------------------------------------------------
# Name: (shape, size, height of its middle). Models without a shape have no collision.
PROPS = {
    "pine_a": ("cylinder", (0.38, 3), 1.5), "pine_b": ("cylinder", (0.34, 3), 1.5), "pine_c": ("cylinder", (0.42, 3), 1.5),
    "pine_small": ("cylinder", (0.22, 2), 1), "rock_a": ("cylinder", (0.66, 1.2), 0.6), "rock_b": None,
    "stump": ("cylinder", (0.42, 1), 0.5), "fallen_log": ("box", (3.3, 1, 0.6), 0.5),
    "bush_a": None, "bush_berry": None, "fern": None, "mushrooms": None,
    "old_log": ("box", (3.0, 1, 0.6), 0.5), "rock_pile": ("cylinder", (0.8, 1.2), 0.6), "mushrooms_tan": None, "flowers": None, "reeds": None,
    "tent": ("box", (3.0, 2.4, 2.9), 1.2), "car": ("box", (3.7, 1.8, 1.7), 0.9), "log_bench": ("box", (1.9, 0.8, 0.5), 0.4),
    "wood_pile": ("box", (1.9, 1, 1.1), 0.5), "chopping_block": ("cylinder", (0.38, 1), 0.5), "camp_chair": ("box", (0.7, 1, 0.6), 0.5),
    "cooler": ("box", (0.76, 0.8, 0.5), 0.4), "lantern": ("box", (0.6, 0.9, 0.54), 0.45), "barrier": ("box", (2.6, 2, 0.5), 1),
    "sock_line": None, "fire_pit": ("cylinder", (0.9, 1), 0.5),
    "store": ("box", (9.0, 4, 5.4), 2), "coffee_shop": ("box", (5.8, 4, 4.0), 2), "soon_sign": ("box", (1.8, 1.6, 0.3), 0.8),
    "forest_sign": ("box", (4.6, 2.6, 0.6), 1.3), "picnic_shelter": None, "picnic_table": ("box", (2.1, 0.9, 1.9), 0.45),
    "bridge": None, "bridge_rail": ("box", (9.4, 2, 0.4), 1), "step_stone": None,
    "rockslide": ("box", (8.0, 4, 2.6), 2), "fallen_tree": ("box", (9.0, 3, 1.6), 1.5), "brambles": ("box", (7.4, 3, 1.8), 1.5),
}


def write_props():
    for name, shape in PROPS.items():
        lines = ["[gd_scene format=3]\n", f'[ext_resource type="PackedScene" path="res://assets/models/{name}.glb" id="Model"]\n']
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
        if shape:
            lines.append(f'[node name="Collision" type="CollisionShape3D" parent="."]\nposition = Vector3(0, {shape[2]}, 0)\nshape = SubResource("Shape")\n')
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


def in_way(x, z, path, faint, road, river):
    """Is this spot too close to a path, the road, the water or a building?"""
    return (any(near((x, z), p) < path for p in PATHS) or any(near((x, z), p) < faint for p in FAINT)
            or near((x, z), ROAD) < road or near((x, z), RIVER) < river
            or math.hypot((x - LAKE[0]) / (LAKE[2] + 1), (z - LAKE[1]) / (LAKE[3] + 1)) < 1
            or abs(x - STORE[0]) < 6.4 and -3.4 < z - STORE[1] < 5.5 or abs(x - COFFEE[0]) < 4.2 and -3 < z - COFFEE[1] < 5
            or abs(x - SHELTER[0]) < 3.4 and -2.6 < z - SHELTER[1] < 3.4 or abs(x - 78.3) < 3 and -1 < z - 47.6 < 2)


with open(os.path.join(HERE, "camp_layout.json")) as f:
    saved = json.load(f)
camp, forest, small = ([(*p, 0.0) for p in saved[k]] for k in ("camp", "forest", "small"))
places = []


def put(group, prop, x, z, turn=0.0, size=1.0, lean=0.0, y=0.0):
    group.append((prop, x, z, turn, size, lean, y))


def lay_out():
    # Buildings and other big things, all a little crooked.
    put(places, "store", *STORE, -4)
    put(places, "coffee_shop", *COFFEE, 5)
    put(places, "soon_sign", 60.2, 32.3, -8)
    put(places, "picnic_shelter", *SHELTER, 7)
    put(places, "picnic_table", SHELTER[0], SHELTER[1] + 0.1, 11)
    put(places, "forest_sign", 78.3, 47.6, -5)
    put(places, "bridge", *BRIDGE, BRIDGE_TURN)
    for side in (-1, 1):
        away = math.radians(BRIDGE_TURN)
        put(places, "bridge_rail", BRIDGE[0] + math.sin(away) * 2.5 * side, BRIDGE[1] + math.cos(away) * 2.5 * side, BRIDGE_TURN + 90 - 90 * side)
    for i, (x, z) in enumerate(STONES):
        put(places, "step_stone", x, z, i * 67, 1.0 + 0.12 * math.sin(i * 2))
    put(places, "rockslide", 11.6, 20.0, 12)
    put(places, "fallen_tree", 76.8, 19.6, -9, 1.05)
    put(places, "brambles", 83.0, 41.0, 84)
    put(places, "barrier", 83.1, 49.55, 86)
    put(places, "barrier", 83.2, 52.65, 95)
    put(places, "log_bench", 53.3, 32.6, 28)
    put(places, "stump", 55.2, 33.0, 10, 0.8)
    put(places, "log_bench", 72.2, 51.0, 76)
    put(places, "wood_pile", 60.6, 48.2, 82)

    big = [q for p in forest + camp + places for q in footprint(*p[:5])]
    # A thicker row right behind the buildings, so nobody walks out of sight.
    for x, z, name, size in ((62.2, 43.6, "pine_c", 1.05), (65.0, 43.0, "pine_a", 1.1), (68.0, 43.7, "pine_c", 1.15), (70.9, 43.9, "pine_b", 1.2), (73.0, 46.6, "pine_a", 1.0),
                             (53.4, 25.4, "pine_a", 1.1), (56.2, 24.8, "pine_c", 1.1), (59.2, 25.6, "pine_b", 1.15), (13.4, 25.6, "pine_b", 1.0), (20.8, 24.6, "pine_c", 1.0)):
        put(forest, name, x, z, rnd.uniform(0, 360), size, rnd.uniform(-2, 2))
        big.append((x, z))
    for _ in range(42000):
        x, z = rnd.uniform(-20, 104), rnd.uniform(1, 75)
        if in_camp(x, z) or in_way(x, z, 1.9, 1.4, 3.1, 4.1) or in_glade(x, z, 0.85):
            continue
        # Trees just in front of a path or an exit would hide it from the camera.
        if any(near((x, z - 2.4), p) < 1.5 or near((x, z - 4), p) < 0.9 for p in PATHS):
            continue
        if abs(x - BRIDGE[0]) < 7 and -1 < z - BRIDGE[1] < 7.5:
            continue
        if any(math.hypot(x - a, z - b - 1.5) < 5 for a, b in ((11.6, 20), (76.8, 19.6), (82, 41), (81, 51), (76.5, 50))):
            continue
        open_ = WEST < x < EAST and NORTH < z < SOUTH
        room = 2.75 + 2.1 * max(0, clumps(x, z) + 0.3) if open_ else 2.3
        if any(abs(x - a) < room and math.dist((x, z), (a, b)) < room for a, b in big):
            continue
        name = rnd.choices(["pine_a", "pine_b", "pine_c", "pine_small"], [4, 4, 3, 2 if open_ else 1])[0]
        size = rnd.uniform(0.85, 1.3) * (0.85 if z > SOUTH - 2 else 1)
        put(forest, name, x, z, rnd.uniform(0, 360), size, rnd.uniform(-3, 3))
        big.append((x, z))

    used = big + [q for p in small for q in footprint(*p[:5])]

    def scatter(name, count, gap, low, high):
        made = 0
        for _ in range(6000):
            if made == count:
                return
            x, z = rnd.uniform(-8, 94), rnd.uniform(11, 66)
            turn, size = rnd.uniform(0, 360), rnd.uniform(low, high)
            spots = footprint(name, x, z, turn, size)
            if any(in_camp(*p) or in_way(*p, 1.3, 0.9, 2.7, 3.8) for p in spots):
                continue
            if any(abs(p[0] - a) < gap and math.dist(p, (a, b)) < gap for p in spots for a, b in used):
                continue
            put(small, name, x, z, turn, size)
            used.extend(spots)
            made += 1

    scatter("fallen_log", 9, 1.7, 0.85, 1.1)
    scatter("old_log", 9, 1.7, 0.85, 1.15)
    scatter("rock_pile", 12, 1.5, 0.75, 1.2)
    scatter("rock_a", 30, 1.35, 0.6, 1.4)
    scatter("rock_b", 44, 0.95, 0.7, 1.4)
    scatter("stump", 18, 1.1, 0.7, 1.0)
    scatter("bush_a", 120, 1.25, 0.7, 1.25)
    scatter("bush_berry", 15, 1.3, 0.8, 1.0)
    scatter("mushrooms", 24, 0.7, 0.9, 1.5)
    scatter("mushrooms_tan", 24, 0.7, 0.9, 1.4)
    # Wildflowers in the open spots, reeds along the river.
    for x, z, r in GLADES:
        for _ in range(40):
            t, away = rnd.uniform(0, math.tau), rnd.uniform(0.2, 1.05) * r
            a, b = x + math.cos(t) * away, z + math.sin(t) * away / 1.3
            if rnd.random() < 0.2 and not in_camp(a, b) and not in_way(a, b, 1.3, 0.9, 2.7, 3.8) and all(math.dist((a, b), u) > 0.7 for u in used):
                put(small, "flowers", a, b, rnd.uniform(0, 360), rnd.uniform(0.8, 1.3))
                used.append((a, b))
    for i in range(12, len(RIVER) - 6, 2):
        (x, z), (a, b) = RIVER[i], RIVER[i + 1]
        length, side = math.dist((x, z), (a, b)) or 1, rnd.choice((-1, 1)) * rnd.uniform(1.75, 2.1)
        x, z = x - (b - z) / length * side, z + (a - x) / length * side
        if rnd.random() < 0.55 and near((x, z), ROAD) > 3.6 and near((x, z), STONES) > 1.9:
            put(small, "reeds", x, z, rnd.uniform(0, 360), rnd.uniform(0.85, 1.25), 0, WATER - 0.1)
    scatter("fern", 250, 0.95, 0.8, 1.4)
    # Rocks that stick out of the water.
    for i in range(12, len(RIVER) - 8, 4):
        (x, z), (a, b) = RIVER[i], RIVER[i + 1]
        length = math.dist((x, z), (a, b)) or 1
        side = rnd.uniform(-1.6, 1.6)
        x, z = x - (b - z) / length * side, z + (a - x) / length * side
        if near((x, z), ROAD) > 4 and near((x, z), STONES) > 2.2 and rnd.random() < 0.7:
            put(small, "rock_b" if rnd.random() < 0.6 else "rock_a", x, z, rnd.uniform(0, 360), rnd.uniform(0.8, 1.2), 0, WATER - 0.12)


def basis(turn, size, lean=0.0):
    """Rows of the rotation matrix: turned around y, then tipped over sideways."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    lc, ls = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    ry = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    rz = np.array([[lc, -ls, 0], [ls, lc, 0], [0, 0, 1]])
    return rz @ ry * size


def grass_spots():
    spots = [tuple(g) for g in saved["grass"]]
    for _ in range(9000):
        if len(spots) >= 1900:
            break
        x, z = rnd.uniform(-10, 94), rnd.uniform(10, 66)
        if in_camp(x, z) or in_way(x, z, 1.0, 0.4, 2.4, 3.55):
            continue
        # Grass likes open spots, the water and the edges of the paths.
        edge = in_glade(x, z, 1.2) or near((x, z), RIVER) < 4.8 or any(near((x, z), p) < 1.8 for p in PATHS)
        if rnd.random() < (0.9 if edge else 0.25):
            spots.append((x, z, rnd.uniform(0, 360), rnd.uniform(0.75, 1.5)))
    return spots


def river_blocks():
    """Boxes that keep you out of the water, except on the stones and the bridge."""
    blocks = []
    for (ax, az), (bx, bz) in zip(RIVER, RIVER[1:]):
        x, z = (ax + bx) / 2, (az + bz) / 2
        if z < NORTH - 3 or z > SOUTH + 3 or near((x, z), STONES) < 2.15:
            continue
        if abs(z - BRIDGE[1] - (BRIDGE[0] - x) * math.tan(math.radians(BRIDGE_TURN))) < 2.75 and abs(x - BRIDGE[0]) < 4:
            continue
        blocks.append((x, z, math.degrees(math.atan2(-(bz - az), bx - ax)), math.dist((ax, az), (bx, bz)) + 0.5))
    return blocks


def number(v):
    return f"{v:.4g}" if abs(v) < 1 else f"{v:.3f}".rstrip("0").rstrip(".")


def write_scene():
    out = ["[gd_scene format=3]\n"]
    for name in PROPS:
        out.append(f'[ext_resource type="PackedScene" path="res://scenes/props/{name}.tscn" id="{name}"]')
    out += ['[ext_resource type="PackedScene" path="res://scenes/props/campfire.tscn" id="campfire"]',
            '[ext_resource type="Script" path="res://scripts/firelight.gd" id="firelight"]',
            '[ext_resource type="Shader" path="res://assets/materials/ground.gdshader" id="ground"]',
            '[ext_resource type="Shader" path="res://assets/materials/mist.gdshader" id="mist"]',
            '[ext_resource type="Texture2D" path="res://assets/textures/ground_mask.png" id="mask"]',
            '[ext_resource type="Texture2D" path="res://assets/textures/mist_noise.png" id="noise"]',
            '[ext_resource type="Shader" path="res://assets/materials/water.gdshader" id="water"]',
            '[ext_resource type="ArrayMesh" path="res://assets/models/ground.obj" id="ground_mesh"]',
            '[ext_resource type="ArrayMesh" path="res://assets/models/grass.res" id="grass"]\n']
    area = f"shader_parameter/mask = ExtResource(\"mask\")\nshader_parameter/mask_from = Vector2{FROM}\nshader_parameter/mask_size = Vector2{SIZE}\n"
    middle = (FROM[0] + SIZE[0] / 2, FROM[1] + SIZE[1] / 2)
    out.append(f'[sub_resource type="ShaderMaterial" id="GroundMat"]\nshader = ExtResource("ground")\n{area}')
    out.append(f'[sub_resource type="ShaderMaterial" id="WaterMat"]\nshader = ExtResource("water")\n{area}')
    out.append(f'[sub_resource type="PlaneMesh" id="WaterMesh"]\nmaterial = SubResource("WaterMat")\nsize = Vector2{SIZE}\n')
    out.append('[sub_resource type="WorldBoundaryShape3D" id="GroundShape"]\n')
    for i, strength in ((1, 0.4), (2, 0.16)):
        out.append(f'[sub_resource type="ShaderMaterial" id="Mist{i}"]\nshader = ExtResource("mist")\nshader_parameter/noise = ExtResource("noise")\n'
                   f'shader_parameter/strength = {strength}\nshader_parameter/drift = Vector2({0.012 / i}, {0.004 * i})\n{area}')
        out.append(f'[sub_resource type="PlaneMesh" id="MistMesh{i}"]\nmaterial = SubResource("Mist{i}")\nsize = Vector2{SIZE}\n')
    out.append('[sub_resource type="BoxMesh" id="Dash"]\nmaterial = SubResource("DashMat")\nsize = Vector3(1.3, 0.02, 0.13)\n')
    out.insert(-1, '[sub_resource type="StandardMaterial3D" id="DashMat"]\nalbedo_color = Color(0.72, 0.56, 0.2, 1)\nroughness = 1.0\nspecular_mode = 2\n')
    out.append(f'[sub_resource type="BoxShape3D" id="WallLong"]\nsize = Vector3({EAST - WEST + 2}, 6, 1)\n')
    out.append(f'[sub_resource type="BoxShape3D" id="WallShort"]\nsize = Vector3(1, 6, {SOUTH - NORTH + 2})\n')
    buffer = []
    spots = grass_spots()
    for x, z, turn, size in spots:
        b = basis(turn, size)
        for row, pos in zip(b, (x, 0, z)):
            buffer += [number(v) for v in row] + [number(pos)]
    out.append(f'[sub_resource type="MultiMesh" id="Grass"]\ntransform_format = 1\ninstance_count = {len(spots)}\n'
               f'mesh = ExtResource("grass")\nbuffer = PackedFloat32Array({", ".join(buffer)})\n')

    out.append('[node name="RiverBend" type="Node3D"]\n')
    out.append('[node name="Ground" type="StaticBody3D" parent="."]\n')
    out.append(f'[node name="Mesh" type="MeshInstance3D" parent="Ground"]\nmaterial_override = SubResource("GroundMat")\ncast_shadow = 0\nmesh = ExtResource("ground_mesh")\n')
    out.append(f'[node name="WaterSurface" type="MeshInstance3D" parent="."]\nposition = Vector3({middle[0]}, {WATER}, {middle[1]})\ncast_shadow = 0\nmesh = SubResource("WaterMesh")\n')
    out.append('[node name="Collision" type="CollisionShape3D" parent="Ground"]\nshape = SubResource("GroundShape")\n')
    for i, h in ((1, 0.12), (2, 1.7)):
        out.append(f'[node name="Mist{i}" type="MeshInstance3D" parent="."]\nposition = Vector3({middle[0]}, {h}, {middle[1]})\ncast_shadow = 0\nmesh = SubResource("MistMesh{i}")\n')
    out.append('[node name="Grass" type="MultiMeshInstance3D" parent="."]\ncast_shadow = 0\nmultimesh = SubResource("Grass")\n')
    out.append('[node name="RoadLines" type="Node3D" parent="."]\n')
    walked, n = 0.0, 0
    for a, b in zip(ROAD, ROAD[1:]):
        walked += math.dist(a, b)
        if walked > 2.9 and 25 < b[0] < 100 and abs(b[0] - BRIDGE[0]) > BRIDGE_LONG / 2 + 0.8:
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
    for i, (x, z, turn, long) in enumerate(river_blocks()):
        out.insert(out.index('[node name="RiverBend" type="Node3D"]\n'), f'[sub_resource type="BoxShape3D" id="Water{i}"]\nsize = Vector3({long:.2f}, 4, {2 * RIVER_HALF + 0.4})\n')
        out.append(f'[node name="Block{i + 1}" type="CollisionShape3D" parent="Water"]\nposition = Vector3({x:.2f}, 1, {z:.2f})\nrotation_degrees = Vector3(0, {turn:.1f}, 0)\nshape = SubResource("Water{i}")\n')
    (ax, az), (bx, bz) = STONES[0], STONES[-1]
    turn, long = math.atan2(-(bz - az), bx - ax), math.dist(STONES[0], STONES[-1])
    for name, side, away, shape in (("StonesNorth", -1, 1.2, "Rail"), ("StonesSouth", 1, 1.2, "Rail"), ("BesideNorth", -1, 2.3, "Beside"), ("BesideSouth", 1, 2.3, "Beside")):
        x = (ax + bx) / 2 + math.sin(turn) * side * away
        z = (az + bz) / 2 + math.cos(turn) * side * away
        out.append(f'[node name="{name}" type="CollisionShape3D" parent="Water"]\nposition = Vector3({x:.2f}, 1, {z:.2f})\nrotation_degrees = Vector3(0, {math.degrees(turn):.1f}, 0)\nshape = SubResource("{shape}")\n')
    for title, group in (("Camp", camp), ("Places", places), ("Forest", forest), ("Small", small)):
        out.append(f'[node name="{title}" type="Node3D" parent="."]\n')
        count = {}
        for prop, x, z, turn, size, lean, y in group:
            count[prop] = count.get(prop, 0) + 1
            name = "".join(p.capitalize() for p in prop.split("_")) + (str(count[prop]) if sum(g[0] == prop for g in group) > 1 else "")
            m = basis(turn, size, lean)
            out.append(f'[node name="{name}" parent="{title}" instance=ExtResource("{prop}")]\ntransform = Transform3D({", ".join(number(v) for v in m.flatten())}, {number(x)}, {number(y)}, {number(z)})\n')
    out.append(f'[node name="Campfire" parent="Camp" instance=ExtResource("campfire")]\nposition = Vector3({FIRE[0]}, 0, {FIRE[1]})\n')
    glow = math.radians(14)
    out.append(f'[node name="TentLight" type="OmniLight3D" parent="Camp"]\nposition = Vector3({TENT[0] + math.sin(glow) * 2.1:.2f}, 1.0, {TENT[1] + math.cos(glow) * 2.1:.2f})\n'
               'light_color = Color(1, 0.72, 0.36, 1)\nlight_energy = 1.6\nomni_range = 4.5\nscript = ExtResource("firelight")\nflicker = 0.06\nspeed = 2.0\n')
    out.append('[node name="LanternLight" type="OmniLight3D" parent="Camp"]\nposition = Vector3(12.4, 1.1, 51.5)\n'
               'light_color = Color(1, 0.8, 0.45, 1)\nlight_energy = 1.0\nomni_range = 3.2\nscript = ExtResource("firelight")\nflicker = 0.08\nspeed = 3.0\n')
    for name, (x, z), front, energy in (("StoreLight", STORE, 3.6, 2.2), ("CoffeeLight", COFFEE, 2.9, 1.5)):
        out.append(f'[node name="{name}" type="OmniLight3D" parent="Places"]\nposition = Vector3({x}, 1.7, {z + front})\n'
                   f'light_color = Color(1, 0.74, 0.4, 1)\nlight_energy = {energy}\nomni_range = 6.5\n')
    with open(os.path.join(GODOT, "scenes/river_bend.tscn"), "w") as f:
        f.write("\n".join(out))
    print(len(forest), "trees,", len(small), "small things,", len(spots), "tufts of grass")


paint_mask()
make_ground()
paint_noise()
write_props()
lay_out()
write_scene()
