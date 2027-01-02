"""Makes the vacation guy: his model, his bones and how he moves.

Run from the repo root:
    blender --background --factory-startup --python blender/make_character.py

Same directions and sizes as make_models.py: x is right on the screen, y is up and
he looks along z, in meters. So his left hand is at +x.

To add a movement later, such as chopping, write a function like `idle` that says
where his hands and feet are at every moment, and add it to MOVES at the bottom.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paint_guy
from make_models import BARK, BARN_RED, HERE, METAL, OUT, WOOD, WOOD_CUT, Model

SKIN, BLUSH, EYE = "#e8ae88", "#dd8a6c", "#2a211f"
GINGER, GINGER_DARK, GINGER_LIGHT = "#bb5f30", "#9f4d27", "#cd7a42"
RED, RED_DARK, CUFF = "#b03629", "#8a2a25", "#45201f"
JEANS, JEANS_CUFF, BOOT, SOLE, SOCK = "#3f5876", "#6d86a3", "#7a4a2a", "#2c211c", "#d9c9a4"
YELLOW, YELLOW_DARK, CREAM = "#e2ab3c", "#cf9428", "#f0e2bd"
PACK, PACK_DARK, MAT, LEATHER = "#5c6f45", "#4a5b39", "#35706c", "#6b4327"
TIN = "#c9d0cb"

# Where the bones start and end, for his left side (+x).
HIP, KNEE, ANKLE, BALL = Vector((0.135, 0.64, 0)), Vector((0.15, 0.39, 0.02)), Vector((0.165, 0.14, 0)), Vector((0.19, 0.03, 0.13))
SHOULDER, ELBOW, WRIST, KNUCKLES = Vector((0.265, 1.15, 0)), Vector((0.42, 0.945, -0.01)), Vector((0.49, 0.72, 0.06)), Vector((0.51, 0.62, 0.085))
BONES = {  # name: (parent, start, end)
    "Hips": (None, (0, 0.64, 0), (0, 0.80, 0)),
    "Chest": ("Hips", (0, 0.80, 0), (0, 1.24, 0)),
    "Head": ("Chest", (0, 1.27, 0), (0, 1.75, 0)),
    "Beard": ("Head", (0, 1.38, 0.15), (0, 1.08, 0.26)),
    "Pack": ("Chest", (0, 1.22, -0.26), (0, 0.80, -0.36)),
}


def mirror(p, s):
    return Vector((p[0] * s, p[1], p[2]))


for _side, _s in (("L", 1), ("R", -1)):
    for _name, _parent, _a, _b in (("Arm", "Chest", SHOULDER, ELBOW), ("Forearm", "Arm", ELBOW, WRIST), ("Hand", "Forearm", WRIST, KNUCKLES),
                                   ("Thigh", "Hips", HIP, KNEE), ("Shin", "Thigh", KNEE, ANKLE), ("Foot", "Shin", ANKLE, BALL)):
        BONES[f"{_name}.{_side}"] = (_parent if _parent in ("Chest", "Hips") else f"{_parent}.{_side}", mirror(_a, _s), mirror(_b, _s))


class Figure(Model):
    """A model that also remembers which bones each corner follows."""
    bones = "Hips"  # A bone, or a function of the corner that gives {bone: share}.

    def __init__(self, name, seed):
        super().__init__(name, seed)
        self.weights = []
        self.piece = self.bm.faces.layers.int.new("piece")
        self.pieces = []  # (material in paint_guy.py, what it needs to know) for every piece.

    def part(self, points, faces, color, kind=None, data=None, **kw):
        before = len(self.bm.faces)
        super().part(points, faces, color, **kw)
        self.bm.faces.ensure_lookup_table()
        for i in range(before, len(self.bm.faces)):
            self.bm.faces[i][self.piece] = len(self.pieces)
        self.pieces.append((kind or "plain", data or (color if isinstance(color, str) else "#ffffff")))
        for p in points:
            w = self.bones(Vector(p)) if callable(self.bones) else {self.bones: 1.0}
            self.weights.append(w)

    def loft(self, rings, color, n=12, **kw):
        """Rings of (y, middle z, width, depth) from low to high, joined together."""
        pts = [(rx * math.sin(math.tau * i / n), y, z + rz * math.cos(math.tau * i / n)) for y, z, rx, rz in rings for i in range(n)]
        k = len(rings)
        faces = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(k - 1) for i in range(n)]
        self.part(pts, faces + [tuple(range(n)), tuple(range((k - 1) * n, k * n))], color, **kw)

    def pole(self, a, b, *args, **kw):
        super().pole(a, b, *args, data=(tuple(a), tuple(b)), **kw)

    def sack(self, at, size, color, taper=1.0, round=0.02, **kw):
        """A box of cloth with soft edges, which catch the light."""
        pts, faces = [], []
        half = [q / 2 for q in size]
        for y in (-half[1], -half[1] + round, half[1] - round, half[1]):
            t = (1 - (1 - taper) * (y / size[1] + 0.5))
            k = round if abs(y) > half[1] - round / 2 else 0
            x, z = half[0] * t - k, half[2] * t - k
            for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                corner = [(sx * x, sz * (z - round)), (sx * (x - round), sz * z)]
                pts += [Vector((a, y, b)) + Vector(at) for a, b in (corner if sx * sz > 0 else corner[::-1])]
        for r in range(3):
            faces += [(r * 8 + i, r * 8 + (i + 1) % 8, r * 8 + 8 + (i + 1) % 8, r * 8 + 8 + i) for i in range(8)]
        self.part(pts, faces + [tuple(range(8)), tuple(range(24, 32))], color, **kw)

    def tube(self, path, radii, color, n=8, **kw):
        """A bent sleeve or trouser leg through the points."""
        path = [Vector(p) for p in path]
        pts = []
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            a = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
            b = d.cross(a)
            pts += [p + (a * math.cos(math.tau * j / n) + b * math.sin(math.tau * j / n)) * radii[i] for j in range(n)]
        k = len(path)
        faces = [(s * n + j, s * n + (j + 1) % n, (s + 1) * n + (j + 1) % n, (s + 1) * n + j) for s in range(k - 1) for j in range(n)]
        self.part(pts, faces + [tuple(range(n)), tuple(range((k - 1) * n, k * n))], color, **kw)


# --- The model ------------------------------------------------------------

SHIRT = [(0.66, 0.015, 0.305, 0.27), (0.68, 0.02, 0.315, 0.28), (0.79, 0.04, 0.345, 0.32), (0.90, 0.045, 0.345, 0.32),
         (1.01, 0.03, 0.325, 0.285), (1.12, 0.01, 0.295, 0.235), (1.21, 0, 0.24, 0.185), (1.28, 0, 0.13, 0.12)]


def shirt_at(y, x, side):
    """How far the shirt reaches at this height: side 1 is his belly, -1 his back."""
    for a, b in zip(SHIRT, SHIRT[1:]):
        if y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            z, rx, rz = (a[i] + (b[i] - a[i]) * t for i in (1, 2, 3))
            return z + side * math.sqrt(max(0, 1 - (x / rx) ** 2)) * rz


def band(m, x0, x1, y0, y1, width, color, side, off, kind):
    """A suspender or strap that lies on the shirt."""
    pts = []
    for i in range(9):
        y, x = y0 + (y1 - y0) * i / 8, x0 + (x1 - x0) * i / 8
        pts += [(x + dx, y, shirt_at(y, x + dx, side) + side * off) for dx in (-width / 2, width / 2)]
    m.part(pts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], color, fix=False, kind=kind, data=(x0, x1, y0, y1, width))


def bend(low, high, y, soft):
    """Shares corners between two bones around the height y, so joints bend smoothly."""
    def share(p):
        t = min(max((p.y - y) / soft + 0.5, 0), 1)
        return {low: 1 - t, high: t}
    return share


def body(m):
    m.bones = bend("Hips", "Chest", 0.78, 0.24)
    m.loft([(0.55, 0, 0.255, 0.215), (0.70, 0.018, 0.325, 0.287)], JEANS, 16, kind="jeans")
    m.loft(SHIRT, RED, 16, kind="shirt")
    for s in (-1, 1):
        for side in (1, -1):
            band(m, s * 0.135, s * 0.115, 0.665, 1.21, 0.05, YELLOW, side, 0.012, "suspender")
        m.box((s * 0.135, 0.70, shirt_at(0.70, 0.135, 1) + 0.018), (0.055, 0.05, 0.02), "#d8c9a0", kind="clip")
        # Straps of the backpack, next to the suspenders.
        band(m, s * 0.225, s * 0.195, 0.84, 1.20, 0.055, PACK_DARK, 1, 0.022, "pack_strap")
        z = [shirt_at(1.20, 0.195, side) for side in (1, -1)]
        m.box((s * 0.195, 1.215, (z[0] + z[1]) / 2 - 0.05), (0.055, 0.035, z[0] - z[1] + 0.15), PACK_DARK, kind="pack_flap")


def limbs(m):
    for side, s in (("L", 1), ("R", -1)):
        at = lambda p: mirror(p, s)
        # Leg, with the jeans rolled up over the socks.
        hip, knee, ankle = at(HIP), at(KNEE), at(ANKLE)
        m.bones = lambda p: ({"Hips": 0.5, f"Thigh.{side}": 0.5} if p.y > 0.61 else bend(f"Shin.{side}", f"Thigh.{side}", KNEE.y, 0.12)(p))
        m.tube([hip + Vector((0, 0.03, 0)), hip.lerp(knee, 0.55), knee + Vector((0, 0.05, 0)), knee - Vector((0, 0.05, 0)), ankle + Vector((0, 0.07, 0))],
               [0.138, 0.13, 0.125, 0.12, 0.112], JEANS, kind="jeans")
        m.bones = f"Shin.{side}"
        m.tube([ankle + Vector((0, 0.075, 0)), ankle + Vector((0, 0.13, 0))], [0.123, 0.126], JEANS_CUFF, kind="turn_up")
        m.tube([ankle + Vector((0, -0.01, 0)), ankle + Vector((0, 0.09, 0))], [0.092, 0.097], SOCK, kind="sock")
        # Boot. The toe is its own round piece.
        m.bones = f"Foot.{side}"
        turn = math.radians(14 * s)
        out = lambda d, y: (ankle.x + math.sin(turn) * d, y, ankle.z + math.cos(turn) * d)
        deg = math.degrees(turn)
        m.box(out(0.055, 0.018), (0.17, 0.036, 0.31), SOLE, turn=(0, deg, 0), kind="sole")
        m.box(out(0.0, 0.085), (0.155, 0.10, 0.18), BOOT, turn=(0, deg, 0), taper=0.92, kind="boot")
        m.lump(out(0.115, 0.05), (0.085, 0.075, 0.095), BOOT, 0, 2, flat=0.036, kind="boot")
        m.tube([out(-0.01, 0.10), out(-0.01, 0.18)], [0.09, 0.096], BOOT, kind="boot")
        # Arm.
        sh, el, wr, kn = at(SHOULDER), at(ELBOW), at(WRIST), at(KNUCKLES)
        m.bones = lambda p: {f"Arm.{side}": 0.75, "Chest": 0.25}
        m.lump(sh, (0.103, 0.097, 0.101), RED, 0, 1, kind="sleeve", data=(sh, el, wr))

        def along(p):
            a, b = (el - sh).normalized(), (wr - el).normalized()
            t = min(max((p - el).dot((a + b).normalized()) / 0.10 + 0.5, 0), 1)
            return {f"Arm.{side}": 1 - t, f"Forearm.{side}": t}
        m.bones = along
        m.tube([sh, sh.lerp(el, 0.5), el - (el - sh).normalized() * 0.045, el + (wr - el).normalized() * 0.045, el.lerp(wr, 0.6), wr],
               [0.092, 0.096, 0.094, 0.091, 0.086, 0.08], RED, kind="sleeve", data=(sh, el, wr))
        m.bones = f"Forearm.{side}"
        d = (wr - el).normalized()
        m.tube([wr - d * 0.05, wr + d * 0.012], [0.09, 0.09], CUFF, kind="cuff")
        m.bones = f"Hand.{side}"
        m.lump(wr + d * 0.06, (0.06, 0.07, 0.066), SKIN, 0, 1, kind="hand", data=(wr, d))
        m.pole(wr + d * 0.05 + Vector((-s * 0.02, 0, 0.045)), wr + d * 0.10 + Vector((-s * 0.03, 0, 0.075)), 0.024, 0.019, SKIN, n=5, kind="skin")


def head(m):
    m.bones = "Head"
    y = 1.47
    m.lump((0, y, 0.01), (0.215, 0.225, 0.205), SKIN, 0.0, 2, kind="skin")
    m.loft([(1.22, 0, 0.10, 0.10), (1.34, 0, 0.10, 0.10)], SKIN, 8, kind="skin")
    for s in (-1, 1):
        m.lump((s * 0.215, y - 0.01, -0.01), (0.035, 0.058, 0.045), BLUSH, 0.0, 1, kind="ear")
        m.lump((s * 0.082, 1.51, 0.2), (0.029, 0.039, 0.02), EYE, 0, 2, kind="eye")
        m.lump((s * 0.082 + 0.01, 1.525, 0.217), (0.009, 0.011, 0.007), "#fff6e6", 0, 1)
        m.box((s * 0.085, 1.578, 0.2), (0.1, 0.032, 0.04), GINGER_DARK, turn=(0, s * 18, s * -10), kind="brow")
        m.lump((s * 0.135, 1.45, 0.158), (0.042, 0.03, 0.03), BLUSH, 0, 1, kind="cheek")
    m.lump((0, 1.462, 0.235), (0.056, 0.048, 0.056), SKIN, 0, 1, kind="nose")
    m.loft([(1.36, -0.05, 0.205, 0.175), (1.47, -0.045, 0.232, 0.185), (1.60, -0.03, 0.22, 0.19)], GINGER, 12, kind="hair")
    # The big square beard. Its lower half swings a little.
    m.bones = bend("Beard", "Head", 1.27, 0.24)
    m.loft([(1.06, 0.255, 0.085, 0.05), (1.13, 0.215, 0.165, 0.105), (1.24, 0.155, 0.222, 0.155),
            (1.34, 0.10, 0.238, 0.175), (1.42, 0.055, 0.232, 0.155), (1.50, 0.0, 0.225, 0.10)],
           GINGER, 12, kind="beard")
    m.bones = "Head"
    m.lump((0, 1.40, 0.155), (0.11, 0.05, 0.09), SKIN, 0, 1, kind="skin")
    for s in (-1, 1):
        m.tube([(0, 1.42, 0.275), (s * 0.085, 1.418, 0.27), (s * 0.17, 1.39, 0.22)], [0.044, 0.046, 0.008], GINGER_LIGHT, n=6, kind="moustache")
    # A grin: a half moon with a row of teeth.
    top = [(0.0744 * t, 1.352 + 0.016 * t * t, 0.298 - 0.035 * t * t) for t in (-1, -0.5, 0, 0.5, 1)]
    low = [(0.0744 * t, 1.352 + 0.016 * t * t - 0.05 * (1 - t * t), 0.294 - 0.035 * t * t) for t in (0.5, 0, -0.5)]
    m.part(top + low, [tuple(range(8))], "#6b2a22", fix=False)
    m.part(top[1:4] + [(x, q - 0.014, z + 0.003) for x, q, z in top[3:0:-1]], [tuple(range(6))], "#fbf1dd", fix=False)
    # Beanie.
    m.loft([(1.585, 0, 0.243, 0.24), (1.665, 0, 0.247, 0.243)],
           YELLOW, 16, kind="brim")
    m.loft([(1.66, 0, 0.232, 0.228), (1.74, -0.005, 0.205, 0.20), (1.81, -0.015, 0.13, 0.13), (1.835, -0.02, 0.05, 0.05)], YELLOW, 12, kind="hat")
    m.lump((0, 1.875, -0.02), (0.062, 0.058, 0.062), CREAM, 0.12, 1, kind="wool")


def backpack(m):
    m.bones = "Pack"
    z = -0.36
    m.sack((0, 0.98, z), (0.42, 0.5, 0.2), PACK, taper=0.88, kind="pack")
    m.sack((0, 1.25, z - 0.005), (0.403, 0.08, 0.224), PACK_DARK, taper=0.8, kind="pack_flap")
    m.sack((0, 0.88, z - 0.135), (0.277, 0.2, 0.09), PACK_DARK, taper=0.9, round=0.015, kind="pack_pocket")
    m.pole((-0.29, 1.30, z - 0.01), (0.29, 1.30, z - 0.01), 0.085, 0.085, MAT, n=12, kind="bedroll")
    for x in (-0.14, 0.14):
        m.pole((x - 0.018, 1.30, z - 0.01), (x + 0.018, 1.30, z - 0.01), 0.091, 0.091, LEATHER, n=12, kind="strap")
    m.pole((0.26, 0.80, z - 0.01), (0.26, 0.90, z - 0.01), 0.045, 0.05, TIN, n=9, kind="tin")


def big_pack(m):
    """The bigger backpack from the store. It goes around the first one. Godot shows
    it after he bought it."""
    m.bones = "Pack"
    z, cloth, flap, mustard = -0.425, "#b5542f", "#7a4a2c", "#dda32c"
    m.sack((0, 0.97, z), (0.6, 0.6, 0.34), cloth, taper=0.9, round=0.03, kind="big_pack")
    m.sack((0, 1.2, z - 0.02), (0.58, 0.14, 0.38), flap, taper=0.86, round=0.03, kind="big_flap")
    m.sack((0, 0.9, z - 0.2), (0.38, 0.28, 0.12), flap, taper=0.9, kind="big_pocket")
    for s in (-1, 1):
        m.sack((s * 0.33, 0.9, z), (0.12, 0.32, 0.24), flap, taper=0.9, kind="big_flap")
        m.box((s * 0.13, 1.08, z - 0.19), (0.05, 0.3, 0.03), LEATHER, kind="leather")
        m.box((s * 0.13, 1.05, z - 0.21), (0.07, 0.06, 0.02), "#e0b64a", kind="buckle")
        m.pole((s * 0.2 - 0.02, 0.63, z - 0.02), (s * 0.2 + 0.02, 0.63, z - 0.02), 0.099, 0.099, LEATHER, n=12, kind="strap")
    m.pole((-0.36, 0.63, z - 0.02), (0.36, 0.63, z - 0.02), 0.092, 0.092, mustard, n=12, kind="big_roll")


GRIP = Vector((-0.50, 0.63, 0.082))  # In the middle of his right fist.


def axe(m):
    """In his right hand, with the handle up and the blade forward. Godot only
    shows it while he chops."""
    m.bones = "Hand.R"
    at = lambda y, z=0.0: GRIP + Vector((0, y, z))
    m.pole(at(-0.24), at(0.56), 0.024, 0.027, WOOD, n=6, kind="handle")
    m.box(at(0.47, 0.0), (0.075, 0.13, 0.12), BARN_RED, kind="red_paint")
    m.box(at(0.47, 0.11), (0.05, 0.16, 0.12), METAL, kind="metal")
    m.box(at(0.47, 0.185), (0.022, 0.22, 0.05), "#d5dcd8", kind="metal")


def meal(m):
    """A bowl of stew on his left hand and a spoon in his right. Godot only shows
    them while he eats. His left hand lies flat then, so the bowl opens along z."""
    m.bones = "Hand.L"
    at = lambda z: WRIST + Vector((0.01, -0.10, z))
    m.pole(at(0.055), at(0.175), 0.075, 0.135, WOOD, n=10, kind="bowl")
    m.pole(at(0.165), at(0.182), 0.118, 0.118, "#a8334a", n=10, kind="stew")
    m.bones = "Hand.R"
    m.pole(GRIP + Vector((0, -0.07, 0)), GRIP + Vector((0, 0.15, 0)), 0.013, 0.013, WOOD_CUT, n=5, kind="spoon")
    m.lump(GRIP + Vector((0, 0.19, 0)), (0.034, 0.05, 0.018), WOOD_CUT, 0, 1)


def camera(m):
    """An old camera in both hands. Godot only shows it while he hides."""
    m.bones = "Hand.R"
    c = mirror(WRIST, -1) + Vector((0.10, -0.06, 0.03))
    m.box(c, (0.24, 0.1, 0.15), "#35302e", kind="camera")
    m.box(c + Vector((0, 0, 0.088)), (0.1, 0.08, 0.035), "#c7c2b2", kind="metal")
    m.pole(c + Vector((0, -0.04, 0)), c + Vector((0, -0.14, 0)), 0.052, 0.058, "#8f8b80", n=12, kind="lens")


def carried(m, i):
    """Three logs on top of his backpack. Godot shows as many as he has."""
    m.bones = "Pack"
    x, y = ((0, 1.455), (0, 1.455), (0, 1.60))[i]
    z = (-0.45, -0.27, -0.36)[i]
    m.pole((x - 0.36, y, z), (x + 0.36, y, z), 0.09, 0.085, BARK, n=7, kind="log")


# --- Moving ---------------------------------------------------------------

def turned(x=0.0, y=0.0, z=0.0):
    """A turn in degrees. +x bows forward, +y looks to his left, +z leans to his right."""
    r = [math.radians(a) for a in (x, y, z)]
    return Quaternion((0, 1, 0), r[1]) @ Quaternion((1, 0, 0), r[0]) @ Quaternion((0, 0, 1), r[2])


def two_bones(start, end, len_a, len_b, towards):
    """Finds the elbow or knee, bent in the direction `towards`."""
    line = end - start
    dist = min(line.length, (len_a + len_b) * 0.995)
    d = line.normalized()
    a = (len_a ** 2 - len_b ** 2 + dist ** 2) / (2 * dist)
    out = (towards - d * towards.dot(d)).normalized()
    mid = start + d * a + out * math.sqrt(max(len_a ** 2 - a ** 2, 0))
    return mid, start + d * dist


def limb(pose, side, names, points, end, towards):
    """Turns the two bones of an arm or leg so that it reaches `end`."""
    a, b, c = points
    mid, tip = two_bones(a, end, (b - a).length, (c - b).length, towards)
    first = (b - a).rotation_difference(mid - a)
    second = (c - b).rotation_difference(tip - mid)
    pose[f"{names[0]}.{side}"] = first
    pose[f"{names[1]}.{side}"] = first.inverted() @ second
    return second


def legs(pose, feet):
    """`feet` gives the place of each ankle and the turn of each foot, on the ground."""
    turn, move = pose["Hips"], pose["move"]
    pivot = Vector(BONES["Hips"][1])
    for side, s in (("L", 1), ("R", -1)):
        ankle, pitch = feet[side]
        local = turn.inverted() @ (Vector(ankle) - pivot - move) + pivot
        shin = limb(pose, side, ("Thigh", "Shin"), [mirror(p, s) for p in (HIP, KNEE, ANKLE)], local, Vector((s * 0.15, 0, 1)))
        pose[f"Foot.{side}"] = (turn @ shin).inverted() @ turned(pitch)


def arm(pose, side, swing, out, elbow, hand=0.0):
    """Swings the arm forward and bends the elbow, in degrees."""
    s = 1 if side == "L" else -1
    pose[f"Arm.{side}"] = turned(-swing) @ turned(z=s * out)
    pose[f"Forearm.{side}"] = turned(-elbow)
    pose[f"Hand.{side}"] = turned(-hand)


def smooth(t):
    return t * t * (3 - 2 * t)


def step(t, ground, reach, lift, strike, push_off):
    """One foot during a stride. It stands still on the moving ground, then swings."""
    heel, ball = Vector((0, -0.14, -0.09)), Vector((0, -0.14, 0.13))
    if t < ground:
        u = t / ground
        z = reach * (1 - 2 * u)
        pitch = strike * max(0, 1 - u / 0.22) + push_off * smooth(max(0, (u - 0.5) / 0.5))
        up = 0.0
    else:
        u = (t - ground) / (1 - ground)
        z = reach * (2 * smooth(u) - 1)
        pitch = push_off + (strike - push_off) * smooth(min(u * 1.25, 1))
        up = lift * math.sin(math.pi * u)
    # The foot rolls over its heel first and over its toes at the end.
    pivot = heel if pitch < 0 else ball
    roll = pivot - turned(pitch) @ pivot
    return Vector((0, 0.14 + up, z)) + roll, pitch


def stride(t, ground, reach, lift, strike, push_off, wide):
    feet = {}
    for side, s, at in (("L", 1, t), ("R", -1, (t + 0.5) % 1)):
        p, pitch = step(at, ground, reach, lift, strike, push_off)
        feet[side] = (p + Vector((s * wide, 0, 0)), pitch)
    return feet


def wave(t, times=1, late=0.0):
    return math.cos(math.tau * times * (t - late))


def idle(t):
    """He breathes, shifts his weight, looks around, and holds a strap of his pack."""
    breath = wave(t, 2)
    pose = {"move": Vector((0.018 * wave(t, 1, 0.3), -0.022 - 0.006 * breath, 0)), "Hips": turned(z=-1.2 * wave(t, 1, 0.3))}
    pose["Chest"] = turned(-1.5 - 1.3 * breath, 0, 1.2 * wave(t, 1, 0.3))
    look = 26 * (smooth(min(max((t - 0.12) / 0.10, 0), 1)) - smooth(min(max((t - 0.40) / 0.10, 0), 1))) \
        - 22 * (smooth(min(max((t - 0.55) / 0.10, 0), 1)) - smooth(min(max((t - 0.85) / 0.10, 0), 1)))
    pose["Head"] = turned(1 + 1.5 * breath, look, look * 0.08)
    pose["Beard"] = turned(-1.5 * wave(t, 2, 0.1))
    pose["Pack"] = turned(1.0 * breath)
    limb(pose, "L", ("Arm", "Forearm"), [SHOULDER, ELBOW, WRIST], Vector((0.27, 0.985 + 0.004 * breath, 0.335)), Vector((1, -0.75, -0.3)))
    pose["Hand.L"] = turned(-25, 0, 0)
    arm(pose, "R", 4 + 2 * breath, 2, 14, 6)
    legs(pose, {"L": (Vector((0.165, 0.14, 0.03)), 0), "R": (Vector((-0.165, 0.14, -0.01)), 0)})
    return pose


def walk(t):
    """A relaxed, steady stroll: his body stays upright and his arms swing along."""
    on = 0.28  # The moment he stands on his left leg.
    side = wave(t, 1, on)
    pose = {"move": Vector((0.010 * side, -0.052 + 0.014 * wave(t, 2, on), 0)), "Hips": turned(2, 6 * wave(t, 1, 0.5), -0.8 * side)}
    pose["Chest"] = turned(2 + 1.0 * wave(t, 2, 0.1), -11 * wave(t, 1, 0.5), 0.8 * side)
    pose["Head"] = turned(-3 - 1.0 * wave(t, 2, 0.16), 5 * wave(t, 1, 0.5))
    pose["Beard"] = turned(-3 + 4 * wave(t, 2, 0.14), 0, 1.5 * wave(t, 1, on + 0.12))
    pose["Pack"] = turned(1.5 * wave(t, 2, 0.12), 0, -0.8 * wave(t, 1, on + 0.1))
    for name, away in (("L", 0.5), ("R", 0.0)):
        w = wave(t, 1, away)
        arm(pose, name, 3 + 28 * w, 4, 22 + 10 * wave(t, 1, away + 0.06), 8)
    legs(pose, stride(t, 0.56, 0.262, 0.07, -16, 34, 0.135))
    return pose


def run(t):
    """An easy jog, leaning forward, with a small hop between the steps."""
    on = 0.17
    side = wave(t, 1, on)
    pose = {"move": Vector((0.008 * side, -0.03 - 0.036 * wave(t, 2, on), 0)), "Hips": turned(7, 9 * wave(t, 1, 0.5), -0.8 * side)}
    pose["Chest"] = turned(7 + 2 * wave(t, 2, on + 0.04), -18 * wave(t, 1, 0.5), 0.8 * side)
    pose["Head"] = turned(-11 - 2 * wave(t, 2, on + 0.1), 9 * wave(t, 1, 0.5))
    pose["Beard"] = turned(-9 + 8 * wave(t, 2, on + 0.12), 0, 2 * wave(t, 1, on + 0.12))
    pose["Pack"] = turned(-1 + 3 * wave(t, 2, on + 0.12), 0, -1 * wave(t, 1, on + 0.1))
    for name, away in (("L", 0.5), ("R", 0.0)):
        w = wave(t, 1, away)
        arm(pose, name, -2 + 42 * w, 8, 80 + 12 * w, 8)
    legs(pose, stride(t, 0.34, 0.33, 0.17, -10, 48, 0.12))
    return pose


def key(t, *points):
    """Goes smoothly from one (time, value) to the next."""
    for (t0, a), (t1, b) in zip(points, points[1:]):
        if t <= t1:
            return a + (b - a) * smooth(max((t - t0) / (t1 - t0), 0))
    return points[-1][1]


def hold(pose, handle, edge, at):
    """Both hands on the axe: `handle` is where its top points, `edge` where it cuts
    and `at` where his right fist is, all compared to his chest."""
    up = handle.normalized()
    ahead = (edge - up * edge.dot(up)).normalized()
    turn = Matrix((up.cross(ahead), up, ahead)).transposed().to_quaternion()
    fist = mirror(WRIST, -1) - GRIP
    second = limb(pose, "R", ("Arm", "Forearm"), [mirror(p, -1) for p in (SHOULDER, ELBOW, WRIST)], at + turn @ fist, Vector((-1, -0.7, -0.2)))
    pose["Hand.R"] = second.inverted() @ turn
    second = limb(pose, "L", ("Arm", "Forearm"), [SHOULDER, ELBOW, WRIST], at - up * 0.13 + turn @ Vector((0.03, fist.y, fist.z)), Vector((1, -0.8, 0)))
    pose["Hand.L"] = second.inverted() @ turn


def chop(t):
    """One swing: back over his right shoulder, then low into the trunk."""
    back = key(t, (0, 0), (0.36, 1), (0.42, 1), (0.54, 0))  # 1 is as far back as he goes.
    through = key(t, (0.44, 0), (0.54, 1), (0.70, 0.85), (1, 0))  # 1 is in the wood.
    pose = {"move": Vector((0.02 * through - 0.02 * back, -0.05 - 0.05 * through, 0.05 * through - 0.03 * back)),
            "Hips": turned(3 + 7 * through, -10 * back + 9 * through)}
    pose["Chest"] = turned(2 - 7 * back + 13 * through, -30 * back + 20 * through)
    pose["Head"] = turned(-1 + 3 * back - 9 * through, 34 * back - 24 * through)
    pose["Beard"] = turned(-3 - 5 * back + 10 * key(t, (0.5, 0), (0.60, 1), (0.72, -0.3), (0.9, 0)))
    pose["Pack"] = turned(4 * key(t, (0.5, 0), (0.60, 1), (0.74, -0.4), (0.9, 0)))
    ready = 1 - back - through
    mix = lambda a, b, c: Vector(a) * ready + Vector(b) * back + Vector(c) * through
    hold(pose, mix((-0.1, 0.85, 0.5), (-0.45, 0.8, -0.4), (0.35, -0.28, 0.9)), mix((0.3, -0.3, 1), (0.2, 0.5, 0.9), (0.95, -0.35, -0.3)),
         mix((-0.12, 0.98, 0.42), (-0.30, 1.22, 0.26), (-0.05, 0.95, 0.46)))
    legs(pose, {"L": (Vector((0.18, 0.14, 0.12)), 0), "R": (Vector((-0.19, 0.14, -0.10)), 0)})
    return pose


def tend(t):
    """He squats down, is busy with both hands close to the ground, and gets up."""
    low = key(t, (0, 0), (0.24, 1), (0.78, 1), (1, 0))
    busy = low * math.sin(math.tau * 5 * t)
    pose = {"move": Vector((0, -0.03 - 0.22 * low, -0.06 * low)), "Hips": turned(2 + 20 * low)}
    pose["Chest"] = turned(20 * low + 1.5 * busy)
    pose["Head"] = turned(-14 * low, 3 * busy)
    pose["Beard"] = turned(-16 * low + 3 * busy)
    pose["Pack"] = turned(-3 * low)
    for side, s in (("L", 1), ("R", -1)):
        rest = Vector((s * 0.40, 0.70, 0.10))
        reach = Vector((s * 0.15, 0.84, 0.50 + s * 0.05 * busy))
        second = limb(pose, side, ("Arm", "Forearm"), [mirror(p, s) for p in (SHOULDER, ELBOW, WRIST)], rest.lerp(reach, low), Vector((s, -0.6, -0.4)))
        pose[f"Hand.{side}"] = turned(-10)
    legs(pose, {"L": (Vector((0.19, 0.14, 0.06)), 0), "R": (Vector((-0.19, 0.14 + 0.045 * low, -0.10)), 24 * low)})
    return pose


def eat(t):
    """He holds the bowl in front of his belly, takes two big bites and enjoys it."""
    up = key(t, (0, 0), (0.12, 1), (0.9, 1), (1, 0))  # Bowl and spoon in front of him.
    bite = max(key(t, (0.2, 0), (0.3, 1), (0.36, 1), (0.45, 0)), key(t, (0.5, 0), (0.6, 1), (0.66, 1), (0.75, 0)))
    happy = key(t, (0.68, 0), (0.78, 1), (0.88, 1), (1, 0))
    chew = math.sin(math.tau * 14 * t) * key(t, (0.34, 0), (0.38, 1), (0.66, 1), (0.86, 0))
    pose = {"move": Vector((0, -0.025 - 0.01 * happy, 0)), "Hips": turned(1)}
    pose["Chest"] = turned(2 * up + 3 * bite - 5 * happy)
    pose["Head"] = turned(7 * up + 5 * bite - 16 * happy, 0, 5 * happy * math.sin(math.tau * 5 * t))
    pose["Beard"] = turned(-4 * up + 3 * chew)
    pose["Pack"] = turned(-1.5 * bite + 2 * happy)
    rest = lambda s: Vector((s * 0.40, 0.70, 0.10))
    flat = turned(-90)
    second = limb(pose, "L", ("Arm", "Forearm"), [SHOULDER, ELBOW, WRIST], rest(1).lerp(Vector((0.17, 0.99, 0.37)), up), Vector((1, -0.9, -0.3)))
    pose["Hand.L"] = Quaternion().slerp(second.inverted() @ flat, up)
    # The spoon: from the bowl to his mouth and back.
    dip, mouth = Vector((0.9, -0.55, 0.2)), Vector((0.85, 0.35, -0.4))
    handle = dip.lerp(mouth, bite).normalized()
    ahead = Vector((0, 0, 1))
    ahead = (ahead - handle * ahead.dot(handle)).normalized()
    turn = Matrix((handle.cross(ahead), handle, ahead)).transposed().to_quaternion()
    fist = Vector((-0.10, 1.17, 0.47)).lerp(Vector((-0.17, 1.33, 0.40)), bite)
    wrist = fist + turn @ (mirror(WRIST, -1) - GRIP)
    second = limb(pose, "R", ("Arm", "Forearm"), [mirror(p, -1) for p in (SHOULDER, ELBOW, WRIST)], rest(-1).lerp(wrist, up), Vector((-1, -0.7, -0.2)))
    pose["Hand.R"] = Quaternion().slerp(second.inverted() @ turn, up)
    legs(pose, {"L": (Vector((0.175, 0.14, 0.04)), 0), "R": (Vector((-0.175, 0.14, -0.02)), 0)})
    return pose


def drink(t):
    """He holds his mug by the ear, straight up in front of him, and takes two sips.
    The mug itself is in player.gd, next to his right fist."""
    up = key(t, (0, 0), (0.14, 1), (0.9, 1), (1, 0))
    sip = max(key(t, (0.2, 0), (0.31, 1), (0.39, 1), (0.48, 0)), key(t, (0.52, 0), (0.62, 1), (0.72, 1), (0.8, 0)))
    happy = key(t, (0.76, 0), (0.83, 1), (0.9, 1), (1, 0))
    pose = {"move": Vector((0, -0.02 - 0.01 * happy, 0)), "Hips": turned(1)}
    pose["Chest"] = turned(1.5 * up - 3 * sip - 3 * happy)
    pose["Head"] = turned(4 * up - 9 * sip - 8 * happy, 0, 5 * happy * math.sin(math.tau * 4 * t))
    pose["Beard"] = turned(-3 * up + 3 * sip)
    pose["Pack"] = turned(1.5 * sip + 2 * happy)
    arm(pose, "L", 4, 3, 16, 6)
    # The mug stands straight, and only leans to his mouth when he sips.
    straight, leaning = Vector((0, 1, 0.05)), Vector((0.06, 0.74, -0.68))
    axis = straight.lerp(leaning, sip).normalized()
    ahead = Vector((0, 0, 1))
    ahead = (ahead - axis * ahead.dot(axis)).normalized()
    turn = Matrix((axis.cross(ahead), axis, ahead)).transposed().to_quaternion()
    fist = Vector((-0.19, 1.10, 0.43)).lerp(Vector((-0.15, 1.36, 0.395)), sip)
    wrist = fist + turn @ (mirror(WRIST, -1) - GRIP)
    second = limb(pose, "R", ("Arm", "Forearm"), [mirror(p, -1) for p in (SHOULDER, ELBOW, WRIST)], Vector((-0.40, 0.70, 0.10)).lerp(wrist, up), Vector((-1, -0.7, -0.2)))
    pose["Hand.R"] = Quaternion().slerp(second.inverted() @ turn, up)
    legs(pose, {"L": (Vector((0.175, 0.14, 0.04)), 0), "R": (Vector((-0.175, 0.14, -0.02)), 0)})
    return pose


def spy(t):
    """He squats behind something and holds his camera ready in front of his face."""
    breath = wave(t, 2)
    peek = key(t, (0.3, 0), (0.4, 1), (0.6, 1), (0.7, 0))
    pose = {"move": Vector((0, -0.25 + 0.05 * peek - 0.006 * breath, -0.04)), "Hips": turned(14)}
    pose["Chest"] = turned(4 - 1.2 * breath)
    pose["Head"] = turned(-14 - 4 * peek + breath, 4 * wave(t, 1))
    pose["Beard"] = turned(-10)
    pose["Pack"] = turned(-2)
    for side, s in (("L", 1), ("R", -1)):
        second = limb(pose, side, ("Arm", "Forearm"), [mirror(p, s) for p in (SHOULDER, ELBOW, WRIST)], Vector((s * 0.11, 1.24, 0.43)), Vector((s, -0.9, 0)))
        pose[f"Hand.{side}"] = second.inverted() @ turned(-90)
    legs(pose, {"L": (Vector((0.19, 0.14, 0.08)), 0), "R": (Vector((-0.19, 0.19, -0.10)), 26)})
    return pose


# Name, seconds and function. One round of the walk and run is two steps and
# lasts one second here. Godot plays them faster, to match his speed.
MOVES = [("idle", 6.0, idle), ("walk", 1.0, walk), ("run", 1.0, run), ("spy", 6.0, spy)]
# These play once.
ACTIONS = [("chop", 0.9, chop), ("tend", 1.8, tend), ("eat", 3.0, eat), ("drink", 3.0, drink)]
FPS = 30


# --- Putting it together ---------------------------------------------------

def to_blender(p):
    return Vector((p[0], -p[2], p[1]))


def make_bones():
    data = bpy.data.armatures.new("Bones")
    rig = bpy.data.objects.new("Bones", data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (parent, a, b) in BONES.items():
        bone = data.edit_bones.new(name)
        bone.head, bone.tail = to_blender(a), to_blender(b)
        if parent:
            bone.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def animate(rig, name, seconds, move, again=True):
    action = bpy.data.actions.new(name + "-loop" if again else name)  # Godot repeats names with -loop.
    action.use_fake_user = True
    rig.animation_data_create().action = action
    frames = round(seconds * FPS)
    last = {}
    for f in range(frames + 1):
        pose = move(f / frames % 1.0 if again else f / frames)
        for bone in rig.pose.bones:
            bone.rotation_mode = "QUATERNION"
            q = pose.get(bone.name, Quaternion())
            rest = bone.bone.matrix_local.to_quaternion()
            turn = Quaternion((q.w, q.x, -q.z, q.y))
            local = rest.inverted() @ turn @ rest
            if bone.name in last:
                local.make_compatible(last[bone.name])
            last[bone.name] = local.copy()
            bone.rotation_quaternion = local
            bone.keyframe_insert("rotation_quaternion", frame=f)
            if bone.name == "Hips":
                bone.location = rest.inverted() @ to_blender(pose["move"])
                bone.keyframe_insert("location", frame=f)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS
    m = Figure("vacation_guy", 21)
    for piece in (body, limbs, head, backpack):
        piece(m)
    rig = make_bones()
    figures = [m, Figure("axe", 22)] + [Figure(f"log_{i + 1}", 23 + i) for i in range(3)]
    axe(figures[1])
    for i in range(3):
        carried(figures[2 + i], i)
    figures.append(Figure("meal", 26))
    meal(figures[-1])
    figures.append(Figure("big_pack", 27))
    big_pack(figures[-1])
    figures.append(Figure("camera", 28))
    camera(figures[-1])
    parts = []
    for figure in figures:
        weights = figure.weights
        obj = figure.save(export=False)
        obj["kinds"] = [kind for kind, data in figure.pieces]
        paint_guy.PIECES[figure.name] = [data for kind, data in figure.pieces]
        for name in BONES:
            obj.vertex_groups.new(name=name)
        for i, shares in enumerate(weights):
            for bone, share in shares.items():
                if share > 0:
                    obj.vertex_groups[bone].add([i], share, "REPLACE")
        obj.parent = rig
        obj.modifiers.new("Bones", "ARMATURE").object = rig
        parts.append(obj)
    logs = [o for o in parts if o.name.startswith("log_")]
    paint_guy.paint([o for o in parts if o not in logs[1:]], [(o, logs[0]) for o in logs[1:]],
                    os.path.join(HERE, "..", "godot", "assets", "textures", "guy_paint.png"))
    for name, seconds, move in MOVES:
        animate(rig, name, seconds, move)
    for name, seconds, move in ACTIONS:
        animate(rig, name, seconds, move, again=False)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    rig.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "vacation_guy.glb"), use_selection=True, export_yup=True,
                              export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True,
                              export_vertex_color="NONE")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "vacation_guy.blend"), compress=True)


if __name__ == "__main__":
    main()
