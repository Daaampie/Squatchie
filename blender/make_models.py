"""Makes the low-poly models and saves them as .blend and .glb. The store has its
own script, make_store.py.

Run from the repo root:
    blender --background --factory-startup --python blender/make_models.py
Add names, such as "-- tent car", to save only those as .glb.

Every model is built in Godot's directions: x is right, y is up and z points
towards the camera, in meters. Colors are painted on the faces, so there are no
textures. The camp things and the small things in the forest get their shapes here, but
make_nature.py paints and saves them. Materials: Paint (normal), Leaves (sways and
fades), House (fades when you are behind it), Glow (always bright) and Flame (flickers).
"""
import math
import os
import random
import sys

import bpy  # First, or Python can't find bmesh.
import bmesh
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "godot", "assets", "models")

# Letters on the signs. Without this font Blender uses its own, thinner one.
FONT = "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"

BARK = "#5e3626"
BARK_DARK = "#46291f"
WOOD = "#9a6a43"
WOOD_DARK = "#74492f"
WOOD_CUT = "#d3a066"
MOSS = "#6d8a45"
ROCK = "#7c8784"
CANVAS = "#e2c98f"
MUSTARD = "#dda32c"
BARN_RED = "#8e2f2a"
METAL = "#8d9694"
DARK = "#26292a"


def rgb(code, shade=1.0):
    """Turns "#rrggbb" into the linear color Blender and glTF store."""
    out = []
    for i in (1, 3, 5):
        c = min(int(code[i:i + 2], 16) / 255 * shade, 1.0)
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def new_material(name):
    """A material that shows the painted colors. Godot swaps it for its own."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    paint = nodes.new("ShaderNodeVertexColor")
    paint.layer_name = "Color"
    mat.node_tree.links.new(paint.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    return mat


class Model:
    def __init__(self, name, seed=1, mat="Paint"):
        self.name = name
        self.mat = mat
        self.rnd = random.Random(seed)
        self.bm = bmesh.new()
        self.paint = self.bm.loops.layers.float_color.new("Color")
        self.materials = []

    def part(self, points, faces, color, mat="Paint", vary=0.05, fix=True, glow=False):
        """Adds a piece. `color` is one color, or a function of the face middle.
        `glow` marks lit windows of a House with see-through paint."""
        mat = self.mat if mat == "Paint" else mat
        if mat not in self.materials:
            self.materials.append(mat)
        verts = [self.bm.verts.new((p[0], -p[2], p[1])) for p in points]
        made = []
        for f in faces:
            face = self.bm.faces.new([verts[i] for i in f])
            face.material_index = self.materials.index(mat)
            made.append(face)
        if fix:
            bmesh.ops.recalc_face_normals(self.bm, faces=made)
        for face in made:
            m = face.calc_center_median()
            face.normal_update()
            up = face.normal.z
            c = color(Vector((m.x, m.z, -m.y)), up) if callable(color) else color
            value = rgb(c, 1 + self.rnd.uniform(-vary, vary))
            if glow:
                value = (*value[:3], 0.0)
            for loop in face.loops:
                loop[self.paint] = value

    def box(self, at, size, color, turn=(0, 0, 0), taper=1.0, **kw):
        """`turn` is in degrees. `taper` makes the top smaller."""
        r = Euler([math.radians(a) for a in turn], "YXZ")
        pts = []
        for y in (-0.5, 0.5):
            t = taper if y > 0 else 1.0
            for x, z in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
                v = Vector((x * size[0] * t, y * size[1], z * size[2] * t))
                v.rotate(r)
                pts.append(v + Vector(at))
        self.part(pts, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
                        (2, 3, 7, 6), (3, 0, 4, 7)], color, **kw)

    def pole(self, a, b, r0, r1, color, n=7, end=None, wobble=0.0, **kw):
        """A round beam from a to b."""
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        side = axis.cross(Vector((0, 0, 1) if abs(axis.z) < 0.9 else (1, 0, 0))).normalized()
        other = axis.cross(side)
        pts = []
        for c, r in ((a, r0), (b, r1)):
            for i in range(n):
                t = math.tau * i / n
                q = r * (1 + self.rnd.uniform(-wobble, wobble))
                pts.append(c + side * math.cos(t) * q + other * math.sin(t) * q)
        self.part(pts, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
                  + [tuple(range(n)), tuple(range(n, 2 * n))],
                  color if end is None else (
                      lambda m, up: end if min((m - a).length, (m - b).length) < 0.02 else color),
                  **kw)

    def lump(self, at, size, color, rough=0.12, detail=1, flat=None, **kw):
        """A rock, bush or other rounded shape. `flat` cuts it off at that height."""
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=detail, radius=1)
        pts = []
        for v in tmp.verts:
            k = 1 + self.rnd.uniform(-rough, rough)
            p = Vector((v.co.x * size[0] * k, v.co.z * size[1] * k, v.co.y * size[2] * k)) + Vector(at)
            if flat is not None:
                p.y = max(p.y, flat)
            pts.append(p)
        faces = [[v.index for v in f.verts] for f in tmp.faces]
        tmp.free()
        self.part(pts, faces, color, **kw)

    def leaf(self, a, b, width, color, bend=0.0, **kw):
        """A thin pointed leaf, visible from both sides."""
        a, b = Vector(a), Vector(b)
        d = b - a
        side = Vector((-d.z, 0, d.x))
        side = side.normalized() if side.length > 0.001 else Vector((1, 0, 0))
        mid = a + d * 0.45 + Vector((0, bend, 0))
        self.part([a, mid + side * width, b, mid - side * width],
                  [(0, 1, 2), (0, 2, 3)], color, fix=False, **kw)

    def text(self, words, at, height, color, turn=0.0, **kw):
        """Flat letters that face +z, centered on `at`. `turn` tips them over."""
        curve = bpy.data.curves.new("text", "FONT")
        curve.body, curve.size, curve.align_x, curve.align_y = words, height * 1.5, "CENTER", "CENTER"
        curve.resolution_u = 2
        if os.path.exists(FONT):
            curve.font = bpy.data.fonts.load(FONT, check_existing=True)
        obj = bpy.data.objects.new("text", curve)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.update()
        mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        pts = [Vector(at) + Vector((v.co.x * c - v.co.y * s, v.co.x * s + v.co.y * c, 0)) for v in mesh.vertices]
        self.part(pts, [tuple(f.vertices) for f in mesh.polygons], color, fix=False, vary=0, **kw)
        bpy.data.objects.remove(obj)

    def shade(self, how):
        """Paints soft shadow. `how` says how light a spot is: 1 stays the same."""
        for face in self.bm.faces:
            for loop in face.loops:
                p = loop.vert.co
                k = how(Vector((p.x, p.z, -p.y)))
                loop[self.paint] = (*(c * k for c in loop[self.paint][:3]), loop[self.paint][3])

    def stand(self, high=0.3, dark=0.6):
        """Darker near the ground, so it stands in the grass and doesn't float."""
        self.shade(lambda p: dark + (1 - dark) * min(1, max(0, p.y / high)))

    def save(self, export=True):
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        mesh.color_attributes.active_color = mesh.color_attributes["Color"]
        mesh.color_attributes.render_color_index = 0  # The exporter takes this one.
        for m in self.materials:
            mesh.materials.append(bpy.data.materials.get(m) or new_material(m))
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        if export:
            bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, self.name + ".glb"),
                                      use_selection=True, export_yup=True, export_animations=False)
        print("MODEL", self.name, len(mesh.polygons), "faces")
        return obj


# --- Forest ---------------------------------------------------------------

def berries(name, on):
    """Berries for a bush. They are apart, so he can pick them."""
    m = Model(name)
    # Shoot from outside towards the middle, so every berry sits on a leaf.
    skin = BVHTree.FromBMesh(on.bm)
    for i in range(26):
        t, h = on.rnd.uniform(0, math.tau), on.rnd.uniform(0.3, 1.1)
        start = Vector((math.cos(t) * 3, math.sin(t) * 3, h + 0.6))
        spot = skin.ray_cast(start, Vector((0, 0, h * 0.6)) - start)[0]
        if spot:
            m.lump((spot.x, spot.z, -spot.y), (0.065, 0.065, 0.065), "#c22f3f", 0, 1, mat="Leaves")
    return m


def berry(name):
    """One big berry that jumps into his backpack."""
    m = Model(name, 51)
    m.lump((0, 0, 0), (0.1, 0.1, 0.1), "#c22f3f", 0, 1)
    for i in range(3):
        t = math.tau * i / 3
        m.leaf((0, 0.09, 0), (math.cos(t) * 0.12, 0.12, math.sin(t) * 0.12), 0.03, "#5a8a50")
    return m


def mushrooms(name):
    m = Model(name, 7)
    for x, z, h in ((0, 0, 0.26), (0.2, 0.08, 0.17), (-0.14, 0.12, 0.13)):
        m.pole((x, 0, z), (x, h, z), h * 0.2, h * 0.16, "#eadcc0", n=6)
        m.pole((x, h * 0.8, z), (x, h * 1.35, z), h * 0.62, h * 0.18, "#b8432f", n=8)
        for t in (0.4, 2.4, 4.3):
            m.box((x + math.cos(t) * h * 0.36, h * 1.15, z + math.sin(t) * h * 0.36), (h * 0.14,) * 3, "#f3e6cd")
    return m


def old_log(name):
    """A hollow, broken log with little shelf mushrooms."""
    m = Model(name, 43)
    r = m.rnd
    n = 9
    rings = ((-1.5, 0.38, 1.0), (-0.4, 0.36, 1.0), (0.7, 0.33, 1.0), (1.35, 0.3, 1.0))
    pts = []
    for k, (x, rad, _) in enumerate(rings):
        for i in range(n):
            t = math.tau * i / n
            q = rad * r.uniform(0.93, 1.07)
            jag = r.uniform(-0.28, 0.28) if k in (0, 3) else 0
            pts.append((x + jag, 0.3 + math.sin(t) * q, math.cos(t) * q))
    skin = [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(3) for i in range(n)]
    m.part(pts, skin, lambda p, up: MOSS if up > 0.8 and p.x < 0.6 else "#6b4a38", vary=0.1)
    inner = [(p[0] * 0.985, 0.3 + (p[1] - 0.3) * 0.78, p[2] * 0.78) for p in pts]
    for k, flip in ((0, 1), (3, -1)):
        rim = [pts[k * n + i] for i in range(n)] + [inner[k * n + i] for i in range(n)]
        m.part(rim, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], WOOD_CUT, fix=False, vary=0.1)
        x = -1.15 if k == 0 else 1.0
        m.part([inner[k * n + i] for i in range(n)] + [(x, 0.3, 0)], [(i, (i + 1) % n, n) for i in range(n)], "#2c1d17", fix=False)
    for x, y, s in ((-0.7, 0.42, 0.16), (-0.45, 0.3, 0.13), (-0.2, 0.45, 0.12), (0.5, 0.36, 0.15)):
        m.lump((x, y, 0.36), (s, 0.035, s * 0.8), "#d9a066", 0.08, vary=0.08)
    return m


