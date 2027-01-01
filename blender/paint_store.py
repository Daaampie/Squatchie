"""Paints Bass Squatch with brush strokes: one big picture with everything on it.

Run from the repo root (needs opencv-python-headless, numpy and Pillow, takes a minute):
    python3 blender/paint_store.py
The left half has surfaces, such as wood and stone, that get their color from the
model. The right half has signs and pictures. The name of the store is STORE_NAME.
Afterwards, nothing else has to run again, unless things moved to another place.
"""
import math, os, random
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "godot", "assets", "textures", "store_paint.png")
FONT = os.path.join(HERE, "fonts", "Rye.ttf")

# The name on the sign outside. It is only written here.
STORE_NAME = "BASS SQUATCH"

R = random.Random(5); N = np.random.default_rng(5)
atlas = np.full((2048, 4096, 3), 0.735, np.float32)
MID = 0.735  # This grey means: exactly the tint.

def hexa(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def col(c): return hexa(c) if isinstance(c, str) else np.array(c, np.float32)
def noise(w, h, cells_x, cells_y, wrap=False):
    g = N.random((max(2, cells_y) + 1, max(2, cells_x) + 1)).astype(np.float32)
    if wrap: g[:, -1] = g[:, 0]
    return cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * 2 - 1

def stroke(img, pts, width, color, jitter=0.05, bristles=None, wrap=0, taper=True):
    """One brush stroke: thin hairs next to each other, each a slightly different shade."""
    p = np.array(pts, np.float32); d = np.gradient(p, axis=0)
    side = np.stack([-d[:, 1], d[:, 0]], 1); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-6
    n = bristles or max(2, int(width / 1.6)); color = col(color)
    t = np.linspace(0, 1, len(p))[:, None]
    fat = (np.minimum(1, np.minimum(t, 1 - t) * 5 + 0.35)) if taper else np.ones_like(t)
    for i in range(n):
        off = (i / max(1, n - 1) - 0.5) * width
        q = p + side * off * fat
        a, b = (R.uniform(0, 0.12), R.uniform(0.86, 1)) if taper and len(p) > 5 else (0, 1)
        q = q[int(a * len(q)):max(2, int(math.ceil(b * len(q))))]
        c = tuple(float(x) for x in np.clip(color * (1 + R.gauss(0, jitter)), 0, 1))
        for s in ((-wrap, 0, wrap) if wrap else (0,)):
            cv2.polylines(img, [np.round((q + [s, 0]) * 16).astype(np.int32)], False, c, max(1, int(round(width / n + 0.6))), cv2.LINE_AA, 4)

def oil(img, r=3):
    """Turns small noise into dabs of paint with clear edges (Kuwahara filter, 8 directions)."""
    k = 2 * r + 1; yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; best = None
    for i in range(8):
        a = math.tau * i / 8
        w = np.exp(-((xx - math.cos(a) * r * 0.55) ** 2 + (yy - math.sin(a) * r * 0.55) ** 2) / (0.35 * r * r)).astype(np.float32); w /= w.sum()
        m = cv2.filter2D(img, -1, w, borderType=cv2.BORDER_REFLECT); v = np.maximum(cv2.filter2D(img * img, -1, w, borderType=cv2.BORDER_REFLECT) - m * m, 0).sum(2, keepdims=True)
        q = 1 / (1e-5 + v) ** 2.0
        best = [m * q, q] if best is None else [best[0] + m * q, best[1] + q]
    return best[0] / best[1]

def repaint(ref, brushes=(28, 14, 7, 3.5), jitter=0.045, thresh=(0.0, 0.05, 0.05, 0.05), seed_dir=None):
    """Paints a picture again with real brush strokes, from a big brush to a small one."""
    h, w = ref.shape[:2]; img = np.ones_like(ref) * ref.mean((0, 1))
    for b, th in zip(brushes, thresh):
        soft = cv2.GaussianBlur(ref, (0, 0), b * 0.32 + 0.3); g = cv2.GaussianBlur(cv2.cvtColor(soft, cv2.COLOR_RGB2GRAY), (0, 0), b * 0.5 + 1)
        gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
        step = max(2, b * 0.5); diff = np.abs(img - soft).sum(2); spots = []
        for y in np.arange(0, h, step):
            for x in np.arange(0, w, step):
                xi, yi = min(w - 1, max(0, int(x + R.uniform(-step, step)))), min(h - 1, max(0, int(y + R.uniform(-step, step))))
                if diff[yi, xi] > th: spots.append((xi, yi))
        R.shuffle(spots)
        for x, y in spots:
            c, pts, last = soft[y, x], [(x, y)], None; px, py = float(x), float(y)
            for _ in range(5):
                xi, yi = min(w - 1, max(0, int(px))), min(h - 1, max(0, int(py)))
                dx, dy = -gy[yi, xi], gx[yi, xi]; l = math.hypot(dx, dy)
                if l < 1e-3: dx, dy, l = 1, 0.15 * math.sin(x * 0.02), 1
                dx, dy = dx / l, dy / l
                if last and dx * last[0] + dy * last[1] < 0: dx, dy = -dx, -dy
                last = (dx, dy); px += dx * b * 0.8; py += dy * b * 0.8
                if np.abs(soft[min(h - 1, max(0, int(py))), min(w - 1, max(0, int(px)))] - c).sum() > 0.25: break
                pts.append((px, py))
            if len(pts) > 1: stroke(img, pts, b, c * (1 + R.gauss(0, jitter)) + N.normal(0, jitter * 0.25, 3), 0.03)
    return np.clip(img, 0, 1)

# ---------------------------------------------------------------- Surfaces
WARM, COOL = np.array([1.1, 1.0, 0.86]), np.array([0.92, 0.97, 1.1])
def grey(v, t=0.0):
    """A shade around the tint. t above 0 is warmer, below 0 is cooler."""
    return np.clip(MID * v * (1 + (WARM - 1) * max(t, 0) + (COOL - 1) * max(-t, 0)), 0, 1)

def wood(w, h, kind="plank", dark=1.0):
    img = np.ones((h, w, 3), np.float32) * grey(0.95 * dark)
    knots = [(R.uniform(0, w), R.uniform(0.25, 0.75) * h, R.uniform(5, 9)) for _ in range(R.choice([1, 2, 2, 3]))]
    wave = noise(w, h, 7, 2, True) * 5
    def line(y, a, b):
        xs = np.linspace(a, b, max(6, int((b - a) / 9))); ys = np.full_like(xs, y)
        ys += wave[int(min(h - 1, max(0, y))), (xs.astype(int)) % w]
        for kx, ky, r in knots:
            dx = (xs - kx + w / 2) % w - w / 2; dy = ys - ky
            ys = ys + np.sign(dy + 1e-3) * r * 1.5 * np.exp(-(dx / (r * 3.2)) ** 2) * np.exp(-np.abs(dy) / (r * 2.4))
        return np.stack([xs, ys], 1)
    for n, wd, lo, hi, ln in ((130, 13, 0.82, 1.1, 260), (240, 6, 0.74, 1.18, 200), (200, 2.6, 0.62, 1.26, 150)):
        for _ in range(n):
            a = R.uniform(0, w); v = R.uniform(lo, hi) * dark
            stroke(img, line(R.uniform(0, h), a, a + R.uniform(0.4, 1.2) * ln), wd, grey(v, (v - 0.95) * 4), 0.045, wrap=w)
    for kx, ky, r in knots:
        for q, v in ((1.5, 0.7), (1.15, 0.9), (0.85, 0.6), (0.45, 0.42)):
            for s in (-w, 0, w): cv2.ellipse(img, ((kx + s), ky), (r * 2.6 * q, r * 1.7 * q), 0, (0, 0), 0) if False else cv2.ellipse(img, (int(kx + s), int(ky)), (int(r * 1.5 * q) + 1, int(r * q) + 1), 0, 0, 360, tuple(float(x) for x in grey(v * dark, 0.4)), -1, cv2.LINE_AA)
    for _ in range(9 if kind == "log" else 5):  # Cracks, with a lit lower lip.
        a, l, y = R.uniform(0, w), R.uniform(50, 230), R.uniform(0.15, 0.85) * h
        c = line(y, a, a + l); stroke(img, c, 2.4, grey(0.45, -0.3), 0.05, 2, w); stroke(img, c + [0, 2.6], 1.3, grey(1.3, 0.5), 0.05, 1, w)
    if kind == "plank":  # Worn light edge on top, a dark one below.
        for y, v, t, wd, n in ((2, 1.34, 0.7, 5, 46), (6, 1.18, 0.6, 4, 26), (h - 2, 0.5, -0.5, 7, 60), (h - 8, 0.74, -0.2, 5, 30)):
            for _ in range(n):
                a = R.uniform(0, w); stroke(img, line(y, a, a + R.uniform(30, 120)) * [1, 0] + [0, y + R.uniform(-1.5, 1.5)], wd, grey(v * R.uniform(0.9, 1.06), t), 0.05, wrap=w)
    else:  # Patches of bark that stayed on the log.
        for _ in range(4):
            a, y = R.uniform(0, w), R.uniform(0, h)
            for _ in range(14): b = a + R.uniform(-45, 45); stroke(img, line(y + R.uniform(-9, 9), b, b + R.uniform(20, 60)), 5, grey(R.uniform(0.55, 0.74), 0.1), 0.07, wrap=w)
    big = np.concatenate([img[:, -32:], img, img[:, :32]], 1)
    return oil(big, 2)[:, 32:-32]

def stone(w=256, h=256, moss=False):
    img = np.ones((h, w, 3), np.float32) * grey(0.92); P = [(R.uniform(0, w), R.uniform(0, h), R.uniform(0.84, 1.08), R.uniform(-0.6, 0.6)) for _ in range(9)]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); warp = noise(w, h, 5, 5) * 20
    d = np.stack([(xx + warp - a) ** 2 + (yy + warp.T[:h, :w] - b) ** 2 for a, b, _, _ in P]); who = d.argmin(0)
    for i, (_, _, v, t) in enumerate(P): img[who == i] = grey(v, t)
    img *= (1.12 - 0.3 * yy / h)[..., None]
    for n, wd in ((240, 20), (420, 9), (360, 4)):
        for _ in range(n):
            x, y = R.uniform(0, w), R.uniform(0, h); a = R.uniform(-0.7, 0.5) + 0.8 * warp[int(y), int(x)] / 20; l = wd * R.uniform(1, 2.4)
            c = img[int(y), int(x)] * R.uniform(0.91, 1.1) * (1 + np.array([1, 0.2, -1]) * R.uniform(-0.012, 0.012))
            stroke(img, [(x - l * math.cos(a), y - l * math.sin(a)), (x, y + R.uniform(-2, 2)), (x + l * math.cos(a), y + l * math.sin(a))], wd, c, 0.03)
    for _ in range(3):
        x, y, a = R.uniform(40, w - 40), R.uniform(30, h - 60), R.uniform(0.3, 2.6); pts = [(x, y)]
        for _ in range(R.randint(4, 8)): a += R.uniform(-0.7, 0.7); x += 15 * math.cos(a); y += 15 * math.sin(a); pts.append((x, y))
        stroke(img, pts, 3.5, grey(0.5, -0.5), 0.05, 2); stroke(img, np.array(pts) + [1, 3.5], 2, grey(1.25, 0.3), 0.05, 1)
    for _ in range(90): x, y = R.uniform(0, w), R.uniform(0, h); cv2.circle(img, (int(x), int(y)), R.randint(1, 3), tuple(float(q) for q in grey(R.choice([0.66, 1.25]), 0)), -1, cv2.LINE_AA)
    if moss:
        for _ in range(420):
            x, y = R.uniform(0, w), h - abs(R.gauss(0, 0.17)) * h - 6 * math.sin(x * 0.07); g = np.array([0.6, 0.7, 0.42]) * R.uniform(0.7, 1.2)
            stroke(img, [(x, y), (x + R.uniform(-4, 4), y - R.uniform(6, 13))], R.uniform(4, 8), np.clip(g, 0, 1), 0.08)
    for side in range(4):  # Light on the top edges, dark below.
        for _ in range(26):
            q, l, e = R.uniform(0, w), R.uniform(20, 70), R.uniform(1, 9)
            v, t = ((1.38, 0.7), (1.12, 0.3), (0.5, -0.8), (0.64, -0.6))[side]
            a, b = (q, e), (q + l, e + R.uniform(-3, 3))
            if side in (1, 3): a, b = (a[1], a[0]), (b[1], b[0])
            if side == 2: a, b = (a[0], h - a[1]), (b[0], h - b[1])
            if side == 3: a, b = (w - a[0], a[1]), (w - b[0], b[1])
            stroke(img, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 7, grey(v * R.uniform(0.9, 1.05), t), 0.05)
    return oil(img, 3)

