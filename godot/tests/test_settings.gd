extends SceneTree
## Opens the settings with a pretend thumb, and picks every clock and both speeds.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_settings.gd

var _failed := 0
var _main: Node3D
var _menu: SettingsMenu


func _initialize() -> void:
	_run()


func _run() -> void:
	# Keep the choice of whoever runs this on their own computer.
	var before := FileAccess.get_file_as_bytes(SettingsMenu.FILE) if FileAccess.file_exists(SettingsMenu.FILE) else PackedByteArray()
	DirAccess.remove_absolute(SettingsMenu.FILE)
	await _start()
	var clock: DayClock = _main.get_node("UI/DayClock")
	var joystick: Joystick = _main.get_node("UI/Joystick")
	_check("the tree slice is the first clock", clock.kind == ClockFace.Kind.TREE_SLICE)
	_touch(0, Vector2(300, 400), true)
	await _wait(2)
	_drag(0, Vector2(400, 400))
	await _wait(5)
	_check("he walks", joystick.push.x > 0.5)
	await _tap(SettingsMenu.GEAR_AT)
	_check("the gear opens the menu, also with a thumb on the joystick", _menu.is_open and paused)
	_check("and he stops", joystick.push == Vector2.ZERO)
	var daylight: Daylight = _main.get_node("Daylight")
	var time := daylight.time
	for kind in [1, 2, 3, 0, 2]:
		await _tap(_menu._card(kind).get_center())
		await _wait(8)
		_check("%s can be picked" % ClockFace.NAMES[kind], clock.kind == kind and _menu.is_open)
	_check("the game draws 60 pictures per second at first", Engine.max_fps == FrameLimit.LIMIT)
	for speed: Array in [[1, 0], [0, FrameLimit.LIMIT], [1, 0]]:
		await _tap(_menu._speed(speed[0]).get_center())
		_check("%s can be picked" % SettingsMenu.SPEEDS[speed[0]], Engine.max_fps == speed[1] and _menu.is_open)
	await _tap(_menu._meter_box().get_center())
	_check("the speed meter goes on", _menu._meter.visible)
	await _wait(40)
	_check("and shows the speed", _menu._meter.text.contains("fps"))
	_check("and the clock stays the same", clock.kind == ClockFace.Kind.SKY_PATH)
	_check("time waits while the menu is open", daylight.time == time)
	_touch(0, Vector2(300, 400), false)
	await _tap(_menu._cross())
	_check("the cross closes it", not _menu.is_open and not paused)
	_check("and he stands still", joystick.push == Vector2.ZERO)
	await _tap(SettingsMenu.GEAR_AT)
	_menu.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	_check("Android's back button closes it too", not _menu.is_open and not paused)
	await _tap(SettingsMenu.GEAR_AT)
	await _tap(Vector2(20, 700))
	_check("a tap next to the board closes it", not _menu.is_open and joystick.push == Vector2.ZERO)

	# The times to look at, for test apps.
	daylight.time = 200.0
	var day := daylight.day
	for i in SettingsMenu.TIMES.size():
		await _tap(SettingsMenu.GEAR_AT)
		await _tap(_menu._time(i).get_center())
		await _wait(30)
		_check("%s can be looked at, and time stands still" % SettingsMenu.TIMES.keys()[i], daylight.time == SettingsMenu.TIMES.values()[i] and not paused)
	_check("the fire and the tent know that it is night", daylight.is_night())
	_check("the saved game keeps the real time and day", absf(daylight.save_state().time - 200.0) < 0.5 and daylight.save_state().day == day)
	await _tap(SettingsMenu.GEAR_AT)
	await _tap(_menu._time(3).get_center())
	_check("a second tap brings the real time back", not daylight.held and absf(daylight.time - 200.0) < 0.5 and daylight.day == day)
	daylight.hold(750.0)
	daylight.skip_to_morning(_main.get_node("Player"))
	await _wait(100)
	_check("sleeping just starts the next day", not daylight.held and daylight.day == day + 1 and daylight.time < 5.0)
	await _wait(300)

	var face := ClockFace.new()
	for at: Array in [[0.0, "06:00"], [0.35, "13:10"], [0.7, "20:50"], [0.99, "05:40"]]:
		face.part_of_day = at[0]
		_check("the time is right at %s" % at[1], face.time_text() == at[1])
	face.free()

	_main.queue_free()
	await _wait(3)
	Engine.max_fps = FrameLimit.LIMIT
	await _start()
	_check("the game remembers the clock", (_main.get_node("UI/DayClock") as DayClock).kind == ClockFace.Kind.SKY_PATH)
	_check("and the speed", Engine.max_fps == 0)
	DirAccess.remove_absolute(SettingsMenu.FILE)
	if before:
		FileAccess.open(SettingsMenu.FILE, FileAccess.WRITE).store_buffer(before)
	# With smoothing on, he rushed for a moment when the fps suddenly went up.
	_check("the game never runs faster than the clock", not OS.delta_smoothing and Engine.max_physics_steps_per_frame <= 3)
	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


func _start() -> void:
	SaveGame.file = ""
	_main = load("res://scenes/main.tscn").instantiate()
	root.add_child(_main)
	_menu = _main.get_node("UI/Settings")
	await _wait(5)


func _tap(at: Vector2) -> void:
	_touch(1, at, true)
	await _wait(2)
	_touch(1, at, false)
	await _wait(2)


func _touch(finger: int, at: Vector2, pressed: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = finger
	event.position = root.get_final_transform() * at
	event.pressed = pressed
	Input.parse_input_event(event)


func _drag(finger: int, at: Vector2) -> void:
	var event := InputEventScreenDrag.new()
	event.index = finger
	event.position = root.get_final_transform() * at
	Input.parse_input_event(event)


func _wait(frames: int) -> void:
	for i in frames:
		await physics_frame


func _check(what: String, passed: bool) -> void:
	print(("ok    " if passed else "FAIL  ") + what)
	if not passed:
		_failed += 1
