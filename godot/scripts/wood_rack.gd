class_name WoodRack
extends Spot
## The place in the camp where he stacks firewood. The fire can use it too.

const LOG := preload("res://assets/models/firewood.glb")
## Logs in every row, from the ground up.
const ROWS: Array[int] = [5, 4, 3]

var _logs: Array[Node3D] = []

var wood: int:
	get:
		return _logs.size()


func _ready() -> void:
	add_to_group(&"wood_rack")
	add_to_group(&"saved")


func save_state() -> int:
	return wood


func load_state(state: float) -> void:
	while wood < mini(int(state), 12):
		_put(_place(wood))


func label(guy: Player) -> String:
	return "Stack wood" if guy.bag.count(Items.WOOD) > 0 and _room() > 0 else ""


func use(guy: Player) -> void:
	await guy.work(&"Tend", global_position)
	for i in mini(guy.bag.count(Items.WOOD), _room()):
		# He may have put it somewhere else in the meantime.
		if not guy.bag.take(Items.WOOD):
			return
		_add(guy.global_position + Vector3.UP * 0.9)
		await get_tree().create_timer(0.12, false).timeout


## Takes one log from the top.
func take() -> void:
	_logs.pop_back().queue_free()


func _room() -> int:
	return 12 - _logs.size()


func _add(from: Vector3) -> void:
	var place := _place(wood)
	var piece := _put(place)
	var start := to_local(from)
	piece.position = start
	var hop := piece.create_tween()
	hop.tween_method(func(t: float) -> void:
		piece.position = start.lerp(place, t) + Vector3.UP * sin(t * PI) * 0.5
	, 0.0, 1.0, 0.3)


func _put(at: Vector3) -> Node3D:
	var piece: Node3D = LOG.instantiate()
	add_child(piece)
	piece.position = at
	_logs.append(piece)
	return piece


func _place(index: int) -> Vector3:
	var row := 0
	while index >= ROWS[row]:
		index -= ROWS[row]
		row += 1
	# Not in a perfect line.
	var messy := sin(index * 5.1 + row * 2.3)
	return Vector3((index - (ROWS[row] - 1) / 2.0) * 0.33 + messy * 0.015, 0.24 + row * 0.28, messy * 0.06)