def rock_pile(name):
    m = Model(name, 44)
    for x, z, sx, sy, sz in ((0, 0, 0.62, 0.7, 0.55), (0.62, 0.22, 0.42, 0.36, 0.38), (-0.5, 0.36, 0.34, 0.26, 0.3), (0.2, 0.62, 0.2, 0.15, 0.18)):
        m.lump((x, sy * 0.45, z), (sx, sy, sz), lambda p, up: MOSS if up > 0.8 and p.y > 0.6 else ROCK, 0.17, flat=-0.05, vary=0.1)
    return m


def mushrooms_tan(name):
    """A small crowd of thin forest mushrooms."""
    m = Model(name, 45)
    r = m.rnd
    for i in range(7):
        t, a, h = math.tau * i / 7 + r.uniform(-0.3, 0.3), r.uniform(0.08, 0.3), r.uniform(0.1, 0.24)
        x, z = math.cos(t) * a, math.sin(t) * a
        m.pole((x, -0.02, z), (x * 1.15, h, z * 1.15), 0.022, 0.018, "#e6d8b8", n=5)
        m.pole((x * 1.15, h * 0.92, z * 1.15), (x * 1.18, h + 0.07, z * 1.18), 0.085, 0.02, "#c08a4c", n=7, vary=0.1)
    return m


def flowers(name):
    """Wildflowers for the open spots."""
    m = Model(name, 46)
    r = m.rnd
    for i in range(9):
        x, z, h = r.uniform(-0.42, 0.42), r.uniform(-0.36, 0.36), r.uniform(0.2, 0.42)
        c = ("#e8dcc0", "#d9a83c", "#b98fc0")[i % 3]
        m.leaf((x, 0, z), (x + 0.02, h, z), 0.012, "#5f8a4e", mat="Leaves")
        m.leaf((x, 0, z), (x + r.uniform(-0.15, 0.15), 0.13, z + 0.1), 0.03, "#5f8a4e", bend=0.05, mat="Leaves")
        for k in range(5):
            t = math.tau * k / 5
            m.leaf((x + 0.02, h, z), (x + 0.02 + math.cos(t) * 0.085, h + 0.025, z + math.sin(t) * 0.085), 0.03, c, mat="Leaves", vary=0.06)
        m.lump((x + 0.02, h + 0.015, z), (0.022, 0.022, 0.022), "#e3b04a" if i % 3 != 1 else "#7a4c31", 0, mat="Leaves")
    return m


def reeds(name):
    """Cattails at the edge of the water."""
    m = Model(name, 47)
    r = m.rnd
    for i in range(12):
        t, a = r.uniform(0, math.tau), r.uniform(0.02, 0.3)
        o = Vector((math.cos(t) * a, 0, math.sin(t) * a))
        m.leaf(o, o + Vector((math.cos(t) * 0.22, r.uniform(0.6, 1.1), math.sin(t) * 0.22)), 0.035, "#6d8f56", mat="Leaves", vary=0.15)
    for i in range(4):
        t, h = math.tau * i / 4 + 0.5, r.uniform(0.95, 1.3)
        x, z = math.cos(t) * 0.14, math.sin(t) * 0.14
        m.pole((x, 0, z), (x * 1.3, h, z * 1.3), 0.012, 0.01, "#7d9a5e", n=4, mat="Leaves")
        m.pole((x * 1.3, h - 0.22, z * 1.3), (x * 1.3, h, z * 1.3), 0.042, 0.038, "#6b4329", n=6, mat="Leaves")
    return m


# --- Camp -----------------------------------------------------------------

def chips(m, at, right, up, count, color, big=0.05):
    """Spots where the paint came off. They lie around `at`, spread along `right`."""
    at, right, up = Vector(at), Vector(right), Vector(up)
    for _ in range(count):
        c, s = at + right * m.rnd.uniform(-1, 1), m.rnd.uniform(0.5, 1) * big
        ring = [(math.cos(math.tau * i / 6) * s * m.rnd.uniform(0.9, 1.9), math.sin(math.tau * i / 6) * s * m.rnd.uniform(0.35, 0.8)) for i in range(6)]
        r, u = right.normalized(), up.normalized()
        m.part([c + r * x + u * y for x, y in ring], [tuple(range(6))], color, fix=False, vary=0.1)


def claws(m, x, y, z, long):
    """Three deep scratches: fat in the middle and thin at both ends."""
    for i in range(3):
        cx, cy, l = x + i * long * 0.3, y - i * long * 0.05, long * (1, 1.12, 0.92)[i]
        d, w = Vector((0.33, 0.94, 0)), long * 0.045
        side = Vector((d.y, -d.x, 0))
        c = Vector((cx, cy, z))
        for k, color, off in ((1.7, "#33432f", 0), (1, "#e9dfc0", 0.002)):
            ring = [(-0.5, 0), (-0.1, 1), (0.2, 0.8), (0.5, 0), (0.15, -0.7), (-0.2, -1)]
            m.part([c + d * l * t * (1 + (k - 1) * 0.06) + side * w * q * k + Vector((0, 0, off)) for t, q in ring], [tuple(range(5, -1, -1))], color, fix=False, vary=0)


def tent(name):
    m = Model(name, 11)
    y0, w, top = 0.0, 1.45, 2.4
    back, front = -1.55, 1.15
    wall = 0.55

    def slice_(z, sag=0.0):
        return [(-w, y0, z), (-w - 0.06, y0 + wall, z), (0, top - sag, z), (w + 0.06, y0 + wall, z), (w, y0, z)]
    mid = (back + front) / 2
    a, b, c = slice_(back), slice_(mid, 0.12), slice_(front)
    pts = a + b + c
    shade = lambda p, up: CANVAS if up > 0.1 else "#cdb27a"
    m.part(pts, [(i + s, i + s + 1, i + s + 6, i + s + 5) for s in (0, 5) for i in range(4)], shade, fix=False, vary=0.04)
    m.part(a, [(0, 1, 2, 3, 4)], "#c2a66e", fix=False)
    # Front: warm light inside, with the two flaps tied open.
    f = front - 0.02
    m.part([(-0.72, y0 + 0.01, f), (0.72, y0 + 0.01, f), (0.0, top - 0.5, f)], [(0, 1, 2)],
           "#ffb44d", mat="Glow", fix=False)
    m.part([(-0.42, y0 + 0.02, f + 0.01), (0.42, y0 + 0.02, f + 0.01), (0, y0 + 1.15, f + 0.01)], [(0, 1, 2)],
           "#ffdf94", mat="Glow", fix=False)
    for s in (-1, 1):
        m.part([(s * w, y0, front), (s * (w + 0.06), y0 + wall, front), (0, top, front), (0, top - 0.45, front + 0.02), (s * 0.7, y0, front + 0.02)],
               [(0, 1, 2, 3, 4)], "#e9d4a0", fix=False)
        m.part([(s * 0.68, y0, front + 0.03), (0, top - 0.45, front + 0.03), (s * 0.62, y0 + 0.75, front + 0.34), (s * 0.95, y0, front + 0.42)],
               [(0, 1, 2), (0, 2, 3)], "#f0dcab", fix=False)
        # The edge of the flap has a mustard band.
        tip, low, out = Vector((0, top - 0.45, front + 0.035)), Vector((s * 0.95, y0, front + 0.425)), Vector((s * 0.62, y0 + 0.75, front + 0.345))
        inner = Vector((s * 0.68, y0, front + 0.035))
        m.part([tip, out, low, low.lerp(inner, 0.28), out.lerp(inner, 0.16)], [(0, 1, 4), (1, 2, 3, 4)], MUSTARD, fix=False)
        # Ropes and pegs.
        for z in (back, front):
            m.pole((s * (w + 0.06), y0 + wall, z), (s * 2.5, 0.05, z + (0.35 if z > 0 else -0.35)), 0.016, 0.016, "#d9cfb4", n=3)
            m.pole((s * 2.5, 0.2, z + (0.35 if z > 0 else -0.35)), (s * 2.46, -0.05, z + (0.35 if z > 0 else -0.35)), 0.035, 0.02, MUSTARD, n=4)
    m.pole((0, top - 0.02, back - 0.18), (0, top - 0.02, front + 0.22), 0.045, 0.045, WOOD_DARK, n=5)
    # Patches: this tent has seen a few summers.
    slope = math.degrees(math.atan2(top - y0 - wall, w + 0.06))
    for at, size, color, turn in (((0.82, 1.48, 0.35), (0.42, 0.03, 0.4), "#a8382e", (8, 0, -slope)), ((-0.95, 1.33, -0.6), (0.36, 0.03, 0.46), "#3f8078", (-6, 0, slope))):
        m.box(at, size, color, turn=turn)
        r = Euler([math.radians(a) for a in turn], "YXZ")
        for side in range(4):  # Big stitches, sewn by himself.
            for k in (-0.34, 0, 0.34):
                a, b = ((k * size[0], size[2] / 2), (0.014, 0.045)) if side < 2 else ((size[0] / 2, k * size[2]), (0.045, 0.014))
                sign = 1 if side % 2 else -1
                spot = Vector((a[0] * (sign if side > 1 else 1), 0.017, a[1] * (sign if side < 2 else 1)))
                spot.rotate(r)
                m.box(Vector(at) + spot, (b[0], 0.01, b[1]), "#f4e6c0", turn=turn, vary=0)
    # Cool shade under the ridge ends and along the hem, where it is damp.
    m.shade(lambda p: 1 if abs(p.x) > 1.6 or p.z > front + 0.1 else 0.72 + 0.28 * min(1, max(0, p.y / 0.5)))
    return m


