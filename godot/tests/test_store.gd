extends SceneTree
## Walks into Bass Squatch and out again with a pretend thumb, and bumps into
## everything in the shop.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_store.gd

var _failed := 0
var _guy: Player
var _button: ActionButton


func _initialize() -> void:
	_run()


func _run() -> void:
	var main: Node3D = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	_guy = main.get_node("Player")
	_button = main.get_node("UI/ActionButton")
	var visit: StoreVisit = main.get_node("StoreInside")
	var map: Node3D = main.get_node("RiverBend")
	var door: Spot = map.get_node("Places/Store/Door")
	var camera: FollowCamera = main.get_node("Camera")
	var sun: Light3D = main.get_node("Sun")
	await _wait(3)
	(main.get_node("Daylight") as Daylight).time = Daylight.DAY + 1.0

	await _put(door.to_global(Vector3(0, 0.05, 4)))
	_check("no door button from across the street", _button.spot == null)
	_joystick(Vector2(0, -1))
	await _wait(150)
	_joystick(Vector2.ZERO)
	await _wait(5)
	_check("the steps stop him in front of the door", door.to_local(_guy.global_position).z > 0.2 and _button.spot == door)
	await _press(5)
	_check("he can't walk while the screen goes dark", _guy.is_busy())
	await _wait(70)
	_check("he is inside", visit.is_inside and visit.to_local(_guy.global_position).distance_to(Vector3(0, 0, 2.7)) < 0.2 and not _guy.is_busy())
	_check("only the room is drawn", visit.get_node("Room").visible and not map.visible and not sun.visible)
	_check("the camera looks into the room", absf(visit.to_local(camera.global_position).x) < 1.0 and camera.rotation_degrees.x > -40.0 and camera.environment != null)
	_check("the screen is light again", not main.get_node("UI/Fade").visible)
	_check("the button goes out again", _button.spot == visit.get_node("Door"))

	# He walks at every piece of furniture, from the middle of the shop, and around.
	var body: Node3D = visit.get_node("Body")
	var stuck := 0
	for shape: CollisionShape3D in body.get_children():
		if shape.name == "Floor":
			continue
		await _put(visit.to_global(Vector3(0, 0.05, 0.6)))
		var way := shape.position - Vector3(0, 0, 0.6)
		_joystick(Vector2(way.x, way.z).normalized())
		await _wait(150)
		_joystick(Vector2.ZERO)
		var at := visit.to_local(_guy.global_position)
		if absf(at.x) > 6.0 or absf(at.z) > 3.6 or absf(at.y) > 0.1:
			stuck += 1
			print("      wrong place at ", shape.name, ": ", at)
	_check("nothing lets him through, and he stays on the floor", stuck == 0)
	for goal: Vector3 in [Vector3(4.3, 0, -0.8), Vector3(-4.3, 0, -1.6), Vector3(0, 0, -1.9), Vector3(4.2, 0, 2.7), Vector3(-4.3, 0, 3.3)]:
		_check("he can stand at %s" % goal, _free(visit.to_global(goal)))

	await _put(visit.to_global(Vector3(0, 0.05, 3.0)))
	await _press(5)
	await _wait(70)
	_check("he is outside, in front of the steps", not visit.is_inside and door.to_local(_guy.global_position).length() < 1.2)
	_check("the map and the sun are back", map.visible and sun.visible and camera.environment == null)
	_check("the camera follows him again", absf(camera.global_position.x - _guy.global_position.x) < 0.2 and is_equal_approx(camera.rotation_degrees.x, -45.0))
	_joystick(Vector2(1, 0))
	await _wait(60)
	_joystick(Vector2.ZERO)
	_check("and he can walk on", _guy.global_position.distance_to(door.global_position) > 2.0)
	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


func _free(at: Vector3) -> bool:
	var ask := PhysicsShapeQueryParameters3D.new()
	var round := CylinderShape3D.new()
	round.radius = 0.36
	round.height = 1.0
	ask.shape = round
	ask.transform.origin = at + Vector3(0, 0.9, 0)
	ask.exclude = [_guy.get_rid()]
	return _guy.get_world_3d().direct_space_state.intersect_shape(ask, 1).is_empty()


func _put(at: Vector3) -> void:
	_guy.global_position = at
	_guy.velocity = Vector3.ZERO
	await _wait(12)


func _press(frames: int) -> void:
	var middle := _button.global_position + _button.size / 2.0
	_touch(1, middle, true)
	await _wait(frames)
	_touch(1, middle, false)
	await _wait(1)


func _joystick(push: Vector2) -> void:
	(_guy.joystick as Joystick).push = push


func _touch(finger: int, at: Vector2, pressed: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = finger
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
