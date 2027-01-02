"""Paints water_paint.png, which repeats over the river.

Run from the repo root (needs opencv-python-headless and Pillow):
    python3 blender/paint_water.py
It has no colors, but three drawings: long strokes that float along with the stream
(red, downwards), the web of light on the bed (green), and the stones on the bed (blue).
The colors are in water.gdshader.
"""
import math, os, sys
import cv2, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from brushes import R, N, oil, stroke
OUT = os.path.join(HERE, "..", "godot", "assets", "textures", "water_paint.png")
S = 512


def everywhere(x, y, reach):
    """The same spot on the sides where it sticks out."""
    return [(x + a, y + b) for a in (-S, 0, S) for b in (-S, 0, S) if -reach < x + a < S + reach and -reach < y + b < S + reach]


def strokes():
    img = np.full((S, S, 3), 0.35, np.float32)
    for n, width, low, high in ((500, 9, 0.24, 0.5), (260, 5, 0.3, 0.62), (70, 4, 0.75, 1.0)):
        for _ in range(n):
            x, y, l, lean, v = R.uniform(0, S), R.uniform(0, S), R.uniform(50, 170), R.uniform(-14, 14), R.uniform(low, high); seed = R.random(); state = R.getstate()
            for a, b in everywhere(x, y, l):
                R.setstate(state); stroke(img, [(a + lean * math.sin(t * math.pi) + seed * 4, b + (t - 0.5) * l) for t in np.linspace(0, 1, 9)], width, (v, v, v), 0.06)
    return img[..., 0]


def web():
    """Light through ripples: the borders between cells."""
    n = 46; pts = N.random((n, 2)) * S; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); xx = xx + 9 * np.sin(yy / S * math.tau * 3); yy = yy + 9 * np.sin(xx / S * math.tau * 2); far = []
    for x, y in pts: dx, dy = np.abs((xx - x + S / 2) % S - S / 2), np.abs((yy - y + S / 2) % S - S / 2); far.append(np.hypot(dx, dy))
    far = np.sort(np.stack(far), 0); line = far[1] - far[0]
    return np.clip(1 - line / 17, 0, 1) ** 1.6


def stones():
    img = np.full((S, S, 3), 0.2, np.float32)
    for _ in range(700):
        x, y, l, v = R.uniform(0, S), R.uniform(0, S), R.uniform(20, 60), R.uniform(0.12, 0.28); state = R.getstate()
        for a, b in everywhere(x, y, l): R.setstate(state); stroke(img, [(a, b), (a + l / 2, b + 3), (a + l, b - 2)], 6, (v, v, v), 0.05)
    spots = []
    for r0, r1, tries in ((24, 36, 60), (13, 22, 260), (6, 11, 700)):
        for _ in range(tries):
            x, y, r = R.uniform(0, S), R.uniform(0, S), R.uniform(r0, r1)
            if all(math.hypot((x - a + S / 2) % S - S / 2, (y - b + S / 2) % S - S / 2) > (r + q) * 0.93 for a, b, q in spots): spots.append((x, y, r))
    for x, y, r in spots:
        v, turn, wide = R.uniform(0.42, 0.8), R.uniform(0, 180), R.uniform(0.68, 0.92)
        for a, b in everywhere(x, y, r * 2):
            e = lambda dx, dy, k, c: cv2.ellipse(img, (int((a + dx) * 16), int((b + dy) * 16)), (int(r * k * 16), int(r * k * wide * 16)), turn, 0, 360, (c,) * 3, -1, cv2.LINE_AA, 4)
            e(r * 0.14, r * 0.2, 1.06, 0.06); e(0, 0, 0.98, v * 0.72); e(-r * 0.06, -r * 0.08, 0.84, v); e(-r * 0.18, -r * 0.24, 0.45, min(1, v * 1.18))
    return oil(cv2.copyMakeBorder(img, 8, 8, 8, 8, cv2.BORDER_WRAP), 2)[8:-8, 8:-8, 0]


Image.fromarray((np.clip(np.stack([strokes(), web(), stones()], -1), 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT)
