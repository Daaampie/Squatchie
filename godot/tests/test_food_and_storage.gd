extends SceneTree
## Puts up the tent, picks berries, cooks and eats them, and uses the bear-proof box,
## all with a pretend thumb.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_food_and_storage.gd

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
	var bag := _guy.bag
	await _wait(3)
	_daylight.time = Daylight.DAY + 1.0

	var tent: Spot = camp.get_node("Tent")
	_check("the tent starts in its bag", tent.get_node("Bag").visible and not tent.get_node("Model").visible and not tent.get_node("Light").visible)
	await _put(Vector3(10.2, 0, 53.4))
	_check("the button shows the tent", _button.spot == tent)
	await _press(5)
	await _wait(120)
	_check("one tap spreads it out", tent.get_node("Cloth").visible and not tent.get_node("Bag").visible)
	_joystick(Vector2(0, -1))
	await _wait(60)
	_joystick(Vector2.ZERO)
	_check("he can walk over the cloth", _guy.position.z < 52.5)
	await _press(230)
	await _wait(120)
	_check("holding the button puts it up", tent.get_node("Model").visible and tent.get_node("Model").scale.is_equal_approx(Vector3.ONE) and tent.get_node("Things").visible)
	_check("with a lamp inside", tent.get_node("Light").visible)
	_check("and he stands outside", not tent.get_node("Body/Wall").disabled and _guy.position.distance_to(tent.position) > 1.9)
	await _put(tent.to_global(Vector3(0, 0, 2.5)))
	_check("then he can sleep in it", tent.label(_guy) == "Sleep")
	await _put(Vector3(10.5, 0, 55.6))
	_joystick(Vector2(-0.1, -1))
	await _wait(90)
	_joystick(Vector2.ZERO)
	_check("he can't walk through it", _guy.position.z > 53.5)

	var bush := main.get_node("RiverBend/Small").get_children().filter(func(n: Node3D) -> bool:
		return n.name.begins_with("BushBerry") and n.position.distance_to(Vector3(2.56, 0, 61.82)) < 0.5)[0] as Node3D
	await _put(Vector3(3.6, 0, 61.9))
	_check("the button shows the berries", _button.spot == bush.get_node("Spot"))
	await _press(5)
	await _wait(160)
	_check("he picks three berries", bag.count(Items.BERRIES) == 3 and not bush.get_node("Berries").visible)
	_check("the bush is empty now", _button.spot != bush.get_node("Spot"))

	var fire: Spot = camp.get_node("Campfire")
	bag.add(Items.WOOD, 3)
	await _put(Vector3(15.2, 0, 56.0))
	await _press(5)
	await _wait(130)
	_check("the fire burns", fire.lit and fire.label(_guy) == "Cook")
	await _press(5)
	await _wait(150)
	_check("the berries go into the pot", bag.count(Items.BERRIES) == 0 and fire.get_node("CookPot").visible and fire.label(_guy) == "Cooking" and not fire.can_use(_guy))
	await _wait(60 * 7)
	_check("the meal is ready", fire.label(_guy) == "Eat")
	await _press(5)
	_check("he eats from a bowl", _part("meal").visible)
	await _wait(200)
	_check("he is well fed", _guy.is_fed() and not fire.get_node("CookPot").visible and not _part("meal").visible)
	_check("and doesn't cook again right away", fire.label(_guy) == "")
	_check("that makes him faster", is_equal_approx(_guy._speed_for(1.0), _guy.run_speed * Player.FED_BOOST))
	_guy.fed_left = 0.05
	await _wait(10)
	_check("until he gets hungry again", is_equal_approx(_guy._speed_for(1.0), _guy.run_speed))

	var tree := main.get_node("RiverBend/Forest").get_children().filter(func(n: Node3D) -> bool:
		return n.name.begins_with("PineSmall") and n.position.distance_to(Vector3(21, 0, 55.1)) < 0.5)[0] as Node3D
	bag.add(Items.WOOD, 4)
	await _put(Vector3(20, 0, 55.6))
	_check("three logs don't fit next to four", _button.spot == tree.get_node("Spot") and not _button.spot.can_use(_guy) and _button.spot.label(_guy) == "Backpack full")
	await _press(5)
	_check("so he doesn't chop", not _guy.is_busy())
	bag.take(Items.WOOD, 1)
	await _wait(3)
	_check("but they do next to three", _button.spot.can_use(_guy))

	var box: BearBox = camp.get_node("BearBox/Spot")
	var menu: BoxMenu = main.get_node("UI/BoxMenu")
	bag.add(Items.WOOD, 3)
	bag.add(Items.BERRIES, 6)
	await _put(Vector3(15.5, 0, 50.9))
	_check("the button shows the box", _button.spot == box)
	await _press(5)
	_check("the box opens and the game waits", menu.is_open and paused)
	await _tap(menu._card(0, 0).get_center())
	_check("a tap puts all the wood in it", bag.count(Items.WOOD) == 0 and box.stash.count(Items.WOOD) == 6)
	await _tap(menu._card(0, 1).get_center())
	_check("and the berries", bag.count(Items.BERRIES) == 0 and box.stash.count(Items.BERRIES) == 6)
	box.stash.add(Items.WOOD, 3)
	await _tap(menu._card(1, 0).get_center())
	_check("only as much as fits comes back", bag.count(Items.WOOD) == 6 and box.stash.count(Items.WOOD) == 3)
	await _tap(SettingsMenu.GEAR_AT)
	_check("a tap next to the board closes it", not menu.is_open and not paused and WoodenMenu.current == null)
	await _press(5)
	main.get_node("UI/Settings").notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	_check("Android's back button closes it too", not menu.is_open and not paused)

	bag.take(Items.WOOD, 6)
	_daylight.time = Daylight.WHOLE_DAY - 0.1
	await _wait(200)
	_check("the next morning the fire is out and the berries are back", not fire.lit and bush.get_node("Berries").visible)
	_check("the tent still stands", tent.get_node("Model").visible)
	await _put(Vector3(15.2, 0, 56.0))
	_check("the fire can use wood from the box", _button.spot == fire and fire.can_use(_guy))
	await _press(5)
	await _wait(150)
	_check("and takes it", fire.lit and box.stash.count(Items.WOOD) == 0)
	_check("he can cook with berries from the box", fire.label(_guy) == "Cook")

	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


func _part(title: String) -> Node3D:
	return _guy.get_node("Body/Guy").find_child(title, true, false)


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
