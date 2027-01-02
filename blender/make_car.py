"""Makes the crappy car ("car"). Its front points to +x. Nobody drives it.

Run from the repo root, after paint_coffee.py (needs bpy and opencv-python-headless):
    python3 blender/make_car.py
It is painted with the same picture as Bass Squatch. See make_store.py.
"""
from make_coffee_shop import *

ORANGE, LIGHT, SAGE = "#e87046", "#f2845a", "#8fc4a0"
DUST, TRIM, BLACK, CHROME = "#d8a468", "#4a2c22", "#2f2d2e", "#b4b6b2"
WHEELS, HUB_Y, ARCH = (-1.12, 1.12), 0.35, 0.46


def panel(m, grid, color, whole, vary=0.0):
    """A sheet of car paint through a grid of points. `whole` says where a point lies on the paint, from 0 to 1."""
    x, y, w, h = TILES["carpaint"][0]; n = len(grid[0]); pts = [Vector(p) for row in grid for p in row]
    at = lambda i: (x + 3 + min(1, max(0, whole(pts[i])[0])) * (w - 6), y + 3 + min(1, max(0, whole(pts[i])[1])) * (h - 6))
    faces = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(len(grid) - 1) for i in range(n - 1)]
    return m.add(pts, faces, [[at(i) for i in f] for f in faces], color, vary=vary)


def side_uv(p): return (p.x + 1.8) / 3.6, (1.05 - p.y) / 1.4
def top_uv(p): return (p.z + 0.8) / 1.6, (1.8 - p.x) / 3.6
def end_uv(p): return (p.z + 0.8) / 1.6, 1.1 - p.y


def pane(m, a, b, c, d, color, edge, deep=0.022):
    """A window in a frame: a and b at the bottom, c and d above them, seen from outside."""
    a, b, c, d = [Vector(p) for p in (a, b, c, d)]; n = (b - a).cross(d - a).normalized(); e, f, g, t = edge
    at = lambda u, v: (a.lerp(b, u)).lerp(d.lerp(c, u), v)
    out, hole = [a, b, c, d], [at(e, g), at(1 - f, g), at(1 - f, 1 - t), at(e, 1 - t)]; low = [p - n * deep for p in hole]
    for i in range(4):
        j = (i + 1) % 4
        m.part([out[i], out[j], hole[j], hole[i]], [(0, 1, 2, 3)], color, fix=False, kind="painted", vary=0.03); m.part([hole[i], hole[j], low[j], low[i]], [(0, 1, 2, 3)], BLACK, fix=False, kind="painted")
    x, y, w, h = TILES["carglass"][0]; m.add(low, [range(4)], [[(x + 2, y + h - 2), (x + w - 2, y + h - 2), (x + w - 2, y + 2), (x + 2, y + 2)]], "#888888", vary=0, tint=AS_PAINTED)


