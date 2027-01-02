"""Makes Bass Squatch: the store on the map ("store") and the room inside ("store_inside").

Run from the repo root, after paint_store.py (needs bpy and opencv-python-headless):
    python3 blender/make_store.py store
    python3 blender/make_store.py store_inside
Every face shows a piece of the painted picture. The soft light and shadow are
calculated here and saved as a second picture, so the phone only has to show them.
Add a number for the quality of that light: 12 is a quick try, 40 is good.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 40
TEXTURES = os.path.join(HERE, "..", "godot", "assets", "textures"); ATLAS = os.path.join(TEXTURES, "store_paint.png"); MODELS = os.path.join(HERE, "..", "godot", "assets", "models")
sys.path.insert(0, HERE)
from make_models import *
import numpy as np
AW, AH = 4096, 2048
LOG, LOG_END, LOG_DARK, CREAM, PINE, INK = "#a8794a", "#dcb88a", "#6f4a31", "#f3e6c8", "#274f43", "#3a231a"
STONES = ["#8a938f", "#9a9e96", "#76807d", "#a89c86", "#8f8473", "#6d7a80"]
# Long strips: [x, y] of 1024 x 128. They are 6 meters long and repeat.
STRIPS = {"plank": [(0, i * 128) for i in range(4)], "log": [(1024, i * 128) for i in range(4)] + [(0, 1152), (1024, 1152)], "shingle": [(0, 1024), (1024, 1024)]}
T = lambda i, y: (i * 256, y, 256, 256)
TILES = {"stone": [T(i, 512) for i in range(8)], "clean": [T(i, 512) for i in (0, 1, 2, 3, 4, 6)], "end": [T(0, 768)], "plaid": [T(1, 768)], "cloth": [T(2, 768)], "leather": [T(3, 768)], "painted": [T(4, 768)], "fur": [T(5, 768)], "skin": [T(6, 768)], "leaves": [T(7, 768)],
         "mural": [(2048, 0, 1024, 320)], "tank": [(2048, 320, 1024, 448)], "rug": [(2048, 768, 512, 512)], "name": [(2560, 768, 1024, 224)], "away": [(2560, 992, 512, 96)], "buy": [(3072, 992, 512, 128)], "deck": [(3584, 768, 256, 96)], "packs": [(3840, 768, 256, 96)], "box": [(3584, 864, 256, 96)], "rods": [(3840, 864, 256, 96)],
         "trophy": [(3584, 960, 256, 256)], "mat": [(3840, 960, 256, 256)], "card": [(2560, 1120, 256, 512)], "quilt": [(2816, 1120, 256, 256)], "blurry": [(3584, 1216, 256, 192)], "cast": [(3840, 1216, 256, 192)], "fishpic": [(3072, 1376, 256, 192)]}
# The coffee shop: made by paint_coffee.py and make_coffee_shop.py.
TILES |= {"cup": [(3072, 0, 512, 512)], "carpaint": [(3072, 512, 512, 256)], "carglass": [(3840, 544, 256, 128)], "bedroll": [(3840, 672, 96, 96)], "plate": [(3936, 672, 160, 80)], "honk": [(2048, 1984, 256, 64)], "cafe": [(3584, 0, 512, 288)], "menu": [(3584, 288, 256, 384)], "sack": [(3840, 288, 256, 256)], "bigmug": [(0, 1792, 256, 256)], "pie": [(256, 1792, 256, 256)], "bigsip": [(512, 1792, 768, 176)],
          "braids": [(1280, 1792, 512, 256)], "woods": [(1792, 1792, 256, 256)], "river": [(2048, 1792, 256, 192)], "pastry": [(2304, 1792, 384, 256)], "enamel": [(2688, 1792, 128, 128)], "stovefire": [(2688, 1920, 128, 128)], "gingham": [(2816, 1792, 256, 256)], "fresh": [(3072, 1792, 384, 256)], "picnic": [(3456, 1792, 384, 256)], "trailmap": [(3840, 1792, 256, 256)]}
for i in range(8): TILES["label%d" % i] = [(3072 + i % 4 * 128, 1120 + i // 4 * 128, 128, 128)]
PICTURES = {"mural", "tank", "rug", "name", "away", "buy", "deck", "packs", "box", "rods", "trophy", "mat", "card", "quilt", "blurry", "cast", "fishpic", "cup", "carglass", "bedroll", "plate", "honk", "cafe", "menu", "sack", "bigmug", "pie", "bigsip", "braids", "woods", "river", "pastry", "enamel", "stovefire", "fresh", "picnic", "trailmap"} | {"label%d" % i for i in range(8)}
AS_PAINTED = (0.5, 0.5, 0.5, 1.0)
KIND = {LOG: "log", LOG_DARK: "log", LOG_END: "end", WOOD: "plank", WOOD_DARK: "plank", WOOD_CUT: "plank", "#c08a55": "plank", BARK: "log", BARN_RED: "plank", "#7a2723": "plank", "#3f7a5c": "shingle", "#34684e": "shingle", "#4a8566": "shingle", MOSS: "leaves"}


class P(Model):
    def __init__(self, *a, **k):
        super().__init__(*a, **k); self.uvs = self.bm.loops.layers.uv.new("UVMap"); self.soft = []

    def add(self, points, faces, uvs, color, mat="Paint", vary=0.05, smooth=False, fix=False, tint=None):
        """Faces with their place in the atlas, in pixels."""
        if mat not in self.materials: self.materials.append(mat)
        verts = [self.bm.verts.new((p[0], -p[2], p[1])) for p in points]; made = []
        for f, uv in zip(faces, uvs):
            try: face = self.bm.faces.new([verts[i] for i in f])
            except ValueError: continue
            face.material_index = self.materials.index(mat); face.smooth = smooth; made.append(face)
            k = self.rnd.uniform(1 - vary, 1 + vary); c = tint or rgb(color, 1)
            for loop, q in zip(face.loops, uv):
                loop[self.uvs].uv = (q[0] / AW, 1 - q[1] / AH); loop[self.paint] = (c[0] * k, c[1] * k, c[2] * k, 1)
        if fix: bmesh.ops.recalc_face_normals(self.bm, faces=made)
        return made

    def place(self, pts, kind, edge=False):
        """Where a flat face lies in the atlas: wood grain follows its longest side, and light edges are on top."""
        pts = [Vector(p) for p in pts]; n = Vector((0, 0, 0))
        for i in range(len(pts)): n += pts[i].cross(pts[(i + 1) % len(pts)])
        n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1)); strip = kind in STRIPS
        up = Vector((0, 0, -1)) if abs(n.y) > 0.75 else Vector((0, 1, 0)); right = up.cross(n).normalized()
        if n.y < -0.75: right = -right
        if strip and kind != "shingle":
            e = max(((pts[(i + 1) % len(pts)] - pts[i]) for i in range(len(pts))), key=lambda v: v.length).normalized(); right = e if e.dot(right) >= 0 else -e
        top = n.cross(right); top = top if top.dot(up) >= 0 else -top
        us, vs = [p.dot(right) for p in pts], [-p.dot(top) for p in pts]; u0, v0 = min(us), min(vs); L, H = max(us) - u0 + 1e-6, max(vs) - v0 + 1e-6
        if strip:
            x, y = self.rnd.choice(STRIPS[kind]); long = min(1018, L / 6 * 1024); sx = x + 3 + self.rnd.uniform(0, 1018 - long); hi = min(1, max(H / 0.24, 0.12)); m = 2
            if edge: return [(sx + (u - u0) / L * long, y + 3 + (v - v0) / H * 3) for u, v in zip(us, vs)]
            return [(sx + (u - u0) / L * long, y + m + (v - v0) / H * (128 - 2 * m) * hi) for u, v in zip(us, vs)]
        x, y, w, h = self.rnd.choice(TILES[kind]); m = 2
        if edge: return [(x + w * 0.3 + (u - u0) / L * w * 0.3, y + 3 + (v - v0) / H * 4) for u, v in zip(us, vs)]
        fu, fv = (1, 1) if kind in PICTURES else (min(1, max(0.25, L / 0.5)), min(1, max(0.25, H / 0.5)))
        ox = 0 if fu == 1 else self.rnd.uniform(0, 1 - fu); flip = kind not in PICTURES and self.rnd.random() < 0.5
        return [(x + m + (ox + fu * ((u0 + L - u) if flip else (u - u0)) / L) * (w - 2 * m), y + m + fv * (v - v0) / H * (h - 2 * m)) for u, v in zip(us, vs)]

    def kind(self, color, kind): return kind or (KIND.get(color) if isinstance(color, str) else None) or "painted"

    def part(self, points, faces, color, mat="Paint", vary=0.05, fix=True, glow=False, kind=None, smooth=False, **kw):
        k = self.kind(color, kind); c = color if isinstance(color, str) else "#888888"
        self.add(points, faces, [self.place([points[i] for i in f], k) for f in faces], c, "Glow" if glow or mat == "Glow" else "Paint", vary, smooth, fix, AS_PAINTED if k in PICTURES else None)

    def box(self, at, size, color, turn=(0, 0, 0), taper=1.0, kind=None, front=None, round=None, rough=0.0, mat="Paint", vary=0.06, glow=False, smooth=False, **kw):
        """A box with worn, rounded edges. `front` puts a picture on the side that faces us."""
        k = self.kind(color, kind); r = Euler([math.radians(a) for a in turn], "YXZ"); b = round or min(0.028, 0.2 * min(size)); mat = "Glow" if glow or mat == "Glow" else "Paint"
        half = [s / 2 for s in size]; idx, pts = {}, []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    j = [self.rnd.uniform(-rough, rough) for _ in range(3)]
                    for ax in range(3):
                        v = [s * (h - (0 if i == ax else b)) + q for i, (s, h, q) in enumerate(zip((sx, sy, sz), half, j))]; t = 1 - (1 - taper) * (v[1] / size[1] + 0.5)
                        v = Vector((v[0] * t, v[1], v[2] * t)); v.rotate(r); idx[(sx, sy, sz, ax)] = len(pts); pts.append(v + Vector(at))
        c = Vector(at); F, E = [], []
        for ax in range(3):
            a, e = [i for i in range(3) if i != ax]
            for s in (-1, 1):
                def key(p, q): w = [0, 0, 0]; w[ax], w[a], w[e] = s, p, q; return (*w, ax)
                F.append([idx[key(-1, -1)], idx[key(1, -1)], idx[key(1, 1)], idx[key(-1, 1)]])
                for s2 in (-1, 1):
                    if ax < a or True:
                        w1, w2 = [0, 0, 0], [0, 0, 0]; w1[ax] = w2[ax] = s
                        if ax < a: w1[a] = w2[a] = s2; w1[e], w2[e] = -1, 1; E.append([idx[(*w1, ax)], idx[(*w2, ax)], idx[(*w2, a)], idx[(*w1, a)]])
                        if ax < e: w1, w2 = [0, 0, 0], [0, 0, 0]; w1[ax] = w2[ax] = s; w1[e] = w2[e] = s2; w1[a], w2[a] = -1, 1; E.append([idx[(*w1, ax)], idx[(*w2, ax)], idx[(*w2, e)], idx[(*w1, e)]])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): E.append([idx[(sx, sy, sz, i)] for i in range(3)])
        def out(f):
            q = [pts[i] for i in f]; n = (q[1] - q[0]).cross(q[2] - q[0]); return f if n.dot(sum(q, Vector()) / len(q) - c) > 0 else f[::-1]
        F, E = [out(f) for f in F], [out(f) for f in E]; col = self.rnd.uniform(1 - vary, 1 + vary); tint = tuple(x * col for x in rgb(color)[:3]) + (1,)
        for i, f in enumerate(F):
            if front and i == 5: self.add([pts[j] for j in f], [range(4)], [self.place([pts[j] for j in f], front)], color, mat, 0, tint=AS_PAINTED)
            else: self.add([pts[j] for j in f], [range(4)], [self.place([pts[j] for j in f], k)], color, mat, 0.02, tint=tint)
        for f in E: self.add([pts[j] for j in f], [range(len(f))], [self.place([pts[j] for j in f], k, k != "skin")], color, mat, 0.02, tint=tint)

    def pole(self, a, b, r0, r1, color, n=7, end=None, wobble=0.0, kind=None, label=None, mat="Paint", vary=0.05, glow=False, rough=0.0, **kw):
        a, b = Vector(a), Vector(b); L = (b - a).length; axis = (b - a).normalized(); k = label or self.kind(color, kind); mat = "Glow" if glow or mat == "Glow" else "Paint"
        n = max(n, 14 if max(r0, r1) > 0.1 else 8 if max(r0, r1) > 0.03 else 5)
        side = axis.cross(Vector((0, 0, 1) if abs(axis.z) < 0.9 else (1, 0, 0))).normalized(); other = axis.cross(side); col = self.rnd.uniform(1 - vary, 1 + vary); tint = AS_PAINTED if k in PICTURES else tuple(x * col for x in rgb(color)[:3]) + (1,)
        strip = k in STRIPS; u0 = self.rnd.random() if strip else 0; cuts = {0.0, 1.0}
        if strip:
            t = (1 - u0) * 6 / L
            while t < 1: cuts.add(t); t += 6 / L
        if rough: cuts |= {i / max(2, int(L / 1.1)) for i in range(max(2, int(L / 1.1)))}
        cuts = sorted(cuts); X = self.rnd.choice(STRIPS[k] if strip else TILES[k]); phase = self.rnd.random(); rings = []
        for t in cuts:
            c, r = a.lerp(b, t), (r0 + (r1 - r0) * t) * (1 + self.rnd.uniform(-rough, rough)); c = c + (side * self.rnd.uniform(-1, 1) + other * self.rnd.uniform(-1, 1)) * rough * r * (0 < t < 1)
            rings.append([c + side * math.cos(math.tau * i / n) * r + other * math.sin(math.tau * i / n) * r for i in range(n)])
        for (t0, A), (t1, B) in zip(zip(cuts, rings), list(zip(cuts, rings))[1:]):
            pts = A + B; faces, uvs = [], []
            for i in range(n):
                j = (i + 1) % n; faces.append((i, j, n + j, n + i)); v0, v1 = i / n, (i + 1) / n
                if strip:
                    m = (u0 + (t0 + t1) / 2 * L / 6) // 1; x0, x1 = [X[0] + min(1023, max(1, (u0 + t * L / 6 - m) * 1024)) for t in (t0, t1)]; y0, y1 = X[1] + 2 + v0 * 124, X[1] + 2 + v1 * 124
                    uvs.append([(x0, y0), (x0, y1), (x1, y1), (x1, y0)])
                else:
                    f = lambda v: abs(((v * 2 + (0.5 if label else phase)) % 2) - 1) if not label else v
                    x0, x1 = X[0] + 2 + f(v0) * (X[2] - 4), X[0] + 2 + f(v1) * (X[2] - 4)
                    if label: q0, q1 = (v0 * 2) % 1, (v0 * 2) % 1 + 2 / n; x0, x1 = X[0] + 2 + q0 * 124, X[0] + 2 + min(1, q1) * 124
                    ya, yb = X[1] + X[3] - 2, X[1] + 2; ya, yb = ya + (yb - ya) * t0, ya + (yb - ya) * t1; uvs.append([(x0, ya), (x1, ya), (x1, yb), (x0, yb)])
            self.add(pts, faces, uvs, color, mat, 0, smooth=True, fix=False, tint=tint)
        for c, ring, s in ((a, rings[0], -1), (b, rings[-1], 1)):
            if min(r0, r1) < 0.012: continue
            kk, cc = ("end", end or LOG_END) if (k == "log" or k == "end" or (strip and end)) else ("painted" if label else k if not strip else "painted", end or color); x, y, w, h = TILES[kk][0]; order = range(n) if s > 0 else range(n - 1, -1, -1)
            self.add([ring[i] for i in order], [range(n)], [[(x + w / 2 + w * 0.47 * math.cos(math.tau * i / n), y + h / 2 + h * 0.47 * math.sin(math.tau * i / n)) for i in order]], cc, mat, 0.04)

    def lump(self, at, size, color, rough=0.12, detail=1, flat=None, kind=None, mat="Paint", vary=0.05, glow=False, smooth=None, **kw):
        tmp = bmesh.new(); big = max(size) > 0.12; detail = max(detail, 3 if big and rough <= 0.06 else 2 if big else 1); bmesh.ops.create_icosphere(tmp, subdivisions=detail, radius=1); k = kind or (KIND.get(color) if isinstance(color, str) else None) or "skin"; k = "skin" if k in STRIPS and not kind else k
        mat = "Glow" if glow or mat == "Glow" else "Paint"; x, y, w, h = self.rnd.choice(TILES[k]) if k in TILES else (*self.rnd.choice(STRIPS[k]), 1024, 128); w, h = min(w, 256), h; pts, dirs, faces, uvs, cols = [], [], [], [], []
        for v in tmp.verts:
            q = 1 + self.rnd.uniform(-rough, rough); p = Vector((v.co.x * size[0] * q, v.co.z * size[1] * q, v.co.y * size[2] * q)) + Vector(at)
            if flat is not None: p.y = max(p.y, flat)
            pts.append(p); dirs.append(Vector((v.co.x, v.co.z, v.co.y)))
        for f in tmp.faces:
            ids = [v.index for v in f.verts][::-1]; m = sum((dirs[i] for i in ids), Vector()) / 3; base = math.atan2(m.x, m.z); uv = []
            for i in ids:
                d = dirs[i]; a = math.atan2(d.x, d.z) if abs(d.y) < 0.99 else base; a = base + ((a - base + math.pi) % math.tau - math.pi); q = abs(((a / math.pi * 1.5) % 2) - 1) if False else min(1, abs(a) / math.pi)
                uv.append((x + 4 + q * (w - 8), y + 4 + (0.5 - math.asin(max(-1, min(1, d.y))) / math.pi) * (h - 8)))
            c = color(sum((pts[i] for i in ids), Vector()) / 3, m.y) if callable(color) else color; faces.append(ids); uvs.append(uv); cols.append(c)
        tmp.free(); smooth = rough <= 0.06 if smooth is None else smooth
        for c in set(cols): sel = [i for i, q in enumerate(cols) if q == c]; self.add(pts, [faces[i] for i in sel], [uvs[i] for i in sel], c, mat, 0.0 if smooth else vary, smooth)

    def leaf(self, a, b, width, color, bend=0.0, **kw): kw.pop("mat", 0); super().leaf(a, b, width, color, bend, kind="leaves", **kw)
    def text(self, *a, **k): pass

    def pic(self, at, size, name, tilt=0.0, face="z", mat="Paint", bright=0.5):
        """A painted picture that faces us (z), lies on the floor (y) or faces left or right (x, -x)."""
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); pts = []
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            a, b = x * size[0] / 2, y * size[1] / 2; a, b = a * c - b * s, a * s + b * c
            pts.append(Vector(at) + Vector({"z": (a, b, 0), "y": (a, 0, -b), "x": (0, b, -a), "-x": (0, b, a)}[face]))
        x, y, w, h = TILES[name][0]; self.add(pts, [range(4)], [[(x + 2, y + h - 2), (x + w - 2, y + h - 2), (x + w - 2, y + 2), (x + 2, y + 2)]], "#888888", mat, 0, tint=(bright,) * 3 + (1,))

    def finish(self, lit):
        mesh = bpy.data.meshes.new(self.name); loose = [v for v in self.bm.verts if not v.link_faces]; bmesh.ops.delete(self.bm, geom=loose, context="VERTS"); self.bm.to_mesh(mesh); self.bm.free()
        img = bpy.data.images.load(ATLAS)
        for name in self.materials:
            mat = bpy.data.materials.new(name); mat.use_nodes = True; t = mat.node_tree; N = t.nodes; N.clear(); o = N.new("ShaderNodeOutputMaterial"); tex = N.new("ShaderNodeTexImage"); tex.image = img; uvn = N.new("ShaderNodeUVMap"); uvn.uv_map = "UVMap"; t.links.new(uvn.outputs[0], tex.inputs[0])
            vc = N.new("ShaderNodeVertexColor"); vc.layer_name = "Color"; mul = N.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"; t.links.new(tex.outputs[0], mul.inputs[0]); t.links.new(vc.outputs[0], mul.inputs[1]); two = N.new("ShaderNodeVectorMath"); two.operation = "SCALE"; two.inputs["Scale"].default_value = 2; t.links.new(mul.outputs[0], two.inputs[0])
            sh = N.new("ShaderNodeEmission" if name == "Glow" else "ShaderNodeBsdfDiffuse"); t.links.new(two.outputs[0], sh.inputs["Color"])
            if name == "Glow": sh.inputs["Strength"].default_value = 2.2
            t.links.new(sh.outputs[0], o.inputs[0]); mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh); S = bpy.context.scene; S.collection.objects.link(obj); bpy.context.view_layer.objects.active = obj; obj.select_set(True)
        uv2 = mesh.uv_layers.new(name="Light"); mesh.uv_layers.active = uv2
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0012, area_weight=0.0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
        SIZE = lit.get("size", 2048); light = bpy.data.images.new("light", SIZE, SIZE, float_buffer=True, alpha=True); light.colorspace_settings.name = "Non-Color"
        for mat in mesh.materials: n = mat.node_tree.nodes.new("ShaderNodeTexImage"); n.image = light; mat.node_tree.nodes.active = n
        S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SAMPLES; S.cycles.max_bounces = 3; S.cycles.diffuse_bounces = 3; S.render.bake.margin = 4; S.cycles.sample_clamp_indirect = 3; S.render.threads_mode = "AUTO"
        w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value, bg.inputs[1].default_value = lit["sky"]; w.light_settings.distance = 1.6
        for at, color, power, size in lit.get("lamps", []):
            l = bpy.data.lights.new("l", "POINT"); l.color = rgb(color)[:3]; l.energy = power; l.shadow_soft_size = size; q = bpy.data.objects.new("l", l); q.location = (at[0], -at[2], at[1]); S.collection.objects.link(q)
        for at, aim, color, power, size in lit.get("areas", []):
            l = bpy.data.lights.new("a", "AREA"); l.color = rgb(color)[:3]; l.energy = power; l.size = size; q = bpy.data.objects.new("a", l); A, B = [Vector((p[0], -p[2], p[1])) for p in (at, aim)]; q.location = A; q.rotation_euler = (B - A).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(q)
        if lit.get("ao"): bpy.ops.object.bake(type="AO")
        else: bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"})
        px = np.array(light.pixels[:], np.float32).reshape(SIZE, SIZE, 4)[::-1, :, :3]; import cv2
        px = cv2.GaussianBlur(cv2.medianBlur(px, 3), (0, 0), 0.7); px = np.clip(px if lit.get("ao") else px / 2, 0, 1); s = np.where(px <= 0.0031308, px * 12.92, 1.055 * px ** (1 / 2.4) - 0.055); cv2.imwrite(os.path.join(TEXTURES, self.name + "_light.png"), (s[..., ::-1] * 255 + 0.5).astype(np.uint8))
        for mat in mesh.materials: mat.node_tree.nodes.clear()
        mesh.color_attributes.active_color = mesh.color_attributes["Color"]; mesh.color_attributes.render_color_index = 0; mesh.uv_layers.active = mesh.uv_layers[0]
        bpy.ops.export_scene.gltf(filepath=os.path.join(MODELS, self.name + ".glb"), use_selection=True, export_yup=True, export_animations=False, export_vertex_color="ACTIVE", export_all_vertex_colors=True); print("MODEL", self.name, len(mesh.polygons), "faces")


def stones(m, x0, x1, y0, y1, z, size=0.42, deep=0.12, skip=None, kind="clean"):
    """Loose rounded stones on a wall that faces us."""
    y = y0
    while y < y1 - 0.05:
        h = min(size * m.rnd.uniform(0.7, 1.05), y1 - y); h = y1 - y if y1 - y - h < size * 0.35 else h; x = x0
        while x < x1 - 0.02:
            w = min(size * m.rnd.uniform(0.85, 1.8), x1 - x); w = x1 - x if x1 - x - w < size * 0.5 else w
            if not (skip and skip(x + w / 2, y + h / 2)):
                m.box((x + w / 2, y + h / 2, z + m.rnd.uniform(-0.01, 0.06)), (w - 0.03, h - 0.03, deep * 2), m.rnd.choice(STONES), turn=(m.rnd.uniform(-3, 3), m.rnd.uniform(-3, 3), m.rnd.uniform(-2, 2)), vary=0.08, kind="stone" if kind == "stone" else "clean", round=0.045, rough=0.016)
            x += w
        y += h

def shingle_roof(m, x0, x1, at, colors, edge, back=False, rows=9):
    """Rows of shingles. `at` gives the height and depth from the edge (0) to the ridge (1)."""
    U = m.rnd.uniform
    for i in range(rows):
        (ya, za), (yb, zb) = at(i / rows), at((i + 1) / rows + .02); pts = []
        for y, zz, e in ((ya, za, .07), (yb, zb, .02)): pts += [(x0 + U(-.04, .04), y + e, zz), (x1 + U(-.04, .04), y + e, zz)]
        q = [pts[0], pts[1], pts[3], pts[2]]; L = x1 - x0; cuts = max(1, math.ceil(L / 5.5))
        for c in range(cuts):
            lerp = lambda a, b, t: tuple(p + (r - p) * t for p, r in zip(a, b)); t0, t1 = c / cuts, (c + 1) / cuts; face = [lerp(q[0], q[1], t0), lerp(q[0], q[1], t1), lerp(q[3], q[2], t1), lerp(q[3], q[2], t0)]; face = face if not back else face[::-1]
            X = m.rnd.choice(STRIPS["shingle"]); ln = L / cuts / 6 * 1020; sx = X[0] + 2 + U(0, 1020 - ln); uv = [(sx, X[1] + 126), (sx + ln, X[1] + 126), (sx + ln, X[1] + 3), (sx, X[1] + 3)]; uv = uv if not back else uv[::-1]
            m.add(face, [range(4)], [uv], m.rnd.choice(colors), vary=.05); lip = [tuple(v) for v in (face[0], face[1])] if not back else [face[3], face[2]]; m.add([(lip[0][0], lip[0][1] - .07, lip[0][2]), (lip[1][0], lip[1][1] - .07, lip[1][2]), lip[1], lip[0]], [range(4)], [m.place([lip[0], lip[1], (lip[1][0], lip[1][1] - .07, lip[1][2]), (lip[0][0], lip[0][1] - .07, lip[0][2])], "plank")], edge)

def sign(m, at, size, name, tilt=0.0, frame=LOG_DARK):
    x, y, z = at; m.box((x, y, z - 0.03), (size[0] + 0.1, size[1] + 0.1, 0.08), frame, turn=(0, 0, tilt)); m.pic((x, y, z + 0.014), size, name, tilt)

def bear(m, at, k):
    """A wooden bear that waves, cut with a chainsaw."""
    x, y, z = at
    def L(p, s, c, r=0.03, **kw): m.lump((x + p[0] * k, y + p[1] * k, z + p[2] * k), tuple(a * k for a in s), c, r, kind=kw.pop("kind", "fur"), **kw)
    m.pole((x, y, z), (x, y + 0.16 * k, z), 0.44 * k, 0.42 * k, BARK, end=LOG_END)
    brown, light = "#8a5a34", "#c9945c"
    L((0, 0.62, 0), (0.36, 0.5, 0.3), brown); L((0, 0.6, 0.1), (0.25, 0.38, 0.24), light); L((0, 1.28, 0.02), (0.3, 0.28, 0.27), brown); L((0, 1.2, 0.22), (0.15, 0.11, 0.14), light); L((0, 1.255, 0.35), (0.055, 0.04, 0.035), DARK, kind="skin")
    for s in (-1, 1):
        L((s * 0.22, 1.5, 0), (0.1, 0.1, 0.06), brown); L((s * 0.22, 1.5, 0.045), (0.06, 0.06, 0.03), light); L((s * 0.115, 1.345, 0.235), (0.034, 0.042, 0.03), DARK, kind="skin"); L((s * 0.125, 1.36, 0.262), (0.01, 0.012, 0.01), "#ffffff", kind="skin"); L((s * 0.2, 0.24, 0.16), (0.15, 0.13, 0.22), brown); L((s * 0.2, 0.24, 0.335), (0.085, 0.075, 0.05), light)
    m.pole((x - 0.28 * k, y + 0.92 * k, z), (x - 0.4 * k, y + 0.5 * k, z + 0.2 * k), 0.12 * k, 0.1 * k, brown, kind="fur"); L((-0.4, 0.48, 0.2), (0.11, 0.11, 0.11), brown); m.pole((x + 0.24 * k, y + 0.9 * k, z), (x + 0.54 * k, y + 1.3 * k, z + 0.06 * k), 0.12 * k, 0.1 * k, brown, kind="fur"); L((0.56, 1.34, 0.07), (0.12, 0.13, 0.1), brown); L((0.57, 1.34, 0.14), (0.07, 0.08, 0.05), light)

def pack(m, at, k, color, flap, strap="#7a4a2c"):
    x, y, z = at; b = 0.06 * k
    m.box((x, y + 0.31 * k, z), (0.52 * k, 0.62 * k, 0.32 * k), color, taper=0.86, kind="cloth", round=0.07 * k); m.box((x, y + 0.57 * k, z + 0.04 * k), (0.54 * k, 0.17 * k, 0.37 * k), flap, taper=0.82, kind="leather", round=0.06 * k); m.box((x, y + 0.2 * k, z + 0.19 * k), (0.34 * k, 0.25 * k, 0.13 * k), flap, kind="leather", round=0.04 * k)
    for s in (-1, 1): m.box((x + s * 0.12 * k, y + 0.42 * k, z + 0.2 * k), (0.045 * k, 0.3 * k, 0.03 * k), strap, kind="leather"); m.box((x + s * 0.12 * k, y + 0.38 * k, z + 0.225 * k), (0.06 * k, 0.05 * k, 0.02 * k), "#e0b64a"); m.box((x + s * 0.3 * k, y + 0.2 * k, z), (0.12 * k, 0.28 * k, 0.22 * k), flap, kind="cloth", round=0.04 * k)
    m.pole((x - 0.33 * k, y + 0.75 * k, z), (x + 0.33 * k, y + 0.75 * k, z), 0.11 * k, 0.11 * k, MUSTARD, n=14, end="#b77f1f", kind="plaid")
    for s in (-1, 1): m.pole((x + s * 0.17 * k, y + 0.75 * k, z), (x + s * 0.2 * k, y + 0.75 * k, z), 0.117 * k, 0.117 * k, strap, n=14, kind="leather")

def tin(m, x, y, z, r, h, i): m.pole((x, y, z), (x, y + h, z), r, r, "#888888", n=14, label="label%d" % i); m.pole((x, y + h, z), (x, y + h + 0.018, z), r * 1.05, r * 1.02, "#c9c6b8", n=14)

def fir(m, x, y, z, s):
    m.pole((x, y, z), (x, y + s * 0.3, z), 0.04, 0.04, BARK)
    for k in range(4): m.pole((x, y + s * (0.16 + k * 0.24), z), (x, y + s * (0.56 + k * 0.22), z), (0.42 - k * 0.085) * s, 0.01, ["#386a4d", "#427a55", "#4c875c", "#5a9565"][k], n=11, kind="leaves")

def canoe_shape(m, at, half, color, inside, upright=False):
    n = 15
    def row(s, dy, dz, f): return [(u * half * f, dy + 0.2 * abs(u) ** 3, s * dz * (1 - abs(u) ** 2.3)) for u in [i / (n - 1) * 2 - 1 for i in range(n)]]
    put = lambda p: (at[0] + p[0], at[1] + p[1], at[2] + p[2]) if not upright else (at[0] - p[1] + 0.45, at[1] + p[2], at[2] + p[0])
    for s in (-1, 1):
        for rows, c in ((((0.44, 0.38, 1), (0.22, 0.34, .97), (0.03, 0.12, .93), (0, 0, .92)), color), (((0.43, 0.35, .97), (0.22, 0.31, .94), (0.07, 0.1, .9), (0.05, 0, .88)), inside)):
            pts = [put(p) for dy, dz, f in rows for p in row(s, dy, dz, f)]; faces, uvs = [], []; X = m.rnd.choice(STRIPS["plank"])
            for k in range(3):
                for i in range(n - 1): faces.append((k * n + i, k * n + i + 1, k * n + n + i + 1, k * n + n + i)); q = lambda a, b: (X[0] + 20 + a / (n - 1) * 640, X[1] + 4 + b / 3 * 120); uvs.append([q(i, k), q(i + 1, k), q(i + 1, k + 1), q(i, k + 1)])
            m.add(pts, faces, uvs, c, smooth=True)
        rim = [put(p) for p in row(s, 0.45, 0.385, 1.0)]
        for a, b in zip(rim, rim[1:]): m.pole(a, b, 0.028, 0.028, LOG_DARK)
    for u in (-0.45, 0.4): m.pole(put((u * half, 0.42, -0.3)), put((u * half, 0.42, 0.3)), 0.035, 0.035, LOG_END, kind="plank")


def store_inside(name):
    """The shop room: 13 x 8 meters, open at the front like a doll's house."""
    m = P(name, 77); W, B, F, H = 6.5, -4.0, 4.0, 3.0; peak = 4.9; rows = 20; U = m.rnd.uniform
    for i in range(rows):
        zz = B + (i + 0.5) * (F - B) / rows; x = -W
        while x < W - 0.01:
            l = min(U(1.6, 3.4), W - x); l = W - x if W - x - l < 0.8 else l
            m.box((x + l / 2, -0.05 + U(-0.006, 0.006), zz), (l - 0.012, 0.1, (F - B) / rows - 0.012), m.rnd.choice(["#a67a55", "#98704f", "#b0865e", "#8d6547", "#a0775a"]), vary=0.07, kind="plank", round=0.012); x += l
    m.box((0, -0.18, 0), (2 * W + 0.5, 0.14, F - B + 0.5), "#3a261b")
    # Log walls with pale filling between the logs.
    m.part([(-W - .1, 0, B - 0.14), (W + .1, 0, B - 0.14), (W + .1, H, B - 0.14), (0, peak, B - 0.14), (-W - .1, H, B - 0.14)], [(0, 1, 2, 3, 4)], "#c9b899", kind="skin", fix=False)
    y, i = 0.16, 0
    while y < peak - 0.15:
        reach = W + 0.15 if y < H else (W + 0.1) * (1 - (y - H) / (peak - H)); m.pole((-reach, y, B - 0.1), (reach, y, B - 0.1), 0.152, 0.152, [LOG, "#b58a5c", "#9a6e44"][i % 3], end=LOG_END, vary=0.07, rough=0.05); y += 0.318; i += 1
    for s in (-1, 1):
        m.box((s * (W + 0.14), 1.0, 0), (0.06, 2.0, 2 * F + .3), "#c9b899", kind="skin")
        for i in range(7): m.pole((s * (W + 0.1), 0.16 + i * 0.318, B - 0.32 - U(0, .12)), (s * (W + 0.1), 0.16 + i * 0.318, F + 0.22 + U(0, .12)), 0.155, 0.152, [LOG, "#b58a5c", "#9a6e44"][(i + 1) % 3], end=LOG_END, vary=0.07, rough=0.05)
        m.pole((s * (W + 0.3), H - 0.12, B + 0.08), (0, peak, B + 0.08), 0.17, 0.17, LOG_DARK, rough=0.05)
        for px, r in ((W, 0.2), (2.15, 0.17)): m.pole((s * px, 0, B + 0.08), (s * px, H + (peak - H) * (1 - px / (W + .1)) - .05, B + 0.08), r, r * .92, LOG_DARK, rough=0.06); m.box((s * px, 0.1, B + 0.1), (r * 2.5, 0.2, r * 2.5), STONES[2], kind="clean")
        m.pole((s * 1.1, 0.15, F), (s * (W + 0.2), 0.15, F), 0.155, 0.155, LOG, end=LOG_END, rough=0.05)
        # Lamps along the roof beam.
        for k in range(1, 9): t = k / 9; x, yy = s * (W + 0.3) * (1 - t), H - 0.12 + (peak - H + 0.12) * t - 0.24; m.pole((x, yy + .1, B + .22), (x, yy + .03, B + .24), 0.012, 0.012, DARK); m.lump((x, yy - .02, B + .25), (0.05, 0.065, 0.05), ("#ffcf6e", "#ff9d5c", "#ffe7a6")[k % 3], 0, mat="Glow")
    m.box((0, 0.02, F - 0.52), (1.5, 0.05, 0.86), "#6d7a3c", kind="leather"); m.pic((0, 0.05, F - 0.52), (1.42, 0.8), "mat", face="y")
    # Fireplace.
    fz = B + 0.55; m.box((0, 1.0, B + 0.2), (2.84, 1.9, 0.5), "#4c5250", kind="clean"); m.box((0, 3.0, B + 0.12), (1.8, 2.7, 0.35), "#4c5250", kind="clean", taper=0.85)
    hole = lambda x, y: abs(x) < 0.72 and y < 1.02
    stones(m, -1.45, 1.45, 0, 1.66, fz, 0.36, 0.11, hole); stones(m, -0.95, 0.95, 1.85, 4.5, B + 0.34, 0.4, 0.09)
    for i in range(7): a = math.pi * (i + .5) / 7; m.box((0.84 * math.cos(a), 0.68 + 0.5 * math.sin(a), fz + .1), (0.36, 0.3, 0.26), STONES[i % 6], turn=(0, 0, math.degrees(a) - 90), taper=1.15, kind="clean", round=0.04)
    for s in (-1, 1): m.box((s * 1.02, 1.0, fz - .1), (0.6, 2.0, .2), "#4c5250", kind="clean")
    m.box((0, 0.6, fz - 0.06), (1.7, 1.2, 0.1), "#1d1512", kind="leather"); m.box((0, 1.75, fz + 0.12), (3.3, 0.2, 0.62), LOG_DARK, round=0.045, rough=.01)
    for s in (-1, 1): m.box((s * 1.25, 1.56, fz + .14), (.2, .24, .4), LOG_DARK, taper=1.3)
    for i in range(6): m.box((-1.25 + i * 0.5, 0.05, fz + 0.52), (0.48, 0.13, 0.78), STONES[i % 6], kind="clean", round=.03, rough=.01)
    for a, b in (((-0.45, 0.24, fz + 0.3), (0.45, 0.3, fz + 0.34)), ((-0.4, 0.4, fz + 0.34), (0.42, 0.24, fz + 0.24)), ((-0.3, .2, fz + .48), (.36, .2, fz + .42))): m.pole(a, b, 0.09, 0.08, BARK, end=WOOD_CUT, rough=.08)
    for x, hh, c, q in ((-0.3, 0.5, "#ff6f1e", 0), (0.02, 0.78, "#ff8a25", 0), (0.3, 0.48, "#ff6f1e", 0), (-.13, .52, "#ffb13d", .06), (.14, .56, "#ffb13d", .06), (0.0, 0.38, "#fff0a8", .12)):
        wv = [(-.17, .0), (-.19, .22), (-.1, .5), (-.03, .78), (.04, 1), (.06, .7), (.15, .45), (.18, .2), (.15, 0)]; m.part([(x + a * (1 - q * 2), 0.28 + b * hh, fz + 0.36 + q) for a, b in wv], [tuple(range(9))], c, fix=False, mat="Glow", kind="skin")
    # The trophy that isn't there, candles and a clock-less mantel.
    m.box((0, 2.78, B + 0.5), (1.3, 1.08, .09), LOG_DARK, round=.03); m.pic((0, 2.78, B + 0.552), (1.16, 0.94), "trophy"); sign(m, (0, 2.06, B + 0.74), (2.0, 0.375), "away", -1)
    for x, hh in ((-1.42, 0.3), (-1.24, .17), (1.36, 0.24)): m.pole((x, 1.84, fz + 0.16), (x, 1.84 + hh, fz + 0.16), 0.065, 0.055, CREAM, kind="skin"); m.lump((x, 1.89 + hh, fz + 0.16), (0.03, 0.07, 0.03), "#ffe08a", 0, mat="Glow")
    tin(m, 1.1, 1.85, fz + .16, .1, .2, 5)
    for s, nme, t in ((-1, "blurry", 2), (1, "cast", -2)): sign(m, (s * 1.55, 2.72, B + .12), (.74, .56), nme, t, "#8a5b33")
    for i, (x, yy) in enumerate(((0, 0), (.2, 0), (.4, 0), (.1, .17), (.3, .17), (.2, .34))): m.pole((1.52 + x * .9, .1 + yy, B + .2), (1.52 + x * .9, .1 + yy, B + .85), .095, .09, BARK, end=WOOD_CUT, rough=.06)
    # Fish tank.
    tx, tz = -4.3, B + 0.95; m.box((tx, 0.95, B + 0.42), (3.8, 1.9, 0.86), "#4c5250", kind="clean"); stones(m, tx - 1.95, tx + 1.95, 0, 0.55, tz, 0.34, 0.16, kind="stone")
    for s in (-1, 1): stones(m, tx + s * 1.77 - .2, tx + s * 1.77 + .2, .55, 1.95, tz + .02, .34, .17)
    for i in range(7): m.box((tx - 1.74 + i * .58, 2.02, B + .58 + U(-.02, .03)), (.57, .22, 1.2), STONES[i % 6], kind="clean", round=.045, rough=.02)
    m.pic((tx, 1.25, tz + .03), (3.2, 1.4), "tank", mat="Glow"); m.box((tx, 0.57, tz + .1), (3.24, .1, .22), LOG_DARK); m.box((tx, 1.88, tz + .1), (3.24, .1, .22), LOG_DARK)
    for s in (-1, 1): m.box((tx + s * 1.58, 1.22, tz + .1), (.1, 1.3, .2), LOG_DARK)
    for x, s in ((-1.65, 0.62), (-1.2, 0.42), (1.62, 0.52)): fir(m, tx + x, 2.1, B + 0.5, s)
    for i in range(9): m.lump((tx + U(-1.3, 1.5), 2.13, B + .8 + U(-.1, .25)), (U(.14, .34), .07, U(.1, .18)), MOSS, .1, kind="leaves")
    for i in range(16): x = tx + U(-1.5, 1.6); m.leaf((x, 2.1, tz + .12), (x + U(-.12, .12), 2.1 + U(-.32, .2), tz + .3), .04, m.rnd.choice(["#5a8a50", "#6c9a54", "#47754a"]), .06)
    sign(m, (tx, 2.98, B + .16), (3.3, 1.03), "mural", 0, "#8a5b33")
    # Shelves full of things, and the counter.
    cx = 4.25; m.box((cx, 1.3, B + .1), (3.75, 2.5, .06), "#6b4a33", kind="plank")
    for yy in (0.36, 1.0, 1.65, 2.3): m.box((cx, yy, B + 0.34), (3.8, 0.08, 0.46), "#8a5b33", kind="plank")
    for s in (-1, 0, 1): m.box((cx + s * 1.87, 1.25, B + 0.34), (0.1, 2.5, 0.46), "#8a5b33", kind="plank")
    for yy in (1.04, 1.69):
        x = cx - 1.72
        while x < cx + 1.62:
            if abs(x - cx) < .17: x = cx + .18; continue
            k, c = m.rnd.randrange(6), m.rnd.randrange(8)
            if k < 2: tin(m, x + .08, yy, B + .42, .09, U(.2, .32), c); x += .2
            elif k == 2: m.box((x + .15, yy + .17, B + .4), (.28, .34, .22), "#9a8a70", front="label%d" % c); x += .32
            elif k == 3:
                for j in range(3): m.box((x + .17, yy + .05 + j * .1, B + .4), (.34, .1, .3), m.rnd.choice(["#8e2f2a", "#3f6b57", "#c98a3a", "#4d6f86"]), kind="plaid", round=.035)
                x += .37
            elif k == 4:
                for j in range(4): m.box((x + .03 + j * .062, yy + .15 + (j % 2) * .02, B + .4), (.052, .3 + (j % 2) * .04, .22), m.rnd.choice(["#8e2f2a", "#dda32c", "#3f6b57", "#4d6f86", "#e9dfc6"]), kind="leather", turn=(0, 0, 0 if j < 3 else -6))
                x += .3
            else: m.pole((x + .1, yy, B + .42), (x + .1, yy + .2, B + .42), .1, .1, m.rnd.choice(["#c0482f", "#8a3f6a", "#d8932e"]), kind="skin"); m.pole((x + .1, yy + .2, B + .42), (x + .1, yy + .25, B + .42), .08, .08, "#dda32c"); x += .23
    for x, c, e in ((cx - 1.35, "#3f6b57", "#2f5243"), (cx + 1.38, "#b5542f", "#8e3f22")): pack(m, (x, 2.34, B + 0.36), 0.62, c, e)
    sign(m, (cx, 2.66, B + 0.48), (1.8, 0.45), "buy", 1.5)
    for s in (-1, 1): m.pole((cx + s * .7, 2.9, B + .46), (cx + s * .7, 3.3, B + .2), .012, .012, DARK)
    z0 = -1.95; m.box((cx, 0.5, z0 - .02), (3.44, 1.0, 0.66), "#6b4a33", kind="plank")
    for i in range(9): m.box((cx - 1.56 + i * 0.39, 0.5, z0 + 0.34), (0.375, 0.9, 0.06), m.rnd.choice([LOG, "#b58a5c", "#9a6e44"]), kind="plank", vary=.05)
    for s in (-1, 1): m.pole((cx + s * 1.76, 0, z0 + .34), (cx + s * 1.76, 1.0, z0 + .34), .1, .09, LOG_DARK, rough=.05)
    m.box((cx, 1.05, z0), (3.86, 0.13, 1.0), "#c08a55", round=.045); sign(m, (cx, .52, z0 + .4), (.84, .63), "cast", 2, LOG_DARK)
    gx = cx + 1.1; m.box((gx, 1.24, z0), (0.58, 0.26, 0.5), "#b5542f", round=.04); m.box((gx, 1.47, z0 - 0.08), (0.46, 0.26, 0.28), "#b5542f", taper=0.82, round=.04); m.box((gx, 1.5, z0 + 0.065), (0.28, 0.12, 0.03), "#ffe7a6", mat="Glow", kind="skin"); m.box((gx, 1.17, z0 + .255), (.5, .1, .02), "#8e3f22"); m.lump((gx, 1.17, z0 + .28), (.03, .03, .03), "#e0b64a", 0)
    for i in range(9): m.pole((gx - .17 + (i % 3) * .17, 1.36, z0 + .1 + i // 3 * .055), (gx - .17 + (i % 3) * .17, 1.4, z0 + .11 + i // 3 * .055), .035, .035, CREAM, kind="skin")
    m.pole((cx - 1.4, 1.11, z0), (cx - 1.4, 1.38, z0), 0.12, 0.13, "#5f9a94", n=14)
    for i in range(6): m.pole((cx - 1.45 + i * 0.022, 1.3, z0), (cx - 1.58 + i * 0.075, 1.64 - .02 * (i % 3), z0 + .03 * (i % 2)), 0.018, 0.018, [BARN_RED, MUSTARD, CREAM][i % 3], kind="skin")
    for s in (-1, 1): m.box((cx - .74, 1.19, z0 + .08 + s * .19), (.56, .15, .03), WOOD_CUT); m.box((cx - .74 + s * .27, 1.19, z0 + .08), (.03, .15, .38), WOOD_CUT)
    for i in range(17): m.lump((cx - .93 + (i % 5) * 0.095 + U(-.01, .01), 1.2 + U(0, .05), z0 - .03 + (i // 5) * 0.085), (0.055, 0.055, 0.055), m.rnd.choice(["#c43a3f", "#a82c3c", "#d4534a"]), 0.02)
    # The lady of the shop.
    px, pz = cx + 0.15, z0 - 0.85; skin = "#e8b08a"
    m.pole((px, 0.05, pz), (px, 0.9, pz), 0.24, 0.27, "#3d5468", kind="cloth"); m.lump((px, 1.12, pz), (0.35, 0.42, 0.27), "#a8403a", 0.0, 3, kind="plaid"); m.lump((px, 1.1, pz + 0.01), (0.375, 0.37, 0.29), lambda p, up: "#6d8046" if abs(p.x - px) > 0.1 or p.z < pz else "#a8403a", 0.0, 3, kind="cloth")
    for s in (-1, 1):
        m.box((px + s * .2, 1.14, pz + .262), (.14, .12, .04), "#5a6b38", kind="cloth"); m.pole((px + s * 0.3, 1.34, pz), (px + s * 0.45, 1.08, pz + 0.14), 0.115, 0.095, "#a8403a", kind="plaid"); m.lump((px + s * .45, 1.08, pz + .14), (.1, .1, .1), "#a8403a", 0, kind="plaid"); m.pole((px + s * 0.45, 1.08, pz + 0.14), (px + s * 0.3, 1.16, pz + 0.46), 0.09, 0.075, "#a8403a", kind="plaid"); m.lump((px + s * 0.28, 1.18, pz + 0.52), (0.085, 0.07, 0.085), skin, 0.0, 2)
        m.lump((px + s * 0.25, 1.65, pz), (0.05, 0.07, 0.045), skin, 0, 2); m.lump((px + s * .15, 1.585, pz + .175), (.06, .05, .05), "#e58f74", 0, 2)
        for i in range(12): a, b = math.tau * i / 12, math.tau * (i + 1) / 12; q = lambda t: (px + s * .1 + .08 * math.cos(t), 1.675 + .08 * math.sin(t), pz + .262 - .01 * abs(math.cos(t))); m.pole(q(a), q(b), .009, .009, "#b5402f", kind="skin")
        m.lump((px + s * 0.097, 1.672, pz + 0.232), (0.028, 0.038, 0.018), "#2a211d", 0, 2); m.lump((px + s * 0.097 + .01, 1.687, pz + 0.25), (0.009, 0.011, 0.006), "#ffffff", 0); m.pole((px + s * .05, 1.79, pz + .235), (px + s * .15, 1.785, pz + .215), .016, .01, "#b9bbb4", kind="skin")
    m.lump((px, 1.66, pz), (0.25, 0.27, 0.24), skin, 0.0, 3); m.lump((px, 1.615, pz + 0.25), (0.042, 0.04, 0.045), "#dd8f70", 0, 2)
    for i in range(6): a, b = [(-.06 + .02 * (i + k)) for k in (0, 1)]; m.pole((px + a, 1.508 + 9 * a * a, pz + .222), (px + b, 1.508 + 9 * b * b, pz + .222), .011, .011, "#8e3f33", kind="skin")
    grey = "#dcdcd2"; m.lump((px, 1.79, pz - 0.055), (0.285, 0.2, 0.255), grey, 0.03, 3, kind="fur"); m.lump((px, 2.0, pz - 0.06), (0.15, 0.14, 0.15), grey, 0.04, 3, kind="fur"); m.pole((px - 0.24, 2.04, pz - 0.02), (px + 0.24, 1.97, pz - 0.02), 0.014, 0.014, "#dda32c", kind="skin")
    for s in (-1, 1): m.lump((px + s * .17, 1.83, pz + .14), (.11, .07, .07), grey, .03, 2, kind="fur")
    # Rug with the big foot.
    n = 48; c = [(1.72 * math.cos(math.tau * i / n), 1.72 * math.sin(math.tau * i / n)) for i in range(n)]; x, y, w, h = TILES["rug"][0]
    m.add([(a, 0.045, 0.35 + b) for a, b in c], [range(n - 1, -1, -1)], [[(x + w / 2 + a / 1.72 * 250, y + h / 2 + b / 1.72 * 250) for a, b in c][::-1]], "#888888", vary=0, tint=AS_PAINTED); m.pole((0, .0, .35), (0, .044, .35), 1.73, 1.72, "#7c2a24", n=48, kind="cloth")
    for i in range(72): a = math.tau * i / 72; m.leaf((1.7 * math.cos(a), .03, .35 + 1.7 * math.sin(a)), (1.86 * math.cos(a + .01), .012, .35 + 1.86 * math.sin(a + .01)), .035, "#f0dfb8")
    # Two soft chairs at the fire.
    for s in (-1, 1):
        x, zz, t = s * 1.66, -1.9, math.radians(s * 32); red, seat = ("#9a4a34", MUSTARD) if s < 0 else ("#3f6b57", "#b5542f"); T3 = (0, s * 32, 0)
        def at(a, y, b): return (x + a * math.cos(t) + b * math.sin(t), y, zz - a * math.sin(t) + b * math.cos(t))
        m.box(at(0, 0.27, 0), (0.86, 0.3, 0.76), red, turn=T3, kind="leather", round=.07); m.box(at(0, 0.47, -0.06), (0.58, 0.17, 0.64), seat, turn=T3, kind="plaid", round=.07); m.box(at(0, 0.68, 0.36), (0.9, 0.84, 0.22), red, turn=T3, taper=0.9, kind="leather", round=.09)
        for k in (-1, 1):
            m.box(at(k * 0.39, 0.46, -0.02), (0.19, 0.36, 0.78), red, turn=T3, kind="leather", round=.07); m.pole(at(k * .39, .65, .36), at(k * .39, .65, -.42), .115, .115, red, kind="leather", end=red)
            for q in (-.3, .3): m.pole(at(k * .34, 0, q), at(k * .34, .14, q), .035, .05, LOG_DARK)
        if s < 0: m.box(at(0.05, .84, .485), (.66, .52, .03), "#888888", turn=T3, kind="cloth", front="quilt", round=.012); m.box(at(0.05, 1.11, .37), (.66, .03, .26), "#8e2f2a", turn=T3, kind="plaid")
    # The camping corner on its wooden deck.
    dx, dz = -4.35, 1.35
    for i in range(8): m.box((dx + U(-.03, .03), 0.17, dz - 1.14 + i * 0.325), (3.1, 0.1, 0.305), m.rnd.choice(["#c08a55", "#b27f4e", "#cb9862"]), kind="plank", vary=0.06, round=.02)
    for x in (-1.45, 0, 1.45): m.pole((dx + x, 0.06, dz - 1.34), (dx + x, 0.06, dz + 1.34), .075, .075, LOG_DARK)
    t0, t1, th = dz - 1.0, dz + 0.55, 1.4; nx, nz = 6, 5
    for s in (-1, 1):
        g = [[(dx + s * 0.98 * (1 - a / nx) - s * .09 * math.sin(math.pi * a / nx) * (1 - .0 * b), 0.23 + th * a / nx, t0 + (t1 - t0) * b / nz + .05 * (a / nx - .5) * (1 if b == nz else 0)) for b in range(nz + 1)] for a in range(nx + 1)]; pts = [p for r in g for p in r]; x, y, w, h = TILES["cloth"][0]; q = lambda a, b: (x + 4 + b / nz * 248, y + 252 - a / nx * 248)
        fs = [(a, b) for a in range(nx) for b in range(nz)]; k = nz + 1; m.add(pts, [(a * k + b, a * k + b + 1, a * k + k + b + 1, a * k + k + b) for a, b in fs], [[q(a, b), q(a, b + 1), q(a + 1, b + 1), q(a + 1, b)] for a, b in fs], "#ecd39a", smooth=True, vary=0)
        m.part([(dx + s * 0.97, 0.24, t1), (dx + s * .84, 0.24, t1 + .03), (dx + s * 0.5, 0.24, t1 + 0.2), (dx + s * .42, .55, t1 + .16), (dx + s * .18, 1.0, t1 + .06), (dx, 0.24 + th, t1 + .02), (dx + s * .5, .86, t1)], [(0, 1, 2, 3, 4, 5, 6)], "#dcbd7e", fix=False, kind="cloth"); m.pole((dx + s * .24, 1.0, t1 + .1), (dx + s * .44, .82, t1 + .14), .025, .025, "#b5542f", kind="leather")
        for zz in (t0, t1): m.pole((dx + s * .98, .25, zz), (dx + s * 1.3, .22, zz + (.25 if zz > dz else -.1)), .011, .011, CREAM, kind="skin"); m.pole((dx + s * 1.3, .2, zz + (.25 if zz > dz else -.1)), (dx + s * 1.33, .33, zz + (.25 if zz > dz else -.1)), .022, .03, LOG_DARK)
    m.pole((dx, .2, t1 + .03), (dx, th + .36, t1 + .03), .035, .03, LOG_DARK); m.pole((dx, th + .23, t0 - .12), (dx, th + .23, t1 + .14), .03, .03, LOG_DARK)
    m.part([(dx - 0.9, 0.24, t0 + 0.3), (dx + 0.9, 0.24, t0 + 0.3), (dx, 0.2 + th, t0 + 0.3)], [(0, 1, 2)], "#ffcf7a", fix=False, mat="Glow", kind="cloth"); m.box((dx, .3, dz - .05), (.72, .14, 1.0), "#8e2f2a", kind="plaid", round=.05); m.pole((dx - 0.3, 0.33, t1 + 0.0), (dx + 0.28, 0.33, t1 + 0.0), 0.11, 0.11, "#b5542f", end="#dda32c", kind="cloth")
    m.box((dx + 1.15, 0.4, dz + 0.78), (0.46, 0.36, 0.36), "#3f7f8a", round=.04); m.box((dx + 1.15, 0.62, dz + 0.78), (0.49, 0.1, 0.39), CREAM, round=.03); m.pic((dx + 1.15, .4, dz + .965), (.26, .26), "label1")
    lx = dx + .72; m.pole((lx, .22, dz + .95), (lx, .28, dz + .95), .1, .09, BARN_RED); m.pole((lx, .28, dz + .95), (lx, .46, dz + .95), .065, .065, "#ffdd90", mat="Glow", kind="skin"); m.pole((lx, .46, dz + .95), (lx, .55, dz + .95), .09, .03, BARN_RED)
    sign(m, (dx - 1.0, 0.66, dz + 1.12), (1.0, 0.375), "deck", -3)
    for s in (-.3, .3): m.pole((dx - 1.0 + s, 0.2, dz + 1.05), (dx - 1.0 + s, 0.55, dz + 1.05), 0.03, 0.03, LOG_DARK)
    # Backpacks on a table of tree trunks, and the big box.
    bx, bz = 4.5, 1.35
    for i in range(4): m.box((bx - 0.45, 0.58, bz - .48 + i * .32), (2.05 + U(-.05, .05), 0.12, 0.31), m.rnd.choice(["#c08a55", "#b27f4e", "#cb9862"]), kind="plank", round=.025)
    for x in (-1.15, 0.25): m.pole((bx + x, 0, bz), (bx + x, 0.53, bz), 0.26, 0.22, BARK, rough=.06)
    for x, c, e, k in ((-1.05, "#3f6b57", "#a8703c", 0.95), (-0.35, "#b5542f", "#7a4a2c", 1.15)): pack(m, (bx + x, 0.64, bz - 0.14), k, c, e)
    sign(m, (bx - 0.08, 0.86, bz + 0.5), (0.72, 0.27), "packs", 2); m.box((bx + .3, .74, bz - .1), (.34, .2, .5), "#dda32c", kind="plaid", round=.05)
    qx = bx + 1.25; m.box((qx, 0.42, bz), (0.98, 0.8, 0.82), "#5f7f6b", round=.05); m.box((qx, 0.88, bz - 0.01), (1.05, 0.14, 0.89), "#4d6b58", round=.05)
    for s in (-1, 1): m.box((qx + s * 0.27, 0.72, bz + 0.43), (0.1, 0.2, 0.05), "#b9b8a8"); m.box((qx + s * .44, .42, bz + .41), (.06, .8, .05), "#48604f")
    sign(m, (qx, 0.32, bz + 0.47), (0.76, 0.285), "box", 0)
    # Rods on the right wall, the canoe on the left one.
    for i in range(7):
        zz = -0.95 + i * 0.25; c = [BARN_RED, "#3f7f8a", MUSTARD][i % 3]; m.pole((W - 0.36, 0.08, zz), (W - 0.27, .75, zz), .035, .03, LOG_END, kind="plank"); m.pole((W - 0.27, 0.75, zz), (W - 0.1, 2.5, zz - 0.05), 0.02, 0.009, c, kind="skin"); m.pole((W - 0.44, 0.66, zz), (W - 0.33, 0.66, zz), 0.075, 0.075, "#b9b8a8", n=12); m.pole((W - .3, .55, zz), (W - .29, .62, zz), .04, .04, c, kind="skin")
    for yy in (.9, 1.75): m.box((W - 0.14, yy, -0.2), (0.12, 0.1, 1.95), LOG_DARK)
    canoe_shape(m, (-W + .1, 1.55, -.55), 1.75, "#c9562c", "#d8a866", True)
    for zz in (-1.45, .35): m.pole((-W + .1, 1.2, zz), (-W + .68, 1.16, zz), .05, .05, LOG_DARK)
    # The carved bear, and the cardboard "Squatchie" to put your face in.
    bear(m, (-1.95, 0, 3.05), 0.95); sx, sz = 2.15, 3.1
    body = [(58, 508), (62, 360), (40, 372), (18, 300), (14, 250), (44, 170), (82, 148), (76, 110), (78, 62), (102, 22), (128, 10), (154, 22), (178, 62), (180, 110), (174, 148), (212, 170), (242, 250), (238, 300), (216, 372), (194, 360), (198, 508)]
    for zz, k, flip in ((0.0, 1, 1), (-0.04, 1, -1)): m.add([(sx + (a - 128) / 250 * k, (512 - b) / 250 + .03, sz + zz) for a, b in body], [range(20, -1, -1) if flip > 0 else range(21)], [[(2560 + a, 1120 + b) for a, b in (body[::-1] if flip > 0 else body)]], "#888888", vary=0, tint=AS_PAINTED)
    m.pole((sx, 0, sz - 0.5), (sx, 1.2, sz - 0.05), 0.03, 0.03, LOG_DARK); m.box((sx, .03, sz - .02), (.8, .06, .22), LOG_DARK)
    # A barrel with walking sticks and a basket of plaid blankets.
    for x, zz in ((6.0, 3.1),):
        for k in range(3): m.pole((x, .05 + k * .22, zz), (x, .27 + k * .22, zz), (.25, .3, .3)[k], (.3, .3, .25)[k], "#9a6e44", kind="plank")
        for yy in (.14, .58): m.pole((x, yy, zz), (x, yy + .05, zz), .295, .295, "#5d625e")
        for i in range(5): a = i * 1.25; m.pole((x + .1 * math.cos(a), .5, zz + .1 * math.sin(a)), (x + .24 * math.cos(a), 1.35 + .1 * (i % 2), zz + .2 * math.sin(a)), .028, .022, [BARK, LOG, LOG_DARK][i % 3], rough=.1)
    m.pole((-5.9, 0, 3.15), (-5.9, .34, 3.15), .26, .33, "#c79a5c", kind="plaid")
    for i, c in enumerate(("#8e2f2a", "#3f6b57", "#dda32c")): m.pole((-6.02 + i * .12, .2, 3.1 + .08 * (i % 2)), (-6.04 + i * .14, .58, 3.1 + .08 * (i % 2)), .1, .1, c, kind="plaid")
    # Wagon wheels with lanterns.
    for s in (-1, 1):
        x, yy, zz = s * 2.15, 3.3, B + 1.25
        for i in range(16): a, b = math.tau * i / 16, math.tau * (i + 1) / 16; m.pole((x + 0.62 * math.cos(a), yy, zz + 0.62 * math.sin(a)), (x + 0.62 * math.cos(b), yy, zz + 0.62 * math.sin(b)), 0.05, 0.05, LOG_DARK)
        m.pole((x, yy - .08, zz), (x, yy + .1, zz), .09, .08, LOG_DARK)
        for i in range(6):
            a = math.tau * i / 6 + 0.3; q = (x + 0.62 * math.cos(a), zz + 0.62 * math.sin(a)); m.pole((x, yy, zz), (q[0], yy, q[1]), 0.03, 0.03, LOG_DARK); m.pole((q[0], yy + .04, q[1]), (q[0], yy + .08, q[1]), .085, .08, DARK); m.pole((q[0], yy + 0.08, q[1]), (q[0], yy + 0.25, q[1]), 0.065, 0.055, "#ffdd90", mat="Glow", vary=0, kind="skin"); m.pole((q[0], yy + 0.25, q[1]), (q[0], yy + 0.33, q[1]), 0.09, 0.02, DARK)
        m.pole((x, yy, zz), (x, yy + 1.0, zz - 0.3), 0.018, 0.018, DARK)
    m.finish({"sky": ((0.74, 0.79, 0.88, 1), 0.62),
              "lamps": [((0, 0.75, fz + .95), "#ff8a3a", 95, .18), ((-2.15, 2.95, B + 1.45), "#ffc27a", 85, .35), ((2.15, 2.95, B + 1.45), "#ffc27a", 85, .35), ((cx, 2.9, -2.3), "#ffcf90", 45, .2), ((cx + .1, 1.75, -1.5), "#ffd9a8", 9, .3), ((tx, 1.3, tz + .9), "#58d8d4", 26, .5), ((dx + .1, .8, dz), "#ffb95e", 8, .1)],
              "areas": [((-5.5, 8.5, 7.5), (0.5, 0, -0.5), "#ffeacb", 1500, 2.2)]})


def store_outside(name):
    """Bass Squatch from outside: the same red store, dressed up as a tiny lodge."""
    m = P(name, 31); w, d, h = 8.6, 4.0, 2.55; f, z = d / 2 - 0.42, d / 2 + 0.85; U = m.rnd.uniform
    m.box((0, 0.12, 0.35), (w + 0.4, 0.24, d + 1.5), WOOD_DARK); m.box((0, h / 2 + 0.2, -0.35), (w - .1, h, d - 0.5), "#6b2622", kind="plank")
    for i in range(18): m.box((-w / 2 + 0.25 + i * 0.477, h / 2 + 0.2, f - 0.07), (0.465, h, 0.07), m.rnd.choice([BARN_RED, "#9a3a30", "#82302a"]), kind="plank", vary=0.07)
    for s in (-1, 1):
        for i in range(7): m.box((s * (w / 2 - .02), h / 2 + .2, -d / 2 + .2 + i * .5), (.07, h, .485), m.rnd.choice([BARN_RED, "#9a3a30", "#82302a"]), kind="plank")
    stones(m, -w / 2, w / 2, 0.28, 0.95, f - 0.06, 0.34, 0.09, lambda x, y: abs(x) < 1.1, kind="stone")
    green = ["#4a7560", "#436c58", "#54806a", "#3d6451"]
    roof = lambda x0, x1, at, back=False: shingle_roof(m, x0, x1, at, green, "#2c5a45", back)
    y0, y1, ov = h + 0.1, 4.2, 0.45
    roof(-w / 2 - ov, w / 2 + ov, lambda t: (y0 + (y1 - y0) * t, (d / 2 + ov) * (1 - t))); roof(-w / 2 - ov, w / 2 + ov, lambda t: (y0 + (y1 - y0) * t, -(d / 2 + ov) * (1 - t)), True); m.pole((-w / 2 - ov - .1, y1 + .03, 0), (w / 2 + ov + .1, y1 + .03, 0), .11, .11, LOG_DARK, rough=.05)
    for s in (-1, 1):
        m.part([(s * w / 2, h + 0.15, -d / 2 - 0.1), (s * w / 2, h + 0.15, d / 2 - 0.5), (s * w / 2, 4.1, -0.1)], [(0, 1, 2)], "#7a2723", fix=False)
        for zz in (-1, 1): m.pole((s * (w / 2 + ov), y0 - .08, zz * (d / 2 + ov + .05)), (s * (w / 2 + ov), y1 - .03, 0), .09, .09, LOG, rough=.04)
        for zz in (f, -d / 2 - 0.05): m.pole((s * w / 2, 0.2, zz), (s * w / 2, 2.7, zz), 0.17, 0.15, LOG, rough=.05)
    m.box((3.1, 3.9, -0.9), (0.72, 1.9, 0.68), "#5e6664", kind="clean"); stones(m, 2.68, 3.52, 3.2, 4.85, -0.55, 0.28, 0.08)
    for s in (-1, 1): 
        for k in range(6): m.box((3.1 + s * .38, 3.3 + k * .28, -.9), (.14, .27, .74), STONES[k % 6], kind="clean", round=.035)
    m.box((3.1, 4.93, -0.9), (1.05, 0.16, 1.0), "#8a938f", kind="clean", round=.04)
    for i in range(20): x = -w / 2 - .2 + i * .475; m.box((x, 0.27, d / 2 + 0.36), (.46, 0.09, 1.75), m.rnd.choice(["#a5703f", "#96643a", "#b27f4e"]), kind="plank", round=.02)
    def porch(a, b): roof(a, b, lambda t: (2.42 + .55 * t, z + .36 - (z + .36 - f + .1) * t))
    porch(-4.8, -1.9); porch(1.9, 4.8)
    for s in (-1, 1): m.pole((s * 4.2, 0.25, z), (s * 4.2, 2.4, z), 0.13, 0.11, LOG, rough=.06); m.pole((s * 1.9, 2.36, z + .06), (s * 4.85, 2.36, z + .06), .09, .09, LOG, rough=.05); m.pole((s * 4.2, 1.85, z), (s * 3.75, 2.3, z + .04), .06, .06, LOG)
    fz, half, low, peak = z + 0.42, 2.55, 2.85, 4.75
    for s in (-1, 1):
        x = s * 2.0; m.box((x, .82, fz - .15), (.5, 1.1, .46), "#5e6664", kind="clean")
        for k in range(4):
            for c in range(2): hh = (c - .5) * (.3 + .06 * (k % 2)); m.box((x + hh, 0.43 + k * 0.265, fz + .1), (.34, 0.255, 0.2), m.rnd.choice(STONES), turn=(0, U(-5, 5), U(-3, 3)), kind="stone" if k == 0 else "clean", round=.045, rough=.012); m.box((x + s * (c - .5) * .62, 0.43 + k * .265, fz - .2), (.14, .25, .5), m.rnd.choice(STONES), kind="clean", round=.04)
        m.box((x, 1.52, fz - 0.12), (0.84, 0.13, 0.76), "#9a9e96", kind="clean", round=.04); m.pole((x, 1.57, fz - 0.12), (x, 2.85, fz - 0.12), 0.18, 0.16, LOG, rough=.05)
        # The pointed roof over the entrance.
        for i in range(8):
            p0, p1 = i / 8, (i + 1) / 8 + 0.02; e = half + .28; q = lambda p, lift: (s * e * (1 - p), low - .15 + (peak - low + .15) * p + lift); (xa, ya), (xb, yb) = q(p0, .15), q(p1, .1); za, zb = -.15, fz + .3 + U(-.03, .03); X = m.rnd.choice(STRIPS["shingle"]); ln = (zb - za) / 6 * 1020; sx = X[0] + 2 + U(0, 1020 - ln)
            face = [(xa, ya, zb), (xa, ya, za), (xb, yb, za), (xb, yb, zb)]; uv = [(sx, X[1] + 126), (sx + ln, X[1] + 126), (sx + ln, X[1] + 3), (sx, X[1] + 3)]; m.add(face if s > 0 else face[::-1], [range(4)], [uv if s > 0 else uv[::-1]], m.rnd.choice(green), vary=.05); m.part([(xa, ya, za), (xa, ya, zb), (xa, ya - .08, zb), (xa, ya - .08, za)], [(0, 1, 2, 3)], "#2c5a45", fix=False, kind="plank")
            m.part([(xa, ya, zb), (xb, yb, zb), (xb, yb - .12, zb), (xa, ya - .14, zb)], [(0, 1, 2, 3)], "#2c5a45", fix=False, kind="plank")
        m.pole((s * (half + 0.34), low - 0.24, fz + 0.24), (0, peak + .02, fz + 0.24), 0.12, 0.12, LOG, rough=.05); m.pole((s * 1.2, low, fz + .12), (0, low + .95, fz + .12), .07, .07, LOG_DARK)
    for i in range(11): x = -half + .23 + i * .464; t = low + (peak - low) * (1 - abs(x) / half); m.box((x, (low + t) / 2 - .06, fz - .06), (.455, max(.1, t - low), .05), "#8a5632", kind="plank")
    m.pole((0, peak + .17, -.2), (0, peak + .17, fz + .36), .09, .09, LOG_DARK); m.pole((-half - 0.15, low - 0.1, fz + 0.05), (half + 0.15, low - 0.1, fz + 0.05), 0.16, 0.16, LOG, rough=.04)
    sign(m, (0, 3.2, fz + 0.42), (4.4, 0.96), "name", -2)
    for x in (-1.5, 0, 1.5): yy = 3.72 - x * .035; m.pole((x, yy, fz + 0.36), (x, yy + .16, fz + 0.62), 0.022, 0.022, DARK); m.pole((x, yy + .17, fz + .62), (x, yy + .06, fz + .66), .03, .11, "#3f6b57"); m.lump((x, yy + .05, fz + 0.66), (0.065, 0.05, 0.065), "#ffe0a0", 0, mat="Glow")
    for s in (-1, 1):
        x = s * 3.0; m.box((x, 1.62, f), (1.75, 1.2, .1), "#e6b02f", turn=(0, 0, -s), round=.03); m.box((x, .98, f + .08), (1.9, .09, .24), "#c8932a")
        for a in (-.4, .4):
            for b in (-.25, .25): m.box((x + a, 1.63 + b, f + .045), (.68, .44, .05), "#ffd987", mat="Glow", kind="skin")
        for k in (-1, 1): m.box((x + k * 1.02, 1.62, f + .02), (.26, 1.2, .06), "#3f6b57", kind="plank")
    m.box((0, 1.34, f), (2.1, 2.25, 0.1), "#e6b02f", round=.03)
    for s in (-1, 1):
        m.box((s * 0.45, 1.27, f + 0.04), (0.86, 2.02, 0.1), "#4d7466", kind="plank", round=.03)
        for b in (-.24, .24): m.box((s * 0.45, 1.66 + b * .9, f + 0.08), (0.58, 0.4, 0.05), "#ffd987", mat="Glow", kind="skin")
        m.pole((s * 0.1, 0.95, f + 0.16), (s * 0.1, 1.4, f + 0.16), 0.035, 0.035, LOG_END, kind="log")
    m.box((0, .1, z + .72), (2.6, .2, .5), WOOD_DARK); m.box((0, .03, z + 1.12), (2.9, .1, .46), WOOD_DARK)
    for sz, yy, zz in ((2.7, 0.24, z + 0.78), (3.0, 0.08, z + 1.16)):
        for k in (-.13, .13): m.box((0, yy, zz + k), (sz, 0.15, 0.25), m.rnd.choice(["#96643a", "#a5703f"]), kind="plank", round=.025)
    for i in range(14):
        x = -4.6 + i * 0.707
        if abs(x) > 2.4: m.lump((x, 2.24 + 0.05 * math.sin(i * 1.7), z + 0.44), (0.065, 0.085, 0.065), ("#ffcf6e", "#ff9d5c", "#ffe7a6")[i % 3], 0, mat="Glow")
    canoe_shape(m, (-3.35, 3.02, z - .28), 1.3, "#c9562c", "#d8a866")
    for x in (-.55, .55): m.box((-3.35 + x, 2.96, z - 0.28), (.12, 0.24, 0.62), LOG_DARK)
    bx, bz = -3.85, z - .3
    for k in range(3): m.pole((bx, .3 + k * .22, bz), (bx, .52 + k * .22, bz), (.25, .3, .3)[k], (.3, .3, .25)[k], "#9a6e44", kind="plank")
    for yy in (.4, .82): m.pole((bx, yy, bz), (bx, yy + .05, bz), .295, .295, "#5d625e")
    for i in range(3): m.pole((bx - .1 + i * .1, .6, bz), (bx - .26 + i * .26, 2.15, bz - .1), .02, .01, [BARN_RED, "#3f7f8a", MUSTARD][i], kind="skin")
    for s in (-1, 1): m.box((-2.9, .5, z - .35 + s * .25), (.66, .36, .04), WOOD_CUT); m.box((-2.9 + s * .31, .5, z - .35), (.04, .36, .5), WOOD_CUT)
    for i in range(12): m.lump((-3.12 + (i % 4) * .15, .66 + U(0, .04), z - .5 + (i // 4) * .15), (.085, .08, .085), m.rnd.choice(["#c0482f", "#d8932e", "#b03a2c"]), .03)
    bear(m, (2.95, 0.31, z - 0.3), 0.8); m.box((3.72, .66, z - .4), (.74, .7, .62), "#efe6cf", round=.05); m.box((3.72, 1.04, z - .4), (.79, .1, .67), "#3f7f8a", round=.03); m.pic((3.72, .66, z - .087), (.5, .5), "label0")
    m.finish({"sky": ((1, 1, 1, 1), 1), "ao": True})


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    {"store": store_outside, "store_inside": store_inside}[sys.argv[1]](sys.argv[1])
