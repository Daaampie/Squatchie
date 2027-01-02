extends SceneTree
## Does things at odd moments, where bugs like to hide: closing the game while logs fly
## through the air, a new morning while a tree falls, a menu in the dark and so on. It
## uses its own file.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_odd_moments.gd

const FILE := "user://test_odd_moments.json"

var _failed := 0
var _main: Node3D
var _guy: Player
var _button: ActionButton
var _daylight: Daylight


func _initialize() -> void:
	_run()


func _run() -> void:
	SaveGame.file = FILE
	DirAccess.remove_absolute(FILE)
	await _open()
	var tree: Node3D = _main.get_node("RiverBend/Forest/PineSmall1")

	# A tap that is over before the next frame.
	await _put(tree.position + Vector3(0, 0, 1.1))
	_touch(_button_at(), true)
	_touch(_button_at(), false)
	await _wait(3)
	_check("a very quick tap counts", _guy.is_busy())
	await _wait(60)
	_check("and it is one swing, not more", not _guy.is_busy() and tree.get_node("Spot")._hits == 1)

	# Closing the game while the logs are in the air.
	_guy.bag.add(Items.WOOD, 3)
	tree.get_node("Spot")._hits = 3
	await _press(5)
	await _wait(40)
	_check("the logs already have a place in his backpack", _guy.bag.room(Items.WOOD) == 0 and _guy.bag.count(Items.WOOD) == 3)
	_main.get_node("SaveGame").save()
	await _open()
	_check("closing the game while a tree falls loses no wood", _guy.bag.count(Items.WOOD) == 6)

	# A new morning while a tree falls.
	tree = _main.get_node("RiverBend/Forest/PineSmall2")
	_guy.bag.take(Items.WOOD, 6)
	await _put(tree.position + Vector3(0, 0, 1.1))
	tree.get_node("Spot")._hits = 3
	await _press(5)
	await _wait(35)
	_daylight.time = Daylight.WHOLE_DAY - 0.02
	await _wait(260)
	_check("a tree that falls at dawn is never invisible", tree.get_node("Spot")._down or tree.get_node("Model").visible)
	_check("and he gets his wood once", _guy.bag.count(Items.WOOD) == 3)
	_daylight.time = Daylight.WHOLE_DAY - 0.02
	await _wait(200)
	_check("the morning after that it is back", not tree.get_node("Spot")._down and tree.get_node("Model").visible)

	# Moving the wood while he stacks it.
	var rack: WoodRack = get_first_node_in_group(&"wood_rack")
	var box: BearBox = get_first_node_in_group(&"bear_box")
	await _put(rack.global_position + Vector3(0.3, 0, 1.4))
	_check("he can stack his wood", _button._word == "Stack wood")
	await _press(5)
	for i in 200:
		if rack.wood == 1:
			break
		await physics_frame
	_guy.bag.move_to(box.stash, Items.WOOD)
	await _wait(60)
	_check("wood never doubles", rack.wood + box.stash.count(Items.WOOD) + _guy.bag.count(Items.WOOD) == 3)

	# One cone short.
	var sale: ForSale = get_nodes_in_group(&"for_sale")[0]
	_guy.wallet.cones = sale.upgrade.price - 1
	_check("he needs 1 more cone, not 1 more cones", sale.label(_guy) == "1 more cone")
	_guy.wallet.cones = 0

	# A menu while the screen is dark.
	var fade: Fade = _main.get_node("UI/Fade")
	_daylight.skip_to_morning(_guy)
	await _wait(80)
	await _tap(SettingsMenu.GEAR_AT)
	_check("no menu opens in the dark", not paused and WoodenMenu.current == null)
	await _tap(Notebook.BUTTON_AT)
	_check("and the notebook doesn't either", not paused and WoodenMenu.current == null)
	await _until(func() -> bool: return not _guy.resting)
	await _tap(SettingsMenu.GEAR_AT)
	_check("not even when it is almost getting light", not paused)
	await _wait(120)
	_check("and it gets light again", not fade.visible and not _guy.resting)
	await _tap(SettingsMenu.GEAR_AT)
	_check("then the menu opens", paused)
	WoodenMenu.current.close()

	# The button while it is almost getting light after sleeping.
	var tent: Spot
	for spot: Spot in get_nodes_in_group(&"spots"):
		if spot.has_node("Morning"):
			tent = spot
	tent.load_state(3)
	_guy.place_at(tent.get_node("Morning"))
	await _wait(20)
	_check("he can sleep here", _button.spot == tent and _button._word == "Sleep")
	var today := _daylight.day
	await _tap(_button_at())
	_check("he sleeps", _guy.resting)
	await _until(func() -> bool: return not _guy.resting)
	await _tap(_button_at())
	_check("he doesn't sleep another day that nobody sees", not _guy.resting)
	await _wait(120)
	_check("and it is the next day", _daylight.day == today + 1 and not fade.visible)

	# Through the door again while the screen is still getting light.
	var store: StoreVisit = _main.get_node("StoreInside")
	store.go_in(_guy)
	await _until(func() -> bool: return not _guy.resting)
	store.go_out(_guy)
	var was_dark := false
	for i in 200:
		await physics_frame
		was_dark = was_dark or fade.modulate.a == 1.0 and not store.is_inside
		if not _guy.resting:
			break
	_check("turning around in the door gets dark first", was_dark and not store.is_inside)
	await _wait(60)
	_check("and light again", not fade.visible and _main.get_node("RiverBend").visible)

	# Starting over, with a photo.
	var album: Album = get_first_node_in_group(&"album")
	var picture := Image.create(60, 40, false, Image.FORMAT_RGB8)
	var photo := album.add(0.9, picture)
	_check("a photo is a file on the phone", FileAccess.file_exists(photo.file()))
	current_scene = _main
	_main.get_node("SaveGame").start_over()
	_check("starting over throws it away", not FileAccess.file_exists(photo.file()))
	await _wait(5)

	DirAccess.remove_absolute(FILE)
	SaveGame.file = ""
	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


# Closes the game, and opens it again.
func _open() -> void:
	if _main:
		_main.free()
	_main = load("res://scenes/main.tscn").instantiate()
	root.add_child(_main)
	_guy = _main.get_node("Player")
	_button = _main.get_node("UI/ActionButton")
	_daylight = _main.get_node("Daylight")
	await _wait(5)


func _button_at() -> Vector2:
	return _button.global_position + _button.size / 2.0


func _put(at: Vector3) -> void:
	_guy.position = at
	_guy.velocity = Vector3.ZERO
	_guy.reset_physics_interpolation()
	await _wait(5)


func _press(frames: int) -> void:
	_touch(_button_at(), true)
	await _wait(frames)
	_touch(_button_at(), false)
	await _wait(2)


func _tap(at: Vector2) -> void:
	_touch(at, true)
	await _wait(2)
	_touch(at, false)
	await _wait(2)


func _touch(at: Vector2, pressed: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = 1
	event.position = root.get_final_transform() * at
	event.pressed = pressed
	Input.parse_input_event(event)


func _until(done: Callable) -> void:
	for i in 600:
		if done.call():
			return
		await physics_frame


func _wait(frames: int) -> void:
	for i in frames:
		await physics_frame


func _check(what: String, passed: bool) -> void:
	print(("ok    " if passed else "FAIL  ") + what)
	if not passed:
		_failed += 1