def body(m):
    """The lower half: two sides with round holes for the wheels, a hood, a front and a back."""
    xs = {-1.76, -1.66, -0.4, 0.0, 0.3, 0.6, 1.68, 1.76}
    for c in WHEELS: xs |= {c + ARCH * math.cos(math.pi * i / 10) for i in range(11)}
    xs = sorted(xs); hood = lambda x: 0.98 if x < 0.66 else 0.98 - (x - 0.66) * 0.07
    def low(x):
        for c in WHEELS:
            if abs(x - c) <= ARCH + 1e-6: return HUB_Y + math.sqrt(max(0, ARCH ** 2 - (x - c) ** 2))
        return 0.34
    def wide(x, y): return (0.76 if y < 0.4 else 0.79 - 0.03 * max(0, y - 0.66) / 0.2) - (0.05 if abs(x) > 1.72 else 0)
    painted = []
    for s in (-1, 1):
        rows = []
        for k in range(5):  # From the sill up to the shoulder.
            rows.append([(x, low(x) + (0.86 - low(x)) * k / 4, s * wide(x, low(x) + (0.86 - low(x)) * k / 4)) for x in (xs if s > 0 else xs[::-1])])
        painted += panel(m, rows, ORANGE, side_uv)
        line = xs if s > 0 else xs[::-1]
        painted += panel(m, [[(x, 0.86, s * wide(x, 0.86)) for x in line], [(x, hood(x) - 0.03, s * (0.715 - (0.05 if abs(x) > 1.72 else 0))) for x in line]], LIGHT, side_uv)
        painted += panel(m, [[(x, hood(x) - 0.03, s * (0.715 - (0.05 if abs(x) > 1.72 else 0))) for x in line], [(x, hood(x) + 0.005, s * 0.6) for x in line]], LIGHT, lambda p: top_uv(p))
    for a, b in ((0.6, 1.76), (-1.76, -1.5)):  # The hood, and the little ledge behind the back window.
        line = [x for x in xs if a - 1e-6 <= x <= b + 1e-6] if a > 0 else [-1.76, -1.66, -1.5]
        painted += panel(m, [[(x, hood(x) + 0.005 + (0.03 * (1 - (z / 0.6) ** 2)) * (0.3 + 0.7 * (1.76 - abs(x))), z) for x in line] for z in (0.6, 0.3, 0, -0.3, -0.6)], LIGHT, top_uv)
    for s in (-1, 1):  # Front and back. Their edges are the edges of the sides.
        top = hood(1.76) if s > 0 else hood(-1.76); us = [-1, -0.55, 0, 0.55, 1]; us = us if s < 0 else us[::-1]
        painted += panel(m, [[(s * (1.76 + out * (1 - u ** 4)), y, u * z) for u in us] for y, z, out in ((0.34, 0.71, 0), (0.62, 0.74, 0.04), (0.86, 0.71, 0.03), (top - 0.03, 0.665, 0.01), (top + 0.005, 0.6, 0))], ORANGE, end_uv)
    return painted


def dusty(m, faces, high=0.78):
    """Dry trail dust: thick at the bottom and behind the wheels, gone higher up."""
    d = rgb(DUST)
    for f in faces:
        for l in f.loops:
            x, y = l.vert.co.x, l.vert.co.z; near = max(0, 1 - abs(x + 0.52) / 0.5) * 0.35 if y < 0.85 else 0
            k = min(0.8, max(0, 1 - (y - 0.34) / (high - 0.34)) ** 1.5 * 0.75 + near * max(0, 0.85 - y) * 2); c = l[m.paint]
            l[m.paint] = (*(c[i] * (1 - k) + d[i] * k for i in range(3)), 1)


def door(m, s, color):
    """A door a bit in front of the car, with a dark line around it. s is 1 on the side we see."""
    def sheet(x0, x1, y0, y1, out, c):
        xs = [x0, (x0 + x1) / 2, x1]; xs = xs if s > 0 else xs[::-1]
        return panel(m, [[(x, y, s * ((0.76 if y < 0.4 else 0.79 - 0.03 * max(0, y - 0.66) / 0.2) + out)) for x in xs] for y in (y0, y0 + 0.12, 0.66, y1)], c, side_uv)
    sheet(-0.42, 0.625, 0.375, 0.875, 0.005, TRIM); got = sheet(-0.395, 0.6, 0.395, 0.855, 0.016, color)
    m.box((0.1, 0.6, s * 0.806), (0.94, 0.03, 0.02), TRIM if s > 0 else color, kind="painted", round=0.008)
    m.box((0.42, 0.755, s * 0.808), (0.17, 0.04, 0.03), BLACK, kind="painted", round=0.01)
    return got


