extends SceneTree
## Checks the footprints and the fireflies:
##   godot --headless --path godot --fixed-fps 60 --script res://tests/test_nature.gd

var _failed := 0
var _guy: Player
var _prints: Footprints


func _initialize() -> void:
	SaveGame.file = ""
	var main: Node3D = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	_guy = main.get_node("Player")
	_prints = main.get_node("Footprints")
	var flies: Fireflies = main.get_node("Fireflies")
	var day: Daylight = main.get_node("Daylight")
	day.speed = 0.0

	_check("he leaves prints on the path", await _walk(Vector3(13.4, 0.05, 36), Vector2(0, -1)) >= 4)
	_check("and in the grass", await _walk(Vector3(40, 0.05, 37), Vector2(1, 0)) >= 4)
	_check("a small push leaves prints too", await _walk(Vector3(40, 0.05, 37), Vector2(0.5, 0)) >= 2)
	_check("but not on the road", await _walk(Vector3(45, 0.05, 58), Vector2(-1, 0)) == 0)
	_check("not on the bridge", await _walk(Vector3(78, 0.1, 54.7), Vector2(1, 0)) == 0)
	_check("and not while he stands still", await _walk(Vector3(40, 0.05, 37), Vector2.ZERO) == 0)
	_check("the prints are there", _prints.visible)
	_guy.joystick.push = Vector2.ZERO
	for i in int(Footprints.STAYS * 60.0) + 10:
		await physics_frame
	_check("and fade away after a while", not _prints.visible)

	for at: Array in [[200.0, false], [470.0, false], [700.0, true], [20.0, false]]:
		day.time = at[0]
		await process_frame
		await process_frame
		_check("fireflies at %d seconds: %s" % at, flies.visible == at[1])
	day.time = 700.0
	day.outdoors = false
	await process_frame
	await process_frame
	_check("no fireflies in a building", not flies.visible)
	print("Failed checks: %d" % _failed)
	quit(signi(_failed))


## How many prints he makes in a second and a half.
func _walk(from: Vector3, push: Vector2) -> int:
	_guy.joystick.push = Vector2.ZERO
	_guy.global_position = from
	for i in 20:
		await physics_frame
	var before := _prints.made
	_guy.joystick.push = push
	for i in 90:
		await physics_frame
	return _prints.made - before


func _check(what: String, good: bool) -> void:
	print(("ok    " if good else "FAIL  ") + what)
	if not good:
		_failed += 1
