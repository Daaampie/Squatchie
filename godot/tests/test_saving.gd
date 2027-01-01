extends SceneTree
## Sleeps in the tent, changes all kinds of things, closes the game and opens it
## again, to see if everything is still there. It uses its own file.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_saving.gd

const FILE := "user://test_game.json"
const PACK := preload("res://data/upgrades/backpack.tres")
const DECK := preload("res://data/upgrades/deck.tres")

var _failed := 0
var _main: Node3D
var _guy: Player
var _button: ActionButton
var _daylight: Daylight
var _camp: Node3D


func _initialize() -> void:
	_run()


func _run() -> void:
	SaveGame.file = FILE
	DirAccess.remove_absolute(FILE)
	await _open()
	_check("a new game starts on day 1", _daylight.day == 1 and _daylight.time < 1.0 and _guy.wallet.cones == 0)
	_daylight.time = Daylight.DAY + 1.0

	# Sleeping.
	var tent: Spot = _camp.get_node("Tent")
	await _put(Vector3(10.2, 0, 55.0))
	await _press(400)
	await _wait(120)
	_check("the tent is up, and he can sleep", _button.spot == tent and _button.spot.label(_guy) == "Sleep")
	await _press(5)
	_check("he goes to sleep", _guy.is_busy())
	await _wait(75)
	_check("it is dark, and the card says day 2", _main.get_node("UI/Fade").modulate.a == 1.0 and _main.get_node("UI/DayCard").visible and _daylight.day == 2)
	await _wait(240)
	_check("he wakes up in front of his tent", not _guy.is_busy() and tent.to_local(_guy.global_position).z > 2.0 and tent.to_local(_guy.global_position).z < 3.0 and _guy.get_node("Body").global_basis.z.dot(tent.global_basis.z) > 0.9)
	_check("in the morning", _daylight.time < 5.0 and not _main.get_node("UI/Fade").visible and not _main.get_node("UI/DayCard").visible)
	await _put(Vector3(9.6, 0, 49.4))
	_check("behind the tent there is no button", _button.spot != tent)

	# All kinds of things.
	var tree: Node3D = _main.get_node("RiverBend/Forest/PineSmall1")
	var bush: Node3D = _main.get_node("RiverBend/Small").get_children().filter(func(n: Node) -> bool: return n.name.begins_with("BushBerry"))[0]
	var bush_name := str(bush.name)
	await _put(tree.position + Vector3(0, 0, 1.1))
	await _press(300)
	await _wait(150)
	_check("he chops a tree", _guy.bag.count(Items.WOOD) == 3)
	await _put(bush.position + Vector3(1.0, 0, 0))
	await _press(5)
	await _wait(160)
	_check("and picks berries", _guy.bag.count(Items.BERRIES) == 3)
	_guy.wallet.earn(100)
	_guy.wallet.buy(PACK)
	_guy.wallet.buy(DECK)
	_guy.bag.add(Items.WOOD, 5)
	(_camp.get_node("BearBox/Spot") as BearBox).stash.add(Items.BERRIES, 7)
	(_camp.get_node("WoodRack").find_children("*", "WoodRack", true, false) + [_camp.get_node("WoodRack")]).filter(func(n: Node) -> bool: return n is WoodRack)[0].load_state(4.0)
	await _put(Vector3(15.2, 0, 56.0))
	await _press(5)
	await _wait(130)
	_guy.feed(200.0)
	_daylight.time = 300.0
	await _put(Vector3(12.0, 0, 56.0))
	_main.get_node("SaveGame").notification(Node.NOTIFICATION_APPLICATION_PAUSED)

	await _open()
	tent = _camp.get_node("Tent")
	_check("he is where he was", _guy.global_position.distance_to(Vector3(12.0, 0, 56.0)) < 0.2)
	_check("and the camera too", _main.get_node("Camera").global_position.distance_to(_guy.global_position) < 12.0)
	_check("it is the same day and time", _daylight.day == 2 and absf(_daylight.time - 300.0) < 2.0)
	_check("he has his cones and his backpack", _guy.wallet.cones == 20 and _guy.wallet.has(PACK) and _guy.bag.limit(Items.WOOD) == 12)
	_check("and what was in it", _guy.bag.count(Items.WOOD) == 5 and _guy.bag.count(Items.BERRIES) == 3)
	_check("he is still well fed", _guy.fed_left > 190.0)
	_check("the tent stands on its deck", tent.get_node("Model").visible and not tent.get_node("Bag").visible and not tent.get_node("Body/Wall").disabled and tent.get_node("Deck").visible)
	_check("the box is still full", (_camp.get_node("BearBox/Spot") as BearBox).stash.count(Items.BERRIES) == 7)
	_check("and the wood rack", (get_first_node_in_group(&"wood_rack") as WoodRack).wood == 4)
	_check("the fire burns", _camp.get_node("Campfire").lit and _camp.get_node("Campfire/Flames").visible)
	tree = _main.get_node("RiverBend/Forest/PineSmall1")
	bush = _main.get_node("RiverBend/Small/" + bush_name)
	_check("the tree is still a stump, and the bush is empty", not tree.get_node("Model").visible and not bush.get_node("Berries").visible)
	_daylight.time = Daylight.WHOLE_DAY - 0.1
	await _wait(200)
	_check("until the next morning", tree.get_node("Model").visible and bush.get_node("Berries").visible and _daylight.day == 3)

	# In the store.
	(_main.get_node("StoreInside") as StoreVisit).set_inside(true)
	await _put(_main.get_node("StoreInside").to_global(Vector3(0, 0.05, 1)))
	_main.get_node("SaveGame").notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	await _open()
	_check("who stops in the store, starts at its door", _guy.global_position.distance_to(_main.get_node("RiverBend/Places/Store/Outside").global_position) < 0.3 and _main.get_node("RiverBend").visible)

	# A broken file, and starting over.
	FileAccess.open(FILE, FileAccess.WRITE).store_string("{ oops")
	await _open()
	_check("a broken file starts a new game", _daylight.day == 1 and _guy.wallet.cones == 0)
	_guy.wallet.earn(50)
	await _wait(3)
	_check("earning saves by itself", "50" in FileAccess.get_file_as_string(FILE))
	current_scene = _main
	var menu: SettingsMenu = _main.get_node("UI/Settings")
	await _tap(SettingsMenu.GEAR_AT)
	await _tap(menu._over().get_center())
	_check("starting over asks first", menu.is_open and menu._sure and FileAccess.file_exists(FILE))
	await _tap(menu._over().get_center())
	await _wait(10)
	_find(current_scene)
	_check("and then it is a new game", not paused and _daylight.day == 1 and _guy.wallet.cones == 0 and _daylight.time < 2.0)
	DirAccess.remove_absolute(FILE)
	SaveGame.file = ""
	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


# Closes the game, and opens it again.
func _open() -> void:
	if _main:
		_main.free()
	_find(load("res://scenes/main.tscn").instantiate())
	root.add_child(_main)
	await _wait(5)


func _find(main: Node3D) -> void:
	_main = main
	_guy = main.get_node("Player")
	_button = main.get_node("UI/ActionButton")
	_daylight = main.get_node("Daylight")
	_camp = main.get_node("RiverBend/Camp")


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
