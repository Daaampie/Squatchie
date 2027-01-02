"""Makes The Big Sip: the coffee shop on the map ("coffee_shop") and the room inside ("coffee_inside").

Run from the repo root, after paint_coffee.py (needs bpy and opencv-python-headless):
    python3 blender/make_coffee_shop.py coffee_shop
    python3 blender/make_coffee_shop.py coffee_inside
    python3 blender/make_coffee_shop.py cup
It is painted with the same picture as Bass Squatch. See make_store.py.
"""
from make_store import *

HONEY, TEAL, TEAL_DARK, FOAM = "#c79a63", "#35756b", "#24524b", "#f2e6cb"
BULBS = [-2.9, -2.35, 0.1, 0.72, 1.35, 1.95, 2.55, 3.0]  # Not under the round sign.
SHINGLES = ["#7d4a38", "#8a5440", "#704032", "#93604a"]


def mug(m, x, y, z, color, r=0.075):
    m.pole((x, y, z), (x, y + r * 2.1, z), r * 0.9, r, color, n=10, end="#4a2a1a", kind="skin")
    m.box((x + r * 1.35, y + r * 1.1, z), (r * 0.7, r * 1.1, r * 0.4), color, kind="skin")


def striped_mug(m, x, y, z, r=0.09):
    mug(m, x, y, z, FOAM, r)
    m.pole((x, y + r * 0.9, z), (x, y + r * 1.45, z), r * 0.975, r * 1.0, "#b5372c", n=10, kind="skin")


def big_mug(m, x, y, z, r):
    """The big red mug. Its footprint faces us."""
    h, n = r * 1.9, 16; X, Y, W, H = TILES["bigmug"][0]; at = lambda i: math.tau * i / n
    low, top = [[(x + k * r * math.sin(at(i)), yy, z + k * r * math.cos(at(i))) for i in range(n)] for k, yy in ((0.93, y), (1, y + h))]
    u = lambda i: X + 3 + (0.5 + 0.5 * math.sin(at(i)) * (1 if math.cos(at(i)) > -0.01 else 0.3)) * (W - 6)
    m.add(low + top, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [[(u(i), Y + H - 3), (u(i + 1), Y + H - 3), (u(i + 1), Y + 3), (u(i), Y + 3)] for i in range(n)], "#888888", vary=0, smooth=True, tint=AS_PAINTED)
    m.pole((x, y + h - 0.02, z), (x, y + h + 0.02, z), r * 1.05, r * 1.05, FOAM, n=n, kind="skin", end=FOAM); m.pole((x, y + h, z), (x, y + h + 0.024, z), r * 0.88, r * 0.88, "#5a2f1a", n=n, kind="skin")
    for a, b in ((-0.3, 0.2), (0.25, 0.35), (0.1, -0.3)): m.box((x + a * r, y + h + 0.04, z + b * r), (r * 0.36, r * 0.3, r * 0.34), "#fffaf0", turn=(0, a * 90, 0), kind="skin")
    for p, q in (((0.95, 0.8), (1.42, 0.72)), ((1.42, 0.76), (1.42, 0.3)), ((1.42, 0.34), (0.93, 0.2))): m.pole((x + p[0] * r, y + p[1] * h, z), (x + q[0] * r, y + q[1] * h, z), r * 0.13, r * 0.13, "#b5322a", n=8, kind="skin")


def pie(m, x, y, z, r):
    m.pole((x, y, z), (x, y + r * 0.34, z), r * 0.78, r * 0.98, "#4f7f9a", n=18, kind="skin"); X, Y, W, H = TILES["pie"][0]; k = 24; ring = [math.tau * i / k for i in range(k)]
    edge = [1.1 if i % 2 else 1.03 for i in range(k)]; out = lambda s, yy: [(x + math.cos(a) * r * e * s, yy, z + math.sin(a) * r * e * s) for a, e in zip(ring, edge)]; uv = lambda a, q: (X + W / 2 + W * q * math.cos(a), Y + H / 2 + H * q * math.sin(a))
    low, high = out(1, y + r * 0.3), out(0.9, y + r * 0.46); m.add(high, [range(k - 1, -1, -1)], [[uv(a, 0.42) for a in ring[::-1]]], "#888888", vary=0, tint=AS_PAINTED)
    m.add(low + high, [((i + 1) % k, i, k + i, k + (i + 1) % k) for i in range(k)], [[uv(ring[(i + 1) % k], 0.49), uv(ring[i], 0.49), uv(ring[i], 0.42), uv(ring[(i + 1) % k], 0.42)] for i in range(k)], "#888888", vary=0, tint=AS_PAINTED)