def tent_things(name):
    """A rolled mat and his boots, by the door of the tent."""
    m = Model(name, 11)
    a, b = Vector((1.22, 0.15, 1.62)), Vector((1.84, 0.15, 1.55))
    m.pole(a, b, 0.15, 0.15, "#4d7466", n=10, end="#9dbda9")
    for t in (0.2, 0.34, 0.66, 0.8):  # Two stripes, and the straps around it.
        strap = t in (0.2, 0.8)
        half = 0.022 if strap else 0.035
        m.pole(a.lerp(b, t - half), a.lerp(b, t + half), 0.16 if strap else 0.153, 0.16 if strap else 0.153, "#6b4327" if strap else MUSTARD, n=10)
    for t in (0.2, 0.8):  # Brass buckles.
        at = a.lerp(b, t) + Vector((0.01, 0.1, 0.13))
        m.box(at, (0.06, 0.075, 0.02), "#e0b04a", turn=(-6, -38, 0), vary=0)
        m.box(at + Vector((0, 0.007, 0.008)), (0.028, 0.04, 0.02), "#6b4327", turn=(-6, -38, 0), vary=0)
    # One boot stands, and the other one has fallen over.
    def boot(at, turn, tip):
        r = Euler((0, math.radians(turn), math.radians(tip)), "ZYX")
        def spot(x, y, z):
            v = Vector((x, y, z))
            v.rotate(r)
            return v + Vector(at)
        def ring(y, w, back, front):
            return [spot(x, y, z) for x, z in ((-w, back), (w, back), (w, front * 0.6), (w * 0.55, front), (-w * 0.55, front), (-w, front * 0.6))]
        def between(low, high, color, top=None):
            n = len(low)
            m.part(low + high, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))], lambda p, up: color, vary=0.04)
            if top:
                m.part(high, [tuple(range(n))], top, fix=False)
        between(ring(0, 0.088, -0.1, 0.235), ring(0.035, 0.088, -0.1, 0.235), "#2c1d16")
        between(ring(0.035, 0.08, -0.092, 0.222), ring(0.11, 0.068, -0.088, 0.17), "#7a4a2c")
        between(ring(0.11, 0.07, -0.09, 0.085), ring(0.27, 0.078, -0.095, 0.08), "#6b3f26")
        between(ring(0.27, 0.084, -0.1, 0.086), ring(0.305, 0.084, -0.1, 0.086), "#c9ad7f")
        m.part([spot(x, 0.308, z) for x, z in ((-0.055, -0.07), (0.055, -0.07), (0.055, 0.055), (-0.055, 0.055))], [(0, 3, 2, 1)], "#2c1d16", fix=False)
        for y in (0.13, 0.18, 0.23):  # Laces.
            m.part([spot(x, h, 0.1 - 0.05 * (y - 0.13)) for x, h in ((-0.045, y), (0.045, y + 0.012), (0.045, y + 0.03), (-0.045, y + 0.018))], [(0, 1, 2, 3)], "#e6d3a5", fix=False)
    boot((-1.2, 0, 1.6), 8, 0)
    boot((-1.42, 0.085, 1.66), -28, 88)
    m.stand(0.16, 0.65)
    return m


def tent_cloth(name):
    """The tent, spread out on the ground with its poles next to it."""
    m = Model(name, 52)
    n, rows = 9, 8
    pts = []
    for j in range(rows):
        for i in range(n):
            x, z = -1.75 + 3.5 * i / (n - 1), -1.6 + 3.0 * j / (rows - 1)
            edge = i in (0, n - 1) or j in (0, rows - 1)
            pts.append((x + m.rnd.uniform(-0.1, 0.1), 0.025 if edge else m.rnd.uniform(0.04, 0.2), z + m.rnd.uniform(-0.1, 0.1)))
    faces = []
    for j in range(rows - 1):
        for i in range(n - 1):
            a = j * n + i
            faces += [(a, a + n, a + 1), (a + 1, a + n, a + n + 1)]
    m.part(pts, faces, lambda p, up: BARN_RED if 0.5 < p.x < 1.0 and 0.1 < p.z < 0.6 else "#cfb67e", fix=False, vary=0.07)
    for x, z, t in ((-0.1, 1.72, 3), (0.1, 1.84, -4)):
        a = math.radians(t)
        m.pole((x - math.cos(a) * 1.1, 0.045, z - math.sin(a) * 1.1), (x + math.cos(a) * 1.1, 0.045, z + math.sin(a) * 1.1), 0.045, 0.045, WOOD_DARK, n=5, end=WOOD_CUT)
    return m


def tent_bag(name):
    """The tent in its bag, along x, with the poles strapped on top."""
    m = Model(name, 53)
    m.pole((-0.62, 0.2, 0), (0.62, 0.2, 0), 0.215, 0.215, "#c2a66e", n=10, end="#a98d58")
    for x in (-0.34, 0.34):
        m.pole((x - 0.035, 0.2, 0), (x + 0.035, 0.2, 0), 0.23, 0.23, "#6b4327", n=10)
    for z in (-0.07, 0.07):
        m.pole((-0.85, 0.45, z), (0.85, 0.45, z), 0.042, 0.042, WOOD_DARK, n=5, end=WOOD_CUT)
    m.box((0, 0.24, 0.215), (0.24, 0.16, 0.02), BARN_RED, turn=(0, -8, 0))
    return m


def bear_box(name):
    """A steel chest on feet that no bear can open. The front is +z."""
    m = Model(name, 54)
    green, dark = "#5b7350", "#46593f"
    for x in (-0.52, 0.52):
        for z in (-0.25, 0.25):
            m.box((x, 0.07, z), (0.12, 0.16, 0.12), DARK)
    m.box((0, 0.5, 0), (1.3, 0.72, 0.72), green, vary=0.03)
    # The lid sticks out a little and slopes, so the rain runs off.
    m.box((0, 0.9, 0.01), (1.38, 0.1, 0.82), dark, turn=(0, 4, 0), vary=0.03)
    # Two doors with frames and hinges.
    for s in (-1, 1):
        m.box((s * 0.31, 0.5, 0.37), (0.57, 0.6, 0.04), "#667f59", vary=0.03)
        for y in (0.3, 0.7):
            m.box((s * 0.6, y, 0.385), (0.07, 0.11, 0.05), METAL)
    m.box((0, 0.5, 0.405), (0.09, 0.5, 0.035), METAL)
    m.box((0, 0.47, 0.44), (0.3, 0.07, 0.05), DARK, turn=(0, 0, 6))
    # A yellow plate with a bear on it, screwed on not quite straight.
    at = lambda x, y, z: (0.33 + x - y * 0.06, 0.54 + y + x * 0.06, z)
    m.box((0.33, 0.54, 0.4), (0.38, 0.36, 0.02), MUSTARD, turn=(0, 0, 3), vary=0)
    disc = lambda x, y, r, z, color: m.part([at(x + math.cos(math.tau * i / 10) * r, y + math.sin(math.tau * i / 10) * r, z) for i in range(10)], [tuple(range(10))], color, fix=False, vary=0)
    for s in (-1, 1):
        disc(s * 0.085, 0.07, 0.045, 0.413, "#46281e")
    disc(0, -0.02, 0.12, 0.415, "#46281e")
    disc(0, -0.06, 0.05, 0.418, "#d3a067")
    disc(0, -0.045, 0.02, 0.421, DARK)
    for s in (-1, 1):
        disc(s * 0.045, 0.02, 0.014, 0.421, "#f0e2bd")
    # Scratches: something with big claws really tried.
    claws(m, -0.46, 0.6, 0.394, 0.26)
    # The paint came off along the edges, and there are screws in the plate.
    bare = "#9c7a52"
    for s in (-1, 1):
        chips(m, (s * 0.31, 0.235, 0.393), (0.22, 0, 0), (0, 1, 0), 3, bare, 0.032)
        chips(m, (s * 0.63, 0.45, 0.362), (0, 0.28, 0), (1, 0, 0), 3, bare, 0.03)
        for y in (-0.15, 0.15):
            m.part([at(s * 0.16 + dx, y + dy, 0.413) for dx, dy in ((0, -0.014), (0.014, 0), (0, 0.014), (-0.014, 0))], [(0, 1, 2, 3)], "#6e5526", fix=False, vary=0)
    chips(m, (0, 0.862, 0.425), (0.62, 0, 0), (0, 1, 0), 7, bare, 0.032)
    m.stand(0.3, 0.6)
    return m


def bear_box_big(name):
    """The big box from the store: twice the room, and a drawer under the doors."""
    m = Model(name, 55)
    green, dark, light = "#5f7f6b", "#48604f", "#6d8f7a"
    for x in (-0.82, 0.82):
        for z in (-0.3, 0.3):
            m.box((x, 0.07, z), (0.15, 0.16, 0.15), DARK)
    m.box((0, 0.68, 0), (2.0, 1.08, 0.86), green, vary=0.03)
    m.box((0, 1.27, 0.01), (2.1, 0.12, 0.98), dark, turn=(0, 4, 0), vary=0.03)
    for s in (-1, 1):
        m.box((s * 0.48, 0.86, 0.445), (0.9, 0.62, 0.04), light, vary=0.03)
        m.box((s * 0.97, 0.68, 0.43), (0.06, 1.08, 0.05), dark)
        for y in (0.68, 1.04):
            m.box((s * 0.9, y, 0.465), (0.08, 0.12, 0.05), METAL)
        m.box((s * 0.45, 0.33, 0.475), (0.3, 0.06, 0.05), DARK)
    m.box((0, 0.33, 0.445), (1.86, 0.32, 0.04), light, vary=0.03)
    m.box((0, 0.86, 0.48), (0.1, 0.56, 0.035), METAL)
    m.box((0, 0.83, 0.52), (0.36, 0.08, 0.05), DARK, turn=(0, 0, 6))
    # The plate with the bear, and a stripe of mustard so it is clearly the new one.
    at = lambda x, y, z: (0.5 + x - y * 0.06, 0.88 + y + x * 0.06, z)
    m.box((0.5, 0.88, 0.475), (0.46, 0.44, 0.02), MUSTARD, turn=(0, 0, 3), vary=0)
    disc = lambda x, y, r, z, color: m.part([at(x + math.cos(math.tau * i / 10) * r, y + math.sin(math.tau * i / 10) * r, z) for i in range(10)], [tuple(range(10))], color, fix=False, vary=0)
    for s in (-1, 1):
        disc(s * 0.105, 0.085, 0.055, 0.488, "#46281e")
    disc(0, -0.02, 0.15, 0.49, "#46281e")
    disc(0, -0.07, 0.062, 0.493, "#d3a067")
    disc(0, -0.05, 0.025, 0.496, DARK)
    for s in (-1, 1):
        disc(s * 0.055, 0.03, 0.017, 0.496, "#f0e2bd")
    # A few years of bears and rain.
    claws(m, -0.78, 0.95, 0.47, 0.28)
    for s in (-1, 1):
        chips(m, (s * 0.48, 0.58, 0.468), (0.36, 0, 0), (0, 1, 0), 3, "#9c7a52", 0.034)
        chips(m, (s * 0.97, 0.6, 0.458), (0, 0.45, 0), (1, 0, 0), 3, "#9c7a52", 0.03)
    chips(m, (0, 1.225, 0.506), (0.95, 0, 0), (0, 1, 0), 8, "#9c7a52", 0.034)
    m.stand(0.35, 0.6)
    return m


