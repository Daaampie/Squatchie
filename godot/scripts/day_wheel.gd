extends Control
## The clock: a slim wheel that hangs from the top of the screen and turns once a
## day. What is at the little arrow is now, and the evening comes up from the right.

@export var daylight: Daylight
@export var radius := 84.0
@export var thickness := 34.0

const MORNING := Color(0.98, 0.83, 0.62)
const DAY := Color(0.56, 0.8, 0.86)
const EVENING := Color(0.95, 0.55, 0.3)
const NIGHT := Color(0.16, 0.22, 0.4)


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	var middle := Vector2(size.x / 2.0, 0.0)
	draw_circle(middle, radius + 5.0, Color(ActionButton.INK, 0.6))
	# The ring, in small pieces, so the colors run into each other.
	var steps := 48
	for i in steps:
		var a := PI * i / steps
		var b := PI * (i + 1) / steps
		var color := _color(_time_at((a + b) / 2.0))
		var inner := radius - thickness
		draw_colored_polygon(PackedVector2Array([middle + Vector2.from_angle(a) * inner, middle + Vector2.from_angle(a) * radius,
				middle + Vector2.from_angle(b + 0.01) * radius, middle + Vector2.from_angle(b + 0.01) * inner]), color)
	var on_ring := radius - thickness / 2.0
	for star: float in [0.16, 0.3, 0.72, 0.87]:
		_at(lerpf(Daylight.NIGHT, Daylight.NIGHT_ENDS, star), on_ring + sin(star * 40.0) * 7.0, middle, func(at: Vector2) -> void:
			draw_circle(at, 1.8, ActionButton.CREAM))
	_at((Daylight.DAY + Daylight.EVENING) / 2.0, on_ring, middle, _draw_sun)
	_at((Daylight.NIGHT + Daylight.NIGHT_ENDS) / 2.0, on_ring, middle, _draw_moon)
	# The arrow.
	var tip := middle + Vector2(0, radius - 7.0)
	draw_colored_polygon(PackedVector2Array([tip, tip + Vector2(-10, 15), tip + Vector2(10, 15)]), ActionButton.CREAM)


# The bottom of the wheel is now. Later is to the right.
func _time_at(angle: float) -> float:
	return fposmod(daylight.time + (PI / 2.0 - angle) / TAU * Daylight.WHOLE_DAY, Daylight.WHOLE_DAY)


func _at(time: float, away: float, middle: Vector2, draw_it: Callable) -> void:
	var later := wrapf((time - daylight.time) / Daylight.WHOLE_DAY, -0.5, 0.5) * TAU
	var angle := PI / 2.0 - later
	if absf(later) < PI / 2.0 + 0.3:
		draw_it.call(middle + Vector2.from_angle(angle) * away)


func _color(time: float) -> Color:
	if time > Daylight.NIGHT_ENDS:
		return NIGHT.lerp(MORNING, smoothstep(Daylight.NIGHT_ENDS, Daylight.WHOLE_DAY, time))
	if time > Daylight.SUNSET_ENDS:
		return EVENING.lerp(NIGHT, smoothstep(Daylight.SUNSET_ENDS, Daylight.NIGHT, time))
	if time > Daylight.EVENING:
		return DAY.lerp(EVENING, smoothstep(Daylight.EVENING, Daylight.SUNSET_FULL, time))
	return MORNING.lerp(DAY, smoothstep(Daylight.FOG_CLEARS, Daylight.DAY, time))


func _draw_sun(at: Vector2) -> void:
	for i in 8:
		var way := Vector2.from_angle(TAU * i / 8.0 + daylight.time * 0.05)
		draw_line(at + way * 10.0, at + way * 14.5, Color(1.0, 0.8, 0.3), 3.0, true)
	draw_circle(at, 9.0, Color(1.0, 0.8, 0.3))


func _draw_moon(at: Vector2) -> void:
	# A crescent: the outside of one circle and the inside of another.
	var shape := PackedVector2Array()
	for i in 13:
		shape.append(at + Vector2.from_angle(lerpf(-1.9, 1.9, i / 12.0) + PI) * 11.0)
	for i in range(1, 12):
		var t := lerpf(1.0, -1.0, i / 12.0)
		shape.append(at + Vector2(3.6 - 7.0 * (1.0 - t * t), -sin(1.9) * 11.0 * t * -1.0))
	draw_colored_polygon(shape, Color(0.97, 0.93, 0.76))
