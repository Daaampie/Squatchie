extends SceneTree
## Plays a day at the camp with a pretend thumb: chop, stack, light the fire, and
## let the evening, the night and a new morning come.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_camp_life.gd

var _failed := 0
var _guy: Player
var _button: ActionButton
var _daylight: Daylight


func _initialize() -> void:
	_run()


func _run() -> void:
	SaveGame.file = ""
	var main: Node3D = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	_guy = main.get_node("Player")
	_button = main.get_node("UI/ActionButton")
	_daylight = main.get_node("Daylight")
	var camp := main.get_node("RiverBend/Camp")
	var fire: Spot = camp.get_node("Campfire")
	var rack: WoodRack = camp.get_node("WoodRack/Spot")
	var tree := main.get_node("RiverBend/Forest").get_children().filter(func(n: Node3D) -> bool:
		return n.name.begins_with("PineSmall") and n.position.distance_to(Vector3(21, 0, 55.1)) < 0.5)[0] as Node3D

	await _wait(3)
	_check("the game starts in a foggy morning", _daylight.part == Daylight.Part.MORNING and _dew() > 0.9)
	_daylight.time = Daylight.DAY + 1.0
	await _put(Vector3(12.5, 0, 61))
	_check("the day looks like in the main scene", is_equal_approx(main.get_node("Sun").light_energy, 1.85) and _dew() == 0.0)
	_check("no button away from everything", _button.spot == null)
	await _put(Vector3(15.2, 0, 56.0))
	_check("the fire asks for wood", _button.spot == fire and not fire.can_use(_guy))
	await _press(5)
	_check("and can't be lit yet", not fire.lit and not _guy.is_busy())

	await _put(Vector3(20, 0, 55.6))
	_check("the button shows the tree", _button.spot == tree.get_node("Spot"))
	_check("the axe is away", not _axe())
	await _press(3)
	_check("one tap swings the axe", _guy.is_busy() and _axe())
	_joystick(Vector2(-1, 0))
	await _wait(30)
	_joystick(Vector2.ZERO)
	_check("he stays at the tree during a swing", _guy.position.distance_to(Vector3(21, 0, 55.1)) < 1.3)
	await _wait(60)
	_check("one tap is one swing", not _guy.is_busy() and not _axe())
	_check("he faces the tree", _guy.get_node("Body").global_basis.z.dot(_guy.position.direction_to(tree.position)) > 0.95)
	await _press(190)
	await _wait(200)
	_check("holding the button fells the tree", _guy.bag.count(Items.WOOD) == 3 and not tree.get_node("Model").visible)
	_check("he can't chop it again", _button.spot == null)

	await _put(Vector3(8.4, 0, 57.8))
	_check("the button shows the wood rack", _button.spot == rack)
	await _press(5)
	await _wait(180)
	_check("he stacks the wood", _guy.bag.count(Items.WOOD) == 0 and rack.wood == 3)

	await _put(Vector3(15.2, 0, 56.0))
	_check("the fire can use the stacked wood", fire.can_use(_guy))
	await _press(5)
	await _wait(180)
	_check("he lights the fire", fire.lit and rack.wood == 0)
	_check("it stays day, and the fire burns on", _daylight.part == Daylight.Part.DAY and not fire.can_use(_guy))
	_daylight.time = Daylight.EVENING - 0.5
	await _wait(60)
	_check("the evening comes by itself", _daylight.part == Daylight.Part.EVENING)
	_daylight.time = Daylight.NIGHT - 0.5
	await _wait(60)
	_check("then it is night", _daylight.is_night() and not main.get_node("Sun").visible and main.get_node("Moon").visible)
	await _press(5)
	await _wait(60 * 6)
	_check("he can wait for the morning", _daylight.part == Daylight.Part.MORNING and not fire.lit and not _guy.is_busy())
	_check("the sun is back", main.get_node("Sun").visible and not main.get_node("Moon").visible and not main.get_node("UI/Fade").visible)
	_check("the tree is back", tree.get_node("Model").visible and is_equal_approx(tree.get_node("Model").scale.y, 1.0))

	# Left alone again, so nothing hangs around.
	await _put(Vector3(20, 0, 55.6))
	await _press(250)
	await _wait(200)
	_check("and he can chop it again", _guy.bag.count(Items.WOOD) == 3)

	# A night without doing anything.
	_daylight.time = Daylight.WHOLE_DAY - 0.5
	await _wait(60)
	_check("the morning also comes by itself", _daylight.time < 1.0)
	await _wait(200)
	_check("with new trees", tree.get_node("Model").visible)

	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


func _dew() -> float:
	return _daylight.look_at_time(_daylight.time).dew


func _axe() -> bool:
	return _guy.get_node("Body/Guy").find_child("axe", true, false).visible


func _put(at: Vector3) -> void:
	_guy.position = at
	_guy.velocity = Vector3.ZERO
	_guy.reset_physics_interpolation()
	await _wait(5)


func _press(frames: int) -> void:
	_touch(_button.global_position + _button.size / 2.0, true)
	await _wait(frames)
	_touch(_button.global_position + _button.size / 2.0, false)
	await _wait(2)


func _joystick(push: Vector2) -> void:
	(_guy.joystick as Joystick).push = push


func _touch(at: Vector2, pressed: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = 1
	event.position = root.get_final_transform() * at
	event.pressed = pressed
	Input.parse_input_event(event)


func _wait(frames: int) -> void:
	for i in frames:
		await physics_frame


func _check(what: String, passed: bool) -> void:
	print(("ok    " if passed else "FAIL  ") + what)
	if not passed:
		_failed += 1
