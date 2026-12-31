"""Lays out the camp corner and writes godot/scenes/camp_corner.tscn.

Run from the repo root (needs numpy and Pillow, and Godot must import after it):
    python3 tools/make_camp_corner.py

Positions are in meters and match the approved map sketch: x goes right, z comes
towards the camera, and the whole map is about 84 by 50 meters.
CAREFUL: this overwrites changes made to the camp corner in Godot.
"""
import math
import os
import random

import numpy as np
from PIL import Image

GODOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot")
rnd = random.Random(7)

# The painted ground: from this corner, this big, 10 pixels per meter.
FROM, SIZE, PER_METER = (-22, 18), (78, 60), 10
# Where the player can go in this first corner.
WEST, EAST, NORTH, SOUTH = 1.0, 32.5, 41.5, 63.0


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


ROAD = curve([(60, 53), (47, 54.4), (40, 57.6), (33, 57.2), (27.5, 58.8), (23, 59.2)])
PATH = curve([(15.6, 53.2), (13.2, 50.2), (13.6, 47.5), (10.2, 45.2), (10.8, 41.5), (13.4, 38), (17, 35), (21.5, 32.8), (28, 29)])
FAINT = curve([(18, 52.4), (21.5, 50.2), (24.2, 48.6), (24.6, 44.6), (27, 41.5), (30, 39.5)])
RIVER = curve([(42, 21), (38, 28.5), (31, 33.5), (37, 40), (39, 46.5), (47, 50), (46, 58), (53, 72)])
CLEARING = (15.0, 54.2, 9.6, 6.6)  # middle x, middle z, half width, half depth

TENT, FIRE, CAR = (9.6, 52.2), (15.2, 54.6), (22.0, 58.6)


# --- Ground ---------------------------------------------------------------