def endgrain(s=256):
    img = np.ones((s, s, 3), np.float32) * grey(1.05, 0.5); c = s / 2
    for r in np.arange(3, s * 0.72, 3.2):
        v = 1.08 + 0.17 * math.sin(r * 0.42) + 0.1 * math.sin(r * 0.17); n = max(8, int(r * 0.5))
        for _ in range(max(3, int(r / 7))):
            a0 = R.uniform(0, math.tau); a = np.linspace(a0, a0 + R.uniform(0.5, 1.6), n); q = r * (1 + 0.06 * np.sin(a * 2 + 1) + 0.03 * np.sin(a * 5))
            stroke(img, np.stack([c + 7 + q * np.cos(a), c + 4 + q * np.sin(a)], 1), 4, grey(v * R.uniform(0.9, 1.08), 0.5), 0.04, 2)
    for _ in range(9):
        a = R.uniform(0, math.tau); l = R.uniform(40, 110); stroke(img, [(c + 7 + k * l * math.cos(a + 0.12 * k), c + 4 + k * l * math.sin(a + 0.12 * k)) for k in (0.1, 0.4, 0.7, 1)], 3, grey(0.55, 0.2), 0.05, 2)
    return oil(img, 2)

def dabs(w, h, n, wd, l, angle, lo=0.85, hi=1.15, spread=0.3, shade=0.15, warm=0.5, edge=True, base=1.0, r=2):
    """Cloth, leather, fur, skin, metal and leaves: layers of short strokes."""
    img = np.ones((h, w, 3), np.float32) * grey(base); blot = noise(w, h, 4, 4)
    for k in (1.8, 1.0, 0.55):
        for _ in range(int(n / k)):
            x, y = R.uniform(0, w), R.uniform(0, h); a = angle + R.gauss(0, spread); v = R.uniform(lo, hi) * (1 + 0.12 * blot[int(y), int(x)]) * (1 + shade * (0.5 - y / h)) * base
            q = l * k * R.uniform(0.6, 1.3); stroke(img, [(x - q * math.cos(a) / 2, y - q * math.sin(a) / 2), (x + R.uniform(-1, 1), y + R.uniform(-1, 1)), (x + q * math.cos(a) / 2, y + q * math.sin(a) / 2)], wd * k, grey(v, (v - 1) * 3 * warm), 0.05)
    if edge:
        for _ in range(70):
            q, e = R.uniform(0, 1), R.uniform(1, 6); g = R.uniform(18, 60)
            for a, b, v, t in (((q * w, e), (q * w + g, e), 1.28, 0.6), ((e, q * h), (e, q * h + g), 1.1, 0.3), ((q * w, h - e), (q * w + g, h - e), 0.6, -0.5), ((w - e, q * h), (w - e, q * h + g), 0.76, -0.4)):
                stroke(img, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], 5, grey(v * R.uniform(0.9, 1.08), t), 0.05)
    return oil(img, r)

