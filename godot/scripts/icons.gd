class_name Icons
## Draws the little pictures on the screen. They fit in about 100 by 100.

const WOOD := Color(0.6, 0.39, 0.24)
const BARK := Color(0.39, 0.24, 0.17)
const CUT := Color(0.9, 0.7, 0.45)
const STEEL := Color(0.55, 0.61, 0.62)
const RED := Color(0.7, 0.22, 0.17)


static func draw(on: CanvasItem, icon: Spot.Icon, at: Vector2, size := 1.0, see := 1.0) -> void:
	var shape := func(points: Array, color: Color) -> void:
		var moved := PackedVector2Array()
		for p: Vector2 in points:
			moved.append(at + p * size)
		on.draw_colored_polygon(moved, Color(color, see))
	match icon:
		Spot.Icon.AXE:
			shape.call([Vector2(-34, 38), Vector2(-26, 46), Vector2(30, -28), Vector2(22, -36)], WOOD)
			shape.call([Vector2(8, -40), Vector2(20, -50), Vector2(40, -28), Vector2(28, -17)], RED)
			shape.call([Vector2(8, -40), Vector2(28, -17), Vector2(14, 4), Vector2(-4, -2), Vector2(-16, -14), Vector2(-20, -30)], STEEL)
			shape.call([Vector2(14, 4), Vector2(-4, -2), Vector2(-16, -14), Vector2(-20, -30), Vector2(-27, -28), Vector2(-22, -8), Vector2(-8, 6), Vector2(12, 11)], STEEL.lightened(0.45))
		Spot.Icon.WOOD:
			for p: Vector2 in [Vector2(-22, 20), Vector2(22, 20), Vector2(0, -18)]:
				on.draw_circle(at + p * size, 22.0 * size, Color(BARK, see))
				on.draw_circle(at + p * size, 17.0 * size, Color(CUT, see))
				on.draw_arc(at + p * size, 9.0 * size, 0.0, TAU, 20, Color(WOOD, see), 3.0 * size, true)
		Spot.Icon.FIRE:
			shape.call([Vector2(-40, 34), Vector2(-34, 24), Vector2(38, 42), Vector2(33, 52)], BARK)
			shape.call([Vector2(40, 34), Vector2(34, 24), Vector2(-38, 42), Vector2(-33, 52)], WOOD)
			shape.call([Vector2(0, -50), Vector2(16, -26), Vector2(22, -32), Vector2(32, 4), Vector2(22, 28), Vector2(-22, 28), Vector2(-32, 4), Vector2(-20, -20), Vector2(-12, -14)], Color(0.94, 0.42, 0.13))
			shape.call([Vector2(2, -18), Vector2(18, 10), Vector2(12, 28), Vector2(-12, 28), Vector2(-18, 10)], Color(1.0, 0.8, 0.3))
		Spot.Icon.SUN:
			for i in 9:
				var way := Vector2.from_angle(PI + PI * i / 8.0)
				var side := way.orthogonal() * 5.0
				shape.call([way * 34 + side + Vector2(0, 18), way * 52 + Vector2(0, 18), way * 34 - side + Vector2(0, 18)], Color(0.94, 0.6, 0.16))
			var half: Array = []
			for i in 17:
				half.append(Vector2.from_angle(PI + PI * i / 16.0) * 27.0 + Vector2(0, 18))
			shape.call(half, Color(1.0, 0.74, 0.25))
			shape.call([Vector2(-46, 22), Vector2(46, 22), Vector2(46, 28), Vector2(-46, 28)], BARK)
