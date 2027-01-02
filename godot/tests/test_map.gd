extends SceneTree
## Puts a guy everywhere on the river banks, and sees if he can walk away from there.
## Between rocks and a steep slope he could get stuck for good.
## godot --headless --path godot --script res://tests/test_map.gd

const STEP := 0.25

var _guy: CharacterBody3D


func _initialize() -> void:
	_run()


func _run() -> void:
	SaveGame.file = ""
	var main: Node3D = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await physics_frame
	main.get_node("Player").process_mode = Node.PROCESS_MODE_DISABLED
	main.get_node("Player").position = Vector3(-500, 0, -500)
	_guy = CharacterBody3D.new()
	_guy.add_child(main.get_node("Player").find_children("*", "CollisionShape3D", false, false)[0].duplicate())
	_guy.collision_layer = 0
	main.add_child(_guy)
	await physics_frame
	await physics_frame
	var space := root.world_3d.direct_space_state
	var down := PhysicsRayQueryParameters3D.new()
	var body := PhysicsShapeQueryParameters3D.new()
	body.shape = CapsuleShape3D.new()
	body.shape.radius = 0.34
	body.shape.height = 1.7
	var tried := 0
	var stuck := 0
	for i in roundi(50.0 / STEP):
		if i % 4 == 0:
			await physics_frame
		for k in roundi(87.0 / STEP):
			var at := Vector3(50.0 + i * STEP, 0.9, -24.0 + k * STEP)
			down.from = at
			down.to = at + Vector3.DOWN * 4.0
			var ground := space.intersect_ray(down)
			# Only the slopes, and not under water.
			if not ground or ground.normal.y < 0.3 or ground.position.y > -0.05 or ground.position.y < -1.5:
				continue
			body.transform.origin = ground.position + Vector3.UP * 1.25
			if not space.intersect_shape(body, 1).is_empty():
				continue
			tried += 1
			if not _can_leave(ground.position + Vector3.UP * 0.4):
				stuck += 1
				print("      stuck at ", _guy.global_position)
	print(("ok    " if stuck == 0 else "FAIL  ") + "he can walk away from all %d spots on the river banks" % tried)
	# And around the picnic table: between the posts, the benches, the rail and the sign.
	var lost := 0
	var stood := 0
	for i in 30:
		await physics_frame
		for k in 27:
			var at := Vector3(26.0 + i * 0.3, 0.15, 3.0 + k * 0.3)
			body.transform.origin = at + Vector3.UP * 1.1
			if not space.intersect_shape(body, 1).is_empty():
				continue
			stood += 1
			if not _can_leave(at):
				lost += 1
				print("      stuck at ", _guy.global_position)
	print(("ok    " if lost == 0 and stood > 400 else "FAIL  ") + "and from all %d spots at the picnic shelter" % stood)
	stuck += lost
	print("Failed checks: %d" % signi(stuck))
	quit(signi(stuck))


func _can_leave(from: Vector3) -> bool:
	_guy.global_position = from
	_guy.velocity = Vector3.ZERO
	_go(Vector2.ZERO, 25)
	var at := _guy.global_position
	for i in 8:
		_guy.global_position = at
		_guy.velocity = Vector3.ZERO
		_go(Vector2.from_angle(TAU * i / 8.0 + 0.2) * 5.0, 20)
		if Vector2(_guy.global_position.x - at.x, _guy.global_position.z - at.z).length() > 0.6:
			return true
	return false


func _go(way: Vector2, frames: int) -> void:
	for i in frames:
		_guy.velocity = Vector3(way.x, _guy.velocity.y, way.y)
		if not _guy.is_on_floor():
			_guy.velocity += _guy.get_gravity() / 60.0
		_guy.move_and_slide()
