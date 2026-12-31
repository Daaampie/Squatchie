extends SceneTree
## Plays the game with pretend thumbs and checks what the player does.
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
	_put(Vector3(12.5, 0, 62.4))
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

	# Straight into the side of the car.
	_touch(0, Vector2(300, 400), false)
	_put(Vector3(17, 0, 58.6))
	await _push_for(Vector2(1, 0), 90)
	_check("the car blocks you", _player.position.x > 18.0 and _player.position.x < 20.5)
	_check("and you stay on the ground", absf(_player.position.y) < 0.1)

	_check("you can walk from the tent to the end of the path", await _walk(
			[Vector2(12.2, 55.4), Vector2(13.6, 54.6), Vector2(13.7, 50.2), Vector2(13.4, 47.5), Vector2(10.3, 45.2), Vector2(10.7, 43)]))
	_check("you can walk through the woods to the berries", await _walk(
			[Vector2(17, 51.6), Vector2(21.5, 50.2), Vector2(24.2, 48.6), Vector2(24.6, 45)]))
	_check("you can walk from the camp over the stones to the store", await _walk(
			[Vector2(10.8, 43), Vector2(10.8, 41.5), Vector2(13.4, 38), Vector2(17, 35), Vector2(21.5, 32.8), Vector2(28, 29), Vector2(34, 27.1),
			Vector2(37.3, 28.4), Vector2(41.6, 30.4), Vector2(47, 32), Vector2(53, 34.2), Vector2(57.4, 33.6), Vector2(60, 35.5), Vector2(61.6, 40),
			Vector2(58, 46), Vector2(58.8, 51.6), Vector2(66, 53.2)]))
	_check("you can walk back along the road and over the bridge", await _walk(
			[Vector2(66, 54), Vector2(60, 53.6), Vector2(47, 54.4), Vector2(40, 57.6), Vector2(27.5, 60), Vector2(18, 61), Vector2(13, 59.5)]))
	_check("you can walk to the rockslide", await _walk([Vector2(13.4, 38), Vector2(7.5, 31), Vector2(9, 24.5), Vector2(10.6, 22.4)]))
	_check("you can walk to the fallen tree", await _walk([Vector2(60, 35.5), Vector2(66, 29), Vector2(73, 25.5), Vector2(75.6, 22)]))
	_check("you can walk to the brambles", await _walk([Vector2(61.8, 40), Vector2(68, 39.5), Vector2(76, 41.8), Vector2(81, 41.2)]))

	var wet := 0
	for bank: Vector2 in [Vector2(29.5, 39), Vector2(33, 44), Vector2(42, 59), Vector2(36, 24)]:
		for from_z: float in [-1.0, 0.0, 1.0]:
			_put(Vector3(bank.x, 0, bank.y + from_z))
			await _push_for(Vector2.RIGHT, 100)
			wet += int(_player.position.x > 48.0)
	_check("the river stops you", wet == 0)
	# He may slide along the stones to the other side, but never off them.
	var furthest := 0.0
	for way: Vector2 in [Vector2.UP, Vector2.DOWN]:
		_put(Vector3(38, 0, 28.6))
		_touch(0, Vector2(300, 400), true)
		_drag(0, Vector2(300, 400) + way * _joystick.radius)
		for i in 60:
			await physics_frame
			if _player.position.x > 35.5 and _player.position.x < 40.0:
				furthest = maxf(furthest, absf(_player.position.z - 27.4 - (_player.position.x - 35.1) * 0.445))
		_touch(0, Vector2(300, 400), false)
	_check("you can't fall off the stepping stones", furthest < 1.1)

	var inside := Rect2(1, 18.5, 83, 44.5)
	var outside := 0
	for from: Vector2 in [Vector2(80, 51), Vector2(10.6, 22.4), Vector2(75.6, 22), Vector2(81, 41.2), Vector2(12.5, 61), Vector2(4, 58.5)]:
		for way: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			_put(Vector3(from.x, 0, from.y))
			await _push_for(way, 110)
			if not inside.has_point(Vector2(_player.position.x, _player.position.z)):
				print("      outside from ", from, " going ", way)
				outside += 1
	_check("you stay inside the map", outside == 0)

	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


func _put(at: Vector3) -> void:
	_player.position = at
	_player.velocity = Vector3.ZERO
	_player.reset_physics_interpolation()


func _push_for(way: Vector2, frames: int) -> void:
	_touch(0, Vector2(300, 400), true)
	_drag(0, Vector2(300, 400) + way * _joystick.radius)
	await _wait(frames)
	_touch(0, Vector2(300, 400), false)


# Runs from point to point. False if he gets stuck on the way.
func _walk(points: Array[Vector2]) -> bool:
	_put(Vector3(points[0].x, 0, points[0].y))
	_touch(0, Vector2(300, 400), true)
	for point in points.slice(1):
		var tries := 0
		while true:
			var here := Vector2(_player.position.x, _player.position.z)
			if here.distance_to(point) < 0.4:
				break
			tries += 1
			if tries > 200:
				print("      stuck at ", here, " on the way to ", point)
				_touch(0, Vector2(300, 400), false)
				return false
			_drag(0, _joystick._center + here.direction_to(point) * _joystick.radius)
			await _wait(2)
	_touch(0, Vector2(300, 400), false)
	return true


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
