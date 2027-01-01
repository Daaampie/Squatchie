class_name Icons
## The little pictures on the screen. They fit in about 100 by 100.
##
## They are made of many shapes, which is too much work for a phone to do again and
## again. So `paint` draws them once, into one picture that comes with the game, and
## `draw` only shows a piece of it. After a change in `paint`, run:
## xvfb-run -a godot --path godot --script "$PWD/tools/make_icons.gd"

enum Kind { AXE, WOOD, FIRE, SUN, BERRIES, TENT, POT, BOWL, BOX, CONE, MOON, LOOK, NOTEBOOK, CAMERA, HIDE }

const WOOD := Color(0.6, 0.39, 0.24)
const BARK := Color(0.39, 0.24, 0.17)
const CUT := Color(0.9, 0.7, 0.45)
const STEEL := Color(0.55, 0.61, 0.62)
const RED := Color(0.7, 0.22, 0.17)
const LEAF := Color(0.3, 0.5, 0.3)
const CANVAS := Color(0.85, 0.72, 0.47)
const IRON := Color(0.24, 0.25, 0.26)
const CONE := Color(0.62, 0.36, 0.17)
const STEW := Color(0.66, 0.2, 0.28)


const SHEET := preload("res://assets/textures/icons.png")
## Every icon has a square of this size in the picture, four next to each other.
const ROOM := 128.0
## The picture is this much sharper than the size that they are drawn in.
const SHARP := 2.0
const IN_ROW := 4


static func draw(on: CanvasItem, icon: Icons.Kind, at: Vector2, size := 1.0, see := 1.0) -> void:
	var room := Vector2.ONE * ROOM
	on.draw_texture_rect_region(SHEET, Rect2(at - room * size / 2.0, room * size), Rect2(corner(icon) * SHARP, room * SHARP), Color(1, 1, 1, see))


static func corner(icon: Icons.Kind) -> Vector2:
	return Vector2(icon % IN_ROW, floori(icon / float(IN_ROW))) * ROOM


