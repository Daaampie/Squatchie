extends CharacterBody3D
## The vacation guy. A small push of the joystick walks, a full push runs.

@export var joystick: Joystick
## Speeds in meters per second.
@export var walk_speed := 1.8
@export var run_speed := 5.0
## Pushes up to `walk_until` walk, pushes from `run_from` run. In between the
## speed rises smoothly.
@export_range(0.0, 1.0) var walk_until := 0.55
@export_range(0.0, 1.0) var run_from := 0.9
## How quickly he gets up to speed and stops, in meters per second, per second.
@export var acceleration := 22.0
## How quickly he turns to face where he is going. Higher is snappier.
@export var turn_speed := 12.0

## Steps per second are twice this, chosen so that his feet don't slide.
const WALK_STRIDES := 1.9
const RUN_STRIDES := 2.5

@onready var _body: Node3D = $Body
@onready var _animations: AnimationTree = $AnimationTree


func _physics_process(delta: float) -> void:
	# The camera never turns, so up on the joystick is always away from it.
	var push := joystick.push
	var direction := Vector3(push.x, 0.0, push.y).normalized()
	var target := direction * _speed_for(push.length())

	var ground_velocity := Vector3(velocity.x, 0.0, velocity.z)
	ground_velocity = ground_velocity.move_toward(target, acceleration * delta)
	velocity = Vector3(ground_velocity.x, velocity.y, ground_velocity.z)
	if not is_on_floor():
		velocity += get_gravity() * delta
	move_and_slide()

	if direction:
		var facing := atan2(direction.x, direction.z)
		_body.rotation.y = lerp_angle(_body.rotation.y, facing, 1.0 - exp(-turn_speed * delta))
	_animate()


# The trees read this, so they can fade when they stand in front of him.
func _process(_delta: float) -> void:
	var here := get_global_transform_interpolated().origin
	RenderingServer.global_shader_parameter_set(&"player_position", here)


func _speed_for(strength: float) -> float:
	if strength == 0.0:
		return 0.0
	return lerpf(walk_speed, run_speed, smoothstep(walk_until, run_from, strength))


# Mixes standing, walking and running to match how fast he really goes, so he
# also stands still when he pushes against a tree.
func _animate() -> void:
	var real := get_real_velocity()
	var speed := Vector2(real.x, real.z).length()
	var strides := remap(speed, walk_speed, run_speed, WALK_STRIDES, RUN_STRIDES)
	if speed < walk_speed:
		strides = WALK_STRIDES * maxf(speed / walk_speed, 0.5)
	_animations.set(&"parameters/Moving/blend_amount", smoothstep(0.0, walk_speed * 0.7, speed))
	_animations.set(&"parameters/Pace/blend_position", inverse_lerp(walk_speed, run_speed, speed))
	_animations.set(&"parameters/Strides/scale", strides)
