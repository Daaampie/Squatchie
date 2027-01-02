"""Makes the coffee shop on the map ("coffee_shop") and the board in front of it ("soon_sign").

Run from the repo root, after paint_coffee.py (needs bpy and opencv-python-headless):
    python3 blender/make_coffee_shop.py coffee_shop
    python3 blender/make_coffee_shop.py soon_sign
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
    """A small log cabin with a big cup on the roof. It is not open yet, but the lights are on."""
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
    # Waiting for the opening: sacks of beans, a barrel with flowers, and the menu.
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


def soon_sign(name):
    m = P(name, 33); t = 2.5
    for x in (-0.75, 0.75): m.pole((x, -0.05, 0), (x * 1.02, 1.62, 0), 0.07, 0.06, LOG_DARK, rough=0.06)
    m.box((0, 1.05, 0.05), (2.16, 1.16, 0.08), HONEY, turn=(0, 0, t), kind="plank", round=0.03); m.pic((0, 1.05, 0.096), (2.02, 1.01), "soon", t)
    for x in (-0.94, 0.94): m.lump((x, 1.05 + x * 0.043 + 0.48, 0.1), (0.035, 0.035, 0.02), "#5d625e", 0)
    for x, z, s in ((-0.78, 0.1, 0.2), (0.8, 0.08, 0.24), (0.58, 0.16, 0.13)): m.lump((x, 0.05, z), (s, s * 0.7, s * 0.8), "#8f8473", 0.1, flat=0, kind="clean")
    m.save()


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    {"coffee_shop": coffee_shop, "soon_sign": soon_sign}[sys.argv[1]](sys.argv[1])
