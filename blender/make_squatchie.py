"""Makes Squatchie: his model, his bones and how he moves.

Run from the repo root, after paint_store.py (needs bpy and opencv-python-headless):
    python3 blender/make_squatchie.py

Made after two pictures of Daampie. y is up and he looks along z, in meters, so his
left side is at +x. Every piece follows one bone. The jagged fur hangs over the
joints, so nothing opens up when he moves. To add a movement, write a function like
`idle` and add it to MOVES or ACTIONS at the bottom, as in make_character.py.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_store import *
import make_character as guy
from make_character import arm, key, limb, mirror, smooth, turned, wave
from mathutils import Matrix
V = Vector
CAPE, UPPER, BODY, LOW, DEEP, SKIN, SKIN_LIT, INK_ = "#a3623f", "#854b33", "#63392a", "#563226", "#3c241d", "#bd794e", "#cc8a5f", "#2a1a16"

# Where the bones start and end, for his left side (+x).
HIP, KNEE, ANKLE, BALL = V((.24, 1.1, 0)), V((.29, .62, .07)), V((.31, .17, 0)), V((.36, .05, .3))
SHOULDER, ELBOW, WRIST, KNUCKLES = V((.55, 1.9, .06)), V((.84, 1.38, .03)), V((.93, .94, .15)), V((.95, .7, .2))
LEAN = 4
BONES = {  # name: (parent, start, end)
    "Hips": (None, (0, 1.1, 0), (0, 1.35, 0)),
    "Chest": ("Hips", (0, 1.35, 0), (0, 2.0, 0)),
    "Head": ("Chest", (0, 2.2, .1), (0, 2.8, .1)),
}
for _side, _s in (("L", 1), ("R", -1)):
    for _name, _parent, _a, _b in (("Arm", "Chest", SHOULDER, ELBOW), ("Forearm", "Arm", ELBOW, WRIST), ("Hand", "Forearm", WRIST, KNUCKLES),
                                   ("Thigh", "Hips", HIP, KNEE), ("Shin", "Thigh", KNEE, ANKLE), ("Foot", "Shin", ANKLE, BALL)):
        BONES[f"{_name}.{_side}"] = (_parent if _parent in ("Chest", "Hips") else f"{_parent}.{_side}", mirror(_a, _s), mirror(_b, _s))


class Low(P):
    """Flat planes. It also remembers which bone every corner follows."""
    follows = "Hips"

    def __init__(self, name, seed):
        super().__init__(name, seed); self.weights = []

    def add(self, *a, **k):
        made = super().add(*a, **k); self.weights += [self.follows] * (len(self.bm.verts) - len(self.weights)); return made

    def face(self, pts, color, away=None, vary=.045):
        """One flat plane, seen from the side that points away from `away`."""
        pts = [V(p) for p in pts]; c = sum(pts, V()) / len(pts); n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if away is not None and n.dot(c - V(away)) < 0: pts.reverse()
        uv = self.place(pts, "skin"); cx, cy = (sum(q[k] for q in uv) / len(uv) for k in (0, 1))  # A small piece of paint: calm planes.
        self.add(pts, [range(len(pts))], [[(cx + (x - cx) * .3, cy + (y - cy) * .3) for x, y in uv]], color, vary=vary)

    def quad(self, a, b, c, d, color, away):
        if self.rnd.random() < .5: self.face((a, b, c), color, away); self.face((a, c, d), color, away)
        else: self.face((a, b, d), color, away); self.face((b, c, d), color, away)

    def shell(self, rings, n, color, hem=0, flare=.16, rough=.035, turn=0.0, top=True, low=None):
        """Flat planes around rings of (y, x, z, rx, rz), from top to bottom, ending in big points of fur."""
        R_ = self.rnd; rows = []
        for y, x, z, rx, rz in rings: rows.append([V((x + math.sin(a) * rx * (1 + R_.uniform(-rough, rough)), y + R_.uniform(-.02, .02), z + math.cos(a) * rz * (1 + R_.uniform(-rough, rough)))) for a in (math.tau * (i + turn) / n for i in range(n))])
        mid = [V((x, y, z)) for y, x, z, _, _ in rings]; shades = color if isinstance(color, list) else [color] * (len(rings) - 1)
        for k in range(len(rows) - 1):
            for i in range(n): j = (i + 1) % n; self.quad(rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i], shades[k], (mid[k] + mid[k + 1]) / 2)
        if top: self.face(rows[0], shades[0], mid[0] - V((0, .1, 0)))
        if hem:
            last, c = rows[-1], mid[-1]
            for i in range(n):
                a, b = last[i], last[(i + 1) % n]; o = (a + b) / 2 - c; o.y = 0; l = hem * (1.15 if i % 2 else .75) * R_.uniform(.85, 1.15); tip = (a + b) / 2 + o * flare + V((0, -l, 0)) + (b - a) * R_.uniform(-.2, .2); ridge = (a + b) / 2 + o * .07
                self.face((a, ridge, tip), low or shades[-1], c - o); self.face((ridge, b, tip), low or shades[-1], c - o)
            self.face([c + (p - c) * .97 for p in last], DEEP, c + V((0, 1, 0)))  # Dark below.

    def tuft(self, a, b, w, color, out):
        """A loose point of fur from a to b, folded along the middle."""
        a, b, o = V(a), V(b), V(out).normalized(); s = (b - a).cross(o).normalized() * w; m = a.lerp(b, .38); ridge = m + o * w * .35
        for p, q in ((a, m + s), (m + s, b), (b, m - s), (m - s, a)): self.face((p, q, ridge), color, ridge - o)

    def moved(self, m, build):
        """Builds something around 0 and then puts it in its place."""
        self.bm.verts.ensure_lookup_table(); n = len(self.bm.verts); build(); self.bm.verts.ensure_lookup_table()
        for v in self.bm.verts[n:]: p = m @ V((v.co.x, v.co.z, -v.co.y)); v.co = (p.x, -p.z, p.y)

    def bone(self, a, b, build, front=(0, 0, 1)):
        """build() draws downwards from 0. This turns it from a to b."""
        y = (V(a) - V(b)).normalized(); x = y.cross(V(front)).normalized(); z = x.cross(y); m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = V(a); self.moved(m, build); return m

def hand(m, s):
    """Hangs down from the wrist. The back of the hand points to the outside (s)."""
    m.box((0, -.13, 0), (.15, .25, .24), SKIN, taper=.8, round=.03, kind="skin")
    for i in range(4):
        z = .088 - i * .059; l = (.15, .17, .165, .13)[i]; m.box((-s * .005, -.245 - l / 2, z), (.085, l, .055), SKIN_LIT if i % 2 else SKIN, turn=(0, 0, -s * 14), round=.014, kind="skin"); m.box((-s * .065, -.27 - l, z), (.075, .12, .053), SKIN, turn=(0, 0, -s * 52), round=.014, kind="skin")
    m.box((-s * .055, -.17, .135), (.08, .17, .075), SKIN_LIT, turn=(-32, 0, -s * 10), round=.02, kind="skin"); m.box((-s * .075, -.27, .165), (.07, .12, .066), SKIN, turn=(6, 0, -s * 12), round=.018, kind="skin")

def foot(m, s):
    """The ankle is 0, the floor is .17 below it. Five toes, just like the prints in the mud."""
    y = -.17
    low = [(-.1, -.19), (.1, -.19), (.15, .1), (.17, .27), (-.17, .27), (-.14, .1)]; high = [(-.085, .09, -.16), (.085, .09, -.16), (.11, .15, .03), (.13, .085, .26), (-.13, .085, .26), (-.1, .15, .03)]
    L, H = [V((x * 1.1, y, z)) for x, z in low], [V((x * 1.1, y + h, z)) for x, h, z in high]; c = V((0, y + .05, .04)); m.face(L, SKIN, c)
    for i in range(6): j = (i + 1) % 6; m.quad(L[i], L[j], H[j], H[i], SKIN, c)
    m.face((H[0], H[1], H[2], H[5]), SKIN_LIT, c); m.quad(H[5], H[2], H[3], H[4], SKIN_LIT, c)
    for i, (w, l, h) in enumerate(((.105, .15, .11), (.07, .135, .09), (.064, .12, .082), (.058, .1, .075), (.052, .08, .066))):
        x = (-.135, -.043, .03, .096, .156)[i] * 1.06 * s; m.box((x, y + h / 2, .27 + l / 2 - i * .012), (w, h, l + .04), SKIN_LIT if i % 2 == 0 else SKIN, round=.016, kind="skin")

def head(m):
    R_ = m.rnd
    m.shell([(.57, .0, -.20, .035, .035), (.40, 0, -.13, .185, .225), (.14, 0, -.12, .262, .33), (-.16, 0, -.16, .30, .36)], 8, [CAPE, CAPE, CAPE], hem=.12, flare=.1, turn=.5)
    rows = [[(0, .13, .25), (.1, .13, .25), (.215, .11, .14)], [(0, .05, .285), (.1, .03, .25), (.235, .03, .13)], [(0, -.04, .33), (.1, -.06, .315), (.225, -.08, .15)], [(0, -.14, .375), (.125, -.15, .335), (.21, -.18, .15)], [(0, -.205, .38), (.125, -.2, .335), (.2, -.215, .15)], [(0, -.33, .32), (.085, -.325, .29), (.155, -.30, .15)], [(0, -.35, .15), (.08, -.345, .15), (.13, -.31, .1)]]
    for s in (-1, 1):
        g = lambda p: (p[0] * s, p[1], p[2])
        for k, (A, B) in enumerate(zip(rows, rows[1:])):
            for i in range(2): m.quad(g(A[i]), g(A[i + 1]), g(B[i + 1]), g(B[i]), SKIN_LIT if k in (2, 3) and i == 0 or k == 1 and i == 1 else SKIN, (0, -.1, 0))
        # Heavy brow, and hair around the face in points.
        a, b, c, d = V((0, .085, .335)), V((s * .12, .115, .335)), V((s * .245, .07, .21)), V((s * .285, -.02, .1)); up = [V((0, .15, .32)), V((s * .11, .19, .305)), V((s * .235, .15, .175)), V((s * .275, .06, .05))]; hair = [V((0, .25, .24)), V((s * .13, .30, .2)), V((s * .235, .25, .09)), V((s * .28, .17, -.02))]; o = V((0, .012, .02))
        for i in range(3):
            p = (a, b, c, d); m.quad(p[i], p[i + 1], up[i + 1], up[i], SKIN_LIT if i == 0 else SKIN if i == 1 else LOW, (0, .1, 0)); m.quad(p[i], p[i + 1], p[i + 1] + V((0, -.012, -.1)), p[i] + V((0, -.012, -.1)), DEEP, (0, .4, .2)); m.quad(up[i], up[i + 1], hair[i + 1] + o, hair[i] + o, LOW, (0, .1, 0))
        for (x, y, z), (x2, y2, z2), w in (((.25, .1, .1), (.29, -.14, .19), .10), ((.25, -.03, .12), (.265, -.30, .215), .11), ((.225, -.15, .13), (.215, -.43, .235), .105), ((.14, -.25, .16), (.13, -.52, .26), .09)): m.tuft((s * x, y, z), (s * x2, y2, z2), w, LOW, (s, 0, .6))
        x = s * .1
        m.box((x, .055, .262), (.056, .075, .03), INK_, turn=(0, s * 14, 0), round=.012, kind="skin"); m.box((x + .012, .074, .28), (.016, .02, .01), "#fff4df", round=.003, kind="skin", glow=True)
    m.tuft((0, -.29, .29), (.015, -.47, .29), .09, LOW, (0, 0, 1))
    N = "#4a403c"; t, l, r, lo, lt, rt = V((0, .03, .33)), V((-.1, -.1, .345)), V((.1, -.1, .345)), V((0, -.13, .415)), V((-.055, -.035, .395)), V((.055, -.035, .395)); c = V((0, -.07, .25))
    for f in ((t, lt, rt), (t, l, lt), (t, r, rt), (lt, l, lo), (rt, r, lo), (lt, rt, lo)): m.face(f, N, c)
    for s in (-1, 1): m.box((s * .042, -.092, .398), (.032, .022, .014), INK_, turn=(0, s * 25, s * 20), round=.004, kind="skin")
    # A small crooked smile.
    q = [V((-.125, -.187, .342)), V((-.06, -.2, .37)), V((.0, -.204, .384)), V((.07, -.198, .37)), V((.14, -.172, .338))]
    for a, b in zip(q, q[1:]): m.face((a + V((0, .007, .003)), b + V((0, .007, .003)), b - V((0, .007, -.003)), a - V((0, .007, -.003))), "#4a211d", (0, -.2, 0))

def squatchie():
    m = Low("squatchie", 7)
    tilt = Matrix.Translation(V((0, 1.1, 0))) @ Matrix.Rotation(math.radians(LEAN), 4, "X") @ Matrix.Translation(V((0, -1.1, 0)))
    def body():
        m.follows = "Hips"
        m.shell([(1.98, 0, .0, .46, .3), (1.62, 0, .03, .50, .36), (1.14, 0, .02, .47, .36)], 8, [BODY, BODY], hem=.38, turn=.5, low=LOW)
        for a, b, w, c in (((-.02, 1.78, .375), (.0, 1.28, .43), .19, UPPER), ((.03, 1.42, .41), (.02, .86, .45), .2, UPPER), ((-.3, 1.7, .28), (-.36, 1.2, .36), .15, LOW), ((.32, 1.66, .28), (.37, 1.16, .35), .15, LOW), ((.02, 1.66, -.33), (-.03, 1.0, -.41), .24, UPPER), ((-.3, 1.55, -.26), (-.36, 1.05, -.33), .16, LOW), ((.31, 1.58, -.26), (.36, 1.1, -.33), .16, LOW)): m.tuft(a, b, w, c, (a[0], 0, a[2]))
        m.follows = "Chest"  # The big collar of fur goes up into the back of his head.
        m.shell([(2.60, 0, .02, .14, .12), (2.27, 0, -.06, .44, .35), (2.09, 0, -.02, .70, .42), (1.9, 0, 0, .83, .46)], 9, [CAPE, CAPE, CAPE], hem=.4, flare=.04, rough=.05)
    m.moved(tilt, body)
    for s in (-1, 1):
        side = "L" if s > 0 else "R"; hip, knee, ankle = (mirror(p, s) for p in (HIP, KNEE, ANKLE)); m.follows = f"Thigh.{side}"; L = (hip - knee).length
        m.bone(hip, knee, lambda: (m.shell([(.1, 0, 0, .17, .2), (-.12, 0, 0, .235, .28), (-L * .6, 0, .01, .262, .27), (-L + .03, 0, .01, .25, .25)], 6, [BODY, BODY, BODY], hem=.26, turn=.5), m.tuft((s * .2, -.15, .16), (s * .22, -L * .95, .2), .12, UPPER, (s, 0, 1))))
        m.follows = f"Shin.{side}"; L2 = (knee - ankle).length; m.bone(knee, ankle, lambda: m.shell([(.12, 0, 0, .15, .16), (0, 0, 0, .215, .22), (-L2 + .15, 0, -.01, .23, .235)], 6, [LOW, LOW], hem=.17, turn=0))
        m.follows = f"Foot.{side}"; f = Matrix.Translation(ankle) @ Matrix.Rotation(math.radians(s * 9), 4, "Y"); m.moved(f @ Matrix.Translation(V((0, -.17, 0))) @ Matrix.Scale(1.22, 4) @ Matrix.Translation(V((0, .17, 0))), lambda: foot(m, s))
        m.follows = f"Arm.{side}"; sh, el, wr = (mirror(p, s) for p in (SHOULDER, ELBOW, WRIST)); L = (sh - el).length; m.bone(sh, el, lambda: (m.shell([(.14, 0, 0, .12, .14), (-.05, 0, 0, .215, .23), (-L + .06, 0, 0, .215, .225)], 6, [UPPER, UPPER], hem=.3, flare=.25), m.tuft((s * .2, -.1, .02), (s * .245, -L * 1.25, .02), .17, CAPE, (s, 0, .1))))
        m.follows = f"Forearm.{side}"; L2 = (el - wr).length; m.bone(el, wr, lambda: (m.tuft((s * .18, -L2 * .25, 0), (s * .26, -L2 * 1.05, 0), .13, UPPER, (s, 0, 0)), m.shell([(.1, 0, 0, .14, .14), (-.02, 0, 0, .185, .19), (-L2 + .08, 0, 0, .215, .225)], 6, [BODY, BODY], hem=.2, flare=.25, turn=.5)))
        m.follows = f"Hand.{side}"; m.bone(wr + (el - wr).normalized() * .02, wr + (wr - el), lambda: m.moved(Matrix.Scale(1.3, 4), lambda: hand(m, s)))
    m.follows = "Head"; h = tilt @ Matrix.Translation(V((0, 2.36, .30))) @ Matrix.Scale(1.2, 4); m.moved(h, lambda: head(m)); return m

def stew():
    """The bowl that he lifts to his mouth. Godot shows it while he eats. It hangs in front of his left hand."""
    m = Low("stew", 8); m.follows = "Hand.L"; c = WRIST + V((-.13, -.27, .1)); up = V((-1, 0, 0))
    m.pole(c - up * .07, c + up * .09, .1, .2, "#a8703f", n=12, kind="plank"); return m


def bowl():
    """The stew on the ground, in two parts: the food disappears when he has eaten it."""
    b, f = P("bowl", 9), P("food", 10); b.pole((0, 0, 0), (0, .16, 0), .1, .2, "#a8703f", n=14, kind="plank", end="#6b4526"); f.pole((0, .15, 0), (0, .168, 0), .175, .175, "#8e2a4c", n=14, kind="skin", end="#8e2a4c")
    for x, z in ((.07, .05), (-.08, .03), (.01, -.08), (-.03, .1)): f.lump((x, .17, z), (.04, .035, .04), "#c23a5c", 0, 2, kind="skin")
    return b, f


# --- Moving ---------------------------------------------------------------

def legs(pose, feet):
    """`feet` gives the place of each ankle and the turn of each foot, on the ground."""
    turn, pivot = pose["Hips"], V(BONES["Hips"][1])
    for side, s in (("L", 1), ("R", -1)):
        ankle, pitch = feet[side]; local = turn.inverted() @ (V(ankle) - pivot - pose["move"]) + pivot
        shin = limb(pose, side, ("Thigh", "Shin"), [mirror(p, s) for p in (HIP, KNEE, ANKLE)], local, V((s * .2, 0, 1)))
        pose[f"Foot.{side}"] = (turn @ shin).inverted() @ turned(pitch)


def reach(pose, side, at, elbow=(.9, -.6, -.4)):
    """Puts a wrist somewhere, compared to his chest at rest."""
    s = 1 if side == "L" else -1
    return limb(pose, side, ("Arm", "Forearm"), [mirror(p, s) for p in (SHOULDER, ELBOW, WRIST)], V(at), V((s * elbow[0], *elbow[1:])))


def stride(t, ground, far, lift, strike, push_off, wide):
    """Both feet during two steps. Each stands still on the moving ground, and then swings."""
    feet = {}
    for side, s, at in (("L", 1, t), ("R", -1, (t + .5) % 1)):
        if at < ground:
            u = at / ground; z = far * (1 - 2 * u); up = 0.0
            pitch = strike * max(0, 1 - u / .2) + push_off * smooth(max(0, (u - .55) / .45))
        else:
            u = (at - ground) / (1 - ground); z = far * (2 * smooth(u) - 1); up = lift * math.sin(math.pi * u)
            pitch = push_off + (strike - push_off) * smooth(min(u * 1.25, 1))
        pivot = V((0, -.17, -.2 if pitch < 0 else .33))  # It rolls over its heel and then over its toes.
        feet[side] = (V((s * wide, .17 + up, z)) + pivot - turned(pitch) @ pivot, pitch)
    return feet


STANDS = {"L": (V((.31, .17, .04)), 0), "R": (V((-.31, .17, -.04)), 0)}


def idle(t):
    """Slow, heavy breathing, and a sniff to each side."""
    b = wave(t, 2); look = 24 * key(t, (0, 0), (.15, 1), (.35, 1), (.55, -1), (.8, -1), (1, 0))
    pose = {"move": V((.02 * wave(t, 1, .2), -.03 - .008 * b, 0)), "Hips": turned(2, 0, -.8 * wave(t, 1, .2))}
    pose["Chest"] = turned(2 - 1.8 * b, look * .2); pose["Head"] = turned(-3 + 1.5 * b + 2 * wave(t, 8) * key(t, (.15, 0), (.2, 1), (.3, 1), (.35, 0)), look)
    for side in "LR": arm(pose, side, 3 + 2 * b, -1, 10, 4)
    legs(pose, STANDS); return pose


def walk(t):
    """The walk from that one famous blurry film: bent knees, long steps and big loose arms."""
    on = .29; side = wave(t, 1, on)
    pose = {"move": V((.03 * side, -.1 + .018 * wave(t, 2, on), 0)), "Hips": turned(7, 8 * wave(t, 1, .5), -1.2 * side)}
    pose["Chest"] = turned(5 + wave(t, 2, .1), -15 * wave(t, 1, .5), 1.2 * side); pose["Head"] = turned(-9 - wave(t, 2, .16), 7 * wave(t, 1, .5))
    for name, away in (("L", .5), ("R", 0.0)): w = wave(t, 1, away); arm(pose, name, 2 + 33 * w, -3, 16 + 10 * wave(t, 1, away + .08), 6)
    legs(pose, stride(t, .58, .42, .12, -16, 38, .2)); return pose


def hurry(t):
    """He leaves in a hurry, with his arms high and big steps."""
    on = .2; side = wave(t, 1, on)
    pose = {"move": V((.02 * side, -.1 - .05 * wave(t, 2, on), 0)), "Hips": turned(13, 10 * wave(t, 1, .5), -1.2 * side)}
    pose["Chest"] = turned(9 + 2 * wave(t, 2, on), -20 * wave(t, 1, .5), 1.2 * side); pose["Head"] = turned(-19, 10 * wave(t, 1, .5))
    for name, away in (("L", .5), ("R", 0.0)): w = wave(t, 1, away); arm(pose, name, 8 + 48 * w, 3, 62 + 14 * w, 8)
    legs(pose, stride(t, .42, .5, .24, -12, 50, .17)); return pose


def snack(t):
    """He squats, takes the bowl, empties it in one go, licks it and puts it back."""
    low = max(key(t, (0, 0), (.13, 1), (.18, 1), (.28, 0)), key(t, (.78, 0), (.87, 1), (.91, 1), (1, 0)))
    up = key(t, (.17, 0), (.3, 1), (.76, 1), (.87, 0)); drink = max(key(t, (.3, 0), (.38, 1), (.52, 1), (.58, 0)), key(t, (.6, 0), (.64, .6), (.72, .6), (.76, 0)))
    lick = math.sin(math.tau * 12 * t) * key(t, (.6, 0), (.64, 1), (.72, 1), (.76, 0))
    pose = {"move": V((0, -.04 - .42 * low, -.16 * low)), "Hips": turned(3 + 30 * low)}
    pose["Chest"] = turned(4 + 24 * low - 7 * drink); pose["Head"] = turned(-4 - 24 * low + 10 * up * (1 - drink) - 22 * drink + 6 * lick, 5 * lick)
    busy = key(t, (0, 0), (.13, 1), (.9, 1), (1, 0))
    for side, s in (("L", 1), ("R", -1)):
        rest, down, held, sip = V((s * .93, .94, .15)), V((s * .2, 1.02, .66)), V((s * .27, 1.72, .62)), V((s * .25, 2.04, .66))
        second = reach(pose, side, rest.lerp(down.lerp(held.lerp(sip, drink), up), busy))
        tip = turned(-35 * drink) @ (turned(z=-90) if s > 0 else turned(z=90)); pose[f"Hand.{side}"] = guy.Quaternion().slerp(second.inverted() @ tip, busy)
    legs(pose, {"L": (V((.34, .17, .05)), 0), "R": (V((-.34, .17, -.07)), 10 * low)}); return pose


def startle(t):
    """Oh no, a camera!"""
    jump = key(t, (0, 0), (.12, 1), (.28, 0)); up = key(t, (0, 0), (.14, 1), (.75, .85), (1, 0)); shake = math.sin(math.tau * 9 * t) * key(t, (.25, 0), (.3, 1), (.6, 0))
    pose = {"move": V((0, -.05 + .16 * jump, -.1 * up)), "Hips": turned(-7 * up)}
    pose["Chest"] = turned(-9 * up, 2 * shake); pose["Head"] = turned(8 * up, 3 * shake)
    for side, s in (("L", 1), ("R", -1)): reach(pose, side, V((s * .93, .94, .15)).lerp(V((s * .86, 2.15, .5)), up), (1, -.5, -.3)); pose[f"Hand.{side}"] = turned(-60 * up)
    lift = .15 * jump; legs(pose, {"L": (V((.34, .17 + lift, -.04)), 12 * jump), "R": (V((-.34, .17 + lift, -.08)), 12 * jump)}); return pose


# Name, seconds and function. One round of walking is two steps: 1.45 meters for the walk and 2.4 for the hurry.
MOVES = [("idle", 5.0, idle), ("walk", 1.0, walk), ("hurry", 1.0, hurry)]
ACTIONS = [("snack", 6.0, snack), ("startle", 1.0, startle)]


def as_object(m):
    mesh = bpy.data.meshes.new(m.name); print("MODEL", m.name, sum(len(f.verts) - 2 for f in m.bm.faces), "triangles"); m.bm.to_mesh(mesh); m.bm.free(); mesh.color_attributes.active_color = mesh.color_attributes["Color"]; mesh.color_attributes.render_color_index = 0
    for n in m.materials: mesh.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
    o = bpy.data.objects.new(m.name, mesh); bpy.context.scene.collection.objects.link(o); return o


def export(objects, name, moving):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(MODELS, name + ".glb"), use_selection=True, export_yup=True, export_animations=moving, export_animation_mode="ACTIONS", export_force_sampling=True, export_vertex_color="ACTIVE", export_all_vertex_colors=True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = guy.FPS
    guy.BONES = BONES; figures = [squatchie(), stew()]; rig = guy.make_bones(); parts = []
    for m in figures:
        weights = m.weights; o = as_object(m); parts.append(o)
        for name in BONES: o.vertex_groups.new(name=name).add([i for i, b in enumerate(weights) if b == name], 1.0, "REPLACE")
        o.parent = rig; o.modifiers.new("Bones", "ARMATURE").object = rig
    for name, seconds, move in MOVES: guy.animate(rig, name, seconds, move)
    for name, seconds, move in ACTIONS: guy.animate(rig, name, seconds, move, again=False)
    export(parts + [rig], "squatchie", True); export([as_object(m) for m in bowl()], "stew_bowl", False)


if __name__ == "__main__":
    main()
