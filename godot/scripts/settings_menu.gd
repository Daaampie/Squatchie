class_name SettingsMenu
extends WoodenMenu
## The gear in the corner and the board it opens. The phone remembers what the
## player picks.

const FILE := "user://settings.cfg"

@export var clock: DayClock

const CARD := Vector2(228, 200)
const GEAR_AT := Vector2(84, 68)
const GEAR_SIZE := 34.0
## In the menu, a whole day goes by in this many seconds.
const DAY_IN_MENU := 16.0

# He taps "Start over" twice, so it never goes by accident.
var _sure := false

var _clocks: Array[DayClock] = []


func _ready() -> void:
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


func _input(event: InputEvent) -> void:
	if current:
		super(event)
		return
	var touch := event as InputEventScreenTouch
	if touch and touch.pressed and not touch.canceled and touch.position.distance_to(GEAR_AT) < GEAR_SIZE * 1.5 and can_open():
		open()
		get_viewport().set_input_as_handled()


# Android's back button closes the open menu first, and only then the game.
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if current:
			current.close()
		else:
			get_tree().quit()


func open() -> void:
	super()
	_sure = false
	for i in _clocks.size():
		_window(i).show()
		_clocks[i].part_of_day = clock.part_of_day


func close() -> void:
	super()
	for i in _clocks.size():
		_window(i).hide()


func _press(at: Vector2) -> void:
	if _over().has_point(at):
		if _sure:
			close()
			(get_tree().get_first_node_in_group(&"save_game") as SaveGame).start_over.call_deferred()
		_sure = not _sure
		return
	_sure = false
	for i in _clocks.size():
		if _card(i).has_point(at):
			clock.kind = i as ClockFace.Kind
			var saved := ConfigFile.new()
			saved.load(FILE)
			saved.set_value("screen", "clock", i)
			saved.save(FILE)


func _over() -> Rect2:
	return Rect2(Vector2(_board().end.x - 424, _board().position.y + 84), Vector2(400, 52))


func _window(i: int) -> Control:
	return _clocks[i].get_parent()


func _card(i: int) -> Rect2:
	var gap := (_board_size().x - 48.0 - CARD.x * 4.0) / 3.0
	return Rect2(_board().position + Vector2(24 + i * (CARD.x + gap), 146), CARD)


func _draw() -> void:
	if not is_open:
		_draw_gear()
		return
	_draw_menu("Settings")
	_write("Clock", _board().position + Vector2(36, 122), 32, YELLOW)
	var over := _over()
	_draw_box(over, _sure)
	_write_middle("Really? Tap again to start over" if _sure else "Start over from day 1", over.get_center() + Vector2(0, 9), 26, YELLOW if _sure else ClockFace.CREAM)
	for i in _clocks.size():
		var card := _card(i)
		var picked := clock.kind == i
		_draw_box(card, picked)
		_write_middle(ClockFace.NAMES[i], Vector2(card.get_center().x, card.end.y - 24), 27, YELLOW if picked else ClockFace.CREAM)


func _draw_gear() -> void:
	draw_circle(GEAR_AT, GEAR_SIZE, Color(ActionButton.INK, 0.5), true, -1.0, true)
	var teeth := PackedVector2Array()
	for i in 32:
		teeth.append(GEAR_AT + Vector2.from_angle(TAU * (i + 0.5) / 32.0) * (20.0 if i % 4 < 2 else 14.5))
	draw_colored_polygon(teeth, Color(ClockFace.CREAM, 0.9))
	draw_circle(GEAR_AT, 6.5, Color("4a3f38"), true, -1.0, true)