## Only for making the picture.
static func paint(on: CanvasItem, icon: Icons.Kind, at: Vector2, size := 1.0, see := 1.0) -> void:
	var shape := func(points: Array, color: Color) -> void:
		var moved := PackedVector2Array()
		for p: Vector2 in points:
			moved.append(at + p * size)
		on.draw_colored_polygon(moved, Color(color, see))
	match icon:
		Icons.Kind.AXE:
			_draw_axe(on, at, size, see)
		Icons.Kind.WOOD:
			for p: Vector2 in [Vector2(-22, 20), Vector2(22, 20), Vector2(0, -18)]:
				on.draw_circle(at + p * size, 22.0 * size, Color(BARK, see))
				on.draw_circle(at + p * size, 17.0 * size, Color(CUT, see))
				on.draw_arc(at + p * size, 9.0 * size, 0.0, TAU, 20, Color(WOOD, see), 3.0 * size, true)
		Icons.Kind.FIRE:
			shape.call([Vector2(-40, 34), Vector2(-34, 24), Vector2(38, 42), Vector2(33, 52)], BARK)
			shape.call([Vector2(40, 34), Vector2(34, 24), Vector2(-38, 42), Vector2(-33, 52)], WOOD)
			shape.call([Vector2(0, -50), Vector2(16, -26), Vector2(22, -32), Vector2(32, 4), Vector2(22, 28), Vector2(-22, 28), Vector2(-32, 4), Vector2(-20, -20), Vector2(-12, -14)], Color(0.94, 0.42, 0.13))
			shape.call([Vector2(2, -18), Vector2(18, 10), Vector2(12, 28), Vector2(-12, 28), Vector2(-18, 10)], Color(1.0, 0.8, 0.3))
		Icons.Kind.SUN:
			for i in 9:
				var way := Vector2.from_angle(PI + PI * i / 8.0)
				var side := way.orthogonal() * 5.0
				shape.call([way * 34 + side + Vector2(0, 18), way * 52 + Vector2(0, 18), way * 34 - side + Vector2(0, 18)], Color(0.94, 0.6, 0.16))
			var half: Array = []
			for i in 17:
				half.append(Vector2.from_angle(PI + PI * i / 16.0) * 27.0 + Vector2(0, 18))
			shape.call(half, Color(1.0, 0.74, 0.25))
			shape.call([Vector2(-46, 22), Vector2(46, 22), Vector2(46, 28), Vector2(-46, 28)], BARK)
		Icons.Kind.BERRIES:
			shape.call([Vector2(2, -22), Vector2(-14, -46), Vector2(-40, -44), Vector2(-30, -22)], LEAF)
			shape.call([Vector2(0, -22), Vector2(12, -48), Vector2(38, -50), Vector2(28, -24)], LEAF.lightened(0.18))
			for p: Vector2 in [Vector2(-22, -2), Vector2(22, -4), Vector2(0, 28)]:
				on.draw_circle(at + p * size, 21.0 * size, Color(RED, see))
				on.draw_circle(at + (p + Vector2(-6, -7)) * size, 5.5 * size, Color(1.0, 0.75, 0.68, 0.85 * see))
		Icons.Kind.TENT:
			shape.call([Vector2(-50, 36), Vector2(-4, -40), Vector2(4, -40), Vector2(50, 36)], CANVAS)
			shape.call([Vector2(0, -40), Vector2(4, -40), Vector2(50, 36), Vector2(22, 36)], CANVAS.darkened(0.22))
			shape.call([Vector2(0, -14), Vector2(20, 36), Vector2(-20, 36)], BARK)
			shape.call([Vector2(-54, 36), Vector2(54, 36), Vector2(54, 42), Vector2(-54, 42)], LEAF)
		Icons.Kind.POT:
			for x: float in [-16.0, 4.0, 24.0]:
				on.draw_polyline(PackedVector2Array([at + Vector2(x, -20) * size, at + Vector2(x - 6, -30) * size, at + Vector2(x + 2, -40) * size, at + Vector2(x - 4, -50) * size]), Color(STEEL.lightened(0.1), 0.8 * see), 5.0 * size, true)
			shape.call([Vector2(-38, -10), Vector2(38, -10), Vector2(34, 26), Vector2(22, 40), Vector2(-22, 40), Vector2(-34, 26)], IRON)
			shape.call([Vector2(-44, -14), Vector2(44, -14), Vector2(44, -4), Vector2(-44, -4)], IRON.lightened(0.2))
			shape.call([Vector2(-54, 2), Vector2(-36, 2), Vector2(-36, 10), Vector2(-54, 10)], IRON)
			shape.call([Vector2(54, 2), Vector2(36, 2), Vector2(36, 10), Vector2(54, 10)], IRON)
		Icons.Kind.BOWL:
			shape.call([Vector2(14, 0), Vector2(36, -46), Vector2(44, -42), Vector2(24, 0)], CUT)
			shape.call([Vector2(-38, -8), Vector2(-20, -20), Vector2(20, -20), Vector2(38, -8), Vector2(38, 2), Vector2(-38, 2)], STEW)
			shape.call([Vector2(-44, -2), Vector2(44, -2), Vector2(36, 24), Vector2(20, 38), Vector2(-20, 38), Vector2(-36, 24)], WOOD)
			shape.call([Vector2(-44, -2), Vector2(44, -2), Vector2(42, 7), Vector2(-42, 7)], CUT)
		Icons.Kind.BOX:
			shape.call([Vector2(-46, -24), Vector2(46, -24), Vector2(46, 32), Vector2(-46, 32)], LEAF.darkened(0.25))
			shape.call([Vector2(-50, -34), Vector2(50, -34), Vector2(50, -20), Vector2(-50, -20)], LEAF.darkened(0.45))
			shape.call([Vector2(-38, 32), Vector2(-26, 32), Vector2(-26, 42), Vector2(-38, 42)], BARK)
			shape.call([Vector2(38, 32), Vector2(26, 32), Vector2(26, 42), Vector2(38, 42)], BARK)
			# A bear, so he knows who it is for.
			for x: float in [-13.0, 13.0]:
				on.draw_circle(at + Vector2(x, -6) * size, 7.0 * size, Color(CANVAS, see))
			on.draw_circle(at + Vector2(0, 6) * size, 18.0 * size, Color(CANVAS, see))
			on.draw_circle(at + Vector2(0, 12) * size, 7.0 * size, Color(BARK, see))
		Icons.Kind.CONE:
			shape.call([Vector2(-5, -52), Vector2(7, -52), Vector2(5, -34), Vector2(-4, -34)], BARK)
			var body: Array = []
			for i in 24:
				var way := Vector2.from_angle(TAU * i / 24.0)
				body.append(Vector2(way.x * (35.0 if way.y < 0.0 else 35.0 - 9.0 * way.y), way.y * (36.0 if way.y < 0.0 else 54.0) - 4.0))
			shape.call(body, CONE.darkened(0.45))
			# Scales in rows, from the bottom up.
			for row in 6:
				var wide: float = [12.0, 21.0, 28.0, 32.0, 31.0, 23.0][row]
				var y := 38.0 - row * 13.5
				var many: int = [1, 2, 3, 4, 3, 2][row]
				for i in many:
					var x := 0.0 if many == 1 else lerpf(-wide, wide, i / (many - 1.0)) * 0.78
					shape.call([Vector2(x - 11, y - 8), Vector2(x, y - 13), Vector2(x + 11, y - 8), Vector2(x + 8, y + 3), Vector2(x, y + 9), Vector2(x - 8, y + 3)], CONE)
					shape.call([Vector2(x - 8, y + 3), Vector2(x - 6, y - 1), Vector2(x + 6, y - 1), Vector2(x + 8, y + 3), Vector2(x, y + 9)], CUT)
		Icons.Kind.MOON:
			# Two circles that cross each other.
			var moon: Array = []
			for i in 21:
				moon.append(Vector2.from_angle(deg_to_rad(lerpf(53.1, 306.9, i / 20.0) - 20.0)) * 42.0 + Vector2(-2, 4))
			for i in range(1, 14):
				moon.append((Vector2(20, 0) + Vector2.from_angle(deg_to_rad(lerpf(278.8, 81.2, i / 14.0))) * 34.0).rotated(deg_to_rad(-20.0)) + Vector2(-2, 4))
			shape.call(moon, Color(0.95, 0.72, 0.28))
			for z: Vector3 in [Vector3(18, 14, 9), Vector3(33, -9, 7), Vector3(45, -28, 5)]:
				on.draw_polyline(PackedVector2Array([at + Vector2(z.x - z.z, z.y - z.z) * size, at + Vector2(z.x + z.z, z.y - z.z) * size, at + Vector2(z.x - z.z, z.y + z.z) * size, at + Vector2(z.x + z.z, z.y + z.z) * size]), Color(Color("3d5468"), see), 4.5 * size, true)

		Icons.Kind.LOOK:
			# A magnifying glass.
			shape.call([Vector2(14, 22), Vector2(22, 14), Vector2(50, 40), Vector2(40, 50)], BARK)
			shape.call([Vector2(20, 24), Vector2(24, 20), Vector2(48, 42), Vector2(44, 46)], WOOD)
			on.draw_circle(at + Vector2(-10, -10) * size, 38.0 * size, Color(CUT.darkened(0.25), see), true, -1.0, true)
			on.draw_circle(at + Vector2(-10, -10) * size, 30.0 * size, Color(0.66, 0.82, 0.84, see), true, -1.0, true)
			on.draw_arc(at + Vector2(-10, -10) * size, 21.0 * size, PI * 1.05, PI * 1.45, 12, Color(1, 1, 1, 0.85 * see), 7.0 * size, true)
		Icons.Kind.NOTEBOOK:
			shape.call([Vector2(-36, -46), Vector2(38, -46), Vector2(38, 46), Vector2(-36, 46)], BARK)
			shape.call([Vector2(-26, -38), Vector2(32, -38), Vector2(32, 40), Vector2(-26, 40)], Color(0.94, 0.88, 0.74))
			# The same big foot as in the store.
			shape.call([Vector2(-6, -4), Vector2(6, -10), Vector2(16, -4), Vector2(15, 12), Vector2(10, 28), Vector2(1, 30), Vector2(-4, 20)], BARK)
			for toe: Vector3 in [Vector3(-8, -16, 6), Vector3(2, -21, 4.6), Vector3(11, -20, 4), Vector3(18, -15, 3.4)]:
				on.draw_circle(at + Vector2(toe.x, toe.y) * size, toe.z * size, Color(BARK, see), true, -1.0, true)
			for y: float in [-32.0, -11.0, 10.0, 31.0]:
				shape.call([Vector2(-46, y - 4), Vector2(-20, y - 4), Vector2(-20, y + 4), Vector2(-46, y + 4)], STEEL.lightened(0.25))

		Icons.Kind.CAMERA:
			# An old camera, with the lens in the middle and the flash on top.
			shape.call([Vector2(-16, -38), Vector2(16, -38), Vector2(22, -24), Vector2(-22, -24)], STEEL.lightened(0.15))
			shape.call([Vector2(-38, -31), Vector2(-24, -31), Vector2(-24, -24), Vector2(-38, -24)], RED)
			shape.call([Vector2(-46, -26), Vector2(46, -26), Vector2(50, -20), Vector2(50, 32), Vector2(45, 38), Vector2(-45, 38), Vector2(-50, 32), Vector2(-50, -20)], BARK)
			shape.call([Vector2(-50, -10), Vector2(50, -10), Vector2(50, 24), Vector2(-50, 24)], WOOD)
			shape.call([Vector2(26, -20), Vector2(42, -20), Vector2(42, -12), Vector2(26, -12)], Color(1.0, 0.86, 0.5))
			for ring: Array in [[27.0, STEEL.lightened(0.25)], [21.0, IRON], [15.0, Color(0.27, 0.43, 0.5)], [8.0, Color(0.16, 0.26, 0.32)]]:
				on.draw_circle(at + Vector2(0, 7) * size, ring[0] * size, Color(ring[1], see), true, -1.0, true)
			on.draw_circle(at + Vector2(-6, 1) * size, 4.0 * size, Color(1, 1, 1, 0.9 * see), true, -1.0, true)
		Icons.Kind.HIDE:
			# His yellow beanie behind a log.
			on.draw_circle(at + Vector2(0, -4) * size, 25.0 * size, Color(0.91, 0.68, 0.53, see), true, -1.0, true)
			for x: float in [-9.0, 9.0]:
				on.draw_circle(at + Vector2(x, -2) * size, 3.6 * size, Color(BARK.darkened(0.4), see), true, -1.0, true)
			var hat: Array = []
			for i in 13:
				hat.append(Vector2.from_angle(PI + PI * i / 12.0) * 26.0 + Vector2(0, -12))
			shape.call(hat, Color(0.89, 0.67, 0.24))
			shape.call([Vector2(-29, -17), Vector2(29, -17), Vector2(29, -8), Vector2(-29, -8)], Color(0.81, 0.58, 0.16))
			on.draw_circle(at + Vector2(0, -41) * size, 7.0 * size, Color(0.94, 0.89, 0.74, see), true, -1.0, true)
			shape.call([Vector2(-50, 8), Vector2(40, 8), Vector2(40, 42), Vector2(-50, 42)], BARK)
			shape.call([Vector2(-50, 14), Vector2(30, 14), Vector2(30, 19), Vector2(-50, 19)], WOOD)
			on.draw_circle(at + Vector2(38, 25) * size, 17.0 * size, Color(CUT, see), true, -1.0, true)
			on.draw_arc(at + Vector2(38, 25) * size, 9.0 * size, 0.0, TAU, 20, Color(WOOD, see), 3.0 * size, true)


