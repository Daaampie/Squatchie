"""Paints the clues with brush strokes: the mud with Squatchie's prints, and the notebook.

Run from the repo root (needs opencv-python-headless, numpy and Pillow, each takes a minute):
    python3 blender/paint_clues.py mud
    python3 blender/paint_clues.py notebook
The notebook picture has the empty pages on top, and below them the three things he
found and the three answers. The words are not in it: those are in godot/data/clues.
"""
import os, sys, math
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from brushes import *
TEXTURES = os.path.join(HERE, "..", "godot", "assets", "textures"); HAND = os.path.join(HERE, "..", "godot", "assets", "fonts", "PatrickHand.ttf")


if sys.argv[1] == "mud":
    W, H, M = 1400, 900, 250  # pixels, and pixels in a meter
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ht = 0.25 * cv2.GaussianBlur(noise(W, H, 28, 18), (0, 0), 5) + .1 * noise(W, H, 110, 70); mask = np.zeros((H, W), np.float32)
    def print_(cx, cy, ang, left, s):
        """One print. Forwards is up at angle 0."""
        global ht, wet
        c, d = math.cos(ang), math.sin(ang); px, py = (xx - cx) / s, (yy - cy) / s; u, v = px * c + py * d, -px * d + py * c; u = u * (-1 if left else 1)
        q = lambda x, y, a, b: ((u - x) / a) ** 2 + ((v - y) / b) ** 2
        f = np.minimum(np.minimum(q(-.02, -.12, .25, .22), q(.03, .28, .17, .2)), q(.03, .08, .19, .3))
        toes = [(-.2, -.47, .125), (-.01, -.53, .095), (.135, -.49, .082), (.25, -.41, .072), (.33, -.3, .062)]
        for x, y, r in toes: f = np.minimum(f, q(x, y, r, r * 1.2))
        e = np.sqrt(f); pit = np.clip((1.06 - e) / .22, 0, 1); rim = np.exp(-((e - 1.25) / .17) ** 2)
        ht = ht * (1 - pit * .5) - pit * 1.15 + rim * .4 * (1 - pit)
        wet = np.maximum(wet, np.clip((.8 - e) / .3, 0, 1))
    wet = np.zeros((H, W), np.float32)
    P = [(215, 735, 1.05, 0), (420, 690, 1.15, 1), (610, 470, 1.0, 0), (850, 425, 1.1, 1), (1010, 205, .95, 0), (1235, 190, 1.1, 1)]
    for x, y, a, l in P: print_(x, y, a, l, .78 * M)
    gx, gy = cv2.Sobel(cv2.GaussianBlur(ht, (0, 0), 1.6), cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(cv2.GaussianBlur(ht, (0, 0), 1.6), cv2.CV_32F, 0, 1, ksize=3)
    lit = np.clip(.92 + (gx * .7 + gy * 1.0) * -2.4, .35, 1.75)[..., None]
    deep = np.clip(-ht, 0, 1)[..., None]; im = hexa("#7f5639") * (1 - deep) + hexa("#4a3022") * deep; im = im * lit * (1 + .1 * noise(W, H, 30, 20)[..., None]); im = im * (1 - .5 * wet[..., None]) + hexa("#6d8a92") * .5 * wet[..., None] * np.clip(.6 + .5 * noise(W, H, 14, 9)[..., None], 0, 1)
    im = repaint(np.clip(im, 0, 1).astype(np.float32), (20, 9, 4.5), .05, (0, .05, .05))
    d = np.full((H, W), 9., np.float32)
    for (x0, y0, *_), (x1, y1, *_) in zip(P, P[1:]):
        t = np.clip(((xx - x0) * (x1 - x0) + (yy - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); d = np.minimum(d, np.hypot(xx - x0 - t * (x1 - x0), yy - y0 - t * (y1 - y0)) / 190)
    d = np.minimum(d, np.hypot((xx - 960) / 1.1, yy - 640) / 190)
    al = np.clip((1.0 - d + .22 * noise(W, H, 16, 10) + .1 * noise(W, H, 60, 40)) / .1, 0, 1); al *= np.clip(np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / 30, 0, 1)
    cv2.imwrite(os.path.join(TEXTURES, "clue_mud.png"), (np.dstack([im[..., ::-1], al]) * 255).astype(np.uint8))
    sys.exit()

# ---------------------------------------------------------------- The notebook
# Everything is measured on a screen of 1616 by 720, and painted S times as sharp.
# The same numbers are in godot/scripts/notebook.gd.
S = 1.5
LEFT, TOP, WIDE, HIGH = 186, 22, 1236, 690  # The part of the screen with the open notebook.
CELL = (290, 200)  # Room for one little picture below it, three next to each other.
RED, PENCIL = "#a5352b", "#9a8b78"
page = np.zeros((int((HIGH + 2 * CELL[1]) * S) // 4 * 4 + 4, int(WIDE * S) // 4 * 4 + 4, 4), np.float32); H, W = page.shape[:2]
def soft(im, b=(12, 6, 3), j=.04): return repaint(im, tuple(v * S for v in b), j, (0, .05, .05))
def paper(w, h, tint="#efe0bd"):
    """In real pixels, like everything that returns a picture."""
    im = np.ones((h, w, 3), np.float32) * hexa(tint)
    for _ in range(int(w * h / 260 / S / S)): x, y = R.uniform(0, w), R.uniform(0, h); a = R.uniform(-.25, .25); l = R.uniform(40, 120) * S; stroke(im, [(x, y), (x + l * math.cos(a), y + l * math.sin(a))], R.uniform(8, 20) * S, hexa(tint) * R.uniform(.965, 1.03), .01)
    return im
def paste(im, x, y, mask=None, turn=0.0, shadow=0.0):
    """Lays a picture on the page. x and y are on the screen."""
    h, w = im.shape[:2]; m = np.ones((h, w), np.float32) if mask is None else mask; p = int(30 * S); im = cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_REPLICATE); m = cv2.copyMakeBorder(m, p, p, p, p, cv2.BORDER_CONSTANT, value=0)
    M = cv2.getRotationMatrix2D((w / 2 + p, h / 2 + p), turn, 1); s = (w + 2 * p, h + 2 * p); im = cv2.warpAffine(im.astype(np.float32), M, s, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); m = np.clip(cv2.warpAffine(m, M, s, flags=cv2.INTER_LINEAR), 0, 1)
    def lay(c, a, dx, dy):
        x0, y0 = int((x - LEFT + dx) * S) - p, int((y - TOP + dy) * S) - p; X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x0 + s[0]), min(H, y0 + s[1]); a = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]; c = c[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] if c.ndim == 3 else c; d = page[Y0:Y1, X0:X1]
        d[..., :3] = d[..., :3] * (1 - a) + c * a; d[..., 3:] = d[..., 3:] + (1 - d[..., 3:]) * a  # The colors are mixed with how much there is of them.
    if shadow: lay(np.array([.1, .07, .05], np.float32), cv2.GaussianBlur(m, (0, 0), 5 * S) * shadow, 4, 6)
    lay(im, m, 0, 0)
def rag(w, h, k=3.0):
    """The mask of a piece of paper with slightly wobbly edges."""
    k *= S; yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) + noise(w, h, int(w / 22 / S), int(h / 22 / S)) * k; return np.clip((e - k * .6) / 1.5, 0, 1).astype(np.float32)
px = lambda v: int(round(v * S))
# The cover and the pages.
X0, X1, Y0, Y1 = 218, 1398, 38, 694; MIDX = (X0 + X1) // 2
cw, ch = px(X1 - X0 + 44), px(Y1 - Y0 + 20); cover = soft(np.clip(np.ones((ch, cw, 3), np.float32) * hexa("#7c4528") * (1 + .16 * noise(cw, ch, 60, 30)[..., None]), 0, 1), (16, 7), .07); paste(cover, X0 - 22, Y0 - 8, rag(cw, ch, 2))
for s, x in ((0, X0), (1, MIDX)):
    w, h = px(MIDX - X0), px(Y1 - Y0 - 6)
    for o in (8, 4): paste(paper(w, h, "#d9c69b"), x + (o if s else -o), Y0 + o, rag(w, h, 2), 0, .15)
    p = paper(w, h); xx = np.arange(w) / w; p *= np.clip(1 - np.exp(-(xx if s else 1 - xx) * 16) * .32, 0, 1)[None, :, None]; p *= (1 - .07 * np.clip(noise(w, h, 5, 6), 0, 1))[..., None]; paste(p, x, Y0, rag(w, h, 2), 0, .2)
ink = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(ink); K = 2 * S
def line(pts, color, w=3.0, wob=1.0):
    q = []
    for (a, b), (c, e) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(c - a, e - b) / 14)); q += [(K * (a + (c - a) * i / n + R.uniform(-wob, wob) - LEFT), K * (b + (e - b) * i / n + R.uniform(-wob, wob) - TOP)) for i in range(n + 1)]
    d.line(q, fill=rgb8(color) + (255,), width=int(w * K), joint="curve")
