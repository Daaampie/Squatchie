extends SceneTree
## Walks into Bass Squatch and out again over the porch, and bumps into
## everything in the shop.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_store.gd

var _failed := 0
var _guy: Player
var _button: ActionButton


func _initialize() -> void:
	_run()


func _run() -> void:
	SaveGame.file = ""
	var main: Node3D = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	_guy = main.get_node("Player")
	_button = main.get_node("UI/ActionButton")
	var visit: StoreVisit = main.get_node("StoreInside")
	var map: Node3D = main.get_node("RiverBend")
	var store: Node3D = map.get_node("Places/Store")
	var camera: FollowCamera = main.get_node("Camera")
	var sun: Light3D = main.get_node("Sun")
	await _wait(3)
	(main.get_node("Daylight") as Daylight).time = Daylight.DAY + 1.0

	# Around the porch: only the steps lead up.
	for x: float in [-3.0, 3.0]:
		await _put(store.to_global(Vector3(x, 0.05, 5)))
		_joystick(Vector2(0, -1))
		await _wait(60)
		_joystick(Vector2.ZERO)
		_check("the edge of the porch stops him at %s" % x, store.to_local(_guy.global_position).y < 0.1 and store.to_local(_guy.global_position).z > 3.3)
	await _put(store.to_global(Vector3(0.9, 0.05, 6)))
	_joystick(Vector2(0, -0.5))
	await _wait(105)
	_joystick(Vector2.ZERO)
	await _wait(20)
	var at_porch := store.to_local(_guy.global_position)
	_check("he walks up the steps onto the porch", absf(at_porch.y - 0.315) < 0.05 and at_porch.z < 3.2 and not visit.is_inside)
	for x: float in [-1.0, 1.0]:
		await _put(store.to_global(Vector3(x, 0.35, 2.45)))
		_joystick(Vector2(x, -0.05))
		await _wait(60)
		_joystick(Vector2.ZERO)
		_check("he can walk over the porch, up to the things on it", absf(store.to_local(_guy.global_position).x) > 1.5 and store.to_local(_guy.global_position).y > 0.25)

	await _put(store.to_global(Vector3(0, 0.05, 6)))
	_check("no button for the door", _button.spot == null)
	_joystick(Vector2(0, -1))
	for i in 200:
		await _wait(1)
		if _guy.resting:
			break
	_check("he walks in by himself", _guy.resting)
	_joystick(Vector2.ZERO)
	await _wait(70)
	_check("he is inside", visit.is_inside and visit.to_local(_guy.global_position).distance_to(Vector3(0, 0, 2.5)) < 0.2 and not _guy.is_busy())
	_check("only the room is drawn", visit.get_node("Room").visible and not map.visible and not sun.visible)
	_check("the screen is light again", not main.get_node("UI/Fade").visible)
	var first := camera.global_position
	_check("the camera is close to him", first.distance_to(_guy.global_position) < 8.0 and camera.environment != null)
	await _put(visit.to_global(Vector3(3.5, 0.05, -0.8)))
	await _wait(60)
	_check("and follows him", absf(camera.global_position.x - _guy.global_position.x) < 0.1 and camera.global_position.z < first.z - 2.0)
	await _put(visit.to_global(Vector3(-5.9, 0.05, 2.9)))
	await _wait(60)
	_check("but not past the walls", visit.to_local(camera.global_position).x > -4.1)

	# He walks at every piece of furniture, from the middle of the shop, and around.
	var body: Node3D = visit.get_node("Body")
	var stuck := 0
	for shape: CollisionShape3D in body.get_children():
		if shape.name == "Floor":
			continue
		await _put(visit.to_global(Vector3(0, 0.05, 0.6)))
		# In the middle of the front wall is the doorway, so there he starts in the corner.
		if shape.name == "FrontWall":
			await _put(visit.to_global(Vector3(4.2, 0.05, 2.7)))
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

	await _put(visit.to_global(Vector3(0, 0.05, 2.4)))
	_joystick(Vector2(0, 0.6))
	await _wait(70)
	_joystick(Vector2.ZERO)
	await _wait(50)
	_check("he walks out by himself, onto the porch", not visit.is_inside and store.to_local(_guy.global_position).z > 2.4)
	_check("the map and the sun are back", map.visible and sun.visible and camera.environment == null)
	_check("the camera follows him again", absf(camera.global_position.x - _guy.global_position.x) < 0.3 and is_equal_approx(camera.rotation_degrees.x, -45.0))
	_joystick(Vector2(0, 1))
	await _wait(60)
	_joystick(Vector2.ZERO)
	_check("and he can walk on, down the steps", store.to_local(_guy.global_position).z > 4.5 and _guy.global_position.y < 0.1 and not visit.is_inside)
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


func _joystick(push: Vector2) -> void:
	(_guy.joystick as Joystick).push = push


func _wait(frames: int) -> void:
	for i in frames:
		await physics_frame


func _check(what: String, passed: bool) -> void:
	print(("ok    " if passed else "FAIL  ") + what)
	if not passed:
		_failed += 1
