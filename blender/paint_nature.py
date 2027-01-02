"""Paints the forest and the camp with brush strokes: two pictures for everything.

Run from the repo root (needs opencv-python-headless, numpy and Pillow, takes a minute):
    python3 blender/paint_nature.py
nature_paint.png has the surfaces of things, such as bark, needles, stone and canvas.
Where each one is, stands in TILES. The grey ones get their color from the model.
ground_paint.png repeats over the forest floor. It has no colors, but four drawings:
grass (red), needles and twigs (green), earth (blue) and moss (alpha). The colors are
in ground.gdshader, so they are easy to change for another season.
"""
import math, os, sys
import cv2, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from brushes import R, N, col, oil, stroke
TEXTURES = os.path.join(HERE, "..", "godot", "assets", "textures")

# x, y, width and height in the picture of 2048 by 1024.
TILES = {
    "bark": [(0, 0, 512, 512)], "moss_log": [(512, 0, 768, 512)],
    "bough": [(1280, 0, 256, 256), (1536, 0, 256, 256), (1792, 0, 256, 256), (1280, 256, 256, 256)],
    "leaves": [(1536, 256, 256, 256), (1792, 256, 256, 256)],
    "moss_rock": [(0, 512, 512, 512)], "rock": [(512, 512, 512, 256)],
    "plank": [(512, 768 + i * 64, 512, 64) for i in range(4)],
    "canvas": [(1024, 512, 512, 512)], "end": [(1536, 512, 256, 256)], "plain": [(1792, 512, 256, 256)],
    "soot": [(1536, 768, 256, 256)], "moss": [(1792, 768, 256, 256)],
}
MID = 0.735  # This grey means: exactly the color of the model.


def grey(v, warm=0.0):
    """A shade around the color of the model. `warm` above 0 is sunny, below 0 is cool."""
    return np.clip(MID * v * (np.array([1, 1, 1]) + warm * np.array([0.12, 0.03, -0.14])), 0, 1)


