extends SceneTree
## Plays chapter 1 with pretend thumbs and checks what the player does.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_walking.gd

var _failed := 0
var _player: CharacterBody3D
var _joystick: Joystick


func _initialize() -> void:
	_run()


func _run() -> void:
	var main: Node3D = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	_player = main.get_node("Player")
	_joystick = main.get_node("UI/Joystick")
	await _wait(10)

	_touch(0, Vector2(300, 400), true)
	_drag(0, Vector2(305, 400))
	await _wait(20)
	_check("a resting thumb does nothing", _speed() < 0.01)

	_drag(0, Vector2(300, 400) + Vector2(0.4, 0) * _joystick.radius)
	await _wait(40)
	_check("a small push walks", absf(_speed() - _player.walk_speed) < 0.05)
	_check("pushing right goes right", _player.velocity.x > 0.0 and absf(_player.velocity.z) < 0.01)

	_drag(0, Vector2(300, 400) + Vector2(0, -1) * _joystick.radius)
	await _wait(40)
	_check("a full push runs", absf(_speed() - _player.run_speed) < 0.05)
	_check("pushing up goes away from the camera", _player.velocity.z < 0.0)

	_touch(1, Vector2(1000, 400), true)
	_drag(1, Vector2(900, 600))
	_touch(1, Vector2(900, 600), false)
	await _wait(10)
	_check("the right thumb changes nothing", absf(_speed() - _player.run_speed) < 0.05)

	await _wait(300)
	_check("the logs keep you inside", _player.position.z > -16.0 and _player.position.z < -14.0)

	# Far past the edge, then back by a bit more than one radius.
	_drag(0, Vector2(300, 100))
	await _wait(2)
	_drag(0, Vector2(300, 100 + _joystick.radius * 1.5))
	await _wait(5)
	_check("turning around takes a small movement", _joystick.push.y > 0.4)

	_touch(0, Vector2(300, 400), false)
	await _wait(30)
	_check("letting go stops", _speed() < 0.01)

	_touch(0, Vector2(1000, 400), true)
	_drag(0, Vector2(1100, 400))
	await _wait(20)
	_check("no joystick on the right half", _speed() < 0.01)
	_touch(0, Vector2(1100, 400), false)

	_touch(0, Vector2(300, 400), true)
	_drag(0, Vector2(400, 400))
	await _wait(10)
	_joystick.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	await _wait(30)
	_check("leaving the app stops", _speed() < 0.01)

	# Straight into Rock1 from the south.
	_player.position = Vector3(-4, 0, 1)
	_touch(0, Vector2(300, 400), false)
	_touch(0, Vector2(300, 400), true)
	_drag(0, Vector2(300, 250))
	var closest := INF
	var rock := Vector3(-4, 0, -3)
	for i in 90:
		await physics_frame
		closest = minf(closest, _player.position.distance_to(rock))
	_check("the rock blocks you", closest > 0.9 and closest < 1.6)
	_check("and you stay on the ground", absf(_player.position.y) < 0.1)

	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


func _wait(frames: int) -> void:
	for i in frames:
		await physics_frame


func _speed() -> float:
	return Vector2(_player.velocity.x, _player.velocity.z).length()


# Positions are in the game's own 1280 wide screen. The transform turns them into
# window pixels, because without a screen the window is only 64 pixels wide.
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


func _check(what: String, passed: bool) -> void:
	print(("ok    " if passed else "FAIL  ") + what)
	if not passed:
		_failed += 1