def unknown(x, y, w, h, size):
    """An empty place with a question mark, in pencil. The picture lands on top of it later."""
    line([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], PENCIL, 2, 1.2); f = ImageFont.truetype(HAND, int(size * K)); d.text((K * (x + w / 2 - LEFT), K * (y + h / 2 - TOP)), "?", font=f, fill=rgb8(PENCIL) + (255,), anchor="mm")
for x in (X0 + 42, MIDX + 48): line([(x, 110), (x + (100 if x < MIDX else 142), 108)], RED, 3)
for i in range(3): unknown(X0 + 48, 140 + i * 186, 220, 132, 74); unknown(MIDX + 94, 134 + i * 142, 184, 106, 62)
a = np.asarray(ink.resize((W, H), Image.LANCZOS), np.float32) / 255; al = a[..., 3:] * np.clip(.93 + .12 * noise(W, H, 200, 90)[..., None], 0, 1); page[..., :3] = page[..., :3] * (1 - al) + a[..., :3] * al
# The wire through the middle.
for i in range(15):
    y = Y0 + 32 + i * 42; P = lambda a, b: (int((a - LEFT) * S), int((b - TOP) * S))
    for dy, c, t in ((3, (.2, .14, .1), 7), (0, (.36, .38, .38), 6), (-1, (.78, .8, .78), 2)): q = np.array([((MIDX + math.cos(v) * 20 - LEFT) * S, (y + dy + math.sin(v) * 9 - TOP) * S) for v in np.linspace(math.pi, math.tau, 20)]); m = np.zeros((H, W), np.float32); cv2.polylines(m, [np.round(q * 16).astype(np.int32)], False, 1, px(t), cv2.LINE_AA, 4); page[..., :3] = page[..., :3] * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]
    for s in (-1, 1): cv2.circle(page, P(MIDX + s * 20, y), px(5), (.16, .1, .07, 1), -1, cv2.LINE_AA)

