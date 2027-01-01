"""The brush strokes and little shapes that paint_store.py and paint_clues.py share."""
import math, os, random
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Rye.ttf")
R = random.Random(5); N = np.random.default_rng(5)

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
def foot(d, x, y, s, c, hair=True):
    pts = []
    for i in range(44):
        t = math.tau * i / 44; k = 1 + (0.1 if hair and i % 2 else 0); wd = 0.235 + 0.05 * math.sin(t) * 1.0
        pts.append((2 * (x + s * (wd * k * math.cos(t) * (1 + 0.22 * math.sin(t)) + 0.03 * math.sin(t))), 2 * (y + s * (0.12 - 0.37 * k * math.sin(t)))))
    d.polygon(pts, fill=c)
    for a, b, r in ((-0.19, -0.33, 0.1), (-0.035, -0.4, 0.074), (0.085, -0.395, 0.063), (0.19, -0.35, 0.056), (0.275, -0.275, 0.048)):
        d.ellipse([2 * (x + s * (a - r)), 2 * (y + s * (b - r * 1.25)), 2 * (x + s * (a + r)), 2 * (y + s * (b + r * 1.25))], fill=c)
