class_name DayClock
extends Control
## The clock. There are four kinds, and the player picks one in the settings. It is
## drawn around the top middle of this node, about 220 wide and 110 high.

enum Kind { TREE_SLICE, FOREST_WINDOW, SKY_PATH, TIME }

const NAMES: Array[String] = ["Tree slice", "Forest window", "Sky path", "Just the time"]

## Not needed in the settings menu, which sets `part_of_day` itself.
@export var daylight: Daylight

var kind := Kind.TREE_SLICE:
	set(value):
		kind = value
		queue_redraw()

## From 0 at dawn to 1 at the next dawn.
var part_of_day := 0.0

const INK := Color("2a1f1a")
const CREAM := Color("f5ead0")
const BARK := Color("5e3626")
const CUT := Color("dcb07a")
const RED := Color("a93a2f")
const SHADOW := Color(0.04, 0.03, 0.02, 0.35)
## The moment the moon takes over from the sun.
const MOONRISE := 0.69

# The color of the sky at every part of the day.
const SKY := [[0.0, Color("f3cfa0")], [0.05, Color("f3cfa0")], [0.16, Color("86bfcb")], [0.53, Color("7fbccb")], [0.60, Color("e8894a")],
		[0.665, Color("d9663c")], [0.72, Color("2b3b63")], [0.955, Color("22304f")], [1.0, Color("f3cfa0")]]
const FAR_TREES := [[0.0, Color("8fae9f")], [0.08, Color("8fae9f")], [0.18, Color("5f9a72")], [0.53, Color("5f9a72")], [0.63, Color("6f8a5a")],
		[0.73, Color("1d3a4a")], [0.96, Color("1d3a4a")], [1.0, Color("8fae9f")]]
const NEAR_TREES := [[0.0, Color("4f7a66")], [0.08, Color("4f7a66")], [0.18, Color("2f6049")], [0.53, Color("2f6049")], [0.63, Color("31503f")],
		[0.73, Color("12262f")], [0.96, Color("12262f")], [1.0, Color("4f7a66")]]
# What time it is at every part of the day, in hours.
const HOURS := [[0.0, 6.0], [0.35, 13.33], [0.64, 19.33], [0.84, 24.67], [1.0, 30.0]]

var _wait := 0.0
# While this is set, everything is cut off at its edge.
var _frame := PackedVector2Array()


func _process(delta: float) -> void:
	if daylight:
		part_of_day = daylight.time / Daylight.WHOLE_DAY
	# It moves so slowly that ten times per second is plenty.
	_wait -= delta
	if _wait <= 0.0:
		_wait = 0.1
		queue_redraw()


## Such as "07:10". It counts on in steps of ten minutes.
func time_text() -> String:
	var minutes := int(_between(HOURS, part_of_day) * 6.0) * 10
	return "%02d:%02d" % [minutes / 60 % 24, minutes % 60]


func _draw() -> void:
	_frame = PackedVector2Array()
	draw_set_transform(Vector2(size.x / 2.0, 0.0))
	match kind:
		Kind.TREE_SLICE:
			_draw_tree_slice()
		Kind.FOREST_WINDOW:
			_draw_forest_window()
		Kind.SKY_PATH:
			_draw_sky_path()
		Kind.TIME:
			_draw_time()


# --- The four clocks ------------------------------------------------------