def to_line(xs, zs, line):
    best = np.full(xs.shape, 1e9)
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        dx, dz = bx - ax, bz - az
        t = np.clip(((xs - ax) * dx + (zs - az) * dz) / max(dx * dx + dz * dz, 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(xs - ax - t * dx, zs - az - t * dz))
    return best


def paint_mask():
    w, h = SIZE[0] * PER_METER, SIZE[1] * PER_METER
    xs, zs = np.meshgrid(FROM[0] + (np.arange(w) + 0.5) / PER_METER, FROM[1] + (np.arange(h) + 0.5) / PER_METER)
    wobble = 0.28 * np.sin(xs * 1.1 + np.sin(zs * 0.9)) + 0.2 * np.sin(zs * 1.7 + xs * 0.6)
    path = np.maximum(0.85 + 0.6 * wobble - to_line(xs, zs, PATH), 0.42 + 0.7 * wobble - to_line(xs, zs, FAINT))
    # Trampled earth around the fire, in front of the tent and under the car.
    for x, z, r in ((*FIRE, 2.3), (TENT[0] + 0.8, TENT[1] + 2.9, 1.3), (12.4, 54.8, 1.2)):
        path = np.maximum(path, r + wobble - np.hypot(xs - x, (zs - z) * 1.15))
    path = np.maximum(path, 2.5 + 1.2 * wobble - np.hypot((xs - CAR[0]) * 0.8, (zs - CAR[1]) * 1.25))
    cx, cz, rx, rz = CLEARING
    a = np.arctan2((zs - cz) / rz, (xs - cx) / rx)
    edge = 1 + 0.1 * np.sin(a * 3 + 1) + 0.07 * np.sin(a * 7) + 0.04 * np.sin(a * 13 + 2)
    camp = (edge - np.hypot((xs - cx) / rx, (zs - cz) / rz)) * rz
    glades = np.full(xs.shape, -9.0)
    for x, z, r in ((27.5, 50.5, 2.4), (5, 45.5, 1.9), (20.5, 44.2, 1.8), (-6, 50, 2.5), (36, 62, 2)):
        glades = np.maximum(glades, r + 2 * wobble - np.hypot(xs - x, (zs - z) * 1.3))
    camp = np.maximum(camp, glades)
    road = 2.15 + 0.25 * wobble - to_line(xs, zs, ROAD)
    river = 2.5 + 0.5 * wobble - to_line(xs, zs, RIVER)
    channels = [np.clip(0.5 + c / 6, 0, 1) * 255 for c in (path, camp, road, river)]
    Image.fromarray(np.stack(channels, -1).astype(np.uint8), "RGBA").save(os.path.join(GODOT, "assets/textures/ground_mask.png"))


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
    "tent": ("box", (3.0, 2.4, 2.9), 1.2), "car": ("box", (3.7, 1.8, 1.7), 0.9), "log_bench": ("box", (1.9, 0.8, 0.5), 0.4),
    "wood_pile": ("box", (1.9, 1, 1.1), 0.5), "chopping_block": ("cylinder", (0.38, 1), 0.5), "camp_chair": ("box", (0.7, 1, 0.6), 0.5),
    "cooler": ("box", (0.76, 0.8, 0.5), 0.4), "lantern": ("box", (0.6, 0.9, 0.54), 0.45), "barrier": ("box", (2.6, 2, 0.5), 1),
    "sock_line": None, "fire_pit": ("cylinder", (0.9, 1), 0.5),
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

def near(p, line):
    return min(math.dist(p, q) for q in line)


def in_clearing(x, z, extra=0.0):
    cx, cz, rx, rz = CLEARING
    return ((x - cx) / (rx + extra)) ** 2 + ((z - cz) / (rz + extra)) ** 2 < 1


def clumps(x, z):
    return (math.sin(x * 0.31 + 1.3 * math.sin(z * 0.23 + 2)) + math.sin(z * 0.42 + 1.1 * math.sin(x * 0.19 + 4) + 1)) / 2


camp, forest, small = [], [], []


def put(group, prop, x, z, turn=0.0, size=1.0, lean=0.0):
    group.append((prop, x, z, turn, size, lean))


def lay_out():
    # The camp itself, all a little crooked.
    put(camp, "tent", *TENT, 14)
    put(camp, "fire_pit", *FIRE)
    put(camp, "car", *CAR, 9)
    put(camp, "log_bench", 15.0, 56.9, 5)
    put(camp, "log_bench", 17.7, 53.9, 74)
    put(camp, "camp_chair", 12.6, 53.5, 62)
    put(camp, "lantern", 12.4, 51.3, 20)
    put(camp, "cooler", 18.6, 56.4, -24)
    put(camp, "wood_pile", 7.2, 56.5, 24)
    put(camp, "chopping_block", 9.6, 57.6, 30)
    put(camp, "sock_line", 18.0, 49.9, -10)
    put(camp, "barrier", 10.9, 41.7, 6)
    put(camp, "barrier", 32.3, 56.0, 84)
    put(camp, "barrier", 32.6, 58.8, 96)

    big = []
    for x, z, name, size in ((5.6, 49.4, "pine_c", 1.25), (13.8, 45.6, "pine_c", 1.15), (22.2, 52.6, "pine_a", 1.1),
                             (4.2, 53.6, "pine_a", 1.05), (25.6, 54.6, "pine_b", 1.0), (18.9, 47.2, "pine_b", 1.1)):
        put(forest, name, x, z, rnd.uniform(0, 360), size, rnd.uniform(-2, 2))
        big.append((x, z))
    put(forest, "pine_small", 21.0, 55.1, 40, 1.1)
    put(forest, "pine_small", 8.0, 47.8, 90, 0.9)
    big += [(21.0, 55.1), (8.0, 47.8)]
    for _ in range(16000):
        x, z = rnd.uniform(-21, 54), rnd.uniform(19, 74)
        open_ = WEST < x < EAST and NORTH < z < SOUTH
        room = 2.7 + 2.0 * max(0, clumps(x, z) + 0.3) if open_ else 2.15
        if in_clearing(x, z, 1.2) or near((x, z), ROAD) < 3.1 or near((x, z), PATH) < 1.9 or near((x, z), RIVER) < 3.4:
            continue
        if near((x, z), FAINT) < 1.4 or any(math.dist((x, z), q) < room for q in big):
            continue
        if math.dist((x, z), CAR) < 3.6 or 17 < x < 28 and 57 < z < 63.5 or -7 < x < 5 and 56 < z < 61.5 or math.dist((x, z), (27.5, 50.5)) < 2.2 or math.dist((x, z), (20.5, 44.2)) < 1.7:
            continue
        name = rnd.choices(["pine_a", "pine_b", "pine_c", "pine_small"], [4, 4, 3, 2 if open_ else 1])[0]
        size = rnd.uniform(0.85, 1.3)
        if z > SOUTH - 2:
            size *= 0.85
        put(forest, name, x, z, rnd.uniform(0, 360), size, rnd.uniform(-3, 3))
        big.append((x, z))

    used = list(big) + [(c[1], c[2]) for c in camp] + [(9.6, 53.8), (8, 51), (11, 51)]

    def scatter(name, count, gap, low, high, inside=False):
        made = 0
        for _ in range(4000):
            if made == count:
                return
            x, z = rnd.uniform(-8, 42), rnd.uniform(33, 66)
            if in_clearing(x, z, -1.6 if inside else 0.4) or near((x, z), ROAD) < 2.7 or near((x, z), PATH) < 1.3 or near((x, z), RIVER) < 3:
                continue
            if near((x, z), FAINT) < 0.9 or math.dist((x, z), CAR) < 2.6 or any(math.dist((x, z), q) < gap for q in used):
                continue
            put(small, name, x, z, rnd.uniform(0, 360), rnd.uniform(low, high))
            used.append((x, z))
            made += 1

    put(small, "bush_berry", 26.6, 49.6, 0, 1.0)
    put(small, "bush_berry", 28.6, 51.0, 120, 0.9)
    put(small, "fallen_log", 20.2, 44.4, 24, 1.0)
    put(small, "fallen_log", 28.4, 61.6, -14, 1.0)
    put(small, "stump", 23.6, 50.4, 0, 1.0)
    put(small, "rock_a", 6.0, 47.0, 30, 1.2)
    put(small, "rock_b", 7.3, 46.7, 80, 1.1)
    put(small, "rock_a", 16.7, 61.3, 200, 0.9)
    used.extend([(s[1], s[2]) for s in small])
    scatter("fallen_log", 6, 1.9, 0.85, 1.1)
    scatter("rock_a", 15, 1.2, 0.6, 1.3)
    scatter("rock_b", 18, 0.8, 0.7, 1.4)
    scatter("stump", 7, 1.1, 0.7, 1.0)
    scatter("bush_a", 46, 1.1, 0.7, 1.25)
    scatter("bush_berry", 5, 1.2, 0.8, 1.0)
    scatter("mushrooms", 16, 0.7, 0.9, 1.5)
    scatter("fern", 95, 0.7, 0.8, 1.4)


def basis(turn, size, lean=0.0):
    """Rows of the rotation matrix: turned around y, then tipped over sideways."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    lc, ls = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    ry = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    rz = np.array([[lc, -ls, 0], [ls, lc, 0], [0, 0, 1]])
    return rz @ ry * size


def grass_spots():
    spots = []
    while len(spots) < 620:
        x, z = rnd.uniform(-10, 44), rnd.uniform(32, 66)
        path = near((x, z), PATH) - 1.0
        if path < 0 or near((x, z), ROAD) < 2.4 or near((x, z), RIVER) < 2.9 or math.dist((x, z), FIRE) < 2.9 or math.dist((x, z), CAR) < 2.7:
            continue
        if abs(x - TENT[0]) < 2.6 and -2.4 < z - TENT[1] < 4:
            continue
        # Grass likes the edges of the path and the clearing.
        chance = 0.9 if path < 0.7 or in_clearing(x, z, 0.8) and not in_clearing(x, z, -2) else 0.3
        if rnd.random() < chance:
            spots.append((x, z))
    return spots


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
            '[ext_resource type="ArrayMesh" path="res://assets/models/grass.res" id="grass"]\n']
    area = f"shader_parameter/mask = ExtResource(\"mask\")\nshader_parameter/mask_from = Vector2{FROM}\nshader_parameter/mask_size = Vector2{SIZE}\n"
    middle = (FROM[0] + SIZE[0] / 2, FROM[1] + SIZE[1] / 2)
    out.append(f'[sub_resource type="ShaderMaterial" id="GroundMat"]\nshader = ExtResource("ground")\n{area}')
    out.append(f'[sub_resource type="PlaneMesh" id="GroundMesh"]\nmaterial = SubResource("GroundMat")\nsize = Vector2{SIZE}\n')
    out.append('[sub_resource type="WorldBoundaryShape3D" id="GroundShape"]\n')
    for i, strength in ((1, 0.4), (2, 0.16)):
        out.append(f'[sub_resource type="ShaderMaterial" id="Mist{i}"]\nshader = ExtResource("mist")\nshader_parameter/noise = ExtResource("noise")\n'
                   f'shader_parameter/strength = {strength}\nshader_parameter/drift = Vector2({0.012 / i}, {0.004 * i})\n{area}')
        out.append(f'[sub_resource type="PlaneMesh" id="MistMesh{i}"]\nmaterial = SubResource("Mist{i}")\nsize = Vector2{SIZE}\n')
    out.append('[sub_resource type="BoxMesh" id="Dash"]\nmaterial = SubResource("DashMat")\nsize = Vector3(1.3, 0.02, 0.13)\n')
    out.insert(-1, '[sub_resource type="StandardMaterial3D" id="DashMat"]\nalbedo_color = Color(0.72, 0.56, 0.2, 1)\nroughness = 1.0\n')
    out.append(f'[sub_resource type="BoxShape3D" id="WallLong"]\nsize = Vector3({EAST - WEST + 2}, 6, 1)\n')
    out.append(f'[sub_resource type="BoxShape3D" id="WallShort"]\nsize = Vector3(1, 6, {SOUTH - NORTH + 2})\n')
    buffer = []
    spots = grass_spots()
    for x, z in spots:
        b = basis(rnd.uniform(0, 360), rnd.uniform(0.75, 1.5))
        for row, pos in zip(b, (x, 0, z)):
            buffer += [number(v) for v in row] + [number(pos)]
    out.append(f'[sub_resource type="MultiMesh" id="Grass"]\ntransform_format = 1\ninstance_count = {len(spots)}\n'
               f'mesh = ExtResource("grass")\nbuffer = PackedFloat32Array({", ".join(buffer)})\n')

    out.append('[node name="CampCorner" type="Node3D"]\n')
    out.append('[node name="Ground" type="StaticBody3D" parent="."]\n')
    out.append(f'[node name="Mesh" type="MeshInstance3D" parent="Ground"]\nposition = Vector3({middle[0]}, 0, {middle[1]})\ncast_shadow = 0\nmesh = SubResource("GroundMesh")\n')
    out.append('[node name="Collision" type="CollisionShape3D" parent="Ground"]\nshape = SubResource("GroundShape")\n')
    for i, h in ((1, 0.55), (2, 1.7)):
        out.append(f'[node name="Mist{i}" type="MeshInstance3D" parent="."]\nposition = Vector3({middle[0]}, {h}, {middle[1]})\ncast_shadow = 0\nmesh = SubResource("MistMesh{i}")\n')
    out.append('[node name="Grass" type="MultiMeshInstance3D" parent="."]\ncast_shadow = 0\nmultimesh = SubResource("Grass")\n')
    out.append('[node name="RoadLines" type="Node3D" parent="."]\n')
    walked, n = 0.0, 0
    for a, b in zip(ROAD, ROAD[1:]):
        walked += math.dist(a, b)
        if walked > 2.9 and 25 < b[0] < 53:
            walked, n = 0.0, n + 1
            turn = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
            m = basis(turn, 1)
            out.append(f'[node name="Dash{n}" type="MeshInstance3D" parent="RoadLines"]\ntransform = Transform3D({", ".join(number(v) for v in m.flatten())}, {number(b[0])}, 0.005, {number(b[1])})\ncast_shadow = 0\nmesh = SubResource("Dash")\n')
    # Nobody can see these walls. They stay until the rest of the map is built.
    out.append('[node name="Edges" type="StaticBody3D" parent="."]\n')
    cx, cz = (WEST + EAST) / 2, (NORTH + SOUTH) / 2
    for name, x, z, shape in (("North", cx, NORTH - 0.5, "Long"), ("South", cx, SOUTH + 0.5, "Long"), ("West", WEST - 0.5, cz, "Short"), ("East", EAST + 0.5, cz, "Short")):
        out.append(f'[node name="{name}" type="CollisionShape3D" parent="Edges"]\nposition = Vector3({x}, 3, {z})\nshape = SubResource("Wall{shape}")\n')
    for title, group in (("Camp", camp), ("Forest", forest), ("Small", small)):
        out.append(f'[node name="{title}" type="Node3D" parent="."]\n')
        count = {}
        for prop, x, z, turn, size, lean in group:
            count[prop] = count.get(prop, 0) + 1
            name = "".join(p.capitalize() for p in prop.split("_")) + (str(count[prop]) if sum(g[0] == prop for g in group) > 1 else "")
            m = basis(turn, size, lean)
            out.append(f'[node name="{name}" parent="{title}" instance=ExtResource("{prop}")]\ntransform = Transform3D({", ".join(number(v) for v in m.flatten())}, {number(x)}, 0, {number(z)})\n')
    out.append(f'[node name="Campfire" parent="Camp" instance=ExtResource("campfire")]\nposition = Vector3({FIRE[0]}, 0, {FIRE[1]})\n')
    glow = math.radians(14)
    out.append(f'[node name="TentLight" type="OmniLight3D" parent="Camp"]\nposition = Vector3({TENT[0] + math.sin(glow) * 2.1:.2f}, 1.0, {TENT[1] + math.cos(glow) * 2.1:.2f})\n'
               'light_color = Color(1, 0.72, 0.36, 1)\nlight_energy = 1.6\nomni_range = 4.5\nscript = ExtResource("firelight")\nflicker = 0.06\nspeed = 2.0\n')
    out.append('[node name="LanternLight" type="OmniLight3D" parent="Camp"]\nposition = Vector3(12.4, 1.1, 51.5)\n'
               'light_color = Color(1, 0.8, 0.45, 1)\nlight_energy = 1.0\nomni_range = 3.2\nscript = ExtResource("firelight")\nflicker = 0.08\nspeed = 3.0\n')
    with open(os.path.join(GODOT, "scenes/camp_corner.tscn"), "w") as f:
        f.write("\n".join(out))
    print(len(forest), "trees,", len(small), "small things,", len(spots), "tufts of grass")


paint_mask()
paint_noise()
write_props()
lay_out()
write_scene()