def plaid(s=256):
    img = dabs(s, s, 500, 5, 26, 0, 0.92, 1.08, edge=False)
    for i in range(8):
        a = i * 32 + 4
        for ax in (0, 1):
            for wd, v, o in ((15, 0.9, 0), (3, 1.1, 15)):
                if i % 2 and wd == 15: continue
                for off in np.arange(-wd / 2, wd / 2, 2.2):
                    for st in range(0, s, 9):
                        p, q = (st, a + off + o), (st + 7, a + off + o + R.uniform(-1, 1))
                        if ax: p, q = p[::-1], q[::-1]
                        m = img[min(s - 1, int(p[1])), min(s - 1, int(p[0]))] * v
                        stroke(img, [p, q], 2.2, m, 0.07, 1)
    return np.clip(img, 0, 1)

def shingles(w=1024, h=128):
    img = wood(w, h, "plank", 0.95) * 0.5 + 0.5 * dabs(w, h, 900, 7, 50, 1.55, 0.7, 1.2, 0.1, edge=False); x = 0
    while x < w:
        g = min(R.uniform(34, 62), w - x); g = w - x if w - x - g < 24 else g; v = R.uniform(0.78, 1.16); low = h - R.uniform(3, 15)
        for _ in range(int(g * 1.6)):
            a = x + R.uniform(1, g - 1); y = R.uniform(0, low); stroke(img, [(a, y), (a + R.uniform(-1, 1), min(low, y + R.uniform(12, 50)))], 4.5, grey(v * R.uniform(0.86, 1.12) * (1.1 - 0.16 * y / h), R.uniform(-0.3, 0.6)), 0.05)
        stroke(img, [(x + 1, 0), (x + 1, h)], 3.4, grey(0.42, -0.7), 0.05, 2, taper=False); stroke(img, [(x + 4, 4), (x + 4, low - 4)], 2, grey(1.3, 0.3), 0.05, 1)
        stroke(img, [(x + 2, low - 2), (x + g / 2, low + R.uniform(-3, 1)), (x + g - 2, low - 2)], 5, grey(1.34, 0.5), 0.07)
        cv2.rectangle(img, (int(x), int(low) + 2), (int(x + g), h), tuple(float(q) for q in grey(0.38, -0.8)), -1); x += g
    return oil(img, 2)

