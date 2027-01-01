class_name FollowCamera
extends Camera3D
## Follows the player from a fixed, tilted angle. It never turns. In a room it
## comes closer, and it stops before it looks past the walls.

@export var target: Node3D
## Higher follows more tightly.
@export var follow_speed := 7.0

var _outside := Transform3D()
# The view now: where the camera is compared to him, and how it is tilted.
var _view := Transform3D()
# In a room, the camera follows him only inside this area.
var _in_room := false
var _area := AABB()
# Something else to look at for a while, and how close: 1 is as far away as always.
var _looks_away := false
var _place := Vector3.ZERO
var _distance := 1.0


# The place of the camera in the scene, compared to the player, is the view.
func _ready() -> void:
	_outside = Transform3D(global_basis, global_position - target.global_position)
	_view = _outside


func _process(delta: float) -> void:
	var guy := target.get_global_transform_interpolated().origin
	global_position = global_position.lerp(_goal(guy), 1.0 - exp(-(2.2 if _looks_away else follow_speed) * delta))


## Slowly moves to a place outdoors. `distance` under 1 comes closer.
func look_at_place(place: Vector3, distance := 1.0) -> void:
	_looks_away = true
	_place = place
	_distance = distance


func look_at_him() -> void:
	_looks_away = false


## Looks at him in a room. `area` is where it follows him, and `colors` are the
## colors of the room.
func enter_room(view: Transform3D, area: AABB, colors: Environment) -> void:
	_in_room = true
	_area = area
	_jump(view, colors)


func leave_room() -> void:
	_in_room = false
	_jump(_outside, null)


func _jump(view: Transform3D, colors: Environment) -> void:
	_view = view
	environment = colors
	global_basis = view.basis
	# Where he really is, not where he was drawn last: he may come from far away.
	global_position = _goal(target.global_position)


func _goal(guy: Vector3) -> Vector3:
	if _looks_away and not _in_room:
		return _place + _view.origin * _distance
	return (guy.clamp(_area.position, _area.end) if _in_room else guy) + _view.origin
