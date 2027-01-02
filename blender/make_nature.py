"""Makes the painted trees, plants, rocks and camp things, and saves them as .glb.

Run from the repo root, after paint_nature.py (needs bpy, or Blender itself):
    python3 blender/make_nature.py
Add names, such as "pine_a tent", to make only those.

Every face shows a piece of nature_paint.png. The camp things and the small things in
the forest have the shape that make_models.py gives them. The trees, bushes, ferns,
grass and rocks are made here.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_models as old
from make_models import *
from paint_nature import TILES

AS_PAINTED = "#bcbcbc"  # The color of the picture stays as it is.
WIDE, HIGH = 2048, 1024
# What a color is made of. Everything else is smooth paint.
KIND = {BARK: "bark", BARK_DARK: "bark", WOOD: "plank", WOOD_DARK: "plank", WOOD_CUT: "plank", MOSS: "moss", "#5c7a40": "moss", ROCK: "rock",
        "#1f1a19": "soot", "#2b2523": "soot", "#5d5852": "soot", "#8a4a28": "end", CANVAS: "canvas", "#cdb27a": "canvas", "#cfb67e": "canvas", "#e9d4a0": "canvas", "#f0dcab": "canvas", "#c2a66e": "canvas",
        "#6b4a38": "bark", "#7a4a33": "bark", "#6a4030": "bark", "#5c382a": "bark", "#5a4030": "bark", "#87918c": "rock", "#7d8894": "rock", "#939d98": "rock", "#75827f": "rock",
        "#34503c": "leaves", "#3e5a3f": "leaves", "#4a4a38": "leaves", "#3c6b4b": "bough",
        "#c08a55": "plank", "#b27f4e": "plank", "#cb9862": "plank", "#b98650": "plank"}
# These pieces of the picture have their own colors already.
IN_COLOR = {"bark", "moss_log", "moss_rock", "rock", "soot", "moss"}

# These are lighter than the picture, so they are easy to see.
LIGHTER = {"#939d98": "#e4e2d8", "#87918c": "#d2d2ca"}
FIRE_STONE = {"#7d8894": "#cbc5bb"}  # Warm grey, because the light in the morning is blue.


class Painted(Model):
    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.uvs = self.bm.loops.layers.uv.new("UVMap")
        self.dice = random.Random(3)  # For the paint, so the shapes stay the same as before.

    def add(self, points, faces, uvs, color, mat="Paint", vary=0.05, fix=False):
        """Faces with their place in the picture, in pixels."""
        mat = self.mat if mat == "Paint" else mat
        if mat not in self.materials:
            self.materials.append(mat)
        verts = [self.bm.verts.new((p[0], -p[2], p[1])) for p in points]
        made = []
        for f, uv in zip(faces, uvs):
            face = self.bm.faces.new([verts[i] for i in f])
            face.material_index = self.materials.index(mat)
            made.append(face)
            k = 1 + self.rnd.uniform(-vary, vary)
            for n, (loop, q) in enumerate(zip(face.loops, uv)):
                c = color[f[n]] if isinstance(color, list) else color
                loop[self.uvs].uv = (q[0] / WIDE, 1 - q[1] / HIGH)
                loop[self.paint] = rgb(c, k)
        if fix:
            bmesh.ops.recalc_face_normals(self.bm, faces=made)

    def place(self, pts, kind):
        """Where a flat face lies in the picture. The grain follows its longest side."""
        pts = [Vector(p) for p in pts]
        n = sum((pts[i].cross(pts[(i + 1) % len(pts)]) for i in range(len(pts))), Vector())
        n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))
        up = Vector((0, 0, -1)) if abs(n.y) > 0.9 else Vector((0, 1, 0))
        right = up.cross(n).normalized()
        if kind in ("plank", "bark"):
            long = max((pts[(i + 1) % len(pts)] - pts[i] for i in range(len(pts))), key=lambda v: v.length).normalized()
            right = long if kind == "plank" else long.cross(n)
        top = n.cross(right)
        if top.dot(up) < 0:
            top, right = -top, -right
        us, vs = [p.dot(right) for p in pts], [-p.dot(top) for p in pts]
        u0, v0, wide, high = min(us), min(vs), max(us) - min(us) + 1e-6, max(vs) - min(vs) + 1e-6
        x, y, w, h = self.dice.choice(TILES[kind])
        # A tile is this many meters wide. Small things show a part of it.
        size = {"plank": 2.0, "bark": 1.6, "canvas": 2.4, "rock": 1.2, "leaves": 0.9}.get(kind, 0.7)
        part_w = min(1, max(0.1, wide / size))
        part_h = 1 if kind in ("plank", "canvas") else min(1, max(0.1, high / size * w / h))
        off_w, off_h = self.dice.uniform(0, 1 - part_w), self.dice.uniform(0, 1 - part_h)
        m = 2
        return [(x + m + (off_w + (u - u0) / wide * part_w) * (w - 2 * m), y + m + (off_h + (v - v0) / high * part_h) * (h - 2 * m)) for u, v in zip(us, vs)]

    def part(self, points, faces, color, mat="Paint", vary=0.05, fix=True, glow=False, kind=None):
        """Like in make_models.py, but every face also gets its paint."""
        points = [Vector(p) for p in points]
        for f in faces:
            pts = [points[i] for i in f]
            middle = sum(pts, Vector()) / len(pts)
            n = sum((pts[i].cross(pts[(i + 1) % len(pts)]) for i in range(len(pts))), Vector())
            c = color(middle, n.normalized().y if n.length > 1e-9 else 1) if callable(color) else color
            k = kind or KIND.get(c, "plain")
            self.add(pts, [range(len(f))], [self.place(pts, k)], LIGHTER.get(c, AS_PAINTED) if k in IN_COLOR else c, mat, vary)
        if fix:
            bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts[-sum(len(f) for f in faces):], dist=1e-5)
            self.bm.faces.ensure_lookup_table()
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[-len(faces):])

    def lump(self, at, size, color, rough=0.12, detail=1, flat=None, mat="Paint", vary=0.05, kind=None, **kw):
        c = color if isinstance(color, str) else None
        kind = kind or KIND.get(c, None if c else "moss_rock" if size[1] > 0.3 else "rock")
        if kind not in ("rock", "moss_rock", "leaves"):
            return super().lump(at, size, color, rough, detail, flat, mat=mat, vary=vary)
        if kind == "leaves":  # Each face shows its own bunch of leaves.
            super().lump(at, size, color, rough, detail, flat, mat=mat, vary=vary, kind=kind)
            self.bm.faces.ensure_lookup_table()
            for face in self.bm.faces[-20 * 4 ** (detail - 1):]:
                face.smooth = True
            return
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=detail, radius=1)
        pts, looks = [], []
        for v in tmp.verts:
            k = 1 + self.rnd.uniform(-rough, rough)
            p = Vector((v.co.x * size[0] * k, v.co.z * size[1] * k, v.co.y * size[2] * k)) + Vector(at)
            if flat is not None:
                p.y = max(p.y, flat)
            pts.append(p)
            looks.append((v.co.x, v.co.z, v.co.y))
        x, y, w, h = self.dice.choice(TILES[kind])
        turn = self.dice.uniform(0, math.tau)
        # A small stone shows only a part of the picture, or the cracks get too thin.
        part = 0.4 if kind == "rock" and max(size) < 0.3 else 1
        left = self.dice.uniform(0, 1 - part)
        faces, uvs = [], []
        for f in tmp.faces:
            f = [v.index for v in f.verts]
            around = [math.atan2(looks[i][2], looks[i][0]) + turn for i in f]
            first = next((a for a, i in zip(around, f) if abs(looks[i][1]) < 0.99), 0)
            uv = []
            for a, i in zip(around, f):
                a = first + (a - first + math.pi) % math.tau - math.pi
                down = math.acos(max(-1, min(1, looks[i][1]))) / math.pi
                if abs(looks[i][1]) > 0.99:  # The very top has no side of its own.
                    sides = [first + (b - first + math.pi) % math.tau - math.pi for b, j in zip(around, f) if j != i]
                    a = sum(sides) / len(sides)
                # There and back again, so there is no seam.
                wave = abs((a / math.pi) % 2 - 1)
                uv.append((x + 3 + (left + wave * part) * (w - 6), y + 3 + min(1, down / 0.72) * (h - 6)))
            if kind == "moss_rock" and sum(looks[i][1] for i in f) / 3 > 0.8:
                # On top, the moss is seen from above.
                mx, my, mw, mh = TILES["moss"][0]
                uv = [(mx + mw * (0.5 + 0.7 * looks[i][0]), my + mh * (0.5 + 0.7 * looks[i][2])) for i in f]
            faces.append(f)
            uvs.append(uv)
        tmp.free()
        self.add(pts, faces, uvs, FIRE_STONE.get(c, AS_PAINTED), mat, vary, fix=True)

    def pole(self, a, b, r0, r1, color, n=7, end=None, wobble=0.0, mat="Paint", vary=0.05, kind=None, **kw):
        a, b = Vector(a), Vector(b)
        kind = kind or KIND.get(color, "plain")
        axis, long = (b - a).normalized(), (b - a).length
        side = axis.cross(Vector((0, 0, 1) if abs(axis.z) < 0.9 else (1, 0, 0))).normalized()
        other = axis.cross(side)
        if kind == "moss_log":  # Its moss is in the middle of the picture, so that has to be on top.
            side, other = -Vector((0, 1, 0)), axis.cross(-Vector((0, 1, 0))).normalized()
        x, y, w, h = self.dice.choice(TILES[kind])
        along_x = kind in ("plank", "moss_log")
        # How much of the tile it shows: along, and around.
        far = min(1, long / {"bark": 1.6, "plank": 2.0, "moss_log": 0.1}.get(kind, 0.7))
        round_ = 1 if kind in ("plank", "moss_log") else min(1, max(0.15, math.tau * max(r0, r1) / 1.6))
        off, off_round = self.dice.uniform(0, 1 - far), self.dice.uniform(0, 1 - round_)

        def spot(t, v):
            t, v = off + t * far, off_round + v * round_
            return (x + 2 + t * (w - 4), y + 2 + v * (h - 4)) if along_x else (x + 2 + v * (w - 4), y + h - 2 - t * (h - 4))
        rings = []
        for c, r in ((a, r0), (b, r1)):
            rings += [c + (side * math.cos(math.tau * i / n) + other * math.sin(math.tau * i / n)) * r * (1 + self.rnd.uniform(-wobble, wobble)) for i in range(n)]
        faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        uvs = [[spot(0, i / n), spot(0, (i + 1) / n), spot(1, (i + 1) / n), spot(1, i / n)] for i in range(n)]
        paint = AS_PAINTED if kind in IN_COLOR else color
        self.add(rings, faces, uvs, paint, mat, vary, fix=False)
        ex, ey, ew, eh = TILES["end" if end else kind][0]
        for start in (0, n):
            rim = [(ex + ew / 2 + ew * 0.46 * math.cos(math.tau * i / n), ey + eh / 2 + eh * 0.46 * math.sin(math.tau * i / n)) for i in range(n)]
            ring = rings[start:start + n]
            self.add(ring if start else ring[::-1], [range(n)], [rim if start else rim[::-1]], end or paint, mat, vary)


# --- Trees and plants -------------------------------------------------------

def mix(a, b, t):
    """A color in between two others."""
    return "#" + "".join("%02x" % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))


def trunk(m, height, r0, turn=0.0):
    """A trunk with roots. You only see its lowest part well."""
    low = min(height, 1.6)
    m.pole((0, -0.1, 0), (0, low, 0), r0, r0 * 0.8, BARK, n=7, wobble=0.08)
    if height > low:
        m.pole((0, low, 0), (0, height, 0), r0 * 0.8, 0.05, BARK, n=5)
    for i in range(4):
        t = math.tau * i / 4 + m.rnd.uniform(-0.3, 0.3) + turn
        out = r0 * m.rnd.uniform(2.0, 2.6)
        m.pole((math.cos(t) * r0 * 0.3, r0 * 1.7, math.sin(t) * r0 * 0.3), (math.cos(t) * out, -0.08, math.sin(t) * out), r0 * 0.62, r0 * 0.2, BARK, n=4)


def layer(m, n, c, top, low, tall, wide, base, tip):
    """One layer of a tree: n boughs that hang down around the middle c."""
    r = m.rnd
    turn = r.uniform(0, math.tau)
    light = mix(base, tip, 0.45)
    for i in range(n):
        x, y, w, h = r.choice(TILES["bough"])
        mid = turn + math.tau * (i + r.uniform(-0.12, 0.12)) / n
        out, drop = wide * r.uniform(0.92, 1.12), r.uniform(0.04, 0.16) * tall
        half = math.pi / n
        # Around the edge: a notch, a side point, a small notch, the big point and back.
        rim = [(-1.12, 0.66, -0.13), (-0.62, 0.9, 0.01), (-0.36, 0.8, -0.07), (0, 1, 1), (0.36, 0.8, -0.07), (0.62, 0.9, 0.01), (1.12, 0.66, -0.13)]
        pts, uv = [top], [(x + w / 2, y + 2)]
        for a, far, d in rim:
            t = mid + a * half
            far *= out * (r.uniform(0.95, 1.05) if a else 1)
            pts.append(c + Vector((math.cos(t) * far, low - (drop if d == 1 else d * tall), math.sin(t) * far)))
            uv.append((x + 3 + (a / 1.12 + 1) / 2 * (w - 6), y + (0.985 if a == 0 else 0.93 if abs(a) == 0.62 else 0.8) * h))
        # The crest of the bough lies higher than its sides, so it catches the light.
        crest = top.lerp(pts[4], 0.62) + Vector((0, 0.05 * tall, 0))
        pts.append(crest)
        uv.append((x + w / 2, y + 0.6 * h))
        shade = mix(base, "#16302c", 0.25)
        colors = [shade] + [shade if abs(a) > 1 else light if a == 0 else base for a, _, _ in rim] + [base]
        faces = [(0, 2, 1), (0, 8, 2), (8, 3, 2), (8, 4, 3), (8, 5, 4), (8, 6, 5), (0, 6, 8), (0, 7, 6)]
        m.add(pts, faces, [[uv[j] for j in f_] for f_ in faces], colors, vary=0.06)


def pine(name, seed, height, radius, tiers, bare, greens, boughs=8):
    """The same tree as before: as tall, as wide and with as many layers. Every layer now
    hangs down in boughs, with points on their sides."""
    m = Painted(name, seed, "Leaves")
    r = m.rnd
    trunk(m, height * 0.7, 0.055 * height ** 0.75 + 0.06)
    lean = Vector((r.uniform(-0.12, 0.12), 0, r.uniform(-0.12, 0.12)))
    for k in range(tiers):
        f = k / (tiers - 1)
        low = height * (bare + (0.86 - bare) * f)
        tall = height * (1 - bare) / tiers * (1.9 if k < tiers - 1 else 1.5)
        wide = radius * (1 - f * 0.78) * r.uniform(0.95, 1.07)
        n = max(5, boughs - (k >= tiers - 2) - 2 * (k == tiers - 1))
        c = lean * f
        # Darker at the bottom of the tree, and light on the points.
        layer(m, n, c, c * 1.1 + Vector((0, min(low + tall, height), 0)), low, tall, wide, greens[min(int(f * len(greens)), len(greens) - 1)], greens[-1])
    return m


def bush(name, seed, colors):
    """As big as before, with loose leaves around it."""
    m = Painted(name, seed, "Leaves")
    r = m.rnd
    for i in range(4):
        t = math.tau * i / 4 + r.uniform(-0.4, 0.4)
        s = r.uniform(0.34, 0.5)
        m.lump((math.cos(t) * 0.36, s * 0.7, math.sin(t) * 0.3), (s, s * 0.85, s), colors[i % 2], 0.14, flat=0, kind="leaves")
    m.lump((0, 0.6, 0), (0.5, 0.42, 0.46), colors[2], 0.14, kind="leaves")
    for i in range(22):
        t, up = r.uniform(0, math.tau), r.uniform(0.15, 1.05)
        far = 0.74 * (1 - max(0, up - 0.35) ** 2 * 1.2)
        a = Vector((math.cos(t) * far * 0.85, up, math.sin(t) * far * 0.8))
        d = Vector((math.cos(t), r.uniform(-0.1, 0.5), math.sin(t))) * 0.24
        m.blade_leaf(a, a + d, 0.075, mix(colors[2], "#9ab868", r.uniform(0.1, 0.6)))
    return m


def blade_leaf(m, a, b, wide, color, bend=0.03):
    """One leaf with a fold in the middle: one half is light, the other dark."""
    a, b = Vector(a), Vector(b)
    d = b - a
    side = Vector((-d.z, 0, d.x)).normalized() * wide
    mid = a + d * 0.45 + Vector((0, bend, 0))
    x, y, w, h = TILES["plain"][0]
    pts = [a, mid + side, b, mid - side, mid + Vector((0, bend, 0))]
    uv = [(x + w * (0.3 + 0.4 * (i % 2)), y + h * (0.3 + 0.1 * i)) for i in range(5)]
    light, dark = mix(color, "#cfe08a", 0.18), mix(color, "#16302c", 0.28)
    for f, c in (((0, 1, 4), light), ((1, 2, 4), light), ((0, 4, 3), dark), ((4, 2, 3), dark)):
        m.add([pts[i] for i in f], [range(3)], [[uv[i] for i in f]], c)


Painted.blade_leaf = blade_leaf


def fern(name, seed, color):
    """A sword fern: fronds that bend over, with teeth on both sides."""
    m = Painted(name, seed, "Leaves")
    r = m.rnd
    n, teeth = 9, 5
    x, y, w, h = TILES["plain"][0]
    for i in range(n):
        t = math.tau * i / n + r.uniform(-0.2, 0.2)
        long, high = r.uniform(0.55, 0.82), r.uniform(0.3, 0.46)
        d = Vector((math.cos(t), 0, math.sin(t)))
        side = Vector((-d.z, 0, d.x))
        at = lambda q: d * long * q + Vector((0, high * math.sin(min(1, q * 1.15) * math.pi * 0.78) - 0.03, 0))
        tone = mix(color, "#8aa84f", r.uniform(0, 0.4))
        for s in (-1, 1):
            shade = mix(tone, "#d3dc84", 0.22) if s * d.x > 0 else mix(tone, "#16302c", 0.25)
            for k in range(teeth):
                q0, q1 = 0.12 + 0.88 * k / teeth, 0.12 + 0.88 * (k + 1) / teeth
                wide = 0.15 * math.sin(math.pi * min(0.94, 0.22 + 0.74 * q0))
                tip = at(min(1, q1 + 0.06)) + side * s * wide + Vector((0, -0.03, 0))
                low, high_c = mix(shade, "#16302c", 0.35 * (1 - q0)), mix(shade, "#d3dc84", 0.2 * q1)
                m.add([at(q0), at(q1), tip], [(0, 1, 2)], [[(x + w * (0.2 + 0.1 * k), y + 20), (x + w * (0.3 + 0.1 * k), y + 20), (x + w * (0.3 + 0.1 * k), y + 90)]], [low, shade, high_c], vary=0.07)
    return m


def grass(name, seed, color):
    """A tuft of bent blades: dark in the middle, light at the points."""
    m = Painted(name, seed, "Leaves")
    r = m.rnd
    x, y, w, h = TILES["plain"][0]
    for i in range(9):
        t = math.tau * i / 9 + r.uniform(-0.3, 0.3)
        d, far = Vector((math.cos(t), 0, math.sin(t))), r.uniform(0.1, 0.24)
        side, high = Vector((-d.z, 0, d.x)) * 0.03, r.uniform(0.2, 0.42) * (1.25 - far)
        o = d * r.uniform(0.01, 0.07)
        mid, tip = o + d * far * 0.4 + Vector((0, high * 0.68, 0)), o + d * far + Vector((0, high, 0))
        uv = [(x + 30 + 20 * i, y + 200), (x + 50 + 20 * i, y + 200), (x + 50 + 20 * i, y + 120), (x + 30 + 20 * i, y + 120), (x + 40 + 20 * i, y + 40)]
        low, high_c = mix(color, "#1d3a2c", 0.55), mix(color, "#c3cf72", r.uniform(0.25, 0.7))
        m.add([o - side, o + side, mid + side * 0.9, mid - side * 0.9, tip], [(0, 1, 2, 3), (3, 2, 4)], [[uv[j] for j in f] for f in ((0, 1, 2, 3), (3, 2, 4))], [low, low, color, color, high_c])
    return m


def rock(name, seed, size, moss):
    m = Painted(name, seed)
    m.lump((0, size[1] * 0.45, 0), size, ROCK, 0.15, detail=2 if moss else 1, flat=-0.05, vary=0.06, kind="moss_rock" if moss else "rock")
    return m


def stump(name):
    m = Painted(name, 5)
    m.pole((0, -0.05, 0), (0, 0.5, 0), 0.42, 0.32, BARK, n=9, end=WOOD_CUT, wobble=0.06)
    for i in range(6):
        t = math.tau * i / 6 + 0.3
        m.pole((math.cos(t) * 0.2, 0.3, math.sin(t) * 0.2), (math.cos(t) * 0.7, -0.06, math.sin(t) * 0.7), 0.15, 0.04, BARK, n=5)
    return m


def fallen_log(name):
    m = Painted(name, 6)
    m.pole((-1.7, 0.3, 0.1), (1.6, 0.27, -0.08), 0.34, 0.27, BARK, n=10, end=WOOD_CUT, wobble=0.05, kind="moss_log")
    m.pole((0.4, 0.4, 0), (0.7, 0.95, 0.15), 0.08, 0.05, BARK, n=5, end=WOOD_CUT)
    return m


def pine_giant(name):
    """The oldest tree of the forest. You could sleep in the hollow at its foot."""
    m = Painted(name, 48)
    r = m.rnd
    n = 14
    rings = ((-0.1, 2.0), (0.5, 1.55), (1.6, 1.25), (3.2, 1.08), (6.0, 0.85), (10.5, 0.3))
    pts = []
    for y, rad in rings:
        for i in range(n):
            t = math.tau * i / n
            ridge = 1 + (0.14 if i % 2 else -0.06) * (1.3 if y < 1 else 0.7) + r.uniform(-0.03, 0.03)
            pts.append((math.sin(t) * rad * ridge, y, math.cos(t) * rad * ridge))
    m.part(pts, [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(5) for i in range(n)],
           lambda p, up: "#7a4a33" if p.y > 0.6 else "#6a4030", mat="Leaves", vary=0.12)
    # Roots that crawl over the ground.
    for i in range(9):
        t = math.tau * (i + 0.5) / 9
        long = r.uniform(2.6, 3.5)
        mid = Vector((math.sin(t + 0.12) * 2.1, 0.22, math.cos(t + 0.12) * 2.1))
        m.pole((math.sin(t) * 1.2, 0.85, math.cos(t) * 1.2), mid, 0.42, 0.24, "#6a4030", n=6, mat="Leaves", vary=0.1)
        m.pole(mid, (math.sin(t - 0.08) * long, -0.08, math.cos(t - 0.08) * long), 0.24, 0.07, "#5c382a", n=6, mat="Leaves", vary=0.1)
    # The hollow, on the side of the camera.
    door = [(-0.62, 0.02), (-0.66, 0.7), (-0.42, 1.35), (0.05, 1.75), (0.45, 1.3), (0.62, 0.65), (0.6, 0.02)]
    lean = lambda y: 1.86 - 0.36 * min(y, 1.6)
    m.part([(x * 1.22, y * 1.1, lean(y) - 0.02) for x, y in door], [tuple(range(7))], "#4a2b20", mat="Leaves", fix=False)
    m.part([(x, y, lean(y) + 0.03) for x, y in door], [tuple(range(7))], "#1d120e", mat="Leaves", fix=False, vary=0)
    for x, y, z, s in ((-1.25, 0.55, 0.95, 0.4), (1.3, 0.8, 0.6, 0.34), (0.9, 0.35, 1.5, 0.3)):
        m.lump((x, y, z), (s, s * 0.45, s * 0.7), MOSS, 0.15, mat="Leaves")
    for x, y in ((-0.98, 2.2), (-0.8, 2.6), (-1.02, 2.95)):
        m.lump((x, y, 0.72), (0.3, 0.06, 0.22), "#d9a066", 0.08, mat="Leaves")
    for a, y in ((0.9, 3.6), (4.2, 3.2), (2.6, 4.1)):
        m.pole((math.sin(a) * 0.9, y, math.cos(a) * 0.9), (math.sin(a) * 2.3, y + 0.5, math.cos(a) * 2.3), 0.16, 0.05, BARK_DARK, n=5, mat="Leaves")
    greens = ["#25564a", "#2b6150", "#337055", "#468259"]
    tiers = 7
    for k in range(tiers):
        f = k / (tiers - 1)
        low, tall, wide = 4.4 + 7.0 * f, 3.4 - 1.0 * f, 3.9 * (1 - f * 0.76)
        layer(m, 15 if k < 5 else 10, Vector(), Vector((0, low + tall, 0)), low, tall, wide, greens[min(3, int(f * 4))], greens[3])
    return m


BERRY_BUSH = ["#3d7350", "#4a8552", "#5f955a"]
DEEP, FRESH = ["#25564a", "#2f6a52", "#468259"], ["#30664c", "#437d52", "#5d965a"]
MAKERS = {
    "pine_a": lambda n: pine(n, 1, 6.0, 1.75, 5, 0.17, DEEP, 9), "pine_b": lambda n: pine(n, 2, 5.0, 1.6, 4, 0.16, FRESH),
    "pine_c": lambda n: pine(n, 3, 7.4, 1.8, 6, 0.24, DEEP, 9), "pine_small": lambda n: pine(n, 4, 2.6, 0.95, 3, 0.12, ["#5d9148", "#78a84f", "#9cc05e"], 7),
    "bush_a": lambda n: bush(n, 5, ["#37694a", "#437a4c", "#568b53"]), "fern": lambda n: fern(n, 7, "#4f8247"),
    "bush_berry": lambda n: bush(n, 6, BERRY_BUSH), "berries": lambda n: old.berries(n, bush("bush_berry", 6, BERRY_BUSH)),
    "grass": lambda n: grass(n, 8, "#6f9a4b"), "rock_a": lambda n: rock(n, 9, (0.75, 0.6, 0.62), True),
    "rock_b": lambda n: rock(n, 10, (0.45, 0.34, 0.4), False), "stump": stump, "fallen_log": fallen_log, "pine_giant": pine_giant,
}
# These have their shape in make_models.py.
SHAPED = ["mushrooms", "mushrooms_tan", "flowers", "reeds", "old_log", "rock_pile", "standing_stone", "step_stone", "rockslide", "fallen_tree", "brambles", "wood_pile",
        "tent", "tent_things", "tent_cloth", "tent_bag", "tent_deck", "fire_pit", "fire_logs", "cook_pot", "log_bench", "wood_rack", "firewood", "cut_stump",
        "chopping_block", "camp_chair", "cooler", "lantern", "sock_line", "bear_box", "bear_box_big"]


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wanted = sys.argv[1:]
    old.Model = Painted
    for name in SHAPED:
        MAKERS[name] = getattr(old, name)
    for name, make in MAKERS.items():
        if not wanted or name in wanted:
            make(name).save()
