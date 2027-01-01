class_name SettingsMenu
extends Control
## The gear in the corner and the wooden board it opens. The game waits while it is
## open. The phone remembers what the player picks.

const FILE := "user://settings.cfg"

@export var clock: DayClock

const BOARD := Vector2(1040, 380)
const CARD := Vector2(228, 200)
const GEAR_AT := Vector2(84, 68)
const GEAR_SIZE := 34.0
const YELLOW := Color("f0b53c")
## In the menu, a whole day goes by in this many seconds.
const DAY_IN_MENU := 16.0

var is_open := false

var _clocks: Array[DayClock] = []


func _ready() -> void:
	# Android's back button closes the menu first, and only then the game.
	get_tree().quit_on_go_back = false
	var saved := ConfigFile.new()
	saved.load(FILE)
	clock.kind = clampi(saved.get_value("screen", "clock", 0), 0, ClockFace.NAMES.size() - 1) as ClockFace.Kind
	for kind: ClockFace.Kind in ClockFace.Kind.values():
		var example := DayClock.new()
		example.kind = kind
		example.pause = 0.04
		example.mouse_filter = MOUSE_FILTER_IGNORE
		example.scale = Vector2.ONE * 0.84
		example.position = Vector2(CARD.x / 2.0 - 6.0, 0)
		# Like on the real screen, only the part below the top edge shows.
		var window := Control.new()
		window.clip_contents = true
		window.mouse_filter = MOUSE_FILTER_IGNORE
		window.size = CARD - Vector2(12, 60)
		window.hide()
		window.add_child(example)
		add_child(window)
		_clocks.append(example)


func _process(delta: float) -> void:
	if is_open:
		queue_redraw()
		for i in _clocks.size():
			_window(i).position = _card(i).position + Vector2(6, 6)
			_clocks[i].part_of_day = fmod(_clocks[i].part_of_day + delta / DAY_IN_MENU, 1.0)


# It looks at the touches itself, because buttons only listen to the first finger,
# and that one is often on the joystick.
func _input(event: InputEvent) -> void:
	var touch := event as InputEventScreenTouch
	var pressed := touch != null and touch.pressed and not touch.canceled
	if is_open:
		if pressed:
			_press(touch.position)
		get_viewport().set_input_as_handled()
	elif pressed and touch.position.distance_to(GEAR_AT) < GEAR_SIZE * 1.5:
		open()
		get_viewport().set_input_as_handled()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if is_open:
			close()
		else:
			get_tree().quit()


func open() -> void:
	is_open = true
	get_tree().paused = true
	for i in _clocks.size():
		_window(i).show()
		_clocks[i].part_of_day = clock.part_of_day


func close() -> void:
	is_open = false
	get_tree().paused = false
	for i in _clocks.size():
		_window(i).hide()
	queue_redraw()


func _press(at: Vector2) -> void:
	for i in _clocks.size():
		if _card(i).has_point(at):
			clock.kind = i as ClockFace.Kind
			var saved := ConfigFile.new()
			saved.load(FILE)
			saved.set_value("screen", "clock", i)
			saved.save(FILE)
			return
	if at.distance_to(_cross()) < 48.0 or not _board().has_point(at):
		close()


func _window(i: int) -> Control:
	return _clocks[i].get_parent()


func _board() -> Rect2:
	return Rect2((size - BOARD) / 2.0 + Vector2(0, 20), BOARD)


func _card(i: int) -> Rect2:
	var gap := (BOARD.x - 48.0 - CARD.x * 4.0) / 3.0
	return Rect2(_board().position + Vector2(24 + i * (CARD.x + gap), 146), CARD)


func _cross() -> Vector2:
	return _board().position + Vector2(BOARD.x - 52, 48)


func _draw() -> void:
	if not is_open:
		_draw_gear()
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.04, 0.06, 0.07, 0.6))
	_draw_board()
	var corner := _board().position
	_write("Settings", corner + Vector2(36, 62), 46, ClockFace.CREAM)
	_write("Clock", corner + Vector2(36, 122), 32, YELLOW)
	for i in _clocks.size():
		_draw_card(i)
	var cross := _cross()
	draw_circle(cross + Vector2(0, 3), 26.0, ClockFace.SHADOW, true, -1.0, true)
	draw_circle(cross, 26.0, ClockFace.RED, true, -1.0, true)
	for way: Vector2 in [Vector2(9, 9), Vector2(9, -9)]:
		draw_line(cross - way, cross + way, ClockFace.CREAM, 6.0, true)


func _draw_gear() -> void:
	draw_circle(GEAR_AT, GEAR_SIZE, Color(ActionButton.INK, 0.5), true, -1.0, true)
	var teeth := PackedVector2Array()
	for i in 32:
		teeth.append(GEAR_AT + Vector2.from_angle(TAU * (i + 0.5) / 32.0) * (20.0 if i % 4 < 2 else 14.5))
	draw_colored_polygon(teeth, Color(ClockFace.CREAM, 0.9))
	draw_circle(GEAR_AT, 6.5, Color("4a3f38"), true, -1.0, true)


# Five planks, each a little different.
func _draw_board() -> void:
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


func _draw_card(i: int) -> void:
	var picked := clock.kind == i
	var card := _card(i)
	var box := StyleBoxFlat.new()
	box.bg_color = Color("2c3f38") if picked else Color(ClockFace.INK, 0.55)
	box.set_corner_radius_all(18)
	box.border_color = YELLOW
	box.set_border_width_all(5 if picked else 0)
	draw_style_box(box, card)
	var words := ClockFace.NAMES[i]
	var wide := get_theme_default_font().get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 27).x
	_write(words, Vector2(card.get_center().x - wide / 2.0, card.end.y - 24), 27, YELLOW if picked else ClockFace.CREAM)


func _write(words: String, at: Vector2, high: int, color: Color) -> void:
	var font := get_theme_default_font()
	draw_string_outline(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, high, 8, Color(ClockFace.INK, 0.8))
	draw_string(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, high, color)
