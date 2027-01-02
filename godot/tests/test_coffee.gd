extends SceneTree
## Walks into The Big Sip, bumps into everything, has coffee and pie, and walks out.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_coffee.gd

const COFFEE := preload("res://data/treats/coffee.tres")
const PIE := preload("res://data/treats/pie.tres")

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
	var visit: StoreVisit = main.get_node("CoffeeInside")
	var bass_squatch: StoreVisit = main.get_node("StoreInside")
	var map: Node3D = main.get_node("RiverBend")
	var shop: Node3D = map.get_node("Places/CoffeeShop")
	await _wait(3)
	(main.get_node("Daylight") as Daylight).time = Daylight.DAY + 1.0

	# The walls outside, and the way in.
	for x: float in [-1.2, 0.3, 2.6]:
		await _put(shop.to_global(Vector3(x, 0.05, 4)))
		_joystick(Vector2(0, -1))
		await _wait(70)
		_joystick(Vector2.ZERO)
		_check("outside, something stops him at %s" % x, shop.to_local(_guy.global_position).z > 1.7 and not visit.is_inside)
	await _put(shop.to_global(Vector3(1.45, 0.05, 5)))
	_joystick(Vector2(0, -0.5))
	for i in 240:
		await _wait(1)
		if _guy.resting:
			break
	_check("he walks up the steps and in by himself", _guy.resting and _guy.global_position.y > 0.15)
	_joystick(Vector2.ZERO)
	await _wait(70)
	_check("he is in The Big Sip", visit.is_inside and not bass_squatch.is_inside and StoreVisit.current(self) == visit)
	_check("only that room is drawn", visit.get_node("Room").visible and not bass_squatch.get_node("Room").visible and not map.visible)
	var saved := _guy.save_state()
	_check("the game would save him at the door", shop.to_local(Vector3(saved.at[0], saved.at[1], saved.at[2])).distance_to(Vector3(1.45, 0.06, 2.75)) < 0.1)

	# He walks at every piece of furniture, from the rug.
	var stuck := 0
	for shape: CollisionShape3D in visit.get_node("Body").get_children():
		if shape.name == "Floor":
			continue
		var from := Vector3(-1, 0.05, 1)
		await _put(visit.to_global(from))
		var way := shape.position - from
		_joystick(Vector2(way.x, way.z).normalized())
		await _wait(110)
		_joystick(Vector2.ZERO)
		var at := visit.to_local(_guy.global_position)
		if absf(at.x) > 5.0 or at.z < -3.0 or at.z > 3.1 or absf(at.y) > 0.1 or not visit.is_inside:
			stuck += 1
			print("      wrong place at ", shape.name, ": ", at)
	_check("nothing lets him through, and he stays on the floor", stuck == 0)
	for goal: Vector3 in [Vector3(-1.9, 0, -0.35), Vector3(-3.9, 0, -0.35), Vector3(0.5, 0, -1.2), Vector3(3.3, 0, -0.4), Vector3(4.6, 0, 1.0), Vector3(-4.6, 0, 1.0)]:
		_check("he can stand at %s" % goal, _free(visit.to_global(goal)))

	# Coffee and pie.
	var cup := _guy._cup
	await _put(visit.to_global(Vector3(-1.9, 0.05, -0.3)))
	_check("coffee is for sale at the machine", _button.spot == visit.get_node("Shop/Coffee"))
	_check("but he needs cones", not _button.spot.can_use(_guy) and _button.spot.label(_guy) == "2 more cones")
	_guy.wallet.earn(20)
	await _press(40)
	_check("he drinks it from a cup, and looks at us", _guy.is_busy() and cup.visible and absf(_guy.facing) < 0.8 and not _part("meal").visible)
	await _wait(180)
	_check("it cost 2 cones and makes him quick", _guy.wallet.cones == 18 and _guy.is_fed() and _guy.fed_left > 190.0 and not cup.visible and not _guy.is_busy())
	_check("and he still stands there", visit.to_local(_guy.global_position).distance_to(Vector3(-1.9, 0, -0.3)) < 0.25)
	_check("the cup is not something that he owns", _guy.wallet.owned.is_empty())
	await _put(visit.to_global(Vector3(-3.95, 0.05, -0.3)))
	_check("pie is for sale at the glass case", _button.spot == visit.get_node("Shop/Pie"))
	await _press(40)
	_check("he eats it from a bowl", _part("meal").visible and not cup.visible)
	await _wait(180)
	_check("he stays quick for longer", _guy.wallet.cones == 14 and _guy.fed_left > 630.0)
	_check("more pie doesn't fit", _button.spot.label(_guy) == "Full" and not _button.spot.can_use(_guy))
	await _press(20)
	_check("so it costs nothing", _guy.wallet.cones == 14 and not _guy.is_busy())
	_guy.fed_left = 100.0
	_check("later it does", _button.spot.label(_guy) == "Buy")
	_check("Bass Squatch still sells its own things", not bass_squatch.get_node("Shop").find_children("*", "", true, false).has(_button.spot))

	# Out again, and into the other one.
	await _put(visit.to_global(Vector3(2.9, 0.05, 2)))
	_joystick(Vector2(0, 0.6))
	for i in 90:
		await _wait(1)
		if _guy.resting:
			break
	_joystick(Vector2.ZERO)
	await _wait(70)
	_check("he walks out by himself, to the steps", not visit.is_inside and StoreVisit.current(self) == null and shop.to_local(_guy.global_position).distance_to(Vector3(1.45, 0, 2.75)) < 0.6)
	_joystick(Vector2(0, 1))
	await _wait(50)
	_joystick(Vector2.ZERO)
	_check("and he can walk on", shop.to_local(_guy.global_position).z > 4.5 and not visit.is_inside and map.visible)
	await _put(map.get_node("Places/Store").to_global(Vector3(0, 0.35, 2.6)))
	_joystick(Vector2(0, -0.6))
	await _wait(40)
	_joystick(Vector2.ZERO)
	await _wait(70)
	_check("the door of Bass Squatch leads to Bass Squatch", bass_squatch.is_inside and not visit.is_inside)
	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


func _part(title: String) -> Node3D:
	return _guy.get_node("Body/Guy").find_child(title, true, false)


func _press(frames: int) -> void:
	if _button.spot and _button.spot.can_use(_guy) and not _guy.is_busy():
		_button.spot.use(_guy)
	await _wait(frames)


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