def wheel(m, x, z, cap):
    s = 1 if z > 0 else -1; at = lambda q: (x, HUB_Y - 0.01, s * q); r = 0.34
    for a, b, r0, r1 in ((0.56, 0.6, r - 0.05, r), (0.6, 0.76, r, r), (0.76, 0.8, r, r - 0.05), (0.8, 0.805, r - 0.05, 0.22)): m.pole(at(a), at(b), r0, r1, "#3a3634", n=22, kind="painted", vary=0)
    for i in range(22): t = math.tau * i / 22; m.box((x + math.cos(t) * r, HUB_Y - 0.01 + math.sin(t) * r, s * 0.69), (0.03, 0.05, 0.2), BLACK, turn=(0, 0, math.degrees(t)), kind="painted", round=0.008)
    m.pole(at(0.79), at(0.815), 0.215, 0.2, "#d9ceb0" if cap else "#6f5548", n=18, kind="painted")
    if cap: m.pole(at(0.815), at(0.84), 0.17, 0.12, "#efe5c8", n=18, kind="skin"); m.pole(at(0.84), at(0.855), 0.05, 0.04, "#c8603c", n=12, kind="skin")
    else:  # This cap is long gone, so you see the rusty nuts.
        m.pole(at(0.815), at(0.83), 0.07, 0.06, BLACK, n=12, kind="skin")
        for i in range(5): t = math.tau * i / 5; m.pole((x + 0.12 * math.cos(t), HUB_Y + 0.12 * math.sin(t), s * 0.815), (x + 0.12 * math.cos(t), HUB_Y + 0.12 * math.sin(t), s * 0.84), 0.024, 0.022, "#b06a3c", n=6, kind="skin")


def strap(m, x, z0, z1, y0, y1, color, w=0.1):
    """A strap over a case, from one side to the other."""
    e = 0.014; t = (z0 + z1) / 2
    m.box((x, y1 + e / 2, t), (w, e, z1 - z0 + 2 * e), color, kind="leather", round=0.004)
    for z in (z0 - e / 2, z1 + e / 2): m.box((x, (y0 + y1) / 2, z), (w, y1 - y0, e), color, kind="leather", round=0.004)


def luggage(m):
    """Stacked too high: a brown case, a yellow mat, a green box and a stick. Everything still fits on the rack."""
    for z in (-0.52, 0.52): m.pole((-1.3, 1.585, z), (0.32, 1.585, z), 0.022, 0.022, BLACK, kind="skin")
    for x in (-1.12, 0.14):
        m.box((x, 1.56, 0), (0.07, 0.045, 1.34), BLACK, kind="painted", round=0.012)
        for s in (-1, 1): m.box((x, 1.515, s * 0.56), (0.11, 0.07, 0.07), BLACK, kind="painted", round=0.015)
    # The case, with light corners, a strap and two locks on our side.
    x0, x1, z0, z1, y0, y1 = -1.19, -0.33, -0.27, 0.49, 1.6, 1.95
    m.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), "#9a5734", kind="leather", round=0.045, rough=0.004)
    m.box(((x0 + x1) / 2, y0 + 0.235, (z0 + z1) / 2), (x1 - x0 + 0.012, 0.016, z1 - z0 + 0.012), "#5d301d", kind="leather", round=0.004)
    for x in (x0, x1):
        for z in (z0, z1):
            for y in (y0, y1): m.lump((x + (0.035 if x == x0 else -0.035), y + (0.035 if y == y0 else -0.035), z + (0.035 if z == z0 else -0.035)), (0.052, 0.052, 0.052), "#b9793f", 0.02)
    strap(m, -0.66, z0, z1, y0, y1, "#e0b878")
    for x in (-1.0, -0.47): m.box((x, y0 + 0.235, z1 + 0.014), (0.07, 0.08, 0.022), MUSTARD, kind="skin", round=0.008)
    m.box((-0.66, y0 + 0.13, z1 + 0.022), (0.13, 0.07, 0.018), CHROME, kind="skin", round=0.008)
    # The mat, with two belts and a spiral at its end.
    x, y, r = -0.09, 1.77, 0.185; m.pole((x, y, -0.5), (x, y, 0.56), r, r, "#eab02e", n=20, kind="cloth", vary=0)
    X, Y, W, H = TILES["bedroll"][0]
    for z, s in ((0.562, 1), (-0.502, -1)): ring = [(x + s * r * math.cos(math.tau * i / 20), y + r * math.sin(math.tau * i / 20), z) for i in range(20)]; m.add(ring, [range(20)], [[(X + W / 2 + W * 0.47 * math.cos(math.tau * i / 20), Y + H / 2 - H * 0.47 * math.sin(math.tau * i / 20)) for i in range(20)]], "#888888", vary=0, tint=AS_PAINTED)
    for z in (-0.26, 0.32): m.pole((x, y, z - 0.03), (x, y, z + 0.03), r + 0.012, r + 0.012, "#7a4428", n=20, kind="leather")
    # The green box, a bit crooked, with a handle and a lid.
    t = (0, -9, 0); m.box((-0.76, 2.05, 0.1), (0.6, 0.17, 0.44), "#6f9a78", turn=t, kind="painted", round=0.022); m.box((-0.76, 2.15, 0.1), (0.63, 0.05, 0.47), "#83ae8a", turn=t, kind="painted", round=0.02)
    for a, b in (((-0.9, 2.17), (-0.88, 2.235)), ((-0.88, 2.235), (-0.64, 2.235)), ((-0.64, 2.235), (-0.62, 2.17))): m.pole((*a, 0.1), (*b, 0.1), 0.016, 0.016, BLACK, kind="skin")
    for q in (-0.17, 0.17): m.box((-0.72 + q, 2.125, 0.335 + q * 0.16), (0.06, 0.08, 0.02), MUSTARD, turn=t, kind="skin", round=0.006)
    # A walking stick for later, and a rope that holds it all. More or less.
    m.pole((-1.42, 1.64, -0.43), (0.52, 1.64, -0.39), 0.034, 0.028, HONEY, end=LOG_END, rough=0.03)
    rope = [(-1.12, 1.57, 0.6), (-1.0, 1.96, 0.51), (-0.86, 2.19, 0.33), (-0.62, 2.19, -0.11), (-0.36, 1.96, -0.3), (0.14, 1.57, -0.6)]
    for a, b in zip(rope, rope[1:]): m.pole(a, b, 0.011, 0.011, "#b08a52", kind="skin")
    # He forgot his coffee on the hood.
    striped_mug(m, 1.02, 0.985, 0.34, 0.085)


