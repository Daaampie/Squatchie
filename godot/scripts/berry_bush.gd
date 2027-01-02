extends Spot
## A bush with berries that he can pick. New ones grow before the next morning.

const PICKS := 3
const BERRY := preload("res://assets/models/berry.glb")

var _picked := false

@onready var _berries: Node3D = $"../Berries"


func save_state() -> Variant:
	return true if _picked else null


func load_state(_state: bool) -> void:
	_picked = true
	_berries.hide()
	_remember()


func label(guy: Player) -> String:
	if _picked:
		return ""
	return "Pick berries" if can_use(guy) else "Backpack full"


func icon() -> Icons.Kind:
	return Icons.Kind.BERRIES


func can_use(guy: Player) -> bool:
	return guy.bag.room(Items.BERRIES) >= PICKS


func use(guy: Player) -> void:
	await guy.work(&"Tend", global_position, 1.0)
	if _picked:
		return
	_picked = true
	_remember()
	_berries.hide()
	guy.bag.expect(Items.BERRIES, PICKS)
	var side := guy.global_position.direction_to(global_position).cross(Vector3.UP)
	for i in PICKS:
		var berry: Node3D = BERRY.instantiate()
		add_child(berry)
		berry.global_position = global_position + side * (i - 1) * 0.3 + Vector3.UP * 0.85
		hop(berry, guy, Items.BERRIES)
		await get_tree().create_timer(0.14, false).timeout


func _remember() -> void:
	add_to_group(&"grows_back")
	add_to_group(&"saved")


func grow_back() -> void:
	if not _picked:
		return
	_picked = false
	_berries.scale = Vector3.ONE * 0.8
	_berries.show()
	create_tween().tween_property(_berries, ^"scale", Vector3.ONE, 2.0)
