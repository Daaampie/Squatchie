"""Paints the signs and the window of the coffee shop, in the empty part of store_paint.png.

Run from the repo root, after paint_store.py (takes a few seconds):
    python3 blender/paint_coffee.py
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from brushes import *
OUT = os.path.join(HERE, "..", "godot", "assets", "textures", "store_paint.png")
atlas = np.asarray(Image.open(OUT).convert("RGB"), np.float32) / 255
TEAL, CREAM, GOLD, DARK, RED = "#2b5f58", "#f4e6c6", "#e0a632", "#3a2014", "#a8392c"


def put(x, y, im): atlas[y:y + im.shape[0], x:x + im.shape[1]] = np.clip(im, 0, 1)
def board(w, h, tint, planks=1):
    """Painted planks with a color."""
    s = np.concatenate([atlas[(i % 4) * 128:(i % 4) * 128 + 128, :1024] for i in range(planks)], 0)
    return np.clip(cv2.resize(s, (w, h), interpolation=cv2.INTER_AREA) / 0.735 * col(tint), 0, 1)
def layer(w, h):
    lay = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0)); return lay, ImageDraw.Draw(lay)
def cup(d, x, y, s, color, shade, band=None):
    """A cup on its saucer. x, y is the middle of its rim, and s how wide it is."""
    P = lambda q: [(2 * (x + a * s), 2 * (y + b * s)) for a, b in q]; full = lambda c: rgb8(c) + (255,)
    d.ellipse(P([(0.36, 0.06), (0.74, 0.44)]), outline=full(color), width=int(s * 0.17))
    d.ellipse(P([(-0.66, 0.58), (0.66, 0.84)]), fill=full(shade)); d.ellipse(P([(-0.66, 0.54), (0.66, 0.78)]), fill=full(color))
    side = [(-0.5, 0)] + [(-0.5 + 0.2 * t ** 2.2, 0.66 * t) for t in np.linspace(0, 1, 9)] + [(0.5 - 0.2 * t ** 2.2, 0.66 * t) for t in np.linspace(1, 0, 9)]
    d.polygon(P(side), fill=full(color)); d.polygon(P([(0.5, 0), (0.18, 0.05), (0.14, 0.66), (0.3, 0.66), (0.42, 0.4)]), fill=full(shade))
    if band: d.polygon(P([(-0.475, 0.26), (0.475, 0.26), (0.43, 0.4), (-0.43, 0.4)]), fill=full(band))
    d.ellipse(P([(-0.5, -0.13), (0.5, 0.13)]), fill=full(color)); d.ellipse(P([(-0.43, -0.085), (0.43, 0.1)]), fill=full("#5a2f1a"))
def steam(d, x, y, s, color, n=3):
    for i in range(n):
        a = x + (i - (n - 1) / 2) * s * 0.3; h = s * (0.62 if i % 2 == n // 2 % 2 else 0.5)
        pts = [(2 * (a + s * 0.07 * math.sin(t * 6.3)), 2 * (y - t * h)) for t in np.linspace(0, 1, 16)]
        d.line(pts, fill=rgb8(color) + (255,), width=int(s * 0.14), joint="curve")
        for q in (pts[0], pts[-1]): r = s * 0.07; d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=rgb8(color) + (255,))


# The round sign on the roof, 512 x 512. Only the circle is used.
s = board(512, 512, TEAL, 3); lay, d = layer(512, 512)
d.ellipse([28, 28, 996, 996], outline=rgb8(GOLD) + (255,), width=26)
for o, c, k in ((7, "#17362f", "#17362f"), (0, CREAM, "#d3b88c")):
    cup(d, 238 + o, 250 + o, 236, c, k, None if o else RED); steam(d, 238 + o, 208 + o, 205, c)
put(3072, 0, oil(over(s, lay, 0.06), 2))

# "Opening soon", 512 x 256.
t = board(512, 256, "#f2e3c0", 2)
t[8:136] = over(t[8:136], letters("OPENING", 78, 512, 128, TEAL, "#c9b080", 3)); t[118:246] = over(t[118:246], letters("SOON", 74, 512, 128, RED, "#c9b080", 3)); lay, d = layer(512, 256)
d.rounded_rectangle([14, 14, 1010, 498], 26, outline=rgb8(TEAL) + (255,), width=9); cup(d, 76, 172, 62, TEAL, "#1d453f"); steam(d, 76, 160, 54, TEAL, 2); cup(d, 424, 172, 62, TEAL, "#1d453f"); steam(d, 424, 160, 54, TEAL, 2)
put(3072, 512, oil(over(t, lay, 0.1), 1))

# What you see through the window, 512 x 288: a counter with cups, and warm lamps.
im, _ = canvas(512, 288); fade(im, (0, 0, 512, 288), "#ffdc8c", "#f0a852"); d = ImageDraw.Draw(im); B = lambda x0, y0, x1, y1, c: d.rectangle([2 * x0, 2 * y0, 2 * x1, 2 * y1], fill=rgb8(c))
for y in (92, 152):
    B(20, y, 330, y + 8, "#8a4d28")
    x = 34
    while x < 312:
        w = R.uniform(17, 26); h = R.uniform(18, 34); c = R.choice([RED, TEAL, CREAM, "#c9772e", "#5f7f4f", CREAM]); B(x, y - h, x + w, y, c); B(x + w * 0.7, y - h, x + w, y, col(c) * 0.75); x += w + R.uniform(5, 15)
B(360, 84, 484, 210, "#a8552f"); B(360, 84, 484, 100, "#d98a4a"); B(376, 112, 468, 150, "#5a2f1f"); d.ellipse([2 * 406, 2 * 50, 2 * 438, 2 * 86], fill=rgb8(GOLD)); B(384, 176, 404, 206, CREAM); B(434, 176, 454, 206, CREAM)
B(0, 206, 512, 288, "#8f4f2a"); B(0, 200, 512, 216, "#d08a4c"); d.pieslice([2 * 196, 2 * 160, 2 * 276, 2 * 240], 180, 360, fill=rgb8("#fff0c8")); d.pieslice([2 * 206, 2 * 176, 2 * 266, 2 * 224], 180, 360, fill=rgb8("#b5522c"))
for x in (110, 256, 402): B(x - 1, 0, x + 1, 26, DARK); d.polygon([(2 * (x - 30), 2 * 46), (2 * (x - 9), 2 * 22), (2 * (x + 9), 2 * 22), (2 * (x + 30), 2 * 46)], fill=rgb8(TEAL)); d.ellipse([2 * (x - 18), 2 * 38, 2 * (x + 18), 2 * 60], fill=rgb8("#fffbe0"))
put(3584, 0, oil(repaint(done(im), (16, 8, 4, 2.6), 0.04), 1))

# The chalkboard, 256 x 384.
s = np.ones((384, 256, 3), np.float32) * hexa("#2c3a36")
for _ in range(260): a, b, l = R.uniform(0, 256), R.uniform(0, 384), R.uniform(20, 70); stroke(s, [(a, b), (a + l / 2, b + 3), (a + l, b - 2)], 10, hexa("#2c3a36") * R.uniform(0.85, 1.3), 0.05)
lay, d = layer(256, 384); full = lambda c: rgb8(c) + (255,); P = lambda q: [(2 * a, 2 * b) for a, b in q]
cup(d, 122, 72, 104, CREAM, "#b9b49c", RED); steam(d, 122, 58, 66, CREAM)
d.polygon(P([(40, 222), (196, 196), (214, 214), (214, 246), (60, 262), (40, 250)]), fill=full("#a3243c")); d.polygon(P([(36, 214), (190, 178), (222, 204), (54, 228)]), fill=full("#e2a04e")); d.polygon(P([(54, 228), (222, 204), (222, 212), (54, 238)]), fill=full("#b9722f")); d.polygon(P([(48, 256), (222, 240), (222, 250), (52, 268)]), fill=full("#d08a3e"))
d.ellipse(P([(160, 308), (206, 352)]), outline=full(CREAM), width=17); d.polygon(P([(74, 302), (174, 302), (166, 366), (82, 366)]), fill=full(CREAM)); d.ellipse(P([(74, 288), (174, 316)]), fill=full(CREAM)); d.ellipse(P([(82, 292), (166, 313)]), fill=full("#6b3a22"))
for a, b in ((100, 290), (126, 284), (146, 293)): d.rounded_rectangle(P([(a - 11, b - 8), (a + 11, b + 9)]), 8, fill=full("#fffaf0"))
put(3584, 288, oil(over(s, lay, 0.08), 1))

# A sack of coffee beans, 256 x 256.
s = np.ones((256, 256, 3), np.float32) * hexa("#c9a673")
for i in range(0, 256, 6):
    for j in range(0, 256, 12):
        for a, b in (((j, i + (j // 12 % 2) * 3), (j + 10, i + (j // 12 % 2) * 3)), ((i, j + 3), (i, j + 12))): stroke(s, [a, b], 4, hexa("#c9a673") * R.uniform(0.8, 1.14), 0.04, 2)
lay, d = layer(256, 256); d.ellipse([2 * 78, 2 * 62, 2 * 178, 2 * 200], fill=rgb8("#5a2f1a") + (255,)); d.line([(2 * (128 + 15 * math.sin(t * 6.3)), 2 * (66 + t * 130)) for t in np.linspace(0, 1, 20)], fill=rgb8("#c9a673") + (255,), width=18, joint="curve")
put(3840, 288, oil(over(s, lay, 0.14), 1))

# The big red mug with a footprint, 256 x 256: speckled and chipped.
im, _ = canvas(256, 256); d = ImageDraw.Draw(im); fade(im, (0, 0, 256, 256), "#c8372c", "#98241f"); foot(d, 128, 140, 168, rgb8("#4a1813")); s = repaint(done(im), (18, 9, 4.5, 2.6), 0.05)
for _ in range(70): a, b = R.uniform(0, 256), R.uniform(24, 250); cv2.circle(s, (int(a), int(b)), R.choice([1, 2, 2, 3]), tuple(float(v) for v in hexa("#f0cdb0")), -1, cv2.LINE_AA)
s[:20] = hexa(CREAM); s[20:25] *= 0.7
put(0, 1792, oil(s, 1))

# A berry pie from above, 256 x 256. Only the circle is used.
im, _ = canvas(256, 256); d = ImageDraw.Draw(im); d.rectangle([0, 0, 512, 512], fill=rgb8("#c98440")); d.ellipse([48, 48, 464, 464], fill=rgb8("#8e1b36"))
for _ in range(90): a, b = R.uniform(0, 6.28), 96 * math.sqrt(R.random()); x, y = 128 + b * math.cos(a), 128 + b * math.sin(a); d.ellipse([2 * x - 14, 2 * y - 14, 2 * x + 14, 2 * y + 14], fill=rgb8(R.choice(["#c22b45", "#7a1730", "#d8465a"])))
for k in range(-2, 3):
    for c, o, w in (("#8f4a22", 4, 25), ("#e0a04e", 0, 19)): d.line([(256 + k * 84 + o - 200, 40 + o), (256 + k * 84 + o + 200, 472 + o)], fill=rgb8(c), width=w)
for k in range(-2, 3):
    for c, o, w in (("#8f4a22", 4, 25), ("#eab05c", 0, 19)): d.line([(256 + k * 84 + o + 200, 40 + o), (256 + k * 84 + o - 200, 472 + o)], fill=rgb8(c), width=w)
for i in range(24): a = math.tau * i / 24; x, y = 256 + 222 * math.cos(a), 256 + 222 * math.sin(a); d.ellipse([x - 36, y - 36, x + 36, y + 36], fill=rgb8("#e0a050" if i % 2 else "#efba6e"))
put(256, 1792, oil(repaint(done(im), (9, 5, 2.6), 0.04), 1))

# The name sign, 768 x 176. The name is only written here.
s = board(768, 176, TEAL, 2); s = over(s, letters("THE BIG SIP", 84, 768, 176, CREAM, "#17362f", 4, 3), 0.04); lay, d = layer(768, 176)
d.rounded_rectangle([18, 18, 1518, 334], 34, outline=rgb8(GOLD) + (255,), width=10); put(512, 1792, oil(over(s, lay, 0.06), 1))
# ---- The inside ----
# The braided rug, 512 x 256. Every ring is one braid.
RINGS = ["#1f4a3a", "#234f3f", "#7c9a52", "#efe0ba", "#a8332b", "#7c9a52", "#1f4a3a", "#234f3f"]; s = np.ones((256, 512, 3), np.float32) * hexa("#1f4a3a")
for k, c in enumerate(RINGS):
    r = 120 - k * 16; flat = 128; n = int((2 * flat * 2 + math.tau * max(r, 4)) / 11); edge = []
    for i in range(n + 1):  # Along the two straight sides and the two round ends.
        q = i / n * (4 * flat + math.tau * r)
        if q < 2 * flat: edge.append((256 - flat + q, 128 - r, 0))
        elif q < 2 * flat + math.pi * r: a = (q - 2 * flat) / r; edge.append((256 + flat + r * math.sin(a), 128 - r * math.cos(a), a))
        elif q < 4 * flat + math.pi * r: edge.append((256 + flat - (q - 2 * flat - math.pi * r), 128 + r, math.pi))
        else: a = (q - 4 * flat - math.pi * r) / r; edge.append((256 - flat - r * math.sin(a), 128 + r * math.cos(a), math.pi + a))
    cv2.polylines(s, [np.array([(x, y) for x, y, _ in edge], np.int32)], False, tuple(float(v) for v in hexa(c) * 0.5), 16, cv2.LINE_AA)
    for i, (x, y, a) in enumerate(edge[:-1]):
        for side in (-1, 1):
            b = a + side * 0.55; m = (x - math.sin(a) * side * 3.6 + (i % 2) * 0.1, y + math.cos(a) * side * 3.6)
            cv2.ellipse(s, (int(m[0] * 16), int(m[1] * 16)), (7 * 16, 3 * 16 + 10), math.degrees(b), 0, 360, tuple(float(v) for v in hexa(c) * R.uniform(0.86, 1.2)), -1, cv2.LINE_AA, 4)
put(1280, 1792, oil(s, 1))


def woods(w, h, sky, low, far, river=False):
    """Trees behind trees, lighter far away."""
    im, _ = canvas(w, h); fade(im, (0, 0, w, h), sky, low); d = ImageDraw.Draw(im)
    if river: d.polygon([(2 * a * w, 2 * b * h) for a, b in ((0.2, 0.55), (0.38, 0.3), (0.5, 0.42), (0.62, 0.26), (0.85, 0.55))], fill=rgb8("#a9bfc0"))
    for row, (c, c2) in enumerate(far):
        y = h * (0.68 + row * 0.13); t = h * (0.38 + row * 0.2); x = -10.0
        while x < w + 10:
            if not (river and row > 0 and 0.28 < x / w < 0.72): pine(d, x, y, t * R.uniform(0.8, 1.15), c, c2)
            x += t * R.uniform(0.26, 0.5)
    return im, d


# What you see outside, 256 x 256.
im, d = woods(256, 256, "#dfe9cf", "#b9d3a8", (("#8fb29a", "#a3c2a6"), ("#5f8f6b", "#75a279"), ("#356a4c", "#4b8159")))
for x, t in ((38, 30), (214, 38)): d.rectangle([2 * (x - t / 2), 0, 2 * (x + t / 2), 512], fill=rgb8("#6f4a31")); d.rectangle([2 * (x - t / 2), 0, 2 * (x - t / 4), 512], fill=rgb8("#94683f"))
d.rectangle([0, 2 * 226, 512, 512], fill=rgb8("#6f9450")); put(1792, 1792, oil(repaint(done(im), (20, 10, 5, 2.6), 0.05), 2))

# The painting: a river in the mist, and somebody who walks away behind a tree. 256 x 192.
im, d = woods(256, 192, "#f0dfb0", "#a8c0b4", (("#8fb0a6", "#9dbcb0"), ("#4f8068", "#639478"), ("#2f5f4b", "#3f7558")), True)
d.polygon([(2 * a, 2 * b) for a, b in ((112, 128), (146, 128), (158, 148), (214, 192), (40, 192), (100, 148))], fill=rgb8("#7fb0b4"))
for a, b, l in ((118, 138, 24), (100, 156, 40), (126, 166, 44), (76, 180, 50), (140, 182, 46)): d.line([(2 * a, 2 * b), (2 * (a + l), 2 * b)], fill=rgb8("#dcebe2"), width=5)
B = lambda q, c: d.ellipse([2 * q[0], 2 * q[1], 2 * q[2], 2 * q[3]], fill=rgb8(c))
for q in ((166, 98, 186, 142), (169, 84, 183, 102), (163, 104, 171, 134), (168, 134, 175, 158), (177, 132, 185, 156)): B(q, "#4a3024")
d.rectangle([2 * 186, 0, 2 * 214, 2 * 168], fill=rgb8("#5f3f2b")); d.rectangle([2 * 186, 0, 2 * 194, 2 * 168], fill=rgb8("#8a5f3c"))
for q, c in (((150, 150, 256, 210), "#4f7a45"), ((-30, 150, 66, 214), "#47724a"), ((170, 156, 200, 172), "#7f8a86")): B(q, c)
put(2048, 1792, oil(repaint(done(im), (12, 6, 3, 2), 0.05), 1))

# The glass case, 384 x 256: pie on top, and rolls and cookies below.
im, _ = canvas(384, 256); fade(im, (0, 0, 384, 256), "#fff0bf", "#eeb766"); d = ImageDraw.Draw(im); B = lambda x0, y0, x1, y1, c: d.ellipse([2 * x0, 2 * y0, 2 * x1, 2 * y1], fill=rgb8(c)); Q = lambda x0, y0, x1, y1, c: d.rectangle([2 * x0, 2 * y0, 2 * x1, 2 * y1], fill=rgb8(c))
for y in (116, 236): Q(0, y, 384, y + 10, "#fff6dc"); Q(0, y + 10, 384, y + 20, "#c48a48")
for x in (20, 206):  # Two pies, seen from the side.
    d.polygon([(2 * a, 2 * b) for a, b in ((x + 4, 78), (x + 154, 78), (x + 136, 116), (x + 22, 116))], fill=rgb8("#4f7f9a")); B(x, 44, x + 158, 92, "#a5233c"); B(x - 2, 62, x + 160, 90, "#d8954a")
    B(x + 8, 40, x + 150, 78, "#b0283f" if x < 99 else "#5b3a7a")
    for i in range(6): d.line([(2 * (x + 14 + i * 25), 2 * 74), (2 * (x + 30 + i * 21), 2 * 42)], fill=rgb8("#efb765"), width=15)
    for i in range(3): d.line([(2 * (x + 10 + i * 8), 2 * (66 - i * 10)), (2 * (x + 148 - i * 8), 2 * (66 - i * 10))], fill=rgb8("#e0a050"), width=10)
    for i in range(11): B(x - 4 + i * 15, 68 + 9 * math.sin(i / 10 * math.pi), x + 14 + i * 15, 84 + 9 * math.sin(i / 10 * math.pi), "#f2c27a" if i % 2 else "#dc9b50")
for i in range(3): x = 12 + i * 62; B(x, 184, x + 58, 238, "#c07a3c"); B(x + 2, 172, x + 56, 214, "#fff4dc"); d.arc([2 * (x + 12), 2 * 176, 2 * (x + 46), 2 * 206], 20, 320, fill=rgb8("#b9722f"), width=9); d.arc([2 * (x + 21), 2 * 183, 2 * (x + 37), 2 * 199], 0, 300, fill=rgb8("#b9722f"), width=8)
for x, y in ((206, 216), (262, 216), (318, 216), (232, 198), (290, 198), (262, 180)):
    B(x, y, x + 56, y + 22, "#a8642f"); B(x, y - 3, x + 56, y + 17, "#dca05a")
    for k in range(5): a, b = x + 10 + k * 9, y + 2 + (k * 7) % 9; B(a, b, a + 7, b + 5, "#4a2617")
s = oil(repaint(done(im), (12, 6, 3, 2), 0.04), 1)
for x in (70, 92, 300): cv2.line(s, (x, 0), (x - 60, 256), (1.0, 1.0, 0.96), 9 if x != 92 else 3, cv2.LINE_AA)
put(2304, 1792, s * 0.72 + oil(repaint(done(im), (12, 6, 3, 2), 0.04), 1) * 0.28)

# Enamel with white dots, and the fire behind the little window of the stove. Both 128 x 128.
s = np.ones((128, 128, 3), np.float32) * hexa("#2c7068")
for _ in range(46): a, b, r = R.uniform(0, 128), R.uniform(0, 128), R.uniform(1.2, 4.2); cv2.circle(s, (int(a * 16), int(b * 16)), int(r * 16), tuple(float(v) for v in hexa("#e6efd8")), -1, cv2.LINE_AA, 4)
s[:7] = hexa(CREAM); s[121:] = hexa("#1d4f49"); put(2688, 1792, oil(s, 1))
im, _ = canvas(128, 128); fade(im, (0, 0, 128, 128), "#7a2410", "#ffb83c"); d = ImageDraw.Draw(im)
for c, k in (("#f0641c", 1.0), ("#ff9a2a", 0.72), ("#ffe07a", 0.42)):
    for x, h, w in ((26, 74, 34), (64, 108, 44), (102, 82, 34)): d.polygon([(2 * (x + a * w * k ** 0.5), 2 * (124 - b * h * k)) for a, b in ((-0.5, 0), (-0.55, 0.28), (-0.22, 0.6), (0.06, 1), (0.16, 0.66), (0.46, 0.4), (0.5, 0))], fill=rgb8(c))
d.rectangle([0, 2 * 112, 256, 256], fill=rgb8("#5a2412")); put(2688, 1920, oil(repaint(done(im), (10, 5, 2.6), 0.05), 1))

# Red and cream squares for the bench, 256 x 256.
s = np.ones((256, 256, 3), np.float32) * hexa("#f0dfb8"); yy, xx = np.mgrid[0:256, 0:256]; a, b = (xx // 32) % 2 == 0, (yy // 32) % 2 == 0
s[a ^ b] = hexa("#c4524a"); s[a & b] = hexa("#a3261f"); s *= (1 + 0.05 * np.sin(xx * 1.6) + 0.05 * np.sin(yy * 1.6))[..., None] * (1 + 0.05 * noise(256, 256, 24, 24))[..., None]
put(2816, 1792, oil(s, 1))

# The prices on a chalkboard, 384 x 256.
s = np.ones((256, 384, 3), np.float32) * hexa("#2c3a36")
for _ in range(260): a, b, l = R.uniform(0, 384), R.uniform(0, 256), R.uniform(20, 70); stroke(s, [(a, b), (a + l / 2, b + 3), (a + l, b - 2)], 10, hexa("#2c3a36") * R.uniform(0.85, 1.3), 0.05)
s[18:98] = over(s[18:98], letters("FRESH", 60, 384, 80, GOLD, "#1c2623", 3)); lay, d = layer(384, 256); cup(d, 96, 140, 92, CREAM, "#b9b49c", RED); steam(d, 96, 130, 56, CREAM, 2)
d.polygon(P([(206, 196), (326, 176), (342, 190), (342, 216), (222, 232), (206, 220)]), fill=full("#a3243c")); d.polygon(P([(202, 190), (322, 158), (348, 182), (218, 202)]), fill=full("#e2a04e")); d.polygon(P([(214, 226), (346, 208), (346, 220), (216, 238)]), fill=full("#d08a3e"))
put(3072, 1792, oil(over(s, lay, 0.08), 1))

# ---- The picnic shelter ----
# The sign, 384 x 256: a sandwich with a bite, and who did it.
s = board(384, 256, "#f2e3c0", 2); s[10:84] = over(s[10:84], letters("GUARD YOUR", 48, 384, 74, TEAL, "#c9b080", 3)); s[176:250] = over(s[176:250], letters("SANDWICH", 52, 384, 74, RED, "#c9b080", 3)); lay, d = layer(384, 256); d.rounded_rectangle([12, 12, 756, 500], 24, outline=rgb8(TEAL) + (255,), width=9)
P2 = lambda q: [(2 * a, 2 * b) for a, b in q]; E = lambda x0, y0, x1, y1, c: d.ellipse([2 * x0, 2 * y0, 2 * x1, 2 * y1], fill=rgb8(c) + (255,))
for y, c, h in ((150, "#b97c3c", 18), (140, "#5f8f42", 9), (130, "#c9402f", 11), (120, "#f0c04a", 9)): d.rounded_rectangle([2 * 92, 2 * y, 2 * 226, 2 * (y + h)], 10, fill=rgb8(c) + (255,))
d.pieslice([2 * 92, 2 * 88, 2 * 226, 2 * 152], 180, 360, fill=rgb8("#d9a05c") + (255,))
bite = Image.new("RGBA", lay.size, (0, 0, 0, 0)); hole = Image.new("L", lay.size, 255); h2 = ImageDraw.Draw(hole)
for a, b in ((226, 100), (212, 122), (222, 146), (230, 166)): h2.ellipse([2 * (a - 17), 2 * (b - 15), 2 * (a + 17), 2 * (b + 15)], fill=0)
bite.paste(lay, (0, 0), Image.fromarray(np.minimum(np.asarray(hole), np.asarray(lay.getchannel("A"))))); lay = bite; d = ImageDraw.Draw(lay); d.rounded_rectangle([12, 12, 756, 500], 24, outline=rgb8(TEAL) + (255,), width=9)
foot(d, 2 * 142, 2 * 64, 84, rgb8("#5a3524") + (255,))
put(3456, 1792, oil(over(s, lay, 0.06), 1))

# A map of the forest on paper, 256 x 256.
im, _ = canvas(256, 256); d = ImageDraw.Draw(im); fade(im, (0, 0, 256, 256), "#f2e6c4", "#e2cf9f"); L = lambda pts, c, w: d.line([(2 * a, 2 * b) for a, b in pts], fill=rgb8(c), width=w, joint="curve")
L([(150, 0), (128, 50), (150, 100), (118, 150), (140, 205), (120, 256)], "#6fa5ad", 30)
L([(28, 222), (70, 190), (84, 130), (130, 112), (190, 92), (222, 50)], "#b0523a", 7)
for a, b in ((40, 60), (62, 84), (34, 110), (76, 48), (200, 150), (222, 178), (186, 196), (230, 130), (196, 30)): d.polygon([(2 * a, 2 * (b - 20)), (2 * (a - 12), 2 * (b + 12)), (2 * (a + 12), 2 * (b + 12))], fill=rgb8("#5f8a5a"))
for x, y, c in ((26, 222, "#d8a24a"), (222, 50, "#a8332b")):  # His tent, and the coffee.
    d.polygon([(2 * a, 2 * b) for a, b in ((x - 16, y + 10), (x, y - 16), (x + 16, y + 10))], fill=rgb8(c))
for a in (85, 170): L([(a, 0), (a, 256)], "#cdb98a", 4); L([(0, a), (256, a)], "#cdb98a", 4)
put(3840, 1792, oil(repaint(done(im), (8, 4, 2.4), 0.04), 1))

# ---- The car ----
# Car paint, 512 x 256, over the "Opening soon" sign, which is gone from the game. It is grey, so it takes every color.
s = np.ones((256, 512, 3), np.float32) * 0.53 * (1 + 0.04 * noise(512, 256, 90, 40))[..., None]
for _ in range(420): a, b, l = R.uniform(-60, 512), R.uniform(0, 256), R.uniform(50, 190); stroke(s, [(a, b), (a + l / 2, b - l * 0.12), (a + l, b - l * 0.3)], R.uniform(5, 16), np.ones(3, np.float32) * 0.53 * R.uniform(0.94, 1.07), 0.03)
for a, b, n in ((70, 150, 9), (300, 110, 12), (420, 200, 8), (190, 60, 7)):  # Broken light strokes.
    for i in range(n): x, y, l = a + R.uniform(-60, 60), b + R.uniform(-34, 34), R.uniform(24, 80); stroke(s, [(x, y), (x + l / 2, y - l * 0.3), (x + l, y - l * 0.62)], R.uniform(2, 6), np.array([0.64, 0.63, 0.6], np.float32), 0.04)
put(3072, 512, oil(s, 2))

# A window, 256 x 128: deep blue, with one broad soft reflection.
s = np.ones((128, 256, 3), np.float32) * hexa("#3c6680"); s *= np.linspace(1.12, 0.78, 128)[:, None, None]
for _ in range(130): a, b, l = R.uniform(-20, 256), R.uniform(0, 128), R.uniform(20, 70); stroke(s, [(a, b), (a + l / 2, b - 5), (a + l, b - 12)], 8, hexa("#3c6680") * R.uniform(0.8, 1.16), 0.05)
for x, w in ((58, 30), (98, 8), (176, 16)):
    for i in range(int(w * 1.3)): q = x + R.uniform(-w / 2, w / 2); a, b = R.uniform(0, 0.25), R.uniform(0.7, 1); stroke(s, [(q + 84 * a, 128 - 128 * a), (q + 84 * b, 128 - 128 * b)], 3.5, hexa("#8fb5ae") * R.uniform(0.9, 1.1), 0.04)
put(3840, 544, oil(s, 1))

# The end of the rolled mat, 96 x 96, the plate, 160 x 80, and the sticker, 256 x 64.
im, _ = canvas(96, 96); d = ImageDraw.Draw(im); d.rectangle([0, 0, 192, 192], fill=rgb8("#e5aa2c"))
d.line([(96 + (8 + t * 4.3) * math.cos(t), 96 + (8 + t * 4.3) * math.sin(t)) for t in np.linspace(0, 19, 240)], fill=rgb8("#9a6413"), width=7, joint="curve")
put(3840, 672, oil(done(im), 1))
s = board(160, 80, "#f0e6c8", 1); s[8:72] = over(s[8:72], letters("SNACKS", 29, 160, 64, TEAL, "#c9b080", 2)); s[:5] = s[75:] = hexa(TEAL); s[:, :5] = s[:, 155:] = hexa(TEAL); put(3936, 672, oil(s, 1))
s = board(256, 64, "#f2d06a", 1); s[2:62] = over(s[2:62], letters("HONK IF HAIRY", 25, 256, 60, "#3c2a20", "#d9a83c", 2)); put(2048, 1984, oil(s, 1))
Image.fromarray((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT)
