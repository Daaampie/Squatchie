class_name Squatchie
extends Node3D
## Squatchie himself. He walks along points on the ground, and can look at something.
## The glimpse decides what he does.

signal arrived

const WALK := 1.45
const HURRY := 4.6
## Meters in one round of each movement, so that his feet don't slide.
const WALK_ROUND := 1.45
const HURRY_ROUND := 2.38

## What he looks at, or null.
var looks_at: Node3D:
	set(value):
		looks_at = value
		_gaze.thing = value

var _way: Array[Vector3] = []
var _speed := 0.0
var _gaze: Gaze

@onready var _moves: AnimationPlayer = $Model.find_children("*", "AnimationPlayer", true, false)[0]
@onready var _stew: Node3D = $Model.find_child("stew")


func _ready() -> void:
	_gaze = Gaze.new()
	$Model.find_children("*", "Skeleton3D", true, false)[0].add_child(_gaze)
	_moves.playback_default_blend_time = 0.3
	_stew.hide()
	hide()


func _process(delta: float) -> void:
	if _way.is_empty():
		return
	var to := _way[0] - position
	to.y = 0.0
	var step := _speed * delta
	rotation.y = lerp_angle(rotation.y, atan2(to.x, to.z), 1.0 - exp(-5.0 * delta))
	if to.length() > step:
		position += to.normalized() * step
		return
	position = Vector3(_way[0].x, position.y, _way[0].z)
	_way.pop_front()
	if _way.is_empty():
		stand()
		arrived.emit()


func appear(at: Vector3, facing: Vector3) -> void:
	position = at
	rotation.y = atan2(facing.x - at.x, facing.z - at.z)
	looks_at = null
	show()


func vanish() -> void:
	_way.clear()
	looks_at = null
	_moves.stop()
	_stew.hide()
	hide()


func walk(way: Array[Vector3]) -> void:
	_go(way, WALK, WALK_ROUND, &"walk")


func hurry(way: Array[Vector3]) -> void:
	_go(way, HURRY, HURRY_ROUND, &"hurry")


func stand() -> void:
	_way.clear()
	_stew.hide()
	_moves.play(&"idle")


func turn_to(at: Vector3) -> void:
	var facing := atan2(at.x - global_position.x, at.z - global_position.z)
	create_tween().tween_property(self, ^"rotation:y", rotation.y + angle_difference(rotation.y, facing), 0.6).set_trans(Tween.TRANS_SINE)


func eat() -> void:
	_moves.play(&"snack")


## The bowl is in his hands now.
func hold_bowl(held: bool) -> void:
	_stew.visible = held


func startle() -> void:
	_way.clear()
	_stew.hide()
	_moves.play(&"startle", 0.1)


func _go(way: Array[Vector3], speed: float, one_round: float, move: StringName) -> void:
	_stew.hide()
	_way = way.duplicate()
	_speed = speed
	_moves.play(move, -1, speed / one_round)


## Turns his head to what he looks at, on top of every movement.
class Gaze extends SkeletonModifier3D:
	const FAR := deg_to_rad(75)
	# He holds his head up, so that we can see his face from above.
	const HIGHER := 4.8
	var thing: Node3D
	var _much := 0.0
	var _yaw := 0.0
	var _pitch := 0.0

	func _process_modification_with_delta(delta: float) -> void:
		var bones := get_skeleton()
		var head := bones.find_bone("Head")
		if thing:
			var to := bones.global_transform.affine_inverse() * (thing.global_position + Vector3.UP * HIGHER) - bones.get_bone_global_pose(head).origin
			_yaw = clampf(atan2(to.x, to.z), -FAR, FAR)
			_pitch = clampf(atan2(-to.y, Vector2(to.x, to.z).length()), -0.35, 0.5)
		_much = move_toward(_much, 1.0 if thing else 0.0, delta * 2.5)
		if _much == 0.0:
			return
		var now := bones.get_bone_global_pose(head)
		var aim := Basis(Vector3.UP, _yaw) * Basis(Vector3.RIGHT, _pitch) * bones.get_bone_global_rest(head).basis
		now.basis = Basis(now.basis.get_rotation_quaternion().slerp(aim.get_rotation_quaternion(), smoothstep(0.0, 1.0, _much)))
		bones.set_bone_global_pose(head, now)
