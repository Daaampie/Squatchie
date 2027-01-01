"""Makes the things that belong to the clues: seven pebbles, the trail camera and the licked pot.

Run from the repo root, after paint_store.py (needs bpy and opencv-python-headless):
    python3 blender/make_clues.py
They use the painted surfaces of the store. The mud with the prints is a flat
picture, made by paint_clues.py.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_store import *
from mathutils import Matrix


def save(m, size):
    mesh = bpy.data.meshes.new(m.name); bmesh.ops.scale(m.bm, vec=(size, size, size), verts=m.bm.verts); m.bm.to_mesh(mesh); m.bm.free()
    mesh.color_attributes.active_color = mesh.color_attributes["Color"]; mesh.color_attributes.render_color_index = 0
    for n in m.materials: mesh.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
    o = bpy.data.objects.new(m.name, mesh); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=os.path.join(MODELS, m.name + ".glb"), use_selection=True, export_yup=True, export_animations=False, export_vertex_color="ACTIVE", export_all_vertex_colors=True); print("MODEL", m.name, len(mesh.polygons), "faces")


bpy.ops.wm.read_factory_settings(use_empty=True)
# Seven pebbles in a circle, like the ring of stones. One is taller, as in the real ring.
m = P("pebbles", 3)
for i in range(7):
    t = i / 7 * math.tau; h = (.17, .13, .2, .15, .12, .18, .14)[i]; x, z = math.cos(t) * .5, math.sin(t) * .42
    m.pole((x, -.03, z), (x + .01, h, z), .085, .055, STONES[i % 6], kind="clean", rough=.05); m.lump((x + .01, h, z), (.057, .03, .057), "#7d9a4c", .1, kind="leaves")
save(m, 1.25)
# An old trail camera on a strap. z is forwards, away from the tree.
m = P("trail_camera", 4)
m.box((0, 0, 0), (.44, .58, .24), "#5c6b43", round=.05); m.box((0, .31, .03), (.5, .06, .34), "#46542f", round=.02); m.box((0, -.02, .125), (.35, .45, .03), "#46542f", round=.02)
m.pole((0, .1, .12), (0, .1, .2), .115, .115, "#2a2d2b", kind="skin"); m.pole((0, .1, .2), (0, .1, .215), .08, .08, "#6fa3ad", kind="skin", end="#8cc5cc"); m.lump((-.03, .135, .215), (.02, .02, .01), "#ffffff", 0, glow=True)
for i in range(6): m.lump((-.1 + i % 3 * .1, -.1 - i // 3 * .075, .145), (.026, .026, .012), "#cfd6c4", 0, kind="skin")
m.lump((.14, .2, .15), (.022, .022, .014), "#ff4a2e", 0, glow=True)
m.box((0, -.235, .13), (.2, .04, .03), "#dda32c", round=.008)
for s in (-1, 1): m.box((s * .3, .02, -.07), (.2, .1, .03), "#7a4a2c", turn=(0, s * 24, 0), kind="leather")
# So far it stood at 0. Now it moves to the trunk of the giant tree, with a strap around it: 0 is the middle of the tree.
T, UP_, ROUND = -0.72, 1.55, 1.42
m.bm.transform(Matrix.LocRotScale(Vector((math.sin(T) * (ROUND + .14), -math.cos(T) * (ROUND + .14), UP_)), Euler((.12, .05, T)), Vector((1.45,) * 3)))
N_ = 24
for i in range(N_):  # Only the outside, because the tree can fade.
    p, q = [(math.sin(t), math.cos(t)) for t in (i / N_ * math.tau, (i + 1) / N_ * math.tau)]
    m.part([(p[0] * ROUND, UP_ - .03, p[1] * ROUND), (q[0] * ROUND, UP_ - .03, q[1] * ROUND), (q[0] * ROUND, UP_ + .07, q[1] * ROUND), (p[0] * ROUND, UP_ + .07, p[1] * ROUND)], [(0, 1, 2, 3)], "#6b4427", fix=False, kind="leather")
save(m, 1.0)
# What was left on the picnic table. y = 0 is the table top.
m = P("licked_pot", 5); iron = "#59625f"
a, b = Vector((.02, .2, .08)), Vector((.36, .2, .2)); ax = (b - a).normalized()
m.pole(a, b, .17, .2, iron, n=16, kind="skin", end="#59625f"); m.pole(b - ax * .01, b + ax * .03, .215, .215, "#79837f", n=16, end="#2b2422"); m.pole(b + ax * .028, b + ax * .036, .18, .18, "#3a2529", n=16, end="#3a2529")
for s in (-1, 1): m.box((.2 , .2 + s * .2, .14), (.1, .035, .05), iron, kind="skin")
m.pole((-.38, .0, .2), (-.38, .1, .2), .09, .17, "#a8703f", n=16, kind="plank", end="#8a5632"); m.pole((-.38, .098, .2), (-.38, .104, .2), .15, .15, "#6b2b3d", n=16, end="#6b2b3d")
# The spoon, with a bite out of it.
m.pole((-.1, .02, .42), (.24, .02, .5), .018, .022, "#c08a55", kind="plank"); m.part([(x + .3, .035, z + .515) for x, z in ((-.07, -.03), (0, -.07), (.07, -.06), (.05, -.03), (.03, -.02), (.035, .0), (.015, .015), (.02, .04), (-.02, .06), (-.06, .035))], [tuple(range(10))], "#d79f63", fix=False, kind="plank")
for x, z, r in ((-.2, .32, .05), (-.05, .28, .03), (.5, .32, .07), (.62, .4, .035), (.42, .42, .03), (-.55, .33, .035)): m.lump((x, .004, z), (r, .007, r * .8), "#7a2340", .15, kind="skin")
def tuft(x, y, z, n, l, lean):
    for i in range(n):
        t = m.rnd.uniform(-.9, .9) + lean; k = m.rnd.uniform(.6, 1) * l; m.leaf((x + m.rnd.uniform(-.03, .03), y, z + m.rnd.uniform(-.02, .02)), (x + math.sin(t) * k, y + math.cos(t) * k * .75, z + m.rnd.uniform(-.06, .08)), .014, m.rnd.choice(["#9a6238", "#7b4a2a", "#b57a48", "#8a5632"]), .02)
tuft(.1, .36, .1, 16, .2, -.3); tuft(.72, 0, .3, 20, .24, .1); tuft(-.62, 0, .3, 14, .18, -.2)
save(m, 1.35)