def car(name):
    m = P(name, 41); U = m.rnd.uniform
    for x in WHEELS: m.box((x, 0.6, 0), (1.02, 0.5, 1.46), "#241c1a", kind="painted", round=0.01)
    m.box((0, 0.36, 0), (3.3, 0.1, 1.44), "#2a201d", kind="painted", round=0.01)
    painted = body(m); painted += door(m, 1, SAGE); painted += door(m, -1, ORANGE); dusty(m, painted)
    for s in (-1, 1):
        for c in WHEELS:
            for i in range(10): a, b = [math.pi * (i + k) / 10 for k in (0, 1)]; m.pole((c + ARCH * math.cos(a), HUB_Y + ARCH * math.sin(a), s * 0.785), (c + ARCH * math.cos(b), HUB_Y + ARCH * math.sin(b), s * 0.785), 0.032, 0.032, TRIM, kind="skin")
            wheel(m, c, s, not (s > 0 and c < 0))
        m.pole((-0.66, 0.355, s * 0.765), (0.66, 0.355, s * 0.765), 0.035, 0.035, TRIM, kind="skin")
    # The cabin: four sides with windows, and a roof.
    B = {(-1, -1): (-1.6, 0.93, -0.71), (-1, 1): (-1.6, 0.93, 0.71), (1, -1): (0.74, 0.93, -0.71), (1, 1): (0.74, 0.93, 0.71)}
    T = {(-1, -1): (-1.3, 1.45, -0.6), (-1, 1): (-1.3, 1.45, 0.6), (1, -1): (0.28, 1.45, -0.6), (1, 1): (0.28, 1.45, 0.6)}
    for s in (-1, 1):
        mid, up = (-0.44, 0.93, s * 0.71), (-0.44, 1.45, s * 0.6); back, front = (B[-1, s], mid, up, T[-1, s]), (mid, B[1, s], T[1, s], up); turned = lambda q: (q[1], q[0], q[3], q[2])
        pane(m, *(back if s > 0 else turned(back)), ORANGE, (0.07, 0.05, 0.1, 0.13) if s > 0 else (0.05, 0.07, 0.1, 0.13)); pane(m, *(front if s > 0 else turned(front)), ORANGE, (0.04, 0.08, 0.1, 0.13) if s > 0 else (0.08, 0.04, 0.1, 0.13))
    pane(m, B[1, 1], B[1, -1], T[1, -1], T[1, 1], ORANGE, (0.07, 0.07, 0.07, 0.1)); pane(m, B[-1, -1], B[-1, 1], T[-1, 1], T[-1, -1], ORANGE, (0.08, 0.08, 0.12, 0.12))
    m.box((-0.51, 1.47, 0), (1.68, 0.08, 1.28), LIGHT, kind="carpaint", round=0.035)
    for z in (-0.3, 0.28): m.pole((0.765, 0.985, z), (0.6, 1.2, z + 0.26), 0.012, 0.01, BLACK, kind="skin")
    for s in (-1, 1):
        m.pole((0.66, 0.96, s * 0.7), (0.62, 1.02, s * 0.84), 0.022, 0.022, BLACK, kind="skin"); m.box((0.62, 1.06, s * 0.9), (0.09, 0.15, 0.2), BLACK, turn=(0, s * 8, 0), kind="painted", round=0.025)
    m.box((0.62, 1.06, -0.9), (0.1, 0.16, 0.05), MUSTARD, turn=(0, -8, 0), kind="cloth", round=0.008)
    # The front: one good lamp, one broken lamp, and a bumper that hangs on tape.
    m.box((1.79, 0.7, 0), (0.05, 0.19, 0.66), BLACK, kind="painted", round=0.015)
    for i in range(3): m.box((1.815, 0.65 + i * 0.05, 0), (0.02, 0.014, 0.6), "#6a6a68", kind="skin", round=0.004)
    for z, c in ((0.54, "#fff0c4"), (-0.54, "#55585a")): m.pole((1.76, 0.71, z), (1.825, 0.71, z), 0.155, 0.15, CHROME, n=18, kind="skin"); m.pole((1.825, 0.71, z), (1.845, 0.71, z), 0.125, 0.1, c, n=18, kind="skin")
    for a in (35, -40): m.box((1.847, 0.71, -0.54), (0.012, 0.035, 0.26), MUSTARD, turn=(a, 0, 0), kind="cloth", round=0.004)
    m.box((1.87, 0.42, 0), (0.12, 0.15, 1.62), CHROME, turn=(3, 4, 0), kind="painted", round=0.035); m.box((1.9, 0.4, 0.44), (0.14, 0.17, 0.1), MUSTARD, turn=(3, 4, 0), kind="cloth", round=0.02); m.box((1.91, 0.39, 0.6), (0.135, 0.165, 0.06), "#d99a24", turn=(8, 4, 0), kind="cloth", round=0.02)
    # The back: red lamps, a plate, a sticker and an old pipe.
    m.box((-1.87, 0.42, 0), (0.12, 0.15, 1.62), CHROME, kind="painted", round=0.035)
    for s in (-1, 1): m.box((-1.805, 0.7, s * 0.54), (0.05, 0.16, 0.26), "#d23a28", kind="skin", round=0.02); m.box((-1.812, 0.7, s * 0.39), (0.04, 0.14, 0.06), "#f0a03c", kind="skin", round=0.012)
    m.pic((-1.815, 0.62, 0), (0.44, 0.2), "plate", 0, face="-x"); m.pic((-1.934, 0.42, 0.42), (0.5, 0.12), "honk", 3, face="-x")
    m.pole((-1.7, 0.3, -0.45), (-1.98, 0.28, -0.45), 0.045, 0.045, "#6f5548", kind="skin", end=BLACK)
    # An aerial with a pompom, just like his hat.
    m.pole((0.62, 0.97, -0.62), (0.42, 1.72, -0.72), 0.01, 0.007, BLACK, kind="skin"); m.lump((0.42, 1.75, -0.72), (0.06, 0.06, 0.06), "#f0c040", 0.12)
    luggage(m)
    # A bit of the forest that fell on it.
    for x, y, z in ((1.3, 0.965, -0.2), (1.45, 0.955, 0.1), (0.9, 0.995, -0.42), (0.22, 1.52, -0.2), (1.2, 0.97, 0.52)):
        for i in range(4): a = U(0, math.tau); m.leaf((x, y + 0.01, z), (x + 0.15 * math.cos(a), y + 0.02, z + 0.15 * math.sin(a)), 0.022, m.rnd.choice(["#5f8a45", "#7fa552", "#b0702f"]), 0.01)
    m.finish({"sky": ((1, 1, 1, 1), 1), "ao": True, "size": 1024})


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True); car("car")
