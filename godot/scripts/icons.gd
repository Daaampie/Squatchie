class_name Icons
## Draws the little pictures on the screen. They fit in about 100 by 100.

enum Kind { AXE, WOOD, FIRE, SUN, BERRIES, TENT, POT, BOWL, BOX, CONE, MOON }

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


static func draw(on: CanvasItem, icon: Icons.Kind, at: Vector2, size := 1.0, see := 1.0) -> void:
	var shape := func(points: Array, color: Color) -> void:
		var moved := PackedVector2Array()
		for p: Vector2 in points:
			moved.append(at + p * size)
		on.draw_colored_polygon(moved, Color(color, see))
	match icon:
		Icons.Kind.AXE:
			shape.call([Vector2(-34, 38), Vector2(-26, 46), Vector2(30, -28), Vector2(22, -36)], WOOD)
			shape.call([Vector2(8, -40), Vector2(20, -50), Vector2(40, -28), Vector2(28, -17)], RED)
			shape.call([Vector2(8, -40), Vector2(28, -17), Vector2(14, 4), Vector2(-4, -2), Vector2(-16, -14), Vector2(-20, -30)], STEEL)
			shape.call([Vector2(14, 4), Vector2(-4, -2), Vector2(-16, -14), Vector2(-20, -30), Vector2(-27, -28), Vector2(-22, -8), Vector2(-8, 6), Vector2(12, 11)], STEEL.lightened(0.45))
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
