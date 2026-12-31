extends Camera3D
## Follows the player from a fixed, tilted angle. It never turns.

@export var target: Node3D
## Higher follows more tightly.
@export var follow_speed := 7.0

var _offset := Vector3.ZERO


# The place of the camera in the scene, compared to the player, is the view.
func _ready() -> void:
	_offset = global_position - target.global_position


func _process(delta: float) -> void:
	var goal := target.get_global_transform_interpolated().origin + _offset
	global_position = global_position.lerp(goal, 1.0 - exp(-follow_speed * delta))