def tent_deck(name):
    """The wooden deck under his tent, with a string of little lamps at the back.
    The tent stands on top, 0.22 meters high."""
    m = Model(name, 56)
    wide, back, front = 2.62, -2.05, 1.9
    n = 11
    deep = (front - back) / n
    for i in range(n):
        off = m.rnd.uniform(-0.05, 0.05)
        for x in (-2.3, 0, 2.3):  # Two nails in every beam.
            for dz in (-0.09, 0.09):
                nx, nz = x + m.rnd.uniform(-0.02, 0.02), back + (i + 0.5) * deep + dz
                m.part([(nx - 0.016, 0.2225, nz), (nx, 0.2225, nz + 0.016), (nx + 0.016, 0.2225, nz), (nx, 0.2225, nz - 0.016)], [(0, 1, 2, 3)], "#4a3222", fix=False, vary=0)
        m.box((off, 0.165, back + (i + 0.5) * deep), (wide * 2 + m.rnd.uniform(-0.08, 0.04), 0.11, deep - 0.025), m.rnd.choice(["#c08a55", "#b27f4e", "#cb9862", "#b98650"]), vary=0.06)
    for x in (-2.3, 0, 2.3):
        m.pole((x, 0.05, back - 0.05), (x, 0.05, front + 0.05), 0.085, 0.085, BARK, n=7, end=WOOD_CUT)
    # A step at the front.
    m.box((0, 0.05, front + 0.24), (1.5, 0.1, 0.36), "#b27f4e", vary=0.05)
    # Two poles with lamps in between.
    tops = [(s * (wide - 0.14), 2.55, back + 0.14) for s in (-1, 1)]
    for x, y, z in tops:
        m.pole((x, 0.1, z), (x * 0.99, y + 0.08, z), 0.06, 0.045, WOOD_DARK, n=6, end=WOOD_CUT)
    line = []
    for i in range(13):
        t = i / 12
        line.append((tops[0][0] + (tops[1][0] - tops[0][0]) * t, 2.55 - 0.5 * math.sin(math.pi * t) * (1 - 0.25 * math.sin(math.pi * t)), tops[0][2]))
    for a, b in zip(line, line[1:]):
        m.pole(a, b, 0.012, 0.012, DARK, n=3)
    for i, (x, y, z) in enumerate(line[1:-1]):
        m.pole((x, y + 0.01, z), (x, y - 0.075, z), 0.026, 0.036, "#3f6a50", n=6)
        # A round bulb that gets narrow at the top, lighter at the bottom.
        m.pole((x, y - 0.075, z), (x, y - 0.14, z), 0.036, 0.07, "#ffb649", n=7, mat="Glow")
        m.pole((x, y - 0.14, z), (x, y - 0.2, z), 0.07, 0.032, "#ffe09a", n=7, mat="Glow")
    for x, y, z in tops:  # The cord is tied to the poles.
        m.pole((x * 0.992, y - 0.03, z), (x * 0.992, y + 0.03, z), 0.064, 0.064, "#d9cfb4", n=6)
    m.shade(lambda p: 1 if p.y > 0.2 else 0.55 + 0.45 * max(0, p.y) / 0.2)
    return m


def cook_pot(name):
    """Three poles over the fire with a pot of stew on a hook."""
    m = Model(name, 55)
    top = Vector((0, 1.72, 0))
    for i in range(3):
        t = math.tau * i / 3 + math.pi / 2 + 0.35
        foot = Vector((math.cos(t) * 0.92, 0.0, math.sin(t) * 0.92))
        m.pole(foot, top + (top - foot).normalized() * 0.16, 0.035, 0.028, WOOD_DARK, n=5, end=WOOD_CUT)
    m.pole((0, 1.62, 0), (0, 1.76, 0), 0.075, 0.075, "#d9cfb4", n=7)
    m.pole((0, 1.3, 0), (0, 1.64, 0), 0.012, 0.012, DARK, n=3)
    for s in (-1, 1):
        m.pole((s * 0.27, 1.0, 0), (0, 1.31, 0), 0.013, 0.013, DARK, n=3)
    rings = [(0.66, 0.16), (0.72, 0.25), (0.88, 0.29), (1.02, 0.27)]
    n = 10
    pts = [(math.cos(math.tau * i / n) * r, y, math.sin(math.tau * i / n) * r) for y, r in rings for i in range(n)]
    m.part(pts, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)] + [tuple(range(n))], "#25282c", fix=False)
    m.pole((0, 1.01, 0), (0, 1.045, 0), 0.3, 0.3, "#43464a", n=n)
    m.pole((0, 1.04, 0), (0, 1.052, 0), 0.25, 0.25, "#4a0e1c", n=n)
    for i, (x, z, r) in enumerate(((0.1, 0.07, 1), (-0.08, 0.12, 0.9), (-0.03, -0.1, 1.1), (0.14, -0.07, 0.85), (-0.17, 0.01, 1), (0.02, 0.18, 0.9), (0.02, 0.02, 1.1), (-0.13, -0.13, 0.8), (0.07, -0.17, 0.9))):
        m.lump((x, 1.056, z), (0.054 * r, 0.05 * r, 0.054 * r), ("#c8202c", "#6b1a4a", "#e0382e")[i % 3], 0.05, 1)
    for s in (-1, 1):  # Ears for the handle, and a worn band around the pot.
        m.pole((s * 0.275, 0.97, 0), (s * 0.275, 1.05, 0), 0.03, 0.03, "#54595b", n=5)
    # Black from the fire at the bottom.
    m.shade(lambda p: 1 if math.hypot(p.x, p.z) > 0.34 or p.y < 0.6 or p.y > 1.0 else 0.55 + 0.45 * (p.y - 0.6) / 0.4)
    return m


def car(name):
    """A small, tired hatchback. Its front points to +x."""
    m = Model(name, 12)
    red, light, glass = "#b0573a", "#c4694a", "#9fbdb8"
    # Lower body with wheel gaps suggested by dark arches.
    m.box((0, 0.62, 0), (3.5, 0.5, 1.56), red, taper=0.99, vary=0.02)
    m.box((1.22, 0.93, 0), (1.05, 0.16, 1.5), light, turn=(0, 0, -4), taper=0.96, vary=0.02)
    m.box((-1.5, 0.92, 0), (0.45, 0.16, 1.48), light, taper=0.96, vary=0.02)
    # Cabin: windows below, roof on top.
    y0, y1 = 0.86, 1.42
    low, high = (-1.62, 0.78), (-1.32, 0.3)
    pts = [(low[0], y0, -0.72), (low[1], y0, -0.72), (low[1], y0, 0.72), (low[0], y0, 0.72),
           (high[0], y1, -0.6), (high[1], y1, -0.6), (high[1], y1, 0.6), (high[0], y1, 0.6)]
    m.part(pts, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], glass, vary=0.03)
    m.box(((high[0] + high[1]) / 2, y1 + 0.03, 0), (1.72, 0.08, 1.28), light, vary=0.02)
    for z in (-1, 1):
        for x0, x1 in ((low[0], high[0]), (-0.42, -0.42), (low[1], high[1])):
            m.pole((x0, y0, z * 0.725), (x1, y1, z * 0.605), 0.045, 0.045, red, n=4)
        # Doors. The driver's one came from another car.
        m.box((0.2, 0.68, z * 0.785), (1.12, 0.44, 0.03), "#6f8f86" if z > 0 else red, vary=0.02)
        m.box((0.58, 0.82, z * 0.81), (0.16, 0.035, 0.03), DARK)
        m.box((0.78, 1.0, z * 0.86), (0.1, 0.13, 0.2), DARK)
        for x in (-1.12, 1.12):
            m.pole((x, 0.44, z * 0.6), (x, 0.44, z * 0.795), 0.42, 0.42, "#3d2a24", n=10)
            m.pole((x, 0.33, z * 0.55), (x, 0.33, z * 0.83), 0.33, 0.33, DARK, n=10)
            if not (z > 0 and x < 0):  # One hubcap is long gone.
                m.pole((x, 0.33, z * 0.83), (x, 0.33, z * 0.86), 0.18, 0.15, "#b9bdb2", n=8)
    # Front: round lamps, one of them blind. Bumper held up with tape.
    for z in (-0.52, 0.52):
        m.pole((1.72, 0.7, z), (1.79, 0.7, z), 0.15, 0.15, "#f3e3b0" if z > 0 else "#6d706a", n=8)
        m.box((-1.76, 0.72, z), (0.05, 0.16, 0.26), "#d2452f")
    m.box((1.76, 0.68, 0), (0.05, 0.16, 0.6), DARK)
    m.box((1.8, 0.4, 0), (0.14, 0.15, 1.6), METAL, turn=(0, 5, 0))
    m.box((1.81, 0.42, 0.45), (0.17, 0.2, 0.1), MUSTARD, turn=(0, 5, 0))
    m.box((-1.8, 0.42, 0), (0.14, 0.15, 1.58), METAL)
    m.box((-1.88, 0.55, 0), (0.03, 0.14, 0.42), "#e8dcb8")
    # Rust and mud.
    m.box((-1.0, 0.45, 0.79), (0.0 + 0.5, 0.1, 0.02), "#6b3a26", turn=(0, 0, 4))
    m.box((1.45, 0.5, 0.79), (0.34, 0.14, 0.02), "#6b3a26", turn=(0, 0, -8))
    # Roof rack, stacked too high.
    for x in (-1.1, 0.1):
        m.box((x, 1.52, 0), (0.06, 0.06, 1.3), DARK)
    m.box((-0.75, 1.72, 0.12), (0.85, 0.34, 0.72), "#7a4c31", turn=(6, 0, 0))
    m.box((-0.75, 1.72, 0.12), (0.1, 0.36, 0.74), "#d8b071", turn=(6, 0, 0))
    m.pole((-0.1, 1.68, -0.5), (-0.1, 1.68, 0.5), 0.17, 0.17, MUSTARD, n=8, end="#b9811d")
    m.box((-0.7, 1.99, 0.05), (0.6, 0.2, 0.5), "#4d7466", turn=(-10, 0, 3))
    m.pole((-1.3, 1.62, -0.45), (0.45, 1.62, -0.42), 0.035, 0.035, WOOD_CUT, n=5)
    return m


def fire_pit(name):
    m = Model(name, 13)
    for i in range(11):
        t = math.tau * i / 11
        s = m.rnd.uniform(0.16, 0.23)
        m.lump((math.cos(t) * 0.78, s * 0.45, math.sin(t) * 0.78), (s * 1.15, s, s), "#7d8894", 0.16, flat=-0.02, vary=0.12)
    # The stones are black with soot on the side of the fire.
    m.shade(lambda p: min(1, max(0.13, 0.13 + (math.hypot(p.x, p.z) - 0.66) * 4.5)))
    m.pole((0, -0.02, 0), (0, 0.03, 0), 0.7, 0.66, "#2b2523", n=11)
    m.shade(lambda p: 0.5 if math.hypot(p.x, p.z) < 0.71 and abs(p.y - 0.03) < 0.001 else 1)
    # Ash and a few burnt ends from an earlier fire.
    m.lump((0.05, 0.02, 0.02), (0.42, 0.045, 0.38), "#5d5852", 0.2, flat=0.0)
    for a, b in (((-0.4, 0.06, 0.16), (-0.08, 0.09, 0.3)), ((0.2, 0.06, -0.3), (0.46, 0.08, -0.1))):
        m.pole(a, b, 0.045, 0.03, "#1f1a19", n=5)
    return m