## A slice of a tree trunk that turns once a day. The red arrow points at now, and
## what comes later is to the right.
func _draw_tree_slice() -> void:
	var luck := RandomNumberGenerator.new()
	luck.seed = 4
	var angle := func(at: float) -> float: return PI / 2.0 - (at - part_of_day) * TAU
	var start: float = angle.call(0.0)
	var rim := PackedVector2Array()
	for i in 26:
		rim.append(Vector2.from_angle(start + TAU * i / 26.0) * (99.0 + luck.randf_range(-2.5, 2.5)))
	_shadow(rim)
	for i in 26:
		_shape([Vector2.ZERO, rim[i], rim[(i + 1) % 26]], _shade(BARK, luck.randf_range(-0.14, 0.1)))
	_shape(_ring(91.0, 26, start), CUT)
	for i in 60:
		var a := Vector2.from_angle(angle.call(i / 60.0))
		var b := Vector2.from_angle(angle.call((i + 1.15) / 60.0))
		for from: float in [52.0, 69.0]:
			var color := _shade(_color(SKY, (i + 0.5) / 60.0), luck.randf_range(-0.06, 0.06))
			# Only the lower half is on the screen.
			if maxf(a.y, b.y) > 0.0:
				_shape([a * from, a * (from + 17.0), b * (from + 17.0), b * from], color)
	for far: float in [46.0, 36.0, 27.0, 17.0, 8.0]:
		var year := PackedVector2Array()
		for i in 18:
			year.append(Vector2.from_angle(start + TAU * i / 18.0) * (far + luck.randf_range(-1.3, 1.3)))
		year.append(year[0])
		draw_polyline(year, Color("b5814f"), 1.6, true)
	var at := func(part: float, far: float) -> Vector2: return Vector2.from_angle(angle.call(part)) * far
	for star: Vector2 in [Vector2(0.76, 74), Vector2(0.79, 62), Vector2(0.885, 77), Vector2(0.91, 62), Vector2(0.935, 73), Vector2(0.745, 60)]:
		_star(at.call(star.x, star.y))
	for cloud: float in [0.13, 0.22, 0.47]:
		_cloud(at.call(cloud, 70.0))
	_sun(at.call(0.345, 69.0), 11.0)
	_moon(at.call(0.84, 69.0), 12.0)
	var arrow := [Vector2(0, 79), Vector2(-9, 95), Vector2(-3, 93), Vector2(-3, 108), Vector2(3, 108), Vector2(3, 93), Vector2(9, 95)]
	_shadow(PackedVector2Array(arrow))
	_shape(arrow, RED)
	_shape([Vector2(0, 79), Vector2(9, 95), Vector2(3, 93), Vector2(3, 108), Vector2(0, 108)], _shade(RED, -0.18))


## A wooden window. The sun and moon rise and set behind the pines and the tent.
func _draw_forest_window() -> void:
	var outside := PackedVector2Array([Vector2(-104, -6), Vector2(-104, 34), Vector2(-86, 60), Vector2(-58, 74), Vector2(58, 74), Vector2(86, 60), Vector2(104, 34), Vector2(104, -6)])
	_shadow(outside)
	_shape(outside, Color("8a5a38"))
	_shape([Vector2(0, 74), outside[4], outside[5], outside[6], outside[7], Vector2(0, -6)], Color("74492f"))
	for p in outside:
		_frame.append(p * Vector2(0.935, 0.91))
	var sky := _color(SKY, part_of_day)
	var night := clampf(minf((part_of_day - 0.66) / 0.06, (1.0 - part_of_day) / 0.045), 0.0, 1.0)
	for i in 5:
		_shape([Vector2(-110, -8 + i * 15), Vector2(110, -8 + i * 15), Vector2(110, 8 + i * 15), Vector2(-110, 8 + i * 15)],
				sky.lerp(Color("fbe3b8").lerp(Color("3d5480"), night), i * 0.11))
	if night > 0.0:
		for p: Vector2 in [Vector2(-70, 12), Vector2(-44, 26), Vector2(-20, 9), Vector2(30, 12), Vector2(52, 27), Vector2(76, 11), Vector2(10, 30)]:
			_star(p, 2.6 * night)
	var way := _way()
	var place := Vector2(-84.0 + 168.0 * way, 66.0 - sin(PI * way) * 47.0)
	if _is_moon():
		_moon(place, 10.0)
	else:
		_sun(place, 9.5)
	var near := _color(NEAR_TREES, part_of_day)
	for i in 16:
		_pine(Vector2(-98 + i * 13, 70), 20.0 + i * 7 % 9, _color(FAR_TREES, part_of_day))
	var spots: Array[int] = [-90, -70, -56, 42, 60, 76, 92]
	for i in spots.size():
		_pine(Vector2(spots[i], 76), 27.0 + i * 5 % 11, near)
	_shape([Vector2(-96, 80), Vector2(-96, 64), Vector2(-40, 60), Vector2(30, 62), Vector2(96, 63), Vector2(96, 80)], near)
	_shape([Vector2(-13, 63), Vector2(0, 45), Vector2(13, 63)], Color("e2c98f"))
	_shape([Vector2(-5, 63), Vector2(0, 51), Vector2(5, 63)], Color("ffb44d"))