# The little paintings.
def ring(im, dr, w, h):
    fade(im, (0, 0, w, h), "#8fb0a8", "#c9d3b0"); k = w / 260
    for i in range(11): pine(dr, w * (i + .4) / 11, h * .6 + (i % 3) * 6 * k, (80 + i * 37 % 40) * k, "#3f6a52", "#5a8a68")
    dr.ellipse([2 * -w * .1, 2 * h * .5, 2 * w * 1.1, 2 * h * 1.25], fill=rgb8("#789a50"))
    st = [(math.cos(t) * .34 * w + w / 2, h * .72 + math.sin(t) * h * .15, q) for t, q in [(i / 7 * math.tau + .2, (1, .8, 1.15, .9, .72, 1.05, .86)[i]) for i in range(7)]]
    for x, y, q in sorted(st, key=lambda v: v[1]):
        a, b = 11 * k, 48 * k * q; dr.ellipse([2 * (x - a * .6), 2 * (y - 4 * k), 2 * (x + a * 2.6), 2 * (y + 5 * k)], fill=rgb8("#55753f"))
        dr.polygon([(2 * p, 2 * r) for p, r in ((x - a, y), (x - a * .8, y - b * .8), (x - a * .2, y - b), (x + a * .6, y - b * .9), (x + a, y))], fill=rgb8("#8d9690")); dr.polygon([(2 * p, 2 * r) for p, r in ((x - a, y), (x - a * .8, y - b * .8), (x - a * .2, y - b), (x - a * .1, y))], fill=rgb8("#b5b7a6")); dr.polygon([(2 * p, 2 * r) for p, r in ((x - a * .8, y - b * .8), (x - a * .2, y - b), (x + a * .6, y - b * .9), (x, y - b * .78))], fill=rgb8("#7d9a4c"))