def fire_logs(name):
    """The wood in a burning fire, on glowing coals."""
    m = Model(name, 13)
    for i in range(5):
        t = math.tau * i / 5 + 0.2
        a, b = Vector((math.cos(t) * 0.58, 0.07, math.sin(t) * 0.58)), Vector((math.cos(t + 2.8) * 0.12, 0.42, math.sin(t + 2.8) * 0.12))
        # Still wood on the outside, then a thin glowing edge, and charcoal in the fire.
        edge = m.rnd.uniform(0.16, 0.26)
        m.pole(a, a.lerp(b, edge), 0.088, 0.086, BARK_DARK, n=6, end=WOOD_CUT)
        m.pole(a.lerp(b, edge), a.lerp(b, edge + 0.05), 0.09, 0.088, "#ff6a1c", n=6, mat="Glow")
        m.pole(a.lerp(b, edge + 0.05), b, 0.082, 0.066, "#1f1a19", n=6, end="#1f1a19")
        # Cracks with fire inside.
        d = (b - a).normalized()
        side = d.cross(Vector((0, 1, 0))).normalized()
        up = side.cross(d)
        for k, turn in ((edge + 0.13, 0.35), (edge + 0.24, -0.5), (edge + 0.34, 0.45)):
            c = a.lerp(b, k) + (up * math.cos(turn) + side * math.sin(turn)) * 0.08
            across = (side * math.cos(turn) - up * math.sin(turn)) * 0.011
            m.part([c - d * 0.055, c + across, c + d * 0.055, c - across], [(0, 1, 2, 3)], "#ff9a3a", mat="Glow", fix=False)
    m.lump((0, 0.06, 0), (0.34, 0.07, 0.34), "#ff7a2a", 0.2, mat="Glow")
    for i in range(7):  # Coals that rolled away.
        t, far = math.tau * (i + 0.5) / 7 + m.rnd.uniform(-0.2, 0.2), m.rnd.uniform(0.36, 0.5)
        m.lump((math.cos(t) * far, 0.05, math.sin(t) * far), (0.05, 0.035, 0.045), ("#ff6a1c", "#e2451a", "#ffa040")[i % 3], 0.2, 1, mat="Glow")
    return m


def firewood(name):
    """One log. It lies along z, like the logs in the wood pile."""
    m = Model(name, 44)
    m.pole((0, 0, -0.5), (0, 0, 0.5), 0.16, 0.155, BARK, n=7, end=WOOD_CUT, vary=0.09)
    return m


def wood_rack(name):
    """The empty place where he stacks his firewood."""
    m = Model(name, 45)
    for x in (-0.95, 0.95):
        m.pole((x, 0, 0.3), (x, 0.8, 0.3), 0.05, 0.045, WOOD_DARK, n=5)
        m.pole((x, 0, -0.3), (x, 0.74, -0.3), 0.05, 0.045, WOOD_DARK, n=5)
    for z in (-0.3, 0.3):
        m.pole((-1.02, 0.04, z), (1.02, 0.04, z), 0.05, 0.05, WOOD, n=6, end=WOOD_CUT)
    # Bits of bark that stayed behind.
    for x, z, t in ((-0.3, 0.05, 20), (0.35, -0.1, -35), (0.1, 0.62, 70)):
        m.box((x, 0.015, z), (0.2, 0.03, 0.07), BARK, turn=(t, 0, 0), vary=0.12)
    return m


def cut_stump(name):
    """What stays behind of a small tree that he chopped, with chips around it."""
    m = Model(name, 46)
    m.pole((0, -0.05, 0), (0, 0.24, 0), 0.175, 0.15, BARK, n=7, end=WOOD_CUT, wobble=0.06)
    for i in range(3):
        t = math.tau * i / 3 + 0.5
        m.pole((math.cos(t) * 0.08, 0.1, math.sin(t) * 0.08), (math.cos(t) * 0.36, -0.05, math.sin(t) * 0.36), 0.08, 0.03, BARK_DARK, n=4)
    for i in range(7):
        t, away = m.rnd.uniform(0, math.tau), m.rnd.uniform(0.3, 0.62)
        m.box((math.cos(t) * away, 0.015, math.sin(t) * away), (0.11, 0.025, 0.06), WOOD_CUT, turn=(m.rnd.uniform(0, 180), 0, 0), vary=0.12)
    return m


def flames(name):
    m = Model(name, 14)
    for x, z, h, w, c in ((0, 0, 1.05, 0.3, "#ff7d1f"), (0.17, 0.1, 0.72, 0.2, "#ff9a2e"), (-0.17, 0.06, 0.8, 0.21, "#ff8a25"),
                          (0.02, 0.2, 0.62, 0.19, "#ffd45c"), (-0.04, -0.16, 0.7, 0.2, "#f2641c")):
        n = 5
        pts = [(x, 0.08, z), (x, h, z)]
        for i in range(n):
            t = math.tau * i / n
            pts.append((x + math.cos(t) * w, h * 0.32, z + math.sin(t) * w))
        m.part(pts, [f for i in range(n) for f in ((0, 2 + i, 2 + (i + 1) % n), (1, 2 + (i + 1) % n, 2 + i))], c, mat="Flame", vary=0.06)
    return m


def log_bench(name):
    m = Model(name, 15)
    m.pole((-0.95, 0.32, 0), (0.95, 0.34, 0), 0.24, 0.22, BARK, n=8, end=WOOD_CUT, wobble=0.05)
    m.box((0, 0.53, 0), (1.75, 0.05, 0.3), WOOD, turn=(0, 0, 0.6))
    for x in (-0.6, 0.6):
        m.pole((x, 0.09, -0.3), (x, 0.09, 0.3), 0.11, 0.11, BARK_DARK, n=6, end=WOOD_CUT)
    m.stand(0.3, 0.55)
    return m


def wood_pile(name):
    m = Model(name, 16)
    for row, count in enumerate((5, 4, 3)):
        for i in range(count):
            x = (i - (count - 1) / 2) * 0.33 + m.rnd.uniform(-0.02, 0.02)
            m.pole((x, 0.16 + row * 0.28, -0.5 + m.rnd.uniform(-0.06, 0.06)), (x, 0.16 + row * 0.28, 0.5 + m.rnd.uniform(-0.06, 0.06)), 0.16, 0.155, BARK, n=7, end=WOOD_CUT, vary=0.09)
    for x in (-0.95, 0.95):
        m.pole((x, 0, 0.3), (x, 0.8, 0.3), 0.05, 0.045, WOOD_DARK, n=5)
    return m


def split_log(m, at, turn):
    """A quarter of a log: two sawn sides, and the bark on its back."""
    r = Euler((0, math.radians(turn), 0))
    pts = []
    for x in (-0.21, 0.21):
        for y, z in ((0.0, 0.1), (0.0, -0.09), (0.1, -0.1), (0.15, -0.03)):
            v = Vector((x, y, z))
            v.rotate(r)
            pts.append(v + Vector(at))
    m.part(pts, [(0, 4, 7, 3), (0, 3, 2, 1), (4, 5, 6, 7)], WOOD_CUT, vary=0.1, fix=False)
    m.part(pts, [(3, 7, 6, 2), (2, 6, 5, 1)], BARK, vary=0.1, fix=False)


def chopping_block(name):
    m = Model(name, 17)
    m.pole((0, -0.02, 0), (0, 0.5, 0), 0.36, 0.33, BARK, n=9, end=WOOD_CUT)
    m.pole((0.02, 0.5, 0), (0.5, 1.1, 0.12), 0.028, 0.034, WOOD, n=5)
    m.box((0.02, 0.53, 0.0), (0.34, 0.1, 0.06), METAL, turn=(-14, 0, 48))
    m.box((-0.04, 0.6, -0.01), (0.12, 0.12, 0.09), BARN_RED, turn=(-14, 0, 48))
    for x, z, t in ((0.68, 0.4, 25), (-0.62, 0.42, -35), (-0.05, 0.78, 65)):
        split_log(m, (x, 0, z), t)
    m.stand(0.25, 0.6)
    for _ in range(16):  # Wood chips.
        t, far = m.rnd.uniform(0, math.tau), m.rnd.uniform(0.45, 0.95)
        x, z, s, a = math.cos(t) * far, math.sin(t) * far, m.rnd.uniform(0.04, 0.08), m.rnd.uniform(0, math.tau)
        m.part([(x + math.cos(a + k) * s * w, 0.02 + 0.015 * i, z + math.sin(a + k) * s * w) for i, (k, w) in enumerate(((0, 1), (1.3, 0.5), (math.pi, 1), (4.4, 0.5)))], [(3, 2, 1, 0)], WOOD_CUT, fix=False, vary=0.15)
    return m


def camp_chair(name):
    """Folding chair, facing +z."""
    m = Model(name, 18)
    for s in (-1, 1):
        m.pole((s * 0.33, 0, 0.3), (s * 0.33, 0.95, -0.33), 0.022, 0.022, METAL, n=4)
        m.pole((s * 0.33, 0, -0.3), (s * 0.33, 0.5, 0.28), 0.022, 0.022, METAL, n=4)
        for z in (0.3, -0.3):  # Rubber feet.
            m.pole((s * 0.33, 0, z), (s * 0.33, 0.06, z * 0.9), 0.034, 0.03, DARK, n=5)
        m.pole((s * 0.33, 0.93, -0.317), (s * 0.33, 0.985, -0.353), 0.03, 0.03, "#5a5650", n=5)
        m.box((s * 0.34, 0.66, 0.02), (0.07, 0.035, 0.5), WOOD)
    seat, dark = BARN_RED, "#a8443a"
    for i in range(4):
        x = -0.24 + i * 0.16
        m.box((x, 0.44, 0), (0.158, 0.03, 0.5), seat if i % 2 else "#e6d3a5", turn=(0, 6, 0))
        m.box((x, 0.76, -0.24), (0.158, 0.44, 0.03), seat if i % 2 else "#e6d3a5", turn=(0, -14, 0))
    return m


