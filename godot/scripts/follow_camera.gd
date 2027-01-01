class_name FollowCamera
extends Camera3D
## Follows the player from a fixed, tilted angle. It never turns. In a room it
## stays in one place and only leans a little towards him.

@export var target: Node3D
## Higher follows more tightly.
@export var follow_speed := 7.0
## In a room, the whole room fits on screens that are at least this wide.
@export var room_width := 2.1

## How far it leans along with him in a room. 1 is all the way.
const LEAN := 0.06

var _offset := Vector3.ZERO
var _outside := Basis()
var _in_room := false
var _room_view := Transform3D()


# The place of the camera in the scene, compared to the player, is the view.
func _ready() -> void:
	_offset = global_position - target.global_position
	_outside = global_basis


func _process(delta: float) -> void:
	global_position = global_position.lerp(_goal(target.get_global_transform_interpolated().origin), 1.0 - exp(-follow_speed * delta))


## Looks into a room from `view`, with the colors of the room. Without colors it
## goes back to following him outside.
func look_into(view: Transform3D, colors: Environment) -> void:
	_in_room = colors != null
	_room_view = view
	environment = colors
	global_basis = view.basis if _in_room else _outside
	# Where he really is, not where he was drawn last: he may come from far away.
	global_position = _goal(target.global_position)


func _goal(guy: Vector3) -> Vector3:
	if not _in_room:
		return guy + _offset
	var screen := get_viewport().get_visible_rect().size
	# On a less wide screen it steps back, so the walls stay in view.
	var back := maxf(room_width * screen.y / screen.x, 1.0) - 1.0
	var ahead := -_room_view.basis.z
	return _room_view.origin - ahead * back * 12.0 + Vector3(guy.x - _room_view.origin.x, 0.0, 0.0) * LEAN
