extends SceneTree
## Cooks the stew for Squatchie, puts it in the ring of stones, hides, takes photos
## and sells them. Also what happens when it goes wrong. It uses its own file.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_glimpse.gd

const FILE := "user://test_glimpse.json"
const RING := Vector3(108, 0, -11.3)
const LOG := Vector3(106.1, 0, -5.6)

var _failed := 0
var _main: Node3D
var _guy: Player
var _button: ActionButton
var _glimpse: Glimpse
var _view: CameraView
var _album: Album
var _daylight: Daylight
var _him: Squatchie


func _initialize() -> void:
	_run()


func _run() -> void:
	SaveGame.file = FILE
	DirAccess.remove_absolute(FILE)
	await _open()
	await _put(RING)
	_check("without the clues there is nothing to do at the stones", _button.spot == null)
	for clue in Clues.ALL:
		_main.get_node("UI/Notebook")._found[clue] = true
	await _wait(5)
	_check("with the clues he needs stew", _button.spot != null and _button._word == "Needs stew" and not _button._can)

	# The stew, also when he is not hungry.
	var fire: Node3D = _main.get_node("RiverBend/Camp/Campfire")
	_guy.feed(200.0)
	fire.load_state({"lit": true, "pot": 0})
	_guy.bag.add(Items.ALL[1], 3)
	await _put(fire.global_position + Vector3(0, 0, 1.5))
	_check("he can cook for Squatchie when he isn't hungry", _button._word == "Cook" and _button._can)
	await _press(30)
	await _until(func() -> bool: return fire.pot == fire.Pot.READY, 900)
	await _wait(5)
	_check("the first bowl is for Squatchie", _button._word == "Pack stew")
	await _press(150)
	_check("the stew is in his backpack and the pot is empty", _guy.has_stew and fire.pot == fire.Pot.NONE)

	# Putting it down.
	await _put(LOG)
	_check("there is no reason to hide yet", _button.spot == null)
	await _put(RING)
	_check("he can put the stew down", _button._word == "Put down" and _button._can)
	await _press(150)
	_check("the bowl is in the ring", _glimpse.bowl == Glimpse.Bowl.FULL and not _guy.has_stew and _glimpse._food.is_visible_in_tree())
	await _put(LOG)
	_check("now he can hide", _button._word == "Hide")
	await _press(5)
	await _wait(320)
	_check("he hides, and it is night", _guy.hiding and _daylight.is_night() and _button._word == "Stand up")
	var time := _daylight.time
	var at := _guy.global_position
	_stick(Vector2(1, 0))
	await _wait(30)
	_stick(Vector2.ZERO)
	_check("the night waits, and he stays where he is", _daylight.time == time and _guy.global_position.distance_to(at) < 0.01)
	await _press(5)
	await _wait(20)
	_check("he can stand up before Squatchie is there", not _guy.hiding and _glimpse.can_wait() and _daylight.speed == 1.0 and _glimpse.visit == Glimpse.Visit.NOBODY)

	# A sharp photo.
	await _hide()
	await _until(func() -> bool: return _glimpse.visit == Glimpse.Visit.COMING, 700)
	_check("Squatchie comes", _him.visible)
	await _tap(_view.button_at())
	_check("the camera is up", _view.is_up and _button._word == "Photo")
	while _glimpse.visit in [Glimpse.Visit.COMING, Glimpse.Visit.EATING] and _view.sharp < 0.9:
		_aim()
		await physics_frame
	_stick(Vector2.ZERO)
	_check("the picture gets sharp in time", _view.sharp >= 0.9 and _view.sees_him())
	await _press(3)
	_check("one good photo", _album.photos.size() == 1 and _album.photos[0].quality == 2)
	_check("he is startled, and the camera is down", _glimpse.visit == Glimpse.Visit.STARTLED and not _view.is_up)
	var card: PhotoCard = _main.get_node("UI/PhotoCard")
	await _until(func() -> bool: return card.is_open, 400)
	_check("he is gone, and then the photo is shown", card.is_open and paused and not _him.visible)
	await _tap(Vector2(640, 300))
	await _wait(20)
	_check("a tap closes it and he stands up", not card.is_open and not paused and not _guy.hiding and _glimpse.visit == Glimpse.Visit.NOBODY)
	_check("only once a night", not _glimpse.can_wait() and _button._word != "Hide" or _button.spot == null)

	# Saving.
	_main.get_node("SaveGame").save()
	await _open()
	_check("the photo is still there after closing the game", _album.photos.size() == 1 and _album.taken == 1 and _album.photos[0].quality == 2)
	_check("and the empty bowl", _glimpse.bowl == Glimpse.Bowl.EMPTY and not _glimpse._food.visible and _glimpse._stew.visible)
	_daylight.time = Daylight.WHOLE_DAY - 0.05
	await _wait(10)
	_check("in the morning the bowl is gone", _glimpse.bowl == Glimpse.Bowl.NONE and not _glimpse._stew.visible)

	# A missed one: he only watches.
	_guy.has_stew = true
	_glimpse.put_down(_guy)
	await _hide()
	_guy.feed(200.0)
	await _until(func() -> bool: return _glimpse.visit == Glimpse.Visit.LOOKING, 1600)
	await _wait(60)
	_check("he looks at him after eating", _him.looks_at == _guy and _glimpse.bowl == Glimpse.Bowl.EMPTY)
	await _until(func() -> bool: return _glimpse.visit == Glimpse.Visit.NOBODY, 1200)
	_check("without a photo he leaves quietly", _album.photos.size() == 1 and not _guy.hiding and not _him.visible and _daylight.speed == 1.0)

	# Standing up too soon the next night.
	_daylight.time = Daylight.WHOLE_DAY - 0.05
	await _wait(10)
	_guy.has_stew = true
	_glimpse.put_down(_guy)
	await _hide()
	await _until(func() -> bool: return _glimpse.visit == Glimpse.Visit.COMING, 700)
	await _wait(60)
	await _press(5)
	_check("standing up scares him, and the stew stays", _glimpse.visit == Glimpse.Visit.STARTLED and _glimpse.bowl == Glimpse.Bowl.FULL and not _guy.hiding)
	await _until(func() -> bool: return _glimpse.visit == Glimpse.Visit.NOBODY, 600)
	_check("and he is gone", not _him.visible and not _glimpse.can_wait())
	_daylight.time = Daylight.WHOLE_DAY - 0.05
	await _wait(10)
	_check("the same stew is good for the next night", _glimpse.can_wait())

	# A quick, blurry one.
	await _hide()
	await _until(func() -> bool: return _glimpse.visit == Glimpse.Visit.COMING, 700)
	await _tap(_view.button_at())
	await _until(func() -> bool:
		_aim()
		return _view.sees_him(), 700)
	_stick(Vector2.ZERO)
	await _press(3)
	_check("a quick photo is blurry", _album.photos.size() == 2 and _album.photos[1].quality == 0)
	await _until(func() -> bool: return card_open(), 400)
	await _tap(Vector2(640, 300))

	# Selling.
	var shop: SellMenu = _main.get_node("UI/SellMenu")
	var cones := _guy.wallet.cones
	shop.open_shop(_guy)
	await _tap(shop._photo_button().get_center())
	_check("the best photo sells first", _guy.wallet.cones == cones + 50 and _album.photos.size() == 1)
	await _tap(shop._photo_button().get_center())
	_check("and then the other one", _guy.wallet.cones == cones + 60 and _album.photos.is_empty())
	shop.close()
	DirAccess.remove_absolute(FILE)
	SaveGame.file = ""
	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