def blot(w, h, cells, seed=None):
    """Soft spots from -1 to 1 that repeat without a seam."""
    g = N.random((cells, max(2, cells * w // h))).astype(np.float32)
    big = cv2.resize(np.tile(g, (3, 3)), (w * 3, h * 3), interpolation=cv2.INTER_CUBIC)[h:2 * h, w:2 * w]
    return (big - big.mean()) / (np.abs(big - big.mean()).max() + 1e-6)


def fill(img, pts, color, wrap=False):
    """A shape with smooth edges. With `wrap` it comes back on the other side."""
    pts, (h, w) = np.array(pts, np.float32), img.shape[:2]
    c = tuple(float(v) for v in np.clip(np.atleast_1d(color), 0, 2)) if img.ndim == 3 else float(color)
    lo, hi = pts.min(0), pts.max(0)
    xs = [0] + ([w] if wrap and lo[0] < 0 else []) + ([-w] if wrap and hi[0] > w else [])
    ys = [0] + ([h] if wrap and lo[1] < 0 else []) + ([-h] if wrap and hi[1] > h else [])
    for x in xs:
        for y in ys:
            cv2.fillPoly(img, [np.round((pts + [x, y]) * 16).astype(np.int32)], c, cv2.LINE_AA, 4)


def blade(x, y, angle, long, wide, bend=0.0, fat=0.35):
    """The outline of one touch of the brush: thin, fat and then a sharp point."""
    left, right = [], []
    for i in range(7):
        t = i / 6
        a = angle + bend * (t - 0.3)
        px, py = x + math.cos(a) * long * t, y + math.sin(a) * long * t
        q = wide / 2 * (min(1, 0.45 + t / fat * 0.55) if t < fat else 1 - ((t - fat) / (1 - fat)) ** 1.5)
        left.append((px - math.sin(a) * q, py + math.cos(a) * q))
        right.append((px + math.sin(a) * q, py - math.cos(a) * q))
    return left + right[::-1]


# --- Surfaces of things -----------------------------------------------------

def bough(s=256):
    """Three layers of hanging needles. The top of the picture is at the trunk."""
    img = np.ones((s, s, 3), np.float32) * grey(0.5, -0.8)
    for low, high in ((1.06, 0.55), (0.72, 0.26), (0.42, -0.05)):
        for kind in range(3):
            n = (24, 22, 13)[kind]
            for i in R.sample(range(n), n):
                x = (i + R.uniform(0.1, 0.9)) / n * s
                mid = (x / s - 0.5) * 2
                end = (low - 0.11 * abs(mid) + R.uniform(-0.12, 0.04)) * s
                top = (high + (0, 0.13, 0.24)[kind] + R.uniform(-0.04, 0.04)) * s
                v = (0.66, 0.96, 1.28)[kind] * R.uniform(0.87, 1.12) * (1.06 - 0.12 * mid)
                a = math.pi / 2 - mid * 0.22 + R.uniform(-0.1, 0.1)
                fill(img, blade(x, top, a, end - top, (26, 19, 11)[kind] * R.uniform(0.8, 1.2), R.uniform(-0.12, 0.12), 0.6), grey(v, (-0.7, 0.0, 0.9)[kind]))
    return oil(img, 1)


def leaf_pile(s=256):
    """Oval leaves over each other, with a light and a dark half."""
    img = np.ones((s, s, 3), np.float32) * grey(0.42, -0.8)
    for k in range(3):
        for _ in range((34, 30, 17)[k]):
            x, y, a, l = R.uniform(-8, s), R.uniform(-14, s), R.uniform(0.5, 2.6), R.uniform(48, 74)
            v = (0.62, 0.92, 1.2)[k] * R.uniform(0.88, 1.12)
            dx, dy = math.cos(a), math.sin(a)
            w = l * 0.27
            tip, mid = (x + dx * l, y + dy * l), (x + dx * l * 0.45, y + dy * l * 0.45)
            for side in (1, -1):
                out = [(x, y)] + [(x + dx * l * t - dy * w * side * q, y + dy * l * t + dx * w * side * q) for t, q in ((0.15, 0.62), (0.35, 1), (0.6, 0.92), (0.82, 0.5))] + [tip]
                fill(img, out, grey(v * (1.13 if side > 0 else 0.84), 0.7 if side > 0 else -0.3))
            stroke(img, [(x, y), mid, tip], 1.6, grey(v * 1.35, 0.8), 0.02, 1)
    return oil(img, 1)


def plates(w, h, along_x=False):
    """Long plates of bark with dark cracks in between."""
    if along_x:
        return plates(h, w).transpose(1, 0, 2)[:, ::-1]
    img = np.ones((h, w, 3), np.float32) * col("#2c1a17")
    columns = w // 52
    for i in range(columns):
        x0, y = i * w / columns, R.uniform(-160, 0)
        while y < h:
            long, wide = R.uniform(90, 230), w / columns * R.uniform(0.78, 1.05)
            base = col(R.choice(["#7d4630", "#6d3b2a", "#8a5136", "#75432f", "#633628"])) * R.uniform(0.92, 1.1)
            x = x0 + R.uniform(-5, 5)
            # Both ends are points, and plates slide over each other like scales.
            lean, thin = R.uniform(0.15, 0.85), (0.5, 0.9, 1, 1, 0.94, 0.62)
            left = [(x + wide * (lean - lean * q) + R.uniform(-3, 4), y + long * t) for t, q in zip(np.linspace(0.07, 0.92, 6), thin)]
            right = [(x + wide * (lean + (1 - lean) * q) + R.uniform(-4, 3), y + long * t) for t, q in zip(np.linspace(0.92, 0.07, 6), thin[::-1])]
            left = [(x + wide * lean, y)] + left + [(x + wide * (1 - lean), y + long)]
            fill(img, left + right, base, True)
            for _ in range(9):
                q, yy = R.uniform(0.12, 0.85), y + R.uniform(0.05, 0.55) * long
                fill(img, blade(x + wide * q, yy, math.pi / 2 + R.uniform(-0.07, 0.07), long * R.uniform(0.25, 0.45), R.uniform(5, 11)), base * R.uniform(0.74, 1.2), True)
            fill(img, blade(x + 6, y + 0.14 * long, math.pi / 2, long * 0.66, 7), base * 1.4 * np.array([1.05, 1, 0.9]), True)
            fill(img, blade(x + wide - 6, y + 0.14 * long, math.pi / 2, long * 0.7, 7), base * 0.62, True)
            y += long * R.uniform(0.84, 0.92)
    return img


MOSSES = ["#4f6a2c", "#688034", "#84953c", "#a3a848"]


def tuft(img, x, y, size, angle=math.pi / 2, n=9, tones=MOSSES, spread=0.9, wrap=False):
    for i in range(n):
        t = (i / max(1, n - 1)) ** 0.9 * (len(tones) - 1)
        c = col(tones[int(t)]) * R.uniform(0.92, 1.1)
        k = 1.25 - 0.6 * i / n
        fill(img, blade(x + R.uniform(-0.35, 0.35) * size, y + R.uniform(-0.35, 0.2) * size, angle + R.gauss(0, 0.22) * spread, size * k * R.uniform(0.7, 1.1), size * 0.34 * k), c, wrap)


def bark():
    img = plates(512, 512)
    for _ in range(4):  # Moss that grows in streaks, near the ground most of all.
        x, y = R.uniform(0, 512), R.uniform(250, 470)
        for k in range(13):
            tuft(img, x + R.gauss(0, 13), y + (k - 7) * 13, 24, n=5, tones=MOSSES[:3], wrap=True)
    return oil(img, 2)


def moss_log():
    """Bark along x. The moss is in the middle, which is the top of the log."""
    w, h = 768, 512
    img = plates(w, h, True).copy()
    for x0, x1, wide in ((40, 330, 92), (430, 600, 66), (655, 735, 40)):
        spots = []
        for _ in range(int((x1 - x0) * 0.75)):
            t = R.uniform(0, 1)
            edge = wide * (math.sin(math.pi * min(0.95, max(0.05, t))) ** 0.5) * (0.85 + 0.25 * math.sin(t * 17 + x0))
            spots.append((x0 + (x1 - x0) * t, R.uniform(-1, 1) * edge))
        for x, away in sorted(spots, key=lambda p: -abs(p[1])):
            tones = MOSSES if abs(away) < wide * 0.6 else MOSSES[:3]
            tuft(img, x, h / 2 + away, 26, math.pi / 2 * (1 if away > 0 else -1), 5, tones, 1.3)
    return oil(img, 2)


STONES = ["#737d80", "#808885", "#8c8d84", "#68747a", "#7a8280"]


def rock(w, h, moss=False):
    """Flat planes of stone in broad strokes, with cracks."""
    img = np.zeros((h, w, 3), np.float32)
    spots = [(R.uniform(0, w), R.uniform(0, h), col(R.choice(STONES)) * R.uniform(0.86, 1.14)) for _ in range(w * h // 14000)]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bent = blot(w, h, 5) * 14
    far = np.stack([np.abs(xx - a + bent) * 0.9 + np.abs(yy - b + bent + 0.5 * (xx - a)) for a, b, _ in spots])
    who = far.argmin(0)
    for i, (_, _, c) in enumerate(spots):
        img[who == i] = c
    plain = img.copy()
    for wide, n in ((26, 200), (14, 260), (7, 200)):
        for _ in range(n * w * h // 262144):
            x, y = R.uniform(0, w), R.uniform(0, h)
            c = plain[int(y), int(x)] * R.uniform(0.84, 1.17) * (1 + R.uniform(-0.04, 0.04) * np.array([1, 0.2, -1]))
            fill(img, blade(x, y, -0.55 + R.gauss(0, 0.25), wide * R.uniform(2, 4), wide), c, True)
    # Light on the edges between the planes, and dark under them.
    line = (who != np.roll(who, 2, 0)) | (who != np.roll(who, 2, 1))
    near = cv2.GaussianBlur(line.astype(np.float32), (0, 0), 1.6)
    img *= 1 + 0.34 * np.clip(near * 1.6, 0, 1)[..., None]
    img *= 1 - 0.36 * np.clip(np.roll(near, (4, 3), (0, 1)) * 1.5, 0, 1)[..., None]
    for _ in range(max(2, w * h // 70000)):
        x, y, a = R.uniform(40, w - 40), R.uniform(h * 0.3, h * 0.8), R.uniform(0.8, 2.3)
        for _ in range(R.randint(2, 4)):
            b = a + R.uniform(-0.6, 0.6)
            fill(img, blade(x + 2, y + 3, b, 40, 5), col("#a9aca2"))
            fill(img, blade(x, y, b, 42, 5), col("#3e474b"))
            x, y = x + math.cos(b) * 32, y + math.sin(b) * 32
    if moss:  # A cap of moss that hangs over the top in points.
        reach = lambda x: h * (0.3 + 0.085 * math.sin(x * math.tau / w * 3 + 1) + 0.05 * math.sin(x * math.tau / w * 7))
        for k in range(9, -1, -1):
            for _ in range(46):
                x = R.uniform(0, w)
                y = reach(x) * (k + R.uniform(0, 0.9)) / 10
                tones = ["#3f5628"] + MOSSES[:1] if k == 9 else MOSSES[:3] if k > 6 else MOSSES
                tuft(img, x, y, 36, math.pi / 2, 4, tones, 0.8, True)
        for _ in range(3):
            x, y = R.uniform(30, w - 30), R.uniform(h * 0.55, h * 0.85)
            for _ in range(9):
                tuft(img, x + R.gauss(0, 14), y + R.gauss(0, 8), 22, n=4, tones=MOSSES[:3])
    return oil(img, 2)


def plank(w=512, h=64):
    """Sawn wood with a worn light edge at the top."""
    img = np.ones((h, w, 3), np.float32) * grey(0.95)
    knots = [(R.uniform(60, w - 60), R.uniform(0.3, 0.7) * h, R.uniform(5, 8)) for _ in range(R.choice([1, 2]))]
    wave = blot(w, h, 3) * 5

    def grain(y, a, b):
        xs = np.linspace(a, b, max(5, int((b - a) / 9)))
        ys = np.full_like(xs, y) + wave[int(min(h - 1, max(0, y))), np.clip(xs, 0, w - 1).astype(int)]
        for kx, ky, r in knots:
            ys = ys + np.sign(ys - ky + 1e-3) * r * 1.4 * np.exp(-((xs - kx) / (r * 3.2)) ** 2) * np.exp(-np.abs(ys - ky) / (r * 2.4))
        return np.stack([xs, ys], 1)
    for n, wide, lo, hi in ((60, 11, 0.84, 1.12), (70, 5, 0.72, 1.2), (36, 2.4, 0.55, 1.3)):
        for _ in range(n):
            a, v = R.uniform(-60, w), R.uniform(lo, hi)
            stroke(img, grain(R.uniform(0, h), a, a + R.uniform(90, 260)), wide, grey(v, (v - 0.95) * 3), 0.03, bristles=max(1, int(wide / 2.6)))
    for kx, ky, r in knots:
        for q, v in ((1.3, 0.72), (0.95, 0.95), (0.6, 0.5)):
            cv2.ellipse(img, (int(kx), int(ky)), (int(r * 1.6 * q) + 1, int(r * q) + 1), 0, 0, 360, tuple(float(c) for c in grey(v, 0.5)), -1, cv2.LINE_AA)
    for y, v, warm in ((2, 1.36, 0.8), (h - 2, 0.55, -0.4)):
        for _ in range(26):
            a = R.uniform(-30, w)
            stroke(img, [(a, y + R.uniform(-1, 1)), (a + R.uniform(40, 120), y + R.uniform(-1, 1))], 4, grey(v * R.uniform(0.92, 1.06), warm), 0.03, 2)
    return oil(img, 1)


def canvas(s=512):
    """Tent cloth in broad, soft folds that hang down, with two sewn seams."""
    img = np.ones((s, s, 3), np.float32) * grey(1.0)
    spots = blot(s, s, 4)
    for wide, n, lo, hi in ((110, 130, 0.96, 1.04), (64, 90, 0.955, 1.045)):
        for _ in range(n):
            x, y = R.uniform(-20, s), R.uniform(-60, s)
            v = R.uniform(lo, hi) * (1 + 0.08 * spots[int(y) % s, int(x) % s])
            fill(img, blade(x, y, math.pi / 2 + R.gauss(0, 0.13), wide * R.uniform(3, 5.5), wide), grey(v, (v - 1) * 2 + 0.2))
    for x in (s // 3, 2 * s // 3):
        cv2.line(img, (x, 0), (x, s), tuple(float(c) for c in grey(0.8)), 3, cv2.LINE_AA)
        cv2.line(img, (x + 4, 0), (x + 4, s), tuple(float(c) for c in grey(1.14, 0.5)), 3, cv2.LINE_AA)
        for y in range(4, s, 17):
            cv2.line(img, (x + 9, y), (x + 9, y + 8), tuple(float(c) for c in grey(0.7)), 2, cv2.LINE_AA)
    for _ in range(90):  # The hem has seen a lot of mud.
        x = R.uniform(0, s)
        fill(img, blade(x, s + 4, -math.pi / 2 + R.gauss(0, 0.2), R.uniform(12, 44), 15), grey(R.uniform(0.66, 0.85), 0.5))
    return oil(img, 2)


def end(s=256):
    """The rings of a sawn log, with a rim of bark."""
    img = np.ones((s, s, 3), np.float32) * grey(0.45, 0.3)
    c, k = s / 2, 0
    for r in np.arange(s * 0.455, 4, -9.5):
        k += 1
        turn = np.linspace(0, math.tau, 30)[:-1]
        q = r * (1 + 0.03 * np.sin(turn * 2 + 1) + 0.025 * np.sin(turn * 5 + k * 0.3))
        fill(img, np.stack([c + 3 + q * np.cos(turn), c + 2 + q * np.sin(turn)], 1), grey((0.84, 1.14, 1.04, 1.2)[k % 4], 0.7))
    for _ in range(90):
        a, r = R.uniform(0, math.tau), R.uniform(10, s * 0.4)
        fill(img, blade(c + r * math.cos(a), c + r * math.sin(a), a + math.pi / 2, R.uniform(14, 34), 5, 0.35), grey(R.uniform(0.85, 1.25), 0.7))
    for _ in range(4):
        a = R.uniform(0, math.tau)
        fill(img, blade(c + 8 * math.cos(a), c + 8 * math.sin(a), a, R.uniform(45, 95), 5), grey(0.5, 0.3))
    return oil(img, 1)


def plain(s=256, lo=0.92, hi=1.08, angle=-0.5, tones=None):
    """Paint on metal, cloth and other smooth things."""
    img = np.ones((s, s, 3), np.float32) * (grey(1) if tones is None else col(tones[0]))
    for wide, n in ((34, 110), (17, 170), (8, 130)):
        for _ in range(n):
            v = R.uniform(lo, hi)
            c = grey(v, (v - 1) * 5) if tones is None else col(R.choice(tones)) * v
            fill(img, blade(R.uniform(0, s), R.uniform(0, s), angle + R.gauss(0, 0.25), wide * R.uniform(2, 4), wide), c, True)
    for e, v in ((1, 1.28), (s - 2, 0.7)):  # Worn at the top, dark at the bottom.
        if tones is None:
            for _ in range(16):
                fill(img, blade(R.uniform(-20, s), e, R.gauss(0, 0.02), R.uniform(40, 90), 8), grey(v * R.uniform(0.92, 1.08), v - 1))
    return oil(img, 1)


def moss(s=256):
    img = np.ones((s, s, 3), np.float32) * col("#48612c")
    for y in range(0, s + 24, 12):
        for _ in range(13):
            tuft(img, R.uniform(0, s), y + R.uniform(-8, 8), 30, n=5, wrap=True)
    return oil(img, 2)


# --- The forest floor -------------------------------------------------------

def flow(s, n, wide, long, lo, hi, angle, img, wind, spread=0.15):
    """Strokes that follow the same wind, all over a picture that repeats."""
    for _ in range(n):
        x, y = R.uniform(0, s), R.uniform(0, s)
        a = angle + 0.7 * wind[int(y), int(x)] + R.gauss(0, spread)
        fill(img, blade(x, y, a, long * R.uniform(0.6, 1.3), wide * R.uniform(0.7, 1.3), R.uniform(-0.3, 0.3)), R.uniform(lo, hi), True)


def smooth(img, r=2):
    big = np.pad(img, 16, mode="wrap")
    return oil(np.repeat(big[..., None], 3, 2), r)[16:-16, 16:-16, 0]


def grass_floor(s=1024):
    img, wind, spots = np.full((s, s), 0.45, np.float32), blot(s, s, 3), blot(s, s, 5)
    flow(s, 500, 46, 190, 0.34, 0.56, -0.35, img, wind)
    flow(s, 800, 24, 130, 0.3, 0.64, -0.35, img, wind)
    flow(s, 700, 11, 80, 0.3, 0.72, -0.35, img, wind)
    img += 0.07 * spots
    for _ in range(85):  # Little tufts.
        x, y, k = R.uniform(0, s), R.uniform(0, s), R.uniform(0.8, 1.4)
        for i, v in enumerate((0.22, 0.24, 0.66, 0.78, 0.88)):
            a = -math.pi / 2 + (i - 2) * 0.3 + R.uniform(-0.15, 0.15)
            fill(img, blade(x + (i - 2) * 4 * k, y, a, R.uniform(26, 46) * k, 9 * k, 0.3), v, True)
    return smooth(img)


def needle_floor(s=1024):
    """Dark ground under the trees. Above 0.75 it is a fallen twig, which the shader makes brown."""
    img, wind, spots = np.full((s, s), 0.3, np.float32), blot(s, s, 3), blot(s, s, 6)
    flow(s, 500, 40, 130, 0.18, 0.44, 0.5, img, wind, 0.5)
    flow(s, 900, 17, 70, 0.14, 0.54, 0.5, img, wind, 0.6)
    img = np.clip(img + 0.08 * spots, 0.02, 0.62).astype(np.float32)
    for _ in range(170):
        x, y, a = R.uniform(0, s), R.uniform(0, s), R.uniform(0, math.tau)
        for _ in range(R.choice([1, 2, 3])):
            b, l = a + R.gauss(0, 0.35), R.uniform(24, 54)
            px, py = x + R.gauss(0, 9), y + R.gauss(0, 9)
            fill(img, blade(px + 2, py + 3, b, l, 7), 0.08, True)
            fill(img, blade(px, py, b, l, 7), R.uniform(0.84, 0.98), True)
    return smooth(img, 1)


def earth_floor(s=1024):
    """Trodden earth with a few small stones. Above 0.8 it is stone."""
    img, wind, spots = np.full((s, s), 0.45, np.float32), blot(s, s, 3), blot(s, s, 4)
    flow(s, 420, 52, 210, 0.34, 0.56, -0.25, img, wind)
    flow(s, 650, 24, 140, 0.28, 0.62, -0.25, img, wind)
    flow(s, 500, 9, 80, 0.24, 0.68, -0.25, img, wind)
    img = np.clip(img + 0.1 * spots, 0.02, 0.74).astype(np.float32)
    for _ in range(46):
        x, y, r, turn = R.uniform(0, s), R.uniform(0, s), R.uniform(6, 15), R.uniform(0, 3)
        ring = [(math.cos(turn + i * 0.9) * r * R.uniform(0.85, 1.1) * 1.3, math.sin(turn + i * 0.9) * r * R.uniform(0.85, 1.1)) for i in range(7)]
        fill(img, [(x + a + 3, y + b + 4) for a, b in ring], 0.12, True)
        fill(img, [(x + a, y + b) for a, b in ring], 0.86, True)
        fill(img, [(x + a * 0.6 - r * 0.25, y + b * 0.55 - r * 0.25) for a, b in ring], 0.99, True)
    return smooth(img, 1)


def moss_floor(s=1024):
    """Cushions of moss: light on top, and dark between them."""
    img = np.full((s, s), 0.12, np.float32)
    cushions = sorted(((R.uniform(0, s), R.uniform(0, s), R.uniform(46, 92)) for _ in range(150)), key=lambda c: c[1])
    for x, y, r in cushions:
        for k in range(44):
            t = k / 43
            a = R.uniform(0, math.tau)
            away = (1 - t) ** 0.6 * r
            px, py = x + math.cos(a) * away, y + math.sin(a) * away * 0.55 - r * 0.25 * t
            fill(img, blade(px, py, math.pi / 2 - math.cos(a) * 0.8 * (1 - t) + R.gauss(0, 0.15), r * 0.42, r * 0.16), (0.24 + 0.6 * t) * R.uniform(0.85, 1.12), True)
    return smooth(img, 1)


def save(img, name):
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TEXTURES, name), optimize=True)


if __name__ == "__main__":
    atlas = np.full((1024, 2048, 3), MID, np.float32)
    makers = {"bark": bark, "moss_log": moss_log, "bough": bough, "leaves": leaf_pile, "moss_rock": lambda: rock(512, 512, True), "rock": lambda: rock(512, 256),
              "plank": plank, "canvas": canvas, "end": end, "plain": plain, "soot": lambda: plain(256, 0.7, 1.3, 1.5, ["#2b2523", "#3a322e", "#1f1a19", "#4a4039"]), "moss": moss}
    for name, tiles in TILES.items():
        for x, y, w, h in tiles:
            atlas[y:y + h, x:x + w] = np.clip(makers[name](), 0, 1)
    save(atlas, "nature_paint.png")
    save(np.stack([grass_floor(), needle_floor(), earth_floor(), moss_floor()], -1), "ground_paint.png")