## A thin line between two little pines. The sun or moon moves along it.
func _draw_sky_path() -> void:
	var on_path := func(t: float) -> Vector2: return Vector2(-112.0 + 224.0 * t, 62.0 - sin(PI * t) * 36.0)
	var way := _way()
	var done := PackedVector2Array()
	for i in 41:
		done.append(on_path.call(i / 40.0 * way))
		if i % 2 == 0 and i / 40.0 > way:
			draw_circle(on_path.call(i / 40.0) + Vector2(0, 1.5), 2.2, SHADOW)
			draw_circle(on_path.call(i / 40.0), 1.9, Color(CREAM, 0.75), true, -1.0, true)
	if way > 0.01:
		var under := PackedVector2Array()
		for p in done:
			under.append(p + Vector2(0, 2))
		draw_polyline(under, SHADOW, 4.0, true)
		draw_polyline(done, Color("a9bfe6") if _is_moon() else Color("ffd36b"), 4.0, true)
	for t: float in [0.0, 1.0]:
		_pine(on_path.call(t) + Vector2(0, 7), 21.0, Color("3f7a59"))
	# It shrinks away when the sun and the moon change places.
	var place: Vector2 = on_path.call(way)
	var big := clampf(minf(way, 1.0 - way) / 0.05, 0.0, 1.0)
	if big > 0.05:
		draw_circle(place + Vector2(0, 2.5), 18.5 * big, SHADOW, true, -1.0, true)
		draw_circle(place, 18.25 * big, CREAM, true, -1.0, true)
		draw_circle(place, 15.75 * big, _color(SKY, part_of_day), true, -1.0, true)
		if _is_moon():
			_moon(place, 9.0 * big)
		else:
			_sun(place, 7.0 * big)


