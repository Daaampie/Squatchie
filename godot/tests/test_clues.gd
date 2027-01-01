extends SceneTree
## Walks to the three clues, looks at them, and reads the notebook. Then it closes
## the game and opens it again. It uses its own file.
## godot --headless --path godot --fixed-fps 60 --script res://tests/test_clues.gd

const FILE := "user://test_clues.json"

var _failed := 0
var _main: Node3D
var _guy: Player
var _button: ActionButton
var _book: Notebook
var _clues: Node3D


func _initialize() -> void:
	_run()


func _run() -> void:
	SaveGame.file = FILE
	DirAccess.remove_absolute(FILE)
	await _open()
	_check("a new notebook is empty", _book.save_state() == [] and not _book.knows_everything())
	await _tap(Notebook.BUTTON_AT)
	_check("its button opens it, and the game waits", _book.is_open and paused)
	await _tap(_book._cross())
	_check("the cross closes it", not _book.is_open and not paused)
	_touch(0, Vector2(300, 400), true)
	await _wait(2)
	await _tap(Notebook.BUTTON_AT)
	_check("it also opens with a thumb on the joystick", _book.is_open)
	_touch(0, Vector2(300, 400), false)
	_main.get_node("UI/Settings").notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	_check("Android's back button closes it", not _book.is_open and not paused)

	# The clues, and where he comes from.
	var ways: Array = [["Prints", Vector3(-4.5, 0, 0.4), Clues.PRINTS], ["TrailCamera", Vector3(-1.5, 0, 6.0), Clues.TRAIL_CAMERA], ["LickedPot", Vector3(1.2, 0, 5.0), Clues.LICKED_POT]]
	for i in ways.size():
		var title: String = ways[i][0]
		var spot: ClueSpot = _clues.get_node(title + "/Spot")
		await _put(spot.global_position + ways[i][1])
		_check("%s: nothing to do from far away" % title, _button.spot != spot)
		await _walk_to(spot.global_position)
		_check("%s: he can walk there and look" % title, _button.spot == spot and spot.label(_guy) == "Look")
		_touch(1, _button.global_position + _button.size / 2.0, true)
		await _wait(5)
		_check("%s: he looks at it" % title, _guy.is_busy() and not _book.is_open)
		await _wait(100)
		_check("%s: the notebook opens, and the button is not stuck" % title, _book.is_open and paused and _book.has(ways[i][2]) and _button._finger == -1)
		_touch(1, _button.global_position + _button.size / 2.0, false)
		_check("%s: it is saved right away" % title, (ways[i][2] as Clue).key() in FileAccess.get_file_as_string(FILE))
		_check("%s: he is writing" % title, _book.is_processing())
		await _wait(300)
		_check("%s: and then the pages stand still" % title, not _book.is_processing() and _book._new == null)
		await _tap(_book._cross())
		await _wait(60)
		_check("%s: he only looks once" % title, not paused and not _guy.is_busy() and _button.spot != spot)
		_check("%s: he knows everything only at the end" % title, _book.knows_everything() == (i == 2))

	await _open()
	_check("he still has the three clues after closing the game", _book.knows_everything() and not _book.is_open)
	_check("and there is nothing left to look at", _clues.find_children("*", "ClueSpot", true, false).all(func(spot: ClueSpot) -> bool: return not spot.label(_guy)))
	# Close the notebook while he is still writing.
	_book._found.clear()
	_book.find(Clues.LICKED_POT)
	await _wait(20)
	await _tap(_book._cross())
	_check("closing it halfway keeps the clue", _book.has(Clues.LICKED_POT) and not _book.is_processing() and not paused)
	DirAccess.remove_absolute(FILE)
	SaveGame.file = ""
	print("Failed checks: %d" % _failed)
	quit(1 if _failed else 0)


func _open() -> void:
	if _main:
		_main.free()
	_main = load("res://scenes/main.tscn").instantiate()
	root.add_child(_main)
	_guy = _main.get_node("Player")
	_button = _main.get_node("UI/ActionButton")
	_book = _main.get_node("UI/Notebook")
	_clues = _main.get_node("RiverBend/Clues")
	await _wait(5)


func _put(at: Vector3) -> void:
	_guy.position = at
	_guy.velocity = Vector3.ZERO
	_guy.reset_physics_interpolation()
	await _wait(5)


# Until the button shows something, or for four seconds.
func _walk_to(there: Vector3) -> void:
	for i in 240:
		var way := there - _guy.global_position
		(_guy.joystick as Joystick).push = Vector2(way.x, way.z).normalized()
		await physics_frame
		if _button.spot is ClueSpot:
			break
	(_guy.joystick as Joystick).push = Vector2.ZERO
	await _wait(10)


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
