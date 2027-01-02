class_name WoodenMenu
extends Control
## A wooden board that lies over the game. The game waits while it is open. The
## settings, the bear-proof box and the notebook extend it.

const YELLOW := Color("f0b53c")

## The menu that is open now, or null. There is never more than one.
static var current: WoodenMenu

var is_open: bool:
	get:
		return current == self


func _exit_tree() -> void:
	if is_open:
		close()


# It looks at the touches itself, because buttons only listen to the first finger,
# and that one is often on the joystick.
func _input(event: InputEvent) -> void:
	if not is_open:
		return
	var touch := event as InputEventScreenTouch
	if touch and touch.pressed and not touch.canceled:
		if touch.position.distance_to(_cross()) < 48.0 or not _board().has_point(touch.position):
			close()
		else:
			_press(touch.position)
	get_viewport().set_input_as_handled()


## False while the screen is dark, because he sleeps or walks through a door. A menu
## would pause the game then, and nobody could see why.
func can_open() -> bool:
	var fade: Fade = get_tree().get_first_node_in_group(&"fade")
	return not fade.is_dark() and not (get_tree().get_first_node_in_group(&"player") as Player).resting


func open() -> void:
	current = self
	get_tree().paused = true
	queue_redraw()


func close() -> void:
	current = null
	get_tree().paused = false
	queue_redraw()


## How big the board is.
func _board_size() -> Vector2:
	return Vector2(1040, 380)


## A finger on the board.
func _press(_at: Vector2) -> void:
	pass


func _board() -> Rect2:
	return Rect2((size - _board_size()) / 2.0 + Vector2(0, 20), _board_size())


func _cross() -> Vector2:
	var board := _board()
	return Vector2(board.end.x - 52, board.position.y + 48)


## Everything that looks the same in every menu.
func _draw_menu(title: String) -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.04, 0.06, 0.07, 0.6))
	_draw_planks()
	_write(title, _board().position + Vector2(36, 62), 46, ClockFace.CREAM)
	draw_cross(_cross())


## The round red button that closes a menu.
func draw_cross(cross: Vector2) -> void:
	draw_circle(cross + Vector2(0, 3), 26.0, ClockFace.SHADOW, true, -1.0, true)
	draw_circle(cross, 26.0, ClockFace.RED, true, -1.0, true)
	for way: Vector2 in [Vector2(9, 9), Vector2(9, -9)]:
		draw_line(cross - way, cross + way, ClockFace.CREAM, 6.0, true)


# Five planks, each a little different.
func _draw_planks() -> void:
	var board := _board()
	draw_rect(Rect2(board.position + Vector2(4, 10), board.size), Color(0, 0, 0, 0.35))
	var ends: Array[float] = [6.0, -5.0, 2.0, -7.0, 4.0]
	var colors: Array[Color] = [Color("8f603c"), Color("835637"), Color("8b5c3a"), Color("7e5234"), Color("875938")]
	var high := board.size.y / 5.0
	for i in 5:
		var y := board.position.y + high * i
		var left := board.position.x - 8.0 + ends[i]
		var right := board.end.x + 8.0 + ends[(i + 2) % 5]
		draw_colored_polygon(PackedVector2Array([Vector2(left, y + 1), Vector2(right - 5, y), Vector2(right, y + 6), Vector2(right - 2, y + high - 2), Vector2(left + 5, y + high - 1), Vector2(left, y + high - 8)]), colors[i])
		draw_line(Vector2(left + 4, y + high - 1), Vector2(right - 4, y + high - 1), Color("5a3a26"), 2.5, true)
		draw_line(Vector2(left + 300 + i * 70, y + high * 0.45), Vector2(left + 470 + i * 90, y + high * 0.5), Color(Color("5a3a26"), 0.45), 2.0, true)
		for x: float in [left + 14.0, right - 14.0]:
			draw_circle(Vector2(x, y + high / 2.0), 3.5, ClockFace.INK, true, -1.0, true)


func _draw_box(box: Rect2, picked: bool) -> void:
	var paint := StyleBoxFlat.new()
	paint.bg_color = Color("2c3f38") if picked else Color(ClockFace.INK, 0.55)
	paint.set_corner_radius_all(18)
	paint.border_color = YELLOW
	paint.set_border_width_all(5 if picked else 0)
	draw_style_box(paint, box)


func _write(words: String, at: Vector2, high: int, color: Color) -> void:
	var font := get_theme_default_font()
	draw_string_outline(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, high, 8, Color(ClockFace.INK, 0.8))
	draw_string(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, high, color)


func _write_middle(words: String, at: Vector2, high: int, color: Color) -> void:
	var wide := get_theme_default_font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, high).x
	_write(words, at - Vector2(wide / 2.0, 0), high, color)
