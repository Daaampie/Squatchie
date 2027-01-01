extends SceneTree
## Sells berries and firewood at the counter, buys every upgrade where it stands in
## the shop, and looks for them at the camp, all with a pretend thumb.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_shopping.gd

const PACK := preload("res://data/upgrades/backpack.tres")
const BOX := preload("res://data/upgrades/box.tres")
const DECK := preload("res://data/upgrades/deck.tres")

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
	var shop: StoreVisit = main.get_node("StoreInside")
	var camp := main.get_node("RiverBend/Camp")
	var bag := _guy.bag
	var wallet := _guy.wallet
	await _wait(3)
	(main.get_node("Daylight") as Daylight).time = Daylight.DAY + 1.0
	shop.set_inside(true)

	# At the counter.
	var menu: SellMenu = main.get_node("UI/SellMenu")
	bag.add(Items.WOOD, 6)
	bag.add(Items.BERRIES, 9)
	await _put(shop.to_global(Vector3(3.9, 0.05, -1.2)))
	_check("the counter says Sell", _button.spot == shop.get_node("Shop/Counter") and _button.spot.label(_guy) == "Sell")
	await _press(5)
	_check("the menu opens and the game waits", menu.is_open and paused)
	await _tap(menu._button(0, false).get_center())
	_check("he sells one log", bag.count(Items.WOOD) == 5 and wallet.cones == 2)
	await _tap(menu._button(0, true).get_center())
	_check("and then all of them", bag.count(Items.WOOD) == 0 and wallet.cones == 12)
	await _tap(menu._button(0, true).get_center())
	_check("nothing is worth nothing", wallet.cones == 12)
	await _tap(menu._button(1, true).get_center())
	_check("and the berries", bag.count(Items.BERRIES) == 0 and wallet.cones == 21)
	main.get_node("UI/Settings").notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	_check("Android's back button closes it", not menu.is_open and not paused)

	# At the things in the shop.
	await _put(shop.to_global(Vector3(3.9, 0.05, 2.4)))
	_check("the backpack is for sale where it stands", _button.spot == shop.get_node("Shop/BigBackpack"))
	_check("but he needs more cones", not _button.spot.can_use(_guy) and _button.spot.label(_guy) == "9 more cones")
	await _press(5)
	_check("so nothing happens", not _guy.is_busy() and wallet.cones == 21)
	wallet.earn(9)
	await _buy(PACK)
	_check("with enough cones he buys it", wallet.cones == 0 and wallet.has(PACK))
	_check("he wears it, and it holds twice as much", _guy.get_node("Body/Guy").find_child("big_pack", true, false).visible and bag.limit(Items.WOOD) == 12 and bag.limit(Items.BERRIES) == 18)
	_check("and he can't buy it twice", shop.get_node("Shop/BigBackpack").label(_guy) == "" and not wallet.buy(PACK))

	wallet.earn(100)
	await _put(shop.to_global(Vector3(5.3, 0.05, 2.3)))
	_check("so is the box", _button.spot == shop.get_node("Shop/BigBox"))
	await _buy(BOX)
	_check("he buys it", wallet.cones == 60 and wallet.has(BOX))
	await _put(shop.to_global(Vector3(-3.6, 0.05, 3.1)))
	_check("and the deck", _button.spot == shop.get_node("Shop/TentDeck"))
	await _buy(DECK)
	_check("he buys that too", wallet.cones == 10 and wallet.has(DECK))
	await _put(shop.to_global(Vector3(0, 0.05, 1.5)))
	_check("in the middle of the shop there is no button", _button.spot == null)
	shop.set_inside(false)

	# At the camp.
	for bought: String in ["BearBox/BigModel", "Tent/Deck"]:
		_check("nothing sticks into %s" % bought, _sticks_in(camp.get_node(bought), main.get_node("RiverBend")) == [])
	var box: BearBox = camp.get_node("BearBox/Spot")
	_check("the big box stands at the camp", camp.get_node("BearBox/BigModel").visible and not camp.get_node("BearBox/Model").visible and box.stash.limit(Items.WOOD) == 24)
	await _put(Vector3(15.6, 0.05, 51.6))
	_joystick(Vector2(0, -1))
	await _wait(60)
	_joystick(Vector2.ZERO)
	_check("he can't walk through it, and can open it", _guy.position.z > 50.1 and _button.spot == box)
	var tent: Spot = camp.get_node("Tent")
	_check("the deck lies under the tent", tent.get_node("Deck").visible and is_equal_approx(tent.position.y, 0.22))
	await _put(Vector3(10.4, 0.05, 56.0))
	_joystick(Vector2(-0.1, -0.5))
	await _wait(80)
	_joystick(Vector2.ZERO)
	_check("he can walk onto it", absf(_guy.position.y - 0.22) < 0.05)
	await _press(400)
	await _wait(120)
	_check("and put up his tent there", tent.get_node("Things").visible and not tent.get_node("Body/Wall").disabled)
	_joystick(Vector2(0.3, 1))
	await _wait(70)
	_joystick(Vector2.ZERO)
	_check("and walk off again", _guy.position.y < 0.05)
	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


func _buy(upgrade: Upgrade) -> void:
	await _press(5)
	await _wait(130)
	_check("    %s: done" % upgrade.title, not _guy.is_busy())


# The names of everything on the map with a point inside this model.
func _sticks_in(model: Node3D, map: Node3D) -> Array[String]:
	var mesh: MeshInstance3D = model.find_children("*", "MeshInstance3D", true, false)[0]
	# The ground doesn't count.
	var room := mesh.get_aabb()
	room.size.y = minf(room.size.y, 1.3) - 0.1
	room.position.y += 0.1
	var found: Array[String] = []
	for other: MeshInstance3D in map.find_children("*", "MeshInstance3D", true, false):
		if model.get_parent().is_ancestor_of(other) or other.name.begins_with("Ground") or not other.mesh or other.global_position.distance_to(model.global_position) > 9.0:
			continue
		var into := mesh.global_transform.affine_inverse() * other.global_transform
		# Also halfway along every edge, because a pole only has points at its ends.
		var points := other.mesh.get_faces()
		for i in points.size():
			var next := points[i + 1 if i % 3 < 2 else i - 2]
			var inside := false
			for t: float in [0.0, 0.2, 0.4, 0.6, 0.8]:
				inside = inside or room.has_point(into * points[i].lerp(next, t))
			if inside:
				found.append(str(map.get_path_to(other)))
				break
	if found:
		print("      ", model.name, ": ", found)
	return found


func _tap(at: Vector2) -> void:
	_touch(at, true)
	await _wait(2)
	_touch(at, false)
	await _wait(2)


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
