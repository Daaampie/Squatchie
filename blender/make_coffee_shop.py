"""Makes the coffee shop on the map ("coffee_shop") and the board in front of it ("soon_sign").

Run from the repo root, after paint_coffee.py (needs bpy and opencv-python-headless):
    python3 blender/make_coffee_shop.py coffee_shop
    python3 blender/make_coffee_shop.py soon_sign
It is painted with the same picture as Bass Squatch. See make_store.py.
"""
from make_store import *

HONEY, TEAL, TEAL_DARK, FOAM = "#c79a63", "#35756b", "#24524b", "#f2e6cb"
SHINGLES = ["#7d4a38", "#8a5440", "#704032", "#93604a"]


def mug(m, x, y, z, color, r=0.075):
    m.pole((x, y, z), (x, y + r * 2.1, z), r * 0.9, r, color, n=10, end="#4a2a1a", kind="skin")
    m.box((x + r * 1.35, y + r * 1.1, z), (r * 0.7, r * 1.1, r * 0.4), color, kind="skin")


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
    m.box((wx, wy - wh / 2 - 0.1, f + 0.17), (ww + 0.36, 0.08, 0.34), HONEY, kind="plank")
    for s in (-1, 1): m.box((wx + s * 0.8, wy - wh / 2 - 0.22, f + 0.1), (0.08, 0.2, 0.2), LOG_DARK)
    for x, c in ((-0.86, BARN_RED), (-0.62, FOAM), (0.9, MUSTARD)): mug(m, wx + x, wy - wh / 2 - 0.06, f + 0.19, c)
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
    for i in range(11): x = -2.9 + i * 0.58; m.lump((x, 2.24 + 0.045 * math.sin(i * 1.9), d / 2 + ov + 0.1), (0.06, 0.08, 0.06), ("#ffcf6e", "#ffe7a6", "#ff9d5c")[i % 3], 0, mat="Glow")
    # The big round sign. It leans back a little, so you can read it from above.
    c = Vector((-1.15, 3.12, d / 2 + 0.34)); lean = math.radians(20); front = Vector((0, math.sin(lean), math.cos(lean))); up = Vector((0, math.cos(lean), -math.sin(lean))); right = Vector((1, 0, 0)); r, k = 0.86, 28
    for s in (-1, 1): m.pole((c.x + s * 0.5, 2.62, 1.35), c + right * s * 0.5 - front * 0.06 + up * 0.15, 0.05, 0.05, LOG_DARK); m.pole((c.x + s * 0.5, 2.5, 2.0), c + right * s * 0.5 - up * 0.45 - front * 0.06, 0.05, 0.05, LOG_DARK)
    m.pole(c - front * 0.07, c + front * 0.05, r + 0.04, r + 0.04, TEAL_DARK, n=k, kind="skin")
    X, Y, W, H = TILES["cup"][0]; ring = [math.tau * i / k for i in range(k)]
    m.add([c + front * 0.056 + right * math.cos(a) * r + up * math.sin(a) * r for a in ring], [range(k)], [[(X + W / 2 + W * 0.485 * math.cos(a), Y + H / 2 - H * 0.485 * math.sin(a)) for a in ring]], "#888888", vary=0, tint=AS_PAINTED)
    # Waiting for the opening: sacks of beans, a barrel with flowers, and the menu.
    for x, z, h, t in ((-2.1, f + 0.4, 0.56, 10), (-1.62, f + 0.44, 0.48, -14)):
        m.box((x, h / 2, z), (0.46, h, 0.34), "#c9a673", turn=(-4, t, 3), kind="cloth", front="sack", round=0.1, taper=0.86); m.lump((x, h + 0.04, z), (0.13, 0.1, 0.1), "#b8925e", 0.15, kind="cloth")
    bx, bz = -2.72, f + 0.34
    for k in range(2): m.pole((bx, k * 0.26, bz), (bx, 0.26 + k * 0.26, bz), (0.24, 0.29)[k], (0.29, 0.24)[k], "#9a6e44", kind="plank")
    for y in (0.1, 0.36): m.pole((bx, y, bz), (bx, y + 0.05, bz), 0.285, 0.285, "#5d625e", kind="skin")
    for i in range(9): a = i * 2.4; q = 0.07 * math.sqrt(i) ; x, z = bx + q * math.cos(a), bz + q * math.sin(a); m.lump((x, 0.56, z), (0.12, 0.1, 0.12), "#4f7d45", 0.2, kind="leaves"); m.lump((x * 1.0, 0.68 + U(0, 0.05), z), (0.06, 0.05, 0.06), ["#e6b02f", "#c0482f", FOAM][i % 3], 0.1, kind="leaves")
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