def coffee_shop(name):
    """A small log cabin with a big cup on the roof."""
    m = P(name, 32); U = m.rnd.uniform; w, d = 5.4, 3.4; f = d / 2 + 0.06
    # Stone feet, log walls with pale filling, and shingles.
    m.box((0, 0.12, 0), (w + 0.1, 0.3, d + 0.1), "#5e6664", kind="clean")
    stones(m, -w / 2 - 0.15, w / 2 + 0.15, -0.05, 0.34, d / 2 + 0.06, 0.36, 0.1, kind="stone")
    for s in (-1, 1):
        for i in range(8): m.box((s * (w / 2 + 0.06), 0.14, -d / 2 + 0.2 + i * 0.44), (0.2, 0.36, 0.42), m.rnd.choice(STONES), kind="clean", round=0.045, rough=0.012)
    m.box((0, 1.25, 0), (w - 0.25, 2.3, d - 0.25), "#d9c49c", kind="skin")
    for i in range(7):
        y = 0.45 + i * 0.3
        for z in (-d / 2 + 0.1, d / 2 - 0.1): m.pole((-w / 2 - U(0.18, 0.3), y, z), (w / 2 + U(0.18, 0.3), y + U(-0.015, 0.015), z), 0.155, 0.15, m.rnd.choice([HONEY, "#bd8f58", "#d0a56f"]), rough=0.05, vary=0.07)
        for x in (-w / 2 + 0.1, w / 2 - 0.1): m.pole((x, y + 0.13, -d / 2 - 0.22), (x, y + 0.13, d / 2 + U(0.18, 0.28)), 0.145, 0.145, m.rnd.choice([HONEY, "#b88b55"]), rough=0.05, vary=0.07)
    for s in (-1, 1): m.part([(s * (w / 2 - 0.1), 2.45, -d / 2), (s * (w / 2 - 0.1), 2.45, d / 2), (s * (w / 2 - 0.1), 3.65, 0)], [(0, 1, 2)], "#a87d4e", fix=False, kind="plank")
    y0, y1, ov = 2.42, 3.75, 0.5
    for back in (False, True): shingle_roof(m, -w / 2 - ov, w / 2 + ov, lambda t: (y0 + (y1 - y0) * t, (-1 if back else 1) * (d / 2 + ov) * (1 - t)), SHINGLES, "#4c2c22", back, rows=7)
    m.pole((-w / 2 - ov - 0.08, y1 + 0.05, 0), (w / 2 + ov + 0.08, y1 + 0.05, 0), 0.1, 0.1, LOG_DARK, rough=0.05)
    for s in (-1, 1):
        for zz in (-1, 1): m.pole((s * (w / 2 + ov), y0 - 0.08, zz * (d / 2 + ov + 0.04)), (s * (w / 2 + ov), y1, 0), 0.08, 0.08, HONEY, rough=0.04)
    for i in range(7): x = -w / 2 + 0.1 + i * 0.87; m.pole((x, 2.5, d / 2), (x, 2.3, d / 2 + ov + 0.02), 0.055, 0.055, LOG_DARK)
    # Moss, where the roof stays wet.
    for x, t, s in ((2.5, 0.12, 0.34), (2.75, 0.4, 0.26), (1.9, 0.06, 0.24), (-2.85, 0.75, 0.3), (-2.6, 0.9, 0.24), (0.7, 0.93, 0.28), (1.05, 0.96, 0.2)):
        for k in range(7):
            q, e = t + U(-0.09, 0.09), x + U(-0.9, 0.9) * s; g = U(0.3, 0.6) * s
            m.lump((e, y0 + (y1 - y0) * min(0.99, max(0, q)) + 0.05, (d / 2 + ov) * (1 - min(0.99, max(0, q)))), (g, 0.06, g * 0.8), m.rnd.choice(["#6f8f4a", "#5f7f42", "#86a257"]), 0.25, kind="leaves")
    # The stovepipe, on a little stone foot.
    for k in range(3): m.box((1.7, 3.25 + k * 0.2, -0.3), (0.56, 0.2, 0.5), STONES[k], kind="clean", round=0.04, turn=(0, k * 5, 0))
    m.pole((1.7, 3.8, -0.3), (1.7, 4.45, -0.3), 0.16, 0.16, "#8a8f8b", kind="skin"); m.pole((1.7, 4.02, -0.3), (1.7, 4.07, -0.3), 0.18, 0.18, "#5d625e", kind="skin"); m.pole((1.7, 4.47, -0.3), (1.7, 4.62, -0.3), 0.27, 0.05, "#5d625e", kind="skin")
    # The window: a look inside, with mugs and flowers in front.
    wx, wy, ww, wh = -1.15, 1.3, 2.0, 1.16
    m.box((wx, wy, f - 0.02), (ww + 0.22, wh + 0.2, 0.14), TEAL, kind="plank", round=0.03); m.pic((wx, wy, f + 0.056), (ww, wh), "cafe", mat="Glow", bright=0.7)
    for x in (-ww / 6, ww / 6): m.box((wx + x, wy, f + 0.07), (0.055, wh, 0.05), TEAL, kind="plank")
    m.box((wx, wy - wh / 2 - 0.1, f + 0.22), (ww + 0.4, 0.09, 0.46), HONEY, kind="plank")
    for s in (-1, 1): m.box((wx + s * 0.8, wy - wh / 2 - 0.22, f + 0.1), (0.08, 0.2, 0.2), LOG_DARK)
    sill = wy - wh / 2 - 0.055; big_mug(m, wx - 0.68, sill, f + 0.24, 0.19); striped_mug(m, wx - 0.12, sill, f + 0.26); pie(m, wx + 0.58, sill, f + 0.24, 0.22)
    # The awning, with a wavy edge.
    n = 9; ax, aw = wx - 1.3, 2.6 / n; ay, ey, ez = 2.34, 2.06, f + 0.56
    for i in range(n):
        x = ax + i * aw; c = TEAL if i % 2 == 0 else FOAM
        m.part([(x, ay, f), (x + aw, ay, f), (x + aw, ey, ez), (x, ey, ez)], [(0, 3, 2, 1)], c, fix=False, vary=0.02, kind="cloth")
        m.part([(x, ey, ez), (x + aw, ey, ez), (x + aw, ey - 0.13, ez + 0.01), (x + aw * 0.75, ey - 0.19, ez + 0.01), (x + aw * 0.25, ey - 0.19, ez + 0.01), (x, ey - 0.13, ez + 0.01)], [(0, 5, 4, 3, 2, 1)], c, fix=False, vary=0.02, kind="cloth")
    for s in (-1, 1): m.pole((wx + s * 1.28, 1.95, f), (wx + s * 1.28, ey - 0.02, ez - 0.02), 0.025, 0.025, DARK, kind="skin")
    # The door, with a round window and a lamp next to it.
    dx = 1.45
    m.box((dx, 1.3, f - 0.02), (1.26, 2.08, 0.14), HONEY, kind="plank", round=0.03); m.box((dx, 1.27, f + 0.03), (1.02, 1.92, 0.12), TEAL, kind="plank", round=0.03)
    for k in (-1, 0, 1): m.box((dx + k * 0.33, 1.27, f + 0.08), (0.315, 1.86, 0.05), [TEAL, "#3b8075", "#2f6a61"][k + 1], kind="plank")
    for y in (0.6, 1.95): m.box((dx, y, f + 0.11), (0.94, 0.12, 0.04), TEAL_DARK, kind="plank")
    m.pole((dx, 1.45, f + 0.08), (dx, 1.45, f + 0.13), 0.31, 0.31, HONEY, n=16, kind="plank", end=HONEY); m.pole((dx, 1.45, f + 0.12), (dx, 1.45, f + 0.14), 0.235, 0.235, "#ffd987", n=16, mat="Glow", kind="skin")
    for q in ((0.47, 0.035), (0.035, 0.47)): m.box((dx, 1.45, f + 0.15), (*q, 0.03), HONEY, kind="plank")
    m.pole((dx - 0.4, 1.05, f + 0.17), (dx - 0.4, 1.22, f + 0.17), 0.03, 0.03, MUSTARD, kind="skin")
    lx = 2.35; m.pole((lx, 1.95, f), (lx, 2.02, f + 0.28), 0.025, 0.025, DARK, kind="skin"); m.pole((lx, 1.86, f + 0.28), (lx, 2.0, f + 0.28), 0.13, 0.03, TEAL_DARK, kind="skin"); m.lump((lx, 1.79, f + 0.28), (0.1, 0.11, 0.1), "#ffe0a0", 0.02, mat="Glow")
    # Two worn steps.
    for sw, y, z, h in ((1.5, 0.26, f + 0.28, 0.1), (1.7, 0.09, f + 0.6, 0.12)):
        m.box((dx, y - h / 2 - 0.05, z), (sw - 0.1, 0.14, 0.34), "#5e6664", kind="clean")
        for k in (-0.1, 0.1): m.box((dx, y, z + k), (sw, h, 0.19), m.rnd.choice([WOOD, "#a5703f"]), kind="plank", round=0.025)
    # Little lamps along the edge of the roof.
    z = d / 2 + ov + 0.1; hang = lambda x: 2.36 - 0.1 * abs(math.sin((x + 3.1) / 6.2 * math.pi * 4))
    for i in range(24): x = -3.1 + i * 6.2 / 24; m.pole((x, hang(x), z), (x + 6.2 / 24, hang(x + 6.2 / 24), z), 0.014, 0.014, DARK, kind="skin")
    for x in BULBS: m.pole((x, hang(x) + 0.01, z), (x, hang(x) - 0.07, z), 0.035, 0.045, DARK, kind="skin"); m.lump((x, hang(x) - 0.15, z), (0.085, 0.1, 0.085), "#ffdf96", 0.0, mat="Glow")
    # The big round sign. It leans back a little, so you can read it from above.
    c = Vector((-1.15, 3.12, d / 2 + 0.34)); lean = math.radians(20); front = Vector((0, math.sin(lean), math.cos(lean))); up = Vector((0, math.cos(lean), -math.sin(lean))); right = Vector((1, 0, 0)); r, k = 0.86, 28
    for s in (-1, 1): m.pole((c.x + s * 0.5, 2.62, 1.35), c + right * s * 0.5 - front * 0.06 + up * 0.15, 0.05, 0.05, LOG_DARK); m.pole((c.x + s * 0.5, 2.5, 2.0), c + right * s * 0.5 - up * 0.45 - front * 0.06, 0.05, 0.05, LOG_DARK)
    m.pole(c - front * 0.07, c + front * 0.05, r + 0.04, r + 0.04, TEAL_DARK, n=k, kind="skin")
    X, Y, W, H = TILES["cup"][0]; ring = [math.tau * i / k for i in range(k)]
    m.add([c + front * 0.056 + right * math.cos(a) * r + up * math.sin(a) * r for a in ring], [range(k)], [[(X + W / 2 + W * 0.485 * math.cos(a), Y + H / 2 - H * 0.485 * math.sin(a)) for a in ring]], "#888888", vary=0, tint=AS_PAINTED)
    # Its name, over the door. It leans back in the same way.
    c = Vector((1.5, 2.86, d / 2 + 0.44)); half = (1.3, 0.3); corner = lambda a, b, z=0.0: c + right * a * half[0] + up * b * half[1] + front * z
    m.box(c - front * 0.03, (2.72, 0.72, 0.07), HONEY, turn=(-20, 0, 0), kind="plank", round=0.03); X, Y, W, H = TILES["bigsip"][0]
    m.add([corner(-1, -1, 0.012), corner(1, -1, 0.012), corner(1, 1, 0.012), corner(-1, 1, 0.012)], [range(4)], [[(X + 2, Y + H - 2), (X + W - 2, Y + H - 2), (X + W - 2, Y + 2), (X + 2, Y + 2)]], "#888888", vary=0, tint=AS_PAINTED)
    for s in (-1, 1): m.pole((c.x + s * 0.95, 2.55, 1.75), corner(s * 0.73, 0.2, -0.06), 0.045, 0.045, LOG_DARK)
    # In front: sacks of beans, a barrel with flowers, and the menu.
    for x, z, h, t in ((-2.06, f + 0.44, 0.6, 10), (-1.5, f + 0.48, 0.5, -14)):
        m.box((x, h / 2, z), (0.46, h, 0.34), "#c9a673", turn=(-4, t, 3), kind="cloth", front="sack", round=0.1, taper=0.86); m.lump((x, h + 0.04, z), (0.13, 0.1, 0.1), "#b8925e", 0.15, kind="cloth")
    bx, bz = -2.72, f + 0.34
    for k in range(2): m.pole((bx, k * 0.26, bz), (bx, 0.26 + k * 0.26, bz), (0.24, 0.29)[k], (0.29, 0.24)[k], "#9a6e44", kind="plank")
    for y in (0.1, 0.36): m.pole((bx, y, bz), (bx, y + 0.05, bz), 0.285, 0.285, "#5d625e", kind="skin")
    for i in range(11):
        a = i * 2.4; q = 0.085 * math.sqrt(i); x, z, y = bx + q * math.cos(a), bz + q * math.sin(a), 0.74 + U(0, 0.08) - q * 0.3; m.lump((x, 0.57, z), (0.13, 0.11, 0.13), m.rnd.choice(["#4f7d45", "#5f8f4a"]), 0.2, kind="leaves")
        c = ["#f0b429", "#e0622c", "#fff6e0"][i % 3]; m.lump((x, y, z), (0.085, 0.035, 0.085), c, 0.25, kind="skin"); m.lump((x, y + 0.03, z), (0.032, 0.022, 0.032), "#5a3214" if i % 3 != 2 else "#f0b429", 0, kind="skin")
    mx, mz = 0.36, f + 0.36
    m.box((mx, 0.52, mz - 0.04), (0.74, 1.02, 0.05), HONEY, turn=(-16, 8, 0), kind="plank"); v = Euler((math.radians(-16), math.radians(8), 0), "YXZ")
    pts = []
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q = Vector((a * 0.31, b * 0.45, 0.032)); q.rotate(v); pts.append(q + Vector((mx, 0.52, mz - 0.04)))
    x, y, tw, th = TILES["menu"][0]; m.add(pts, [range(4)], [[(x + 2, y + th - 2), (x + tw - 2, y + th - 2), (x + tw - 2, y + 2), (x + 2, y + 2)]], "#888888", vary=0, tint=AS_PAINTED)
    for s in (-1, 1): m.pole((mx + s * 0.3, 0, mz - 0.42), (mx + s * 0.3, 0.9, mz - 0.2), 0.025, 0.025, HONEY, kind="plank")
    m.finish({"sky": ((1, 1, 1, 1), 1), "ao": True, "size": 1024})


