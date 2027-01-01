extends SceneTree
## Plays the game with pretend thumbs and checks what the player does.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_walking.gd

var _failed := 0
var _player: CharacterBody3D
var _joystick: Joystick


func _initialize() -> void:
	_run()


func _run() -> void:
	SaveGame.file = ""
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

	_check("he stands still", _pose(&"Moving/blend_amount") == 0.0)

	_drag(0, Vector2(300, 400) + Vector2(0.4, 0) * _joystick.radius)
	await _wait(40)
	_check("a small push walks", absf(_speed() - _player.walk_speed) < 0.05)
	_check("he walks", _pose(&"Moving/blend_amount") == 1.0 and _pose(&"Pace/blend_position") < 0.05)
	_check("pushing right goes right", _player.velocity.x > 0.0 and absf(_player.velocity.z) < 0.01)

	_drag(0, Vector2(300, 400) + Vector2(0, -1) * _joystick.radius)
	await _wait(40)
	_check("a full push runs", absf(_speed() - _player.run_speed) < 0.05)
	_check("he runs", _pose(&"Pace/blend_position") > 0.95)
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

	# Over the whole width of the bridge, both ways.
	_touch(0, Vector2(300, 400), false)
	for z: float in [53.0, 53.7, 54.6, 55.5, 56.0]:
		_put(Vector3(74.5, 0.05, z + 0.3))
		await _push_for(Vector2(1, -0.054), 200)
		_check("he runs over the bridge at %s" % z, _player.position.x > 88.5 and absf(_player.position.y) < 0.1)
	_put(Vector3(88.5, 0.05, 52.7))
	await _push_for(Vector2(-1, 0.054), 200)
	_check("and back again, along the rail", _player.position.x < 74.5)
	# Against the rails, and around the ends of the bridge into the river.
	for from: Vector3 in [Vector3(80, 0.05, 54), Vector3(84, 0.05, 54), Vector3(75.0, 0.05, 50.5), Vector3(87.8, 0.05, 50.5)]:
		_put(from)
		await _push_for(Vector2(0, -1) if from.z > 52 else Vector2(signf(81.4 - from.x), 0.1), 120)
		# The shore itself is fine.
		_check("he stays out of the water, from %s" % from, _player.position.y > -1.4)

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
			[Vector2(10.8, 43), Vector2(10.8, 41.5), Vector2(13.4, 38), Vector2(13.6, 32), Vector2(10.2, 25), Vector2(16.5, 17), Vector2(22, 14.8),
			Vector2(28, 11.8), Vector2(34, 13.4), Vector2(40, 15), Vector2(45.5, 13.2), Vector2(50, 9.8), Vector2(57, 9.4), Vector2(63.2, 12.3),
			Vector2(68.8, 15.8), Vector2(72, 17.6), Vector2(77, 16.6), Vector2(82, 14), Vector2(88, 14.4), Vector2(94, 12.9), Vector2(100, 13.6),
			Vector2(106, 18), Vector2(109, 23), Vector2(112, 28), Vector2(107.5, 36), Vector2(104.6, 44.5), Vector2(105.6, 51.2), Vector2(113, 53.4)]))
	_check("you can walk back along the road and over the bridge", await _walk(
			[Vector2(113, 54.4), Vector2(101, 54), Vector2(87, 54.3), Vector2(76, 54.9), Vector2(58, 55.6), Vector2(45, 58), Vector2(33, 56.8),
			Vector2(27.5, 60), Vector2(18, 61), Vector2(13, 59.5)]))
	_check("you can walk to the rockslide", await _walk([Vector2(16.5, 17), Vector2(13.5, 11), Vector2(9, 6), Vector2(13.4, 0), Vector2(13.8, -6),
			Vector2(8.4, -12), Vector2(9.6, -18), Vector2(10.6, -19.9)]))
	_check("you can walk to the fallen tree", await _walk([Vector2(106, 18), Vector2(111, 11.5), Vector2(117, 8), Vector2(124, 6.4), Vector2(129, 1),
			Vector2(128.4, -6), Vector2(133, -12), Vector2(136.4, -18), Vector2(137, -20.4)]))
	_check("you can walk to the brambles", await _walk([Vector2(112, 28), Vector2(117, 31), Vector2(123, 30.4), Vector2(129, 34), Vector2(135, 34.4),
			Vector2(141, 31), Vector2(143, 30.8)]))

	# Down the slope to the water, and back up.
	_put(Vector3(78, 0, 37.4))
	await _wait(5)
	var top := _player.position.y
	await _push_for(Vector2.LEFT, 10)
	await _push_for(Vector2(-0.8, 0.6), 130)
	var shore := _player.position.y
	_check("you can walk down to the water", top > -0.3 and shore < -0.95 and shore > -1.5)
	await _push_for(Vector2(0.9, -0.4), 130)
	_check("and back up", _player.position.y > -0.2)

	var wet := 0
	for bank: Vector2 in [Vector2(54, 24), Vector2(60, 36), Vector2(66, 48), Vector2(74, 60), Vector2(70, -8), Vector2(80, -20)]:
		for from_z: float in [-1.0, 0.0, 1.0]:
			_put(Vector3(bank.x, 0, bank.y + from_z))
			await _push_for(Vector2.RIGHT, 140)
			wet += int(_player.position.x > bank.x + 9.0)
	_check("the river stops you", wet == 0)
	# He may slide along the stones to the other side, but never off them.
	var furthest := 0.0
	var lowest := 0.0
	var along := Vector2(0.84, 0.54).normalized()
	for way: Vector2 in [Vector2.UP, Vector2.DOWN]:
		_put(Vector3(66, -1.1, 14))
		_touch(0, Vector2(300, 400), true)
		_drag(0, Vector2(300, 400) + way * _joystick.radius)
		for i in 60:
			await physics_frame
			var off := Vector2(_player.position.x - 66, _player.position.z - 14)
			if absf(off.dot(along)) < 2.6:
				furthest = maxf(furthest, absf(off.cross(along)))
				lowest = minf(lowest, _player.position.y)
		_touch(0, Vector2(300, 400), false)
	_check("you can't fall off the stepping stones", furthest < 1.1 and lowest > -1.3)

	var inside := Rect2(1, -24, 145, 87)
	var outside := 0
	for from: Vector2 in [Vector2(142, 51), Vector2(10.6, -19.9), Vector2(137, -20.4), Vector2(143, 31), Vector2(12.5, 61), Vector2(4, 58.5)]:
		for way: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			_put(Vector3(from.x, 0, from.y))
			await _push_for(way, 110)
			if not inside.has_point(Vector2(_player.position.x, _player.position.z)):
				print("      outside from ", from, " going ", way)
				outside += 1
	_check("you stay inside the map", outside == 0)
	_check("nobody can stand in the river", _dry_everywhere(main))

	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