## A wooden sign on two ropes, with the time in numbers.
func _draw_time() -> void:
	for x: float in [-50.0, 50.0]:
		draw_line(Vector2(x, -4), Vector2(x * 1.04, 30), Color("d9cfb4"), 3.2, true)
	var sign_shape := PackedVector2Array([Vector2(-76, 24), Vector2(-70, 21), Vector2(72, 24), Vector2(78, 28), Vector2(75, 66), Vector2(68, 69), Vector2(-72, 67), Vector2(-78, 62)])
	_shadow(sign_shape)
	_shape(sign_shape, Color("9a6a43"))
	_shape([Vector2(-77, 46), Vector2(76.5, 47), Vector2(75, 66), Vector2(68, 69), Vector2(-72, 67), Vector2(-78, 62)], Color("8a5c39"))
	for y: float in [33.0, 57.0]:
		draw_line(Vector2(-68, y), Vector2(-20, y + 1.5), Color(Color("74492f"), 0.7), 1.3, true)
		draw_line(Vector2(10, y - 1), Vector2(66, y + 1), Color(Color("74492f"), 0.7), 1.3, true)
	for x: float in [-52.0, 52.0]:
		draw_circle(Vector2(x, 30), 2.6, INK, true, -1.0, true)
	if _is_moon():
		_moon(Vector2(-45, 47), 11.0)
	else:
		_sun(Vector2(-45, 47), 8.5)
	var font := get_theme_default_font()
	var at := Vector2(17.0 - font.get_string_size(time_text(), HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x / 2.0, 58)
	draw_string_outline(font, at, time_text(), HORIZONTAL_ALIGNMENT_LEFT, -1, 34, 6, INK)
	draw_string(font, at, time_text(), HORIZONTAL_ALIGNMENT_LEFT, -1, 34, CREAM)


# --- Little things to draw ------------------------------------------------

func _is_moon() -> bool:
	return part_of_day > MOONRISE


# How far the sun or moon is, from 0 when it rises to 1 when it sets.
func _way() -> float:
	return (part_of_day - MOONRISE) / (1.0 - MOONRISE) if _is_moon() else part_of_day / MOONRISE


func _sun(at: Vector2, r: float) -> void:
	for i in 8:
		var way := TAU * i / 8.0
		_shape([at + Vector2.from_angle(way - 0.2) * r * 1.25, at + Vector2.from_angle(way + 0.2) * r * 1.25, at + Vector2.from_angle(way) * r * 1.75], Color("f2a93b"))
	var faces: Array[Color] = [Color("ffd766"), Color("ffcb4f"), Color("f8bd42"), Color("ffe08a")]
	for i in 8:
		_shape([at, at + Vector2.from_angle(TAU * i / 8.0) * r, at + Vector2.from_angle(TAU * (i + 1) / 8.0) * r], faces[i % 4])


func _moon(at: Vector2, r: float) -> void:
	var outside: Array[Vector2] = []
	for i in 10:
		outside.append(at + Vector2.from_angle(PI * 0.35 + PI * 1.3 * i / 9.0) * r)
	var inside: Array[Vector2] = []
	for i in range(1, 7):
		inside.append(outside[9].lerp(outside[0], i / 7.0) - Vector2(sin(PI * i / 7.0) * r * 0.62, 0))
	_shape(outside + inside, Color("f7ecc4"))
	_shape([outside[2], outside[3], outside[4], inside[3]], Color("e5d7a6"))


func _star(at: Vector2, r := 2.6) -> void:
	var points: Array[Vector2] = []
	for i in 8:
		points.append(at + Vector2.from_angle(TAU * i / 8.0) * (r if i % 2 == 0 else r * 0.38))
	_shape(points, Color("fdf3cf"))


func _cloud(at: Vector2) -> void:
	for puff: Array in [[Vector2.ZERO, Vector2(7, 3)], [Vector2(1.5, -2), Vector2(3.6, 3.2)]]:
		var points: Array[Vector2] = []
		for i in 12:
			points.append(at + puff[0] + Vector2.from_angle(TAU * i / 12.0) * puff[1])
		_shape(points, Color("eef6f2"))


func _pine(foot: Vector2, tall: float, color: Color) -> void:
	_shape([foot + Vector2(-1.3, 0), foot + Vector2(1.3, 0), foot + Vector2(1.3, -tall * 0.2), foot + Vector2(-1.3, -tall * 0.2)], BARK)
	for layer: Vector2 in [Vector2(0.12, 0.36), Vector2(0.38, 0.28), Vector2(0.62, 0.19)]:
		var low := foot - Vector2(0, tall * layer.x)
		var top := low - Vector2(0, tall * 0.4)
		_shape([low - Vector2(tall * layer.y, 0), top, low - Vector2(0, 1)], _shade(color, 0.1))
		_shape([low + Vector2(tall * layer.y, 0), top, low - Vector2(0, 1)], _shade(color, -0.15))


func _shape(points: Array, color: Color) -> void:
	var corners := PackedVector2Array(points)
	if _frame.is_empty():
		draw_colored_polygon(corners, color)
		return
	for piece in Geometry2D.intersect_polygons(corners, _frame):
		# Leave out slivers, which Godot can't draw.
		if not Geometry2D.triangulate_polygon(piece).is_empty():
			draw_colored_polygon(piece, color)


func _shadow(points: PackedVector2Array) -> void:
	for down: float in [2.0, 4.0]:
		var moved := PackedVector2Array()
		for p in points:
			moved.append(p + Vector2(0, down))
		draw_colored_polygon(moved, Color(SHADOW, 0.22))


func _ring(r: float, corners: int, start: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i in corners:
		points.append(Vector2.from_angle(start + TAU * i / corners) * r)
	return points


static func _shade(color: Color, by: float) -> Color:
	return color.lightened(by) if by > 0.0 else color.darkened(-by)


# Looks up a value between the two nearest lines of a table.
static func _between(table: Array, at: float) -> Variant:
	var next := 1
	while next < table.size() - 1 and at > table[next][0]:
		next += 1
	return lerp(table[next - 1][1], table[next][1], clampf(inverse_lerp(table[next - 1][0], table[next][0], at), 0.0, 1.0))


static func _color(table: Array, at: float) -> Color:
	return _between(table, at)