def cooler(name):
    m = Model(name, 19)
    m.box((0, 0.2, 0), (0.7, 0.36, 0.42), "#4d7f86", turn=(0, 180, 0), taper=0.93, vary=0.02)
    m.box((0, 0.26, 0), (0.715, 0.07, 0.435), "#ece3cb", vary=0.02)
    m.box((0, 0.4, 0), (0.77, 0.05, 0.49), "#c9bfa4", vary=0.02)
    m.box((0, 0.455, 0), (0.77, 0.07, 0.49), "#ece3cb", taper=0.94, vary=0.02)
    m.box((0, 0.36, 0.25), (0.1, 0.13, 0.025), "#9aa3a0")
    for s in (-1, 1):  # Something to carry it by.
        m.box((s * 0.385, 0.3, 0), (0.04, 0.035, 0.22), "#2f3a3c")
        for z in (-0.1, 0.1):
            m.box((s * 0.37, 0.3, z), (0.05, 0.06, 0.03), "#9aa3a0")
    # His lunch tin, with a handle.
    tin, r = Vector((0.14, 0.545, -0.01)), Euler((0, math.radians(20), 0))
    m.box(tin, (0.28, 0.11, 0.19), MUSTARD, turn=(20, 0, 0), taper=0.95)
    m.box(tin + Vector((0, 0.02, 0)), (0.286, 0.018, 0.196), "#a8741f", turn=(20, 0, 0))
    for at, size in (((-0.06, 0.08, 0), (0.02, 0.05, 0.03)), ((0.06, 0.08, 0), (0.02, 0.05, 0.03)), ((0, 0.108, 0), (0.14, 0.02, 0.035))):
        v = Vector(at)
        v.rotate(r)
        m.box(tin + v, size, "#6b4327", turn=(20, 0, 0))
    # An enamel mug of coffee.
    x, z = -0.2, 0.05
    m.pole((x, 0.49, z), (x, 0.62, z), 0.066, 0.074, "#c04a35", n=9)
    m.pole((x, 0.62, z), (x, 0.637, z), 0.08, 0.08, "#3a3634", n=9)
    m.pole((x, 0.63, z), (x, 0.638, z), 0.069, 0.069, "#f3ead2", n=9)
    m.pole((x, 0.63, z), (x, 0.6395, z), 0.056, 0.056, "#4a2a1a", n=9)
    for t, y, big in ((0.5, 0.51, 1.0), (1.2, 0.515, 1.3), (2.0, 0.53, 0.8), (1.55, 0.585, 0.6)):  # Chips in the enamel.
        r, out = 0.0725, Vector((math.cos(t), 0, math.sin(t)))
        side = Vector((-out.z, 0, out.x)) * 0.014 * big
        c = Vector((x, y, z)) + out * r
        m.part([c - side, c + Vector((0, 0.013 * big, 0)), c + side, c - Vector((0, 0.012 * big, 0)) + side * 0.4], [(3, 2, 1, 0)], "#f0dcb0", fix=False, vary=0)
    for at, size in (((-0.095, 0.6, 0), (0.05, 0.018, 0.025)), ((-0.118, 0.565, 0), (0.018, 0.08, 0.025)), ((-0.095, 0.53, 0), (0.05, 0.018, 0.025))):
        m.box((x + at[0], at[1], z), size, "#c04a35")
    m.stand(0.2, 0.65)
    return m


def lantern(name):
    m = Model(name, 20)
    for y in (0.06, 0.2, 0.34):
        for z in (-0.24, 0.24):
            m.box((0, y, z), (0.56, 0.1, 0.03), WOOD, vary=0.12)
        for x in (-0.27, 0.27):
            m.box((x, y, 0), (0.03, 0.1, 0.48), WOOD_DARK, vary=0.12)
        for x in (-0.24, 0.24):  # Nails.
            m.box((x, y, 0.257), (0.022, 0.022, 0.008), "#3a322e", vary=0)
    for i in range(4):  # Slats on top, with gaps between them.
        m.box((0, 0.4, -0.2025 + i * 0.135), (0.6, 0.04, 0.122), WOOD, vary=0.1)
    m.stand(0.25, 0.6)
    # An old oil lamp: a red tank, glass in a wire cage, a cap and a handle.
    m.pole((0, 0.42, 0), (0, 0.5, 0), 0.135, 0.11, BARN_RED, n=9)
    m.pole((0, 0.5, 0), (0, 0.525, 0), 0.09, 0.09, DARK, n=8)
    m.pole((0, 0.525, 0), (0, 0.62, 0), 0.07, 0.1, "#ffd980", n=8, mat="Glow")
    m.pole((0, 0.62, 0), (0, 0.72, 0), 0.1, 0.06, "#ffe3a0", n=8, mat="Glow")
    m.pole((0, 0.72, 0), (0, 0.745, 0), 0.115, 0.115, DARK, n=8)
    m.pole((0, 0.745, 0), (0, 0.82, 0), 0.085, 0.045, BARN_RED, n=8)
    for s in (-1, 1):
        m.pole((s * 0.12, 0.47, 0), (s * 0.135, 0.73, 0), 0.014, 0.014, DARK, n=4)
    ring = [(0.135, 0.73), (0.13, 0.86), (0.06, 0.95), (-0.06, 0.95), (-0.13, 0.86), (-0.135, 0.73)]
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]):
        m.pole((x0, y0, 0), (x1, y1, 0), 0.011, 0.011, DARK, n=3)
    return m


def sock_line(name):
    """Two posts with a rope and drying socks. One pair is suspiciously big."""
    m = Model(name, 21)
    m.pole((-1.6, -0.05, 0), (-1.65, 1.75, 0), 0.06, 0.05, WOOD_DARK, n=5)
    m.pole((1.6, -0.05, 0), (1.66, 1.7, 0), 0.06, 0.05, WOOD_DARK, n=5)
    pts = [(-1.65, 1.66), (-0.8, 1.52), (0, 1.47), (0.8, 1.5), (1.66, 1.62)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        m.pole((x0, y0, 0), (x1, y1, 0), 0.015, 0.015, "#d9cfb4", n=3)
    for x, y in ((-1.648, 1.66), (1.657, 1.62)):  # The rope goes around the posts.
        m.pole((x, y - 0.035, 0), (x, y + 0.035, 0), 0.066, 0.066, "#d9cfb4", n=6)
    leg = [(-0.075, 0), (0.075, 0), (0.075, -0.2), (0.1, -0.265), (0.02, -0.4), (-0.05, -0.385), (-0.085, -0.3)]
    toe = [(0.1, -0.265), (0.17, -0.3), (0.2, -0.345), (0.18, -0.395), (0.13, -0.415), (0.02, -0.4)]
    for x, s, c, tip in ((-1.15, 1.0, "#a8382e", "#e6d3a5"), (-0.85, 1.0, "#a8382e", "#e6d3a5"), (-0.2, 1.75, "#3f7260", MUSTARD),
                         (0.3, 1.75, "#3f7260", MUSTARD), (0.95, 1.0, "#e6d3a5", "#a8382e")):
        top, lean = 1.52, m.rnd.uniform(-0.06, 0.06)
        # The leg with the heel, then the toes, and a band at the top.
        for shape, color, half in ((leg, c, 0.022), (toe, tip, 0.022), ([(-0.082, 0.004), (0.082, 0.004), (0.082, -0.055), (-0.082, -0.055)], tip, 0.028),
                                   ([(-0.088, -0.3), (-0.02, -0.33), (-0.03, -0.392), (-0.052, -0.388)], tip, 0.025)):
            n = len(shape)
            pts = [(x + (px + py * lean) * s, top + py * s, z * half * s ** 0.5) for z in (-1, 1) for px, py in shape]
            m.part(pts, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], color, vary=0.04)
        m.box((x, top + 0.02, 0), (0.035, 0.09, 0.08), WOOD_CUT)
    return m


def barrier(name):
    """Marks where the rest of the map is not built yet."""
    m = Model(name, 22)
    for x in (-1.15, 1.15):
        m.pole((x, 0, -0.35), (x, 1.05, 0.02), 0.06, 0.06, WOOD_DARK, n=5)
        m.pole((x, 0, 0.35), (x, 1.05, -0.02), 0.06, 0.06, WOOD_DARK, n=5)
    for y, t in ((0.85, 1.5), (0.5, -2)):
        for i in range(6):
            m.box((-1.25 + i * 0.5, y + math.sin(math.radians(t)) * (i - 2.5) * 0.5, 0.08), (0.5, 0.2, 0.05),
                  MUSTARD if i % 2 else "#efe4c8", turn=(0, 0, t))
    return m


# --- The rest of the map ---------------------------------------------------

def window(m, x, y, z, w, h, frame, turn=0.0):
    """A lit window on a wall that faces +z."""
    m.box((x, y, z), (w, h, 0.08), frame, turn=(0, 0, turn))
    for s in (-1, 1):
        m.box((x + s * w * 0.225, y, z + 0.03), (w * 0.36, h * 0.74, 0.06), "#ffd987", turn=(0, 0, turn), glow=True, vary=0.03)


def gable(m, w, d, y0, y1, over, color, edge, x=0.0, rows=5):
    """A roof with its ridge from left to right, in uneven strips."""
    for s in (-1, 1):
        for i in range(rows):
            a, b = i / rows, (i + 1) / rows + 0.03
            za, zb = s * (d / 2 + over) * (1 - a), s * (d / 2 + over) * (1 - b)
            ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * b
            l = w / 2 + over + m.rnd.uniform(-0.07, 0.07)
            t = 0.07 + 0.02 * (rows - i)
            pts = [(x - l, ya, za), (x + l, ya, za), (x + l, yb, zb), (x - l, yb, zb)]
            pts += [(p[0], p[1] + t, p[2]) for p in pts]
            m.part(pts, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
                   color if i % 2 else edge, vary=0.06)
    m.box((x, y1 + 0.09, 0), (w + 2 * over + 0.1, 0.12, 0.2), edge)


