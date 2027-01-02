"""Paints the vacation guy. make_character.py calls `paint` with his finished models.

Every face gets its own place in one picture (`guy_paint.png`), and every dot of that
picture knows where it is on his body. So the checks of his shirt run on around him, the
strokes of his beard follow the hair, and nothing stops at the edge of a face. `KINDS`
below has one small function for every material. All sizes are in meters.
"""
import math
import os

import bpy
import cv2
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SIZE, FINE = 1024, 2  # The picture, and how much bigger it is while painting.
LIGHT = np.array([-0.25, 0.85, 0.45]) / np.linalg.norm([-0.25, 0.85, 0.45])


def hexa(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def noise(u, v, seed):
    """Soft random values between -1 and 1, one for every cell of u and v."""
    i, j = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)

    def at(x, y):
        h = (x * 374761393 + y * 668265263 + seed * 982451653) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((h ^ (h >> 16)) & 0xFFFF) / 32767.5 - 1
    return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b


def strokes(along, across, length, width, seed):
    """Brush strokes that are `length` long and `width` wide."""
    return 0.6 * noise(along / length, across / width, seed) + 0.4 * noise(along / length * 1.7, across / width * 2.3, seed + 7)


def soft(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bump(x, middle, width):
    return np.exp(-((x - middle) / width) ** 2)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


class Spot:
    """The dots of one material: where they are, which way they face, and how far they
    are from the nearest sharp edge."""
    def __init__(self, p, n, edge, data):
        self.p, self.n, self.edge, self.data = p, n, edge, data
        self.x, self.y, self.z = p[:, 0], p[:, 1], p[:, 2]

    def plain(self, color):
        return np.repeat(hexa(color)[None], len(self.p), 0)

    def flat(self):
        """Two directions on a box or other flat thing: along, and up."""
        side = np.abs(self.n[:, 0]) > 0.7
        top = np.abs(self.n[:, 1]) > 0.7
        return np.where(side, self.z, self.x), np.where(top, self.z, self.y)

    def pole(self):
        """Along a round beam from a to b, around it in meters, and how far from its middle."""
        a, b = (np.array(q) for q in self.data[:2])
        d = (b - a) / np.linalg.norm(b - a)
        w = self.p - a
        t = w @ d
        r = w - t[:, None] * d
        e = np.cross(d, [0, 0, 1] if abs(d[2]) < 0.9 else [1, 0, 0])
        e /= np.linalg.norm(e)
        f = np.cross(d, e)
        far = np.linalg.norm(r, axis=1)
        return t, np.arctan2(r @ f, r @ e), far, np.abs(self.n @ d) > 0.8


def worn(s, c, light, amount=0.7, width=0.011):
    """Edges where the paint or the cloth is lighter."""
    k = soft(s.edge, width, width * 0.25) * soft(noise(s.x * 45 + s.z * 31, s.y * 45, 91) + 0.45, 0, 0.5)
    return mix(c, hexa(light), k * amount)


# --- Cloth ------------------------------------------------------------------

def checks(a, b, along, seed):
    """Big red checks. `a` and `b` count them, and every second one is dark. The paint
    runs over the lines a little."""
    a = a + 0.05 * noise(b * 3.1, a * 0.8, seed) + 0.02 * noise(b * 11, a * 2, seed + 1)
    b = b + 0.05 * noise(a * 3.1, b * 0.8, seed + 2) + 0.02 * noise(a * 11, b * 2, seed + 3)
    dark = lambda q: soft(np.abs((q % 2) - 1), 0.47, 0.53)
    da, db = dark(a), dark(b)
    red, half, deep = hexa("#c5392c"), hexa("#902c26"), hexa("#43201f")
    c = mix(mix(np.repeat(red[None], len(a), 0), half, np.maximum(da, db)), deep, da * db)
    # Brushed cloth: short strokes up and down in the light checks, sideways in the dark ones.
    c = c * (1 + 0.13 * strokes(b, a, 0.55, 0.10, seed + 4) * (1 - db) + 0.13 * strokes(a, b, 0.55, 0.10, seed + 5) * db)[:, None]
    return c


def shirt(s):
    around = np.arctan2(s.x, s.z)
    c = checks(around / math.tau * 16 + 0.5, s.y / 0.112, s.y, 11)
    # It hangs over his jeans, so the cloth folds there, and below his arms.
    low = soft(s.y, 0.84, 0.68)
    fold = np.sin(around * 15 + 2.2 * noise(around * 4, s.y * 7, 21)) * low
    fold += bump(s.y, 0.93 + 0.05 * np.abs(around) / 1.6, 0.012) * soft(np.abs(around), 1.0, 1.35) * soft(np.abs(around), 2.1, 1.75) * -1.6
    c = c * (1 + 0.13 * fold)[:, None]
    # The middle, with its buttons.
    line = bump(s.x, 0.028 + 0.002 * noise(s.y * 30, s.y * 0, 5), 0.0035) * (s.z > 0)
    c = c * (1 - 0.45 * line)[:, None]
    y = ((s.y + 0.02) % 0.095) - 0.0475
    button = soft(np.hypot(s.x, y), 0.0125, 0.0095) * (s.z > 0) * (s.y < 1.1)
    return mix(c, hexa("#d9c39a"), button)


def sleeve(s):
    sh, el, wr = (np.array(q) for q in s.data)
    parts = []
    for a, b, start in ((sh, el, 0.0), (el, wr, np.linalg.norm(el - sh))):
        d = (b - a) / np.linalg.norm(b - a)
        t = (s.p - a) @ d
        r = s.p - a - t[:, None] * d
        e = np.array([0, 0, 1.0]) - d * d[2]
        e /= np.linalg.norm(e)
        parts.append((start + t, np.arctan2(r @ np.cross(d, e), r @ e)))
    long = np.linalg.norm(el - sh)
    first = (s.p - el) @ ((wr - sh) / np.linalg.norm(wr - sh)) < 0
    t = np.where(first, parts[0][0], parts[1][0])
    turn = np.where(first, parts[0][1], parts[1][1])
    c = checks(turn / math.tau * 6, t / 0.098, t, 31 if sh[0] > 0 else 41)
    # Folds in the bend of his arm, where he looks at it from the front.
    front = soft(np.cos(turn), -0.5, 0.8)
    wave = t - long + 0.022 * np.cos(turn * 1.0 + 0.8) + 0.008 * noise(turn * 3, t * 20, 51)
    dark = sum(bump(wave, q, 0.008) for q in (-0.055, -0.012, 0.034))
    light = sum(bump(wave, q, 0.009) for q in (-0.036, 0.010, 0.056))
    return c * (1 + front * (0.20 * light - 0.42 * dark))[:, None]


def cuff(s):
    c = s.plain("#4a2222")
    return worn(s, c * (1 + 0.16 * strokes(s.x + s.z, s.y, 0.05, 0.008, 61))[:, None], "#7d3a33", 0.6)


def jeans(s):
    c = s.plain("#3f5876")
    c = c * (1 + 0.13 * strokes(s.y, s.x * 1.0 + s.z * 0.8, 0.16, 0.012, 71))[:, None]
    side = np.sign(s.x)
    out = s.x * side
    # Faded knees, with the white strokes of worn denim, and folds under them.
    knee = bump(s.y, 0.40, 0.085) * bump(out, 0.155, 0.075) * (s.n[:, 2] > 0.05)
    c = mix(c, hexa("#7f9bb7"), 0.55 * knee * soft(strokes(s.x, s.y + 0.35 * (out - 0.15), 0.08, 0.011, 72) + 0.45, 0, 0.7))
    for y, k in ((0.325, 0.30), (0.285, 0.22), (0.495, 0.20), (0.53, 0.22)):
        line = s.y - y + 0.35 * (out - 0.15) + 0.01 * noise(s.x * 25, s.z * 25, 73)
        c = c * (1 - k * bump(line, 0, 0.007) * soft(noise(s.x * 9, s.z * 9 + y * 90, 74) + 0.5, 0, 0.5) + 0.5 * k * bump(line, 0.014, 0.008))[:, None]
    # The seam on the outside of each leg.
    seam = bump(s.z, 0.012, 0.005) * (out > 0.2) * (s.y < 0.62)
    return mix(c, hexa("#263750"), 0.6 * seam)


def turn_up(s):
    c = s.plain("#7891ab") * (1 + 0.12 * strokes(s.y, s.x + s.z, 0.05, 0.008, 76))[:, None]
    return worn(s, c, "#b9c8d4", 0.6)


def sock(s):
    a = np.arctan2(s.x - np.sign(s.x) * 0.165, s.z)
    return s.plain("#d9c9a4") * (1 + 0.12 * np.sin(a * 18))[:, None]


def brim(s):
    """The folded edge of his hat: thick ribs with a short golden stroke on each."""
    a = np.arctan2(s.x, s.z) / math.tau * 32
    rib = np.abs(((a + 0.06 * noise(s.y * 25, a * 0.7, 81)) % 1) - 0.5) * 2  # 0 in the middle of a rib.
    c = mix(s.plain("#d99a2e"), hexa("#9a611c"), soft(rib, 0.62, 0.95) * 0.85)
    which = np.floor(a)
    top = 1.652 + 0.012 * noise(which * 3.7, which * 0, 82)
    bottom = 1.612 + 0.014 * noise(which * 5.1, which * 0, 83)
    mark = soft(rib, 0.50, 0.28) * soft(s.y, bottom - 0.010, bottom + 0.006) * soft(s.y, top + 0.004, top - 0.008)
    return mix(c, hexa("#f6cf68"), 0.8 * mark)


def hat(s):
    a = np.arctan2(s.x, s.z) / math.tau * 32
    rib = np.abs((a % 1) - 0.5) * 2
    c = s.plain("#dfa435") * (1 + 0.11 * strokes(s.y, a * 0.05, 0.07, 0.016, 84))[:, None]
    c = c * (1 - 0.17 * soft(rib, 0.55, 1) * soft(s.y, 1.82, 1.74))[:, None]
    return mix(c, hexa("#f4c95c"), 0.45 * soft(rib, 0.4, 0.1) * soft(noise(np.floor(a) * 3.1, s.y * 18, 85), 0.0, 0.5))


def wool(s):
    c = s.plain("#efe1bf")
    q = s.p - s.p.mean(0)
    a, h = np.arctan2(q[:, 0], q[:, 2]), q[:, 1]
    return c * (1 + 0.20 * strokes(h + 0.4 * np.sin(a * 2) * 0.05, a * 0.05, 0.05, 0.009, 86))[:, None]


# --- Hair and skin ------------------------------------------------------------

def hair(along, across, seed, dark, base, light, lock=0.03):
    """Locks of hair: dark between them, and a few copper strokes on top."""
    n = len(along)
    bend = across + 0.35 * lock * noise(along * 9, across / lock * 0.35, seed)
    q = bend / lock + 0.25 * noise(along * 6, bend / lock * 0.9, seed + 1)
    gap = np.abs((q % 1) - 0.5) * 2
    which = np.floor(q)
    c = np.repeat(hexa(base)[None], n, 0) * (1 + 0.10 * noise(which * 3.3, along * 3, seed + 2) + 0.10 * strokes(along, bend, 0.12, lock * 0.22, seed + 3))[:, None]
    c = mix(c, hexa(dark), 0.75 * soft(gap, 0.72, 1.0) * soft(noise(along * 7, which * 5.3, seed + 4) + 0.75, 0, 0.6))
    shine = soft(gap, 0.45, 0.1) * soft(noise(along * 8, which * 7.9, seed + 5), 0.05, 0.40)
    return mix(c, hexa(light), 0.75 * shine)


def beard(s):
    wide = np.interp(s.y, [1.06, 1.13, 1.24, 1.34, 1.42, 1.5], [0.085, 0.165, 0.222, 0.238, 0.232, 0.225])
    middle = np.interp(s.y, [1.06, 1.13, 1.24, 1.34, 1.42, 1.5], [0.255, 0.215, 0.155, 0.10, 0.055, 0.0])
    across = np.arctan2(s.x / wide, np.maximum(s.z - middle, -0.05) / 0.16 + 0.15)
    c = hair(s.y, across * 0.2, 101, "#7c3315", "#b9592a", "#e39348", 0.034)
    # Darker under his moustache and lighter at the end.
    mouth = np.exp(-((s.x / 0.15) ** 2 + ((s.y - 1.375) / 0.035) ** 2)) * (s.z > 0.15)
    c = c * (1 - 0.35 * mouth)[:, None]
    return c * (0.93 + 0.14 * soft(s.y, 1.34, 1.12))[:, None]


def head_hair(s):
    return hair(s.y, np.arctan2(s.x, -s.z) * 0.21, 111, "#7c3315", "#b3562a", "#d9853f", 0.040)


def moustache(s):
    k = np.abs(s.x)
    return hair(k, (s.y - 1.42 + 0.9 * k * k) * 1.0 + 0.2 * (s.z - 0.25), 121, "#8d3f1b", "#c8703a", "#f0ad62", 0.022)


def brow(s):
    return hair(s.x, s.y + 0.2 * s.x * np.sign(s.x), 131, "#6f2f14", "#9c4a25", "#c9743a", 0.014)


def skin(s):
    c = s.plain("#efb891") * (1 + 0.035 * strokes(s.x + s.z, s.y, 0.05, 0.02, 141))[:, None]
    # Warm cheeks and a warm shadow under his hat, painted right on his face.
    k = np.abs(s.x)
    cheek = np.exp(-(((k - 0.135) / 0.052) ** 2 + ((s.y - 1.447) / 0.040) ** 2)) * (s.z > 0.05)
    return mix(c, hexa("#d9755a"), 0.75 * cheek)


def cheek(s):
    k = np.abs(s.x)
    near = np.exp(-(((k - 0.137) / 0.040) ** 2 + ((s.y - 1.450) / 0.030) ** 2))
    return mix(s.plain("#e3a07e"), hexa("#d96f57"), 0.85 * near)


def nose(s):
    near = np.exp(-((s.x / 0.045) ** 2 + ((s.y - 1.455) / 0.040) ** 2 + ((s.z - 0.285) / 0.045) ** 2))
    shine = np.exp(-(((s.x + 0.014) / 0.012) ** 2 + ((s.y - 1.487) / 0.010) ** 2)) * (s.z > 0.25)
    return mix(mix(s.plain("#e2a07c"), hexa("#d2705a"), 0.7 * near), hexa("#f9dcc0"), 0.7 * shine)


def ear(s):
    inside = np.exp(-(((s.y - 1.46) / 0.028) ** 2 + ((s.z + 0.005) / 0.02) ** 2)) * (np.abs(s.x) > 0.225)
    return mix(s.plain("#e0a07e"), hexa("#b8634c"), 0.65 * inside)


def hand(s):
    c = s.plain("#efb891")
    wrist, d = (np.array(q) for q in s.data)
    t = (s.p - wrist) @ d
    # Lines between his fingers on the outside, and warm knuckles.
    line = np.abs((((s.z - wrist[2]) / 0.028) % 1) - 0.5) * 2
    low = soft(t, 0.065, 0.085)
    c = mix(c, hexa("#b06a50"), 0.65 * soft(line, 0.72, 0.95) * low)
    return mix(c, hexa("#dc8468"), 0.45 * bump(t, 0.062, 0.014))


def eye(s):
    return s.plain("#2a211f")


def plain(s):
    return s.plain(s.data)


# --- Leather, packs and things -------------------------------------------------

def leather(base, light):
    def paint(s):
        u, v = s.flat()
        c = s.plain(base) * (1 + 0.15 * strokes(u, v, 0.07, 0.012, 151) + 0.06 * noise(u * 30, v * 30, 152))[:, None]
        return worn(s, c, light, 0.75)
    return paint


def boot(s):
    side = np.sign(s.x)
    turn = math.radians(14)
    dx, dz = s.x * side - 0.165, s.z
    ahead = dx * math.sin(turn) + dz * math.cos(turn)  # From his ankle to his toes.
    over = dx * math.cos(turn) - dz * math.sin(turn)
    c = s.plain("#7f4b29") * (1 + 0.16 * strokes(ahead, s.y * 1.0 + over * 0.5, 0.06, 0.011, 161))[:, None]
    # A worn, lighter toe with a seam behind it, and dust near the ground.
    c = mix(c, hexa("#b27a47"), 0.6 * soft(ahead, 0.145, 0.195) * soft(noise(ahead * 40, over * 40, 162) + 0.7, 0, 0.8))
    c = c * (1 - 0.5 * bump(ahead + 0.6 * np.abs(over) ** 1.5, 0.135, 0.005))[:, None]
    c = c * (1 - 0.35 * soft(s.y, 0.075, 0.035))[:, None]
    # Laces over the tongue.
    front = soft(ahead, 0.045, 0.06) * soft(np.abs(over), 0.048, 0.040) * (s.y > 0.10)
    c = mix(c, hexa("#5a331e"), 0.6 * front)
    lace = np.abs(((ahead * 0.8 - s.y + 0.25 * over) % 0.030) - 0.015)
    c = mix(c, hexa("#ecd9a6"), front * soft(lace, 0.0060, 0.0040))
    return mix(c, hexa("#4a2a19"), 0.8 * soft(s.y, 0.170, 0.174))


def sole(s):
    c = s.plain("#33251f") * (1 + 0.15 * strokes(s.x + s.z, s.y, 0.04, 0.01, 171))[:, None]
    return mix(c, hexa("#a58052"), 0.7 * soft(s.y, 0.026, 0.031) * (np.abs(s.n[:, 1]) < 0.5))


def webbing(base, light, dark):
    """A strap. `data` says where its middle is at two heights."""
    def paint(s):
        x0, x1, y0, y1, wide = s.data
        off = (s.x - (x0 + (x1 - x0) * (s.y - y0) / (y1 - y0))) / (wide / 2)
        c = s.plain(base) * (1 + 0.12 * strokes(s.y, s.x, 0.10, 0.007, 181))[:, None]
        c = mix(c, hexa(light), 0.55 * bump(off, 0.1, 0.30) * soft(noise(s.y * 14, s.x * 0, 182) + 0.6, 0, 0.6))
        return mix(c, hexa(dark), 0.65 * soft(np.abs(off), 0.62, 0.9))
    return paint


def canvas(base, light, dark, seam=0.019, wear=0.6):
    """The cloth of a backpack: woven, with a stitched line inside worn edges."""
    def paint(s):
        u, v = s.flat()
        c = s.plain(base) * (1 + 0.10 * strokes(v, u, 0.12, 0.016, 191) + 0.07 * strokes(u, v, 0.12, 0.012, 192))[:, None]
        c = c * (1 + 0.10 * noise(u * 7, v * 7, 193))[:, None]
        c = mix(c, hexa(dark), 0.55 * bump(s.edge, seam, 0.0032))
        return worn(s, c, light, wear, 0.010)
    return paint


def pack_front(s):
    """The first backpack. Two straps with buckles run down its back."""
    c = canvas("#5b7845", "#a3b06c", "#37452c")(s)
    x = np.abs(s.x)
    stain = soft(noise(s.x * 9, s.y * 9, 195), 0.1, 0.6) * soft(s.y, 0.86, 0.74)
    c = mix(c, hexa("#6d5a39"), 0.45 * stain)
    back = s.n[:, 2] < -0.7
    strap = soft(np.abs(x - 0.098), 0.0205, 0.0175) * back * (s.y > 0.985)
    c = c * (1 - 0.35 * bump(np.abs(x - 0.098), 0.022, 0.008) * back * (s.y > 0.98))[:, None]
    c = mix(c, hexa("#7a4c2b") * (1 + 0.15 * strokes(s.y, s.x, 0.05, 0.007, 196))[:, None], strap)
    frame = np.maximum(np.abs(x - 0.098) / 0.027, np.abs(s.y - 1.07) / 0.023)
    return mix(c, hexa("#e6b95a"), back * soft(frame, 1.06, 0.98) * soft(frame, 0.55, 0.66))


def pocket(base, light, dark, top, drop, shine):
    """A pocket with a painted flap and a button. `top` is where it ends, `drop` how far
    the flap hangs over it."""
    cloth = canvas(base, light, dark)

    def paint(s):
        c = cloth(s)
        edge = top - drop + 0.010 * np.cos(s.x * 14) * 0
        c = c * (1 - 0.45 * bump(s.y, edge - 0.007, 0.007) + 0.30 * bump(s.y, edge + 0.005, 0.005) + 0.10 * (s.y > edge))[:, None]
        knob = np.hypot(s.x, s.y - edge - 0.028) * np.where(s.n[:, 2] < -0.7, 1, 9)
        return mix(c, hexa(shine), soft(knob, 0.014, 0.010))
    return paint


def roll(base, light, dark):
    """A rolled blanket, with the spiral at both ends."""
    def paint(s):
        t, turn, far, end = s.pole()
        c = s.plain(base) * (1 + 0.14 * strokes(t, turn * 0.09, 0.16, 0.012, 201))[:, None]
        fold = (turn - 2.0 + math.pi) % math.tau - math.pi
        c = c * (1 - 0.45 * bump(fold, 0, 0.07) + 0.25 * bump(fold, 0.17, 0.09))[:, None]
        c = mix(c, hexa(light), 0.6 * soft(s.edge, 0.011, 0.004))
        curl = np.abs(((far / 0.021 - turn / math.tau) % 1) - 0.5) * 2
        inside = mix(s.plain(light), hexa(dark), 0.85 * soft(curl, 0.55, 0.9)) * (1 + 0.10 * noise(turn * 3, far * 90, 202))[:, None]
        return np.where(end[:, None], inside, c)
    return paint


def strap(s):
    t, turn, far, end = s.pole()
    c = s.plain("#74482a") * (1 + 0.16 * strokes(turn * 0.09, t, 0.06, 0.006, 205))[:, None]
    return worn(s, c, "#b8804a", 0.7, 0.007)


def tin(s):
    """An enamel cup: pale blue, a dark rim and a chip."""
    u = np.arctan2(s.x - 0.26, s.z + 0.37)
    c = s.plain("#a9bdc2") * (1 + 0.10 * strokes(s.y, u * 0.05, 0.06, 0.010, 211))[:, None]
    c = mix(c, hexa("#33485c"), 0.9 * soft(s.y, 0.889, 0.893))
    c = mix(c, hexa("#33485c"), soft(noise(u * 5, s.y * 60, 212), 0.62, 0.72))
    deep = (s.n[:, 1] > 0.8) * (s.edge > 0.008)
    return mix(c, hexa("#3b4a50"), 0.85 * deep)


def wood(base, light, dark):
    def paint(s):
        t, turn, far, end = s.pole()
        g = strokes(t, turn * 0.03, 0.22, 0.007, 221)
        return mix(mix(s.plain(base), hexa(dark), 0.6 * soft(g, 0.1, 0.6)), hexa(light), 0.6 * soft(-g, 0.1, 0.6))
    return paint


def metal(s):
    u, v = s.flat()
    c = s.plain("#8f999b") * (1 + 0.14 * strokes(s.y, s.z, 0.05, 0.008, 231))[:, None]
    return worn(s, c, "#dfe6e2", 0.9, 0.012)


def red_paint(s):
    u, v = s.flat()
    c = s.plain("#96332b") * (1 + 0.12 * strokes(u, v, 0.05, 0.01, 235))[:, None]
    return worn(s, c, "#aab0ae", 0.9, 0.009)


def log(s):
    t, turn, far, end = s.pole()
    bark = 0.5 + 0.8 * strokes(t, turn * 0.09, 0.16, 0.024, 241)
    c = mix(mix(s.plain("#6b4029"), hexa("#3a2219"), soft(bark, 0.52, 0.75)), hexa("#a5714a"), 0.8 * soft(bark, 0.42, 0.22))
    c = mix(c, hexa("#73853f"), 0.7 * soft(noise(t * 9, turn * 1.3, 242), 0.25, 0.5) * (s.n[:, 1] > 0.1))
    ring = np.abs(((far / 0.025 + 0.3 * noise(turn * 1.5, far * 20, 243)) % 1) - 0.5) * 2
    cut = mix(s.plain("#dcae74"), hexa("#9c6434"), 0.8 * soft(ring, 0.45, 0.9))
    return np.where(end[:, None], mix(cut, hexa("#5e3626"), 0.85 * soft(s.edge, 0.016, 0.009)), c)


def stew(s):
    c = s.plain("#8d3d25") * (1 + 0.15 * noise(s.x * 30, s.z * 30, 251))[:, None]
    c = mix(c, hexa("#e08a35"), soft(noise(s.x * 42, s.z * 42, 252), 0.15, 0.3))
    return mix(c, hexa("#7f9a45"), soft(noise(s.x * 50, s.z * 50, 253), 0.3, 0.45))


def old_camera(s):
    """Black leather with a silver top."""
    u, v = s.flat()
    c = s.plain("#37312e") * (1 + 0.20 * noise(u * 110, v * 110, 261))[:, None]
    return worn(s, c, "#8c7b68", 0.7, 0.008)


def lens(s):
    t, turn, far, end = s.pole()
    c = s.plain("#8f8b80") * (1 - 0.35 * (np.abs(((t / 0.022) % 1) - 0.5) > 0.36))[:, None]
    glass = mix(s.plain("#1f3340"), hexa("#8fc0cc"), 0.8 * np.exp(-(((s.p - s.p[end].mean(0) if end.any() else s.p)[:, 0] + 0.018) / 0.016) ** 2))
    return np.where((end & (far < 0.045))[:, None], glass, c)


KINDS = {
    "shirt": shirt, "sleeve": sleeve, "cuff": cuff, "jeans": jeans, "turn_up": turn_up, "sock": sock, "brim": brim, "hat": hat, "wool": wool,
    "beard": beard, "hair": head_hair, "moustache": moustache, "brow": brow, "skin": skin, "cheek": cheek, "nose": nose, "ear": ear, "hand": hand, "eye": eye,
    "plain": plain, "boot": boot, "sole": sole, "strap": strap, "tin": tin, "pack": pack_front, "log": log, "stew": stew, "metal": metal, "red_paint": red_paint,
    "camera": old_camera, "lens": lens, "leather": leather("#74482a", "#b8804a"), "buckle": leather("#dcae4e", "#f6da8d"), "clip": leather("#d8c9a0", "#f4ead0"),
    "suspender": webbing("#dea23a", "#f5cd6a", "#99631f"), "pack_strap": webbing("#54663f", "#8d9a5e", "#35422a"), "pack_flap": canvas("#4d673b", "#a3aa6c", "#323f29"),
    "pack_pocket": pocket("#4f6a3c", "#a3aa6c", "#323f29", 0.98, 0.075, "#e6b95a"), "bedroll": roll("#35706c", "#79b0a0", "#1f4c4b"),
    "big_pack": canvas("#96552f", "#c98f5a", "#5c2f1a", wear=0.45), "big_flap": canvas("#6b4529", "#a67a4c", "#3f2717", wear=0.45),
    "big_pocket": pocket("#704a2c", "#a67a4c", "#3f2717", 1.04, 0.10, "#e6b95a"), "big_roll": roll("#cf962f", "#ecc76c", "#8d5c1b"),
    "handle": wood("#a06f45", "#c99a66", "#6f482d"), "bowl": wood("#94623c", "#bb8857", "#643f27"), "spoon": wood("#cfa06a", "#e6c08c", "#a3733f"),
}


# --- From the models to the picture ----------------------------------------------

def spread(objects, twins):
    """Gives all faces their own place. The logs share one: `twins` are copies."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    # His face gets more room, and what you hardly see gets less.
    for o in objects:
        room = ROOM.get(o.name, 1.0)
        kinds = o["kinds"]
        uv = o.data.uv_layers[0].data
        piece = o.data.attributes["piece"].data
        for f in o.data.polygons:
            k = room * (1.45 if kinds[piece[f.index].value] in FACE else 1.0)
            for i in f.loop_indices:
                uv[i].uv = uv[i].uv * k
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    for o, first in twins:
        o.data.uv_layers.new(name="UVMap")
        for a, b in zip(o.data.uv_layers[0].data, first.data.uv_layers[0].data):
            a.uv = b.uv


FACE = {"skin", "cheek", "nose", "ear", "eye", "brow", "moustache", "beard", "brim"}
ROOM = {"axe": 0.8, "log_1": 0.7, "meal": 0.7, "camera": 0.8, "big_pack": 0.8}


def measure(o, n):
    """For every dot of the picture on this model: where it is, which way it faces, how
    far the nearest sharp edge is, and the number of its face."""
    mesh = o.data
    me = lambda v: np.array([v[0], v[2], -v[1]])
    pos = np.array([me(v.co) for v in mesh.vertices])
    nor = np.array([me(f.normal) for f in mesh.polygons])
    uv = np.array([d.uv for d in mesh.uv_layers[0].data]) * [n, -n] + [0, n]
    beside = {}
    for f in mesh.polygons:
        for k in f.edge_keys:
            beside.setdefault(k, []).append(f.index)
    sharp = lambda k: len(beside[k]) < 2 or nor[beside[k][0]] @ nor[beside[k][1]] < math.cos(math.radians(38))
    out = []
    mesh.calc_loop_triangles()
    edges = [[(pos[a], pos[b]) for a, b in f.edge_keys if sharp((a, b))] for f in mesh.polygons]
    for t in mesh.loop_triangles:
        q = uv[list(t.loops)]
        x0, y0 = np.floor(q.min(0)).astype(int)
        x1, y1 = np.ceil(q.max(0)).astype(int) + 1
        xs, ys = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        xs, ys = xs.ravel(), ys.ravel()
        d = np.column_stack([xs + 0.5, ys + 0.5]) - q[0]
        m = np.column_stack([q[1] - q[0], q[2] - q[0]])
        if abs(np.linalg.det(m)) < 1e-9:
            continue
        w = d @ np.linalg.inv(m).T
        ok = (w[:, 0] >= -1e-6) & (w[:, 1] >= -1e-6) & (w.sum(1) <= 1 + 1e-6)
        if not ok.any():
            continue
        w, xs, ys = w[ok], xs[ok], ys[ok]
        a, b, c = pos[list(t.vertices)]
        p = a + w[:, :1] * (b - a) + w[:, 1:] * (c - a)
        edge = np.full(len(p), 1.0)
        for e0, e1 in edges[t.polygon_index]:
            line = e1 - e0
            k = np.clip((p - e0) @ line / (line @ line), 0, 1)
            edge = np.minimum(edge, np.linalg.norm(p - e0 - k[:, None] * line, axis=1))
        out.append((xs, ys, p, np.repeat(nor[t.polygon_index][None], len(p), 0), edge, np.full(len(p), t.polygon_index)))
    return [np.concatenate(k) for k in zip(*out)]


def shadows(tree, p, n, reach=0.28, rays=20):
    """How much light reaches a spot: 1 is all of it."""
    gold = math.pi * (3 - math.sqrt(5))
    dirs = [(math.sqrt((i + 0.5) / rays), gold * i, math.sqrt(1 - (i + 0.5) / rays)) for i in range(rays)]
    out = np.ones(len(p))
    for i, (q, m) in enumerate(zip(p, n)):
        m = Vector(m)
        side = m.orthogonal().normalized()
        other = m.cross(side)
        start = Vector(q) + m * 0.004
        hit = 0.0
        for r, a, up in dirs:
            far = tree.ray_cast(start, side * (r * math.cos(a)) + other * (r * math.sin(a)) + m * up, reach)[3]
            if far is not None:
                hit += 1 - far / reach
        out[i] = 1 - hit / rays
    return out


def paint(objects, twins, path):
    spread(objects, twins)
    n = SIZE * FINE
    image, filled = np.zeros((n, n, 3)), np.zeros((n, n), bool)
    for o in objects:
        xs, ys, p, nor, edge, face = measure(o, n)
        ok = (xs >= 0) & (xs < n) & (ys >= 0) & (ys < n)
        xs, ys, p, nor, edge, face = (q[ok] for q in (xs, ys, p, nor, edge, face))
        kinds, data = o["kinds"], PIECES[o.name]
        piece = np.array([a.value for a in o.data.attributes["piece"].data])[face]
        # Straps have one side: that looks away from his body.
        thin = np.isin(piece, [i for i, k in enumerate(kinds) if k in ("suspender", "pack_strap")])
        wrong = thin & ((nor[:, 0] * p[:, 0] + nor[:, 2] * p[:, 2]) < 0)
        nor[wrong] *= -1
        color = np.zeros((len(p), 3))
        for i, kind in enumerate(kinds):
            at = piece == i
            if at.any():
                color[at] = KINDS[kind](Spot(p[at], nor[at], edge[at], data[i]))
        # Soft shadow in the corners. One in sixteen dots is enough.
        tree = BVHTree.FromPolygons([Vector((v.co.x, v.co.z, -v.co.y)) for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons])
        some = (xs % 4 == 1) & (ys % 4 == 1)
        small = np.zeros((n // 4, n // 4), np.float32)
        have = np.zeros_like(small)
        small[ys[some] // 4, xs[some] // 4] = shadows(tree, p[some], nor[some])
        have[ys[some] // 4, xs[some] // 4] = 1
        blur = lambda q: cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.1), (n, n), interpolation=cv2.INTER_LINEAR)
        shade = (blur(small) / np.maximum(blur(have), 1e-3))[ys, xs]
        shade = np.where(blur(have)[ys, xs] < 0.02, 1, shade)
        glow = np.array([0.0 if k in ("eye", "plain") else 1.0 for k in kinds])[piece]
        # His face stays light, so you can see how he feels.
        dark = (1 - soft(shade, 0.25, 0.95)) * np.array([0.5 if k in ("skin", "cheek", "nose", "ear", "hand") else 1.0 for k in kinds])[piece]
        color = color * (1 - glow[:, None] * dark[:, None] * np.array([0.50, 0.56, 0.50]))  # A little red stays in the shadow.
        # The brush gives what looks up more light, and every plane its own shade.
        up = nor @ LIGHT
        plane = 0.03 * noise(face * 0.731 + 0.5, face * 0.0 + 0.5, 301)
        color = color * (1 + glow * (0.075 * up + plane))[:, None]
        image[ys, xs], filled[ys, xs] = color, True
    # The colors run on past the edges, so no gaps show from far away.
    image = np.clip(image, 0, 1).astype(np.float32)
    have = filled.astype(np.float32)
    small = cv2.resize(image * have[..., None], (SIZE, SIZE), interpolation=cv2.INTER_AREA)
    some = cv2.resize(have, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
    out, known = small / np.maximum(some, 1e-3)[..., None], some > 0.01
    for _ in range(24):
        k = known.astype(np.float32)
        near = cv2.blur(k, (3, 3))
        fill = cv2.blur(out * k[..., None], (3, 3)) / np.maximum(near, 1e-3)[..., None]
        new = ~known & (near > 1e-3)
        out[new] = fill[new]
        known |= new
    out[~known] = hexa("#7a4a30")
    cv2.imwrite(path, np.clip(out[..., ::-1] * 255 + 0.5, 0, 255).astype(np.uint8))
    print("PICTURE", path, f"{filled.mean():.0%} used")


PIECES = {}
