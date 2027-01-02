"""Makes the picnic shelter ("picnic_shelter") and the table under it ("picnic_table").

Run from the repo root, after paint_coffee.py (needs bpy and opencv-python-headless):
    python3 blender/make_picnic.py picnic_shelter
    python3 blender/make_picnic.py picnic_table
They are painted with the same picture as Bass Squatch. See make_store.py.
"""
from make_coffee_shop import *

GREENS = ["#62804a", "#6f8f54", "#577244", "#7b9a5c"]
BULB_PLACES = [-2.2, -1.45, -0.7, 0.05, 0.8, 1.55, 2.2]


def hang(x): return 2.36 - 0.13 * abs(math.sin((x + 2.6) / 5.2 * math.pi * 3))


def lantern(m, x, y, z, k=1.0):
    m.pole((x, y, z), (x, y + 0.07 * k, z), 0.11 * k, 0.1 * k, BARN_RED, n=12, kind="skin"); m.pole((x, y + 0.07 * k, z), (x, y + 0.27 * k, z), 0.075 * k, 0.07 * k, "#ffe0a0", n=10, mat="Glow", kind="skin")
    m.pole((x, y + 0.27 * k, z), (x, y + 0.36 * k, z), 0.1 * k, 0.04 * k, BARN_RED, n=12, kind="skin")
    for i in range(4): a = math.tau * i / 4 + 0.6; m.pole((x + 0.09 * k * math.cos(a), y + 0.06 * k, z + 0.09 * k * math.sin(a)), (x + 0.085 * k * math.cos(a), y + 0.28 * k, z + 0.085 * k * math.sin(a)), 0.01, 0.01, DARK, kind="skin")
    for i in range(6): a, b = [math.pi * (i + q) / 6 for q in (0, 1)]; m.pole((x + 0.1 * k * math.cos(a), y + (0.3 + 0.17 * math.sin(a)) * k, z), (x + 0.1 * k * math.cos(b), y + (0.3 + 0.17 * math.sin(b)) * k, z), 0.01, 0.01, DARK, kind="skin")


