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
chalk = lambda words, size, y, c: over(s[y:y + 76], letters(words, size, 256, 76, c, "#22302c", 2), 0.15)
s[14:90] = chalk("COFFEE", 50, 14, CREAM); s[228:304] = chalk("COCOA", 44, 228, "#f2c56a"); s[296:372] = chalk("PIE", 46, 296, "#e88f78")
lay, d = layer(256, 384); cup(d, 122, 150, 108, CREAM, "#b9b49c"); steam(d, 122, 134, 80, CREAM); put(3584, 288, oil(over(s, lay, 0.18), 1))

# A sack of coffee beans, 256 x 256.
s = np.ones((256, 256, 3), np.float32) * hexa("#c9a673")
for i in range(0, 256, 6):
    for j in range(0, 256, 12):
        for a, b in (((j, i + (j // 12 % 2) * 3), (j + 10, i + (j // 12 % 2) * 3)), ((i, j + 3), (i, j + 12))): stroke(s, [a, b], 4, hexa("#c9a673") * R.uniform(0.8, 1.14), 0.04, 2)
lay, d = layer(256, 256); d.ellipse([2 * 78, 2 * 62, 2 * 178, 2 * 200], fill=rgb8("#5a2f1a") + (255,)); d.line([(2 * (128 + 15 * math.sin(t * 6.3)), 2 * (66 + t * 130)) for t in np.linspace(0, 1, 20)], fill=rgb8("#c9a673") + (255,), width=18, joint="curve")
put(3840, 288, oil(over(s, lay, 0.14), 1))
Image.fromarray((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT)