func card_open() -> bool:
	return (_main.get_node("UI/PhotoCard") as PhotoCard).is_open


func _hide() -> void:
	await _put(LOG)
	await _press(5)
	await _until(func() -> bool: return _glimpse.visit == Glimpse.Visit.QUIET, 500)


# Moves the frame to his chest.
func _aim() -> void:
	var to := _view.camera.unproject_position(_him.global_position + Vector3.UP * 1.9) - _view._middle
	_stick((to / 60.0).limit_length(1.0))


func _stick(push: Vector2) -> void:
	(_guy.joystick as Joystick).push = push


func _open() -> void:
	if _main:
		_main.free()
	_main = load("res://scenes/main.tscn").instantiate()
	root.add_child(_main)
	_guy = _main.get_node("Player")
	_button = _main.get_node("UI/ActionButton")
	_glimpse = _main.get_node("RiverBend/Glimpse")
	_him = _glimpse.get_node("Squatchie")
	_album = _glimpse.get_node("Album")
	_view = _main.get_node("UI/CameraView")
	_daylight = _main.get_node("Daylight")
	await _wait(5)


func _put(at: Vector3) -> void:
	_guy.position = at
	_guy.velocity = Vector3.ZERO
	_guy.reset_physics_interpolation()
	await _wait(10)


func _press(frames: int) -> void:
	_touch(1, _button.global_position + _button.size / 2.0, true)
	await _wait(3)
	_touch(1, _button.global_position + _button.size / 2.0, false)
	await _wait(frames)


func _until(done: Callable, most: int) -> void:
	for i in most:
		if done.call():
			return
		await physics_frame
	print("      (waited too long)")


func _tap(at: Vector2) -> void:
	_touch(2, at, true)
	await _wait(2)
	_touch(2, at, false)
	await _wait(2)


func _touch(finger: int, at: Vector2, pressed: bool) -> void:
	var event := InputEventScreenTouch.new()
	event.index = finger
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