def moon(im, dr, w, h):
    fade(im, (0, 0, w, h), "#16273f", "#3f6478"); k = h / 130; dr.ellipse([2 * (w * .5 - 30 * k), 2 * (h * .42 - 30 * k), 2 * (w * .5 + 30 * k), 2 * (h * .42 + 30 * k)], fill=rgb8("#f8e8b4"))
    for a, b, r in ((-9, -6, 6), (8, 7, 8), (10, -12, 4)): dr.ellipse([2 * (w * .5 + (a - r) * k), 2 * (h * .42 + (b - r) * k), 2 * (w * .5 + (a + r) * k), 2 * (h * .42 + (b + r) * k)], fill=rgb8("#e6cf92"))
    for i in range(9): pine(dr, w * (i + .5) / 9, h * 1.04, (44 + i * 31 % 26) * k, "#132a30", "#1d3d42")
    for i in range(12): x, y = (i * 97 % 100) / 100 * w, (i * 53 % 50) / 100 * h; dr.ellipse([2 * x - 3, 2 * y - 3, 2 * x + 3, 2 * y + 3], fill=rgb8("#f4ecd0"))
def stew(im, dr, w, h):
    fade(im, (0, 0, w, h), "#c9a873", "#8f6238"); k = h / 130; c = (w / 2, h * .56); q = lambda x0, y0, x1, y1, col_: dr.ellipse([2 * (c[0] + x0 * k), 2 * (c[1] + y0 * k), 2 * (c[0] + x1 * k), 2 * (c[1] + y1 * k)], fill=rgb8(col_))
    q(-58, 26, 66, 50, "#6b4526"); dr.pieslice([2 * (c[0] - 52 * k), 2 * (c[1] - 52 * k), 2 * (c[0] + 52 * k), 2 * (c[1] + 44 * k)], 0, 180, fill=rgb8("#a5673a")); q(-52, -22, 52, 12, "#c48a52"); q(-44, -18, 44, 8, "#8e2c46")
    for a, b in ((-20, -8), (4, -12), (22, -5), (-4, -2)): q(a - 7, b - 6, a + 7, b + 6, "#c4435a"); q(a - 4, b - 4, a, b - 1, "#f0a0a8")
    for s in (-16, 4, 24): dr.line([(2 * (c[0] + (s + 5 * math.sin(t)) * k), 2 * (c[1] + (-28 - t * 7) * k)) for t in range(5)], fill=rgb8("#f3e6c8"), width=int(7 * k))
def prints(im, dr, w, h):
    dr.rectangle([0, 0, w * 2, h * 2], fill=rgb8("#8a6344")); k = h / 150
    for i in range(7):
        t = i / 7 * math.tau; x, y = w * .74 + math.cos(t) * 46 * k, h * .55 + math.sin(t) * 38 * k; dr.ellipse([2 * (x - 11 * k), 2 * (y - 7 * k), 2 * (x + 15 * k), 2 * (y + 12 * k)], fill=rgb8("#5f4230")); dr.ellipse([2 * (x - 11 * k), 2 * (y - 13 * k), 2 * (x + 11 * k), 2 * (y + 9 * k)], fill=rgb8("#a9aca0")); dr.ellipse([2 * (x - 9 * k), 2 * (y - 13 * k), 2 * (x + 8 * k), 2 * (y - 3 * k)], fill=rgb8("#86a053"))
    foot(dr, w * .25 + 2, h * .5 + 3, h * .86, rgb8("#b98d66"), False); foot(dr, w * .25, h * .5, h * .82, rgb8("#3c281f"), False)