def picnic_shelter(name):
    """A mossy roof on four logs. It is higher than a real one, so you can see the table from above."""
    m = P(name, 35); U = m.rnd.uniform; w, d = 4.2, 2.7; y0, y1, ov = 2.44, 3.5, 0.45; slope = lambda t: y0 + (y1 - y0) * t
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            for k, (r, y) in enumerate(((0.3, 0.0), (0.25, 0.17))):
                for i in range(6): a = math.tau * (i + k / 2) / 6; m.box((x + r * 0.62 * math.cos(a), y + 0.07, z + r * 0.62 * math.sin(a)), (0.24, 0.2, 0.22), m.rnd.choice(STONES), turn=(0, -math.degrees(a), 0), kind="clean", round=0.045, rough=0.012)
            m.pole((x, -0.05, z), (x + U(-0.04, 0.04), 2.42, z), 0.145, 0.125, BARK, end=LOG_END, rough=0.07)
            m.pole((x, 1.72, z), (x * 0.72, 2.34, z), 0.065, 0.065, LOG, end=LOG_END); m.pole((x, 1.72, z), (x, 2.34, z * 0.52), 0.06, 0.06, LOG, end=LOG_END)
        m.pole((x, 2.4, -d / 2 - 0.42), (x, 2.4, d / 2 + 0.42), 0.11, 0.11, LOG, end=LOG_END, rough=0.05); m.pole((x, 2.45, 0), (x, 3.4, 0), 0.08, 0.08, LOG)
        for s in (-1, 1): m.pole((x, 2.48, s * (d / 2 + 0.3)), (x, 3.42, 0), 0.08, 0.08, HONEY, end=LOG_END)
    for z in (-d / 2, d / 2): m.pole((-w / 2 - 0.4, 2.33, z), (w / 2 + 0.4, 2.33, z), 0.105, 0.105, LOG, end=LOG_END, rough=0.05)
    for i in range(6):
        for s in (-1, 1): x = -w / 2 + 0.35 + i * 0.7; m.pole((x, 2.42, s * (d / 2 + ov - 0.05)), (x, 3.42, 0), 0.05, 0.05, LOG_DARK)
    for back in (False, True): shingle_roof(m, -w / 2 - ov, w / 2 + ov, lambda t: (slope(t), (-1 if back else 1) * (d / 2 + ov) * (1 - t)), GREENS, "#4b5a33", back, rows=7)
    m.pole((-w / 2 - ov - 0.1, y1 + 0.05, 0), (w / 2 + ov + 0.1, y1 + 0.05, 0), 0.11, 0.11, LOG_DARK, end=LOG_END, rough=0.06)
    for s in (-1, 1):
        for q in (-1, 1): m.pole((s * (w / 2 + ov), y0 - 0.06, q * (d / 2 + ov + 0.04)), (s * (w / 2 + ov), y1, 0), 0.085, 0.085, HONEY, end=LOG_END, rough=0.04)
    # Moss in the wet corners, a few ferns on it, and mushrooms.
    for x, t, s in ((-2.2, 0.12, 0.42), (-1.75, 0.3, 0.3), (-2.35, 0.5, 0.26), (2.3, 0.85, 0.36), (1.9, 0.96, 0.3), (0.4, 0.05, 0.28), (2.35, 0.1, 0.24)):
        for k in range(6):
            q, e = min(0.99, max(0.01, t + U(-0.1, 0.1))), x + U(-0.95, 0.95) * s; g = U(0.3, 0.6) * s
            m.lump((e, slope(q) + 0.06, (d / 2 + ov) * (1 - q)), (g, 0.07, g * 0.8), m.rnd.choice(["#8fae55", "#7f9f4c", "#a3bd66"]), 0.25, kind="leaves")
    for x, t in ((-2.05, 0.2), (2.15, 0.88)):
        for i in range(9): a = i * 2.4; y, z = slope(t) + 0.07, (d / 2 + ov) * (1 - t); m.leaf((x, y, z), (x + 0.32 * math.cos(a), y + 0.2 + 0.1 * (i % 3), z + 0.3 * math.sin(a)), 0.07, ["#5f9a4f", "#74ad58"][i % 2], 0.08)
    for x, t, k in ((-1.6, 0.16, 1), (-1.44, 0.22, 0.7)): y, z = slope(t) + 0.05, (d / 2 + ov) * (1 - t); m.pole((x, y, z), (x, y + 0.13 * k, z), 0.035 * k, 0.03 * k, CREAM, kind="skin"); m.lump((x, y + 0.14 * k, z), (0.1 * k, 0.06 * k, 0.1 * k), "#c9482f", 0.03, kind="skin")
    # Flat stones on the ground.
    for i in range(7):
        for j in range(5):
            x, z = -1.95 + i * 0.64 + (j % 2) * 0.24, -1.25 + j * 0.62
            if abs(x) < 2.1 and m.rnd.random() < 0.88: m.box((x, 0.015, z), (U(0.5, 0.6), 0.08, U(0.48, 0.56)), m.rnd.choice(STONES), turn=(0, U(-9, 9), 0), kind="stone", round=0.035, rough=0.02)
    # A rail at the back, and little lamps in front.
    for y in (0.5, 0.95): m.pole((-w / 2, y, -d / 2), (w / 2, y + U(-0.03, 0.03), -d / 2), 0.065, 0.06, LOG, end=LOG_END, rough=0.06)
    z = d / 2 + 0.13
    for i in range(20): a, b = -2.6 + i * 0.26, -2.34 + i * 0.26; m.pole((a, hang(a), z), (b, hang(b), z), 0.013, 0.013, DARK, kind="skin")
    for x in BULB_PLACES: m.pole((x, hang(x), z), (x, hang(x) - 0.07, z), 0.03, 0.042, DARK, kind="skin"); m.lump((x, hang(x) - 0.14, z), (0.075, 0.09, 0.075), "#ffdf96", 0, mat="Glow")
    # A sign next to it. It leans back, so you can read it from above.
    c = Vector((2.9, 0.98, 1.72)); t = (-20, -6, 0); q = Euler((math.radians(-20), math.radians(-6), 0), "YXZ"); pts = []
    for s in (-0.38, 0.38): m.pole((c.x + s, -0.05, c.z - 0.12), (c.x + s, 0.95, c.z - 0.1), 0.055, 0.05, BARK, end=LOG_END, rough=0.05)
    m.box(c, (1.16, 0.8, 0.07), HONEY, turn=t, kind="plank", round=0.03)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = Vector((a * 0.525, b * 0.35, 0.042)); v.rotate(q); pts.append(c + v)
    X, Y, W, H = TILES["picnic"][0]; m.add(pts, [range(4)], [[(X + 2, Y + H - 2), (X + W - 2, Y + H - 2), (X + W - 2, Y + 2), (X + 2, Y + 2)]], "#888888", vary=0, tint=AS_PAINTED)
    m.finish({"sky": ((1, 1, 1, 1), 1), "ao": True, "size": 1024})


