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
Image.fromarray((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT)