def photo(im, dr, w, h):
    moon(im, dr, w, h); x = lambda a: 2 * w * a; y = lambda a: 2 * h * a
    dr.polygon([(x(a), y(b)) for a, b in ((-.05, 1.1), (-.05, .05), (.06, -.05), (.24, -.05), (.33, .15), (.36, .5), (.33, 1.1))], fill=rgb8("#7a4d2e")); dr.ellipse([x(.05), y(.2), x(.33), y(.72)], fill=rgb8("#c99a70")); dr.ellipse([x(.1), y(.3), x(.28), y(.62)], fill=rgb8("#a87450")); dr.ellipse([x(.13), y(.33), x(.265), y(.6)], fill=rgb8("#2a1a14")); dr.ellipse([x(.205), y(.38), x(.243), y(.46)], fill=(255, 255, 255)); dr.polygon([(x(a), y(b)) for a, b in ((.03, .25), (.19, .14), (.34, .24), (.33, .34), (.19, .25), (.05, .36))], fill=rgb8("#55301f"))
def pot(im, dr, w, h):
    fade(im, (0, 0, w, h), "#b98652", "#a06f42"); k = h / 150
    for i in range(1, 4): dr.line([(0, 2 * h * i / 4), (2 * w, 2 * h * i / 4 + 4)], fill=rgb8("#7a5030"), width=int(5 * k))
    e = lambda x, y, a, b, c: dr.ellipse([2 * (x - a) * k, 2 * (y - b) * k, 2 * (x + a) * k, 2 * (y + b) * k], fill=rgb8(c)); m = w / k
    e(m * .36, 118, 88, 16, "#70482a"); dr.polygon([(2 * a * k, 2 * b * k) for a, b in ((m * .36 - 78, 50), (m * .36 - 78, 96), (m * .36 - 60, 118), (m * .36 + 30, 124), (m * .36 + 30, 30), (m * .36 - 60, 34))], fill=rgb8("#56605d")); e(m * .36 + 30, 77, 30, 48, "#7e8985"); e(m * .36 + 32, 77, 23, 40, "#2f2426"); e(m * .36 + 34, 104, 12, 7, "#8a2a48")
    for a, b, r in ((m * .36 + 82, 118, 11), (m * .36 + 104, 100, 6), (m * .36 + 70, 136, 5)): e(a, b, r, r * .7, "#82254a")
    for i in range(26): t = -1.1 + i / 25 * 2.2; l = R.uniform(30, 48); X = m * .83; dr.line([(2 * (X + (i - 13) / 2) * k, 2 * 112 * k), (2 * (X + math.sin(t) * l) * k, 2 * (112 - math.cos(t) * l * 1.15) * k)], fill=rgb8(R.choice(["#7b4a2a", "#9a6238", "#b57a48"])), width=int(5 * k))
def picture(fn, w, h): w, h = px(w), px(h); im, _ = canvas(w, h); fn(im, ImageDraw.Draw(im), w, h); return soft(done(im), (10, 5, 2.6))
spot = lambda i, row: (LEFT + CELL[0] * (i + .5), TOP + HIGH + CELL[1] * (row + .5))
for i, fn in enumerate((prints, photo, pot)):  # Taped in, with a white edge.
    x, y = spot(i, 0); w, h, turn = 244, 156, (1.6, -2.0, 1.2)[i]; card = np.ones((px(h), px(w), 3), np.float32) * hexa("#fbf4e2"); im = picture(fn, w - 16, h - 16); card[px(8):px(8) + im.shape[0], px(8):px(8) + im.shape[1]] = im
    paste(card, x - w / 2, y - h / 2, None, turn, .35); t = paper(px(74), px(24), "#e8c667"); paste(t, x - 37, y - h / 2 - 9, rag(px(74), px(24), 2) * .82, turn + (4, -5, 3)[i], .1)
for i, fn in enumerate((ring, moon, stew)):
    x, y = spot(i, 1); w, h = 200, 122; paste(picture(fn, w, h), x - w / 2, y - h / 2, rag(px(w), px(h), 1.6), (-1, 1.2, -.8)[i], .3)
page[..., :3] /= np.maximum(page[..., 3:], 1e-3)
Image.fromarray((np.clip(page, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(TEXTURES, "notebook.png")); print("notebook.png", W, H)