def put(x, y, im): atlas[y:y + im.shape[0], x:x + im.shape[1]] = np.clip(im, 0, 1)
for i in range(4): put(0, i * 128, wood(1024, 128, "plank"))
for i in range(4): put(1024, i * 128, wood(1024, 128, "log"))
for i in range(8): put(i * 256, 512, stone(moss=i in (5, 7)))
tiles = [endgrain(), plaid(), dabs(256, 256, 900, 4, 22, 1.57, 0.88, 1.1, 0.06), dabs(256, 256, 700, 9, 20, 0.5, 0.8, 1.18, 1.0), dabs(256, 256, 800, 8, 46, 0.05, 0.9, 1.1, 0.08),
         dabs(256, 256, 1400, 5, 20, 1.5, 0.6, 1.3, 0.35), dabs(256, 256, 420, 15, 26, 0.3, 0.93, 1.06, 1.2, 0.06, 0.8, False, r=3), dabs(256, 256, 900, 10, 26, 0.9, 0.55, 1.35, 0.8, 0.3)]
# end, plaid, cloth, leather, painted, fur, skin, leaves
im = tiles[4]
for _ in range(26):  # Chips in the paint.
    e = R.choice([0, 1, 2, 3]); q = R.uniform(0, 256); x, y = ((q, R.uniform(0, 9)), (R.uniform(0, 9), q), (q, 256 - R.uniform(0, 9)), (256 - R.uniform(0, 9), q))[e]
    cv2.ellipse(im, (int(x), int(y)), (R.randint(3, 9), R.randint(2, 6)), R.uniform(0, 180), 0, 360, tuple(float(v) for v in grey(1.36, 0.4)), -1, cv2.LINE_AA)
for i, t in enumerate(tiles): put(i * 256, 768, t)
for i in range(2): put(i * 1024, 1024, shingles())
for i in range(2): put(i * 1024, 1152, wood(1024, 128, "log", 0.9))

# Without edges, to lay over the ground and the trees: 512 x 512.
put(0, 1280, dabs(512, 512, 1500, 17, 44, 0.12, 0.86, 1.13, 0.45, 0, 0.7, False, 1.0, 3)); put(512, 1280, dabs(512, 512, 2600, 9, 40, 1.35, 0.72, 1.24, 0.3, 0, 0.6, False, 1.0, 2)); put(1024, 1280, dabs(512, 512, 2200, 10, 24, 0.4, 0.84, 1.14, 0.9, 0, 0.6, False, 1.0, 2))