def coffee_shop(name):
    """A small log cabin with a cup on the roof. It is not open yet."""
    m = Model(name, 32, "House")
    w, d = 5.4, 3.4
    m.box((0, 0.1, 0), (w + 0.3, 0.22, d + 0.3), ROCK, vary=0.05)
    m.box((0, 1.25, 0), (w - 0.25, 2.2, d - 0.25), "#b98d5b", vary=0.02)
    for i in range(7):
        y = 0.36 + i * 0.31
        for z in (-d / 2 + 0.1, d / 2 - 0.1):
            m.pole((-w / 2 - 0.2, y, z), (w / 2 + 0.2, y + m.rnd.uniform(-0.02, 0.02), z), 0.165, 0.16, "#c99f6b", n=7, end="#e6c793", vary=0.07)
        for x in (-w / 2 + 0.1, w / 2 - 0.1):
            m.pole((x, y + 0.12, -d / 2 - 0.2), (x, y + 0.12, d / 2 + 0.2), 0.15, 0.15, "#bb905e", n=7, end="#e6c793", vary=0.07)
    for s in (-1, 1):
        m.part([(s * (w / 2 - 0.1), 2.45, -d / 2), (s * (w / 2 - 0.1), 2.45, d / 2), (s * (w / 2 - 0.1), 3.6, 0)], [(0, 1, 2)], "#a87d4e", fix=False)
    gable(m, w, d, 2.4, 3.7, 0.5, "#6b4433", "#59382b")
    m.pole((1.7, 2.9, -0.5), (1.7, 4.3, -0.5), 0.16, 0.16, METAL, n=8)
    m.pole((1.7, 4.3, -0.5), (1.7, 4.45, -0.5), 0.26, 0.05, DARK, n=8)
    f = d / 2 + 0.08
    window(m, -1.15, 1.45, f, 1.9, 1.05, "#2f6a62")
    m.box((1.55, 1.17, f), (1.1, 1.95, 0.1), "#234f49")
    m.box((1.55, 1.15, f + 0.03), (0.92, 1.8, 0.1), "#2f7a6f")
    m.pole((1.55, 1.62, f + 0.06), (1.55, 1.62, f + 0.1), 0.24, 0.24, "#ffd987", n=10, glow=True)
    m.box((1.55, 0.14, f + 0.45), (1.3, 0.2, 0.7), WOOD, turn=(2, 0, 0))
    # Striped awning.
    for i in range(8):
        x = -2.25 + i * 0.275
        m.part([(x, 2.28, f), (x + 0.275, 2.28, f), (x + 0.275, 1.98, f + 0.75), (x, 1.98, f + 0.75), (x + 0.275, 1.84, f + 0.75), (x, 1.84, f + 0.75)],
               [(0, 1, 2, 3), (3, 2, 4, 5)], "#2f7a6f" if i % 2 else "#f2e6cb", fix=False, vary=0.02)
    # Round sign with a steaming cup.
    y, z = 3.9, 1.0
    m.pole((-1.2, 2.9, z - 0.1), (-1.2, 3.6, z - 0.1), 0.06, 0.06, WOOD_DARK, n=5)
    m.pole((-1.2, y, z - 0.06), (-1.2, y, z + 0.06), 0.82, 0.82, "#2f6a62", n=16, end="#2f6a62", vary=0)
    front = z + 0.075
    m.part([(-1.62, y - 0.02, front), (-0.9, y - 0.02, front), (-1.02, y - 0.5, front), (-1.5, y - 0.5, front)], [(0, 3, 2, 1)], "#f2e6cb", fix=False, vary=0)
    for a, b, c, e in ((-0.9, -0.08, 0.2, 0.08), (-0.76, -0.2, 0.08, 0.22), (-0.92, -0.34, 0.22, 0.08)):
        m.box((a + 0.03, y + b, front), (c, e, 0.02), "#f2e6cb", vary=0)
    for x in (-1.45, -1.25, -1.05):
        m.box((x - 0.03, y + 0.16, front), (0.055, 0.2, 0.02), "#f2e6cb", turn=(0, 0, 18), vary=0)
        m.box((x - 0.03, y + 0.34, front), (0.055, 0.2, 0.02), "#f2e6cb", turn=(0, 0, -18), vary=0)
    return m


def soon_sign(name):
    m = Model(name, 33)
    for x in (-0.75, 0.75):
        m.pole((x, -0.05, 0), (x * 1.02, 1.5, 0), 0.06, 0.05, WOOD_DARK, n=5)
    m.box((0, 1.05, 0.07), (2.0, 1.0, 0.07), "#efe0bd", turn=(0, 0, 2.5), vary=0.02)
    m.box((0, 1.05, 0.04), (2.14, 1.14, 0.07), "#2f6a62", turn=(0, 0, 2.5), vary=0.02)
    m.text("OPENING", (-0.01, 1.27, 0.12), 0.28, "#3a231a", turn=2.5)
    m.text("SOON", (0.01, 0.84, 0.12), 0.28, "#b0392c", turn=2.5)
    return m


def forest_sign(name):
    """The welcome sign along the road."""
    m = Model(name, 34)
    for x in (-1.9, 1.9):
        m.pole((x, -0.1, 0), (x * 1.01, 2.5, 0), 0.15, 0.12, BARK, n=7, end=WOOD_CUT)
        m.lump((x, 0.1, 0.05), (0.42, 0.26, 0.36), ROCK, 0.15, flat=0)
    for i, (l, y) in enumerate(((3.9, 1.98), (4.15, 1.58), (4.0, 1.18))):
        m.box((0, y, 0.1), (l, 0.385, 0.1), WOOD_DARK, turn=(0, 0, (0.8, -0.6, 0.4)[i]), vary=0.08)
    m.text("GIFFORD", (0, 1.98, 0.17), 0.27, "#f0dca8", turn=0.8)
    m.text("PINECONE", (0, 1.57, 0.17), 0.27, "#f0dca8", turn=-0.6)
    m.text("FOREST", (0, 1.17, 0.17), 0.27, "#f0dca8", turn=0.4)
    # A pinecone sits on top.
    for i, r in enumerate((0.15, 0.22, 0.23, 0.2, 0.15, 0.09)):
        y = 2.14 + i * 0.09
        m.pole((0, y, 0.1), (0, y + 0.13, 0.1), r, r * 0.6, "#8a5a38" if i % 2 else "#774a2d", n=7)
    return m


def picnic_shelter(name):
    m = Model(name, 35, "House")
    w, d = 4.2, 2.7
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            m.pole((x, -0.05, z), (x + m.rnd.uniform(-0.05, 0.05), 2.05, z), 0.1, 0.085, BARK, n=6)
            m.pole((x, 1.55, z), (x * 0.78, 2.03, z), 0.05, 0.05, BARK_DARK, n=5)
        m.pole((x, 2.04, -d / 2 - 0.4), (x, 2.04, d / 2 + 0.4), 0.08, 0.08, BARK, n=6, end=WOOD_CUT)
    gable(m, w, d, 2.05, 2.95, 0.45, "#66804a", "#546d40", rows=4)
    return m


def picnic_table(name):
    m = Model(name, 36)
    for i in range(4):
        m.box((0, 0.78, -0.33 + i * 0.22), (2.1 + m.rnd.uniform(-0.05, 0.05), 0.06, 0.2), WOOD, vary=0.12)
    for s in (-1, 1):
        m.box((0, 0.45, s * 0.8), (2.1, 0.06, 0.3), WOOD, vary=0.1)
        m.pole((s * 0.75, 0, -0.75), (s * 0.75, 0.76, 0.2), 0.05, 0.05, WOOD_DARK, n=4)
        m.pole((s * 0.75, 0, 0.75), (s * 0.75, 0.76, -0.2), 0.05, 0.05, WOOD_DARK, n=4)
        m.box((s * 0.75, 0.42, 0), (0.08, 0.08, 1.75), WOOD_DARK)
    m.pole((0.5, 0.81, 0.1), (0.5, 0.94, 0.1), 0.06, 0.07, "#e9dfc6", n=8, end="#3b2116")
    m.box((-0.4, 0.825, 0), (0.62, 0.02, 0.44), "#dfe3cf", turn=(18, 0, 0))
    m.box((-0.36, 0.84, 0.02), (0.2, 0.012, 0.03), BARN_RED, turn=(60, 0, 0))
    return m


def bridge(name):
    """The deck of the road bridge, along x: planks on beams, over the lower river."""
    m = Model(name, 42)
    r = m.rnd
    for i in range(24):
        m.box((-5.175 + i * 0.45, -0.04, 0), (0.42, 0.13, 5.5 + r.uniform(-0.12, 0.12)), ("#7f6350", "#755a49", "#8a6d58")[i * 7 % 3],
              turn=(0, r.uniform(-0.5, 0.5), 0), vary=0.07)
    for z in (-2.45, 0, 2.45):
        m.box((0, -0.28, z), (10.8, 0.36, 0.3), WOOD_DARK, vary=0.03)
    # Three frames that stand in the river, with a crossed pair of beams.
    for x in (-2.3, 0, 2.3):
        m.box((x, -0.52, 0), (0.32, 0.26, 5.6), "#5d3b28")
        for z in (-2.3, 0, 2.3):
            m.pole((x, -2.3, z * 1.09), (x, -0.5, z), 0.17, 0.15, BARK, n=7)
        for z in (-2.35, 2.35):
            m.pole((x - 0.95, -0.4, z), (x, -1.3, z * 1.04), 0.07, 0.07, WOOD_DARK, n=5)
            m.pole((x + 0.95, -0.4, z), (x, -1.3, z * 1.04), 0.07, 0.07, WOOD_DARK, n=5)
    # Stacked stones where it rests on the banks.
    for s in (-1, 1):
        # A stone sill between the planks and the road, from rail to rail.
        for i in range(6):
            m.box((s * 5.66, -0.43, -2.5 + i), (0.62, 0.94, 0.985), ("#6b706c", "#757a74", "#62686a")[i * 2 % 3], vary=0.05)
        m.box((s * 5.37, -0.1, 0), (0.1, 0.29, 5.5), DARK, vary=0.02)
        m.box((s * 4.95, -0.9, 0), (0.9, 1.3, 5.3), "#5e6b6a")
        for i in range(8):
            z = -2.75 + i * 0.786
            for y, x, size in ((-1.75, 4.4, 0.52), (-1.3, 4.55, 0.5), (-0.85, 4.7, 0.46), (-0.45, 4.85, 0.4)):
                m.lump((s * x, y, z + (0.2 if y == -0.85 else 0)), (size, 0.3, 0.44), ROCK, 0.15, vary=0.12)
    return m


def bridge_rail(name):
    """One side of the bridge, along x. The outside faces +z."""
    m = Model(name, 37)
    r = m.rnd
    for i in range(8):
        x = -5.25 + i * 1.5
        end = i in (0, 7)
        w = 0.3 if end else 0.18
        high = 1.22 if end else 1.05
        m.box((x, high / 2 - 0.2, 0), (w, high + 0.4, w), WOOD_DARK, turn=(0, 0, r.uniform(-1.5, 1.5)))
        if end:
            m.box((x, high + 0.03, 0), (0.42, 0.1, 0.42), WOOD, turn=(0, r.uniform(-4, 4), 0))
    for y, t in ((0.92, 0.3), (0.52, -0.3)):
        m.box((0, y, -0.11), (10.6, 0.16, 0.08), WOOD, turn=(0, 0, t), vary=0.03)
    m.box((0, 0.1, 0), (10.4, 0.14, 0.2), "#6a452e", vary=0.03)
    # At both ends it opens up towards the road, and goes down to the ground.
    for s in (-1, 1):
        for y, low in ((0.92, 0.62), (0.52, 0.3)):
            m.pole((s * 5.25, y, 0), (s * 6.95, low, 0.62), 0.075, 0.07, WOOD, n=5, end=WOOD_CUT)
        # Long posts, because one of them stands on the slope to the river.
        m.box((s * 6.85, -0.2, 0.6), (0.2, 2.1, 0.2), WOOD_DARK, turn=(0, s * -20, 0))
        m.box((s * 5.25, -0.7, 0), (0.28, 1.2, 0.28), WOOD_DARK)
    return m


