extends Spot
## A small tree that he can chop. It falls away from him and turns into firewood.
## A new one stands there the next morning.

const HITS := 4
const LOGS := 3
const STUMP := preload("res://assets/models/cut_stump.glb")
const LOG := preload("res://assets/models/firewood.glb")
const CHIPS := preload("res://scenes/effects/wood_chips.tscn")
const NEEDLES := preload("res://scenes/effects/needles.tscn")

var _hits := 0
var _down := false
# While it falls. Then no new one can grow yet.
var _falling := false
var _stump: Node3D

@onready var _tree: Node3D = $"../Model"


func save_state() -> Variant:
	return true if _down else null


func load_state(_state: bool) -> void:
	_tree.hide()
	_leave_stump()


func label(guy: Player) -> String:
	if _down:
		return ""
	return "Chop" if can_use(guy) else "Backpack full"


func icon() -> Icons.Kind:
	return Icons.Kind.AXE


## All the logs of a tree have to fit.
func can_use(guy: Player) -> bool:
	return guy.bag.room(Items.WOOD) >= LOGS


func use(guy: Player) -> void:
	await guy.work(&"Chop", global_position)
	if _down:
		return
	_hits += 1
	Input.vibrate_handheld(25)
	var away := guy.global_position.direction_to(global_position)
	away.y = 0.0
	_burst(CHIPS, global_position - away * 0.15 + Vector3.UP * 0.55)
	if _hits < HITS:
		var shake := create_tween()
		shake.tween_method(_tip.bind(away), 0.0, 5.0, 0.06)
		shake.tween_method(_tip.bind(away), 5.0, -2.5, 0.12)
		shake.tween_method(_tip.bind(away), -2.5, 0.0, 0.2)
	else:
		_fall(guy, away.normalized())


## A new tree grows, and the stump is gone.
func grow_back() -> void:
	if not _down or _falling:
		return
	_down = false
	_hits = 0
	_tree.transform = Transform3D.IDENTITY
	_tree.scale = Vector3.ONE * 0.05
	_tree.show()
	create_tween().tween_property(_tree, ^"scale", Vector3.ONE, 2.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_stump.queue_free()


func _leave_stump() -> void:
	_down = true
	add_to_group(&"grows_back")
	add_to_group(&"saved")
	_stump = STUMP.instantiate()
	add_sibling(_stump)


func _fall(guy: Player, away: Vector3) -> void:
	_falling = true
	_leave_stump()
	guy.bag.expect(Items.WOOD, LOGS)
	var fall := create_tween()
	fall.tween_method(_tip.bind(away), 0.0, 84.0, 0.75).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	fall.tween_callback(Input.vibrate_handheld.bind(45))
	fall.tween_method(_tip.bind(away), 84.0, 79.0, 0.1)
	fall.tween_method(_tip.bind(away), 79.0, 85.0, 0.12)
	await fall.finished
	for far: float in [0.6, 1.3, 2.0]:
		_burst(NEEDLES, global_position + away * far + Vector3.UP * 0.4)
	_tree.hide()
	_falling = false
	var logs: Array[Node3D] = []
	for i in LOGS:
		var piece: Node3D = LOG.instantiate()
		add_child(piece)
		piece.global_transform = Transform3D(Basis(Vector3.UP, atan2(away.x, away.z) + (i - 1) * 0.35).scaled(Vector3.ONE * 0.65),
				global_position + away * (0.7 + i * 0.6) + Vector3.UP * 0.11)
		logs.append(piece)
	await get_tree().create_timer(0.35, false).timeout
	for piece in logs:
		hop(piece, guy, Items.WOOD)
		await get_tree().create_timer(0.16, false).timeout


# Tips the tree over around its foot, in degrees.
func _tip(degrees: float, away: Vector3) -> void:
	var axis := (global_basis.inverse() * Vector3.UP.cross(away)).normalized()
	_tree.transform = Transform3D(Basis(axis, deg_to_rad(degrees)), Vector3.ZERO)


func _burst(effect: PackedScene, at: Vector3) -> void:
	var bits: CPUParticles3D = effect.instantiate()
	add_child(bits)
	bits.global_position = at
	bits.emitting = true
	bits.finished.connect(bits.queue_free)