# ---------------------------------------------------------------- Pictures (x from 2048)
def canvas(w, h): return Image.new("RGB", (w * 2, h * 2)), lambda p: [(a * 2, b * 2) for a, b in p]
def done(im): return np.asarray(im.resize((im.width // 2, im.height // 2), Image.LANCZOS), np.float32) / 255
def rgb8(c): return tuple(int(v * 255) for v in np.clip(col(c), 0, 1))
def fade(im, box, a, b):
    x0, y0, x1, y1 = [v * 2 for v in box]; d = ImageDraw.Draw(im); a, b = col(a), col(b)
    for y in range(int(y0), int(y1)): d.line([(x0, y), (x1, y)], fill=rgb8(a + (b - a) * (y - y0) / (y1 - y0)))
def pine(d, x, y, t, c, c2, lean=0):
    for k in range(6):
        f = k / 6; yy = y - t * f * 0.86; wd = t * 0.27 * (1 - f) + 2
        d.polygon([(2 * (x - wd), 2 * yy), (2 * (x - wd * 0.35), 2 * (yy - t * 0.07)), (2 * (x - wd * 0.55), 2 * (yy - t * 0.1)), (2 * (x + lean), 2 * (yy - t * 0.3)), (2 * (x + wd * 0.5), 2 * (yy - t * 0.1)), (2 * (x + wd), 2 * yy), (2 * x, 2 * (yy + t * 0.03))], fill=rgb8(c))
        d.polygon([(2 * (x - wd), 2 * yy), (2 * (x - wd * 0.4), 2 * (yy - t * 0.1)), (2 * (x + lean), 2 * (yy - t * 0.3)), (2 * (x - wd * 0.15), 2 * yy)], fill=rgb8(c2))
def letters(words, size, w, h, color, dark, bounce=2.0, spacing=1, x0=None, font=None):
    """Letters painted by hand: each one a bit crooked, with a shadow and a light side."""
    f = ImageFont.truetype(font or FONT, size * 2); lay = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0)); wide = sum(f.getlength(c) + spacing * 2 for c in words) - spacing * 2
    x = (w * 2 - wide) / 2 if x0 is None else x0 * 2; asc = f.getbbox("H"); y = h - (asc[1] + asc[3]) / 2
    for c in words:
        g = Image.new("RGBA", lay.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(g); b = R.uniform(-bounce, bounce) * 2
        k = max(2, size // 13)
        for o in range(1, k + 1): dd.text((x + o * 1.3, y + b + o * 1.6), c, font=f, fill=rgb8(dark) + (255,))
        dd.text((x, y + b), c, font=f, fill=rgb8(color) + (255,))
        g = g.rotate(R.uniform(-1.3, 1.3), center=(x + f.getlength(c) / 2, h), resample=Image.BICUBIC); lay.alpha_composite(g); x += f.getlength(c) + spacing * 2
    return lay
def over(img, lay, worn=0.05):
    a = np.asarray(lay.resize((lay.width // 2, lay.height // 2), Image.LANCZOS), np.float32) / 255; al = a[..., 3:]; c = a[..., :3] / np.maximum(al, 1e-3)
    h, w = img.shape[:2]; br = 1 + 0.09 * noise(w, h, w // 6, h // 3)[..., None] + np.linspace(0.07, -0.1, h)[:, None, None]
    al = al * (1 - worn * 5 * (noise(w, h, w // 5, h // 4) > 0.78)[..., None]); return np.clip(img * (1 - al) + c * br * al, 0, 1)
def board(w, h, tint, planks=1):
    s = np.concatenate([wood(1024, 128, "plank")[:, :w] if w <= 1024 else wood(w, 128, "plank") for _ in range(planks)], 0)
    return np.clip(cv2.resize(s, (w, h), interpolation=cv2.INTER_AREA) / MID * col(tint), 0, 1)
def foot(d, x, y, s, c, hair=True):
    pts = []
    for i in range(44):
        t = math.tau * i / 44; k = 1 + (0.1 if hair and i % 2 else 0); wd = 0.235 + 0.05 * math.sin(t) * 1.0
        pts.append((2 * (x + s * (wd * k * math.cos(t) * (1 + 0.22 * math.sin(t)) + 0.03 * math.sin(t))), 2 * (y + s * (0.12 - 0.37 * k * math.sin(t)))))
    d.polygon(pts, fill=c)
    for a, b, r in ((-0.19, -0.33, 0.1), (-0.035, -0.4, 0.074), (0.085, -0.395, 0.063), (0.19, -0.35, 0.056), (0.275, -0.275, 0.048)):
        d.ellipse([2 * (x + s * (a - r)), 2 * (y + s * (b - r * 1.25)), 2 * (x + s * (a + r)), 2 * (y + s * (b + r * 1.25))], fill=c)
def bass(d, x, y, l, flip=1, back="#3f5a2c", side="#7f9a4a", belly="#efe6b8", mark="#2c3f22", angle=0.0):
    ca, sa = math.cos(angle), math.sin(angle)
    def P(q): return [(2 * (x + l * (flip * (a * ca - b * sa))), 2 * (y - l * (a * sa + b * ca))) for a, b in q]
    fin = rgb8(col(side) * 0.72)
    d.polygon(P([(-0.38, 0.05), (-0.62, 0.21), (-0.56, 0.02), (-0.63, -0.17), (-0.38, -0.04)]), fill=fin)
    d.polygon(P([(0.16, 0.14), (0.1, 0.27), (0.02, 0.25), (-0.02, 0.29), (-0.1, 0.2), (-0.16, 0.24), (-0.28, 0.09)]), fill=fin); d.polygon(P([(-0.1, -0.1), (-0.17, -0.25), (-0.28, -0.07)]), fill=fin)
    up = [(0.5, 0.0), (0.42, 0.07), (0.3, 0.125), (0.1, 0.165), (-0.12, 0.14), (-0.3, 0.07), (-0.42, 0.045)]; lo = [(-0.42, -0.04), (-0.28, -0.07), (-0.05, -0.14), (0.15, -0.16), (0.33, -0.125), (0.46, -0.06)]
    d.polygon(P(up + lo), fill=rgb8(side)); d.polygon(P(up + [(-0.3, 0.02), (0.0, 0.06), (0.3, 0.05)]), fill=rgb8(back)); d.polygon(P(lo + [(0.4, -0.045), (0.1, -0.06), (-0.2, -0.025)]), fill=rgb8(belly))
    for i in range(9): a = -0.36 + i * 0.07; d.polygon(P([(a, 0.015), (a + 0.03, 0.04 + 0.012 * (i % 3)), (a + 0.062, 0.012), (a + 0.03, -0.018 - 0.01 * (i % 2))]), fill=rgb8(mark))
    d.line(P([(0.5, -0.005), (0.4, -0.03), (0.33, -0.05)]), fill=rgb8(mark), width=max(2, int(l * 0.02))); d.line(P([(0.24, 0.09), (0.2, 0.0), (0.24, -0.09)]), fill=rgb8(col(back) * 0.8), width=max(2, int(l * 0.018)))
    d.polygon(P([(0.17, -0.03), (0.02, -0.1), (0.05, -0.02)]), fill=fin); e = P([(0.37, 0.045)])[0]; r = l * 0.048
    d.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=rgb8("#f2d263")); d.ellipse([e[0] - r * .6, e[1] - r * .6, e[0] + r * .6, e[1] + r * .6], fill=(20, 20, 18)); d.ellipse([e[0] - r * .1, e[1] - r * .5, e[0] + r * .3, e[1] - r * .1], fill=(255, 255, 255))

X = 2048
# The wall painting, 1024 x 320: our river bend at sunset, and somebody tiny.
im, _ = canvas(1024, 320); d = ImageDraw.Draw(im); fade(im, (0, 0, 1024, 120), "#3f5f7d", "#e79a63"); fade(im, (0, 120, 1024, 210), "#e79a63", "#ffdf9a")
d.ellipse([2 * 640, 2 * 96, 2 * 712, 2 * 168], fill=rgb8("#fff3c9"))
for i in range(17):
    a, b, l = R.uniform(0, 1024), R.uniform(12, 130), R.uniform(60, 190); d.ellipse([2 * a, 2 * b, 2 * (a + l), 2 * (b + R.uniform(5, 14))], fill=rgb8(col(R.choice(["#f4b27a", "#d98267", "#b77f86", "#ffd197"]))))
def ridge(y, amp, c, seed, step=8):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(4)]; p = [(x, y - amp * (0.5 * math.sin(x / 130 + ph[0]) + 0.3 * math.sin(x / 57 + ph[1]) + 0.13 * math.sin(x / 23 + ph[2]) + 0.05 * r.uniform(-1, 1))) for x in range(0, 1032, step)]
    d.polygon([(0, 640)] + [(2 * a, 2 * b) for a, b in p] + [(2064, 640)], fill=rgb8(c)); return p
ridge(150, 60, "#8f7f93", 3)
for x, y in ((180, 104), (420, 98), (870, 92)): pass
ridge(178, 42, "#6a7488", 8); ridge(205, 26, "#4a6a72", 12)
for i in range(70): pine(d, i * 15 + R.uniform(-5, 5), 232 + 5 * math.sin(i), R.uniform(26, 44), "#335a58", "#4a766a")
ridge(238, 12, "#3c6450", 20)
water = [(520, 236), (610, 236), (560, 252), (700, 268), (880, 290), (960, 320), (380, 320), (470, 290), (500, 262)]; d.polygon([(2 * a, 2 * b) for a, b in water], fill=rgb8("#f0b981"))
for i in range(34): a, b = R.uniform(430, 860), R.uniform(246, 318); d.line([2 * a, 2 * b, 2 * (a + R.uniform(20, 70)), 2 * b], fill=rgb8(R.choice(["#ffe3ae", "#8fa3a0", "#5f8a8c", "#ffd08c"])), width=5)
d.polygon([(0, 640), (0, 2 * 262), (2 * 200, 2 * 270), (2 * 400, 2 * 296), (2 * 440, 640)], fill=rgb8("#2f5441")); d.polygon([(2048, 640), (2048, 2 * 258), (2 * 850, 2 * 272), (2 * 760, 2 * 290), (2 * 900, 640)], fill=rgb8("#2f5441"))
for i in range(15): a = R.choice([R.uniform(0, 300), R.uniform(880, 1024)]); pine(d, a, 300 + R.uniform(0, 26), R.uniform(90, 150), "#1f4038", "#34614c")
paint = repaint(done(im), (26, 13, 7, 4))
for i in range(60):
    b = R.uniform(244, 316); f = (b - 244) / 72; a = R.uniform(525 - 110 * f, 600 + 260 * f); l = R.uniform(12, 50) * (.5 + f); stroke(paint, [(a, b), (a + l / 2, b + 1), (a + l, b)], 3.5, R.choice(["#ffe9bd", "#a77f7c", "#6f8f95", "#d98f6a", "#ffcf90"]), .05)
im2 = Image.fromarray((paint * 255).astype(np.uint8)).resize((2048, 640), Image.LANCZOS); d = ImageDraw.Draw(im2)
bx, by, k = 2 * 372, 2 * 283, 1.25
for q in ([(-9, 0), (-3, 0), (0, -17), (6, -2), (12, -2), (7, -22), (-7, -22)], [(-9, -18), (8, -18), (10, -40), (6, -47), (-5, -48), (-11, -40)], [(-10, -42), (-18, -28), (-17, -14), (-13, -14), (-11, -28), (-5, -38)], [(6, -44), (15, -32), (17, -18), (13, -17), (9, -30), (4, -38)], [(-5, -46), (-4, -57), (2, -61), (8, -56), (7, -46)]): d.polygon([(bx + a * k, by + b * k) for a, b in q], fill=rgb8("#3b2519"))
put(X, 0, oil(done(im2), 1))

# The fish tank, 1024 x 448.
im, _ = canvas(1024, 448); fade(im, (0, 0, 1024, 448), "#7fe0d2", "#125a72"); d = ImageDraw.Draw(im, "RGBA")
for i in range(9): a = 60 + i * 115 + R.uniform(-30, 30); d.polygon([(2 * a, 0), (2 * (a + R.uniform(24, 60)), 0), (2 * (a - 60), 800), (2 * (a - 190), 800)], fill=(210, 255, 235, 38))
for l, c in ((0, "#2b7a86"), (1, "#1f6271")):
    for i in range(9): a = i * 128 + R.uniform(-40, 40); s = R.uniform(60, 130); d.polygon([(2 * (a - s), 896), (2 * (a - s * .7), 2 * (400 - s * (.7 - l * .2))), (2 * a, 2 * (380 - s * (1 - l * .3))), (2 * (a + s * .6), 2 * (400 - s * .6)), (2 * (a + s), 896)], fill=rgb8(c))
def weed(x, t, c):
    for j in range(5):
        p = [(x + j * 9 + 12 * math.sin(k * 0.7 + j), 440 - k * t / 9 * (1 - j * .1)) for k in range(10)]; d.line([(2 * a, 2 * b) for a, b in p], fill=rgb8(col(c) * R.uniform(.75, 1.25)), width=15, joint="curve")
for x, t, c in ((60, 250, "#3f8f4f"), (160, 150, "#7fae4a"), (760, 130, "#3f8f4f"), (900, 290, "#4f9f55"), (960, 200, "#8fb84f"), (560, 90, "#a45a3c")): weed(x, t, c)
d.rectangle([0, 2 * 412, 2048, 896], fill=rgb8("#b99a62"))
for i in range(210): a, b, r = R.uniform(0, 1024), R.uniform(408, 448), R.uniform(5, 15); d.ellipse([2 * (a - r), 2 * (b - r * .6), 2 * (a + r), 2 * (b + r * .6)], fill=rgb8(col(R.choice(["#c7a76d", "#8b8573", "#e0c792", "#6f7f78", "#a8683f"]))))
bass(d, 430, 215, 430, 1, angle=0.06); bass(d, 800, 120, 150, -1, "#a8552a", "#e08a35", "#ffe0a0", "#7a3518"); bass(d, 715, 330, 190, -1, "#a8552a", "#e08a35", "#ffe0a0", "#7a3518", -0.06); bass(d, 120, 335, 120, 1, "#8a7a2a", "#d8c04f", "#fff2b8", "#5f5418"); bass(d, 905, 215, 90, -1, "#8a7a2a", "#d8c04f", "#fff2b8", "#5f5418")
ref = done(im); paint = repaint(ref, (26, 13, 7, 3.5), 0.04)
for _ in range(120): a, b = R.uniform(0, 1024), abs(R.gauss(0, 26)); stroke(paint, [(a, b), (a + 20, b + 4), (a + R.uniform(40, 80), b)], 4, "#d9fff0", 0.05)
for i in range(22): a, b, r = 655 + 14 * math.sin(i) + i % 3 * 6, 380 - i * 17, 3 + i % 4; cv2.circle(paint, (int(a), int(b)), r, (.85, 1, .96), 2, cv2.LINE_AA)
put(X, 320, oil(paint, 2))

# The rug with the big foot, 512 x 512 (round).
im, _ = canvas(512, 512); d = ImageDraw.Draw(im); d.rectangle([0, 0, 1024, 1024], fill=rgb8("#7c2a24"))
for r, c in ((250, "#8e2f2a"), (226, "#dda32c"), (214, "#8e2f2a"), (200, "#f0dfb8"), (192, "#274f43")): d.ellipse([2 * (256 - r), 2 * (256 - r), 2 * (256 + r), 2 * (256 + r)], fill=rgb8(c))
for i in range(28):
    a = math.tau * i / 28; x, y = 256 + 233 * math.cos(a), 256 + 233 * math.sin(a); q = math.tau / 56
    d.polygon([(2 * (256 + r * math.cos(a + o)), 2 * (256 + r * math.sin(a + o))) for r, o in ((247, 0), (236, q * .8), (229, 0), (236, -q * .8))], fill=rgb8("#f0dfb8" if i % 2 else "#2f6a5a"))
for i in range(20):
    a = math.tau * i / 20; x, y = 256 + 170 * math.cos(a), 256 + 170 * math.sin(a); pine(d, x, y + 13, 26, "#4f8266", "#6fa07c")
foot(d, 250, 262, 262, rgb8("#f0dfb8")); bass(d, 252, 292, 132, 1, "#274f43", "#3a6a58", "#8fae8a", "#1c3a31", 1.2)
rug = repaint(done(im), (14, 7, 3.5), 0.05, (0, .05, .05))
ang = np.arctan2(*np.mgrid[-256:256, -256:256]); rad = np.hypot(*np.mgrid[-256:256, -256:256]); rug *= (1 + 0.07 * np.sin(rad * 1.3 + 0.6 * np.sin(ang * 90)))[..., None]; put(X, 768, rug)

# Signs.
s = board(1024, 224, "#2c5a4b", 2); im, _ = canvas(1024, 224); lay = Image.new("RGBA", (2048, 448), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
for o, c in ((5, "#15302a"), (0, "#e0a632")): foot(d, 112 + o, 112 + o, 200, rgb8(c) + (255,))
bass(d, 112, 132, 104, 1, "#1f443a", "#2c5a4b", "#f0dfb8", "#15302a", 1.2); s = over(s, lay); s = over(s, letters(STORE_NAME, 90, 1024, 224, "#f6e7c2", "#14302a", 4, 2, 222))
lay = Image.new("RGBA", (2048, 448), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle([22, 22, 2026, 426], 40, outline=rgb8("#e0a632") + (255,), width=9); s = over(s, lay, .12); put(X + 512, 768, oil(s, 1))
def small(words, size, w, h, tint, c, dk, x, y):
    s = over(board(w, h, tint), letters(words, size, w, h, c, dk, 1.5)); lay = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle([12, 12, w * 2 - 12, h * 2 - 12], 20, outline=rgb8(c) + (255,), width=5); put(x, y, oil(over(s, lay, .12), 1))
small("THE ONE THAT GOT AWAY", 32, 512, 96, "#e6bb55", "#2a150c", "#eec873", X + 512, 992); small("WE BUY & SELL", 50, 512, 128, "#2c5a4b", "#f6e7c2", "#14302a", X + 1024, 992)
small("DECK", 62, 256, 96, "#dfa935", "#3a2014", "#f6d98a", X + 1536, 768); small("PACKS", 56, 256, 96, "#dfa935", "#3a2014", "#f6d98a", X + 1792, 768)
small("BIG BOX", 44, 256, 96, "#dfa935", "#3a2014", "#f6d98a", X + 1536, 864); small("RODS", 62, 256, 96, "#dfa935", "#3a2014", "#f6d98a", X + 1792, 864)
# Empty trophy board, 256 x 256, with the pale shape of the fish that hung there.
t = board(256, 256, "#a5683a", 3); lay = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); bass(d, 130, 128, 190, 1, "#c79158", "#c79158", "#c79158", "#bd864e"); t = over(t, lay, .02)
cv2.circle(t, (130, 92), 6, (.3, .3, .3), -1, cv2.LINE_AA); cv2.circle(t, (128, 90), 3, (.85, .85, .8), -1, cv2.LINE_AA); put(X + 1536, 960, t)
put(X + 1792, 960, dabs(256, 256, 900, 5, 16, 1.57, .7, 1.2, .15) / MID * hexa("#7f8a46"))  # Door mat.
t = atlas[960:1216, X + 1792:X + 2048].copy(); lay = letters("WIPE YOUR", 34, 256, 128, "#2f2b1a", "#a3ad62", 1); t[:128] = over(t[:128], lay); t[120:248] = over(t[120:248], letters("BIG FEET", 42, 256, 128, "#2f2b1a", "#a3ad62", 1)); put(X + 1792, 960, t)
# The cardboard Squatchie, 256 x 512.
im, _ = canvas(256, 512); d = ImageDraw.Draw(im); d.rectangle([0, 0, 512, 1024], fill=rgb8("#f0dfb8")); body = [(58, 508), (62, 360), (40, 372), (18, 300), (14, 250), (44, 170), (82, 148), (76, 110), (78, 62), (102, 22), (128, 10), (154, 22), (178, 62), (180, 110), (174, 148), (212, 170), (242, 250), (238, 300), (216, 372), (194, 360), (198, 508), (140, 508), (128, 400), (116, 508)]
d.polygon([(2 * a, 2 * b) for a, b in body], fill=rgb8("#6b452c")); g = done(im); mask = (np.abs(g - hexa("#6b452c")).sum(2) < .2)
for _ in range(5200):
    x, y = R.uniform(6, 250), R.uniform(6, 505)
    if mask[int(y), int(x)]: v = R.uniform(.62, 1.4) * (1.18 - .35 * abs(x - 110) / 128); a = 1.57 + (x - 128) / 190 + R.gauss(0, .25); l = R.uniform(9, 22); stroke(g, [(x, y), (x + l * .5 * math.cos(a), y + l * .5), (x + l * math.cos(a + .2), y + l)], 3.5, np.clip(hexa("#7a5033") * v, 0, 1), .08)
cv2.ellipse(g, (128, 76), (33, 41), 0, 0, 360, (.1, .07, .06), -1, cv2.LINE_AA); cv2.ellipse(g, (128, 76), (36, 44), 0, 0, 360, tuple(float(v) for v in hexa("#c79b6a")), 5, cv2.LINE_AA)
b = board(150, 82, "#f0dfb8"); b = over(b, letters("YOU?", 42, 150, 82, "#8e2f2a", "#d8c08f", 1)); g[226:308, 53:203] = b; put(X + 512, 1120, g)
# Labels for tins and boxes, 8 of 128 x 128.
def label(i):
    bg, fg = (("#b5402f", "#f6e7c2"), ("#2f6a72", "#f6e7c2"), ("#dda32c", "#3a2014"), ("#4f7d45", "#f6e7c2"), ("#efe2c0", "#8e2f2a"), ("#6a4470", "#f6d98a"), ("#274f43", "#e0a632"), ("#d9773a", "#3a2014"))[i]
    im, _ = canvas(128, 128); d = ImageDraw.Draw(im); d.rectangle([0, 0, 256, 256], fill=rgb8(bg)); d.rectangle([0, 0, 256, 26], fill=rgb8(col(bg) * .65)); d.rectangle([0, 230, 256, 256], fill=rgb8(col(bg) * .65)); d.ellipse([44, 54, 212, 206], fill=rgb8(fg))
    if i in (0, 4): bass(d, 64, 65, 74, 1)
    elif i in (1, 6): pine(d, 64, 90, 56, bg, bg)
    elif i in (2, 7): foot(d, 64, 64, 58, rgb8(bg))
    elif i == 3: [d.ellipse([a - 15, b - 15, a + 15, b + 15], fill=rgb8("#b0302f")) for a, b in ((110, 118), (146, 118), (128, 148), (128, 92))]
    else: d.polygon([(128, 76), (170, 150), (128, 186), (86, 150)], fill=rgb8("#e0702c")); d.polygon([(128, 110), (148, 152), (128, 176), (108, 152)], fill=rgb8("#ffd667"))
    return repaint(done(im), (10, 5, 2.6), .05, (0, .05, .05))
for i in range(8): put(X + 1024 + (i % 4) * 128, 1120 + i // 4 * 128, label(i))
# A quilt, 256 x 256, and three little framed pictures of 256 x 192.
im, _ = canvas(256, 256); d = ImageDraw.Draw(im)
for i in range(8):
    for j in range(8):
        a, b = i * 64, j * 64; c = ["#8e2f2a", "#dda32c", "#274f43", "#efe2c0"]; d.rectangle([a, b, a + 64, b + 64], fill=rgb8(c[(i + j) % 4])); d.polygon([(a + 32, b + 4), (a + 60, b + 32), (a + 32, b + 60), (a + 4, b + 32)], fill=rgb8(c[(i + j + 2) % 4]))
put(X + 768, 1120, repaint(done(im), (8, 4), .05, (0, .04)))
for n in range(3):
    im, _ = canvas(256, 192); d = ImageDraw.Draw(im)
    if n == 0: fade(im, (0, 0, 256, 192), "#9fc3c0", "#e9dcb0"); [pine(d, R.uniform(0, 256), 190, R.uniform(70, 140), "#3c6450", "#5c8a66") for _ in range(9)]; d.ellipse([244, 250, 282, 330], fill=rgb8("#4a2f20")); d.ellipse([250, 226, 276, 262], fill=rgb8("#4a2f20"))  # A very blurry somebody.
    elif n == 1: fade(im, (0, 0, 256, 192), "#f0dfb8", "#d8bf8a"); foot(d, 128, 98, 150, rgb8("#5a3a26"))
    else: fade(im, (0, 0, 256, 192), "#8fd0c4", "#1f6271"); bass(d, 132, 96, 190, 1)
    r = done(im); r = cv2.GaussianBlur(r, (0, 0), 5) if n == 0 else r; put(X + 1536 - (256 if n == 2 else 0) * 1 + n * 256 if n < 2 else X + 1024, 1216 if n < 2 else 1376, repaint(r, (16, 8, 4), .05, (0, .05, .05)))
Image.fromarray((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT)