RED, GREEN, GREEN_DARK, AMBER = "#a8332b", "#2f6a5c", "#24524b", "#c08a55"


def pour(m, at, r, name, color="#888888"):
    """A shape of the painted rug on the floor: two straight sides and two round ends."""
    x, y, z = at; n = 14; ring = [(x + r + r * math.sin(math.pi * i / n), z - r * math.cos(math.pi * i / n)) for i in range(n + 1)] + [(x - r - r * math.sin(math.pi * i / n), z + r * math.cos(math.pi * i / n)) for i in range(n + 1)]
    X, Y, W, H = TILES[name][0]; uv = [(X + W / 2 + (a - x) / (2 * r) * (W / 2 - 3), Y + H / 2 + (b - z) / r * (H / 2 - 3)) for a, b in ring]; k = len(ring)
    m.add([(a, y, b) for a, b in ring], [range(k - 1, -1, -1)], [uv[::-1]], color, vary=0, tint=AS_PAINTED)
    m.add([(a, y, b) for a, b in ring] + [(a, 0, b) for a, b in ring], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], [[uv[i], uv[(i + 1) % k], uv[(i + 1) % k], uv[i]] for i in range(k)], color, vary=0, tint=(0.35, 0.35, 0.35, 1))


def window(m, at, size, side=False):
    """A window with the woods behind it. `side` is for the right wall."""
    x, y, z = at; w, h = size; turn = (lambda a, b, c: (x - c, y + b, z + a)) if side else (lambda a, b, c: (x + a, y + b, z + c)); dim = (lambda a, b, c: (c, b, a)) if side else (lambda a, b, c: (a, b, c))
    X, Y, W, H = TILES["woods"][0]; u = [-1, 1] if not side else [-1, 1]
    m.add([turn(a * w / 2, b * h / 2, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [range(4)], [[(X + 2, Y + H - 2), (X + W - 2, Y + H - 2), (X + W - 2, Y + 2), (X + 2, Y + 2)]], "#888888", mat="Window", vary=0, tint=AS_PAINTED)
    for s in (-1, 1): m.box(turn(s * (w / 2 + 0.05), 0, 0.05), dim(0.13, h + 0.24, 0.14), GREEN, kind="plank"); m.box(turn(0, s * (h / 2 + 0.05), 0.05), dim(w + 0.24, 0.13, 0.15), GREEN, kind="plank")
    m.box(turn(0, 0, 0.03), dim(w, 0.05, 0.05), GREEN, kind="plank")
    for k in (-1, 1) if w > 1.6 else (0,): m.box(turn(k * w / 6, 0, 0.03), dim(0.05, h, 0.05), GREEN, kind="plank")
    m.box(turn(0, -h / 2 - 0.15, 0.12), dim(w + 0.4, 0.07, 0.3), AMBER, kind="plank")


def percolator(m, x, y, z, k=1.0):
    m.pole((x, y, z), (x, y + 0.34 * k, z), 0.15 * k, 0.1 * k, "#888888", n=14, label="enamel"); m.pole((x, y + 0.34 * k, z), (x, y + 0.39 * k, z), 0.11 * k, 0.07 * k, TEAL_DARK, n=14, kind="skin"); m.lump((x, y + 0.42 * k, z), (0.03, 0.035, 0.03), DARK, 0)
    m.pole((x - 0.1 * k, y + 0.16 * k, z), (x - 0.23 * k, y + 0.33 * k, z), 0.045 * k, 0.025 * k, TEAL, kind="skin")
    for a, b in (((0.1, 0.32), (0.22, 0.3)), ((0.22, 0.31), (0.2, 0.1)), ((0.2, 0.1), (0.12, 0.08))): m.pole((x + a[0] * k, y + a[1] * k, z), (x + b[0] * k, y + b[1] * k, z), 0.022, 0.022, DARK, kind="skin")


def barista(m, px, pz):
    """Somebody has to make the coffee. Curly hair, a yellow headband and a green apron."""
    skin, hair, shirt = "#a86a45", "#3a241c", "#efe0ba"
    n = len(m.bm.verts); m.pole((px, 0.05, pz), (px, 0.9, pz), 0.2, 0.25, "#4a5a6b", kind="cloth"); m.lump((px, 1.13, pz), (0.31, 0.4, 0.24), shirt, 0, 3, kind="cloth")
    for k in range(4): m.pole((px, 0.98 + k * 0.1, pz), (px, 1.02 + k * 0.1, pz), (0.3, 0.315, 0.3, 0.26)[k], (0.305, 0.315, 0.29, 0.24)[k], RED, n=16, kind="cloth")
    m.box((px, 1.04, pz + 0.235), (0.36, 0.5, 0.06), GREEN, kind="cloth", round=0.03, taper=0.8); m.lump((px, 1.16, pz + 0.27), (0.06, 0.045, 0.015), CREAM, 0); m.box((px, 1.17, pz + 0.285), (0.05, 0.05, 0.01), RED, kind="skin")
    for s in (-1, 1):
        m.pole((px + s * 0.14, 1.28, pz + 0.22), (px + s * 0.1, 1.46, pz + 0.05), 0.02, 0.02, GREEN, kind="skin")
        m.pole((px + s * 0.25, 1.36, pz), (px + s * 0.4, 1.12, pz + 0.12), 0.1, 0.085, shirt, kind="cloth"); m.lump((px + s * 0.4, 1.12, pz + 0.12), (0.087, 0.087, 0.087), RED, 0, kind="cloth"); m.pole((px + s * 0.4, 1.12, pz + 0.12), (px + s * 0.22, 1.18, pz + 0.4), 0.062, 0.052, skin, kind="skin"); m.lump((px + s * 0.19, 1.19, pz + 0.44), (0.07, 0.06, 0.07), skin, 0, 2)
        m.lump((px + s * 0.235, 1.66, pz), (0.045, 0.06, 0.04), skin, 0, 2); m.lump((px + s * 0.14, 1.6, pz + 0.18), (0.055, 0.045, 0.045), "#c4714f", 0, 2); m.pole((px + s * 0.245, 1.59, pz + 0.01), (px + s * 0.245, 1.56, pz + 0.01), 0.022, 0.022, MUSTARD, kind="skin")
        m.lump((px + s * 0.092, 1.68, pz + 0.215), (0.028, 0.04, 0.018), "#2a1a14", 0, 2); m.lump((px + s * 0.092 + 0.01, 1.695, pz + 0.234), (0.009, 0.011, 0.006), "#ffffff", 0); m.pole((px + s * 0.05, 1.765, pz + 0.215), (px + s * 0.14, 1.77, pz + 0.19), 0.013, 0.01, hair, kind="skin")
    m.lump((px, 1.66, pz), (0.235, 0.255, 0.225), skin, 0, 3); m.lump((px, 1.625, pz + 0.23), (0.036, 0.034, 0.036), "#9a5c3a", 0, 2)
    for i in range(6): a, b = [(-0.06 + 0.02 * (i + k)) for k in (0, 1)]; m.pole((px + a, 1.525 + 9 * a * a, pz + 0.207), (px + b, 1.525 + 9 * b * b, pz + 0.207), 0.012, 0.012, "#6b2f24", kind="skin")
    for i in range(26):  # Curls, everywhere but in the face.
        a = i * 2.4; h = 1 - i / 17; q = math.sqrt(max(0, 1 - h * h)); c = (math.cos(a) * q, h, math.sin(a) * q)
        if c[2] > 0.25 and c[1] < 0.55: continue
        m.lump((px + c[0] * 0.25, 1.7 + c[1] * 0.25, pz - 0.05 + c[2] * 0.22), (0.1, 0.1, 0.1), hair, 0.05, 2, kind="fur")
    m.lump((px, 1.98, pz - 0.1), (0.15, 0.13, 0.14), hair, 0.05, 2, kind="fur")
    for i in range(10): a, b = [math.pi * (i + k) / 10 for k in (0, 1)]; f = lambda t: (px + 0.262 * math.cos(t), 1.7 + 0.2 * math.sin(t), pz + 0.13 * math.sin(t) + 0.03); m.pole(f(a), f(b), 0.035, 0.035, MUSTARD, kind="cloth")
    m.bm.verts.ensure_lookup_table()
    for v in m.bm.verts[n:]: v.co.z += 0.13  # On a little step, to look over the counter.


def coffee_inside(name):
    """The room of The Big Sip: 10.4 x 6.5 meters, open at the front like a doll's house."""
    m = P(name, 41); U = m.rnd.uniform; W, B, F, H = 5.2, -3.2, 3.3, 3.0; door = 2.9; rows = 17
    for i in range(rows):
        zz = B + (i + 0.5) * (F - B) / rows; x = -W
        while x < W - 0.01:
            l = min(U(1.6, 3.4), W - x); l = W - x if W - x - l < 0.8 else l
            m.box((x + l / 2, -0.05 + U(-0.006, 0.006), zz), (l - 0.012, 0.1, (F - B) / rows - 0.012), m.rnd.choice(["#b98353", "#ad7949", "#c48d5b", "#a57246", "#b57f50"]), vary=0.07, kind="plank", round=0.012); x += l
    m.box((0, -0.18, 0), (2 * W + 0.5, 0.14, F - B + 0.5), "#3a261b")
    # Log walls with pale filling, and a green beam on top.
    m.box((0, H / 2, B - 0.17), (2 * W + 0.2, H, 0.06), "#c9b899", kind="skin")
    for i in range(9): m.pole((-W - 0.15, 0.16 + i * 0.318, B - 0.1), (W + 0.15, 0.16 + i * 0.318, B - 0.1), 0.152, 0.152, [LOG, "#b58a5c", "#9a6e44"][i % 3], end=LOG_END, vary=0.07, rough=0.05)
    m.box((0, H + 0.0, B + 0.02), (2 * W, 0.26, 0.2), GREEN, kind="plank"); m.box((0, H + 0.2, B - 0.05), (2 * W + 0.5, 0.18, 0.4), HONEY, kind="plank", round=0.04)
    for s in (-1, 1):
        m.box((s * (W + 0.14), 1.0, 0), (0.06, 2.0, 2 * F + 0.2), "#c9b899", kind="skin")
        for i in range(9 if s > 0 else 8):
            far = F + 0.2 + U(0, 0.12) - max(0, i - 5) * 1.1; m.pole((s * (W + 0.1), 0.16 + i * 0.318, B - 0.3 - U(0, 0.12)), (s * (W + 0.1), 0.16 + i * 0.318, far), 0.155, 0.152, [LOG, "#b58a5c", "#9a6e44"][(i + 1) % 3], end=LOG_END, vary=0.07, rough=0.05)
        m.pole((s * (W - 0.02), 0, B + 0.06), (s * (W - 0.02), H, B + 0.06), 0.15, 0.14, LOG_DARK, rough=0.05)
    # The front, with the door at the right: a mat, two posts and the steps down.
    for a, b in ((-W - 0.2, door - 0.85), (door + 0.85, W + 0.2)): m.pole((a, 0.13, F), (b, 0.13, F), 0.15, 0.15, LOG, end=LOG_END, rough=0.05)
    for s in (-1, 1): m.box((door + s * 0.82, 0.3, F), (0.24, 0.7, 0.26), GREEN, kind="plank", round=0.03); m.box((door + s * 0.82, 0.68, F), (0.3, 0.08, 0.32), HONEY, kind="plank")
    for k in range(2): m.box((door, -0.08 - k * 0.14, F + 0.3 + k * 0.32), (1.5, 0.1, 0.34), AMBER, kind="plank")
    m.box((door, 0.02, F - 0.55), (1.3, 0.05, 0.76), "#6d7a3c", kind="leather"); m.pic((door, 0.05, F - 0.55), (1.22, 0.7), "mat", face="y")
    # Little lamps along the beam.
    hang = lambda x: 2.84 - 0.13 * abs(math.sin((x + W) / (2 * W) * math.pi * 5))
    for i in range(40): x = -5.1 + i * 10.2 / 40; m.pole((x, hang(x), B + 0.22), (x + 10.2 / 40, hang(x + 10.2 / 40), B + 0.22), 0.011, 0.011, DARK, kind="skin")
    for i in range(20): x = -4.85 + i * 9.7 / 19; m.lump((x, hang(x) - 0.06, B + 0.23), (0.05, 0.065, 0.05), ("#ffcf6e", "#ffe7a6")[i % 2], 0, mat="Glow")
    # The counter, with room behind it.
    c0, c1, z0 = -4.85, -1.05, -1.3; cx = (c0 + c1) / 2; m.box((cx, 0.5, z0), (c1 - c0 - 0.2, 0.95, 0.7), GREEN_DARK, kind="plank")
    for i in range(12): m.box((c0 + 0.27 + i * 0.297, 0.55, z0 + 0.36), (0.28, 0.78, 0.06), m.rnd.choice([GREEN, "#35756b", "#2a6054"]), kind="plank", vary=0.04)
    for i in range(9): m.box((c0 + 0.2 + i * 0.43, 0.08, z0 + 0.38), (0.42, 0.18, 0.16), m.rnd.choice(STONES), kind="clean", round=0.04, rough=0.01)
    for k in range(3): m.box((c1 - 0.08, 0.28 + k * 0.28, z0), (0.1, 0.26, 0.66), m.rnd.choice([GREEN, "#35756b"]), kind="plank")
    m.pole((c1 - 0.1, 0, z0 + 0.36), (c1 - 0.1, 0.98, z0 + 0.36), 0.09, 0.09, LOG_DARK, rough=0.05); m.box((cx, 1.03, z0), (c1 - c0 + 0.12, 0.13, 1.0), "#cf965a", kind="plank", round=0.045); top = 1.095
    # On it: the glass case with pies, the red machine, the speckled pot and a jar for tips.
    gx, gz = -4.05, z0 + 0.04; m.box((gx, top + 0.05, gz), (1.24, 0.1, 0.66), GREEN, kind="plank"); m.box((gx, top + 0.43, gz - 0.02), (1.1, 0.7, 0.5), "#e8b66a", kind="skin"); m.pic((gx, top + 0.45, gz + 0.3), (1.08, 0.7), "pastry", mat="Glow", bright=0.46)
    for s in (-1, 1): m.box((gx + s * 0.57, top + 0.45, gz + 0.02), (0.08, 0.76, 0.62), GREEN, kind="plank")
    m.box((gx, top + 0.84, gz + 0.02), (1.28, 0.08, 0.68), HONEY, kind="plank", round=0.03); pie(m, gx - 0.28, top + 0.88, gz + 0.04, 0.24)
    for i in range(3): m.pole((gx + 0.14 + i * 0.16, top + 0.88, gz + 0.06 * (i % 2)), (gx + 0.14 + i * 0.16, top + 0.97, gz + 0.06 * (i % 2)), 0.05, 0.075, [CREAM, RED, CREAM][i], n=10, kind="skin"); m.lump((gx + 0.14 + i * 0.16, top + 0.99, gz + 0.06 * (i % 2)), (0.085, 0.06, 0.085), ["#a8642f", "#5a2f1a", "#c98440"][i], 0.06)
    ex, ez = -1.9, z0 - 0.02; m.box((ex, top + 0.06, ez + 0.04), (0.78, 0.13, 0.72), RED, kind="skin", round=0.04); m.box((ex, top + 0.14, ez + 0.18), (0.62, 0.03, 0.36), "#d8cdb4", kind="skin"); m.box((ex, top + 0.36, ez - 0.16), (0.74, 0.5, 0.32), "#8e2822", kind="skin", round=0.04); m.box((ex, top + 0.68, ez + 0.02), (0.8, 0.32, 0.66), RED, kind="skin", round=0.07)
    for i in range(6): m.box((ex - 0.24 + i * 0.096, top + 0.157, ez + 0.18), (0.03, 0.012, 0.28), "#6b6255", kind="skin")
    m.box((ex, top + 0.53, ez + 0.03), (0.82, 0.05, 0.68), CREAM, kind="skin"); m.pole((ex, top + 0.72, ez + 0.34), (ex, top + 0.72, ez + 0.38), 0.095, 0.095, MUSTARD, n=14, kind="skin"); m.pole((ex, top + 0.72, ez + 0.37), (ex, top + 0.72, ez + 0.39), 0.072, 0.072, "#fff3d0", n=14, kind="skin", mat="Glow"); m.pole((ex, top + 0.72, ez + 0.395), (ex + 0.035, top + 0.765, ez + 0.395), 0.01, 0.006, RED, kind="skin")
    for s in (-1, 1): m.pole((ex + s * 0.26, top + 0.72, ez + 0.33), (ex + s * 0.26, top + 0.72, ez + 0.41), 0.06, 0.05, CREAM, n=12, kind="skin")
    for s in (-1, 1): m.pole((ex + s * 0.17, top + 0.5, ez + 0.14), (ex + s * 0.17, top + 0.4, ez + 0.14), 0.075, 0.065, "#9aa19e", n=12, kind="skin"); m.pole((ex + s * 0.17, top + 0.43, ez + 0.18), (ex + s * 0.17, top + 0.41, ez + 0.44), 0.026, 0.034, "#7a4a2c", kind="plank"); striped_mug(m, ex + s * 0.17, top + 0.16, ez + 0.14, 0.075)
    for i in range(3): striped_mug(m, ex - 0.24 + i * 0.22, top + 0.84, ez + 0.02, 0.08)
    percolator(m, -1.27, top, z0 + 0.1, 1.1)
    m.pole((-3.14, top, z0 + 0.24), (-3.14, top + 0.2, z0 + 0.24), 0.08, 0.09, "#bcd3cc", n=12, kind="skin"); m.pole((-3.14, top + 0.07, z0 + 0.24), (-3.14, top + 0.12, z0 + 0.24), 0.088, 0.09, RED, n=12, kind="skin")
    for i in range(3): m.lump((-3.14 + (i - 1) * 0.045, top + 0.24, z0 + 0.24 + (i % 2) * 0.04), (0.045, 0.065, 0.045), ["#8a5a34", "#7a4a2c"][i % 2], 0.15)
    barista(m, -2.84, z0 - 0.72)
    # Shelves with mugs and tins, the round sign, and the prices.
    sx, n = -4.1, 0
    for y, w in ((1.52, 1.7), (2.16, 1.7)):
        m.box((sx, y, B + 0.24), (w, 0.07, 0.4), AMBER, kind="plank")
        for s in (-1, 1): m.box((sx + s * 0.72, y - 0.11, B + 0.14), (0.07, 0.18, 0.16), LOG_DARK)
    for i in range(5): striped_mug(m, sx - 0.64 + i * 0.3, 2.195, B + 0.26, 0.1)
    for x, h, r, c in ((-0.6, 0.34, 0.13, CREAM), (-0.24, 0.3, 0.12, RED), (0.1, 0.38, 0.13, TEAL), (0.45, 0.26, 0.11, MUSTARD)): m.pole((sx + x, 1.555, B + 0.26), (sx + x, 1.555 + h, B + 0.26), r, r, c, n=14, kind="skin"); m.pole((sx + x, 1.555 + h * 0.4, B + 0.26), (sx + x, 1.555 + h * 0.65, B + 0.26), r * 1.02, r * 1.02, RED if c != RED else CREAM, n=14, kind="skin"); m.pole((sx + x, 1.555 + h, B + 0.26), (sx + x, 1.59 + h, B + 0.26), r * 1.06, r * 0.9, c, n=14, kind="skin"); m.lump((sx + x, 1.62 + h, B + 0.26), (0.03, 0.03, 0.03), MUSTARD, 0)
    r, k, sc = 0.56, 28, (-1.95, 2.28, B + 0.12); m.pole((sc[0], sc[1], B), (sc[0], sc[1], B + 0.11), r + 0.05, r + 0.05, MUSTARD, n=k, kind="skin"); X, Y, TW, TH = TILES["cup"][0]; ring = [math.tau * i / k for i in range(k)]
    m.add([(sc[0] + math.cos(a) * r, sc[1] + math.sin(a) * r, sc[2]) for a in ring], [range(k)], [[(X + TW / 2 + TW * 0.455 * math.cos(a), Y + TH / 2 - TH * 0.455 * math.sin(a)) for a in ring]], "#888888", vary=0, tint=AS_PAINTED)
    sign(m, (-0.82, 2.1, B + 0.1), (0.9, 0.6), "fresh", 1.5, HONEY)
    # The wood stove, on stones, with its pipe into the wall.
    tx, tz = 0.5, -2.35
    for i in range(3):
        for j in range(3): m.box((tx - 0.44 + i * 0.44, 0.05, tz - 0.42 + j * 0.42), (0.43, 0.14, 0.41), m.rnd.choice(STONES), kind="clean", round=0.04, rough=0.012)
    for a in (-1, 1):
        for b in (-1, 1): m.pole((tx + a * 0.36, 0.1, tz + b * 0.26), (tx + a * 0.3, 0.34, tz + b * 0.2), 0.045, 0.07, GREEN_DARK, kind="skin")
    m.box((tx, 0.38, tz), (0.96, 0.12, 0.74), GREEN, kind="skin", round=0.04); m.box((tx, 0.82, tz), (0.82, 0.8, 0.6), "#2a6054", kind="skin", round=0.05); m.box((tx, 1.25, tz), (0.98, 0.12, 0.76), GREEN, kind="skin", round=0.05)
    m.box((tx, 0.84, tz + 0.31), (0.6, 0.62, 0.06), MUSTARD, kind="skin", round=0.03); m.pic((tx, 0.84, tz + 0.345), (0.48, 0.5), "stovefire", mat="Glow", bright=0.75)
    for q in ((0.48, 0.035), (0.035, 0.5)): m.box((tx, 0.84, tz + 0.355), (*q, 0.025), MUSTARD, kind="skin")
    m.lump((tx + 0.35, 0.84, tz + 0.36), (0.045, 0.045, 0.045), "#e0b64a", 0)
    m.pole((tx, 1.3, tz - 0.08), (tx, 1.42, tz - 0.08), 0.17, 0.15, "#3f4543", n=14, kind="skin"); m.pole((tx, 1.4, tz - 0.08), (tx, 2.45, tz - 0.08), 0.12, 0.12, "#4c5250", n=14, kind="skin"); m.lump((tx, 2.45, tz - 0.08), (0.13, 0.13, 0.13), "#4c5250", 0, 3); m.pole((tx, 2.45, tz - 0.08), (tx, 2.45, B), 0.12, 0.12, "#4c5250", n=14, kind="skin"); m.pole((tx, 2.45, B + 0.1), (tx, 2.45, B + 0.02), 0.23, 0.25, "#3f4543", n=16, kind="skin")
    percolator(m, tx + 0.28, 1.31, tz + 0.1, 0.8)
    for i, (x, y) in enumerate(((0, 0), (0.19, 0), (0.38, 0), (0.095, 0.16), (0.285, 0.16))): m.pole((1.2 + x, 0.09 + y, B + 0.12), (1.2 + x, 0.09 + y, B + 0.72), 0.09, 0.085, BARK, end=WOOD_CUT, rough=0.06)
    # A painting, in a frame of logs.
    fx, fy = 1.6, 2.05; sign(m, (fx, fy, B + 0.1), (0.96, 0.72), "river", 0, LOG_DARK)
    for s in (-1, 1): m.pole((fx - 0.62, fy + s * 0.42, B + 0.15), (fx + 0.62, fy + s * 0.42, B + 0.15), 0.06, 0.055, HONEY, end=LOG_END); m.pole((fx + s * 0.53, fy - 0.5, B + 0.16), (fx + s * 0.53, fy + 0.5, B + 0.16), 0.055, 0.055, HONEY, end=LOG_END)
    window(m, (3.6, 1.98, B + 0.06), (1.9, 1.05)); window(m, (W - 0.07, 1.85, -0.75), (1.9, 1.05), True)
    # The corner bench, one piece against the other, and a table.
    cushion = dict(kind="gingham", round=0.06, vary=0.02); G = "#bcbcbc"; x0, x1, zb = 2.1, 5.0, B + 0.1
    m.box(((x0 + x1) / 2, 0.2, zb + 0.4), (x1 - x0, 0.36, 0.66), AMBER, kind="plank"); m.box(((x0 + x1) / 2, 0.72, zb + 0.1), (x1 - x0, 0.9, 0.14), HONEY, kind="plank", round=0.03); m.box((x0 + 0.05, 0.56, zb + 0.4), (0.12, 1.16, 0.84), HONEY, kind="plank", round=0.04)
    m.box((x1 - 0.4, 0.2, -1.15), (0.66, 0.36, 2.6), AMBER, kind="plank"); m.box((x1 - 0.1, 0.72, -1.15), (0.14, 0.9, 2.6), HONEY, kind="plank", round=0.03); m.box((x1 - 0.4, 0.56, 0.18), (0.84, 1.16, 0.12), HONEY, kind="plank", round=0.04)
    for i in range(3): m.box((x0 + 0.52 + i * 0.79, 0.46, zb + 0.46), (0.77, 0.17, 0.64), G, **cushion); m.box((x0 + 0.52 + i * 0.79, 0.85, zb + 0.22), (0.77, 0.56, 0.15), G, turn=(-6, 0, 0), **cushion)
    for i in range(3): m.box((x1 - 0.46, 0.46, -1.98 + i * 0.74), (0.64, 0.17, 0.72), G, **cushion); m.box((x1 - 0.22, 0.85, -1.98 + i * 0.74), (0.15, 0.56, 0.72), G, turn=(0, 0, -6), **cushion)
    ax, az = 3.35, -1.4; m.box((ax, 0.06, az), (0.72, 0.12, 0.6), GREEN, kind="plank", round=0.04); m.box((ax, 0.42, az), (0.24, 0.7, 0.24), GREEN, kind="plank", round=0.03); m.box((ax, 0.82, az), (1.5, 0.1, 1.0), "#cf965a", kind="plank", round=0.04)
    striped_mug(m, ax - 0.42, 0.87, az + 0.18, 0.095); m.pole((ax + 0.1, 0.87, az - 0.05), (ax + 0.1, 1.1, az - 0.05), 0.08, 0.09, CREAM, n=12, kind="skin"); m.pole((ax + 0.1, 0.95, az - 0.05), (ax + 0.1, 1.02, az - 0.05), 0.088, 0.09, RED, n=12, kind="skin")
    for i in range(16): a = i * 2.4; q = 0.07 + 0.015 * i; m.leaf((ax + 0.1, 1.08, az - 0.05), (ax + 0.1 + q * math.cos(a), 1.5 - 0.011 * i, az - 0.05 + q * math.sin(a)), 0.045, ["#3f7558", "#5a9565", "#4c875c"][i % 3], 0.05)
    m.pole((ax + 0.48, 0.87, az + 0.2), (ax + 0.48, 0.885, az + 0.2), 0.15, 0.16, CREAM, n=14, kind="skin"); m.box((ax + 0.48, 0.93, az + 0.2), (0.15, 0.08, 0.12), "#d8954a", turn=(0, 25, 0), kind="skin")
    # The green lamp over the table.
    lx, lz = ax, az - 0.05; m.pole((lx, 2.6, lz), (lx, 4.4, lz), 0.016, 0.016, CREAM, kind="skin"); m.pole((lx, 2.5, lz), (lx, 2.62, lz), 0.07, 0.05, MUSTARD, n=12, kind="skin"); m.pole((lx, 2.22, lz), (lx, 2.5, lz), 0.36, 0.08, "#888888", n=18, label="enamel"); m.pole((lx, 2.19, lz), (lx, 2.24, lz), 0.37, 0.365, CREAM, n=18, kind="skin", end="#ffe3a0"); m.lump((lx, 2.17, lz), (0.09, 0.1, 0.09), "#fff0c0", 0, mat="Glow")
    # The rug, and sacks of beans at the counter.
    pour(m, (-0.55, 0.035, 1.0), 0.98, "braids")
    for x, z, h, t in ((-4.72, -0.35, 0.72, 12), (-4.62, 0.3, 0.56, -10)): m.box((x, h / 2, z), (0.56, h, 0.42), "#c9a673", turn=(-3, t, 2), kind="cloth", front="sack", round=0.11, taper=0.86); m.lump((x, h + 0.05, z), (0.16, 0.11, 0.12), "#b8925e", 0.15, kind="cloth")
    # A little round table at the front, with a stool.
    qx, qz = -4.0, 2.05; m.pole((qx, 0, qz), (qx, 0.06, qz), 0.3, 0.26, GREEN, n=16, kind="skin"); m.pole((qx, 0.05, qz), (qx, 0.74, qz), 0.07, 0.07, GREEN, n=10, kind="skin"); m.pole((qx, 0.74, qz), (qx, 0.81, qz), 0.5, 0.5, "#cf965a", n=20, kind="plank", end="#cf965a"); big_mug(m, qx - 0.08, 0.81, qz, 0.15)
    m.pole((qx + 0.85, 0.42, qz + 0.1), (qx + 0.85, 0.5, qz + 0.1), 0.24, 0.24, RED, n=16, kind="leather", end=RED)
    for i in range(3): a = i * 2.1 + 0.3; m.pole((qx + 0.85 + 0.2 * math.cos(a), 0, qz + 0.1 + 0.2 * math.sin(a)), (qx + 0.85 + 0.12 * math.cos(a), 0.43, qz + 0.1 + 0.12 * math.sin(a)), 0.03, 0.035, LOG_DARK)
    m.finish({"sky": ((0.78, 0.8, 0.86, 1), 0.6), "size": 1024,
              "lamps": [((tx, 0.8, tz + 0.75), "#ff8a3a", 42, 0.15), ((lx, 2.0, lz), "#ffcf90", 46, 0.12), ((-2.9, 2.6, -0.5), "#ffcf90", 62, 0.3), ((gx, 1.5, gz + 0.7), "#ffd9a8", 7, 0.2), ((3.6, 1.9, B + 0.7), "#e6f0d2", 16, 0.5)],
              "areas": [((-3.5, 7.5, 6.5), (0.3, 0, -0.4), "#ffeacb", 950, 2.0)]})


def cup(name):
    """The mug that he drinks his coffee from. The middle of it is at 0."""
    m = P(name, 34); striped_mug(m, 0, -0.1, 0, 0.1); m.pole((0, -0.106, 0), (0, -0.099, 0), 0.09, 0.09, FOAM, n=10, end=FOAM, kind="skin"); m.save()


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    {"coffee_shop": coffee_shop, "coffee_inside": coffee_inside, "cup": cup}[sys.argv[1]](sys.argv[1])