def picnic_table(name):
    m = P(name, 36); U = m.rnd.uniform
    for i in range(4): m.box((U(-0.03, 0.03), 0.78, -0.345 + i * 0.23), (2.14, 0.08, 0.215), m.rnd.choice([HONEY, "#bd8f58", "#d0a56f"]), kind="plank", vary=0.08, round=0.02, rough=0.006)
    for s in (-1, 1):
        for k in (-1, 1): m.box((U(-0.02, 0.02), 0.45, s * 0.8 + k * 0.085), (2.12, 0.07, 0.16), m.rnd.choice([HONEY, "#bd8f58", "#d0a56f"]), kind="plank", vary=0.08, round=0.02)
        m.pole((s * 0.78, 0, -0.78), (s * 0.78, 0.76, 0.22), 0.07, 0.07, LOG, end=LOG_END, rough=0.05); m.pole((s * 0.78, 0, 0.78), (s * 0.78, 0.76, -0.22), 0.07, 0.07, LOG, end=LOG_END, rough=0.05); m.pole((s * 0.78, 0.39, -0.92), (s * 0.78, 0.39, 0.92), 0.055, 0.055, LOG_DARK, end=LOG_END)
    # A cloth with red squares, which hangs over the edges.
    G = "#bcbcbc"; m.box((-0.32, 0.826, 0), (1.12, 0.018, 1.0), G, kind="gingham", round=0.005, turn=(0, 3, 0))
    for s in (-1, 1): m.part([(-0.88 - s * 0.026, 0.83, s * 0.5), (0.24 - s * 0.026, 0.83, s * 0.5), (0.25, 0.66, s * 0.53), (-0.04, 0.62, s * 0.55), (-0.32, 0.66, s * 0.53), (-0.62, 0.61, s * 0.55), (-0.9, 0.65, s * 0.53)], [(0, 1, 2, 3, 4, 5, 6)], G, kind="gingham", fix=False, vary=0)
    top = 0.835
    # The basket, with a red cloth under its lid.
    bx, bz = -0.58, -0.14; m.box((bx, top + 0.13, bz), (0.5, 0.26, 0.34), "#c08a4a", kind="plaid", round=0.05, taper=1.08, turn=(0, 8, 0)); m.box((bx, top + 0.27, bz), (0.5, 0.05, 0.34), RED, kind="plaid", round=0.02, turn=(0, 8, 0)); m.box((bx - 0.13, top + 0.31, bz), (0.27, 0.035, 0.36), "#a8733a", kind="plank", round=0.012, turn=(0, 8, 9))
    for i in range(8): a, b = [math.pi * (i + k) / 8 for k in (0, 1)]; m.pole((bx, top + 0.24 + 0.26 * math.sin(a), bz + 0.17 * math.cos(a)), (bx, top + 0.24 + 0.26 * math.sin(b), bz + 0.17 * math.cos(b)), 0.02, 0.02, "#8a5b33")
    # A sandwich with a big bite out of it, a mug, and a jar of jam.
    sx, sz = -0.12, 0.2; m.pole((sx, top, sz), (sx, top + 0.02, sz), 0.14, 0.17, CREAM, n=16, kind="skin", end=CREAM)
    for y, c, r in ((0.045, "#d9a05c", 1), (0.075, "#6f9a48", 1.1), (0.095, "#c9402f", 1), (0.125, "#e3b06a", 1)): m.part([(sx + a * r, top + y + q, sz + b * r) for q in (0.016, -0.016) for a, b in ((-0.13, -0.09), (0.1, -0.1), (0.05, -0.02), (0.085, 0.03), (0.02, 0.07), (-0.11, 0.1))], [(5, 4, 3, 2, 1, 0), (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], c, kind="skin")
    striped_mug(m, 0.14, top, -0.22, 0.085); m.pole((-0.5, top, 0.3), (-0.5, top + 0.13, 0.3), 0.06, 0.06, "#8a2350", n=12, kind="skin"); m.pole((-0.5, top + 0.13, 0.3), (-0.5, top + 0.17, 0.3), 0.066, 0.066, MUSTARD, n=12, kind="skin")
    # A map of the forest, held down by a pine cone, and a lantern.
    m.pic((0.64, 0.826, 0.1), (0.62, 0.62), "trailmap", 14, face="y"); m.lump((0.86, 0.86, 0.27), (0.07, 0.045, 0.045), "#7a4a2c", 0.2); m.pole((0.42, 0.84, 0.2), (0.6, 0.84, 0.3), 0.012, 0.012, MUSTARD, kind="skin")
    lantern(m, 0.72, 0.82, -0.27, 1.1)
    m.finish({"sky": ((1, 1, 1, 1), 1), "ao": True, "size": 512})


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    {"picnic_shelter": picnic_shelter, "picnic_table": picnic_table}[sys.argv[1]](sys.argv[1])
