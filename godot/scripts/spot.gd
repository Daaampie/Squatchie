class_name Spot
extends Node3D
## Something he can do at this place. The action button shows the nearest one.
## Extend this for every new thing to do, and fill in the functions.

## How close he has to be, in meters.
@export var reach := 1.7


func _enter_tree() -> void:
	add_to_group(&"spots")


## The word on the button. Empty means there is nothing to do here now.
func label(_guy: Player) -> String:
	return ""


func icon() -> Icons.Kind:
	return Icons.Kind.WOOD


## False shows a grey button, with a label that says what is missing.
func can_use(_guy: Player) -> bool:
	return true


func use(_guy: Player) -> void:
	pass


## A thing jumps in a bow into his backpack, also when he walks away. Call `expect` of
## the backpack first.
func hop(piece: Node3D, guy: Player, item: Item) -> void:
	var from := piece.global_position
	var jump := create_tween()
	jump.tween_method(func(t: float) -> void:
		var to := guy.global_position + Vector3.UP * 1.4
		piece.global_position = from.lerp(to, t) + Vector3.UP * sin(t * PI) * 0.9
		piece.rotation.x = t * TAU
	, 0.0, 1.0, 0.45)
	await jump.finished
	piece.queue_free()
	guy.bag.arrive(item)