# A felling axe. It is drawn upright, with the blade to the left, and then leans over.
static func _draw_axe(on: CanvasItem, at: Vector2, size: float, see: float) -> void:
	var lean := Transform2D(deg_to_rad(38.0), Vector2.ONE * 0.96 * size, 0.0, at + Vector2(6, 5) * size)
	var fill := func(points: PackedVector2Array, color: Color) -> void:
		var moved := lean * points
		on.draw_colored_polygon(moved, Color(color, see))
		# Smooth edges.
		moved.append(moved[0])
		on.draw_polyline(moved, Color(color, see), 1.2 * size, true)
	# The handle bends a little, and ends in a knob so it doesn't slip out of his hands.
	var back := _bow([Vector2(5, -51), Vector2(5, -22), Vector2(6, -4), Vector2(8, 14), Vector2(8, 30), Vector2(6, 42), Vector2(8, 50), Vector2(11, 57)])
	var belly := _bow([Vector2(-1, 61), Vector2(-4, 52), Vector2(-3, 40), Vector2(-1, 28), Vector2(-1, 14), Vector2(-4, -4), Vector2(-5, -22), Vector2(-5, -51)])
	fill.call(back + belly, WOOD)
	var shine := _bow([Vector2(-5, -20), Vector2(-4, -4), Vector2(-1, 14), Vector2(-1, 28), Vector2(-3, 40), Vector2(-4, 51)])
	var shine_back := _bow([Vector2(-1, 51), Vector2(0, 40), Vector2(2, 28), Vector2(2, 14), Vector2(-1, -4), Vector2(-2, -20)])
	fill.call(shine + shine_back, CUT)
	# The head: flat at the back, and wider and wider towards the round edge.
	var top := _bow([Vector2(19, -45), Vector2(4, -46), Vector2(-12, -47), Vector2(-26, -51), Vector2(-37, -58)])
	var edge := _bow([Vector2(-37, -58), Vector2(-44, -47), Vector2(-47, -33), Vector2(-45, -19), Vector2(-38, -6)])
	var under := _bow([Vector2(-38, -6), Vector2(-30, -15), Vector2(-19, -21), Vector2(-7, -23), Vector2(19, -24)])
	fill.call(top + edge.slice(1) + under.slice(1), RED)
	# Bare steel, and the sharp edge that catches the light.
	var steel := _bow([Vector2(-28, -16.4), Vector2(-33, -25), Vector2(-34, -33), Vector2(-32, -43), Vector2(-25, -50.6)])
	var wide := PackedVector2Array([Vector2(-37, -58)]) + edge.slice(1) + steel
	fill.call(wide, STEEL)
	var inner := _bow([Vector2(-38, -6), Vector2(-40.5, -20), Vector2(-41.5, -33), Vector2(-40, -46), Vector2(-37, -58)])
	fill.call(edge + inner.slice(1, -1), STEEL.lightened(0.6))
	# The shadow under the head, and the light on its back.
	fill.call(PackedVector2Array([Vector2(19, -29), Vector2(19, -24), Vector2(-7, -23), Vector2(-19, -21), Vector2(-28, -16.4), Vector2(-30.5, -20.5), Vector2(-19, -26), Vector2(-7, -28)]), RED.darkened(0.3))


# A smooth line through the points.
static func _bow(points: Array) -> PackedVector2Array:
	var line := PackedVector2Array()
	for i in points.size() - 1:
		for k in 4:
			line.append((points[i] as Vector2).cubic_interpolate(points[i + 1], points[maxi(i - 1, 0)], points[mini(i + 2, points.size() - 1)], k / 4.0))
	line.append(points[-1])
	return line