def step_stone(name):
    """A big flat boulder that stands on the river bed. Its top is at 0."""
    m = Model(name, 38)
    pts = []
    n = 9
    for y, k in ((-0.95, 1.3), (-0.3, 1.18), (-0.06, 1.06), (0.02, 0.93)):
        for i in range(n):
            t = math.tau * i / n
            q = 0.62 * k * (1 + 0.12 * math.sin(i * 2.4) + m.rnd.uniform(-0.04, 0.04))
            pts.append((math.cos(t) * q, y, math.sin(t) * q * 0.92))
    faces = [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(3) for i in range(n)]
    m.part(pts, faces + [tuple(range(3 * n, 4 * n))],
           lambda p, up: "#939d98" if up > 0.5 else ("#4e5c5c" if p.y < -0.4 else "#75827f"), vary=0.07)
    return m


def rockslide(name):
    m = Model(name, 39)
    for x, y, z, s in ((0, 0.8, 0, 1.45), (-1.9, 0.6, 0.3, 1.15), (1.9, 0.65, 0.1, 1.25), (-0.9, 1.75, -0.3, 0.95), (1.0, 1.7, -0.4, 0.9),
                       (-3.2, 0.4, -0.1, 0.85), (3.2, 0.4, 0.3, 0.8), (-0.8, 0.35, 1.3, 0.6), (1.2, 0.3, 1.4, 0.5), (0.1, 2.3, -0.7, 0.6),
                       (-2.4, 0.2, 1.4, 0.35), (2.5, 0.2, 1.5, 0.4), (0.3, 0.15, 2.0, 0.28)):
        m.lump((x, y, z), (s, s * 0.82, s * 0.9), lambda p, up: MOSS if up > 0.86 and p.y > 1.2 else ROCK, 0.16, flat=-0.05, vary=0.1)
    m.pole((-2.2, 1.0, 0.9), (-0.5, 1.7, 1.0), 0.12, 0.05, BARK, n=5)
    return m


def fallen_tree(name):
    """A giant that fell across the trail, roots and all."""
    m = Model(name, 40)
    m.pole((-4.2, 0.75, 0.1), (3.6, 0.55, -0.1), 0.72, 0.45, BARK, n=10, end=WOOD_CUT, wobble=0.06, vary=0.09)
    m.pole((3.55, 0.55, -0.1), (5.0, 0.42, -0.16), 0.44, 0.1, BARK, n=8, wobble=0.06)
    m.lump((-1.4, 1.4, 0.1), (1.4, 0.13, 0.42), MOSS, 0.15)
    m.lump((1.3, 1.18, 0), (0.9, 0.1, 0.34), "#5c7a40", 0.15)
    m.lump((-4.4, 0.8, 0.1), (0.35, 1.0, 0.95), "#5a4030", 0.2)
    for i in range(10):
        t = math.tau * i / 10
        m.pole((-4.4, 0.85 + math.sin(t) * 0.5, math.cos(t) * 0.5), (-4.9 - m.rnd.uniform(0, 0.4), max(0.02, 0.85 + math.sin(t) * m.rnd.uniform(1.1, 1.6)), math.cos(t) * m.rnd.uniform(1.1, 1.6)), 0.14, 0.04, BARK_DARK, n=5)
    for x, y, z, l in ((0.6, 1.0, 0.2, 1.1), (1.8, 0.9, -0.2, 1.3), (2.6, 0.8, 0.2, 1.0), (3.2, 0.7, -0.1, 0.9)):
        m.pole((x, y, z), (x + 0.5, y + l, z + 0.3), 0.09, 0.03, BARK_DARK, n=5)
    # Green branches near the top of the tree.
    for i in range(16):
        x, s = 1.9 + i * 0.19, 1 if i % 2 else -1
        a = Vector((x, 0.55, -0.12))
        b = a + Vector((m.rnd.uniform(0.5, 0.8), m.rnd.uniform(-0.25, 0.7), s * m.rnd.uniform(0.75, 1.15) * (1.25 - i * 0.045)))
        m.pole(a, b, 0.05, 0.02, BARK_DARK, n=4)
        for k in (0.45, 0.7, 0.95):
            c = a.lerp(b, k)
            for t in (-0.3, 0.3):
                m.leaf(c, c + Vector((0.5, m.rnd.uniform(-0.12, 0.05), s * 0.25 + t)) * (1.3 - k * 0.4), 0.13, "#3c6b4b", bend=0.05, vary=0.15)
    return m


def brambles(name):
    """A wall of thorny blackberry canes."""
    m = Model(name, 41)
    r = m.rnd
    for i in range(9):
        s = r.uniform(0.55, 0.85)
        m.lump((-3.0 + i * 0.75, s * 0.5, r.uniform(-0.4, 0.4)), (s, s * 0.95, s * 0.9), ("#34503c", "#3e5a3f", "#4a4a38")[i % 3], 0.2, flat=0, vary=0.1)
    for i in range(24):
        x, z, t = -3.1 + i * 0.27, r.uniform(-0.6, 0.6), r.uniform(0, math.tau)
        last = Vector((x, 0.1, z))
        high, wide = r.uniform(1.2, 2.1), r.uniform(0.7, 1.2)
        for k in range(1, 6):
            f = k / 5
            p = Vector((x + math.cos(t) * wide * f, 0.1 + math.sin(math.pi * f * 0.88) * high, z + math.sin(t) * wide * f * 0.7))
            m.pole(last, p, 0.055 - 0.006 * k, 0.049 - 0.006 * k, "#80484a", n=4, vary=0.1)
            for q in (-1, 1):
                m.leaf(p, p + Vector((q * 0.27, r.uniform(-0.12, 0.1), r.uniform(-0.2, 0.2))), 0.1, ("#4f7a4a", "#5d8a50", "#8a5a48")[r.randrange(3)], bend=0.03, vary=0.12)
            thorn = last.lerp(p, 0.5)
            m.pole(thorn, thorn + Vector((r.uniform(-0.1, 0.1), 0.13, r.uniform(-0.1, 0.1))), 0.028, 0.004, "#c08a80", n=3)
            if k in (2, 4) and i % 2:
                m.lump(p + Vector((0, -0.1, 0.06)), (0.07, 0.08, 0.07), "#4b2a4f" if i % 4 == 1 else "#a03a48", 0.05)
            last = p
    return m


# --- Small sights ----------------------------------------------------------

def standing_stone(name):
    """One stone of the ring. Nobody knows who put them there."""
    m = Model(name, 49)
    r = m.rnd
    n = 7
    pts = []
    for y, k, off in ((-0.1, 1.15, 0), (0.5, 1.05, 0.02), (1.25, 0.9, 0.05), (1.75, 0.55, 0.1)):
        for i in range(n):
            t = math.tau * i / n
            q = k * r.uniform(0.9, 1.1)
            pts.append((math.cos(t) * 0.5 * q + off, y + (r.uniform(-0.12, 0.12) if y > 1.5 else 0), math.sin(t) * 0.36 * q))
    m.part(pts, [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n))],
           lambda p, up: MOSS if up > 0.45 or p.y < 0.3 and p.x < 0 else "#87918c", vary=0.1)
    # A worn mark: a big foot, or just moss?
    m.lump((0.02, 0.98, 0.33), (0.1, 0.16, 0.05), "#5f6d69", 0.05)
    for i in range(4):
        m.lump((-0.09 + i * 0.065, 1.19 + 0.02 * math.sin(i + 1), 0.31), (0.028, 0.035, 0.04), "#5f6d69", 0.05)
    for x, z, s in ((0.55, 0.3, 0.2), (-0.5, 0.35, 0.15)):
        m.lump((x, s * 0.3, z), (s, s * 0.7, s), ROCK, 0.15)
    return m


def canoe(name):
    """An old canoe on the bank, along x. It has a hole, so nobody paddles away in it."""
    m = Model(name, 50)
    half, n = 2.3, 9
    rim, keel, side = [], [], []
    for i in range(n):
        f = -1 + 2 * i / (n - 1)
        wide = 0.46 * (1 - abs(f) ** 2.6) + 0.015
        up = 0.52 + 0.2 * abs(f) ** 3
        rim.append((f * half, up, wide))
        side.append((f * half * 0.97, 0.16 + 0.12 * abs(f) ** 3, wide * 0.86))
        keel.append((f * half * 0.93, 0.02 + 0.14 * abs(f) ** 4, 0))
    red, inside = "#a8492f", "#b98a58"
    for s in (-1, 1):
        flip = lambda row: [(x, y, z * s) for x, y, z in row]
        shrink = lambda row: [(x * 0.97, y + 0.035, z * s * 0.9) for x, y, z in row]
        for rows, color in ((flip(rim) + flip(side) + flip(keel), red), (shrink(rim) + shrink(side) + shrink(keel), inside)):
            m.part(rows, [(k * n + i, k * n + i + 1, k * n + n + i + 1, k * n + n + i) for k in range(2) for i in range(n - 1)],
                   lambda p, up, c=color: "#d9c79c" if c == red and p.y > 0.3 else c, fix=False, vary=0.07)
        for a, b in zip(flip(rim), flip(rim)[1:]):
            m.pole(a, b, 0.035, 0.035, WOOD, n=4)
    for x in (-1.05, 0.95):
        m.box((x, 0.47, 0), (0.26, 0.04, 0.72), WOOD)
    m.lump((0.35, 0.24, 0.37), (0.22, 0.13, 0.05), "#2c1d17", 0.2)
    m.pole((-0.9, 0.52, -0.55), (1.15, 0.62, 0.25), 0.026, 0.026, WOOD_CUT, n=5)
    m.box((1.35, 0.63, 0.33), (0.5, 0.03, 0.17), WOOD_CUT, turn=(0, -21, 3))
    m.lump((-1.3, 0.16, 0.05), (0.5, 0.08, 0.2), MOSS, 0.15)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    # make_nature.py paints the rest: the forest, and the things at the camp.
    models = [
        berry("berry"), car("car"), flames("flames"), barrier("barrier"),
        coffee_shop("coffee_shop"), soon_sign("soon_sign"), forest_sign("forest_sign"),
        picnic_shelter("picnic_shelter"), picnic_table("picnic_table"), bridge("bridge"), bridge_rail("bridge_rail"), canoe("canoe"),
    ]
    wanted = [m.name for m in models if m.name in sys.argv]
    objects = [m.save(not wanted or m.name in wanted) for m in models]
    # Lay them out side by side, so the .blend file is easy to look through.
    for i, obj in enumerate(objects):
        obj.location = ((i % 6) * 10, (i // 6) * 8, 0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "models.blend"), compress=True)