# Finds every spot he can get to from the camp, a quarter meter at a time, and
# compares it with the painted river. Only the bridge and the stones may cross it.
func _dry_everywhere(main: Node3D) -> bool:
	const STEP := 0.25
	var ground: ShaderMaterial = main.get_node("RiverBend/Ground/Mesh").material_override
	var mask: Image = (ground.get_shader_parameter("mask") as Texture2D).get_image()
	var from: Vector2 = ground.get_shader_parameter("mask_from")
	var pixels := Vector2(mask.get_size()) / (ground.get_shader_parameter("mask_size") as Vector2)
	var bridge: Node3D = main.get_node("RiverBend/Places/Bridge")
	var stones := main.get_node("RiverBend/Places").get_children().filter(func(n: Node) -> bool: return n.name.begins_with("StepStone"))

	var shape := CapsuleShape3D.new()
	shape.radius = 0.35
	shape.height = 1.7
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = shape
	query.exclude = [_player.get_rid()]
	var space := _player.get_world_3d().direct_space_state
	var start := Vector2i(Vector2(12.5, 61) / STEP)
	var seen := {start: true}
	var to_do: Array[Vector2i] = [start]
	var wet := 0
	while to_do:
		var spot: Vector2i = to_do.pop_back()
		var at := Vector2(spot) * STEP
		var inside := (mask.get_pixelv(Vector2i((at - from) * pixels)).a - 0.5) * 6.0
		if inside > 0.1:
			var on_bridge := bridge.to_local(Vector3(at.x, 0, at.y))
			var on_stone := stones.any(func(s: Node3D) -> bool: return Vector2(s.position.x, s.position.z).distance_to(at) < 1.5)
			if not on_stone and (absf(on_bridge.x) > 5.6 or absf(on_bridge.z) > 2.6):
				wet += 1
				if wet < 9:
					print("      over the water at ", at)
		for way: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
			var next := spot + way
			if seen.has(next):
				continue
			seen[next] = true
			query.transform.origin = Vector3(next.x * STEP, 0.95, next.y * STEP)
			if space.intersect_shape(query, 1).is_empty():
				to_do.append(next)
	print("      looked at %d spots" % seen.size())
	# He has to be able to reach the small sights too.
	for sight: Vector2 in [Vector2(44, 37), Vector2(40, -6), Vector2(108, -12.5), Vector2(77, 38)]:
		if not seen.has(Vector2i(sight / STEP)):
			print("      can't reach ", sight)
			return false
	return wet == 0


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


# How he moves his body right now.
func _pose(what: StringName) -> float:
	return _player.get_node("AnimationTree").get("parameters/" + what)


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
